"""Field packing and unpacking, raw-to-engineering conversion, text templates."""

from __future__ import annotations

import re
import struct
from dataclasses import dataclass
from typing import Any, Iterable

_INT = {"u8": (1, False), "i8": (1, True), "u16": (2, False), "i16": (2, True), "u24": (3, False), "i24": (3, True),
        "u32": (4, False), "i32": (4, True), "u64": (8, False), "i64": (8, True), "bool": (1, False)}
_FLOAT = {"f32": (4, "f"), "f64": (8, "d")}
_TYPE = re.compile(r"^([a-z]+[0-9]*)(?:\[(\d+)\])?$")
TEXT_TYPES = ("hex", "dec", "float", "text")


class CodecError(ValueError):
    pass


@dataclass(frozen=True)
class TypeSpec:
    base: str
    count: int | None  # element count for arrays, byte count for bytes/string, digit count for hex
    size: int | None   # size in bytes of a binary type; None when open-ended or text

    @property
    def is_text(self) -> bool:
        return self.base in TEXT_TYPES

    @property
    def is_array(self) -> bool:
        return self.count is not None and self.base in {**_INT, **_FLOAT}


def parse_type(text: str | None) -> TypeSpec:
    """Parse a field type such as ``u16``, ``i24``, ``f32[3]``, ``bytes[8]``, ``string[16]``, ``bitfield`` or ``hex[4]``."""
    if not text:
        raise CodecError("field has no type")
    m = _TYPE.match(text.strip())
    if not m:
        raise CodecError(f"unknown field type {text!r}")
    base, count = m.group(1), int(m.group(2)) if m.group(2) else None
    if base in _INT:
        return TypeSpec(base, count, _INT[base][0] * (count or 1))
    if base in _FLOAT:
        return TypeSpec(base, count, _FLOAT[base][0] * (count or 1))
    if base in ("bytes", "string"):
        return TypeSpec(base, count, count)
    if base == "bitfield":
        return TypeSpec(base, None, None)
    if base in TEXT_TYPES:
        return TypeSpec(base, count, None)
    raise CodecError(f"unknown field type {text!r}")


def _get(field: Any, name: str, default=None):
    return field.get(name, default) if isinstance(field, dict) else getattr(field, name, default)


@dataclass
class Slot:
    field: Any
    name: str
    spec: TypeSpec
    offset: int
    size: int | None      # None: runs to the end of the block
    bits: tuple[int, int] | None


def layout(fields: Iterable[Any]) -> list[Slot]:
    """Place fields in a block. A field with an offset sits there; others follow the one before.

    Consecutive bit fields at the same place share one word. The word is as wide as the field's
    integer type when it has one; ``bitfield`` takes the smallest width that holds the highest bit of the group.
    """
    fields = list(fields)
    slots: list[Slot] = []
    cursor = 0
    i = 0
    while i < len(fields):
        f = fields[i]
        bits = _get(f, "bits")
        spec = parse_type(_get(f, "type") or ("bitfield" if bits else None))
        if spec.is_text:
            raise CodecError(f"text type {spec.base} in a binary block (field {_get(f, 'name')})")
        offset = _get(f, "offset")
        start = cursor if offset is None else int(offset)
        if bits:
            group = [f]
            j = i + 1
            while j < len(fields) and _get(fields[j], "bits") and _get(fields[j], "offset") in (None, offset):
                group.append(fields[j])
                j += 1
            width = 0
            for g in group:
                gs = parse_type(_get(g, "type") or "bitfield")
                width = max(width, gs.size or 0, _get(g, "bits")[1] // 8 + 1)
            for g in group:
                first, last = _get(g, "bits")
                if first > last:
                    raise CodecError(f"bit field {_get(g, 'name')}: first bit above last bit")
                slots.append(Slot(g, _get(g, "name"), parse_type(_get(g, "type") or "bitfield"), start, width, (int(first), int(last))))
            cursor = max(cursor, start + width)
            i = j
            continue
        slots.append(Slot(f, _get(f, "name"), spec, start, spec.size, None))
        if spec.size is not None:
            cursor = max(cursor, start + spec.size)
        i += 1
    return slots


def block_size(fields: Iterable[Any]) -> int | None:
    """Size in bytes of a block of fields; None when a field is open-ended."""
    size = 0
    for slot in layout(fields):
        if slot.size is None:
            return None
        size = max(size, slot.offset + slot.size)
    return size


def _pack_scalar(base: str, value: Any, endian: str) -> bytes:
    if base in _FLOAT:
        return struct.pack(("<" if endian == "little" else ">") + _FLOAT[base][1], float(value or 0.0))
    n, signed = _INT[base]
    value = int(round(value or 0))
    lo, hi = (-(1 << (8 * n - 1)), (1 << (8 * n - 1)) - 1) if signed else (0, (1 << (8 * n)) - 1)
    if not lo <= value <= hi:
        raise CodecError(f"value {value} does not fit {base}")
    return value.to_bytes(n, endian, signed=signed)


def _unpack_scalar(base: str, data: bytes, endian: str) -> Any:
    if base in _FLOAT:
        return struct.unpack(("<" if endian == "little" else ">") + _FLOAT[base][1], data)[0]
    n, signed = _INT[base]
    return int.from_bytes(data, endian, signed=signed)


def pack_fields(fields: Iterable[Any], values: dict[str, Any], endian: str = "little", total: int | None = None) -> bytes:
    """Pack raw values into a block. Bit fields are written last, so they win over a word field that covers them."""
    slots = layout(fields)
    size = total or 0
    for s in slots:
        length = s.size if s.size is not None else len(_as_bytes(values.get(s.name), s.spec))
        size = max(size, s.offset + length)
    buf = bytearray(size)
    for s in (x for x in slots if not x.bits):
        value = values.get(s.name)
        if s.spec.base in ("bytes", "string"):
            raw = _as_bytes(value, s.spec)
            if s.size is not None:
                raw = raw[: s.size].ljust(s.size, b"\0")
        elif s.spec.is_array:
            items = list(value or [])
            items += [0] * (s.spec.count - len(items))
            raw = b"".join(_pack_scalar(s.spec.base, v, endian) for v in items[: s.spec.count])
        else:
            raw = _pack_scalar(s.spec.base, value, endian)
        buf[s.offset: s.offset + len(raw)] = raw
    for s in (x for x in slots if x.bits):
        first, last = s.bits
        word = int.from_bytes(buf[s.offset: s.offset + s.size], endian)
        mask = ((1 << (last - first + 1)) - 1) << first
        value = int(values.get(s.name) or 0)
        if value < 0 or value > mask >> first:
            raise CodecError(f"value {value} does not fit bit field {s.name}")
        word = (word & ~mask) | (value << first)
        buf[s.offset: s.offset + s.size] = word.to_bytes(s.size, endian)
    return bytes(buf)


def _as_bytes(value: Any, spec: TypeSpec) -> bytes:
    if value is None:
        return b""
    if isinstance(value, str):
        return value.encode("ascii", "replace")
    return bytes(value)


def unpack_fields(fields: Iterable[Any], data: bytes, endian: str = "little") -> dict[str, Any]:
    """Slice raw values out of a block."""
    data = bytes(data)
    out: dict[str, Any] = {}
    for s in layout(fields):
        end = len(data) if s.size is None else s.offset + s.size
        if end > len(data):
            raise CodecError(f"block of {len(data)} bytes is too short for field {s.name}")
        chunk = data[s.offset: end]
        if s.bits:
            first, last = s.bits
            out[s.name] = (int.from_bytes(chunk, endian) >> first) & ((1 << (last - first + 1)) - 1)
        elif s.spec.base == "bytes":
            out[s.name] = chunk
        elif s.spec.base == "string":
            out[s.name] = chunk.split(b"\0", 1)[0].decode("ascii", "replace")
        elif s.spec.is_array:
            n = s.spec.size // s.spec.count
            out[s.name] = [_unpack_scalar(s.spec.base, chunk[k * n: (k + 1) * n], endian) for k in range(s.spec.count)]
        else:
            out[s.name] = _unpack_scalar(s.spec.base, chunk, endian)
    return out


# -- conversion ---------------------------------------------------------------

def _conv(field: Any):
    conv = _get(field, "convert")
    kind = str(_get(conv, "kind", "none")) if conv is not None else "none"
    return conv, kind


def to_eng(field: Any, raw: Any) -> Any:
    """Raw value to engineering value. A vendor curve is left raw: it needs a hand-written hook."""
    conv, kind = _conv(field)
    if raw is None or kind in ("none", "vendor_curve"):
        return raw
    if isinstance(raw, list):
        return [to_eng(field, r) for r in raw]
    if kind in ("linear", "polynomial"):
        coeff = list(_get(conv, "coefficients") or [])
        return sum(c * float(raw) ** k for k, c in enumerate(coeff))
    if kind == "lookup":
        table = _get(conv, "table") or {}
        return table.get(str(raw), table.get(raw, raw))
    return raw


def to_raw(field: Any, eng: Any) -> Any:
    """Engineering value to raw value, for command arguments and simulators. Exact for linear conversions and lookups."""
    conv, kind = _conv(field)
    if eng is None or kind in ("none", "vendor_curve"):
        return eng
    if isinstance(eng, list):
        return [to_raw(field, e) for e in eng]
    spec = parse_type(_get(field, "type") or ("bitfield" if _get(field, "bits") else "f64"))
    integer = spec.base in _INT or spec.base in ("bitfield", "hex", "dec")
    if kind in ("linear", "polynomial"):
        coeff = list(_get(conv, "coefficients") or [])
        if len(coeff) == 2 and coeff[1] != 0:
            raw = (float(eng) - coeff[0]) / coeff[1]
        elif len(coeff) == 1:
            raw = 0.0
        else:  # monotonic polynomial: bisection over the raw range of the type
            lo, hi = _raw_range(field, spec)
            f = lambda x: sum(c * x ** k for k, c in enumerate(coeff)) - float(eng)
            if f(lo) * f(hi) > 0:
                raise CodecError(f"value {eng} is outside the range of field {_get(field, 'name')}")
            for _ in range(80):
                mid = (lo + hi) / 2
                if f(lo) * f(mid) <= 0:
                    hi = mid
                else:
                    lo = mid
            raw = (lo + hi) / 2
        return int(round(raw)) if integer else raw
    if kind == "lookup":
        for key, value in (_get(conv, "table") or {}).items():
            if value == eng:
                return int(key)
        return eng
    return eng


def _raw_range(field: Any, spec: TypeSpec) -> tuple[float, float]:
    bits = _get(field, "bits")
    if bits:
        return 0.0, float((1 << (bits[1] - bits[0] + 1)) - 1)
    if spec.base in _INT:
        n, signed = _INT[spec.base]
        return (-(1 << (8 * n - 1)), (1 << (8 * n - 1)) - 1) if signed else (0, (1 << (8 * n)) - 1)
    if spec.base == "hex":
        return 0.0, float(16 ** (spec.count or 8) - 1)
    return -1e12, 1e12


def raw_range(field: Any) -> tuple[int, int] | None:
    """Integer range of a field's raw value; None for floats, bytes and text."""
    spec = parse_type(_get(field, "type") or ("bitfield" if _get(field, "bits") else None))
    if spec.base in ("f32", "f64", "float", "bytes", "string", "text"):
        return None
    if spec.base == "dec":
        return -(10 ** 6), 10 ** 6
    if spec.base == "bool" and not _get(field, "bits"):
        return 0, 1
    lo, hi = _raw_range(field, spec)
    return int(lo), int(hi)


# -- text protocols -----------------------------------------------------------

_PLACE = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)\}")


def format_text(spec: TypeSpec, value: Any) -> str:
    if value is None:
        return ""
    if spec.base == "hex":
        text = f"{int(value):0{spec.count or 1}X}"
        if spec.count and len(text) > spec.count:
            raise CodecError(f"value {value} does not fit hex[{spec.count}]")
        return text
    if spec.base == "dec":
        return str(int(value))
    if spec.base == "float":
        return "%.9g" % float(value)
    if spec.base in ("bytes",):
        return bytes(value).hex().upper()
    return str(value)


def parse_text(spec: TypeSpec, text: str) -> Any:
    text = text.strip() if spec.base != "text" else text
    if text == "" and spec.base != "text":
        return None
    try:
        if spec.base == "hex":
            return int(text, 16)
        if spec.base == "dec":
            return int(text)
        if spec.base == "float":
            return float(text)
    except ValueError:
        raise CodecError(f"{text!r} is not a {spec.base} value") from None
    return text


def render_template(template: str, fields: Iterable[Any], values: dict[str, Any]) -> str:
    """Fill ``{name}`` places of a text command with the arguments, each written as its type says."""
    by_name = {_get(f, "name"): f for f in fields}

    def sub(m):
        name = m.group(1)
        if name not in by_name:
            raise CodecError(f"template names {name!r}, which is not an argument")
        return format_text(parse_type(_get(by_name[name], "type") or "text"), values.get(name))

    return _PLACE.sub(sub, template)


def template_regex(template: str, fields: Iterable[Any]) -> re.Pattern:
    """A pattern that recognises a rendered template and captures its arguments (used by simulators)."""
    by_name = {_get(f, "name"): f for f in fields}
    out, pos = "", 0
    for m in _PLACE.finditer(template):
        out += re.escape(template[pos: m.start()])
        spec = parse_type(_get(by_name.get(m.group(1), {}), "type") or "text")
        if spec.base == "hex":
            body = f"[0-9A-Fa-f]{{{spec.count}}}" if spec.count else "[0-9A-Fa-f]+"
        elif spec.base == "dec":
            body = r"-?\d+"
        elif spec.base == "float":
            body = r"-?(?:\d+\.?\d*(?:[eE][-+]?\d+)?|inf|nan)"
        else:
            body = ".*?"
        out += f"(?P<{m.group(1)}>{body})"
        pos = m.end()
    return re.compile(out + re.escape(template[pos:]), re.S)


def text_slots(fields: Iterable[Any]) -> list[tuple[Any, int]]:
    """Token index of each field of a text reply. A field with an offset sits at that token; others take the next one.
    Bit fields that share a token with a word field read bits of the same number."""
    out, nxt = [], 0
    for f in fields:
        offset = _get(f, "offset")
        if offset is None:
            index = nxt
            nxt += 1
        else:
            index = int(offset)
            nxt = max(nxt, index + 1)
        out.append((f, index))
    return out


def join_text(fields: Iterable[Any], values: dict[str, Any], sep: str, prefix: str = "") -> str:
    slots = text_slots(fields)
    count = max((i for _, i in slots), default=-1) + 1
    tokens: list[Any] = [None] * count
    specs: list[Any] = [None] * count
    for f, i in slots:  # whole-token fields first
        if not _get(f, "bits"):
            tokens[i] = values.get(_get(f, "name"))
            specs[i] = parse_type(_get(f, "type") or "text")
    for f, i in slots:  # bit fields patch their token
        bits = _get(f, "bits")
        if bits:
            first, last = bits
            mask = ((1 << (last - first + 1)) - 1) << first
            tokens[i] = (int(tokens[i] or 0) & ~mask) | ((int(values.get(_get(f, "name")) or 0) << first) & mask)
            specs[i] = specs[i] or parse_type(_get(f, "type") or "hex")
    parts = [format_text(specs[i] or parse_type("text"), tokens[i]) for i in range(count)]
    return prefix + (sep.join(parts) if sep else "".join(parts))


def split_text(fields: Iterable[Any], text: str, sep: str, prefix: str = "") -> dict[str, Any]:
    """Parse a text reply: tokens separated by ``sep``; with an empty separator every token is hex[N]."""
    slots = text_slots(fields)
    if prefix:
        if not text.startswith(prefix):
            raise CodecError(f"reply does not start with {prefix!r}")
        text = text[len(prefix):]
    count = max((i for _, i in slots), default=-1) + 1
    if sep:
        parts = text.split(sep)
    else:
        parts, pos = [], 0
        widths: dict[int, int] = {}
        for f, i in slots:
            spec = parse_type(_get(f, "type") or "text")
            if spec.base != "hex" or not spec.count:
                raise CodecError("a reply without separator needs hex[N] fields")
            widths[i] = spec.count
        for i in range(count):
            parts.append(text[pos: pos + widths.get(i, 0)])
            pos += widths.get(i, 0)
    out: dict[str, Any] = {}
    for f, i in slots:
        spec = parse_type(_get(f, "type") or "text")
        if i >= len(parts) or (not sep and len(parts[i]) < (spec.count or 0)):
            raise CodecError(f"reply has {len(parts)} fields; field {_get(f, 'name')} is number {i + 1}")
        value = parse_text(spec, parts[i])
        bits = _get(f, "bits")
        if bits and value is not None:
            value = (int(value) >> bits[0]) & ((1 << (bits[1] - bits[0] + 1)) - 1)
        out[_get(f, "name")] = value
    return out
