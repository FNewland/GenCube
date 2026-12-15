"""Reference encoder and decoder: executes a UnitProtocol on a bus.

A :class:`Session` builds request frames from the record, sends them, reads and checks the
replies, converts raw values to engineering values and runs the transaction patterns. It is
the reference the generated flight code is compared with.
"""

from __future__ import annotations

from typing import Any, Callable

from . import codec
from .bus import STREAM_BUSES, BusError
from .framing import FrameError, Message, make_framer
from .records import plain
from .spec import Spec, load_spec


class UnitSilent(Exception):
    """The unit sent no reply in time."""


class ReplyError(Exception):
    """A reply arrived and cannot be used. ``kind`` is checksum, short, format, nack, address, timeout or not_armed."""

    def __init__(self, kind: str, detail: str = ""):
        super().__init__(f"{kind}: {detail}" if detail else kind)
        self.kind = kind


class HookMissing(Exception):
    """The record names a hand-written hook that was not supplied."""


def pick_transport(protocol, name: str | None = None, options: dict[str, str] | None = None):
    """The transport of a record: by name, by the part's option choices, or the first one."""
    if not protocol.transports:
        return None, None
    if name:
        return name, protocol.transports[name]
    for key, tr in protocol.transports.items():
        if tr.option and options:
            opt, _, choice = tr.option.partition("=")
            if options.get(opt) == choice:
                return key, tr
    for key, tr in protocol.transports.items():
        if not tr.option:
            return key, tr
    return next(iter(protocol.transports.items()))


def io_spec(text: Any) -> tuple[str, list[int]]:
    """``adc:0,1,2`` -> ("adc", [0, 1, 2]) for analogue and discrete lines."""
    kind, _, channels = str(text).partition(":")
    return kind.strip(), [int(c) for c in channels.split(",") if c.strip() != ""]


def pattern_param(spec: Spec, use, roles: dict[str, str], name: str):
    value = roles.get(name, spec.patterns[str(use)]["params"].get(name, {}).get("default"))
    if value is None:
        return None
    return float(value) if "." in str(value) or "e" in str(value).lower() else int(value)


class Session:
    def __init__(self, protocol, bus, transport: str | None = None, address: Any = None, options: dict[str, str] | None = None,
                 hooks: dict[str, Callable] | None = None, spec: Spec | None = None):
        self.p = protocol
        self.spec = spec or load_spec()
        self.bus = bus
        self.clock = bus.clock
        self.hooks = hooks or {}
        self.family = str(protocol.family)
        self.transport_name, self.transport = pick_transport(protocol, transport, options)
        if address is None and self.transport is not None and self.transport.address is not None:
            address = self.transport.address.value
        self.address = address
        self.endian = protocol.framing.endian or "little"
        self.framing = plain(protocol.framing)
        self.framer = None if self.family == "analogue_discrete" else make_framer(self.spec, self.framing, address, self.family, self.hooks)
        self.stream = getattr(bus, "is_stream", False)
        self.values: dict[str, Any] = {}
        self.raw: dict[str, dict[str, Any]] = {}
        self.unconverted: set[str] = set()
        self.stats = {"tx": 0, "rx": 0, "retries": 0, "dropped_bytes": 0, "bad_frames": 0, "kicks": 0}
        self._rx = bytearray()
        self._inbox: list[Message] = []
        self._last_tx: float | None = None
        self._last_kick: float | None = None

    # -- low level --------------------------------------------------------------
    def _gap(self) -> None:
        gap = self.p.timing.min_gap_ms
        if gap and self._last_tx is not None:
            self.clock.sleep(self._last_tx + gap - self.clock.now_ms)

    def _send(self, frame: bytes) -> None:
        self._gap()
        try:
            self.bus.write(self.address, frame)
        except BusError as exc:
            raise UnitSilent(str(exc)) from None
        self._last_tx = self.clock.now_ms
        self.stats["tx"] += 1

    def _receive(self, size: int | None, match: Callable[[Message], bool]) -> Message:
        timeout = self.p.timing.timeout_ms or 100.0
        if not self.stream:
            try:
                data = self.bus.read(self.address, size)
            except BusError as exc:
                raise UnitSilent(str(exc)) from None
            if not data:
                raise UnitSilent("no reply")
            if size is not None and len(data) < size:
                raise ReplyError("short", f"{len(data)} of {size} bytes")
            try:
                msg = self.framer.decode_reply(data)
            except FrameError as exc:
                self.stats["bad_frames"] += 1
                raise ReplyError(exc.kind, exc.detail) from None
            self.stats["rx"] += 1
            return msg
        deadline = self.clock.now_ms + timeout
        unframed = not self.framer.stream or (self.framer.style == "none" and not self.framer.params.get("terminator"))
        while True:
            self._rx += self.bus.read(self.address, None)
            if unframed:
                if size is not None and len(self._rx) >= size:
                    frame = bytes(self._rx[:size])
                    del self._rx[:size]
                    frames = [frame]
                elif size is None and self._rx:
                    frames = [bytes(self._rx)]
                    del self._rx[:]
                else:
                    frames = []
            else:
                frames, dropped = self.framer.split(self._rx)
                self.stats["dropped_bytes"] += dropped
            error: FrameError | None = None
            found: Message | None = None
            for frame in frames:
                try:
                    msg = self.framer.decode_reply(frame)
                except FrameError as exc:
                    self.stats["bad_frames"] += 1
                    error = error or exc
                    continue
                if found is None and match(msg):
                    found = msg
                else:
                    self._inbox.append(msg)
            if found is not None:
                self.stats["rx"] += 1
                return found
            if error is not None:
                raise ReplyError(error.kind, error.detail)
            if self.clock.now_ms >= deadline:
                raise UnitSilent("no reply before the timeout")
            self.clock.sleep(max(1.0, timeout / 10.0))

    def _transact(self, frame: bytes, want_reply: bool, size: int | None, match: Callable[[Message], bool]) -> Message | None:
        attempts = 1 + int(self.p.timing.retries or 0)
        last: Exception | None = None
        for attempt in range(attempts):
            if attempt:
                self.stats["retries"] += 1
            self._send(frame)
            if not want_reply:
                return None
            self.clock.sleep(self.p.timing.reply_delay_ms or 0)
            try:
                return self._receive(size, match)
            except (UnitSilent, ReplyError) as exc:
                last = exc
        raise last  # type: ignore[misc]

    def _split_code(self, code) -> tuple[bytes, bytes]:
        code = bytes(code or b"")
        n = self.framer.id_len
        return (code, b"") if n is None else (code[:n], code[n:])

    def _reply_size(self, fields, reply_len) -> int | None:
        if self.framer.text:
            return None
        size = reply_len if reply_len is not None else (codec.block_size(fields) if fields else None)
        over = self.framer.overhead("reply")
        return None if size is None or over is None else size + over

    def _matcher(self, ident) -> Callable[[Message], bool]:
        if self.framer.id_len is None or self.framer.text:
            return lambda msg: True
        return lambda msg: bytes(msg.ident) == bytes(ident)

    def _decode(self, where: str, fields, payload, reply_len) -> dict[str, Any]:
        try:
            if isinstance(payload, str):
                raw = codec.split_text(fields, payload, str(self.framer.params.get("reply_separator") or ""), str(self.framer.params.get("reply_prefix") or ""))
            else:
                if reply_len is not None and len(payload) < reply_len:
                    raise ReplyError("short", f"{len(payload)} of {reply_len} bytes")
                raw = codec.unpack_fields(fields, payload, self.endian)
        except codec.CodecError as exc:
            raise ReplyError("format", str(exc)) from None
        self.raw[where] = raw
        out = {}
        for f in fields:
            out[f.name] = codec.to_eng(f, raw[f.name])
            self.values[f"{where}.{f.name}"] = out[f.name]
            if f.convert is not None and f.convert.kind == "vendor_curve":
                self.unconverted.add(f"{where}.{f.name}")
        return out

    # -- commands and telemetry -------------------------------------------------
    def raw_args(self, name: str, args: dict[str, Any]) -> dict[str, Any]:
        cmd = self.p.commands[name]
        missing = [a.name for a in cmd.args if a.name not in args]
        unknown = [k for k in args if k not in {a.name for a in cmd.args}]
        if missing or unknown:
            raise codec.CodecError(f"command {name}: missing arguments {missing}, unknown arguments {unknown}")
        return {a.name: codec.to_raw(a, args[a.name]) for a in cmd.args}

    def request_frame(self, kind: str, name: str, args: dict[str, Any] | None = None) -> bytes:
        """The bytes sent for a command or a telemetry request (without sending them)."""
        if kind == "command":
            cmd = self.p.commands[name]
            raw = self.raw_args(name, args or {})
            if self.framer.text:
                return self.framer.encode_request(codec.render_template(str(cmd.code), cmd.args, raw))
            ident, rest = self._split_code(cmd.code)
            return self.framer.encode_request(ident, rest + codec.pack_fields(cmd.args, raw, self.endian))
        tm = self.p.telemetry[name]
        if self.framer.text:
            return self.framer.encode_request(str(tm.request))
        code = bytearray(tm.request or b"")
        if self.family == "register_map" and code:
            code[0] |= int(self.framer.params.get("read_flag") or 0)
        ident, rest = self._split_code(code)
        return self.framer.encode_request(ident, rest)

    def command(self, name: str, **args) -> dict[str, Any]:
        cmd = self.p.commands[name]
        if self.family == "analogue_discrete":
            return self._io_command(name, args)
        frame = self.request_frame("command", name, args)
        want = bool(cmd.reply) or cmd.reply_len is not None or bool(getattr(self.framer, "always_replies", False))
        ident = b"" if self.framer.text else self._split_code(cmd.code)[0]
        msg = self._transact(frame, want, self._reply_size(cmd.reply, cmd.reply_len), self._matcher(ident))
        if msg is not None and cmd.reply:
            return self._decode(name, cmd.reply, msg.payload, cmd.reply_len)
        return {}

    def read(self, name: str) -> dict[str, Any]:
        tm = self.p.telemetry[name]
        if self.family == "analogue_discrete":
            return self._io_read(name)
        if tm.request is None:
            raise codec.CodecError(f"telemetry item {name} has no request; it comes from the stream")
        frame = self.request_frame("telemetry", name)
        ident = b"" if self.framer.text else self._split_code(bytes(tm.request))[0]
        msg = self._transact(frame, True, self._reply_size(tm.fields, tm.reply_len), self._matcher(ident))
        return self._decode(name, tm.fields, msg.payload, tm.reply_len)

    def _io_read(self, name: str) -> dict[str, Any]:
        tm = self.p.telemetry[name]
        kind, channels = io_spec(tm.request)
        try:
            counts = [int(self.bus.io(self.address, kind, ch) or 0) for ch in channels]
        except BusError as exc:
            raise UnitSilent(str(exc)) from None
        block = b"".join(int(c).to_bytes(2, "little") for c in counts)
        raw = codec.unpack_fields(tm.fields, block, "little")
        self.raw[name] = raw
        out = {f.name: codec.to_eng(f, raw[f.name]) for f in tm.fields}
        self.values.update({f"{name}.{k}": v for k, v in out.items()})
        return out

    def _io_command(self, name: str, args: dict[str, Any]) -> dict[str, Any]:
        cmd = self.p.commands[name]
        kind, channels = io_spec(cmd.code)
        raw = self.raw_args(name, args)
        values = [raw[a.name] for a in cmd.args]
        for k, ch in enumerate(channels):
            self.bus.io(self.address, kind, ch, values[k] if k < len(values) else (values[-1] if values else 1))
        return {}

    def raw_exchange(self, data: bytes, read_len: int = 0) -> bytes:
        """Pass-through: send bytes unchanged and return what the unit answers."""
        self._send(bytes(data))
        self.clock.sleep(self.p.timing.reply_delay_ms or 0)
        return self.bus.read(self.address, read_len or None) if read_len or self.stream else b""

    # -- class interface ----------------------------------------------------------
    def class_values(self) -> dict[str, Any]:
        """Latest engineering values keyed by class field."""
        out = {}
        for item, tm in self.p.telemetry.items():
            for f in tm.fields:
                if f.class_field and f"{item}.{f.name}" in self.values:
                    out[f.class_field] = self.values[f"{item}.{f.name}"]
        return out

    def call(self, op: str, **args) -> dict[str, Any]:
        """Run a class operation through the command or telemetry item it is mapped to."""
        for name, cmd in self.p.commands.items():
            if cmd.class_op == op:
                return self.command(name, **args)
        target = self.p.class_interface.get(op)
        if target in self.p.commands:
            return self.command(target, **args)
        if target in self.p.telemetry:
            return self.read(target)
        raise KeyError(f"class operation {op!r} is not mapped in record {self.p.id}")

    # -- patterns -----------------------------------------------------------------
    def pattern(self, use: str, index: int = 0):
        found = [p for p in self.p.patterns if str(p.use) == use]
        if index >= len(found):
            raise KeyError(f"record {self.p.id} has no pattern {use} number {index}")
        return found[index]

    def run(self, use: str, index: int = 0, **args) -> Any:
        pat = self.pattern(use, index)
        roles = pat.roles
        param = lambda name: pattern_param(self.spec, use, roles, name)
        if use == "poll_until_flag":
            self.command(roles["act"], **args)
            for _ in range(int(param("max_polls"))):
                self.clock.sleep(param("poll_period_ms"))
                values = self.read(roles["poll"])
                if self.raw[roles["poll"]][roles["flag"]] == param("flag_value"):
                    return values
            raise ReplyError("timeout", f"{roles['flag']} never took the value {param('flag_value')}")
        if use == "start_wait_fetch":
            self.command(roles["start"], **args)
            self.clock.sleep(param("wait_ms"))
            return self.read(roles["fetch"])
        if use == "read_modify_write":
            item = roles["read"]
            tm = self.p.telemetry[item]
            self.read(item)
            word = int(self.raw[item][roles["word"]])
            bits = {f.name: f.bits for f in tm.fields if f.bits}
            for name, value in args.items():
                first, last = bits[name]
                mask = ((1 << (last - first + 1)) - 1) << first
                word = (word & ~mask) | ((int(value) << first) & mask)
            write = self.p.commands[roles["write"]]
            self.command(roles["write"], **{write.args[0].name: word})
            return word
        if use == "arm_then_act":
            verify = roles.get("verify")
            if verify:
                self.read(verify)
            self.command(roles["arm"])
            if verify and roles.get("armed_flag"):
                self.read(verify)
                if self.raw[verify][roles["armed_flag"]] != 1:
                    raise ReplyError("not_armed", "the unit did not report armed; the action was not sent")
            self.command(roles["act"], **args)
            out = self.read(verify) if verify else {}
            if roles.get("disarm"):
                self.command(roles["disarm"])
            return out
        if use == "periodic_kick":
            self.command(roles["kick"])
            self._last_kick = self.clock.now_ms
            self.stats["kicks"] += 1
            return None
        if use == "stream_parse":
            if roles.get("enable"):
                self.command(roles["enable"], **args)
            return self.poll_stream()
        if use == "write_then_read":
            return None
        hook = self.hooks.get(pat.hook or "")
        if hook is None:
            raise HookMissing(pat.hook or "custom")
        return hook(self, **args)

    def kick_period_ms(self) -> tuple[str, float] | None:
        """The watchdog command of the record and the period at which it is sent."""
        for pat in self.p.patterns:
            if str(pat.use) == "periodic_kick":
                period = pattern_param(self.spec, "periodic_kick", pat.roles, "period_s")
                if period is None and self.p.timing.watchdog_period_s:
                    period = self.p.timing.watchdog_period_s / 3.0
                if period:
                    return pat.roles["kick"], period * 1000.0
        if self.p.timing.watchdog_command and self.p.timing.watchdog_period_s:
            return self.p.timing.watchdog_command, self.p.timing.watchdog_period_s * 1000.0 / 3.0
        return None

    def tick(self) -> bool:
        """Periodic duties: send the watchdog command when it is due. Returns True when it was sent."""
        kick = self.kick_period_ms()
        if kick is None:
            return False
        name, period = kick
        if self._last_kick is None or self.clock.now_ms - self._last_kick >= period:
            self.command(name)
            self._last_kick = self.clock.now_ms
            self.stats["kicks"] += 1
            return True
        return False

    def poll_stream(self) -> list[str]:
        """Read what the unit has sent unasked, and return the names of the telemetry items received."""
        if self.stream:
            self._rx += self.bus.read(self.address, None)
            frames, dropped = self.framer.split(self._rx)
            self.stats["dropped_bytes"] += dropped
        else:
            data = self.bus.read(self.address, None)
            frames = [data] if data else []
        messages, self._inbox = self._inbox, []
        for frame in frames:
            try:
                messages.append(self.framer.decode_reply(frame))
            except FrameError:
                self.stats["bad_frames"] += 1
        got = []
        for msg in messages:
            for name, tm in self.p.telemetry.items():
                ident = tm.request
                if ident is None:
                    continue
                key = ident if isinstance(ident, str) else self._split_code(bytes(ident))[0]
                if (msg.ident if isinstance(key, str) else bytes(msg.ident)) == key:
                    try:
                        self._decode(name, tm.fields, msg.payload, tm.reply_len)
                    except ReplyError:
                        self.stats["bad_frames"] += 1
                        break
                    got.append(name)
                    self.stats["rx"] += 1
                    break
        return got
