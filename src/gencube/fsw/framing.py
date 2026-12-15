"""Framings of the closed list: build and check frames, and cut a byte stream into frames.

Every framer has four operations, because request and reply differ in several framings
(addresses swap, an acknowledge bit is set, only one direction carries a checksum):
``encode_request``, ``decode_request``, ``encode_reply``, ``decode_reply``. A stream framer
also has ``split``, which takes complete frames out of a buffer and drops bytes that
belong to no frame.
"""

from __future__ import annotations

import struct
from dataclasses import dataclass, field
from typing import Any

from . import checksums


class FrameError(Exception):
    """A frame that cannot be used. ``kind`` is checksum, short, format, nack or address."""

    def __init__(self, kind: str, detail: str = ""):
        super().__init__(f"{kind}: {detail}" if detail else kind)
        self.kind = kind
        self.detail = detail


@dataclass
class Message:
    ident: bytes | str = b""
    payload: bytes | str = b""
    meta: dict[str, Any] = field(default_factory=dict)


_INT = {"u8": (1, False), "i8": (1, True), "u16": (2, False), "i16": (2, True), "u24": (3, False), "i24": (3, True),
        "u32": (4, False), "i32": (4, True), "u64": (8, False), "i64": (8, True)}


class Framer:
    """Base: no frame, optional trailing checksum. Also the text variant with a terminator."""

    style = "none"
    stream = False
    id_len: int | None = None  # None: the whole command code is the identifier
    text = False

    def __init__(self, spec: dict, framing: dict, address: Any = None, family: str = "command_response"):
        self.params = {name: p.get("default") for name, p in (spec.get("params") or {}).items()}
        self.params.update(framing.get("params") or {})
        self.checksum = framing.get("checksum") or spec.get("default_checksum") or "none"
        self.endian = framing.get("endian") or "little"
        self.address = address
        self.family = family
        self.text = family == "ascii" and self.style in ("none", "ascii_line_crc32", "ascii_bracket_crc16_xmodem", "custom")

    # -- helpers --------------------------------------------------------------
    def _with_sum(self, body: bytes, direction: str) -> bytes:
        on = self.params.get("checksum_on", "both")
        if self.checksum == "none" or on not in ("both", direction):
            return body
        return body + checksums.to_bytes(self.checksum, body, self.endian)

    def _strip_sum(self, frame: bytes, direction: str) -> bytes:
        on = self.params.get("checksum_on", "both")
        n = checksums.size(self.checksum)
        if n == 0 or on not in ("both", direction):
            return frame
        if len(frame) < n:
            raise FrameError("short", "frame shorter than its checksum")
        body, got = frame[:-n], frame[-n:]
        if not checksums.verify(self.checksum, body, got, self.endian):
            raise FrameError("checksum")
        return body

    def overhead(self, direction: str = "reply") -> int | None:
        """Bytes added around a payload of known length; None when the frame length varies."""
        on = self.params.get("checksum_on", "both")
        return checksums.size(self.checksum) if on in ("both", direction) else 0

    # -- the four operations --------------------------------------------------
    def encode_request(self, ident, payload=b"") -> bytes:
        if self.text:
            return (str(ident) + str(payload or "")).encode("ascii") + str(self.params.get("terminator") or "").encode("ascii")
        return self._with_sum(bytes(ident) + bytes(payload), "request")

    def decode_request(self, frame: bytes) -> Message:
        if self.text:
            term = str(self.params.get("terminator") or "").encode("ascii")
            body = frame[: -len(term)] if term and frame.endswith(term) else frame
            return Message(body.decode("ascii", "replace"), "")
        return Message(b"", self._strip_sum(bytes(frame), "request"))

    def encode_reply(self, ident, payload=b"", ok: bool = True) -> bytes:
        if self.text and self.params.get("reply_format", "text") == "text":
            return str(payload).encode("ascii") + str(self.params.get("terminator") or "").encode("ascii")
        return self._with_sum(bytes(payload), "reply")

    def decode_reply(self, frame: bytes) -> Message:
        if self.text and self.params.get("reply_format", "text") == "text":
            term = str(self.params.get("terminator") or "").encode("ascii")
            body = frame[: -len(term)] if term and frame.endswith(term) else frame
            return Message("", body.decode("ascii", "replace"))
        return Message(b"", self._strip_sum(bytes(frame), "reply"))

    def split(self, buf: bytearray) -> tuple[list[bytes], int]:
        """Take complete frames out of ``buf``. Returns the frames and the count of bytes dropped."""
        term = str(self.params.get("terminator") or "").encode("ascii")
        if not term:
            if not buf:
                return [], 0
            frame = bytes(buf)
            del buf[:]
            return [frame], 0
        frames = []
        while True:
            pos = buf.find(term)
            if pos < 0:
                return frames, 0
            frames.append(bytes(buf[: pos + len(term)]))
            del buf[: pos + len(term)]


class SlipCrc16(Framer):
    style = "slip_crc16_ccitt"
    stream = True
    id_len = 1
    always_replies = True  # every request is acknowledged
    FEND, FESC, TFEND, TFESC = 0xC0, 0xDB, 0xDC, 0xDD
    POLL, ACK = 0x80, 0x20

    def _wrap(self, body: bytes) -> bytes:
        body = body + checksums.to_bytes(self.checksum, body, "little")
        out = bytearray([self.FEND])
        for byte in body:
            if byte == self.FEND:
                out += bytes([self.FESC, self.TFEND])
            elif byte == self.FESC:
                out += bytes([self.FESC, self.TFESC])
            else:
                out.append(byte)
        out.append(self.FEND)
        return bytes(out)

    def _unwrap(self, frame: bytes) -> bytes:
        data = bytes(frame).strip(bytes([self.FEND]))
        out = bytearray()
        i = 0
        while i < len(data):
            byte = data[i]
            if byte == self.FESC:
                i += 1
                if i >= len(data) or data[i] not in (self.TFEND, self.TFESC):
                    raise FrameError("format", "bad SLIP escape")
                out.append(self.FEND if data[i] == self.TFEND else self.FESC)
            else:
                out.append(byte)
            i += 1
        if len(out) < 2 + (3 if self.params.get("addressed", True) else 1):
            raise FrameError("short")
        body, got = bytes(out[:-2]), bytes(out[-2:])
        if not checksums.verify(self.checksum, body, got, "little"):
            raise FrameError("checksum")
        return body

    def _unit(self) -> int:
        dst = self.params.get("dst")
        return int(dst if dst is not None else (self.address or 0)) & 0xFF

    def encode_request(self, ident, payload=b"") -> bytes:
        cmd = bytes(ident)[0] & 0x1F
        if self.params.get("addressed", True):
            return self._wrap(bytes([self._unit(), int(self.params.get("src") or 0) & 0xFF, self.POLL | cmd]) + bytes(payload))
        return self._wrap(bytes([cmd]) + bytes(payload))

    def _decode(self, frame: bytes, to_unit: bool) -> Message:
        body = self._unwrap(frame)
        if self.params.get("addressed", True):
            dst, src, mcf = body[0], body[1], body[2]
            want = self._unit() if to_unit else int(self.params.get("src") or 0) & 0xFF
            if dst != want:
                raise FrameError("address", f"frame for {dst:#04x}")
            return Message(bytes([mcf & 0x1F]), body[3:], {"src": src, "dst": dst, "ack": bool(mcf & self.ACK), "poll": bool(mcf & self.POLL)})
        return Message(bytes([body[0] & 0x1F]), body[1:], {"ack": bool(body[0] & self.ACK)})

    def decode_request(self, frame: bytes) -> Message:
        return self._decode(frame, True)

    def encode_reply(self, ident, payload=b"", ok: bool = True) -> bytes:
        cmd = (bytes(ident)[0] & 0x1F) | (self.ACK if ok else 0)
        if self.params.get("addressed", True):
            return self._wrap(bytes([int(self.params.get("src") or 0) & 0xFF, self._unit(), self.POLL | cmd]) + bytes(payload))
        return self._wrap(bytes([cmd]) + bytes(payload))

    def decode_reply(self, frame: bytes) -> Message:
        msg = self._decode(frame, False)
        if not msg.meta.get("ack", True):
            raise FrameError("nack", "unit refused the command")
        return msg

    def overhead(self, direction: str = "reply") -> int | None:
        return None

    def split(self, buf: bytearray) -> tuple[list[bytes], int]:
        frames, dropped = [], 0
        while True:
            start = buf.find(bytes([self.FEND]))
            if start < 0:
                dropped += len(buf)
                del buf[:]
                return frames, dropped
            dropped += start
            del buf[:start]
            while len(buf) > 1 and buf[1] == self.FEND:  # back-to-back delimiters
                del buf[:1]
            end = buf.find(bytes([self.FEND]), 1)
            if end < 0:
                return frames, dropped
            frames.append(bytes(buf[: end + 1]))
            del buf[: end + 1]


class Esc1f(Framer):
    style = "esc_1f_som_eom"
    stream = True
    id_len = 1

    def _marks(self) -> tuple[int, int, int]:
        return int(self.params["esc"]), int(self.params["som"]), int(self.params["eom"])

    def _encode(self, ident, payload) -> bytes:
        esc, som, eom = self._marks()
        body = bytes(ident)[:1] + bytes(payload)
        body += checksums.to_bytes(self.checksum, body, self.endian)
        out = bytearray([esc, som])
        for byte in body:
            out.append(byte)
            if byte == esc:
                out.append(esc)
        out += bytes([esc, eom])
        return bytes(out)

    def _decode(self, frame: bytes) -> Message:
        esc, som, eom = self._marks()
        frame = bytes(frame)
        if len(frame) < 5 or frame[:2] != bytes([esc, som]) or frame[-2:] != bytes([esc, eom]):
            raise FrameError("format", "missing start or end mark")
        inner, out, i = frame[2:-2], bytearray(), 0
        while i < len(inner):
            if inner[i] == esc:
                if i + 1 >= len(inner) or inner[i + 1] != esc:
                    raise FrameError("format", "lone escape byte")
                i += 1
            out.append(inner[i])
            i += 1
        n = checksums.size(self.checksum)
        if n:
            if len(out) < n + 1 or not checksums.verify(self.checksum, bytes(out[:-n]), bytes(out[-n:]), self.endian):
                raise FrameError("checksum")
            out = out[:-n]
        return Message(bytes(out[:1]), bytes(out[1:]))

    encode_request = _encode

    def encode_reply(self, ident, payload=b"", ok: bool = True) -> bytes:
        return self._encode(ident, payload)

    decode_request = _decode
    decode_reply = _decode

    def overhead(self, direction: str = "reply") -> int | None:
        return None

    def split(self, buf: bytearray) -> tuple[list[bytes], int]:
        esc, som, eom = self._marks()
        frames, dropped = [], 0
        while True:
            start = buf.find(bytes([esc, som]))
            if start < 0:
                keep = 1 if buf and buf[-1] == esc else 0
                dropped += len(buf) - keep
                del buf[: len(buf) - keep]
                return frames, dropped
            dropped += start
            del buf[:start]
            i, end = 2, -1
            while i + 1 < len(buf):
                if buf[i] == esc:
                    if buf[i + 1] == eom:
                        end = i + 2
                        break
                    if buf[i + 1] == som:  # a new start inside: the first frame was cut short
                        end = -2
                        break
                    i += 2
                else:
                    i += 1
            if end == -1:
                return frames, dropped
            if end == -2:
                dropped += i
                del buf[:i]
                continue
            frames.append(bytes(buf[:end]))
            del buf[:end]


class SyncLenCrc32(Framer):
    style = "sync_len_crc32"
    stream = True

    def __init__(self, spec, framing, address=None, family="binary_framed"):
        super().__init__(spec, framing, address, family)
        self.sync = bytes(self.params["sync"])
        self.header = list(self.params["header"])
        self.hsize = sum(_INT[h["type"]][0] for h in self.header)
        self.id_len = next((_INT[h["type"]][0] for h in self.header if h.get("role") == "id"), 0)

    def _encode(self, ident, payload) -> bytes:
        payload = bytes(payload)
        out = bytearray(self.sync)
        for h in self.header:
            n, _ = _INT[h["type"]]
            role = h.get("role", "const")
            if role == "id":
                value = int.from_bytes(bytes(ident)[:n], "big")
            elif role == "length":
                value = len(payload)
            elif role == "header_length":
                value = len(self.sync) + self.hsize
            else:
                value = int(h.get("value") or 0)
            out += value.to_bytes(n, self.endian)
        out += payload
        out += checksums.to_bytes(self.checksum, bytes(out), "little")
        return bytes(out)

    def _decode(self, frame: bytes) -> Message:
        frame = bytes(frame)
        if len(frame) < len(self.sync) + self.hsize + 4 or frame[: len(self.sync)] != self.sync:
            raise FrameError("format", "no sync")
        if not checksums.verify(self.checksum, frame[:-4], frame[-4:], "little"):
            raise FrameError("checksum")
        pos, ident, length = len(self.sync), b"", None
        for h in self.header:
            n, _ = _INT[h["type"]]
            value = int.from_bytes(frame[pos: pos + n], self.endian)
            if h.get("role") == "id":
                ident = value.to_bytes(n, "big")
            elif h.get("role") == "length":
                length = value
            pos += n
        payload = frame[pos:-4]
        if length is not None and length != len(payload):
            raise FrameError("format", "length field does not match")
        return Message(ident, payload)

    encode_request = _encode

    def encode_reply(self, ident, payload=b"", ok: bool = True) -> bytes:
        return self._encode(ident, payload)

    decode_request = _decode
    decode_reply = _decode

    def overhead(self, direction: str = "reply") -> int | None:
        return len(self.sync) + self.hsize + 4

    def _later_frame(self, buf: bytearray) -> int:
        head = len(self.sync) + self.hsize
        pos = buf.find(self.sync, 1)
        while pos > 0:
            if len(buf) >= pos + head:
                length = self._length_at(buf[pos:])
                if length is not None and length <= 4096:
                    total = head + length + 4
                    if len(buf) >= pos + total and checksums.verify(self.checksum, bytes(buf[pos: pos + total - 4]), bytes(buf[pos + total - 4: pos + total]), "little"):
                        return pos
            pos = buf.find(self.sync, pos + 1)
        return 0

    def _length_at(self, buf: bytearray) -> int | None:
        pos = len(self.sync)
        for h in self.header:
            n, _ = _INT[h["type"]]
            if h.get("role") == "length":
                return int.from_bytes(buf[pos: pos + n], self.endian)
            pos += n
        return None

    def split(self, buf: bytearray) -> tuple[list[bytes], int]:
        frames, dropped = [], 0
        while True:
            start = buf.find(self.sync)
            if start < 0:
                keep = min(len(buf), len(self.sync) - 1)
                dropped += len(buf) - keep
                del buf[: len(buf) - keep]
                return frames, dropped
            dropped += start
            del buf[:start]
            length = self._length_at(buf) if len(buf) >= len(self.sync) + self.hsize else None
            total = len(self.sync) + self.hsize + (length or 0) + 4
            if len(buf) >= len(self.sync) + self.hsize and (length is None or length > 4096):
                dropped += 1
                del buf[:1]
                continue
            if length is None or len(buf) < total:
                later = self._later_frame(buf)   # a false sync must not hold back a whole frame behind it
                if later:
                    dropped += later
                    del buf[:later]
                    continue
                return frames, dropped
            frame = bytes(buf[:total])
            if checksums.verify(self.checksum, frame[:-4], frame[-4:], "little"):
                frames.append(frame)
                del buf[:total]
            else:  # false sync or damaged frame: step one byte and look again
                dropped += 1
                del buf[:1]
                self.bad = getattr(self, "bad", 0) + 1


class Ubx(Framer):
    style = "ubx"
    stream = True
    id_len = 2
    SYNC = b"\xB5\x62"

    def _encode(self, ident, payload) -> bytes:
        payload = bytes(payload)
        body = bytes(ident)[:2] + struct.pack("<H", len(payload)) + payload
        return self.SYNC + body + checksums.to_bytes("fletcher8", body)

    def _decode(self, frame: bytes) -> Message:
        frame = bytes(frame)
        if len(frame) < 8 or frame[:2] != self.SYNC:
            raise FrameError("format", "no sync")
        body = frame[2:-2]
        if not checksums.verify("fletcher8", body, frame[-2:]):
            raise FrameError("checksum")
        (length,) = struct.unpack("<H", body[2:4])
        if length != len(body) - 4:
            raise FrameError("format", "length field does not match")
        return Message(body[:2], body[4:])

    encode_request = _encode

    def encode_reply(self, ident, payload=b"", ok: bool = True) -> bytes:
        return self._encode(ident, payload)

    decode_request = _decode
    decode_reply = _decode

    def overhead(self, direction: str = "reply") -> int | None:
        return 8

    def split(self, buf: bytearray) -> tuple[list[bytes], int]:
        frames, dropped = [], 0
        while True:
            start = buf.find(self.SYNC)
            if start < 0:
                keep = 1 if buf and buf[-1] == self.SYNC[0] else 0
                dropped += len(buf) - keep
                del buf[: len(buf) - keep]
                return frames, dropped
            dropped += start
            del buf[:start]
            total = 8 + struct.unpack("<H", buf[4:6])[0] if len(buf) >= 6 else None
            if total is None or len(buf) < total:
                later = self._later_frame(buf)   # a false sync must not hold back a whole frame behind it
                if later:
                    dropped += later
                    del buf[:later]
                    continue
                return frames, dropped
            frame = bytes(buf[:total])
            if checksums.verify("fletcher8", frame[2:-2], frame[-2:]):
                frames.append(frame)
                del buf[:total]
            else:
                dropped += 1
                del buf[:1]
                self.bad = getattr(self, "bad", 0) + 1


def _ubx_later(self, buf: bytearray) -> int:
    pos = buf.find(self.SYNC, 1)
    while pos > 0:
        if len(buf) >= pos + 6:
            total = 8 + struct.unpack("<H", buf[pos + 4: pos + 6])[0]
            if len(buf) >= pos + total and checksums.verify("fletcher8", bytes(buf[pos + 2: pos + total - 2]), bytes(buf[pos + total - 2: pos + total])):
                return pos
        pos = buf.find(self.SYNC, pos + 1)
    return 0


Ubx._later_frame = _ubx_later


class _TextFramer(Framer):
    stream = True
    text = True

    def encode_request(self, ident, payload="") -> bytes:
        return self._wrap(str(ident) + str(payload or ""))

    def encode_reply(self, ident, payload="", ok: bool = True) -> bytes:
        return self._wrap(str(payload))

    def decode_request(self, frame: bytes) -> Message:
        return Message(self._unwrap(frame), "")

    def decode_reply(self, frame: bytes) -> Message:
        return Message("", self._unwrap(frame))

    def overhead(self, direction: str = "reply") -> int | None:
        return None


class AsciiLineCrc32(_TextFramer):
    style = "ascii_line_crc32"

    def _wrap(self, text: str) -> bytes:
        raw = text.encode("ascii")
        return raw + b" " + f"{checksums.compute('crc32', raw):08X}".encode() + str(self.params["terminator"]).encode("ascii")

    def _unwrap(self, frame: bytes) -> str:
        term = str(self.params["terminator"]).encode("ascii")
        body = bytes(frame)
        if term and body.endswith(term):
            body = body[: -len(term)]
        if len(body) < 9 or body[-9:-8] != b" ":
            raise FrameError("format", "no checksum field")
        text, got = body[:-9], body[-8:]
        try:
            ok = int(got, 16) == checksums.compute("crc32", text)
        except ValueError:
            raise FrameError("format", "checksum is not hexadecimal") from None
        if not ok:
            raise FrameError("checksum")
        return text.decode("ascii", "replace")

    def split(self, buf: bytearray) -> tuple[list[bytes], int]:
        term = str(self.params["terminator"]).encode("ascii")
        frames = []
        while True:
            pos = buf.find(term)
            if pos < 0:
                return frames, 0
            frames.append(bytes(buf[: pos + len(term)]))
            del buf[: pos + len(term)]


class AsciiBracketCrc16(_TextFramer):
    style = "ascii_bracket_crc16_xmodem"

    def _wrap(self, text: str) -> bytes:
        raw = text.encode("ascii")
        return b"<" + raw + b":" + f"{checksums.compute('crc16_xmodem', raw):04X}".encode() + b">"

    def _unwrap(self, frame: bytes) -> str:
        body = bytes(frame)
        if len(body) < 7 or body[:1] != b"<" or body[-1:] != b">" or body[-6:-5] != b":":
            raise FrameError("format", "not a bracket frame")
        text, got = body[1:-6], body[-5:-1]
        try:
            ok = int(got, 16) == checksums.compute("crc16_xmodem", text)
        except ValueError:
            raise FrameError("format", "checksum is not hexadecimal") from None
        if not ok:
            raise FrameError("checksum")
        return text.decode("ascii", "replace")

    def split(self, buf: bytearray) -> tuple[list[bytes], int]:
        frames, dropped = [], 0
        while True:
            start = buf.find(b"<")
            if start < 0:
                dropped += len(buf)
                del buf[:]
                return frames, dropped
            dropped += start
            del buf[:start]
            end = buf.find(b">")
            if end < 0:
                return frames, dropped
            again = buf.find(b"<", 1, end)
            if again > 0:  # a new start before the end: drop the cut frame
                dropped += again
                del buf[:again]
                continue
            frames.append(bytes(buf[: end + 1]))
            del buf[: end + 1]


class Nmea0183(_TextFramer):
    """Built-in hook ``nmea0183`` of the custom framing."""

    style = "custom"

    def _wrap(self, text: str) -> bytes:
        raw = text.encode("ascii")
        return b"$" + raw + b"*" + f"{checksums.compute('nmea_xor', raw):02X}".encode() + b"\r\n"

    def _unwrap(self, frame: bytes) -> str:
        body = bytes(frame).rstrip(b"\r\n")
        if len(body) < 4 or body[:1] != b"$" or body[-3:-2] != b"*":
            raise FrameError("format", "not an NMEA sentence")
        text, got = body[1:-3], body[-2:]
        try:
            ok = int(got, 16) == checksums.compute("nmea_xor", text)
        except ValueError:
            raise FrameError("format", "checksum is not hexadecimal") from None
        if not ok:
            raise FrameError("checksum")
        return text.decode("ascii", "replace")

    def decode_reply(self, frame: bytes) -> Message:
        text = self._unwrap(frame)
        ident, _, rest = text.partition(",")
        return Message(ident, rest)

    def encode_reply(self, ident, payload="", ok: bool = True) -> bytes:
        return self._wrap(f"{ident},{payload}" if ident else str(payload))

    def split(self, buf: bytearray) -> tuple[list[bytes], int]:
        frames, dropped = [], 0
        while True:
            start = buf.find(b"$")
            if start < 0:
                dropped += len(buf)
                del buf[:]
                return frames, dropped
            dropped += start
            del buf[:start]
            end = buf.find(b"\n")
            if end < 0:
                return frames, dropped
            again = buf.find(b"$", 1, end)
            if again > 0:
                dropped += again
                del buf[:again]
                continue
            frames.append(bytes(buf[: end + 1]))
            del buf[: end + 1]


class Csp(Framer):
    """CSP version 1 header (4 bytes, big-endian) with optional CRC-32C over the payload."""

    style = "csp"
    id_len = 1
    F_CRC = 0x01

    def _pack(self, src: int, dst: int, dport: int, sport: int, payload: bytes) -> bytes:
        flags = self.F_CRC if self.checksum == "crc32c" else 0
        header = ((int(self.params["priority"]) & 3) << 30) | ((src & 31) << 25) | ((dst & 31) << 20) | ((dport & 63) << 14) | ((sport & 63) << 8) | flags
        out = struct.pack(">I", header) + payload
        if flags:
            out += checksums.to_bytes("crc32c", payload, "big")
        return out

    def _unpack(self, frame: bytes) -> Message:
        frame = bytes(frame)
        if len(frame) < 4:
            raise FrameError("short")
        (header,) = struct.unpack(">I", frame[:4])
        meta = {"priority": header >> 30, "src": (header >> 25) & 31, "dst": (header >> 20) & 31,
                "dport": (header >> 14) & 63, "sport": (header >> 8) & 63, "flags": header & 0xFF}
        payload = frame[4:]
        if meta["flags"] & self.F_CRC:
            if len(payload) < 4 or not checksums.verify("crc32c", payload[:-4], payload[-4:], "big"):
                raise FrameError("checksum")
            payload = payload[:-4]
        return Message(bytes([meta["dport"]]), payload, meta)

    def encode_request(self, ident, payload=b"") -> bytes:
        return self._pack(int(self.params["src_node"]), int(self.address or 0), bytes(ident)[0], int(self.params["src_port"]), bytes(payload))

    def decode_request(self, frame: bytes) -> Message:
        msg = self._unpack(frame)
        if msg.meta["dst"] != int(self.address or 0) & 31:
            raise FrameError("address", f"packet for node {msg.meta['dst']}")
        return msg

    def encode_reply(self, ident, payload=b"", ok: bool = True) -> bytes:
        return self._pack(int(self.address or 0), int(self.params["src_node"]), int(self.params["src_port"]), bytes(ident)[0], bytes(payload))

    def decode_reply(self, frame: bytes) -> Message:
        msg = self._unpack(frame)
        if msg.meta["dst"] != int(self.params["src_node"]) & 31:
            raise FrameError("address", f"packet for node {msg.meta['dst']}")
        return Message(bytes([msg.meta["sport"]]), msg.payload, msg.meta)

    def overhead(self, direction: str = "reply") -> int | None:
        return 4 + (4 if self.checksum == "crc32c" else 0)


class Sdo(Framer):
    """CANopen expedited SDO transfer (family F). A frame here is the 11-bit identifier on two bytes, then eight data bytes.

    The command code is index high, index low, sub-index. Only expedited transfers of one to four bytes are covered.
    """

    style = "none"
    id_len = 3
    always_replies = True

    def _node(self) -> int:
        return int(self.address or 0) & 0x7F

    def encode_request(self, ident, payload=b"") -> bytes:
        idx_hi, idx_lo, sub = bytes(ident)[:3]
        payload = bytes(payload)
        if payload:  # download
            cs = 0x23 | ((4 - len(payload)) << 2)
            data = bytes([cs, idx_lo, idx_hi, sub]) + payload.ljust(4, b"\0")
        else:  # upload
            data = bytes([0x40, idx_lo, idx_hi, sub, 0, 0, 0, 0])
        return struct.pack(">H", 0x600 + self._node()) + data

    def decode_request(self, frame: bytes) -> Message:
        frame = bytes(frame)
        if len(frame) != 10:
            raise FrameError("short")
        (cob,) = struct.unpack(">H", frame[:2])
        if cob != 0x600 + self._node():
            raise FrameError("address", f"identifier {cob:#05x}")
        cs, idx_lo, idx_hi, sub = frame[2:6]
        if cs == 0x40:
            return Message(bytes([idx_hi, idx_lo, sub]), b"", {"upload": True})
        if cs & 0xE3 == 0x23:
            n = 4 - ((cs >> 2) & 3)
            return Message(bytes([idx_hi, idx_lo, sub]), frame[6: 6 + n], {"upload": False})
        raise FrameError("format", f"command specifier {cs:#04x}")

    def encode_reply(self, ident, payload=b"", ok: bool = True) -> bytes:
        idx_hi, idx_lo, sub = bytes(ident)[:3]
        payload = bytes(payload)
        if not ok:
            data = bytes([0x80, idx_lo, idx_hi, sub, 0, 0, 0, 0x08])  # general error
        elif payload:
            data = bytes([0x43 | ((4 - len(payload)) << 2), idx_lo, idx_hi, sub]) + payload.ljust(4, b"\0")
        else:
            data = bytes([0x60, idx_lo, idx_hi, sub, 0, 0, 0, 0])
        return struct.pack(">H", 0x580 + self._node()) + data

    def decode_reply(self, frame: bytes) -> Message:
        frame = bytes(frame)
        if len(frame) != 10:
            raise FrameError("short")
        (cob,) = struct.unpack(">H", frame[:2])
        if cob != 0x580 + self._node():
            raise FrameError("address", f"identifier {cob:#05x}")
        cs, idx_lo, idx_hi, sub = frame[2:6]
        ident = bytes([idx_hi, idx_lo, sub])
        if cs == 0x80:
            raise FrameError("nack", "SDO abort")
        if cs == 0x60:
            return Message(ident, b"")
        if cs & 0xE3 == 0x43:
            return Message(ident, frame[6: 6 + 4 - ((cs >> 2) & 3)])
        raise FrameError("format", f"command specifier {cs:#04x}")

    def overhead(self, direction: str = "reply") -> int | None:
        return None


_STYLES = {c.style: c for c in (Framer, SlipCrc16, Esc1f, SyncLenCrc32, Ubx, AsciiLineCrc32, AsciiBracketCrc16, Csp)}
BUILTIN_HOOKS = {"nmea0183": Nmea0183}


def make_framer(spec, framing: dict, address: Any = None, family: str = "command_response", hooks: dict | None = None) -> Framer:
    """Build the framer of a record. ``framing`` is the record's framing block as a plain mapping."""
    style = str(framing.get("style") or "none")
    if family == "canopen":
        return Sdo(spec.framings["none"], framing, address, family)
    if style == "custom":
        hook = framing.get("hook")
        cls = (hooks or {}).get(hook) or BUILTIN_HOOKS.get(hook)
        if cls is None:
            raise FrameError("format", f"framing hook {hook!r} is hand-written and was not supplied")
        return cls(spec.framings["custom"], framing, address, family)
    return _STYLES[style](spec.framings[style], framing, address, family)
