"""The resolved design: the small input structure of the engineering stream.

A resolved design lists the parts of one mission with their masses, powers by mode,
thermal classes and positions, plus the orbit, the launch choice and the few
engineering settings the mission file does not hold (panel layout, attitude,
battery capacity, radio settings). It is built from a ``MissionProject`` file and
the catalogue, with an optional *engineering file* (``gencube.engineering/1``) that
supplies values the catalogue does not have yet. Every value keeps its confidence;
a value nobody has supplied stays unknown and is shown as unknown.

The configurator's design report can feed the same structure later through
:func:`ResolvedDesign.from_dict`.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from gencube.core import Catalogue, MissionProject, local

from .common import read_yaml

DESIGN_SCHEMA = "gencube.resolved_design/1"
#: Schema of the configurator's design report, which can stand in for the mission file or be read beside it.
CONFIGURATOR_SCHEMA = "gencube.design/1"
REPORT_SOURCE = "configurator design report"
ENGINEERING_SCHEMA = "gencube.engineering/1"

_ENGINEERING_KEYS = {
    "schema", "mission", "provenance", "panel_layout", "attitude", "battery", "parts", "extras", "modes",
    "eclipse_mode", "radios", "data", "ground", "shielding_mm_al", "drag", "launch", "stack", "notes",
}
_PART_KEYS = {"name", "category", "quantity", "mass", "power_w", "power_default_w", "thermal_class", "operating_c",
              "designator", "slot", "materials", "u_faces"}


@dataclass
class Quantity:
    """A number with its unit, confidence and source. ``value`` None means unknown."""

    value: float | None = None
    unit: str = ""
    confidence: str = "unknown"
    source: str | None = None

    @property
    def known(self) -> bool:
        return self.value is not None

    @classmethod
    def parse(cls, node: Any, unit: str = "", default_confidence: str = "assumed", default_source: str | None = None) -> "Quantity":
        if node is None:
            return cls(None, unit, "unknown", None)
        if isinstance(node, Quantity):
            return node
        if isinstance(node, dict):
            value = node.get("value")
            source = node.get("source")
            if isinstance(source, dict):
                source = " ".join(str(source[k]) for k in ("title", "rev") if source.get(k))
            confidence = str(node.get("confidence") or default_confidence)
            if value is None:
                confidence = "unknown"
            return cls(None if value is None else float(value), node.get("unit") or unit, confidence, source or node.get("note") or default_source)
        return cls(float(node), unit, default_confidence, default_source)

    @classmethod
    def from_value(cls, value, unit: str = "", default: "Any" = None) -> "Quantity":
        """Build from a core ``Value`` (which may be None), taking the record's default provenance."""
        if value is None or value.value is None or isinstance(value.value, (list, str, bool)):
            return cls(None, unit, "unknown", None)
        confidence = value.confidence or (default.confidence if default is not None else None) or "unknown"
        source = value.source or (default.source if default is not None else None)
        title = None
        if source is not None:
            title = " ".join(x for x in (source.title, source.rev) if x)
        return cls(float(value.value), value.unit or unit, str(confidence), title)


@dataclass
class ResolvedPart:
    designator: str
    part_id: str | None
    name: Any                        # text, or {en: ..., fr: ...}; rendered in the language of each document
    category: str
    kind: str = "catalogue"          # catalogue | payload | extra
    quantity: int = 1
    mass: Quantity = field(default_factory=lambda: Quantity(unit="g"))   # each
    power_w: dict[str, Quantity] = field(default_factory=dict)           # by mode id
    thermal_class: str = "unknown"
    operating_c: list[float] | None = None
    stack: str | None = None
    position: int | None = None
    slot: str | None = None
    ports: list[str] = field(default_factory=list)
    u_faces: float | None = None     # radiating face area, in units, for a class T2 part
    #: data groups the catalogue marks missing or partial, as "group: item" strings
    missing: list[str] = field(default_factory=list)

    @property
    def total_mass_g(self) -> float | None:
        return None if self.mass.value is None else self.mass.value * self.quantity


@dataclass
class ResolvedDesign:
    mission_id: str
    name: str
    size: str
    profile: str
    short_name: str | None = None
    version: str = "0.1"
    language: str = "en"
    description: Any = None
    orbit: dict = field(default_factory=dict)       # type, altitude_km, ltan, inclination_deg, lifetime_years
    launch: dict = field(default_factory=dict)      # provider, deployer, route, date, baseline
    parts: list[ResolvedPart] = field(default_factory=list)
    modes: dict[str, dict] = field(default_factory=dict)   # id -> {name, duty}
    initial_mode: str | None = None
    eclipse_mode: str | None = None
    harness: list[dict] = field(default_factory=list)
    radio_plan: list[dict] = field(default_factory=list)
    ground_stations: list[dict] = field(default_factory=list)
    payload_ports: list[str] = field(default_factory=list)
    regulatory: dict = field(default_factory=dict)
    panel_layout: str | None = None
    attitude: str | None = None
    battery_wh: Quantity = field(default_factory=lambda: Quantity(unit="Wh"))
    pin_current_a: Quantity = field(default_factory=lambda: Quantity(unit="A"))
    radios: dict = field(default_factory=dict)
    data: dict = field(default_factory=dict)
    ground: dict = field(default_factory=dict)
    shielding_mm_al: Quantity = field(default_factory=lambda: Quantity(unit="mm"))
    drag_cd: Quantity = field(default_factory=lambda: Quantity(unit=""))
    stack_options: dict = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)
    schema: str = DESIGN_SCHEMA

    # -- derived figures -------------------------------------------------------------------
    def mode_ids(self) -> list[str]:
        return list(self.modes)

    def mode_power(self, mode: str) -> tuple[float, list[str]]:
        """Sum of part powers in ``mode`` and the designators whose power is unknown."""
        total, unknown = 0.0, []
        for p in self.parts:
            q = p.power_w.get(mode)
            if q is None or q.value is None:
                if p.category not in PASSIVE_CATEGORIES:
                    unknown.append(p.designator)
                continue
            total += q.value * p.quantity
        return total, unknown

    def mode_power_with_contingency(self, mode: str, table: dict) -> tuple[float, list[str]]:
        """As :meth:`mode_power`, each load raised by the contingency of its confidence (margin policy table)."""
        total, unknown = 0.0, []
        for p in self.parts:
            q = p.power_w.get(mode)
            if q is None or q.value is None:
                if p.category not in PASSIVE_CATEGORIES:
                    unknown.append(p.designator)
                continue
            total += q.value * p.quantity * (1.0 + float(table.get(q.confidence, table["unknown"])))
        return total, unknown

    def orbit_average_power_with_contingency(self, table: dict) -> float | None:
        duties = self.duties()
        if duties is None:
            return None
        return sum(duty * self.mode_power_with_contingency(mode, table)[0] for mode, duty in duties.items())

    def duties(self) -> dict[str, float] | None:
        """Mode duties when every mode has one and they sum to 1 within 1 %; otherwise None."""
        duties = {m: d.get("duty") for m, d in self.modes.items()}
        if not duties or any(v is None for v in duties.values()):
            return None
        if abs(sum(duties.values()) - 1.0) > 0.01:
            return None
        return duties

    def orbit_average_power(self) -> tuple[float | None, list[str]]:
        duties = self.duties()
        unknown: list[str] = []
        if duties is None:
            return None, ["duty"]
        total = 0.0
        for mode, duty in duties.items():
            p, u = self.mode_power(mode)
            total += duty * p
            unknown += [x for x in u if x not in unknown]
        return total, unknown

    def part(self, designator: str) -> ResolvedPart | None:
        return next((p for p in self.parts if p.designator == designator), None)

    def part_average_power(self, part: ResolvedPart) -> float | None:
        duties = self.duties()
        if duties is None:
            return None
        total = 0.0
        for mode, duty in duties.items():
            q = part.power_w.get(mode)
            if q is None or q.value is None:
                return None
            total += duty * q.value
        return total

    def stacks(self) -> dict[str, list[ResolvedPart]]:
        out: dict[str, list[ResolvedPart]] = {}
        for p in self.parts:
            if p.stack is not None:
                out.setdefault(p.stack, []).append(p)
        for parts in out.values():
            parts.sort(key=lambda p: p.position if p.position is not None else 10**6)
        return out

    # -- serialisation ---------------------------------------------------------------------
    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, doc: dict) -> "ResolvedDesign":
        if doc.get("schema") != DESIGN_SCHEMA:
            raise ValueError(f"expected schema {DESIGN_SCHEMA}")
        doc = dict(doc)
        parts = []
        for p in doc.pop("parts", []):
            p = dict(p)
            p["mass"] = Quantity(**p["mass"])
            p["power_w"] = {m: Quantity(**q) for m, q in p.get("power_w", {}).items()}
            parts.append(ResolvedPart(**p))
        for key in ("battery_wh", "pin_current_a", "shielding_mm_al", "drag_cd"):
            if key in doc:
                doc[key] = Quantity(**doc[key])
        return cls(parts=parts, **doc)


#: Categories that draw no power; a missing power figure for them is not reported as unknown.
PASSIVE_CATEGORIES = {"structure", "mechanical_adapter", "antenna", "harness_adapter", "solar_panel", "deployable", "battery"}


def _check_keys(node: dict, allowed: set[str], where: str) -> None:
    extra = sorted(set(node) - allowed)
    if extra:
        raise ValueError(f"{where}: unknown keys {extra}")


def load_engineering(path: str | Path | None) -> dict:
    """Read and check an engineering file. Returns an empty dictionary for None."""
    if path is None:
        return {}
    doc = read_yaml(path) or {}
    if doc.get("schema") != ENGINEERING_SCHEMA:
        raise ValueError(f"{path}: expected schema {ENGINEERING_SCHEMA}")
    _check_keys(doc, _ENGINEERING_KEYS, str(path))
    for designator, entry in (doc.get("parts") or {}).items():
        _check_keys(entry, _PART_KEYS, f"{path}: parts.{designator}")
    for entry in doc.get("extras") or []:
        _check_keys(entry, _PART_KEYS, f"{path}: extras")
        if "designator" not in entry:
            raise ValueError(f"{path}: every entry of extras needs a designator")
    return doc


def _name(text: Any, lang: str) -> Any:
    """A name as given: a text in both languages stays so, and each document picks its own language."""
    if isinstance(text, dict):
        return {str(k): str(v) for k, v in text.items()}
    return str(text) if text is not None else ""


def load_design_report(path: str | Path | dict) -> dict:
    """Read a configurator design report (``gencube.design/1``)."""
    doc = path if isinstance(path, dict) else (read_yaml(path) or {})
    if doc.get("schema") != CONFIGURATOR_SCHEMA:
        raise ValueError(f"{path if not isinstance(path, dict) else 'design report'}: expected schema {CONFIGURATOR_SCHEMA}")
    return doc


def file_schema(path: str | Path) -> str | None:
    doc = read_yaml(path)
    return doc.get("schema") if isinstance(doc, dict) else None


#: End of a planned harness that the configurator left for the team to assign.
_TO_ASSIGN = "to assign"
#: Note shown for a harness taken from the configurator's plan, by the basis of its port class.
_REPORT_HARNESS_NOTE = {
    "planned": {"en": "Planned by the configurator; the platform end is a proposal.", "fr": "Prévu par le configurateur ; l'extrémité côté plateforme est une proposition."},
    "coax": {"en": "Coaxial cable, planned by the configurator.", "fr": "Câble coaxial, prévu par le configurateur."},
    "category_default": {"en": "Planned by the configurator; port class taken from the category of the unit, to be confirmed.",
                         "fr": "Prévu par le configurateur ; classe de port tirée de la catégorie de l'équipement, à confirmer."},
}


def _apply_design_report(design: "ResolvedDesign", report: dict) -> None:
    """Take from the configurator's report what it settled: masses, mode powers, thermal classes, stack order, adapters, harness plan.

    Called after the catalogue and the engineering file: it fills values that are still unknown and never replaces
    a known one. A value the report holds as unknown stays unknown here.
    """
    rid = (report.get("mission") or {}).get("id")
    if rid != design.mission_id:
        raise ValueError(f"design report is for mission {rid!r}, not {design.mission_id!r}")
    budgets = report.get("budgets") or {}
    mass = budgets.get("mass") or {}
    for row in mass.get("parts") or []:
        part = design.part(row.get("designator"))
        if part is not None and row.get("mass_g") is not None and not part.mass.known:
            part.mass = Quantity(float(row["mass_g"]), "g", str(row.get("confidence") or "unknown"), REPORT_SOURCE)
    for mode_id, mode in ((budgets.get("power") or {}).get("modes") or {}).items():
        if mode_id not in design.modes:
            continue
        for load in mode.get("loads") or []:
            part = design.part(load.get("designator"))
            if part is None or load.get("power_w") is None or part.power_w.get(mode_id, Quantity()).known:
                continue
            # the report gives the power of all units of a designator together; a resolved part holds it per unit
            part.power_w[mode_id] = Quantity(float(load["power_w"]) / max(part.quantity, 1), "W", "derived", f"{REPORT_SOURCE} ({load.get('basis')})")
    for group in ((report.get("thermal") or {}).get("groups") or {}).values():
        for row in group.get("units") or []:
            part = design.part(row.get("designator"))
            if part is not None and part.thermal_class == "unknown" and row.get("thermal_class") not in (None, "unknown"):
                part.thermal_class = str(row["thermal_class"])
    for name, stack in (report.get("stacks") or {}).items():
        for slot in stack.get("slots") or []:
            part = design.part(slot.get("designator"))
            if part is not None:
                part.stack, part.position = name, int(slot["position"])
    # harnesses the configurator planned and the mission file does not list: units outside the stack, coaxial cables, inhibit lines
    listed = {h["id"] for h in design.harness}
    for row in report.get("harness") or []:
        if row.get("id") in listed or not row.get("unit"):
            continue
        basis = row.get("port_class_basis")
        note = row.get("text") or row.get("note") or dict(_REPORT_HARNESS_NOTE.get(basis, _REPORT_HARNESS_NOTE["planned"]))
        design.harness.append({"id": row["id"], "from": row.get("platform_end") or row.get("from") or _TO_ASSIGN, "to": row["unit"],
                               "port_class": row.get("port_class"), "note": note, "basis": basis, "source": REPORT_SOURCE})
    adapters = mass.get("adapters") or {}
    if adapters.get("count") and design.part("adapters") is None:
        design.parts.append(ResolvedPart(
            designator="adapters", part_id=None, name={"en": "In-stack adapters", "fr": "Adaptateurs dans l'empilement"}, category="adapter_board", kind="extra",
            quantity=int(adapters["count"]), mass=Quantity(float(adapters["each_g"]), "g", "assumed", REPORT_SOURCE),
            power_w={m: Quantity(0.0, "W", "assumed", REPORT_SOURCE) for m in design.modes}, thermal_class="T0"))


def _apply_override(part: ResolvedPart, entry: dict, modes: list[str], confidence: str, source: str | None) -> None:
    if "mass" in entry:
        part.mass = Quantity.parse(entry["mass"], "g", confidence, source)
    if "thermal_class" in entry:
        part.thermal_class = str(entry["thermal_class"])
    if "operating_c" in entry and entry["operating_c"] is not None:
        part.operating_c = [float(x) for x in entry["operating_c"]]
    if "quantity" in entry:
        part.quantity = int(entry["quantity"])
    if "u_faces" in entry:
        part.u_faces = float(entry["u_faces"])
    if "slot" in entry:
        part.slot = entry["slot"]
    default = entry.get("power_default_w")
    for mode in modes:
        given = (entry.get("power_w") or {}).get(mode, default)
        if given is not None and not part.power_w.get(mode, Quantity()).known:
            part.power_w[mode] = Quantity.parse(given, "W", confidence, source)
    unknown_modes = set(entry.get("power_w") or {}) - set(modes)
    if unknown_modes:
        raise ValueError(f"engineering file gives power for unknown modes {sorted(unknown_modes)} on {part.designator}")


def resolve(
    mission: str | Path | MissionProject,
    engineering: str | Path | dict | None = None,
    catalogue: Catalogue | None = None,
    lang: str | None = None,
    design_report: str | Path | dict | None = None,
) -> ResolvedDesign:
    """Build a :class:`ResolvedDesign` from a mission file, the catalogue and an optional engineering file.

    ``mission`` may also be a configurator design report (``gencube.design/1``): it carries the mission it was
    made from. ``design_report`` gives the report beside a mission file. The report fills values that the
    mission, the catalogue and the engineering file leave unknown; it never replaces a known value.
    """
    cat = catalogue or Catalogue(use_private=False)
    if isinstance(mission, (str, Path)) and file_schema(mission) == CONFIGURATOR_SCHEMA:
        if design_report is not None:
            raise ValueError("two design reports given: pass the mission file, or one design report")
        design_report = load_design_report(mission)
        embedded = design_report.get("mission_input")
        if not embedded:
            raise ValueError(f"{mission}: this design report does not carry its mission (mission_input); pass the mission file and add the report with --design")
        from gencube.core.io import validate

        mission = validate(cat._resolve_refs(embedded, "", set()), str(mission), "gencube.mission/1")
    if design_report is not None:
        design_report = load_design_report(design_report)
    if not isinstance(mission, MissionProject):
        mission = cat.load_file(mission, expect="gencube.mission/1") if _accepts_expect(cat) else cat.load_file(mission)
    if not isinstance(mission, MissionProject):
        raise ValueError("not a gencube.mission/1 file")
    eng = engineering if isinstance(engineering, dict) else load_engineering(engineering)
    if eng.get("mission") not in (None, mission.id):
        raise ValueError(f"engineering file is for mission {eng.get('mission')!r}, not {mission.id!r}")
    eng_prov = eng.get("provenance") or {}
    eng_conf = str(eng_prov.get("confidence") or "assumed")
    eng_source = (eng_prov.get("source") or {}).get("title") or "engineering file"
    lang = lang or mission.language
    modes = list(mission.operations.modes)

    def q(value) -> float | None:
        return None if value is None or value.value is None else float(value.value)

    design = ResolvedDesign(
        mission_id=mission.id,
        name=mission.identity.name,
        short_name=mission.identity.short_name,
        version=mission.identity.version,
        language=mission.language,
        description=mission.identity.description,
        size=str(mission.size),
        profile=mission.profile,
        orbit={
            "type": mission.orbit.type,
            "altitude_km": q(mission.orbit.altitude_km),
            "inclination_deg": q(mission.orbit.inclination_deg),
            "ltan": mission.orbit.ltan,
            "lifetime_years": q(mission.orbit.lifetime_years),
        },
        launch={
            "baseline": mission.launch.baseline,
            "provider": mission.launch.provider,
            "deployer": mission.launch.deployer,
            "route": mission.launch.qualification_route,
            "date": mission.launch.date,
        },
        initial_mode=mission.operations.initial_mode,
        harness=[{"id": h.id, "from": h.from_, "to": h.to, "port_class": str(h.port_class) if h.port_class else None, "note": h.note} for h in mission.harness],
        radio_plan=[{"id": r.id, "radio": r.radio, "direction": r.direction, "band": r.band, "status": r.status,
                     "frequency_mhz": q(r.frequency_mhz)} for r in mission.radio_plan],
        ground_stations=[{"name": g.name, "latitude_deg": g.latitude_deg, "longitude_deg": g.longitude_deg, "bands": list(g.bands)} for g in mission.ground_stations],
        regulatory={"route": mission.regulatory.route, "remote_sensing": mission.regulatory.remote_sensing,
                    "amateur_satellite_service": mission.regulatory.amateur_satellite_service},
    )
    for mode_id, mode in mission.operations.modes.items():
        duty = q(mode.duty)
        if duty is None:
            duty = ((eng.get("modes") or {}).get(mode_id) or {}).get("duty")
        design.modes[mode_id] = {"name": mode.name if mode.name is not None else mode_id, "duty": duty}
    unknown_modes = set(eng.get("modes") or {}) - set(modes)
    if unknown_modes:
        raise ValueError(f"engineering file names modes that the mission does not have: {sorted(unknown_modes)}")
    design.eclipse_mode = eng.get("eclipse_mode")

    # backbone pin current, for the battery bus check
    try:
        profile = cat.profile(mission.profile)
        pin = profile.electrical.pin_current_max if getattr(profile, "electrical", None) else None
        design.pin_current_a = Quantity.from_value(pin, "A", profile.provenance)
    except Exception:  # the profile model may change under stream A; unknown is a valid state
        design.pin_current_a = Quantity(unit="A")

    # catalogue parts
    for sel in mission.parts:
        record = cat.part(sel.part)
        default = record.provenance
        part = ResolvedPart(
            designator=sel.designator,
            part_id=record.id,
            name=f"{record.identity.vendor} {record.identity.model}",
            category=str(record.category),
            quantity=sel.quantity,
            mass=Quantity.from_value(record.mechanical.mass if record.mechanical else None, "g", default),
            thermal_class=str(record.thermal.thermal_class) if record.thermal else "unknown",
            stack=sel.stack,
            position=sel.position,
            slot=sel.slot,
            ports=sorted({str(p.port_class) for p in (record.ports or {}).values()}),
        )
        if record.thermal and record.thermal.operating and record.thermal.operating.known:
            part.operating_c = [record.thermal.operating.min, record.thermal.operating.max]
        for group, status in record.completeness:
            state = str(status.status)
            if state in ("missing", "partial"):
                for item in status.needs_upload or [None]:
                    part.missing.append(f"{group}: {item.item if item is not None else state}")
        for mode_id, mode in mission.operations.modes.items():
            if sel.designator in mode.power_w:
                part.power_w[mode_id] = Quantity.from_value(mode.power_w[sel.designator], "W")
            elif record.power and mode_id in record.power.loads:
                part.power_w[mode_id] = Quantity.from_value(record.power.loads[mode_id], "W", default)
        design.parts.append(part)

    # payload
    if mission.payload is not None:
        pl = mission.payload
        part = ResolvedPart(
            designator="payload", part_id=pl.part, name=pl.name, category="custom", kind="payload",
            mass=Quantity.from_value(pl.mass, "g"), thermal_class=str(pl.thermal_class),
            ports=[str(p) for p in pl.data_interfaces], slot="payload",
        )
        for mode_id, mode in mission.operations.modes.items():
            if "payload" in mode.power_w:
                part.power_w[mode_id] = Quantity.from_value(mode.power_w["payload"], "W")
        design.payload_ports = part.ports
        design.parts.append(part)

    # engineering file: overrides, then extra items (structure, panels, harness, antennas)
    for designator, entry in (eng.get("parts") or {}).items():
        part = design.part(designator)
        if part is None:
            raise ValueError(f"engineering file names designator {designator!r}, which the mission does not have")
        _apply_override(part, entry, modes, eng_conf, eng_source)
    for entry in eng.get("extras") or []:
        if design.part(entry["designator"]) is not None:
            raise ValueError(f"extras designator {entry['designator']!r} is already in the mission")
        part = ResolvedPart(designator=entry["designator"], part_id=None, name=_name(entry.get("name"), lang) or entry["designator"],
                            category=str(entry.get("category", "custom")), kind="extra")
        _apply_override(part, entry, modes, eng_conf, eng_source)
        design.parts.append(part)

    # configurator design report, when given: masses, powers and thermal classes as the configurator settled them
    if design_report is not None:
        _apply_design_report(design, design_report)

    design.panel_layout = eng.get("panel_layout")
    design.attitude = eng.get("attitude")
    design.battery_wh = Quantity.parse((eng.get("battery") or {}).get("capacity_wh"), "Wh", eng_conf, eng_source)
    design.radios = eng.get("radios") or {}
    design.data = eng.get("data") or {}
    design.ground = eng.get("ground") or {}
    design.shielding_mm_al = Quantity.parse(eng.get("shielding_mm_al"), "mm", eng_conf, eng_source)
    design.drag_cd = Quantity.parse((eng.get("drag") or {}).get("cd"), "", eng_conf, eng_source)
    design.stack_options = eng.get("stack") or {}
    design.notes = list(mission.notes) + list(eng.get("notes") or [])
    launch = eng.get("launch") or {}
    for key in ("provider", "date", "deployer"):
        if design.launch.get(key) is None and launch.get(key) is not None:
            design.launch[key] = launch[key]
    return design


def _accepts_expect(cat) -> bool:
    try:
        import inspect

        return "expect" in inspect.signature(cat.load_file).parameters
    except (TypeError, ValueError):
        return False
