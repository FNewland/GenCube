"""Checksum rules of the closed list in ``data/protocols/framings.yaml``."""

from __future__ import annotations

import zlib
from functools import lru_cache


def _reflect(value: int, width: int) -> int:
    out = 0
    for _ in range(width):
        out = (out << 1) | (value & 1)
        value >>= 1
    return out


@lru_cache(maxsize=None)
def _table(width: int, poly: int, refin: bool) -> tuple[int, ...]:
    mask = (1 << width) - 1
    table = []
    for byte in range(256):
        if refin:
            reg = byte
            rpoly = _reflect(poly, width)
            for _ in range(8):
                reg = (reg >> 1) ^ rpoly if reg & 1 else reg >> 1
        else:
            reg = byte << (width - 8)
            for _ in range(8):
                reg = ((reg << 1) ^ poly) & mask if reg & (1 << (width - 1)) else (reg << 1) & mask
        table.append(reg & mask)
    return tuple(table)


def crc(data: bytes, width: int, poly: int, init: int, refin: bool, xorout: int) -> int:
    """Table-driven CRC. ``refin`` also selects a reflected output (true for every rule used here)."""
    table = _table(width, poly, refin)
    mask = (1 << width) - 1
    reg = _reflect(init, width) if refin else init
    for byte in data:
        if refin:
            reg = (reg >> 8) ^ table[(reg ^ byte) & 0xFF]
        else:
            reg = ((reg << 8) & mask) ^ table[((reg >> (width - 8)) ^ byte) & 0xFF]
    return (reg ^ xorout) & mask


def fletcher8(data: bytes) -> int:
    a = b = 0
    for byte in data:
        a = (a + byte) & 0xFF
        b = (b + a) & 0xFF
    return (a << 8) | b  # sent as A then B


def xor8(data: bytes) -> int:
    out = 0
    for byte in data:
        out ^= byte
    return out


RULES = {
    "none": (0, lambda d: 0),
    "sum8": (1, lambda d: sum(d) & 0xFF),
    "xor8": (1, xor8),
    "nmea_xor": (1, xor8),
    "crc8": (1, lambda d: crc(d, 8, 0x07, 0x00, False, 0x00)),
    "crc16_ccitt_false": (2, lambda d: crc(d, 16, 0x1021, 0xFFFF, False, 0x0000)),
    "crc16_xmodem": (2, lambda d: crc(d, 16, 0x1021, 0x0000, False, 0x0000)),
    "crc16_mcrf4xx": (2, lambda d: crc(d, 16, 0x1021, 0xFFFF, True, 0x0000)),
    "crc16_x25": (2, lambda d: crc(d, 16, 0x1021, 0xFFFF, True, 0xFFFF)),
    "crc32": (4, lambda d: zlib.crc32(d) & 0xFFFFFFFF),
    "crc32c": (4, lambda d: crc(d, 32, 0x1EDC6F41, 0xFFFFFFFF, True, 0xFFFFFFFF)),
    "fletcher8": (2, fletcher8),
}


def size(rule: str) -> int:
    return RULES[rule][0]


def compute(rule: str, data: bytes) -> int:
    return RULES[rule][1](bytes(data))


def to_bytes(rule: str, data: bytes, endian: str = "little") -> bytes:
    """The checksum of ``data`` as the bytes that go on the wire."""
    n = size(rule)
    if n == 0:
        return b""
    if rule == "fletcher8":
        return compute(rule, data).to_bytes(2, "big")
    return compute(rule, data).to_bytes(n, endian)


def verify(rule: str, data: bytes, received: bytes, endian: str = "little") -> bool:
    return to_bytes(rule, data, endian) == bytes(received)
