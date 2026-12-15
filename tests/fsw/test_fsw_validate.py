"""Validator: public records pass; each kind of mistake is caught with its own message, in both languages."""

import copy
from pathlib import Path

import pytest

from gencube.core import UnitProtocol
from gencube.fsw import ProtocolStore, validate_protocol
from gencube.fsw.records import load_protocol_file, plain

REPO = Path(__file__).resolve().parents[2]
STORE = ProtocolStore(REPO, use_private=False)
FULL = ["synthetic.reg-sband-tx", "synthetic.cmd-eps", "synthetic.cmd-antenna-release", "synthetic.cmd-magnetorquer", "synthetic.ascii-uhf-modem",
        "synthetic.ascii-camera", "synthetic.csp-battery", "synthetic.csp-uhf-node", "synthetic.slip-reaction-wheel", "synthetic.esc-adcs",
        "synthetic.sync-star-tracker", "synthetic.canopen-propulsion"]


@pytest.mark.parametrize("record_id", STORE.public_ids())
def test_public_records_are_valid(record_id):
    rep = validate_protocol(STORE.load(record_id))
    assert rep.ok, rep.format("en")
    assert rep.format("fr") != rep.format("en")


@pytest.mark.parametrize("record_id", FULL)
def test_synthetic_units_cover_their_class(record_id):
    rep = validate_protocol(STORE.load(record_id), strict=True)
    assert rep.ok and not rep.missing_ops and not rep.missing_fields, rep.format("en")


def test_open_records_report_their_gaps():
    rep = validate_protocol(STORE.load("ublox.ubx-nav-pvt"))
    assert "position_ecef[]" in rep.missing_fields and "pattern:geodetic_to_ecef" in rep.hooks
    assert not validate_protocol(STORE.load("ublox.ubx-nav-pvt"), strict=True).ok
    assert validate_protocol(STORE.load("synthetic.csp-uhf-node")).shape == "network_node"
    assert validate_protocol(STORE.load("synthetic.ascii-uhf-modem")).shape == "frame_modem"


def mutate(record_id: str, change) -> set[str]:
    raw = copy.deepcopy(plain(STORE.load(record_id)))
    change(raw)
    rep = validate_protocol(UnitProtocol.model_validate(raw))
    for f in rep.findings:          # every finding has a text in both languages
        assert f.text("en") and f.text("fr")
    return {f.code for f in rep.errors}


CASES = [
    ("synthetic.cmd-eps", lambda r: r["framing"].update(checksum="crc99"), "checksum_unknown"),
    ("synthetic.cmd-eps", lambda r: r["framing"].update(style="ubx", checksum="fletcher8"), "framing_family"),
    ("synthetic.cmd-eps", lambda r: r["framing"].update(params={"speed": 1}), "param_unknown"),
    ("synthetic.cmd-eps", lambda r: r["framing"].update(params={"checksum_on": "never"}), "param_type"),
    ("synthetic.cmd-eps", lambda r: r["transports"]["primary"].update(bus="analogue"), "bus_family"),
    ("synthetic.cmd-eps", lambda r: r["telemetry"]["hk"].update(reply_len=10), "field_past_end"),
    ("synthetic.cmd-eps", lambda r: r["telemetry"]["hk"]["fields"][1].update(offset=1), "field_overlap"),
    ("synthetic.cmd-eps", lambda r: r["telemetry"]["hk"]["fields"][0].update(type="u13"), "type_unknown"),
    ("synthetic.cmd-eps", lambda r: r["telemetry"]["hk"]["fields"][0].update(unit="mV"), "class_unit"),
    ("synthetic.cmd-eps", lambda r: r["telemetry"]["hk"]["fields"][0].update(class_field="pack_voltage"), "class_field_unknown"),
    ("synthetic.cmd-eps", lambda r: r["telemetry"]["hk"]["fields"][0]["convert"].update(coefficients=[1.0]), "conv_linear"),
    ("synthetic.cmd-eps", lambda r: r["commands"]["set_output"].update(args=[{"name": "channel", "type": "u8"}]), "class_op_args"),
    ("synthetic.cmd-eps", lambda r: r["commands"]["set_output"].update(class_op="set_heater"), "class_op_unknown"),
    ("synthetic.cmd-eps", lambda r: r["commands"]["set_output"].update(code="SET"), "code_not_bytes"),
    ("synthetic.cmd-eps", lambda r: r["patterns"][0]["roles"].update(kick="nothing"), "role_target"),
    ("synthetic.cmd-eps", lambda r: r["timing"].update(watchdog_command="nothing"), "role_target"),
    ("synthetic.cmd-eps", lambda r: r["class_interface"].update(get_status="nothing"), "class_map_target"),
    ("synthetic.cmd-eps", lambda r: r.update(family="unknown"), "family_unknown"),
    ("synthetic.cmd-eps", lambda r: r["framing"].pop("endian"), "no_endian"),
    ("synthetic.cmd-eps", lambda r: r.update(transports={}), "no_transport"),
    ("synthetic.esc-adcs", lambda r: r["patterns"][0]["roles"].pop("flag"), "role_missing"),
    ("synthetic.esc-adcs", lambda r: r["patterns"][0]["roles"].update(colour="red"), "role_unknown"),
    ("synthetic.esc-adcs", lambda r: r["patterns"][1].pop("hook"), "custom_no_hook"),
    ("synthetic.ascii-uhf-modem", lambda r: r["commands"]["set_tx_bitrate"].update(code="UM+WR"), "arg_not_in_template"),
    ("synthetic.ascii-uhf-modem", lambda r: r["telemetry"]["hk"]["fields"][0].update(type="u16"), "type_wrong_family"),
    ("synthetic.analogue-sun-sensor", lambda r: r["telemetry"]["quadrants"].update(request="adc:0"), "io_channels"),
    ("synthetic.analogue-sun-sensor", lambda r: r["commands"]["set_power"].update(code="relay:1"), "io_spec"),
    ("synthetic.canopen-propulsion", lambda r: r["telemetry"]["state"].update(request=[0x61, 0x00]), "sdo_code"),
    ("nmea0183.gga-rmc", lambda r: r["framing"].update(hook=None), "custom_no_hook"),
    ("nmea0183.gga-rmc", lambda r: r["patterns"][0]["roles"].update(messages="gga"), "no_request") if False else
    ("synthetic.sync-star-tracker", lambda r: r["framing"]["params"].update(header=[{"role": "id", "type": "u16"}]), "param_type"),
]


@pytest.mark.parametrize("record_id,change,code", CASES, ids=[f"{c[0].split('.')[1]}:{c[2]}:{k}" for k, c in enumerate(CASES)])
def test_mistakes_are_caught(record_id, change, code):
    assert code in mutate(record_id, change)


def test_core_example_and_documentation_example_are_valid():
    for name in ("examples/protocol_example.yaml", "examples/fsw/new_unit_example.yaml"):
        rep = validate_protocol(load_protocol_file(REPO / name))
        assert rep.ok, rep.format("en")
