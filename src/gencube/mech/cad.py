"""CadQuery models of the mechanical adapter parts and STEP export.

CadQuery is an extra dependency and is imported only here, when a model is built.
Status of every model: unbuilt, unverified, not for flight.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .parts import BracketPart, CageAssembly, PlatePart, Rect, reference_parts


def _cq():
    import cadquery as cq  # lazy: optional dependency

    return cq


def _rect_solid(cq, r: Rect, z0: float, height: float):
    solid = cq.Workplane("XY").workplane(offset=z0).center((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2).rect(r.w, r.h).extrude(height)
    if r.r > 0:
        solid = solid.edges("|Z").fillet(r.r)
    return solid


def build_plate(part: PlatePart):
    """Solid of a plate part: outline, cut-outs, vertical holes, edge blocks with their tapped holes along x."""
    cq = _cq()
    t = part.thickness
    body = _rect_solid(cq, part.outline, 0.0, t)
    for c in part.cutouts:
        body = body.cut(_rect_solid(cq, c, -1.0, t + 2.0))
    for b in part.bosses:
        body = body.union(cq.Workplane("XY").workplane(offset=t).center((b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2)
                          .rect(b.x1 - b.x0, b.y1 - b.y0).extrude(b.height))
    for h in part.holes:
        body = body.cut(cq.Workplane("XY").workplane(offset=-1.0).center(h.x, h.y).circle(h.d / 2).extrude(t + 2.0))
    for b in part.bosses:
        drill = cq.Workplane("YZ").workplane(offset=b.x0 - 0.5).center(b.hole_y, t + b.height / 2).circle(b.hole_d / 2).extrude(b.x1 - b.x0 + 1.0)
        body = body.cut(drill)
    return body


def build_bracket(part: BracketPart):
    """L bracket: leg A in the XY plane (y from the bend), leg B up the XZ plane at y = 0."""
    cq = _cq()
    w, t = part.width, part.thickness
    leg_a = cq.Workplane("XY").center(0, part.leg_a / 2).rect(w, part.leg_a).extrude(t)
    leg_b = cq.Workplane("XY").workplane(offset=t).center(0, t / 2).rect(w, t).extrude(part.leg_b - t)
    body = leg_a.union(leg_b)
    for h in part.holes_a:
        body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(h.x, h.y).circle(h.d / 2).extrude(t + 2))
    for h in part.holes_b:
        # leg B: hole axis along y, at height h.y above the underside
        body = body.cut(cq.Workplane("XZ").workplane(offset=-t - 1).center(h.x, h.y).circle(h.d / 2).extrude(t + 2))
    return body


def build_cage(part: CageAssembly, with_boards: bool = True):
    """Rods, spacers and nuts of the cage as one compound; boards as thin reference plates."""
    cq = _cq()
    asm = cq.Assembly(name=part.part_id)
    z_rod0 = -part.end_plate_thickness
    for i, (x, y) in enumerate(part.holes):
        rod = cq.Workplane("XY").workplane(offset=z_rod0).center(x, y).circle(part.rod_d / 2).extrude(part.rod_length)
        asm.add(rod, name=f"rod{i + 1}", color=cq.Color(0.6, 0.6, 0.65))
        z = 0.0
        for j, length in enumerate(part.spacer_lengths):
            sp = cq.Workplane("XY").workplane(offset=z).center(x, y).circle(part.spacer_od / 2).circle(part.spacer_bore / 2).extrude(length)
            asm.add(sp, name=f"spacer{i + 1}_{j + 1}", color=cq.Color(0.8, 0.8, 0.5))
            z += length + part.board_thickness
        nut_z = part.stack_length + part.end_plate_thickness
        nut = cq.Workplane("XY").workplane(offset=nut_z).center(x, y).polygon(6, part.nut_af / 0.8660254).circle(part.rod_d / 2).extrude(part.nut_height)
        asm.add(nut, name=f"nut{i + 1}", color=cq.Color(0.5, 0.5, 0.55))
    if with_boards:
        from .data import load

        bx, by = load("cage")["board"]["outline_mm"]
        for k, z in enumerate(part.board_z):
            board = cq.Workplane("XY").workplane(offset=z).center(bx / 2, by / 2).rect(bx, by).extrude(part.board_thickness)
            for (x, y) in part.holes:
                board = board.cut(cq.Workplane("XY").workplane(offset=z - 1).center(x, y).circle(1.6).extrude(part.board_thickness + 2))
            asm.add(board, name=f"board{k + 1}_reference", color=cq.Color(0.1, 0.5, 0.2))
    return asm


def build(part: Any):
    if isinstance(part, PlatePart):
        return build_plate(part)
    if isinstance(part, BracketPart):
        return build_bracket(part)
    if isinstance(part, CageAssembly):
        return build_cage(part)
    raise TypeError(f"no CAD builder for {type(part).__name__}")


def volume_mm3(part: Any) -> float:
    """Volume of the CadQuery solid, for comparison with the closed-form volume of the definition."""
    cq = _cq()
    if isinstance(part, CageAssembly):
        asm = build_cage(part, with_boards=False)
        return float(sum(child.obj.val().Volume() for child in asm.children))
    return float(build(part).val().Volume())


def export_step(part: Any, folder: Path) -> Path:
    cq = _cq()
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{part.part_id}.step"
    model = build(part)
    if isinstance(part, CageAssembly):
        model.export(str(path))
    else:
        cq.exporters.export(model, str(path))
    _stamp(path)
    return path


def _stamp(path: Path) -> None:
    """Make the file reproducible and marked: fixed time stamp, status and licence in the STEP header description."""
    import re

    text = path.read_text(encoding="utf-8", errors="replace")
    text = re.sub(r"FILE_DESCRIPTION\(\('[^']*'\)", "FILE_DESCRIPTION(('GenCube open-hardware design, CERN-OHL-P-2.0. Unbuilt, unverified, not for flight.')", text, count=1)
    text = re.sub(r"(FILE_NAME\('[^']*',')[^']*(')", r"\g<1>2026-12-15T00:00:00\g<2>", text, count=1)
    path.write_text(text, encoding="utf-8")


def export_all(folder: Path) -> list[Path]:
    return [export_step(p, folder) for p in reference_parts()]
