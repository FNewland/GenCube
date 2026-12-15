"""Declarative board descriptions (schema ``gencube.hw.board/1``) and their net graph.

A board file lists connectors, hard nets (copper), link positions (0 ohm parts, solder jumpers or
shunts, each open or closed by default) and parts. ``generate`` entries expand the repetitive
structures: the core pass-through, link matrices, bench slots. The loaded :class:`Board` answers
connectivity questions for any set of closed links.

Every board described here is a design that has not been built or measured.
"""

from __future__ import annotations

import copy
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

import yaml

from gencube.core.profile import BackboneProfile
from gencube.core.vocab import SignalFunction, function_kind

BOARD_SCHEMA = "gencube.hw.board/1"
PARTS_SCHEMA = "gencube.hw.parts/1"
STATUS_TEXT = "unbuilt, unverified, not for flight"

STACK_PINS = [f"H{h}-{n}" for h in (1, 2) for n in range(1, 53)]
CONNECTOR_KINDS = {"stack", "patch", "test", "harness", "power_in", "switch", "bond"}
PART_KINDS = {"series", "load", "mechanical"}
LINK_STATES = {"open", "closed"}
#: Net functions that count as power nets when looking for shorts. Ground is one of them.
POWER_KINDS = {"power", "ground"}


class BoardError(ValueError):
    """A board file that cannot be loaded."""


def repo_root() -> Path:
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "data" / "profiles").is_dir() and (parent / "pyproject.toml").is_file():
            return parent
    raise BoardError("repository root not found")


def boards_dir() -> Path:
    return repo_root() / "hardware" / "electrical" / "boards"


def load_profile(profile_id: str, root: Path | None = None) -> BackboneProfile:
    path = (root or repo_root()) / "data" / "profiles" / f"{profile_id.lower()}.yaml"
    with open(path, encoding="utf-8") as fh:
        return BackboneProfile.model_validate(yaml.safe_load(fh))


def core_pins(profile: BackboneProfile) -> dict[str, str]:
    """Pin name to function name for the pins that pass between boards."""
    return {pin: str(p.function) for pin, p in profile.pins.items() if p.pass_through}


def is_power_function(function: str | None) -> bool:
    if function is None:
        return False
    try:
        return function_kind(SignalFunction(function)) in POWER_KINDS
    except ValueError:
        return False


# --------------------------------------------------------------------------- data classes


@dataclass
class Connector:
    id: str
    kind: str
    pins: list[str]
    role: str | None = None            # lower | upper | slot (stack connectors)
    face: str = "top"
    part: str | None = None
    port_class: str | None = None
    slot: str | None = None            # bench: slot the connector belongs to
    mirrors: str | None = None         # patch or test connector that repeats the pins of this connector
    inhibit: bool = False
    at: tuple[float, float] | None = None
    size: tuple[float, float] | None = None
    note: str | None = None

    def node(self, pin: str) -> str:
        return f"{self.id}.{pin}"


@dataclass
class Link:
    id: str
    a: str
    b: str
    default: str = "open"
    part: str | None = None
    rating_a: float | None = None
    group: str | None = None
    slot: str | None = None


@dataclass
class Part:
    id: str
    kind: str                           # series: conducts between its pins; load: a resistor, capacitor or clamp
    pins: dict[str, str]
    part: str | None = None
    role: str | None = None
    bus: str | None = None
    value: str | None = None
    rating_a: float | None = None
    inhibit: bool = False
    slot: str | None = None
    at: tuple[float, float] | None = None
    note: str | None = None


@dataclass
class Net:
    name: str
    function: str | None = None
    inhibit: bool = False
    nodes: list[str] = field(default_factory=list)


class _UnionFind:
    def __init__(self):
        self.parent: dict[str, str] = {}

    def add(self, x: str) -> None:
        self.parent.setdefault(x, x)

    def find(self, x: str) -> str:
        parent = self.parent
        root = x
        while parent[root] != root:
            root = parent[root]
        while parent[x] != root:
            parent[x], x = root, parent[x]
        return root

    def union(self, a: str, b: str) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[rb] = ra

    def copy(self) -> "_UnionFind":
        other = _UnionFind()
        other.parent = dict(self.parent)
        return other


# --------------------------------------------------------------------------- expansion


def _substitute(node: Any, var: str, value: Any) -> Any:
    token = "{" + var + "}"
    if isinstance(node, str):
        return node.replace(token, str(value))
    if isinstance(node, list):
        return [_substitute(x, var, value) for x in node]
    if isinstance(node, dict):
        return {_substitute(k, var, value): _substitute(v, var, value) for k, v in node.items()}
    return node


def _merge(base: Any, over: Any) -> Any:
    """Deep merge used by ``extends``: mappings merge, ``generate`` lists join, everything else is replaced."""
    if isinstance(base, dict) and isinstance(over, dict):
        out = dict(base)
        for key, value in over.items():
            if key == "generate" and isinstance(out.get(key), list) and isinstance(value, list):
                out[key] = out[key] + value
            elif key in out:
                out[key] = _merge(out[key], value)
            else:
                out[key] = value
        return out
    return copy.deepcopy(over)


def read_board_file(path: Path) -> dict[str, Any]:
    with open(path, encoding="utf-8") as fh:
        raw = yaml.safe_load(fh)
    if not isinstance(raw, dict) or raw.get("schema") != BOARD_SCHEMA:
        raise BoardError(f"{path}: not a {BOARD_SCHEMA} file")
    parent = raw.pop("extends", None)
    if parent:
        base = read_board_file(path.parent / f"{parent}.yaml")
        base.pop("abstract", None)
        raw = _merge(base, raw)
    return raw


def _pin_selection(spec: Any, connector: Connector, core: dict[str, str]) -> list[str]:
    if spec in (None, "all"):
        return list(connector.pins)
    if spec == "non_core":
        return [p for p in connector.pins if p not in core]
    if spec == "core":
        return [p for p in connector.pins if p in core]
    if isinstance(spec, list):
        missing = [p for p in spec if p not in connector.pins]
        if missing:
            raise BoardError(f"connector {connector.id} has no pins {missing}")
        return list(spec)
    raise BoardError(f"unknown pin selection {spec!r}")


class Board:
    """An expanded board description with its net graph."""

    def __init__(self, raw: dict[str, Any], profile: BackboneProfile, source: Path | None = None):
        self.raw = raw
        self.source = source
        self.profile = profile
        self.core = core_pins(profile)
        self.id: str = raw["id"]
        self.kind: str = raw["kind"]
        self.blank: str | None = raw.get("blank")
        self.title: dict[str, str] = raw.get("title", {})
        self.status: dict[str, Any] = raw.get("status", {})
        self.licence: str | None = raw.get("licence")
        self.design_loads: dict[str, float] = {k: float(v) for k, v in (raw.get("design_loads", {}).get("values") or {}).items()}
        self.mechanical: dict[str, Any] = raw.get("mechanical", {})
        self.hazards: dict[str, Any] = raw.get("hazards", {})
        self.states: dict[str, Any] = raw.get("states", {})
        self.service_lines: list[str] = list(raw.get("service_lines", []))
        self.fields: dict[str, dict[str, Any]] = {}       # link field id -> description (for drawings and counts)
        self.core_links: dict[str, list[str]] = {}        # stack pin node -> links in series between the pin and its core net
        self.connectors: dict[str, Connector] = {}
        self.links: dict[str, Link] = {}
        self.parts: dict[str, Part] = {}
        self.nets: dict[str, Net] = {}
        self._uf = _UnionFind()
        self._expand(raw)
        self._finish()

    # ---- expansion

    def _expand(self, raw: dict[str, Any], slot: str | None = None) -> None:
        for cid, c in (raw.get("connectors") or {}).items():
            self._add_connector(cid, c, slot)
        for name, n in (raw.get("nets") or {}).items():
            self._add_net(name, n or {})
        for pid, p in (raw.get("parts") or {}).items():
            self._add_part(pid, p, slot)
        for lid, link in (raw.get("links") or {}).items():
            self._add_link(lid, slot=slot, **link)
        gens = raw.get("generate") or []
        if isinstance(gens, dict):      # keyed form: the key is the generator id, so a board that extends a base can override one entry
            gens = [{"id": key, **value} for key, value in gens.items() if value]
        for gen in gens:
            kind = gen.get("type")
            handler = getattr(self, f"_gen_{kind}", None)
            if handler is None:
                raise BoardError(f"{self.id}: unknown generator {kind!r}")
            handler(gen, slot)

    def _add_connector(self, cid: str, c: dict[str, Any], slot: str | None) -> None:
        if "." in cid:
            raise BoardError(f"connector id {cid!r} must not contain a dot")
        if c["kind"] not in CONNECTOR_KINDS:
            raise BoardError(f"connector {cid}: unknown kind {c['kind']!r}")
        pins = c.get("pins", "stack")
        pin_nets: dict[str, str] = {}
        if pins == "stack":
            names = list(STACK_PINS)
        elif isinstance(pins, dict):
            names = [str(k) for k in pins]
            pin_nets = {str(k): v for k, v in pins.items() if v}
        else:
            names = [str(p) for p in pins]
        if len(set(names)) != len(names):
            raise BoardError(f"connector {cid}: duplicate pin names")
        conn = Connector(
            id=cid, kind=c["kind"], pins=names, role=c.get("role"), face=c.get("face", "top"), part=c.get("part"),
            port_class=c.get("port_class"), slot=c.get("slot", slot), mirrors=c.get("mirrors"),
            inhibit=bool(c.get("inhibit", False)), at=tuple(c["at"]) if c.get("at") else None,
            size=tuple(c["size"]) if c.get("size") else None, note=c.get("note"),
        )
        if cid in self.connectors:
            raise BoardError(f"duplicate connector {cid}")
        self.connectors[cid] = conn
        for pin in names:
            self._uf.add(conn.node(pin))
        for pin, net in pin_nets.items():
            self._join(net, conn.node(pin))

    def _add_net(self, name: str, n: dict[str, Any]) -> None:
        net = self.nets.get(name)
        if net is None:
            net = self.nets[name] = Net(name=name)
            self._uf.add(name)
        if n.get("function"):
            net.function = str(n["function"])
        if n.get("inhibit"):
            net.inhibit = True
        for node in n.get("nodes") or []:
            self._join(name, node)

    def _join(self, net: str, node: str) -> None:
        if net not in self.nets:
            self._add_net(net, {})
        self._node(node)
        self.nets[net].nodes.append(node)
        self._uf.union(net, node)

    def _node(self, ref: str) -> str:
        """Register a node reference: ``REF.pin`` of a connector or part, or a net name."""
        if ref in self._uf.parent:
            return ref
        head = ref.split(".", 1)[0]
        if "." in ref and head in self.connectors:
            raise BoardError(f"connector {head} has no pin {ref.split('.', 1)[1]!r}")
        if "." not in ref and ref not in self.nets:
            self.nets[ref] = Net(name=ref)
        self._uf.add(ref)
        return ref

    def _add_part(self, pid: str, p: dict[str, Any], slot: str | None) -> None:
        if p["kind"] not in PART_KINDS:
            raise BoardError(f"part {pid}: unknown kind {p['kind']!r}")
        pins = {str(k): str(v) for k, v in (p.get("pins") or {}).items()}
        part = Part(
            id=pid, kind=p["kind"], pins=pins, part=p.get("part"), role=p.get("role"), bus=p.get("bus"), value=p.get("value"),
            rating_a=p.get("rating_a"), inhibit=bool(p.get("inhibit", False)), slot=p.get("slot", slot),
            at=tuple(p["at"]) if p.get("at") else None, note=p.get("note"),
        )
        if pid in self.parts:
            raise BoardError(f"duplicate part {pid}")
        self.parts[pid] = part
        for pin, node in pins.items():
            self._node(node)
            terminal = f"{pid}.{pin}"
            self._uf.add(terminal)
            self._uf.union(terminal, node)

    def _add_link(self, lid: str, a: str, b: str, default: str = "open", part: str | None = None,
                  rating_a: float | None = None, group: str | None = None, slot: str | None = None) -> None:
        if default not in LINK_STATES:
            raise BoardError(f"link {lid}: default must be open or closed")
        if lid in self.links:
            raise BoardError(f"duplicate link {lid}")
        self.links[lid] = Link(id=lid, a=self._node(a), b=self._node(b), default=default, part=part,
                               rating_a=rating_a, group=group, slot=slot)

    # ---- generators

    def _gen_repeat(self, gen: dict[str, Any], slot: str | None) -> None:
        var = gen["var"]
        for value in gen["values"]:
            body = _substitute(copy.deepcopy(gen["body"]), var, value)
            self._expand(body, slot=_substitute(gen.get("slot"), var, value) if gen.get("slot") else slot)

    def _gen_core(self, gen: dict[str, Any], slot: str | None) -> None:
        """Core pass-through of an in-stack blank: lower pin on the function net, upper pin direct or through a closed link."""
        lower, upper = self.connectors[gen["lower"]], self.connectors[gen["upper"]]
        direct = set(gen.get("direct") or [])
        via = gen.get("upper_via") or {}
        by_class = via.get("by_kind") or {}
        for pin, function in self.core.items():
            self._add_net(function, {"function": function})
            self._join(function, lower.node(pin))
            if pin in direct:
                self._join(function, upper.node(pin))
                continue
            spec = by_class.get("power" if is_power_function(function) else "signal", via)
            series = int(spec.get("series", 1)) if function not in (spec.get("single_for") or []) else 1
            gid = gen.get("id", "CL")
            previous = function
            for k in range(series):
                nxt = upper.node(pin) if k == series - 1 else f"{gid}_{pin}_m{k + 1}"
                lid = f"{gid}.{pin}" if series == 1 else f"{gid}.{pin}.{'abcdef'[k]}"
                self._add_link(lid, a=previous, b=nxt, default=via.get("default", "closed"), part=spec.get("part"),
                               rating_a=spec.get("rating_a"), group=gen.get("group", "core"), slot=slot)
                self.core_links.setdefault(upper.node(pin), []).append(lid)
                previous = nxt
        self.fields[gen.get("id", "CL")] = {"group": gen.get("group", "core"), "series": 1, "part": via.get("part"),
                                             "face": gen.get("face", "top"), "cell_mm": gen.get("cell_mm")}

    def _gen_slot_core(self, gen: dict[str, Any], slot: str | None) -> None:
        """Bench slot: every core pin reaches its backbone net through a removable link, open by default."""
        conn = self.connectors[gen["connector"]]
        targets: dict[str, str] = gen["to"]
        ratings = gen.get("rating_a") or {}
        count = 0
        for pin, function in self.core.items():
            if function not in targets:
                raise BoardError(f"{self.id}: slot_core has no target for {function}")
            kind = "power" if is_power_function(function) else "signal"
            self._add_link(f"{gen['id']}.{pin}", a=conn.node(pin), b=targets[function], default=gen.get("default", "open"),
                           part=(gen.get("part") or {}).get(kind), rating_a=ratings.get(kind), group=gen.get("group", "slot_core"), slot=slot)
            self.core_links.setdefault(conn.node(pin), []).append(f"{gen['id']}.{pin}")
            count += 1
        self.fields[gen["id"]] = {"group": gen.get("group", "slot_core"), "count": count, "series": 1, "slot": slot}

    def _gen_mirror(self, gen: dict[str, Any], slot: str | None) -> None:
        """Join each pin of connector ``a`` to the same-named pin of connector ``b`` (slot header to patch field)."""
        a, b = self.connectors[gen["a"]], self.connectors[gen["b"]]
        for pin in _pin_selection(gen.get("pins"), a, self.core):
            self._join(f"{gen.get('net_prefix', a.id + '_')}{pin}", a.node(pin))
            self._join(f"{gen.get('net_prefix', a.id + '_')}{pin}", b.node(pin))

    def _gen_matrix(self, gen: dict[str, Any], slot: str | None) -> None:
        """Link matrix: every row net can be joined to every column node by ``series`` links in series (private to the pair)."""
        rows: list[str] = gen["rows"]
        cols = gen["columns"]
        if "connector" in cols:
            conn = self.connectors[cols["connector"]]
            columns = [(pin, conn.node(pin)) for pin in _pin_selection(cols.get("pins"), conn, self.core)]
        elif "nodes" in cols:
            columns = [(n.replace(".", "_"), n) for n in cols["nodes"]]
        else:
            columns = [(n, n) for n in cols["nets"]]
        series = int(gen.get("series", 1))
        gid = gen["id"]
        for row in rows:
            self._node(row)
            for name, node in columns:
                self._node(node)
                if series == 1:
                    self._add_link(f"{gid}.{row}.{name}", a=row, b=node, default="open", part=gen.get("part"),
                                   rating_a=gen.get("rating_a"), group=gen.get("group", gid), slot=slot)
                else:
                    previous = row
                    for k in range(series):
                        nxt = node if k == series - 1 else f"{gid}_{row}_{name}_m{k + 1}"
                        self._add_link(f"{gid}.{row}.{name}.{'abcdef'[k]}", a=previous, b=nxt, default="open", part=gen.get("part"),
                                       rating_a=gen.get("rating_a"), group=gen.get("group", gid), slot=slot)
                        previous = nxt
        self.fields[gid] = {"group": gen.get("group", gid), "rows": len(rows), "columns": len(columns), "series": series,
                            "count": len(rows) * len(columns) * series, "part": gen.get("part"), "face": gen.get("face", "top"),
                            "at": gen.get("at"), "cell_mm": gen.get("cell_mm"), "slot": slot}

    # ---- finished graph

    def _finish(self) -> None:
        for link in self.links.values():
            for end in (link.a, link.b):
                self._uf.add(end)
        self.nodes: list[str] = list(self._uf.parent)
        self._hard = self._uf
        # name of each hard net: a declared net name when the copper carries one, else the first node
        names: dict[str, str] = {}
        for name in self.nets:
            root = self._hard.find(name)
            if root in names and names[root] != name:
                raise BoardError(f"{self.id}: nets {names[root]} and {name} are the same copper")
            names[root] = name
        self._net_names = names
        self.pin_owner: dict[str, Connector] = {c.node(p): c for c in self.connectors.values() for p in c.pins}
        for part in self.parts.values():
            if part.kind == "series" and len(part.pins) < 2:
                raise BoardError(f"series part {part.id} needs two pins")

    def hard_net(self, node: str) -> str:
        root = self._hard.find(node)
        return self._net_names.get(root, root)

    def net_function(self, node: str) -> str | None:
        net = self.nets.get(self.hard_net(node))
        return net.function if net else None

    def default_closed(self) -> set[str]:
        return {lid for lid, link in self.links.items() if link.default == "closed"}

    def state(self, name: str) -> set[str]:
        """Closed-link set of a named state: ``default``, ``all_open``, ``all_closed`` or one declared under ``states``."""
        if name == "default":
            return self.default_closed()
        if name == "all_open":
            return set()
        if name == "all_closed":
            return set(self.links)
        spec = self.states.get(name)
        if spec is None:
            raise BoardError(f"{self.id}: unknown state {name!r}")
        closed = self.default_closed() if spec.get("base", "default") == "default" else set()
        groups = set(spec.get("close_groups") or [])
        closed |= {lid for lid, link in self.links.items() if link.group in groups}
        closed |= set(spec.get("close") or [])
        closed -= set(spec.get("open") or [])
        return closed

    def graph(self, closed: Iterable[str], series_parts: bool = True) -> _UnionFind:
        """Connectivity with the given links closed. Series parts (switches, shunts, fuses) are taken as conducting."""
        uf = self._hard.copy()
        for lid in closed:
            link = self.links[lid]
            uf.union(link.a, link.b)
        if series_parts:
            for part in self.parts.values():
                if part.kind == "series":
                    pins = list(part.pins.values())
                    for other in pins[1:]:
                        uf.union(pins[0], other)
        return uf

    def components(self, closed: Iterable[str], series_parts: bool = True) -> dict[str, list[str]]:
        uf = self.graph(closed, series_parts)
        out: dict[str, list[str]] = {}
        for node in self.nodes:
            out.setdefault(uf.find(node), []).append(node)
        return out

    def power_identities(self) -> dict[str, str]:
        """Net name to power identity for the nets declared with a power or ground function.

        Nets that carry the same rail in different places (a slot rail behind its switch, the backbone rail)
        still get one identity each when they declare ``function``; a short is two different identities joined.
        """
        return {name: net.function for name, net in self.nets.items()
                if is_power_function(net.function) and net.function != "CHASSIS"}

    def stack_connectors(self, role: str | None = None) -> list[Connector]:
        return [c for c in self.connectors.values() if c.kind == "stack" and (role is None or c.role == role)]

    def links_in(self, group: str) -> list[Link]:
        return [link for link in self.links.values() if link.group == group]

    def summary(self) -> dict[str, Any]:
        groups: dict[str, int] = {}
        for link in self.links.values():
            groups[link.group or "-"] = groups.get(link.group or "-", 0) + 1
        return {"id": self.id, "kind": self.kind, "connectors": len(self.connectors), "links": len(self.links),
                "parts": len(self.parts), "hard_nets": len({self._hard.find(n) for n in self.nodes}), "link_groups": groups}


_ID = re.compile(r"^[a-z0-9][a-z0-9-]*$")


def load_board(board_id_or_path: str | Path, profile: str | BackboneProfile | None = None, root: Path | None = None) -> Board:
    path = Path(board_id_or_path)
    if not path.suffix:
        if not _ID.match(str(board_id_or_path)):
            raise BoardError(f"bad board id {board_id_or_path!r}")
        path = ((root / "hardware" / "electrical" / "boards") if root else boards_dir()) / f"{board_id_or_path}.yaml"
    raw = read_board_file(path)
    if raw.get("abstract"):
        raise BoardError(f"{path.name} is a base description, not a board")
    if profile is None:
        profile = raw.get("profiles", ["GC-A"])[0]
    if isinstance(profile, str):
        profile = load_profile(profile, root)
    return Board(raw, profile, source=path)


def board_ids(root: Path | None = None) -> list[str]:
    folder = (root / "hardware" / "electrical" / "boards") if root else boards_dir()
    out = []
    for path in sorted(folder.glob("*.yaml")):
        with open(path, encoding="utf-8") as fh:
            raw = yaml.safe_load(fh)
        if isinstance(raw, dict) and raw.get("schema") == BOARD_SCHEMA and not raw.get("abstract"):
            out.append(raw["id"])
    return out
