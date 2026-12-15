"""Round trip: the generated simulator stub of every public record is driven by the reference encoder and decoder."""

from pathlib import Path

import pytest

from gencube.fsw import ProtocolStore, ReplyError, Session, UnitSilent, VirtualBus
from gencube.fsw import simgen
from gencube.fsw.records import load_protocol_file
from gencube.fsw.roundtrip import exercise, make_pair

REPO = Path(__file__).resolve().parents[2]
STORE = ProtocolStore(REPO, use_private=False)
IDS = STORE.public_ids()


@pytest.mark.parametrize("record_id", IDS)
def test_generated_simulator_round_trip(record_id, tmp_path):
    protocol = STORE.load(record_id)
    path = simgen.write_simulator(protocol, tmp_path)
    sim = simgen.load_simulator(path)()      # the generated stub, not the generic class
    assert sim.p.id == record_id
    stats = exercise(protocol, seed=3, sim=sim)
    assert stats["fields"] > 0
    assert stats["telemetry"] >= len([t for t in protocol.telemetry.values() if t.fields])
    assert stats["commands"] >= len(protocol.commands)


def test_every_pattern_of_the_closed_list_is_exercised():
    seen = set()
    for rid in IDS:
        seen.update(str(p.use) for p in STORE.load(rid).patterns)
    assert {"poll_until_flag", "start_wait_fetch", "read_modify_write", "arm_then_act", "periodic_kick", "stream_parse", "custom"} <= seen


def test_examples_round_trip():
    for name in ("examples/fsw/new_unit_example.yaml", "examples/protocol_example.yaml"):
        exercise(load_protocol_file(REPO / name))


def test_engineering_values_and_class_view():
    p = STORE.load("synthetic.cmd-eps")
    ses, sim, bus = make_pair(p)
    sim.set("hk", "battery_voltage", 7.4)
    sim.set_raw("hk", "solar_current", [100, 200, 300])
    values = ses.read("hk")
    assert values["battery_voltage"] == pytest.approx(7.4)
    assert values["solar_current"] == pytest.approx([0.1, 0.2, 0.3])
    assert ses.class_values()["battery_voltage"] == pytest.approx(7.4)
    ses.call("set_output", channel=2, on=1)
    assert sim.log[-1] == ("set_output", {"channel": 2, "on": 1})
    # the frame on the wire: command byte, two arguments, CRC-8 over the three
    writes = [e for e in bus.log if e[0] == "w"]
    assert writes[-1][2][:3] == bytes([0x10, 2, 1]) and len(writes[-1][2]) == 4


def test_timing_gap_and_reply_delay_are_respected():
    p = STORE.load("synthetic.cmd-eps")
    ses, sim, bus = make_pair(p)
    ses.read("status")
    ses.read("status")
    writes = [e[3] for e in bus.log if e[0] == "w"]
    reads = [e[3] for e in bus.log if e[0] == "r"]
    assert writes[1] - writes[0] >= p.timing.min_gap_ms
    assert reads[0] - writes[0] >= p.timing.reply_delay_ms


def test_faults_are_reported_and_retried():
    p = STORE.load("synthetic.cmd-eps")
    ses, sim, bus = make_pair(p)
    sim.faults.silent = True
    with pytest.raises(UnitSilent):
        ses.read("hk")
    assert ses.stats["retries"] == p.timing.retries
    sim.faults.clear()
    sim.faults.truncate = 5
    with pytest.raises(ReplyError) as err:
        ses.read("hk")
    assert err.value.kind == "short"
    sim.faults.clear()
    sim.faults.corrupt, sim.faults.count = True, 2
    assert "battery_voltage" in ses.read("hk")      # two damaged replies, then a good one within the retries
    sim.faults.delay_ms = 1000
    with pytest.raises(UnitSilent):
        ses.read("status")


def test_refused_command_and_wrong_address():
    p = STORE.load("synthetic.slip-reaction-wheel")
    ses, sim, bus = make_pair(p)
    sim.faults.nack = True
    with pytest.raises(ReplyError) as err:
        ses.command("set_speed", speed=10.0)
    assert err.value.kind == "nack"
    other = Session(p, bus, address=0x44)       # a frame for another address gets no answer
    sim.faults.clear()
    with pytest.raises(UnitSilent):
        other.read("wheel_state")


def test_arming_failure_stops_the_action():
    p = STORE.load("synthetic.cmd-antenna-release")
    ses, sim, bus = make_pair(p)
    sim.on_arm = lambda args: False              # the unit refuses to arm
    with pytest.raises(ReplyError) as err:
        ses.run("arm_then_act", element=0, burn_time_s=5)
    assert err.value.kind == "not_armed"
    assert all(name != "deploy" for name, _ in sim.log)


def test_watchdog_expiry_resets_the_simulated_unit():
    p = STORE.load("synthetic.cmd-eps")
    ses, sim, bus = make_pair(p)
    sim.set_raw("hk", "boot_count", 9)
    ses.clock.sleep(p.timing.watchdog_period_s * 1000 + 1)
    assert ses.read("hk")["boot_count"] == 0 and sim.counters["watchdog_resets"] == 1
    for _ in range(10):                           # kept alive by tick(): no further reset
        ses.clock.sleep(p.timing.watchdog_period_s * 1000 / 3)
        ses.tick()
    assert sim.counters["watchdog_resets"] == 1


def test_redundant_transport_is_selected_by_option():
    p = STORE.load("synthetic.cmd-antenna-release")
    bus = VirtualBus("i2c")
    ses = Session(p, bus, options={"controller": "redundant"})
    assert ses.transport_name == "redundant" and ses.address == 0x52
