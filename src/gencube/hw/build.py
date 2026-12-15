"""Apply an AdapterBuild to a blank and check the result before anyone solders it.

``apply_build`` turns the build file (core schema ``gencube.adapter/1``) into the set of link
positions to fit and to remove on the blank, then re-runs the netlist checks on the built state
and compares it with the pin table of the target part when that table is available.

The catalogue board mounts on the upper connector of the blank; the lower connector plugs into the backbone.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from gencube.core.adapter import AdapterBuild
from gencube.core.part import PartRecord
from gencube.core.vocab import SignalFunction, function_class, function_kind

from .check import single_link_shorts
from .model import Board, is_power_function, load_board

ERROR, WARNING, INFO, INCOMPLETE = "error", "warning", "info", "incomplete"
BLANK_BOARDS = {"load_board": "gc-blank-load", "power_system": "gc-blank-power", "computer": "gc-blank-computer"}
INHIBIT_FUNCTIONS = {"INH_RBF", "INH_SEP", "INH_KILL"}
RAILS = {"VBAT", "P5V", "P3V3"}


@dataclass
class BuildFinding:
    code: str
    severity: str
    params: dict[str, Any] = field(default_factory=dict)


@dataclass
class PlanRow:
    """One connection of the build and the link positions that make it."""

    what: str                      # map | straight | breakout | block
    board_pin: str
    target: str                    # backbone function, harness pin, or "open"
    fit: list[str] = field(default_factory=list)
    remove: list[str] = field(default_factory=list)
    service_line: str | None = None
    label: str | None = None       # the link id written in the build file, kept for cross-reference


@dataclass
class BuildResult:
    build_id: str
    board_id: str
    closed: set[str]
    plan: list[PlanRow]
    findings: list[BuildFinding]
    service_lines: dict[str, str]
    single_link_tried: int = 0

    @property
    def errors(self) -> list[BuildFinding]:
        return [f for f in self.findings if f.severity == ERROR]

    @property
    def safe(self) -> bool:
        """No error found. A build can be safe as far as it could be checked and still be incomplete."""
        return not self.errors

    @property
    def verified(self) -> bool:
        """Safe, and the target part's pin table was there to check against."""
        return self.safe and not any(f.severity == INCOMPLETE for f in self.findings)

    @property
    def fit(self) -> list[str]:
        return sorted(l for row in self.plan for l in row.fit)

    @property
    def remove(self) -> list[str]:
        return sorted(l for row in self.plan for l in row.remove)

    def codes(self) -> set[str]:
        return {f.code for f in self.findings}


def load_build(path: str | Path) -> AdapterBuild:
    with open(path, encoding="utf-8") as fh:
        return AdapterBuild.model_validate(yaml.safe_load(fh))


def load_part_file(path: str | Path) -> PartRecord:
    with open(path, encoding="utf-8") as fh:
        return PartRecord.model_validate(yaml.safe_load(fh))


def board_for(build: AdapterBuild, root: Path | None = None) -> Board:
    blank = str(build.blank)
    if blank not in BLANK_BOARDS:
        raise ValueError(f"build {build.id} names blank {blank!r}; there is no board to build")
    return load_board(BLANK_BOARDS[blank], profile=build.profile, root=root)


def inhibit_pins(part: PartRecord | None) -> set[str]:
    """Stack pins of the part that belong to a kill, remove-before-flight or separation switch."""
    if part is None:
        return set()
    pins = {pin for pin, a in part.stack.pins.items() if str(a.function) in INHIBIT_FUNCTIONS}
    for inhibit in part.inhibits:
        if inhibit.connector in (None, "stack"):
            pins |= {p for p in inhibit.pins if p.startswith("H")}
    return pins


def _compat(backbone: str, board: str) -> str:
    """How a backbone function meets the function the part record gives the pin: ok, class, or an error code."""
    if backbone == board:
        return "ok"
    fb, fp = SignalFunction(backbone), SignalFunction(board)
    kb, kp = function_kind(fb), function_kind(fp)
    if function_class(fb) == function_class(fp):
        return "class"
    if kp == "none":
        return "nc"
    if kb in ("power", "ground") and kp in ("power", "ground"):
        return "power_mismatch"
    if kb in ("power", "ground"):
        return "rail_on_signal"
    if kp in ("power", "ground"):
        return "signal_on_power"
    return "function_differs"


def apply_build(build: AdapterBuild, board: Board | None = None, part: PartRecord | None = None,
                root: Path | None = None) -> BuildResult:
    board = board or board_for(build, root)
    findings: list[BuildFinding] = []
    plan: list[PlanRow] = []

    def add(code: str, severity: str, **params) -> None:
        findings.append(BuildFinding(code, severity, params))

    if board.kind != "adapter_blank" or board.blank != str(build.blank):
        add("wrong_blank", ERROR, blank=str(build.blank), board=board.id)
    if build.profile not in board.raw.get("profiles", []):
        add("wrong_profile", ERROR, profile=build.profile, board=board.id)
    upper = board.stack_connectors("upper")[0]
    lower = board.stack_connectors("lower")[0]
    core = board.core
    closed = set(board.default_closed())
    lines_free = list(board.service_lines)
    line_of: dict[str, str] = {}          # key (function or board pin) -> service line
    line_use: dict[str, str] = {}         # service line -> what it carries

    def line_for(key: str, what: str) -> str | None:
        if key in line_of:
            return line_of[key]
        if not lines_free:
            add("too_many_service_lines", ERROR, limit=len(board.service_lines), what=what)
            return None
        line = lines_free.pop(0)
        line_of[key] = line
        line_use[line] = what
        return line

    def need(link_id: str, row: PlanRow) -> None:
        if link_id not in board.links:
            add("no_link_position", ERROR, link=link_id, pin=row.board_pin)
            return
        row.fit.append(link_id)
        closed.add(link_id)

    def open_core(pin: str, row: PlanRow) -> bool:
        links = board.core_links.get(upper.node(pin), [])
        if not links:
            add("core_not_isolable", ERROR, pin=pin, function=core[pin])
            return False
        for link_id in links:
            if link_id in closed:
                closed.discard(link_id)
                row.remove.append(link_id)
        return True

    blocked = list(dict.fromkeys(build.blocked_pins))
    mapped_pins: dict[str, str] = {}
    for m in build.mapping:
        function = str(m.function)
        row = PlanRow("map", m.board_pin, function, label=m.link)
        if function in INHIBIT_FUNCTIONS:
            add("inhibit_routed", ERROR, pin=m.board_pin, how="mapping")
            continue
        if core.get(m.backbone_pin) != function:
            add("not_a_core_function", ERROR, pin=m.backbone_pin, function=function)
            continue
        if m.board_pin not in upper.pins:
            add("unknown_pin", ERROR, pin=m.board_pin)
            continue
        if mapped_pins.get(m.board_pin, function) != function:
            add("pin_mapped_twice", ERROR, pin=m.board_pin, a=mapped_pins[m.board_pin], b=function)
            continue
        if core.get(m.board_pin) == function:
            # the board pin sits on a core position of the same function: the pass-through makes the connection
            row.what = "straight"
            if m.board_pin in blocked:
                add("blocked_and_straight", ERROR, pin=m.board_pin)
            mapped_pins[m.board_pin] = function
            plan.append(row)
            continue
        if m.board_pin in core and not open_core(m.board_pin, row):
            continue
        if is_power_function(function):
            need(f"PM.{function}.{m.board_pin}.a", row)
            need(f"PM.{function}.{m.board_pin}.b", row)
        else:
            line = line_for(function, function)
            if line is None:
                continue
            row.service_line = line
            source = f"SS.{line}.{function}"
            if source not in closed:
                need(source, row)
            for link_id in _service_path(board, line, upper.node(m.board_pin)):
                need(link_id, row)
        mapped_pins[m.board_pin] = function
        plan.append(row)

    for pin in blocked:
        if pin not in upper.pins:
            add("unknown_pin", ERROR, pin=pin)
        elif pin in core and mapped_pins.get(pin) != core[pin]:
            row = next((r for r in plan if r.board_pin == pin), None) or PlanRow("block", pin, "open")
            if open_core(pin, row) and row.what == "block":
                plan.append(row)

    harness_signal = _harness_signal_pins(board)
    used_connectors: set[str] = set()
    broken_out: dict[str, str] = {}
    for hb in build.harness_breakouts:
        harness = [c for c in board.connectors.values() if c.kind == "harness"]
        if hb.connector:
            conn = next((c for c in harness if c.id == hb.connector), None)
            if conn is not None and conn.port_class != str(hb.port_class):
                add("port_class_differs", WARNING, connector=conn.id, asked=str(hb.port_class), has=conn.port_class or "-")
        else:
            conn = next((c for c in harness if c.port_class == str(hb.port_class) and c.id not in used_connectors), None)
        if conn is None:
            add("no_harness_connector", ERROR, port_class=str(hb.port_class), connector=hb.connector or "-")
            continue
        used_connectors.add(conn.id)
        signal_pins = harness_signal.get(conn.id, [])
        if len(hb.board_pins) > len(signal_pins):
            add("breakout_too_wide", ERROR, connector=conn.id, asked=len(hb.board_pins), available=len(signal_pins))
            continue
        for board_pin, harness_pin in zip(hb.board_pins, signal_pins):
            row = PlanRow("breakout", board_pin, f"{conn.id}.{harness_pin}")
            if board_pin not in upper.pins:
                add("unknown_pin", ERROR, pin=board_pin)
                continue
            key = mapped_pins.get(board_pin) if mapped_pins.get(board_pin) and not is_power_function(mapped_pins[board_pin]) else board_pin
            if board_pin in mapped_pins and is_power_function(mapped_pins[board_pin]):
                add("breakout_of_rail", ERROR, pin=board_pin, function=mapped_pins[board_pin])
                continue
            if board_pin in core and board_pin not in mapped_pins and not open_core(board_pin, row):
                continue
            line = line_for(key, f"{board_pin} to {conn.id}.{harness_pin}")
            if line is None:
                continue
            row.service_line = line
            if key == board_pin:
                for link_id in _service_path(board, line, upper.node(board_pin)):
                    if link_id not in closed:
                        need(link_id, row)
            for link_id in _positions(board, f"HL.{line}.{conn.id}_{harness_pin}"):
                need(link_id, row)
            broken_out[board_pin] = f"{conn.id}.{harness_pin}"
            plan.append(row)

    result = BuildResult(build.id, board.id, closed, plan, findings, dict(line_use))
    _verify(board, build, part, result, lower, upper, mapped_pins, broken_out)
    return result


def _service_path(board: Board, line: str, node: str) -> list[str]:
    """Link positions that join a service line to an upper-connector pin (one, or two in series on the power blank)."""
    return _positions(board, f"SM.{line}.{node.split('.', 1)[1]}")


def _positions(board: Board, stem: str) -> list[str]:
    """The link position named ``stem``, or its two halves where the field is doubled."""
    return [stem] if stem in board.links else [f"{stem}.a", f"{stem}.b"]


def _harness_signal_pins(board: Board) -> dict[str, list[str]]:
    """Per harness connector, the pins that a service line can reach, in connector order."""
    reachable: dict[str, set[str]] = {}
    for link in board.links_in("harness_select"):
        for end in (link.a, link.b):
            owner = board.pin_owner.get(end)
            if owner is not None and owner.kind == "harness":
                reachable.setdefault(owner.id, set()).add(end.split(".", 1)[1])
    return {cid: [p for p in board.connectors[cid].pins if p in pins] for cid, pins in reachable.items()}


def _verify(board: Board, build: AdapterBuild, part: PartRecord | None, result: BuildResult,
            lower, upper, mapped: dict[str, str], broken_out: dict[str, str]) -> None:
    findings = result.findings

    def add(code: str, severity: str, **params) -> None:
        findings.append(BuildFinding(code, severity, params))

    core = board.core
    closed = result.closed
    uf = board.graph(closed)
    comps = board.components(closed)

    # 1. the built netlist is exactly what the build file asks for
    function_root = {f: uf.find(f) for f in set(core.values())}
    if len(set(function_root.values())) != len(function_root):
        joined = sorted(f for f, r in function_root.items() if list(function_root.values()).count(r) > 1)
        add("core_functions_joined", ERROR, functions=", ".join(joined))
    root_function = {r: f for f, r in function_root.items()}
    for pin in lower.pins:
        root = uf.find(lower.node(pin))
        if pin in core:
            if root != function_root[core[pin]]:
                add("backbone_core_broken", ERROR, pin=pin, function=core[pin])
        elif len(comps[root]) > 1:
            add("backbone_pin_not_open", ERROR, pin=pin)
    for pin in upper.pins:
        root = uf.find(upper.node(pin))
        got_function = root_function.get(root)
        links = board.core_links.get(upper.node(pin), [])
        through = pin in core and all(l in closed for l in links)
        want_function = mapped.get(pin) or (core[pin] if through else None)
        if got_function != want_function:
            add("netlist_differs", ERROR, pin=pin, got=got_function or "open", want=want_function or "open")
        others = sorted(m for m in comps[root] if m in board.pin_owner and m != upper.node(pin)
                        and board.pin_owner[m].kind == "harness")
        want_harness = [broken_out[pin]] if pin in broken_out else []
        if got_function is None and others != want_harness:
            add("netlist_differs", ERROR, pin=pin, got=", ".join(others) or "open", want=", ".join(want_harness) or "open")
        peers = [m for m in comps[root] if m in board.pin_owner and board.pin_owner[m] is upper and m != upper.node(pin)]
        if got_function is None and peers:
            add("board_pins_joined", ERROR, pin=pin, other=peers[0].split(".", 1)[1])
    for pin in core:
        links = board.core_links.get(upper.node(pin), [])
        if links and not any(l in closed for l in links):
            add("core_blocked_at_board", INFO, pin=pin, function=core[pin])
        elif links and not all(l in closed for l in links):
            add("core_half_open", ERROR, pin=pin, function=core[pin])

    # 2. inhibit pins of the target part
    stack_pins = part.stack.pins if part is not None else {}
    if part is None or not stack_pins:
        add("pins_unknown", INCOMPLETE, part=build.target_part)
    else:
        status = str(part.completeness.pins.status)
        if status != "complete":
            add("pins_partial", INCOMPLETE, part=build.target_part, status=status)
        if part.id != build.target_part:
            add("wrong_part", ERROR, part=part.id, target=build.target_part)
    for pin in sorted(inhibit_pins(part)):
        root = uf.find(upper.node(pin))
        if pin in mapped or pin in broken_out or len(comps[root]) > 1:
            add("inhibit_routed", ERROR, pin=pin, how="link")
    # 3. each connection against the part's pin table
    rails = board.profile.electrical.rails
    for pin, assignment in sorted(stack_pins.items()):
        if pin not in upper.pins:
            continue
        pf = str(assignment.function)
        got = root_function.get(uf.find(upper.node(pin)))
        if got is None:
            if pin in broken_out and function_kind(SignalFunction(pf)) in ("power", "ground") and not board.raw.get("service_lines_power"):
                add("power_on_service_line", ERROR, pin=pin, function=pf)
            continue
        verdict = _compat(got, pf)
        if verdict in ("power_mismatch", "rail_on_signal", "signal_on_power"):
            add(verdict, ERROR, pin=pin, backbone=got, board=pf)
        elif verdict == "function_differs":
            add("function_differs", WARNING, pin=pin, backbone=got, board=pf)
        elif verdict == "nc":
            add("mapped_to_unconnected", WARNING, pin=pin, backbone=got)
        if got in RAILS and verdict in ("ok", "class") and (
            assignment.voltage is None or (assignment.voltage.min is None and assignment.voltage.max is None)
        ):
            # A supply connection whose board-side voltage is not recorded cannot be judged: never a silent pass.
            add("board_voltage_unknown", INCOMPLETE, pin=pin, function=got)
        elif got in RAILS and verdict in ("ok", "class"):
            rail = rails.get(SignalFunction(got))
            v = assignment.voltage
            if rail is None or rail.min is None or rail.max is None:
                add("rail_range_unknown", INCOMPLETE, pin=pin, function=got)
            elif str(assignment.direction) == "out":
                if (v.min is not None and v.min < rail.min) or (v.max is not None and v.max > rail.max):
                    add("voltage_range", ERROR, pin=pin, function=got, board=f"{v.min} to {v.max} V", backbone=f"{rail.min} to {rail.max} V")
            elif (v.min is not None and v.min > rail.min) or (v.max is not None and v.max < rail.max):
                add("voltage_range", ERROR, pin=pin, function=got, board=f"{v.min} to {v.max} V", backbone=f"{rail.min} to {rail.max} V")
        if pin in mapped and is_power_function(got) and core.get(pin) != got:
            ratings = [board.links[l].rating_a for row in result.plan if row.board_pin == pin for l in row.fit]
            path = min((r for r in ratings if r is not None), default=None)
            limit = assignment.current_limit.value if assignment.current_limit is not None else None
            if path is None:
                add("path_rating_missing", ERROR, pin=pin)
            elif isinstance(limit, (int, float)) and limit > path:
                add("path_current", ERROR, pin=pin, need=limit, have=path)
            else:
                add("path_current_note", INFO, pin=pin, have=path)
    for pin, function in mapped.items():
        if stack_pins and pin not in stack_pins:
            add("mapped_pin_not_in_table", WARNING, pin=pin, function=function)

    # 3b. the board must get a supply: a build that leaves every supply input open is never a pass
    if part is not None and stack_pins:
        from gencube.core.check import supply_state

        on_rail = [pin for pin in stack_pins if pin in upper.pins and root_function.get(uf.find(upper.node(pin))) in RAILS]
        state, pins = supply_state(part, on_rail)

        def named(names: list[str]) -> str:
            return ", ".join(f"{p} ({stack_pins[p].vendor_name})" if stack_pins[p].vendor_name else p for p in names)

        if state == "open_rail":
            add("board_unpowered", ERROR, part=part.id, pins=named(pins))
        elif state == "open_unidentified":
            add("board_supply_undefined", INCOMPLETE, part=part.id, pins=named(pins))
        elif state == "no_supply_pin":
            add("board_supply_unknown", INCOMPLETE, part=part.id)

    # 4. single-link errors in the built state, with the part's power pins as further power nets
    extra: dict[str, str] = {}
    for pin, assignment in stack_pins.items():
        pf = str(assignment.function)
        if pin in upper.pins and function_kind(SignalFunction(pf)) in ("power", "ground") and pf != "CHASSIS":
            got = root_function.get(uf.find(upper.node(pin)))
            if got is not None and _compat(got, pf) in ("ok", "class"):
                continue                 # deliberately on that backbone net
            extra[upper.node(pin)] = pf if pf in ("GND",) else f"board {pf} {assignment.channel or pin}"
    tried, shorts = single_link_shorts(board, closed, extra)
    result.single_link_tried = tried
    for short in shorts:
        add("single_link_short", ERROR, detail=short)
    # a power net put on a signal line by one wrong link is not a short between power nets; it is counted and reported
    power_roots = {uf.find(n) for n in list(board.power_identities()) + list(extra)}
    signal_roots = {uf.find(line) for line in result.service_lines} | {r for f, r in function_root.items() if not is_power_function(f)}
    hits = 0
    for lid, link in board.links.items():
        if lid in closed:
            continue
        ra, rb = uf.find(link.a), uf.find(link.b)
        if (ra in power_roots and rb in signal_roots) or (rb in power_roots and ra in signal_roots):
            hits += 1
    if hits:
        add("single_link_power_on_signal", WARNING, count=hits)


def format_plan(result: BuildResult) -> list[str]:
    lines = []
    for row in result.plan:
        parts = [f"{row.what:9s}", f"{row.board_pin:6s}", "->", row.target]
        if row.service_line:
            parts.append(f"[{row.service_line}]")
        if row.fit:
            parts.append("fit " + ", ".join(row.fit))
        if row.remove:
            parts.append("remove " + ", ".join(row.remove))
        if row.label:
            parts.append(f"(build label {row.label})")
        lines.append(" ".join(parts))
    return lines
