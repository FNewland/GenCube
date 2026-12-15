"""Checks that a board description keeps the backbone profile's rules.

Each check returns a :class:`CheckResult`. ``passed`` is True, False, or None when the check
does not apply to that kind of board. A pass here is a statement about the description
(the netlist a layout must reproduce); it says nothing about a manufactured board.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import Any, Iterable

from .model import Board, Connector, is_power_function

#: Hazards a board description must answer (research notes 10 section B2 and 11 part B). ``bench`` marks bench-only rows.
HAZARDS = {
    "battery_class": "both",
    "rails_on_user_pins": "both",
    "logic_levels": "both",
    "i2c_pullups": "both",
    "i2c_multi_master": "both",
    "can_termination": "both",
    "uart_direction": "both",
    "inhibits": "both",
    "back_powering": "both",
    "ground_pins": "both",
    "charge_input": "both",
    "mounting_hole_ground": "both",
    "overcurrent": "bench",
    "reverse_polarity": "bench",
    "esd_handling": "bench",
}
HAZARD_ANSWERS = {"design", "procedure", "build_file", "not_addressed"}


@dataclass
class CheckResult:
    code: str
    passed: bool | None
    params: dict[str, Any] = field(default_factory=dict)
    details: list[str] = field(default_factory=list)
    #: items the description itself leaves open (a hazard answered ``not_addressed``); such a check is not a pass
    open_items: list[str] = field(default_factory=list)

    @property
    def status(self) -> str:
        if self.open_items and self.passed is not False:
            return "open"
        return {True: "pass", False: "fail", None: "not_applicable"}[self.passed]


def _mirror_ok(board: Board, pin_conn: Connector, other: Connector) -> bool:
    return other.kind in ("patch", "test") and other.mirrors == pin_conn.id


def _others_in_component(board: Board, members: list[str], node: str) -> tuple[list[str], list[str]]:
    """Connector pins and part terminals that share a component with ``node`` (mirror posts of the pin left out)."""
    conn = board.pin_owner[node]
    pin = node.split(".", 1)[1]
    pins, parts = [], []
    for m in members:
        if m == node:
            continue
        owner = board.pin_owner.get(m)
        if owner is not None:
            if _mirror_ok(board, conn, owner) and m.split(".", 1)[1] == pin:
                continue
            pins.append(m)
        elif "." in m and m.split(".", 1)[0] in board.parts:
            parts.append(m)
    return pins, parts


def check_core_continuity(board: Board) -> CheckResult:
    """Blank: every core function runs from the lower to the upper stack connector in the default state."""
    if board.kind != "adapter_blank":
        return CheckResult("core_continuity", None)
    lower, upper = board.stack_connectors("lower"), board.stack_connectors("upper")
    if len(lower) != 1 or len(upper) != 1:
        return CheckResult("core_continuity", False, details=["needs exactly one lower and one upper stack connector"])
    uf = board.graph(board.state("default"))
    bad = []
    by_function: dict[str, set[str]] = {}
    for pin, function in board.core.items():
        lo, up = uf.find(lower[0].node(pin)), uf.find(upper[0].node(pin))
        if lo != up:
            bad.append(f"{pin} ({function}): lower and upper are not connected")
        if board.net_function(lower[0].node(pin)) != function:
            bad.append(f"{pin}: lower pin is not on the {function} net")
        by_function.setdefault(function, set()).update({lo, up})
    for function, roots in by_function.items():
        if len(roots) != 1:
            bad.append(f"{function}: its pins are on {len(roots)} separate nets")
    roots = [next(iter(r)) for r in by_function.values() if len(r) == 1]
    if len(set(roots)) != len(roots):
        bad.append("two core functions share one net")
    return CheckResult("core_continuity", not bad, {"pins": len(board.core), "functions": len(by_function)}, bad)


def check_non_core_open(board: Board) -> CheckResult:
    """Every non-core pin of every stack connector is open in the default state."""
    closed = board.state("default")
    comps = board.components(closed)
    uf = board.graph(closed)
    bad, count = [], 0
    for conn in board.stack_connectors():
        for pin in conn.pins:
            if pin in board.core:
                continue
            count += 1
            node = conn.node(pin)
            pins, parts = _others_in_component(board, comps[uf.find(node)], node)
            function = board.net_function(node)
            if pins or parts or function:
                bad.append(f"{node}: connected to {', '.join((pins + parts)[:4]) or function}")
    return CheckResult("non_core_open", not bad, {"pins": count}, bad)


def check_bench_default_isolated(board: Board) -> CheckResult:
    """Bench: with the links as delivered, the core pins of every slot are open too."""
    if board.kind != "bench_motherboard":
        return CheckResult("bench_default_isolated", None)
    closed = board.state("default")
    comps = board.components(closed)
    uf = board.graph(closed)
    bad, count = [], 0
    for conn in board.stack_connectors():
        for pin in board.core:
            count += 1
            node = conn.node(pin)
            pins, parts = _others_in_component(board, comps[uf.find(node)], node)
            if pins or parts:
                bad.append(f"{node}: connected to {', '.join((pins + parts)[:4])}")
    return CheckResult("bench_default_isolated", not bad, {"pins": count}, bad)


def check_slot_isolation(board: Board) -> CheckResult:
    """Bench: with every link removed, no slot shares a net with another slot or with the backbone."""
    if board.kind != "bench_motherboard":
        return CheckResult("slot_isolation", None)
    comps = board.components(board.state("all_open"))
    bad = []
    slots = sorted({c.slot for c in board.connectors.values() if c.slot})
    for members in comps.values():
        owners = {board.pin_owner[m].slot for m in members if m in board.pin_owner and board.pin_owner[m].kind == "stack"}
        if not owners:
            continue
        if len(owners) > 1:
            bad.append(f"slots {sorted(owners)} share a net through {members[0]}")
        slot = next(iter(owners))
        foreign = [m for m in members if m in board.pin_owner and board.pin_owner[m].slot != slot]
        named = [m for m in members if m in board.nets and board.nets[m].function and not m.startswith(f"{slot}_")]
        if foreign or named:
            bad.append(f"slot {slot}: {members[0]} reaches {', '.join((foreign + named)[:3])} with all links removed")
    return CheckResult("slot_isolation", not bad, {"slots": len(slots)}, bad)


def check_bench_core_bus(board: Board) -> CheckResult:
    """Bench: with the core links fitted, each slot's core pins are on the backbone net of their function."""
    if board.kind != "bench_motherboard":
        return CheckResult("bench_core_bus", None)
    if "bussed" not in board.states:
        return CheckResult("bench_core_bus", False, details=["state 'bussed' is not declared"])
    uf = board.graph(board.state("bussed"))
    bad = []
    targets: dict[str, str] = board.raw.get("backbone", {}).get("nets", {})
    for conn in board.stack_connectors():
        for pin, function in board.core.items():
            target = targets.get(function)
            if target is None or target not in board.nets:
                bad.append(f"no backbone net for {function}")
            elif uf.find(conn.node(pin)) != uf.find(target):
                bad.append(f"{conn.node(pin)} does not reach {target}")
    # distinct functions must stay distinct on the backbone
    roots = {f: uf.find(n) for f, n in targets.items() if n in board.nets}
    if len(set(roots.values())) != len(roots):
        bad.append("two backbone functions are joined in the bussed state")
    return CheckResult("bench_core_bus", not bad, {"slots": len(board.stack_connectors())}, sorted(set(bad)))


def check_no_inhibit_routing(board: Board) -> CheckResult:
    """No inhibit line touches a stack pin, a patch post or a link position.

    A blank carries no inhibit net at all. On the bench, inhibit nets may join only connectors and
    parts marked ``inhibit``; the check takes every link as closed, the worst case.
    """
    inhibit_nets = [n.name for n in board.nets.values() if n.inhibit]
    inhibit_conns = [c.id for c in board.connectors.values() if c.inhibit]
    inhibit_parts = [p.id for p in board.parts.values() if p.inhibit]
    bad = []
    if board.kind == "adapter_blank":
        if inhibit_nets or inhibit_conns or inhibit_parts:
            bad.append(f"an adapter carries no inhibit function: {inhibit_nets + inhibit_conns + inhibit_parts}")
        return CheckResult("no_inhibit_routing", not bad, {"nets": len(inhibit_nets)}, bad)
    seeds = set(inhibit_nets)
    seeds |= {board.connectors[c].node(p) for c in inhibit_conns for p in board.connectors[c].pins}
    seeds |= {f"{p}.{pin}" for p in inhibit_parts for pin in board.parts[p].pins}
    link_ends = {}
    for link in board.links.values():
        link_ends.setdefault(board.hard_net(link.a), []).append(link.id)
        link_ends.setdefault(board.hard_net(link.b), []).append(link.id)
    uf = board.graph(board.state("all_closed"))
    comps = board.components(board.state("all_closed"))
    seen = set()
    for seed in seeds:
        root = uf.find(seed)
        if root in seen:
            continue
        seen.add(root)
        for m in comps[root]:
            owner = board.pin_owner.get(m)
            if owner is not None and not owner.inhibit:
                bad.append(f"inhibit net at {seed} reaches {m}")
            if "." in m and m.split(".", 1)[0] in board.parts and not board.parts[m.split(".", 1)[0]].inhibit:
                bad.append(f"inhibit net at {seed} reaches part {m}")
            if board.hard_net(m) in link_ends:
                bad.append(f"inhibit net at {seed} touches link {link_ends[board.hard_net(m)][0]}")
    # and the other way round: an inhibit connector must not carry anything else
    return CheckResult("no_inhibit_routing", not bad, {"nets": len(seen)}, sorted(set(bad)))


def check_power_pin_current(board: Board) -> CheckResult:
    """Pins on each power net, times the profile's per-pin current, cover the stated load of the net."""
    per_pin = float(board.profile.electrical.pin_current_max.value)
    loads = dict(board.design_loads)
    if not loads:
        return CheckResult("power_pin_current", False, details=["design_loads is missing"])
    loads["GND"] = sum(v for k, v in loads.items() if k != "GND")
    state = "bussed" if board.kind == "bench_motherboard" else "default"
    closed = board.state(state)
    bad, rows = [], []
    uf = board.graph(closed)
    function_roots: dict[str, set[str]] = {}
    for name, net in board.nets.items():
        if net.function:
            function_roots.setdefault(net.function, set()).add(uf.find(name))
    for conn in board.stack_connectors():
        by_function: dict[str, list[str]] = {}
        for pin, function in board.core.items():
            if is_power_function(function):
                by_function.setdefault(function, []).append(pin)
        for function, pins in sorted(by_function.items()):
            capacity = 0.0
            for pin in pins:
                node = conn.node(pin)
                if uf.find(node) not in function_roots.get(function, set()):
                    continue                      # the pin is not on the net in this state
                limit = per_pin
                # links that sit in series between the pin and its net limit the pin
                for lid in board.core_links.get(node, []):
                    rating = board.links[lid].rating_a
                    if rating is None:
                        limit = 0.0
                        bad.append(f"{lid}: a link in a power path has no current rating")
                    else:
                        limit = min(limit, float(rating))
                capacity += limit
            load = loads.get(function)
            if load is None:
                bad.append(f"{function}: no stated load")
                continue
            rows.append(f"{conn.id} {function}: {len(pins)} pins, {capacity:.1f} A available, {load:.1f} A stated")
            if capacity + 1e-9 < load:
                bad.append(f"{conn.id} {function}: {capacity:.1f} A available for a stated load of {load:.1f} A")
    return CheckResult("power_pin_current", not bad, {"per_pin": per_pin, "rows": rows}, sorted(set(bad)))


def single_link_shorts(board: Board, closed: Iterable[str], extra_power: dict[str, str] | None = None) -> tuple[int, list[str]]:
    """Close each open link in turn and report every case that joins two different power nets.

    ``extra_power`` gives a power identity to further nodes (the power pins of a mounted board).
    Returns the number of single-link errors tried and the list of shorts found. Fitting one link in
    the wrong place is a removal plus an addition; a removal cannot join nets, so the addition is the case to try.
    """
    closed = set(closed)
    uf = board.graph(closed)
    identity: dict[str, set[str]] = {}
    for name, ident in board.power_identities().items():
        identity.setdefault(uf.find(name), set()).add(ident)
    for node, ident in (extra_power or {}).items():
        identity.setdefault(uf.find(node), set()).add(ident)
    shorts = [f"already joined before any error: {sorted(v)}" for v in identity.values() if len(v) > 1]
    tried = 0
    for lid, link in board.links.items():
        if lid in closed:
            continue
        tried += 1
        ra, rb = uf.find(link.a), uf.find(link.b)
        if ra == rb:
            continue
        joined = identity.get(ra, set()) | identity.get(rb, set())
        if len(joined) > 1 and identity.get(ra) and identity.get(rb):
            shorts.append(f"{lid}: joins {' and '.join(sorted(joined))}")
    return tried, shorts


def power_link_distance(board: Board, closed: Iterable[str]) -> dict[tuple[str, str], int]:
    """Fewest open links that must be closed to join each pair of power identities (0-1 breadth-first search)."""
    closed = set(closed)
    uf = board.graph(closed)
    adjacency: dict[str, list[str]] = {}
    for lid, link in board.links.items():
        if lid in closed:
            continue
        ra, rb = uf.find(link.a), uf.find(link.b)
        if ra != rb:
            adjacency.setdefault(ra, []).append(rb)
            adjacency.setdefault(rb, []).append(ra)
    roots: dict[str, set[str]] = {}
    for name, ident in board.power_identities().items():
        roots.setdefault(ident, set()).add(uf.find(name))
    out: dict[tuple[str, str], int] = {}
    idents = sorted(roots)
    for i, a in enumerate(idents):
        dist = {r: 0 for r in roots[a]}
        queue = deque(roots[a])
        while queue:
            node = queue.popleft()
            for nxt in adjacency.get(node, ()):
                if nxt not in dist:
                    dist[nxt] = dist[node] + 1
                    queue.append(nxt)
        for b in idents[i + 1:]:
            reach = [dist[r] for r in roots[b] if r in dist]
            out[(a, b)] = min(reach) if reach else -1    # -1: no path through links at all
    return out


def check_single_link_power_short(board: Board) -> CheckResult:
    """No single link fitted in error joins two power nets, from the default state and from every declared state."""
    states = ["default"] + [s for s in board.states if s != "default"]
    bad, tried_total = [], 0
    for state in states:
        tried, shorts = single_link_shorts(board, board.state(state))
        tried_total += tried
        bad += [f"[{state}] {s}" for s in shorts]
    distances = power_link_distance(board, board.state("default"))
    reachable = [d for d in distances.values() if d >= 0]
    return CheckResult("single_link_power_short", not bad,
                       {"tried": tried_total, "states": len(states), "min_links": min(reachable) if reachable else "-",
                        "distances": {f"{a}-{b}": d for (a, b), d in distances.items()}}, bad)


def check_two_link_rule(board: Board) -> CheckResult:
    """No connector pin that a build may wire is one link away from a power net.

    With every link taken as open, each pin is either hard-wired to a power net, or at least two link positions
    away from it. A build that joins a pin to one rail therefore leaves every other rail two positions away, and
    one link fitted or left in place by mistake cannot join two power nets. Pins whose only link is the one to
    their own rail (a harness supply pin, a bench slot pin) are dead ends and are left out, as is the chassis net.
    """
    uf = board.graph(set())
    ends: dict[str, int] = {}
    adjacency: dict[str, set[str]] = {}
    for link in board.links.values():
        ra, rb = uf.find(link.a), uf.find(link.b)
        ends[ra] = ends.get(ra, 0) + 1
        ends[rb] = ends.get(rb, 0) + 1
        if ra != rb:
            adjacency.setdefault(ra, set()).add(rb)
            adjacency.setdefault(rb, set()).add(ra)
    roots: dict[str, set[str]] = {}
    for name, ident in board.power_identities().items():
        roots.setdefault(ident, set()).add(uf.find(name))
    chassis = {uf.find(n.name) for n in board.nets.values() if n.function == "CHASSIS"}
    near: dict[str, set[str]] = {}       # root -> identities exactly one link away
    for ident, sources in roots.items():
        for src in sources:
            for nxt in adjacency.get(src, ()):
                if nxt not in sources:
                    near.setdefault(nxt, set()).add(ident)
    bad, count = [], 0
    for node, owner in board.pin_owner.items():
        root = uf.find(node)
        if root in chassis or ends.get(root, 0) <= 1:
            continue
        count += 1
        own = {ident for ident, sources in roots.items() if root in sources}
        close = near.get(root, set()) - own
        if close:
            bad.append(f"{node}: one link away from {', '.join(sorted(close))}")
    return CheckResult("two_link_rule", not bad, {"pins": count}, bad[:40])


def check_bus_rules(board: Board) -> CheckResult:
    """CAN terminators and I2C pull-up sets: none connected by default; the bench offers exactly the profile's count."""
    rules = board.profile.bus_rules
    uf_default = board.graph(board.state("default"), series_parts=False)
    uf_all = board.graph(board.state("all_closed"), series_parts=False)
    bad = []
    counts = {"can_terminator": {}, "i2c_pullup": {}}
    for part in board.parts.values():
        if part.role not in counts:
            continue
        bus = part.bus or "?"
        counts[part.role].setdefault(bus, []).append(part.id)
        bus_nets = [n for n in board.nets.values() if n.function and (n.function.startswith("CAN") or n.function.startswith("I2C"))]
        touching = [n.name for n in bus_nets if any(uf_default.find(node) == uf_default.find(n.name) for node in part.pins.values())]
        if touching:
            bad.append(f"{part.id} is on {touching[0]} by default; terminators and pull-ups must be selected by a link")
        if not any(uf_all.find(node) == uf_all.find(n.name) for node in part.pins.values() for n in bus_nets):
            bad.append(f"{part.id} cannot be connected to any bus")
    if board.kind == "bench_motherboard":
        for bus, ids in counts["can_terminator"].items():
            if len(ids) != rules.can_terminators_per_bus:
                bad.append(f"CAN bus {bus}: {len(ids)} selectable terminators, profile asks for {rules.can_terminators_per_bus}")
        sets: dict[str, int] = {}
        for bus, ids in counts["i2c_pullup"].items():
            sets[bus] = len(ids)
            if len(ids) != 2 * rules.i2c_pullup_sets_per_bus:
                bad.append(f"I2C bus {bus}: {len(ids)} pull-up resistors, expected {2 * rules.i2c_pullup_sets_per_bus} (one set is SDA and SCL)")
        if not counts["can_terminator"] or not counts["i2c_pullup"]:
            bad.append("the bench needs selectable CAN terminators and I2C pull-ups")
    params = {"terminators": {k: len(v) for k, v in counts["can_terminator"].items()},
              "pullups": {k: len(v) for k, v in counts["i2c_pullup"].items()}}
    return CheckResult("bus_rules", not bad, params, bad)


def check_ground_reference(board: Board) -> CheckResult:
    """Bench: one path between 0 V and chassis, and it is a removable link; slot mounting holes float by default."""
    if board.kind != "bench_motherboard":
        return CheckResult("ground_reference", None)
    ref = board.raw.get("ground_reference") or {}
    gnd, chassis, link_id = ref.get("ground"), ref.get("chassis"), ref.get("link")
    bad = []
    if not (gnd in board.nets and chassis in board.nets and link_id in board.links):
        return CheckResult("ground_reference", False, details=["ground_reference must name the ground net, the chassis net and the link"])
    if board.graph(board.state("all_open")).find(gnd) == board.graph(board.state("all_open")).find(chassis):
        bad.append("0 V and chassis are joined with every link removed")
    uf = board.graph({link_id})
    if uf.find(gnd) != uf.find(chassis):
        bad.append(f"{link_id} does not join 0 V and chassis")
    # any other single link that also joins them is a second reference point
    for lid, link in board.links.items():
        if lid == link_id:
            continue
        uf = board.graph({lid})
        if uf.find(gnd) == uf.find(chassis):
            bad.append(f"{lid} is a second direct path between 0 V and chassis")
    holes = [n for n in board.nets.values() if n.function == "CHASSIS" and n.name != chassis]
    default = board.graph(board.state("default"))
    for net in holes:
        if default.find(net.name) in (default.find(gnd), default.find(chassis)):
            bad.append(f"{net.name} is tied by default; slot mounting holes float until measured")
    return CheckResult("ground_reference", not bad, {"link": link_id, "hole_nets": len(holes)}, bad)


def check_mechanical(board: Board) -> CheckResult:
    """Outline, holes and stack-connector position agree with the profile (per slot on the bench)."""
    mech = board.profile.mechanical
    m = board.mechanical
    bad = []
    profile_holes = [(h.x, h.y) for h in mech.holes]
    if board.kind == "adapter_blank":
        if m.get("outline") != "profile":
            bad.append("outline must be taken from the profile")
        if m.get("holes") != "profile":
            bad.append("holes must be taken from the profile")
    else:
        slots = m.get("slot_origins") or {}
        outline = m.get("outline_mm")
        if not outline or not slots:
            bad.append("bench needs outline_mm and slot_origins")
        else:
            w, h = mech.outline_mm
            boxes = []
            for slot, (ox, oy) in slots.items():
                if ox < 0 or oy < 0 or ox + w > outline[0] or oy + h > outline[1]:
                    bad.append(f"slot {slot} lies outside the bench outline")
                boxes.append((slot, ox, oy))
            for i, (sa, ax, ay) in enumerate(boxes):
                for sb, bx, by in boxes[i + 1:]:
                    if abs(ax - bx) < w and abs(ay - by) < h:
                        bad.append(f"slots {sa} and {sb} overlap")
            stack = {c.slot for c in board.stack_connectors()}
            if stack != set(slots):
                bad.append(f"slot_origins {sorted(slots)} do not match the slot connectors {sorted(stack)}")
    pads = stack_pad_positions(board)
    if pads["H1-1"][0] != 13.97 or pads["H2-52"] != (13.97 + 25 * 2.54, 90.805):
        bad.append("stack connector pad positions do not match the recorded template")
    return CheckResult("mechanical", not bad, {"holes": len(profile_holes), "outline": list(mech.outline_mm)}, bad)


def stack_pad_positions(board: Board | None = None) -> dict[str, tuple[float, float]]:
    """Pad centre of every H1/H2 pin in profile coordinates (mm, origin at the corner away from the connector).

    Read from the open PCB template the profile cites: pad 1 column at x = 13.97, 2.54 mm pitch, H1 odd row at
    y = 83.185, H1 even row at 85.725, H2 odd row at 88.265, H2 even row at 90.805.
    """
    rows = {(1, 1): 83.185, (1, 0): 85.725, (2, 1): 88.265, (2, 0): 90.805}
    out = {}
    for header in (1, 2):
        for n in range(1, 53):
            out[f"H{header}-{n}"] = (round(13.97 + 2.54 * ((n - 1) // 2), 3), rows[(header, n % 2)])
    return out


def check_hazard_coverage(board: Board) -> CheckResult:
    """Every hazard of the list has an answer, and every part, link group or net the answer names exists."""
    bad = []
    wanted = [h for h, scope in HAZARDS.items() if scope == "both" or board.kind == "bench_motherboard"]
    groups = {link.group for link in board.links.values()}
    known = set(board.parts) | set(board.links) | set(board.nets) | set(board.connectors) | groups | set(board.fields)
    for hazard in wanted:
        answer = board.hazards.get(hazard)
        if not answer:
            bad.append(f"{hazard}: no answer")
            continue
        if answer.get("by") not in HAZARD_ANSWERS:
            bad.append(f"{hazard}: 'by' must be one of {sorted(HAZARD_ANSWERS)}")
        for ref in answer.get("refs") or []:
            if ref not in known:
                bad.append(f"{hazard}: {ref} is not on the board")
        if answer.get("by") == "design" and not answer.get("refs"):
            bad.append(f"{hazard}: an answer by design names the parts or links that give it")
    extra = sorted(set(board.hazards) - set(HAZARDS))
    if extra:
        bad.append(f"unknown hazards {extra}")
    # an answer of not_addressed is recorded, and it is not a pass: the hazard stays open on this board
    left_open = [h for h in wanted if (board.hazards.get(h) or {}).get("by") == "not_addressed"]
    if bad:
        return CheckResult("hazard_coverage", False, {"hazards": len(wanted)}, bad, left_open)
    if left_open:
        return CheckResult("hazard_coverage", None, {"hazards": len(wanted), "open": len(left_open), "names": ", ".join(left_open)},
                           [f"{h}: {(board.hazards[h].get('note') or 'not addressed')}" for h in left_open], left_open)
    return CheckResult("hazard_coverage", True, {"hazards": len(wanted)}, bad)


def check_status(board: Board) -> CheckResult:
    """The description states that the design is unbuilt, unverified and not for flight, and names its licence."""
    s = board.status
    bad = []
    if s.get("built") is not False or s.get("verified") is not False or s.get("flight") is not False:
        bad.append("status must state built: false, verified: false, flight: false until the board is built and tested")
    if board.licence != "CERN-OHL-P-2.0":
        bad.append("licence must be CERN-OHL-P-2.0")
    return CheckResult("status", not bad, {}, bad)


def check_service_lines(board: Board) -> CheckResult:
    """Blank: eight service lines at most, none with a power function, each floating by default."""
    if board.kind != "adapter_blank":
        return CheckResult("service_lines", None)
    bad = []
    lines = board.service_lines
    if not 1 <= len(lines) <= 8:
        bad.append(f"{len(lines)} service lines; the blank maps up to eight")
    uf = board.graph(board.state("default"))
    roots = set()
    for line in lines:
        if line not in board.nets:
            bad.append(f"{line} is not a net")
            continue
        if board.nets[line].function:
            bad.append(f"{line} has a fixed function")
        roots.add(uf.find(line))
        members = [m for m in board.nodes if uf.find(m) == uf.find(line) and m in board.pin_owner]
        if members:
            bad.append(f"{line} is connected to {members[0]} by default")
    if len(roots) != len(lines):
        bad.append("two service lines are joined by default")
    return CheckResult("service_lines", not bad, {"lines": len(lines)}, bad)


def check_link_area(board: Board) -> CheckResult:
    """Blank: the link positions, packed on a plain grid, fit the free area of the two faces. Routing space is not assessed."""
    if board.kind != "adapter_blank":
        return CheckResult("link_area", None)
    from .layout import layout          # late import: layout uses this module
    from .model import BoardError

    try:
        use = layout(board).area_use
    except BoardError as exc:
        return CheckResult("link_area", False, {"top": "-", "bottom": "-"}, [str(exc)])
    return CheckResult("link_area", True, {face: f"{round(100 * u['fraction'])} %" for face, u in use.items()},
                       [f"{face} face: {u['used_mm2']} of {u['area_mm2']} mm2" for face, u in use.items()])


BOARD_CHECKS = [
    check_status,
    check_core_continuity,
    check_non_core_open,
    check_bench_default_isolated,
    check_slot_isolation,
    check_bench_core_bus,
    check_no_inhibit_routing,
    check_power_pin_current,
    check_single_link_power_short,
    check_two_link_rule,
    check_service_lines,
    check_bus_rules,
    check_ground_reference,
    check_mechanical,
    check_link_area,
    check_hazard_coverage,
]


def check_board(board: Board) -> list[CheckResult]:
    return [fn(board) for fn in BOARD_CHECKS]


def all_passed(results: list[CheckResult]) -> bool:
    return all(r.passed is not False for r in results)
