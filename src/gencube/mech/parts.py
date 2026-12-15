"""Parametric definitions of the mechanical adapter parts, with closed-form volumes and mass estimates.

The same definition drives the CadQuery model (``cad.py``), the dimensioned drawing (``drawings.py``)
and the catalogue record (``records.py``). All dimensions are millimetres in the board frame: origin at
the board corner away from the connector, x along the 90.17 mm edge, z up from the underside of the part.
Status of every part: unbuilt, unverified, not for flight.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

from .data import load, material, profile_pitch_mm, val

DENSITY_STEEL_NUT = 7950.0


@dataclass(frozen=True)
class Rect:
    x0: float
    y0: float
    x1: float
    y1: float
    r: float = 0.0
    label: str = ""

    @property
    def w(self) -> float:
        return self.x1 - self.x0

    @property
    def h(self) -> float:
        return self.y1 - self.y0

    @property
    def area(self) -> float:
        return self.w * self.h - (4.0 - math.pi) * self.r**2

    def shifted(self, dx: float, dy: float = 0.0) -> "Rect":
        return Rect(self.x0 + dx, self.y0 + dy, self.x1 + dx, self.y1 + dy, self.r, self.label)


@dataclass(frozen=True)
class Hole:
    x: float
    y: float
    d: float
    label: str = ""
    purpose: str = "cage"        # cage, interface, unit, panel
    kind: str = "clearance"      # clearance, tapped, pin
    thread: str = ""
    confidence: str = "confirmed"

    @property
    def area(self) -> float:
        return math.pi * self.d**2 / 4.0


@dataclass(frozen=True)
class Boss:
    """A block standing on the top face of the plate, with one tapped hole along x through it."""

    x0: float
    y0: float
    x1: float
    y1: float
    height: float
    hole_d: float = 2.5
    thread: str = "M3"
    label: str = ""

    @property
    def volume(self) -> float:
        solid = (self.x1 - self.x0) * (self.y1 - self.y0) * self.height
        return solid - math.pi * self.hole_d**2 / 4.0 * (self.x1 - self.x0)

    @property
    def hole_y(self) -> float:
        return 0.5 * (self.y0 + self.y1)


@dataclass
class PlatePart:
    part_id: str
    kind: str                      # end_adapter, mid_stack_tie, unit_tray
    title: dict[str, str]
    outline: Rect
    thickness: float
    material: str = "al6061-t6"
    cutouts: list[Rect] = field(default_factory=list)
    holes: list[Hole] = field(default_factory=list)
    bosses: list[Boss] = field(default_factory=list)
    ghost: list[Rect] = field(default_factory=list)     # reference outlines drawn but not cut (board edge, unit footprint)
    notes: list[dict[str, str]] = field(default_factory=list)
    joins: list[str] = field(default_factory=list)
    parameters: dict[str, Any] = field(default_factory=dict)
    placeholder: bool = False      # true when an interface pattern is not vendor data

    @property
    def plan_area_mm2(self) -> float:
        return self.outline.area - sum(c.area for c in self.cutouts) - sum(h.area for h in self.holes)

    def volume_mm3(self) -> float:
        return self.plan_area_mm2 * self.thickness + sum(b.volume for b in self.bosses)

    def mass_g(self, material_name: str | None = None) -> float:
        return self.volume_mm3() * material(material_name or self.material)["density_kg_m3"] * 1e-6

    @property
    def size_mm(self) -> list[float]:
        top = self.thickness + max((b.height for b in self.bosses), default=0.0)
        return [round(self.outline.w, 3), round(self.outline.h, 3), round(top, 3)]


@dataclass
class BracketPart:
    """An L bracket: leg A lies on the structure, tie or tray; leg B stands against the panel."""

    part_id: str
    title: dict[str, str]
    width: float = 16.0
    leg_a: float = 14.0
    leg_b: float = 16.0
    thickness: float = 2.0
    material: str = "al6061-t6"
    holes_a: list[Hole] = field(default_factory=list)   # x across the width from the centre line, y along leg A from the bend
    holes_b: list[Hole] = field(default_factory=list)   # x across the width from the centre line, y up leg B from the bend
    kind: str = "panel_bracket"
    notes: list[dict[str, str]] = field(default_factory=list)
    joins: list[str] = field(default_factory=list)
    parameters: dict[str, Any] = field(default_factory=dict)
    placeholder: bool = True

    def volume_mm3(self) -> float:
        solid = self.width * self.thickness * (self.leg_a + self.leg_b - self.thickness)
        return solid - sum(h.area for h in self.holes_a + self.holes_b) * self.thickness

    def mass_g(self, material_name: str | None = None) -> float:
        return self.volume_mm3() * material(material_name or self.material)["density_kg_m3"] * 1e-6

    @property
    def size_mm(self) -> list[float]:
        return [self.width, self.leg_a, self.leg_b]

    @property
    def pad_area_cm2(self) -> float:
        return self.width * self.leg_b / 100.0


@dataclass
class CageAssembly:
    """The stack cage: four rods, spacers for the chosen pitch, nuts and washers."""

    part_id: str
    title: dict[str, str]
    pitch: float
    boards: int
    board_thickness: float
    first_gap: float
    last_gap: float
    spacer_od: float
    spacer_bore: float
    rod_d: float = 3.0
    end_plate_thickness: float = 3.0
    nut_height: float = 2.4
    nut_af: float = 5.5
    rod_protrusion: float = 1.0
    holes: list[tuple[float, float]] = field(default_factory=list)
    spacer_material: str = "al6061-t6"
    kind: str = "stack_cage"
    notes: list[dict[str, str]] = field(default_factory=list)
    joins: list[str] = field(default_factory=list)
    parameters: dict[str, Any] = field(default_factory=dict)
    placeholder: bool = False

    @property
    def stack_length(self) -> float:
        """Between the inner faces of the two end adapters."""
        return self.first_gap + (self.boards - 1) * self.pitch + self.board_thickness + self.last_gap

    @property
    def rod_length(self) -> float:
        """Lower end screwed into the tapped end adapter; upper end through the other adapter with a nut."""
        return self.stack_length + 2 * self.end_plate_thickness + self.nut_height + self.rod_protrusion

    @property
    def spacer_lengths(self) -> list[float]:
        """Spacers of one column, from the lower end adapter upward."""
        mid = [self.pitch - self.board_thickness] * (self.boards - 1)
        return [self.first_gap] + mid + [self.last_gap]

    @property
    def board_z(self) -> list[float]:
        """Underside of each board above the inner face of the lower end adapter."""
        return [self.first_gap + i * self.pitch for i in range(self.boards)]

    def spacer_volume_mm3(self, length: float) -> float:
        return math.pi / 4.0 * (self.spacer_od**2 - self.spacer_bore**2) * length

    def nut_volume_mm3(self) -> float:
        hexagon = math.sqrt(3.0) / 2.0 * self.nut_af**2
        return (hexagon - math.pi * self.rod_d**2 / 4.0) * self.nut_height

    def volume_mm3(self) -> float:
        """Rods as plain 3 mm cylinders, spacers and nuts; closed form for comparison with the CAD model."""
        rods = math.pi * self.rod_d**2 / 4.0 * self.rod_length
        spacers = sum(self.spacer_volume_mm3(x) for x in self.spacer_lengths)
        return 4 * (rods + spacers + self.nut_volume_mm3())

    def bill_of_materials(self) -> list[dict[str, Any]]:
        fast = load("fasteners")["m3"]
        rho = material(self.spacer_material)["density_kg_m3"] * 1e-6
        rows: list[dict[str, Any]] = [{"item": "rod", "description": f"M3 x 0.5 threaded rod, A4-80, {self.rod_length:.1f} mm",
                                       "quantity": 4, "mass_each_g": round(val(fast["rod_mass_g_per_mm"]) * self.rod_length, 2)}]
        counts: dict[float, int] = {}
        for length in self.spacer_lengths:
            counts[round(length, 2)] = counts.get(round(length, 2), 0) + 4
        for length, n in sorted(counts.items()):
            rows.append({"item": "spacer", "description": f"spacer {self.spacer_od:g} x {self.spacer_bore:g} x {length:g} mm, 6061-T6, conversion coated",
                         "quantity": n, "mass_each_g": round(self.spacer_volume_mm3(length) * rho, 3)})
        rows.append({"item": "nut", "description": "M3 nut with a locking feature, A4-80 (upper end; lower end is thread-locked in the end adapter)", "quantity": 4,
                     "mass_each_g": round(self.nut_volume_mm3() * DENSITY_STEEL_NUT * 1e-6, 3)})
        return rows

    def mass_g(self, material_name: str | None = None) -> float:
        return sum(r["quantity"] * r["mass_each_g"] for r in self.bill_of_materials())

    @property
    def size_mm(self) -> list[float]:
        xs = [x for x, _ in self.holes]
        ys = [y for _, y in self.holes]
        return [round(max(xs) - min(xs) + self.spacer_od, 2), round(max(ys) - min(ys) + self.spacer_od, 2), round(self.rod_length, 2)]


# -- generators ------------------------------------------------------------------------------------

def _board() -> dict[str, Any]:
    return load("cage")["board"]


def _cage_holes(dx: float = 0.0, prefix: str = "C") -> list[Hole]:
    b = _board()
    return [Hole(x + dx, y, b["hole_diameter_mm"], f"{prefix}{i + 1}", "cage", "clearance", "M3 rod") for i, (x, y) in enumerate(b["holes_mm"])]


def _pattern_holes(pattern_id: str, purpose: str, prefix: str) -> tuple[list[Hole], str]:
    pat = load("interface_patterns")["patterns"][pattern_id]
    conf = pat.get("confidence", "unknown")
    return [Hole(h["x"], h["y"], h["d"], f"{prefix}{i + 1}", purpose, h.get("kind", "clearance"), h.get("thread", ""), conf)
            for i, h in enumerate(pat["holes"])], conf


def end_adapter(pattern_id: str = "generic-midside-4xm3", *, thickness: float = 3.0, window: bool = True, tapped_cage_holes: bool = False,
                part_id: str | None = None, extra_holes: list[Hole] | None = None) -> PlatePart:
    """End adapter plate: the four cage holes plus a parametric structure interface pattern.

    With ``tapped_cage_holes`` the cage holes are M3 threads (the lower end of the rods); otherwise clearance holes for the nut end.
    """
    b = _board()
    bx, by = b["outline_mm"]
    holes = _cage_holes()
    if tapped_cage_holes:
        holes = [Hole(h.x, h.y, 2.5, h.label, "cage", "tapped", "M3", h.confidence) for h in holes]
    iface, conf = _pattern_holes(pattern_id, "interface", "S")
    holes += iface + list(extra_holes or [])
    cut = [Rect(16.0, 14.0, bx - 16.0, 76.0, 4.0, "window")] if window else []
    return PlatePart(
        part_id=part_id or f"gencube.mech.end-adapter.{pattern_id}" + (".tapped" if tapped_cage_holes else ""), kind="end_adapter",
        title={"en": "End adapter plate", "fr": "Plaque d'adaptation d'extrémité"},
        outline=Rect(-3.0, -0.5, bx + 3.0, by + 0.5, 2.0), thickness=thickness, cutouts=cut, holes=holes,
        ghost=[Rect(0.0, 0.0, bx, by, b["corner_radius_mm"], "board outline")],
        joins=["gc-stack-cage", "structure-frame"],
        parameters={"interface_pattern": pattern_id, "interface_pattern_confidence": conf, "thickness_mm": thickness, "window": window,
                    "cage_holes": "tapped M3" if tapped_cage_holes else "clearance 3.2"},
        placeholder=conf != "confirmed",
        notes=[{"en": "Nut end: the rods pass through the four cage holes and are nutted on the outer face. Fixed end (tapped variant): the rods screw into the plate with a thread-locking compound. The first spacer seats on the inner face.",
                "fr": "Côté écrou : les tiges traversent les quatre trous de cage et sont écrouées sur la face extérieure. Côté fixe (variante taraudée) : les tiges se vissent dans la plaque avec un frein-filet. La première entretoise s'appuie sur la face intérieure."},
               {"en": "Holes S1 to S4 are a placeholder pattern, not a vendor pattern.",
                "fr": "Les trous S1 à S4 forment un motif provisoire, pas un motif de fabricant."}],
    )


def tie_plate_thickness(pitch_mm: float, height_above_mm: float = 7.0, height_below_mm: float = 4.0, clearance_mm: float = 0.2) -> float:
    """Thickest tie plate that fits between the parts of two facing boards."""
    t = _board()["thickness_mm"]
    return pitch_mm - t - height_above_mm - height_below_mm - 2 * clearance_mm


def mid_stack_tie(cells: int = 1, *, pitch_mm: float | None = None, thickness: float | None = None, wall_gap: float = 0.215,
                  boss_height: float = 6.0, boss_length: float = 12.0, boss_y: tuple[float, float] = (20.0, 76.0),
                  half_envelope: float | None = None, part_id: str | None = None) -> PlatePart:
    """Mid-stack tie frame for one stack (1U to 3U) or for a bay of ``cells`` stacks side by side (6U and 12U).

    The plate lies in the free band between the parts of two facing boards. Blocks along the two x sides,
    outside the board outline, take screws through the structure wall.
    """
    pitch_mm = profile_pitch_mm() if pitch_mm is None else pitch_mm
    cage = load("cage")
    b = cage["board"]
    bx, by = b["outline_mm"]
    env = val(cage["module_envelope_mm"]) if half_envelope is None else 2 * half_envelope
    reach = (env - bx) / 2.0 - wall_gap                 # plate edge beyond the board edge
    cell_pitch = val(cage["bands"]["gc-b"]["cell_pitch_mm"]) if cells > 1 else 0.0
    t = round(min(2.0, tie_plate_thickness(pitch_mm)), 2) if thickness is None else thickness
    if t <= 0.5:
        raise ValueError("no room for a tie plate between the boards at this pitch and these part heights")
    x_right = (cells - 1) * cell_pitch + bx + reach
    holes: list[Hole] = []
    cuts: list[Rect] = []
    ghost: list[Rect] = []
    cz = b["connector_zone_mm"]
    for c in range(cells):
        dx = c * cell_pitch
        holes += _cage_holes(dx, prefix=f"C{c + 1}." if cells > 1 else "C")
        cuts.append(Rect(cz["x"][0] - 0.1 + dx, 9.0, cz["x"][1] + dx, cz["y"][1] + 0.2, 3.0, "window"))
        ghost.append(Rect(dx, 0.0, dx + bx, by, b["corner_radius_mm"], "board outline"))
    bosses = []
    for i, y in enumerate(boss_y):
        bosses.append(Boss(-reach, y - boss_length / 2, -0.3, y + boss_length / 2, boss_height, label=f"B{i + 1}"))
        bosses.append(Boss(x_right - reach + 0.3, y - boss_length / 2, x_right, y + boss_length / 2, boss_height, label=f"B{i + 1 + len(boss_y)}"))
    name = "gc-a" if cells == 1 else f"gc-b-{cells}cell"
    return PlatePart(
        part_id=part_id or f"gencube.mech.mid-stack-tie.{name}", kind="mid_stack_tie",
        title={"en": "Mid-stack tie frame" + ("" if cells == 1 else f", bay of {cells} stacks"),
               "fr": "Cadre d'attache intermédiaire" + ("" if cells == 1 else f", baie de {cells} empilements")},
        outline=Rect(-reach, -0.5, x_right, by + 0.5, 1.5), thickness=t, cutouts=cuts, holes=holes, bosses=bosses, ghost=ghost,
        joins=["gc-stack-cage", "structure-rail"],
        parameters={"cells": cells, "pitch_mm": pitch_mm, "thickness_mm": t, "cell_pitch_mm": cell_pitch or None,
                    "plate_band_mm": round(tie_plate_thickness(pitch_mm, clearance_mm=0.0), 2), "wall_gap_mm": wall_gap,
                    "envelope_mm": env, "boss_thread_engagement_mm": round(reach - 0.3, 2),
                    "lower_spacer_mm": 7.2, "upper_spacer_mm": round(pitch_mm - b["thickness_mm"] - 7.2 - t, 2)},
        placeholder=True,
        notes=[{"en": "The plate sits 7.2 mm above the lower board, in the band left free by parts of 7 mm above and 4 mm below the boards. The spacers of that gap are cut to the lower and upper lengths given in the parameters.",
                "fr": "La plaque se trouve 7,2 mm au-dessus de la carte inférieure, dans la bande laissée libre par des composants de 7 mm au-dessus et 4 mm au-dessous des cartes. Les entretoises de cet intervalle sont coupées aux longueurs inférieure et supérieure données dans les paramètres."},
               {"en": "Blocks B1 to B4 carry an M3 thread along x for a screw through the structure wall or the GenCube shear panel. Their heights and positions on the wall are vendor data.",
                "fr": "Les blocs B1 à B4 portent un filetage M3 selon x pour une vis traversant la paroi de la structure ou le panneau de cisaillement GenCube. Leurs hauteurs et positions sur la paroi sont des données du fabricant."},
               {"en": "The tie carries lateral load only. It is also the class T1 thermal bracket of the boards next to it.",
                "fr": "L'attache ne reprend que les efforts latéraux. Elle sert aussi d'équerre thermique de classe T1 pour les cartes voisines."}],
    )


def unit_tray(pattern_id: str, *, thickness: float = 2.5, tied: bool = False, connector_window: bool = True,
              wall_gap: float = 0.215, part_id: str | None = None) -> PlatePart:
    """Unit tray: a plate on the PC/104 pattern with the bolt pattern of one unit family."""
    cage = load("cage")
    b = cage["board"]
    bx, by = b["outline_mm"]
    pats = load("unit_patterns")
    pat = pats["patterns"][pattern_id]
    cx, cy = pats["tray_unit_centre_mm"]
    holes = _cage_holes()
    conf = pat["hole_positions"].get("confidence", "unknown")
    for i, h in enumerate(pat.get("placeholder_holes") or []):
        holes.append(Hole(cx + h["dx"], cy + h["dy"], h["d"], f"U{i + 1}", "unit", h.get("kind", "clearance"), h.get("thread", ""),
                          "assumed" if conf == "unknown" else conf))
    cz = b["connector_zone_mm"]
    cuts = [Rect(cz["x"][0], cz["y"][0], cz["x"][1], cz["y"][1], 1.0, "connector window")] if connector_window else []
    ghost = []
    envl = val(pat.get("envelope_mm"))
    if envl:
        ghost.append(Rect(cx - envl[0] / 2, cy - envl[1] / 2, cx + envl[0] / 2, cy + envl[1] / 2, 0.0, "unit footprint"))
    bosses: list[Boss] = []
    outline = Rect(0.0, 0.0, bx, by, b["corner_radius_mm"])
    if tied:
        reach = (val(cage["module_envelope_mm"]) - bx) / 2.0 - wall_gap
        outline = Rect(-reach, 0.0, bx + reach, by, b["corner_radius_mm"])
        for i, y in enumerate((20.0, 76.0)):
            bosses.append(Boss(-reach, y - 6.0, -0.3, y + 6.0, 6.0, label=f"B{i + 1}"))
            bosses.append(Boss(bx + 0.3, y - 6.0, bx + reach, y + 6.0, 6.0, label=f"B{i + 3}"))
        ghost.append(Rect(0.0, 0.0, bx, by, b["corner_radius_mm"], "board outline"))
    short = pattern_id.replace(".", "-")
    return PlatePart(
        part_id=part_id or f"gencube.mech.unit-tray.{short}", kind="unit_tray",
        title={"en": "Unit tray" + (" (tied)" if tied else ""), "fr": "Plateau d'équipement" + (" (attaché)" if tied else "")},
        outline=outline, thickness=thickness, cutouts=cuts, holes=holes, bosses=bosses, ghost=ghost,
        joins=["pc104", "unit-mounting-pattern"] + (["structure-rail"] if tied else []),
        parameters={"unit_pattern": pattern_id, "unit_family": pat["family"], "unit_mass_g": val(pat["mass_g"]),
                    "unit_mass_confidence": pat["mass_g"].get("confidence"), "unit_envelope_mm": envl,
                    "unit_fasteners": val(pat["fasteners"]), "hole_position_confidence": conf, "thickness_mm": thickness, "tied": tied,
                    "unit_centre_mm": [cx, cy]},
        placeholder=conf != "confirmed",
        notes=[{"en": pat.get("placeholder_note", ""), "fr": {
            "reaction_wheel": "Carré de 38 mm choisi pour tenir dans l'empreinte de 44 mm. Valeur supposée ; à remplacer par les cotes du plan.",
            "star_tracker": "Quatre M2 sur un carré de 23 mm dans l'empreinte de 29 mm. Nombre, diamètre et positions sont supposés.",
            "battery_pack": "Le bloc repose sur les tiges comme une carte. Le plateau est un plateau attaché placé dessous, qui donne à cette station lourde son propre chemin latéral.",
        }.get(pat["family"], "")}],
    )


def panel_bracket(pattern_id: str = "generic-panel-2xm3", *, width: float = 16.0, leg_a: float = 14.0, leg_b: float = 16.0,
                  thickness: float = 2.0, part_id: str | None = None) -> BracketPart:
    """Panel bracket: one M3 hole on the structure leg, a parametric panel pattern on the other."""
    holes_b, conf = _pattern_holes(pattern_id, "panel", "P")
    return BracketPart(
        part_id=part_id or f"gencube.mech.panel-bracket.{pattern_id}",
        title={"en": "Panel bracket", "fr": "Équerre de panneau"},
        width=width, leg_a=leg_a, leg_b=leg_b, thickness=thickness,
        holes_a=[Hole(0.0, thickness + (leg_a - thickness) / 2.0, 3.2, "A1", "interface", "clearance", "M3")],
        holes_b=holes_b, joins=["structure-frame", "panel-vendor-pattern"],
        parameters={"panel_pattern": pattern_id, "panel_pattern_confidence": conf, "pad_area_cm2": round(width * leg_b / 100.0, 3)},
        placeholder=conf != "confirmed",
        notes=[{"en": "Leg B is also the pad location of a class T1 thermal path to the panel. A set is one bracket per panel fixing point.",
                "fr": "L'aile B sert aussi d'emplacement de contact pour un chemin thermique de classe T1 vers le panneau. Un jeu comprend une équerre par point de fixation du panneau."}],
    )


def stack_cage(boards: int = 6, *, pitch_mm: float | None = None, part_id: str | None = None) -> CageAssembly:
    cage = load("cage")
    b, sp = cage["board"], cage["spacer"]
    pitch = profile_pitch_mm() if pitch_mm is None else pitch_mm
    fast = load("fasteners")["m3"]
    return CageAssembly(
        part_id=part_id or "gencube.mech.stack-cage.gc-a", title={"en": "Stack cage", "fr": "Cage d'empilement"},
        pitch=pitch, boards=boards, board_thickness=b["thickness_mm"], first_gap=val(cage["layout"]["first_gap_mm"]),
        last_gap=val(cage["layout"]["last_gap_mm"]), spacer_od=sp["outer_diameter_mm"], spacer_bore=sp["bore_mm"],
        nut_height=val(fast["nut_height_mm"]), nut_af=val(fast["nut_across_flats_mm"]),
        holes=[tuple(h) for h in b["holes_mm"]], spacer_material=sp["material"], joins=["pc104", "gc-stack-cage"],
        parameters={"pitch_mm": pitch, "boards": boards},
        notes=[{"en": "One pitch and one orientation per cage. The hole pattern is not symmetric: a board turned 180 degrees does not fit.",
                "fr": "Un seul pas et une seule orientation par cage. Le motif de trous n'est pas symétrique : une carte tournée de 180 degrés ne se monte pas."}],
    )


def reference_parts() -> list[Any]:
    """The set of parts drawn, exported and recorded for the repository."""
    return [
        stack_cage(6),
        end_adapter(),
        end_adapter(tapped_cage_holes=True),
        mid_stack_tie(1),
        mid_stack_tie(2),
        unit_tray("gomspace.nanotorque-gsw-600"),
        unit_tray("aac-hyperion.st200"),
        unit_tray("gomspace.nanopower-bp4", tied=True),
        panel_bracket(),
    ]
