"""A flat view of a UnitProtocol for the generators: commands, telemetry channels, housekeeping structures.

Every generator (F Prime, XTCE, PUS table, mission tables, C++ tables) reads this one view, so
that flight code and ground database come from the same list.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from gencube.core.values import local

from . import codec
from .spec import Spec, load_spec, normalise_field
from .validate import hand_written_hooks, radio_shape


def pascal(text: str) -> str:
    return "".join(p[:1].upper() + p[1:] for p in re.split(r"[^A-Za-z0-9]+", str(text)) if p)


def camel(text: str) -> str:
    p = pascal(text)
    return p[:1].lower() + p[1:]


def upper_snake(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "_", str(text)).strip("_").upper()


def component_name(protocol_id: str) -> str:
    return pascal(protocol_id) + "Manager"


@dataclass
class Channel:
    """One telemetry value: a field of a telemetry item, or one element of an array field."""

    item: str
    field_name: str
    element: int | None
    name: str            # PascalCase, unique within the unit
    raw_type: str        # u8 .. f64, string, bytes
    raw_bits: int        # width on the ground link
    eng_float: bool      # True when the engineering value is a real number
    unit: str | None
    coefficients: list[float]
    conv_kind: str
    class_field: str | None
    description: dict[str, str]
    number: int = 0      # 1-based across the unit
    field: Any = None

    @property
    def fpp_type(self) -> str:
        if self.raw_type == "string":
            return f"string size {max(1, self.raw_bits // 8)}"
        if self.eng_float:
            return "F64" if self.raw_type == "f64" else "F32"
        return {"u8": "U8", "i8": "I8", "u16": "U16", "i16": "I16", "u24": "U32", "i24": "I32", "u32": "U32", "i32": "I32",
                "u64": "U64", "i64": "I64", "f32": "F32", "f64": "F64", "bool": "U8"}[self.raw_type]


@dataclass
class Arg:
    name: str
    raw_type: str
    count: int | None
    unit: str | None
    eng_float: bool
    field: Any
    description: dict[str, str]

    @property
    def fpp_type(self) -> str:
        if self.raw_type in ("string", "text"):
            return f"string size {self.count or 40}"
        if self.raw_type == "bytes":
            return f"string size {2 * (self.count or 20)}"  # hexadecimal text
        if self.eng_float:
            return "F64" if self.raw_type == "f64" else "F32"
        return {"u8": "U8", "i8": "I8", "u16": "U16", "i16": "I16", "u24": "U32", "i24": "I32", "u32": "U32", "i32": "I32",
                "u64": "U64", "i64": "I64", "bool": "U8", "hex": "U32", "dec": "I32", "bitfield": "U32"}.get(self.raw_type, "U32")


@dataclass
class Cmd:
    name: str
    number: int
    args: list[Arg]
    class_op: str | None
    kind: str            # test, action, parameter, query, raw
    has_reply: bool
    description: dict[str, str]
    pattern: str | None = None   # set for a command that runs a transaction pattern
    pattern_index: int = 0


@dataclass
class Item:
    name: str
    number: int
    period_s: float | None
    channels: list[Channel]
    polled: bool
    description: dict[str, str]


@dataclass
class UnitModel:
    protocol: Any
    component: str
    unit_class: str
    shape: str | None
    family: str
    commands: list[Cmd]
    pattern_commands: list[Cmd]
    items: list[Item]
    hooks: list[str]
    class_ops: dict[str, str] = field(default_factory=dict)   # class operation -> command, item or hook

    @property
    def channels(self) -> list[Channel]:
        return [c for it in self.items for c in it.channels]


def _texts(text, fallback: Any = "") -> dict[str, str]:
    text = text or fallback or ""
    return {"en": local(text, "en"), "fr": local(text, "fr") or local(text, "en")}


def _raw(f) -> tuple[str, int, int | None]:
    """(base type, bits on the ground link per element, count)"""
    spec = codec.parse_type(f.type or ("bitfield" if f.bits else None))
    if f.bits:
        width = f.bits[1] - f.bits[0] + 1
        base = "u8" if width <= 8 else "u16" if width <= 16 else "u32" if width <= 32 else "u64"
        return base, {"u8": 8, "u16": 16, "u32": 32, "u64": 64}[base], None
    if spec.base == "hex":
        digits = spec.count or 8
        base = "u8" if digits <= 2 else "u16" if digits <= 4 else "u32" if digits <= 8 else "u64"
        return base, {"u8": 8, "u16": 16, "u32": 32, "u64": 64}[base], None
    if spec.base == "dec":
        return "i32", 32, None
    if spec.base == "float":
        return "f64", 64, None
    if spec.base == "text":
        return "string", 8 * 32, None
    if spec.base == "string":
        return "string", 8 * (spec.count or 32), None
    if spec.base == "bytes":
        return "bytes", 8 * (spec.count or 0), None
    if spec.base == "bitfield":
        return "u32", 32, None
    bits = 8 * (spec.size // (spec.count or 1))
    return spec.base, bits, spec.count if spec.is_array else None


def build_model(protocol, spec: Spec | None = None) -> UnitModel:
    spec = spec or load_spec()
    shape = radio_shape(protocol)
    resolved = spec.resolve(str(protocol.unit_class), shape)
    stream = set()
    for pat in protocol.patterns:
        if str(pat.use) == "stream_parse":
            stream.update(x.strip() for x in pat.roles.get("messages", "").split(","))
    items, number = [], 0
    for k, (name, tm) in enumerate(protocol.telemetry.items(), start=1):
        channels = []
        for f in tm.fields:
            base, bits, count = _raw(f)
            if base == "bytes":
                continue
            conv = f.convert
            kind = conv.kind if conv is not None else "none"
            is_float = base in ("f32", "f64") or kind in ("linear", "polynomial")
            for e in (range(count) if count else [None]):
                number += 1
                cname = pascal(name) + pascal(f.name) + ("" if e is None else str(e))
                cf = f.class_field
                if cf and e is not None:
                    cf = f"{cf}[{e}]"
                channels.append(Channel(name, f.name, e, cname, base, bits, is_float, f.unit, list(conv.coefficients) if conv is not None else [],
                                        kind, cf, _texts(f.description, _class_text(resolved, f.class_field)), number, f))
        items.append(Item(name, k, tm.period_s, channels, tm.request is not None and not (name in stream and str(protocol.family) == "ascii"), _texts(tm.description)))
    commands = []
    for k, (name, cmd) in enumerate(protocol.commands.items(), start=1):
        args = []
        for a in cmd.args:
            base, bits, count = _raw(a)
            spec_t = codec.parse_type(a.type or "u8")
            conv = a.convert
            is_float = base in ("f32", "f64") or (conv is not None and conv.kind in ("linear", "polynomial"))
            args.append(Arg(a.name, base if base != "string" or spec_t.base != "text" else "text", spec_t.count, a.unit, is_float, a, _texts(a.description)))
        op = resolved.operations.get(cmd.class_op) if cmd.class_op else None
        commands.append(Cmd(name, k, args, cmd.class_op, op.kind if op else "action", bool(cmd.reply), _texts(cmd.description, _op_text(resolved, cmd.class_op))))
    pattern_commands = []
    counts: dict[str, int] = {}
    n = len(commands)
    for pat in protocol.patterns:
        use = str(pat.use)
        index = counts.get(use, 0)
        counts[use] = index + 1
        if use in ("periodic_kick", "stream_parse", "write_then_read"):
            continue
        n += 1
        if use == "custom":
            pattern_commands.append(Cmd(f"run_{pat.hook}", n, [], None, "action", False, _texts(None, f"Hand-written sequence {pat.hook}."), "custom", index))
            continue
        role = {"poll_until_flag": "act", "start_wait_fetch": "start", "arm_then_act": "act"}.get(use)
        if use == "read_modify_write":
            tm = protocol.telemetry[pat.roles["read"]]
            args = [Arg(f.name, "u32", None, None, False, f, _texts(f.description)) for f in tm.fields if f.bits]
            pattern_commands.append(Cmd(f"modify_{pat.roles['read']}", n, args, None, "action", False,
                                        _texts(None, f"Read {pat.roles['read']}, change the given bit fields, write the word back."), use, index))
            continue
        base_cmd = next(c for c in commands if c.name == pat.roles[role])
        label = {"poll_until_flag": "and_wait", "start_wait_fetch": "and_fetch", "arm_then_act": "armed"}[use]
        pattern_commands.append(Cmd(f"{base_cmd.name}_{label}", n, base_cmd.args, None, "action", False,
                                    _texts(None, f"Transaction {use} around command {base_cmd.name}."), use, index))
    class_ops = {c.class_op: c.name for c in commands if c.class_op}
    for op, target in protocol.class_interface.items():
        class_ops.setdefault(op, target)
    return UnitModel(protocol, component_name(protocol.id), str(protocol.unit_class), shape, str(protocol.family), commands, pattern_commands,
                     items, hand_written_hooks(protocol, spec), class_ops)


def _class_text(resolved, class_field):
    if not class_field:
        return ""
    ct = resolved.telemetry.get(normalise_field(class_field)) or resolved.telemetry.get(normalise_field(class_field) + "[]")
    return ct.description if ct is not None and ct.description else ""


def _op_text(resolved, class_op):
    op = resolved.operations.get(class_op) if class_op else None
    return op.description if op is not None and op.description else ""
