"""Dimensioned SVG drawings of the mechanical adapter parts, written from the parametric definitions.

Standard library only, so the drawings can be regenerated without CadQuery. Hole positions are given
in a table (ordinate dimensioning from the board-frame origin). Labels are in English and French.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

from .data import material
from .parts import BracketPart, CageAssembly, PlatePart, Rect, reference_parts

STATUS = "UNBUILT, UNVERIFIED, NOT FOR FLIGHT / NON CONSTRUIT, NON VÉRIFIÉ, PAS POUR LE VOL"
LICENCE = "CERN-OHL-P-2.0"
DATE = "2026-12-15"
S = 4.0  # pixels per millimetre


class Svg:
    def __init__(self, width: float, height: float, title: str):
        self.w, self.h = width, height
        self.items: list[str] = [f"<title>{escape(title)}</title>",
                                 f'<rect x="0" y="0" width="{width:.0f}" height="{height:.0f}" fill="#ffffff"/>']

    def add(self, s: str) -> None:
        self.items.append(s)

    def line(self, x1, y1, x2, y2, cls="thin") -> None:
        self.add(f'<line class="{cls}" x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}"/>')

    def text(self, x, y, s, cls="txt", anchor="start", rotate: float | None = None) -> None:
        rot = f' transform="rotate({rotate:.0f} {x:.2f} {y:.2f})"' if rotate is not None else ""
        self.add(f'<text class="{cls}" x="{x:.2f}" y="{y:.2f}" text-anchor="{anchor}"{rot}>{escape(str(s))}</text>')

    def rect(self, x, y, w, h, r=0.0, cls="part") -> None:
        self.add(f'<rect class="{cls}" x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r:.2f}" ry="{r:.2f}"/>')

    def circle(self, x, y, r, cls="part") -> None:
        self.add(f'<circle class="{cls}" cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}"/>')

    def dim_h(self, x1, x2, y, label) -> None:
        """Horizontal dimension line between x1 and x2 at height y."""
        self.line(x1, y, x2, y, "dim")
        for x in (x1, x2):
            self.line(x, y - 5, x, y + 5, "dim")
        self.text((x1 + x2) / 2, y - 4, label, "dimtxt", "middle")

    def dim_v(self, x, y1, y2, label) -> None:
        self.line(x, y1, x, y2, "dim")
        for y in (y1, y2):
            self.line(x - 5, y, x + 5, y, "dim")
        self.text(x - 4, (y1 + y2) / 2, label, "dimtxt", "middle", rotate=-90)

    def render(self) -> str:
        style = ("<style>.part{fill:none;stroke:#111;stroke-width:1.4}.cut{fill:#f1f1f1;stroke:#111;stroke-width:1.2}"
                 ".ghost{fill:none;stroke:#888;stroke-width:0.8;stroke-dasharray:6 3}.boss{fill:#d9d9d9;stroke:#111;stroke-width:1.2}"
                 ".thin{stroke:#111;stroke-width:0.6}.centre{stroke:#111;stroke-width:0.5;stroke-dasharray:8 2 2 2}"
                 ".dim{stroke:#1a4d8f;stroke-width:0.7}.dimtxt{font:11px sans-serif;fill:#1a4d8f}"
                 ".txt{font:11px sans-serif;fill:#111}.small{font:9.5px sans-serif;fill:#111}.head{font:bold 13px sans-serif;fill:#111}"
                 ".status{font:bold 12px sans-serif;fill:#a11}.frame{fill:none;stroke:#111;stroke-width:1}</style>")
        body = "\n".join(self.items)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w:.0f}" height="{self.h:.0f}" viewBox="0 0 {self.w:.0f} {self.h:.0f}">\n'
                f"{style}\n{body}\n</svg>\n")


def _title_block(svg: Svg, part: Any, y: float, extra: list[str], scale: float = S) -> None:
    mat = material(getattr(part, "material", getattr(part, "spacer_material", "al6061-t6")))
    svg.rect(10, y, svg.w - 20, 112, 0, "frame")
    svg.text(18, y + 18, f"{part.title['en']} / {part.title['fr']}", "head")
    svg.text(18, y + 34, f"Part / Pièce : {part.part_id}")
    mass = f"{part.mass_g():.1f} g"
    if not isinstance(part, CageAssembly):
        mass += f" (6061-T6), {part.mass_g('al7075-t7351'):.1f} g (7075-T7351)"
    svg.text(18, y + 49, f"Material / Matière : {mat['name']['en']}   Mass estimate / Masse estimée : {mass}")
    svg.text(18, y + 64, f"Dimensions in mm, board frame; untoleranced design drawing / Cotes en mm, repère carte ; plan de conception non tolérancé.   Scale / Échelle {scale:g} px/mm")
    line, lines = "", []
    for item in extra:
        if len(line) + len(item) > 150:
            lines.append(line)
            line = ""
        line += item + "   "
    lines.append(line)
    for i, text in enumerate(lines[:2]):
        svg.text(18, y + 78 + 11 * i, text, "small")
    svg.text(18, y + 105, STATUS, "status")
    svg.text(svg.w - 18, y + 18, f"{LICENCE}   {DATE}", "txt", "end")
    svg.text(svg.w - 18, y + 34, "GenCube", "txt", "end")


def draw_plate(part: PlatePart) -> str:
    o = part.outline
    pad_l, pad_t = 90.0, 70.0
    table_w = 470.0
    plan_w, plan_h = o.w * S, o.h * S
    side_h = (part.thickness + max((b.height for b in part.bosses), default=0.0)) * S
    rows = len(part.holes) + len(part.bosses) + 2
    height = max(pad_t + plan_h + 70 + side_h + 60, pad_t + rows * 15 + 60) + 130
    width = pad_l + plan_w + 60 + table_w
    svg = Svg(width, height, f"{part.part_id} drawing")

    def X(x):  # noqa: N802
        return pad_l + (x - o.x0) * S

    def Y(y):  # noqa: N802
        return pad_t + (o.y1 - y) * S

    svg.text(pad_l, 24, "Plan view from above (+z) / Vue de dessus (+z)", "head")
    svg.rect(X(o.x0), Y(o.y1), plan_w, plan_h, o.r * S, "part")
    for g in part.ghost:
        svg.rect(X(g.x0), Y(g.y1), g.w * S, g.h * S, g.r * S, "ghost")
        svg.text(X((g.x0 + g.x1) / 2), Y(g.y0) - 4, g.label, "small", "middle")
    for c in part.cutouts:
        svg.rect(X(c.x0), Y(c.y1), c.w * S, c.h * S, c.r * S, "cut")
        svg.text(X((c.x0 + c.x1) / 2), Y((c.y0 + c.y1) / 2), f"{c.label} {c.w:.2f} x {c.h:.2f} R{c.r:g}", "small", "middle")
        svg.text(X((c.x0 + c.x1) / 2), Y((c.y0 + c.y1) / 2) + 12, f"x {c.x0:.2f}..{c.x1:.2f}  y {c.y0:.2f}..{c.y1:.2f}", "small", "middle")
    for b in part.bosses:
        svg.rect(X(b.x0), Y(b.y1), (b.x1 - b.x0) * S, (b.y1 - b.y0) * S, 0, "boss")
        svg.line(X(b.x0) - 6, Y(b.hole_y), X(b.x1) + 6, Y(b.hole_y), "centre")
        svg.text(X(b.x0) + (-8 if b.x0 < o.x0 + 1 else (b.x1 - b.x0) * S + 8), Y(b.y1) - 3, b.label, "small", "end" if b.x0 < o.x0 + 1 else "start")
    for h in part.holes:
        svg.circle(X(h.x), Y(h.y), h.d / 2 * S, "part")
        k = h.d / 2 * S + 5
        svg.line(X(h.x) - k, Y(h.y), X(h.x) + k, Y(h.y), "centre")
        svg.line(X(h.x), Y(h.y) - k, X(h.x), Y(h.y) + k, "centre")
        svg.text(X(h.x) + k, Y(h.y) - k + 4, h.label, "small")
    # origin of the board frame
    if o.x0 <= 0 <= o.x1 and o.y0 <= 0 <= o.y1:
        svg.line(X(0) - 10, Y(0), X(0) + 22, Y(0), "dim")
        svg.line(X(0), Y(0) + 10, X(0), Y(0) - 22, "dim")
        svg.text(X(0) + 24, Y(0) + 4, "x", "dimtxt")
        svg.text(X(0) - 3, Y(0) - 25, "y", "dimtxt")
        svg.text(X(0) + 5, Y(0) + 13, "0,0", "dimtxt")
    # overall dimensions
    svg.dim_h(X(o.x0), X(o.x1), Y(o.y1) - 18, f"{o.w:.2f}  (x {o.x0:.2f} .. {o.x1:.2f})")
    svg.dim_v(X(o.x0) - 30, Y(o.y1), Y(o.y0), f"{o.h:.2f}  (y {o.y0:.2f} .. {o.y1:.2f})")
    svg.text(X(o.x1) - 4, Y(o.y0) - 5, f"R{o.r:g}", "small", "end")
    # side view
    sy = pad_t + plan_h + 70
    svg.text(pad_l, sy - 12, "Edge view from -y / Vue de chant depuis -y", "head")
    base = sy + side_h
    svg.rect(X(o.x0), base - part.thickness * S, plan_w, part.thickness * S, 0, "part")
    for b in part.bosses:
        svg.rect(X(b.x0), base - (part.thickness + b.height) * S, (b.x1 - b.x0) * S, b.height * S, 0, "boss")
    svg.dim_v(X(o.x1) + 22, base - part.thickness * S, base, f"{part.thickness:g}")
    if part.bosses:
        b = part.bosses[0]
        svg.dim_v(X(o.x0) - 30, base - (part.thickness + b.height) * S, base - part.thickness * S, f"{b.height:g}")
        svg.text(X(o.x0), base + 16, f"Block / Bloc {b.x1 - b.x0:.2f} x {b.y1 - b.y0:.2f} x {b.height:g}; {b.thread} thread along x through the block, axis {b.height / 2:g} above the plate / filetage {b.thread} selon x, axe à {b.height / 2:g} au-dessus de la plaque", "small")
    # hole table
    tx = pad_l + plan_w + 50
    ty = pad_t
    svg.text(tx, ty - 8, "Hole table / Tableau des trous", "head")
    cols = [0, 48, 108, 168, 212]
    for cx, name in zip(cols, ("id", "x", "y", "dia.", "use / emploi (confidence / confiance)")):
        svg.text(tx + cx, ty + 10, name, "small")
    svg.line(tx, ty + 14, tx + table_w - 10, ty + 14, "thin")
    row = ty + 28
    for h in part.holes:
        use = f"{h.purpose} {h.kind} {h.thread}".strip() + f" ({h.confidence})"
        for cx, v in zip(cols, (h.label, f"{h.x:.3f}", f"{h.y:.3f}", f"{h.d:g}", use)):
            svg.text(tx + cx, row, v, "small")
        row += 15
    for b in part.bosses:
        for cx, v in zip(cols, (b.label, f"{b.x0:.2f}..{b.x1:.2f}", f"{b.hole_y:.2f}", f"{b.hole_d:g}", f"block, {b.thread} tapped along x (assumed)")):
            svg.text(tx + cx, row, v, "small")
        row += 15
    extra = [f"{k}={v}" for k, v in part.parameters.items() if v is not None and not isinstance(v, (list, dict))][:7]
    if part.placeholder:
        extra.append("PLACEHOLDER INTERFACE PATTERN / MOTIF D'INTERFACE PROVISOIRE")
    _title_block(svg, part, height - 122, extra)
    return svg.render()


def draw_bracket(part: BracketPart) -> str:
    w, t = part.width, part.thickness
    s = 9.0
    width, height = 1000.0, 540.0
    svg = Svg(width, height, f"{part.part_id} drawing")
    # developed view: leg A below the bend line, leg B above it
    x0, ybend = 120.0, 240.0
    svg.text(x0 - 60, 24, "Developed view: leg B above the bend line, leg A below / Vue développée : aile B au-dessus de la ligne de pliage, aile A au-dessous", "head")
    svg.rect(x0, ybend - part.leg_b * s, w * s, part.leg_b * s, 0, "part")
    svg.rect(x0, ybend, w * s, part.leg_a * s, 0, "part")
    svg.line(x0 - 10, ybend, x0 + w * s + 10, ybend, "centre")
    cxl = x0 + w * s / 2
    for h in part.holes_b:
        svg.circle(cxl + h.x * s, ybend - h.y * s, h.d / 2 * s, "part")
        svg.text(cxl + h.x * s + h.d / 2 * s + 3, ybend - h.y * s - 3, h.label, "small")
    for h in part.holes_a:
        svg.circle(cxl + h.x * s, ybend + h.y * s, h.d / 2 * s, "part")
        svg.text(cxl + h.x * s + h.d / 2 * s + 3, ybend + h.y * s - 3, h.label, "small")
    svg.dim_h(x0, x0 + w * s, ybend - part.leg_b * s - 14, f"{w:g}")
    svg.dim_v(x0 - 24, ybend - part.leg_b * s, ybend, f"B {part.leg_b:g}")
    svg.dim_v(x0 - 24, ybend, ybend + part.leg_a * s, f"A {part.leg_a:g}")
    # profile
    px, py = 420.0, 300.0
    svg.text(px - 30, 70, "Profile / Profil", "head")
    svg.rect(px, py - t * s, part.leg_a * s, t * s, 0, "part")
    svg.rect(px, py - part.leg_b * s, t * s, part.leg_b * s, 0, "part")
    svg.dim_h(px, px + part.leg_a * s, py + 22, f"{part.leg_a:g}")
    svg.dim_v(px - 22, py - part.leg_b * s, py, f"{part.leg_b:g}")
    svg.text(px + part.leg_a * s + 8, py - t * s / 2 + 4, f"t = {t:g}", "dimtxt")
    # table
    tx, ty = 620.0, 90.0
    svg.text(tx, ty - 8, "Hole table / Tableau des trous", "head")
    svg.text(tx, ty + 10, "id   across / travers   along leg / le long de l'aile   dia.", "small")
    row = ty + 26
    for leg, holes in (("A", part.holes_a), ("B", part.holes_b)):
        for h in holes:
            svg.text(tx, row, f"{h.label}   {h.x:+.2f}   {h.y:.2f} ({leg})   {h.d:g}   {h.thread} {h.kind} ({h.confidence})", "small")
            row += 15
    svg.text(tx, row + 10, "Across: from the centre line. Along: from the outer face", "small")
    svg.text(tx, row + 23, "of the bend. / Travers : depuis l'axe. Le long : depuis", "small")
    svg.text(tx, row + 36, "la face extérieure du pli.", "small")
    extra = [f"pad area / surface de contact B = {part.pad_area_cm2:.2f} cm2"]
    if part.placeholder:
        extra.append("PLACEHOLDER PANEL PATTERN / MOTIF DE PANNEAU PROVISOIRE")
    _title_block(svg, part, height - 122, extra, s)
    return svg.render()


def draw_cage(part: CageAssembly) -> str:
    s = 5.0
    from .data import load

    bx, by = load("cage")["board"]["outline_mm"]
    width = 1100.0
    elev_h = part.rod_length * s
    height = 90 + elev_h + 40 + 134
    svg = Svg(width, max(height, 90 + by * 2.6 + 170), f"{part.part_id} drawing")
    x0, ytop = 110.0, 60.0
    svg.text(x0 - 60, 24, "Elevation from -y (boards shown for reference) / Élévation depuis -y (cartes montrées pour référence)", "head")

    def Z(z):  # noqa: N802  z above the inner face of the lower end adapter
        return ytop + (part.stack_length + part.end_plate_thickness + part.nut_height + part.rod_protrusion - z) * s

    xs = sorted(x for x, y in part.holes if y == min(yy for _, yy in part.holes))  # the two rods nearest the viewer
    # end adapters
    for z0 in (-part.end_plate_thickness, part.stack_length):
        svg.rect(x0 - 3 * s, Z(z0 + part.end_plate_thickness), (bx + 6) * s, part.end_plate_thickness * s, 0, "boss")
    for x in xs:
        svg.rect(x0 + (x - 1.5) * s, Z(part.rod_length - part.end_plate_thickness), 3 * s, part.rod_length * s, 0, "part")
    for x in (xs[0], xs[-1]):
        z = 0.0
        for length in part.spacer_lengths:
            svg.rect(x0 + (x - part.spacer_od / 2) * s, Z(z + length), part.spacer_od * s, length * s, 0, "cut")
            z += length + part.board_thickness
        svg.rect(x0 + (x - part.nut_af / 2) * s, Z(part.stack_length + part.end_plate_thickness + part.nut_height), part.nut_af * s, part.nut_height * s, 0, "boss")
    for z in part.board_z:
        svg.rect(x0, Z(z + part.board_thickness), bx * s, part.board_thickness * s, 0, "ghost")
    dx = x0 + (bx + 6) * s + 28
    svg.dim_v(dx, Z(part.stack_length), Z(0), f"stack length / longueur d'empilement {part.stack_length:.1f}")
    svg.dim_v(dx + 34, Z(part.rod_length - part.end_plate_thickness), Z(-part.end_plate_thickness), f"rod / tige {part.rod_length:.1f}")
    if part.boards > 1:
        svg.dim_v(x0 - 40, Z(part.board_z[1]), Z(part.board_z[0]), f"pitch / pas {part.pitch:g}")
    svg.dim_v(x0 - 72, Z(part.first_gap), Z(0), f"{part.first_gap:g}")
    svg.dim_v(x0 - 72, Z(part.stack_length), Z(part.stack_length - part.last_gap), f"{part.last_gap:g}")
    # plan of the hole pattern
    px, py, ps = 700.0, 70.0, 2.6
    svg.text(px, py - 16, "Hole pattern / Motif de trous (PC/104)", "head")
    svg.rect(px, py, bx * ps, by * ps, 1.2 * ps, "ghost")
    for i, (x, y) in enumerate(part.holes):
        cx, cy = px + x * ps, py + (by - y) * ps
        svg.circle(cx, cy, part.spacer_od / 2 * ps, "cut")
        svg.circle(cx, cy, 1.6 * ps, "part")
        svg.text(cx + 10, cy + (16 if y < by / 2 else -8), f"C{i + 1} ({x:g}, {y:g})", "small", "start" if x < bx / 2 else "end")
    svg.text(px, py + by * ps + 16, f"Board / Carte {bx:g} x {by:g}; holes / trous 3.2; spacer / entretoise {part.spacer_od:g} x {part.spacer_bore:g}", "small")
    svg.text(px, py + by * ps + 30, "Connector edge at the top (y = 95.89) / Bord connecteur en haut", "small")
    row = py + by * ps + 52
    svg.text(px, row, "Bill of materials / Nomenclature", "head")
    for r in part.bill_of_materials():
        row += 15
        svg.text(px, row, f"{r['quantity']} x {r['description'].split(' (')[0]}: {r['mass_each_g']} g", "small")
    _title_block(svg, part, svg.h - 122, [f"boards / cartes = {part.boards}", f"spacer between boards / entretoise entre cartes = {part.pitch - part.board_thickness:g}",
                                          "lower rod end thread-locked in the tapped end adapter, nut with locking feature at the upper end / bas de tige freiné dans l'adaptateur taraudé, écrou freiné en haut"], s)
    return svg.render()


def draw(part: Any) -> str:
    if isinstance(part, PlatePart):
        return draw_plate(part)
    if isinstance(part, BracketPart):
        return draw_bracket(part)
    if isinstance(part, CageAssembly):
        return draw_cage(part)
    raise TypeError(f"no drawing for {type(part).__name__}")


def write_all(folder: Path) -> list[Path]:
    folder.mkdir(parents=True, exist_ok=True)
    out = []
    for part in reference_parts():
        path = folder / f"{part.part_id}.svg"
        path.write_text(draw(part), encoding="utf-8")
        out.append(path)
    return out
