"""Run time of the generated unit simulators.

A simulator answers on a :class:`gencube.fsw.bus.VirtualBus` the way the record says the unit
does: it recognises requests, returns telemetry packed from a settable state, applies commands
to that state and plays the unit's side of the transaction patterns. Faults can be injected.
The simulator reads requests and writes replies, the reverse of the reference encoder.
"""

from __future__ import annotations

import random
import re
from dataclasses import dataclass
from typing import Any

from gencube.core import UnitProtocol

from . import codec
from .bus import STREAM_BUSES
from .engine import io_spec, pattern_param, pick_transport
from .framing import FrameError, make_framer
from .records import plain
from .spec import load_spec


@dataclass
class Faults:
    """Fault injection. ``count`` limits how many replies are affected; None means until cleared."""

    silent: bool = False          # send no reply
    corrupt: bool = False         # flip one bit of the last byte of the reply
    truncate: int | None = None   # keep only this many bytes of the reply
    nack: bool = False            # refuse commands (framings with an acknowledge)
    delay_ms: float = 0.0         # hold the reply back
    garbage: int = 0              # bytes of noise before the reply (stream buses)
    stuck_flag: bool = False      # a polled completion flag never sets
    count: int | None = None

    def active(self) -> bool:
        return self.silent or self.corrupt or self.truncate is not None or self.delay_ms > 0 or self.garbage > 0

    def clear(self) -> None:
        self.__init__()


class UnitSimulator:
    """Generic simulator driven by a UnitProtocol. Generated stubs subclass it and set ``PROTOCOL``."""

    PROTOCOL: dict | None = None
    DEFAULT_STATE: dict[str, dict[str, Any]] = {}

    def __init__(self, protocol: UnitProtocol | dict | None = None, transport: str | None = None, address: Any = None, seed: int = 0):
        source = protocol if protocol is not None else self.PROTOCOL
        self.p = source if isinstance(source, UnitProtocol) else UnitProtocol.model_validate(source)
        self.spec = load_spec()
        self.family = str(self.p.family)
        self.transport_name, self.transport = pick_transport(self.p, transport)
        if address is None and self.transport is not None and self.transport.address is not None:
            address = self.transport.address.value
        self.address = address
        self.bus_kind = str(self.transport.bus) if self.transport is not None else "i2c"
        self.stream = self.bus_kind in STREAM_BUSES
        self.endian = self.p.framing.endian or "little"
        self.framer = None if self.family == "analogue_discrete" else make_framer(self.spec, plain(self.p.framing), address, self.family)
        self.faults = Faults()
        self.rng = random.Random(seed)
        self.log: list[tuple[str, dict[str, Any]]] = []
        self.counters = {"requests": 0, "unknown": 0, "rejected": 0, "bad_frames": 0, "watchdog_resets": 0}
        self.io_lines: dict[tuple[str, int], float] = {}
        self._rx = bytearray()
        self._out: list[tuple[float, bytes]] = []
        self._now = 0.0
        self._last_kick = 0.0
        self._busy_polls = 0
        self.busy_polls = 2          # reads before a polled flag sets
        self._ready_at: dict[str, float] = {}
        self._text_cmds = []
        if self.framer is not None and self.framer.text:
            for name, cmd in self.p.commands.items():
                self._text_cmds.append((name, codec.template_regex(str(cmd.code), cmd.args)))
        self._roles = self._collect_roles()
        self.state: dict[str, dict[str, Any]] = {}
        self.reset_state()

    # -- state ------------------------------------------------------------------
    def _collect_roles(self) -> dict[str, Any]:
        roles: dict[str, Any] = {"arm": {}, "act_armed": {}, "disarm": {}, "poll_act": {}, "start": {}, "rmw": {}, "kick": set()}
        for pat in self.p.patterns:
            use, r = str(pat.use), pat.roles
            if use == "arm_then_act":
                flag = (r.get("verify"), r.get("armed_flag")) if r.get("verify") and r.get("armed_flag") else None
                roles["arm"][r["arm"]] = flag
                roles["act_armed"][r["act"]] = flag
                if r.get("disarm"):
                    roles["disarm"][r["disarm"]] = flag
            elif use == "poll_until_flag":
                roles["poll_act"][r["act"]] = (r["poll"], r["flag"], pattern_param(self.spec, use, r, "flag_value"))
            elif use == "start_wait_fetch":
                roles["start"][r["start"]] = (r["fetch"], pattern_param(self.spec, use, r, "wait_ms"))
            elif use == "read_modify_write":
                roles["rmw"][r["write"]] = (r["read"], r["word"])
            elif use == "periodic_kick":
                roles["kick"].add(r["kick"])
        if self.p.timing.watchdog_command:
            roles["kick"].add(self.p.timing.watchdog_command)
        for name, cmd in self.p.commands.items():
            if cmd.pattern is not None and str(cmd.pattern) == "periodic_kick":
                roles["kick"].add(name)
            if cmd.class_op == "disarm":
                for flag in list(roles["arm"].values()):
                    roles["disarm"].setdefault(name, flag)
        return roles

    def reset_state(self) -> None:
        """Back to the default state (zeros, then ``DEFAULT_STATE``)."""
        self.state = {}
        for item, tm in self.p.telemetry.items():
            self.state[item] = {f.name: self._zero(f) for f in tm.fields}
        for name, cmd in self.p.commands.items():
            if cmd.reply:
                self.state[f"cmd:{name}"] = {f.name: self._zero(f) for f in cmd.reply}
        for item, values in (self.DEFAULT_STATE or {}).items():
            self.state.setdefault(item, {}).update(values)

    @staticmethod
    def _zero(f) -> Any:
        spec = codec.parse_type(f.type or ("bitfield" if f.bits else "u8"))
        if spec.base in ("bytes",):
            return b"\0" * (spec.count or 0)
        if spec.base in ("string", "text"):
            return ""
        if spec.is_array:
            return [0] * spec.count
        return 0

    def _field(self, item: str, name: str):
        fields = self.p.telemetry[item].fields if item in self.p.telemetry else self.p.commands[item[4:]].reply
        return next(f for f in fields if f.name == name)

    def set_raw(self, item: str, name: str, raw: Any) -> None:
        """Set the raw value a telemetry field will report."""
        self.state[item][name] = raw
        self._sync_word(item, name)

    def set(self, item: str, name: str, eng: Any) -> None:
        """Set a telemetry field by its engineering value."""
        self.set_raw(item, name, codec.to_raw(self._field(item, name), eng))

    def get_raw(self, item: str, name: str) -> Any:
        return self.state[item][name]

    def get(self, item: str, name: str) -> Any:
        return codec.to_eng(self._field(item, name), self.state[item][name])

    def _sync_word(self, item: str, changed: str) -> None:
        """Keep a word field and the bit fields inside it consistent."""
        if item not in self.p.telemetry or self.family == "ascii" and self.framer.params.get("reply_format", "text") == "text":
            return self._sync_word_text(item, changed)
        fields = self.p.telemetry[item].fields
        slots = codec.layout(fields)
        me = next(s for s in slots if s.name == changed)
        if me.size is None:
            return
        for other in slots:
            if other.name == changed or other.size is None:
                continue
            overlap = other.offset < me.offset + me.size and me.offset < other.offset + other.size
            if not overlap:
                continue
            block = codec.pack_fields([me.field], {changed: self.state[item][changed]}, self.endian, max(me.offset + me.size, other.offset + other.size))
            if me.bits:  # a bit changed: patch the covering word
                if other.bits:
                    continue
                word = int(self.state[item][other.name] or 0)
                first, last = me.bits
                shift = 8 * (me.offset - other.offset) if self.endian == "little" else 8 * ((other.offset + other.size) - (me.offset + me.size))
                mask = ((1 << (last - first + 1)) - 1) << (first + shift)
                self.state[item][other.name] = (word & ~mask) | ((int(self.state[item][changed]) << (first + shift)) & mask)
            elif other.bits:  # a word changed: read the bits back out of it
                self.state[item][other.name] = codec.unpack_fields([other.field], block, self.endian)[other.name]

    def _sync_word_text(self, item: str, changed: str) -> None:
        if item not in self.p.telemetry:
            return
        fields = self.p.telemetry[item].fields
        me = next(f for f in fields if f.name == changed)
        for other in fields:
            if other.name == changed:
                continue
            if me.bits and not other.bits and other.offset == me.offset:
                first, last = me.bits
                mask = ((1 << (last - first + 1)) - 1) << first
                self.state[item][other.name] = (int(self.state[item][other.name] or 0) & ~mask) | ((int(self.state[item][changed]) << first) & mask)
            elif other.bits and not me.bits and other.offset == me.offset:
                first, last = other.bits
                self.state[item][other.name] = (int(self.state[item][changed] or 0) >> first) & ((1 << (last - first + 1)) - 1)

    # -- bus side -----------------------------------------------------------------
    def bus_write(self, data: bytes, now_ms: float) -> None:
        self._now = now_ms
        self._watchdog()
        if self.stream and self.framer.stream and not (self.framer.style == "none" and not self.framer.params.get("terminator")):
            self._rx += data
            frames, _ = self.framer.split(self._rx)
        else:
            frames = [bytes(data)]
        for frame in frames:
            self._on_frame(frame)

    def bus_read(self, n: int | None, now_ms: float) -> bytes:
        self._now = now_ms
        ready = [f for t, f in self._out if t <= now_ms]
        self._out = [(t, f) for t, f in self._out if t > now_ms]
        if self.stream:
            return b"".join(ready)
        if not ready:
            return b""
        self._out = [(now_ms, f) for f in ready[1:]] + self._out
        return ready[0] if n is None else ready[0][:n]

    def bus_io(self, kind: str, channel: int, value: float | None, now_ms: float) -> float | None:
        self._now = now_ms
        if value is None:
            for item, tm in self.p.telemetry.items():
                k, channels = io_spec(tm.request)
                if k == kind and channel in channels:
                    slots = codec.layout(tm.fields)
                    index = channels.index(channel)
                    for s in slots:
                        if s.offset == 2 * index and not s.bits:
                            return self.state[item][s.name]
            return self.io_lines.get((kind, channel), 0)
        self.io_lines[(kind, channel)] = value
        for name, cmd in self.p.commands.items():
            k, channels = io_spec(cmd.code)
            if k == kind and channel in channels:
                index = channels.index(channel)
                arg = cmd.args[min(index, len(cmd.args) - 1)].name if cmd.args else "value"
                last = self.log[-1] if self.log and self.log[-1][0] == name and arg not in self.log[-1][1] else None
                if last is None:
                    self.log.append((name, {arg: value}))
                else:
                    last[1][arg] = value
        return None

    def emit(self, item: str) -> None:
        """Send a telemetry item unasked (stream units)."""
        tm = self.p.telemetry[item]
        ident = tm.request if tm.request is not None else b""
        if isinstance(ident, list):
            ident = self._ident(bytes(ident))
        self._queue(self.framer.encode_reply(ident, self._telemetry_payload(item)))

    # -- requests -------------------------------------------------------------------
    def _ident(self, code: bytes) -> bytes:
        n = self.framer.id_len
        return code if n is None else code[:n]

    def _watchdog(self) -> None:
        period = self.p.timing.watchdog_period_s
        if period and self._roles["kick"] and self._now - self._last_kick > period * 1000.0:
            self.counters["watchdog_resets"] += 1
            self.reset_state()
            self._last_kick = self._now

    def _on_frame(self, frame: bytes) -> None:
        self.counters["requests"] += 1
        try:
            msg = self.framer.decode_request(frame)
        except FrameError:
            self.counters["bad_frames"] += 1
            return
        if self.framer.text:
            return self._on_text(str(msg.ident))
        full = bytes(msg.ident) + bytes(msg.payload)
        if self.family == "canopen":
            return self._on_sdo(msg)
        kind, name = self._match(full, msg)
        if kind == "telemetry":
            self._queue(self.framer.encode_reply(msg.ident, self._telemetry_payload(name)))
        elif kind == "command":
            cmd = self.p.commands[name]
            code = bytes(cmd.code or b"")
            try:
                args = codec.unpack_fields(cmd.args, full[len(code):], self.endian) if cmd.args else {}
            except codec.CodecError:
                self.counters["bad_frames"] += 1
                return
            ok = self._apply(name, args)
            always = bool(getattr(self.framer, "always_replies", False))
            if cmd.reply or cmd.reply_len is not None or always:
                payload = codec.pack_fields(cmd.reply, self.state.get(f"cmd:{name}", {}), self.endian, cmd.reply_len) if cmd.reply else b""
                self._queue(self.framer.encode_reply(msg.ident, payload if ok else b"", ok=ok))
        else:
            self.counters["unknown"] += 1
            if getattr(self.framer, "always_replies", False):
                self._queue(self.framer.encode_reply(msg.ident, b"", ok=False))

    def _match(self, full: bytes, msg) -> tuple[str | None, str | None]:
        flag = int(self.framer.params.get("read_flag") or 0) if self.family == "register_map" else 0
        best: tuple[int, str, str] | None = None
        for name, tm in self.p.telemetry.items():
            if not isinstance(tm.request, list):
                continue
            code = bytearray(tm.request)
            if flag and code:
                code[0] |= flag
            if full == bytes(code) and (best is None or len(code) >= best[0]):
                best = (len(code) + 1, "telemetry", name)
        for name, cmd in self.p.commands.items():
            code = bytes(cmd.code or b"") if isinstance(cmd.code, list) else None
            if code is None or not full.startswith(code):
                continue
            size = codec.block_size(cmd.args) if cmd.args else 0
            if size is not None and len(full) != len(code) + size:
                continue
            if best is None or len(code) > best[0]:
                best = (len(code), "command", name)
        return (best[1], best[2]) if best else (None, None)

    def _on_text(self, text: str) -> None:
        for name, tm in self.p.telemetry.items():
            if isinstance(tm.request, str) and tm.request == text:
                return self._queue(self.framer.encode_reply("", self._telemetry_payload(name)))
        for name, pattern in self._text_cmds:
            m = pattern.fullmatch(text)
            if not m:
                continue
            cmd = self.p.commands[name]
            args = {a.name: codec.parse_text(codec.parse_type(a.type or "text"), m.group(a.name)) for a in cmd.args if a.name in m.groupdict()}
            ok = self._apply(name, args)
            if cmd.reply or cmd.reply_len is not None:
                sep = str(self.framer.params.get("reply_separator") or "")
                prefix = str(self.framer.params.get("reply_prefix") or "")
                self._queue(self.framer.encode_reply("", codec.join_text(cmd.reply, self.state.get(f"cmd:{name}", {}), sep, prefix) if ok else "ERR"))
            return
        self.counters["unknown"] += 1

    def _on_sdo(self, msg) -> None:
        ident = bytes(msg.ident)
        if msg.meta.get("upload"):
            for name, tm in self.p.telemetry.items():
                if isinstance(tm.request, list) and bytes(tm.request) == ident:
                    return self._queue(self.framer.encode_reply(ident, self._telemetry_payload(name)))
        else:
            data = bytes(msg.payload)
            for name, cmd in self.p.commands.items():
                code = bytes(cmd.code) if isinstance(cmd.code, list) else b""
                size = (codec.block_size(cmd.args) or 0) if cmd.args else 0
                if code[:3] == ident and data.startswith(code[3:]) and len(data) == len(code) - 3 + size:
                    args = codec.unpack_fields(cmd.args, data[len(code) - 3:], self.endian) if cmd.args else {}
                    ok = self._apply(name, args)
                    return self._queue(self.framer.encode_reply(ident, b"", ok=ok))
        self.counters["unknown"] += 1
        self._queue(self.framer.encode_reply(ident, b"", ok=False))

    def _telemetry_payload(self, item: str):
        tm = self.p.telemetry[item]
        for act, (poll, flag, value) in self._roles["poll_act"].items():
            if poll == item and self._busy_polls > 0 and not self.faults.stuck_flag:
                self._busy_polls -= 1
                if self._busy_polls == 0:
                    self.set_raw(item, flag, value)
        values = dict(self.state[item])
        if item in self._ready_at and self._now < self._ready_at[item]:
            values = {f.name: self._zero(f) for f in tm.fields}  # result not ready yet
        if self.framer.text and self.framer.params.get("reply_format", "text") == "text":
            return codec.join_text(tm.fields, values, str(self.framer.params.get("reply_separator") or ""), str(self.framer.params.get("reply_prefix") or ""))
        return codec.pack_fields(tm.fields, values, self.endian, tm.reply_len)

    # -- command effects --------------------------------------------------------------
    def _apply(self, name: str, args: dict[str, Any]) -> bool:
        """Apply a command to the state. Returns False when the unit refuses it."""
        self.log.append((name, dict(args)))
        if self.faults.nack:
            self.counters["rejected"] += 1
            return False
        hook = getattr(self, f"on_{name}", None)
        if hook is not None and hook(args) is False:
            self.counters["rejected"] += 1
            return False
        roles = self._roles
        if name in roles["kick"]:
            self._last_kick = self._now
        if name in roles["act_armed"]:
            flag = roles["act_armed"][name]
            if flag and self.state[flag[0]][flag[1]] != 1:
                self.counters["rejected"] += 1
                return False
        if name in roles["arm"] and roles["arm"][name]:
            self.set_raw(*roles["arm"][name], 1)
        if name in roles["disarm"] and roles["disarm"][name]:
            self.set_raw(*roles["disarm"][name], 0)
        if name in roles["poll_act"]:
            poll, flag, value = roles["poll_act"][name]
            self.set_raw(poll, flag, 0 if value else 1)
            self._busy_polls = self.busy_polls
        if name in roles["start"]:
            fetch, wait = roles["start"][name]
            self._ready_at[fetch] = self._now + float(wait or 0)
        if name in roles["rmw"] and args:
            item, word = roles["rmw"][name]
            self.set_raw(item, word, next(iter(args.values())))
        cmd = self.p.commands[name]
        for a in cmd.args:
            target = self._target(a)
            if target and a.name in args:
                item, field = target
                self.set(item, field.name, codec.to_eng(a, args[a.name]))
        return True

    def _target(self, arg):
        """The telemetry field a command argument sets: same class field, or the same name when it is unique."""
        hits = []
        for item, tm in self.p.telemetry.items():
            for f in tm.fields:
                if (arg.class_field and f.class_field == arg.class_field) or (not arg.class_field and f.name == arg.name):
                    hits.append((item, f))
        return hits[0] if len(hits) == 1 else None

    # -- replies and faults --------------------------------------------------------------
    def _queue(self, frame: bytes) -> None:
        f = self.faults
        at = self._now
        if f.active():
            if f.count is not None:
                f.count -= 1
            if f.silent:
                frame = b""
            if frame and f.corrupt:
                frame = frame[:-1] + bytes([frame[-1] ^ 0x01]) if not self.framer.stream or self.framer.style == "none" else self._corrupt_inside(frame)
            if frame and f.truncate is not None:
                frame = frame[: f.truncate]
            if frame and f.garbage:
                frame = bytes(self.rng.randrange(256) for _ in range(f.garbage)) + frame
            at += f.delay_ms
            if f.count is not None and f.count <= 0:
                f.clear()
        if frame:
            self._out.append((at, frame))

    @staticmethod
    def _corrupt_inside(frame: bytes) -> bytes:
        """Flip one bit in the middle of a delimited frame, so the delimiters stay and the checksum fails."""
        k = max(1, len(frame) // 2)
        for pos in list(range(k, len(frame) - 1)) + list(range(1, k)):
            flipped = frame[pos] ^ 0x01
            if chr(frame[pos]).isalnum() and chr(flipped).isalnum() or frame[pos] not in b"<>$*\r\n \xC0\xDB\x1F\xB5\x62" and flipped not in b"<>$*\r\n \xC0\xDB\x1F\xB5\x62:,":
                return frame[:pos] + bytes([flipped]) + frame[pos + 1:]
        return frame[:-1] + bytes([frame[-1] ^ 0x01])
