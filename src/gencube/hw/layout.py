"""Placement of every footprint of a board on its outline: the common input of the SVG drawing and the KiCad file.

Coordinates are millimetres from the lower left corner of the board, y upward. For a blank that is the
profile's own frame (origin at the corner away from the stack connector). Footprints are placeholders:
a pad at each contact centre, to be replaced by the maker's land pattern at layout.

Nothing here is routed. The link fields are packed on a plain grid to show that the positions fit the free area.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .check import stack_pad_positions
from .model import Board, BoardError

PITCH = 2.54


@dataclass
class Pad:
    name: str
    x: float
    y: float
    w: float
    h: float
    kind: str = "smd"          # smd | thru | npth
    drill: float = 0.0
    node: str | None = None    # board node the pad belongs to


@dataclass
class Footprint:
    ref: str
    value: str
    kind: str                  # stack | link | part | connector | hole
    face: str
    x: float
    y: float
    pads: list[Pad] = field(default_factory=list)
    size: tuple[float, float] = (1.0, 1.0)
    source: str | None = None  # id in the board description
    group: str | None = None


@dataclass
class FieldBox:
    id: str
    face: str
    x0: float
    y0: float
    x1: float
    y1: float
    count: int
    label: str


@dataclass
class Layout:
    board: Board
    outline: tuple[float, float]
    footprints: list[Footprint]
    fields: list[FieldBox]
    holes: list[tuple[float, float, float, str | None]]
    slots: dict[str, tuple[float, float]]
    area_use: dict[str, dict[str, float]]


LINK_SHAPES = {
    # part key: (pad w, pad h, pad separation, kind, drill)
    "sj_open": (0.6, 0.45, 0.65, "smd", 0.0),
    "sj_closed": (0.6, 0.45, 0.65, "smd", 0.0),
    "sj_open_wide": (1.0, 0.6, 0.9, "smd", 0.0),
    "link_power_closed": (1.6, 0.9, 2.2, "smd", 0.0),
    "shunt_jumper": (1.7, 1.7, 2.54, "thru", 1.0),
    "heavy_link": (2.6, 2.6, 5.08, "thru", 1.3),
}


def _link_footprint(board: Board, ref: str, link, x: float, y: float, face: str) -> Footprint:
    w, h, sep, kind, drill = LINK_SHAPES.get(link.part or "sj_open", LINK_SHAPES["sj_open"])
    pads = [Pad("1", 0.0, sep / 2, w, h, kind, drill, link.a), Pad("2", 0.0, -sep / 2, w, h, kind, drill, link.b)]
    return Footprint(ref, link.id, "link", face, x, y, pads, (max(w, 1.0), sep + h), link.id, link.group)


def _row_footprint(ref: str, value: str, kind: str, face: str, x: float, y: float, pins: dict[str, str],
                   pitch: float, pad: tuple[float, float], pad_kind: str, drill: float, source: str) -> Footprint:
    pads = [Pad(name, i * pitch, 0.0, pad[0], pad[1], pad_kind, drill, node) for i, (name, node) in enumerate(pins.items())]
    return Footprint(ref, value, kind, face, x, y, pads, ((len(pins) - 1) * pitch + pad[0] + 1.0, pad[1] + 1.0), source)


class _Packer:
    """Fill a rectangle row by row with equal cells."""

    def __init__(self, x0: float, x1: float, y0: float, y1: float):
        self.x0, self.x1, self.y0, self.y1 = x0, x1, y0, y1
        self.y = y1                      # fill from the top down

    def take(self, count: int, cell: tuple[float, float]) -> tuple[list[tuple[float, float]], tuple[float, float, float, float]]:
        per_row = int((self.x1 - self.x0) // cell[0])
        rows = -(-count // per_row)
        top = self.y
        bottom = top - rows * cell[1]
        if bottom < self.y0 - 1e-9:
            raise BoardError(f"link field of {count} positions does not fit: needs {rows * cell[1]:.1f} mm, {top - self.y0:.1f} mm left")
        points = [(self.x0 + (i % per_row + 0.5) * cell[0], top - (i // per_row + 0.5) * cell[1]) for i in range(count)]
        self.y = bottom - 0.6
        return points, (self.x0, bottom, self.x0 + min(count, per_row) * cell[0], top)

    @property
    def used(self) -> float:
        return (self.y1 - self.y) * (self.x1 - self.x0)

    @property
    def area(self) -> float:
        return (self.y1 - self.y0) * (self.x1 - self.x0)


def link_refs(board: Board) -> dict[str, str]:
    """Reference designator of every link position: JP1.. in the order of the description."""
    return {lid: f"JP{i + 1}" for i, lid in enumerate(board.links)}


def part_refs(board: Board) -> dict[str, str]:
    return {pid: pid.replace("_", "") if pid.replace("_", "").isalnum() else pid for pid in board.parts}


def layout(board: Board) -> Layout:
    return _layout_blank(board) if board.kind == "adapter_blank" else _layout_bench(board)


def _stack_footprint(conn, ox: float, oy: float, smd: bool) -> Footprint:
    pos = stack_pad_positions()
    x0, y0 = pos["H1-1"]
    pads = []
    for pin in conn.pins:
        px, py = pos[pin]
        if smd:
            pads.append(Pad(pin, px - x0, py - y0, 1.0, 1.6, "smd", 0.0, conn.node(pin)))
        else:
            pads.append(Pad(pin, px - x0, py - y0, 1.524, 1.524, "thru", 1.0, conn.node(pin)))
    return Footprint(conn.id, conn.part or "stack", "stack", conn.face, ox + x0, oy + y0, pads, (25 * PITCH + 2.54, 3 * PITCH + 2.54), conn.id)


def _layout_blank(board: Board) -> Layout:
    mech = board.profile.mechanical
    w, h = mech.outline_mm
    fps: list[Footprint] = []
    fields: list[FieldBox] = []
    holes = [(hole.x, hole.y, mech.hole_diameter_mm, None) for hole in mech.holes]
    refs = link_refs(board)
    for conn in board.stack_connectors():
        fps.append(_stack_footprint(conn, 0.0, 0.0, smd=True))
    for conn in board.connectors.values():
        if conn.kind == "harness":
            x, y = conn.at or (10.0, 5.0)
            pins = {p: conn.node(p) for p in conn.pins}
            fps.append(_row_footprint(conn.id, conn.part or "harness", "connector", conn.face, x, y, pins, 1.25, (0.7, 1.8), "smd", 0.0, conn.id))
    area = board.mechanical.get("link_area") or {"x": [4.0, 86.0], "y": [10.0, 77.0]}
    packers = {face: _Packer(area["x"][0], area["x"][1], area["y"][0], area["y"][1]) for face in ("top", "bottom")}
    placed: set[str] = set()
    for fid, info in board.fields.items():
        group = info["group"]
        links = [l for l in board.links.values() if l.id.startswith(fid + ".")]
        if not links:
            continue
        face = info.get("face", "top")
        cell = tuple(info.get("cell_mm") or (1.2, 1.5))
        points, box = packers[face].take(len(links), cell)
        for link, (x, y) in zip(links, points):
            fps.append(_link_footprint(board, refs[link.id], link, x, y, face))
            placed.add(link.id)
        fields.append(FieldBox(fid, face, *box, len(links), f"{fid} ({group}): {len(links)}"))
    rest = [l for l in board.links.values() if l.id not in placed]
    if rest:
        points, box = packers["top"].take(len(rest), (1.6, 1.8))
        for link, (x, y) in zip(rest, points):
            fps.append(_link_footprint(board, refs[link.id], link, x, y, "top"))
        fields.append(FieldBox("MISC", "top", *box, len(rest), f"harness power, taps, terminator: {len(rest)}"))
    x = 40.0
    for pid, part in board.parts.items():
        fps.append(_row_footprint(part_refs(board)[pid], part.part or pid, "part", "top", x, area["y"][0] - 1.6, dict(part.pins), 1.6, (0.9, 1.2), "smd", 0.0, pid))
        x += 1.6 * len(part.pins) + 2.0
    use = {face: {"used_mm2": round(p.used, 1), "area_mm2": round(p.area, 1), "fraction": round(p.used / p.area, 3)} for face, p in packers.items()}
    return Layout(board, (w, h), fps, fields, holes, {}, use)


def _layout_bench(board: Board) -> Layout:
    mech = board.profile.mechanical
    w, h = board.mechanical["outline_mm"]
    slots = {s: tuple(o) for s, o in board.mechanical["slot_origins"].items()}
    fps: list[Footprint] = []
    fields: list[FieldBox] = []
    holes: list[tuple[float, float, float, str | None]] = []
    refs = link_refs(board)
    pos = stack_pad_positions()
    placed_links: set[str] = set()
    placed_parts: set[str] = set()
    placed_conns: set[str] = set()
    for slot, (ox, oy) in slots.items():
        n = slot[1:]
        conn = next(c for c in board.stack_connectors() if c.slot == slot)
        fps.append(_stack_footprint(conn, ox, oy, smd=False))
        placed_conns.add(conn.id)
        for i, hole in enumerate(mech.holes):
            holes.append((ox + hole.x, oy + hole.y, mech.hole_diameter_mm, f"MH{n}.H{i + 1}"))
        mh = board.connectors.get(f"MH{n}")
        if mh:
            pads = [Pad(f"H{i + 1}", hole.x, hole.y, 6.0, 6.0, "thru", mech.hole_diameter_mm, mh.node(f"H{i + 1}")) for i, hole in enumerate(mech.holes)]
            pads.append(Pad("TP", 45.0, 100.0, 1.7, 1.7, "thru", 1.0, mh.node("TP")))
            fps.append(Footprint(mh.id, mh.part or "standoff", "connector", "top", ox, oy, pads, (90.0, 96.0), mh.id))
            placed_conns.add(mh.id)
        pf = board.connectors.get(f"PF{n}")
        if pf:
            dy = 20.32                           # patch field rows start 20.32 mm above the socket rows, same columns
            pads = [Pad(pin, pos[pin][0] - pos["H1-1"][0], pos[pin][1] - pos["H1-1"][1], 1.7, 1.7, "thru", 1.0, pf.node(pin)) for pin in pf.pins]
            fps.append(Footprint(pf.id, pf.part or "patch", "connector", "top", ox + pos["H1-1"][0], oy + pos["H1-1"][1] + dy, pads, (66.0, 10.2), pf.id))
            placed_conns.add(pf.id)
            fields.append(FieldBox(pf.id, "top", ox + 12.5, oy + 102.2, ox + 79.0, oy + 112.6, len(pf.pins), f"{pf.id}: patch field, {len(pf.pins)} posts"))
        core_links = [l for l in board.links.values() if l.id.startswith(f"CJ{n}.")]
        for link in core_links:
            pin = link.id.split(".", 1)[1]
            px = pos[pin][0]
            row = {83.185: 0, 85.725: 1, 88.265: 2, 90.805: 3}[pos[pin][1]]
            fps.append(_link_footprint(board, refs[link.id], link, ox + px, oy + 117.0 + row * 4.6, "top"))
            placed_links.add(link.id)
        fields.append(FieldBox(f"CJ{n}", "top", ox + 12.5, oy + 114.5, ox + 79.0, oy + 134.0, len(core_links), f"CJ{n}: core links, {len(core_links)}"))
        pr = board.connectors.get(f"PR{n}")
        if pr:
            fps.append(_row_footprint(pr.id, pr.part or "patch", "connector", "top", ox + 92.0, oy + 104.0, {p: pr.node(p) for p in pr.pins}, PITCH, (1.7, 1.7), "thru", 1.0, pr.id))
            placed_conns.add(pr.id)
        y = oy + 138.0
        x = ox + 6.0
        for pid, part in board.parts.items():
            if part.slot == slot:
                fps.append(_row_footprint(part_refs(board)[pid], part.part or pid, "part", "top", x, y, dict(part.pins), 1.6, (0.9, 1.2), "smd", 0.0, pid))
                placed_parts.add(pid)
                x += 1.6 * len(part.pins) + 2.4
                if x > ox + 100.0:
                    x, y = ox + 6.0, y + 4.0
        x = ox + 92.0
        y = oy + 112.0
        for link in board.links.values():
            if link.slot == slot and link.id not in placed_links:
                fps.append(_link_footprint(board, refs[link.id], link, x, y, "top"))
                placed_links.add(link.id)
                x += 6.0
                if x > ox + 118.0:
                    x, y = ox + 92.0, y + 8.0
    for conn in board.connectors.values():
        if conn.id in placed_conns:
            continue
        x, y = conn.at or (10.0, 10.0)
        pitch = PITCH if conn.kind in ("patch", "test") else 5.08 if conn.kind in ("power_in", "bond") else 3.5
        fps.append(_row_footprint(conn.id, conn.part or conn.kind, "connector", "top", x, y, {p: conn.node(p) for p in conn.pins}, pitch, (1.7, 1.7), "thru", 1.0, conn.id))
    x, y = 20.0, 172.0
    for pid, part in board.parts.items():
        if pid in placed_parts:
            continue
        fps.append(_row_footprint(part_refs(board)[pid], part.part or pid, "part", "top", x, y, dict(part.pins), 2.0, (1.0, 1.4), "smd", 0.0, pid))
        x += 2.0 * len(part.pins) + 4.0
    x, y = 20.0, 14.0
    for link in board.links.values():
        if link.id in placed_links:
            continue
        fps.append(_link_footprint(board, refs[link.id], link, x, y, "top"))
        x += 7.0
    return Layout(board, (w, h), fps, fields, holes, slots, {})


def height_budget(board: Board) -> dict[str, Any]:
    """Stack height taken by an in-stack blank, from the values in the description. Unknown bodies use the stated estimate."""
    hgt = board.mechanical.get("height") or {}

    def val(key: str) -> tuple[float, bool]:
        item = hgt[key]
        if item.get("value") is None:
            return float(item["estimate"]), False
        return float(item["value"]), True

    lower_socket, k1 = val("lower_socket_body")
    header_body, k2 = val("header_body")
    brd, k3 = val("board")
    socket_body, k4 = val("socket_body")
    tail, k5 = val("upper_tail_below_board")
    ins_max, k6 = val("socket_insertion_max")
    post, k7 = val("header_post")
    gap_above = max(tail - ins_max, 0.0)          # the board above cannot sit lower than this over the socket
    blank_bottom = lower_socket + header_body
    total = blank_bottom + brd + socket_body + gap_above + brd      # lower board top face to upper board top face
    known = all((k1, k2, k3, k4, k5, k6, k7))
    return {
        "rows": [
            ("lower_socket_body", lower_socket, k1), ("header_body", header_body, k2), ("blank_board", brd, k3),
            ("socket_body", socket_body, k4), ("gap_to_upper_board", round(gap_above, 2), k5 and k6), ("upper_board", brd, k3),
        ],
        "pitch_with_blank_mm": round(total, 2),
        "all_values_known": known,
        "lower_insertion_mm": post,
        "lower_insertion_ok": hgt["lower_insertion_min"]["value"] <= post <= hgt["lower_insertion_max"]["value"],
        "upper_insertion_mm": ins_max,
        "candidates_pitch_mm": list(board.profile.board_pitch.candidates),
        "extra_over_pitch_mm": {str(p): round(total - float(p), 2) for p in board.profile.board_pitch.candidates},
    }


#: Board description of each adapter blank kind (core vocabulary ``AdapterBlank``).
BLANK_BOARD = {"load_board": "gc-blank-load", "power_system": "gc-blank-power", "computer": "gc-blank-computer"}


def adapter_height_mm(blank: str = "load_board", pitch_mm: float | None = None) -> tuple[float, bool]:
    """Height an in-stack adapter blank adds to the stack beyond one board pitch, from the hardware design.

    This is the figure ``gencube hw height`` prints. The second item is False while a connector body
    height in the board description is an estimate. Other packages read the value here.
    """
    from .model import load_board

    board = load_board(BLANK_BOARD.get(str(blank), str(blank)))
    budget = height_budget(board)
    if pitch_mm is None:
        if board.profile.board_pitch.value is None:
            raise ValueError("the profile leaves board_pitch undecided; define it in the profile")
        pitch_mm = float(board.profile.board_pitch.value)
    return round(budget["pitch_with_blank_mm"] - float(pitch_mm), 2), bool(budget["all_values_known"])
