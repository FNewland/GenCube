"""Round-trip check of a record: the reference encoder and decoder drive a simulator of the same record.

Used by the tests for every public record and offered on the command line, so that a new
record can be exercised before any hardware exists.
"""

from __future__ import annotations

import math
import random
import struct
from typing import Any

from . import codec
from .bus import VirtualBus
from .engine import ReplyError, Session, UnitSilent
from .simrt import UnitSimulator
from .spec import load_spec

_ALNUM = "ABCDEFGHJKLMNPQRSTUVWXYZ0123456789"


def random_raw(f, rng: random.Random) -> Any:
    """A random raw value that fits the field."""
    spec = codec.parse_type(f.type or ("bitfield" if f.bits else None))
    def one():
        if f.bits:
            return rng.randrange(1 << (f.bits[1] - f.bits[0] + 1))
        if spec.base == "f32":
            return struct.unpack("<f", struct.pack("<f", rng.uniform(-1000, 1000)))[0]
        if spec.base in ("f64", "float"):
            return round(rng.uniform(-1000, 1000), 6)
        if spec.base == "bytes":
            return bytes(rng.randrange(256) for _ in range(spec.count or 4))
        if spec.base == "string":
            return "".join(rng.choice(_ALNUM) for _ in range(rng.randrange(1, (spec.count or 4) + 1)))
        if spec.base == "text":
            return "".join(rng.choice(_ALNUM) for _ in range(rng.randrange(1, 9)))
        lo, hi = codec.raw_range(f)
        return rng.randint(lo, hi)
    if spec.is_array:
        return [one() for _ in range(spec.count)]
    return one()


def same(a: Any, b: Any) -> bool:
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    if isinstance(a, float) or isinstance(b, float):
        if a is None or b is None:
            return False
        return math.isclose(float(a), float(b), rel_tol=1e-6, abs_tol=1e-9)
    return a == b


class RoundTripError(AssertionError):
    pass


def make_pair(protocol, sim: UnitSimulator | None = None, transport: str | None = None):
    sim = sim or UnitSimulator(protocol, transport=transport)
    bus = VirtualBus(sim.bus_kind)
    bus.attach(sim, sim.address)
    return Session(protocol, bus, transport=transport), sim, bus


def exercise(protocol, seed: int = 1, sim: UnitSimulator | None = None, rounds: int = 3) -> dict[str, int]:
    """Drive a simulator of ``protocol`` with the reference encoder and decoder. Raises RoundTripError on a mismatch."""
    rng = random.Random(seed)
    spec = load_spec()
    ses, sim, bus = make_pair(protocol, sim)
    stats = {"telemetry": 0, "commands": 0, "patterns": 0, "faults": 0, "fields": 0}
    stream_items = set()
    for pat in protocol.patterns:
        if str(pat.use) == "stream_parse":
            stream_items.update(x.strip() for x in pat.roles["messages"].split(","))

    def fill(item: str) -> dict[str, Any]:
        tm = protocol.telemetry[item]
        words = [f for f in tm.fields if not f.bits]
        for f in words + [f for f in tm.fields if f.bits]:
            sim.set_raw(item, f.name, random_raw(f, rng))
        return {f.name: codec.to_eng(f, sim.get_raw(item, f.name)) for f in tm.fields}

    def check(item: str, want: dict[str, Any], got: dict[str, Any]) -> None:
        for name, value in want.items():
            if not same(value, got.get(name)):
                raise RoundTripError(f"{protocol.id}: telemetry {item}.{name}: simulator holds {value!r}, decoder read {got.get(name)!r}")
            stats["fields"] += 1

    # telemetry, polled and streamed
    for _ in range(rounds):
        for item, tm in protocol.telemetry.items():
            if not tm.fields:
                continue
            want = fill(item)
            if tm.request is not None and (item not in stream_items or str(protocol.family) != "ascii"):
                check(item, want, ses.read(item))
                stats["telemetry"] += 1
            if item in stream_items:
                want = fill(item)
                sim.emit(item)
                if item not in ses.poll_stream():
                    raise RoundTripError(f"{protocol.id}: stream item {item} was sent and not received")
                check(item, want, {f.name: ses.values[f"{item}.{f.name}"] for f in tm.fields})
                stats["telemetry"] += 1

    # commands: what the simulator decodes must be what was asked
    for _ in range(rounds):
        for name, cmd in protocol.commands.items():
            raw = {a.name: random_raw(a, rng) for a in cmd.args}
            eng = {a.name: codec.to_eng(a, raw[a.name]) for a in cmd.args}
            sim.log.clear()
            ses.command(name, **eng)
            if not sim.log or sim.log[-1][0] != name:
                raise RoundTripError(f"{protocol.id}: command {name} was sent and the simulator decoded {sim.log[-1][0] if sim.log else 'nothing'}")
            for a in cmd.args:
                if not same(raw[a.name], sim.log[-1][1].get(a.name)):
                    raise RoundTripError(f"{protocol.id}: command {name} argument {a.name}: sent {raw[a.name]!r}, simulator decoded {sim.log[-1][1].get(a.name)!r}")
            stats["commands"] += 1

    # patterns
    for index, pat in enumerate(protocol.patterns):
        use, r = str(pat.use), pat.roles
        same_use = [p for p in protocol.patterns if str(p.use) == use]
        k = same_use.index(pat)
        act_args = lambda n: {a.name: codec.to_eng(a, random_raw(a, rng)) for a in protocol.commands[n].args}
        if use == "poll_until_flag":
            ses.run(use, k, **act_args(r["act"]))
            sim.faults.stuck_flag = True
            try:
                ses.run(use, k, **act_args(r["act"]))
                raise RoundTripError(f"{protocol.id}: poll_until_flag did not fail on a flag that never sets")
            except ReplyError as exc:
                if exc.kind != "timeout":
                    raise
            sim.faults.clear()
        elif use == "start_wait_fetch":
            want = fill(r["fetch"])
            check(r["fetch"], want, ses.run(use, k, **act_args(r["start"])))
        elif use == "read_modify_write":
            tm = protocol.telemetry[r["read"]]
            bit = next((f for f in tm.fields if f.bits), None)
            if bit is not None:
                fill(r["read"])
                value = random_raw(bit, rng)
                before = {f.name: sim.get_raw(r["read"], f.name) for f in tm.fields if f.bits and f.name != bit.name}
                ses.run(use, k, **{bit.name: value})
                if sim.get_raw(r["read"], bit.name) != value:
                    raise RoundTripError(f"{protocol.id}: read_modify_write did not set {bit.name}")
                for other, old in before.items():
                    if sim.get_raw(r["read"], other) != old:
                        raise RoundTripError(f"{protocol.id}: read_modify_write changed {other}")
        elif use == "arm_then_act":
            flag = r.get("armed_flag")
            if flag:
                sim.set_raw(r["verify"], flag, 0)
            rejected = sim.counters["rejected"]
            ses.run(use, k, **act_args(r["act"]))
            if sim.counters["rejected"] != rejected:
                raise RoundTripError(f"{protocol.id}: the action was refused although the unit was armed")
            if flag:
                sim.set_raw(r["verify"], flag, 0)
                ses.command(r["act"], **act_args(r["act"]))
                if sim.counters["rejected"] != rejected + 1:
                    raise RoundTripError(f"{protocol.id}: the simulator accepted the action while disarmed")
        elif use == "periodic_kick":
            name, period = ses.kick_period_ms()
            ses.tick()
            kicks = ses.stats["kicks"]
            ses.clock.sleep(period / 2)
            ses.tick()
            if ses.stats["kicks"] != kicks:
                raise RoundTripError(f"{protocol.id}: watchdog command sent before its period")
            ses.clock.sleep(period)
            ses.tick()
            if ses.stats["kicks"] != kicks + 1:
                raise RoundTripError(f"{protocol.id}: watchdog command not sent after its period")
        elif use == "stream_parse" and sim.stream:
            item = next(iter(stream_items))
            want = fill(item)
            sim.faults.garbage, sim.faults.count = 7, 1
            sim.emit(item)
            if item not in ses.poll_stream():
                raise RoundTripError(f"{protocol.id}: stream parser did not resynchronise after noise")
            check(item, want, {f.name: ses.values[f"{item}.{f.name}"] for f in protocol.telemetry[item].fields})
        elif use == "custom":
            continue
        stats["patterns"] += 1

    # faults on the first polled telemetry item
    polled = [i for i, tm in protocol.telemetry.items() if tm.request is not None and tm.fields and not (i in stream_items and str(protocol.family) == "ascii")]
    if polled and str(protocol.family) != "analogue_discrete":
        item = polled[0]
        retries = int(protocol.timing.retries or 0)
        sim.faults.silent, sim.faults.count = True, None
        try:
            ses.read(item)
            raise RoundTripError(f"{protocol.id}: a silent unit was not reported")
        except UnitSilent:
            stats["faults"] += 1
        sim.faults.clear()
        has_sum = (protocol.framing.checksum or spec.framings[str(protocol.framing.style)].get("default_checksum") or "none") != "none"
        if str(protocol.framing.style) == "custom":
            has_sum = True
        if has_sum and getattr(ses.framer, "params", {}).get("checksum_on", "both") in ("both", "reply"):
            sim.faults.corrupt, sim.faults.count = True, None
            try:
                ses.read(item)
                raise RoundTripError(f"{protocol.id}: a damaged reply was accepted")
            except (ReplyError, UnitSilent):
                stats["faults"] += 1
            sim.faults.clear()
            if retries:
                want = fill(item)
                sim.faults.corrupt, sim.faults.count = True, 1
                check(item, want, ses.read(item))
                if ses.stats["retries"] < 1:
                    raise RoundTripError(f"{protocol.id}: the retry was not counted")
                stats["faults"] += 1
        sim.faults.clear()
        want = fill(item)
        check(item, want, ses.read(item))
    return stats
