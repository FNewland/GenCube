"""An adapter build file is applied to its blank and checked before anyone solders it."""

from __future__ import annotations

import pytest
import yaml

from gencube.core.adapter import AdapterBuild
from gencube.core.part import PartRecord
from gencube.hw.build import apply_build, board_for, inhibit_pins, load_build, load_part_file
from gencube.hw.cli import format_build, main

from .support import EXAMPLES, REPO


def run(build_name: str, part_name: str | None):
    build = load_build(EXAMPLES / f"build_{build_name}.yaml")
    part = load_part_file(EXAMPLES / f"part_{part_name}.yaml") if part_name else None
    return build, apply_build(build, board_for(build), part)


def make(blank: str, part: dict, mapping=(), blocked=(), breakouts=()):
    record = PartRecord.model_validate({
        "schema": "gencube.part/1", "id": "example.unit", "identity": {"vendor": "Synthetic", "model": "unit"}, "category": "custom",
        "provenance": {"source": {"title": "test"}, "confidence": "assumed"}, "stack": {"type": "PC104-H1H2", "pins": part},
        "completeness": {"pins": {"status": "complete"}},
    })
    build = AdapterBuild.model_validate({
        "schema": "gencube.adapter/1", "id": "example.unit.gc-a", "blank": blank, "target_part": "example.unit", "profile": "GC-A",
        "mapping": list(mapping), "blocked_pins": list(blocked), "harness_breakouts": list(breakouts),
    })
    return build, apply_build(build, board_for(build), record)


def test_radio_build_is_verified():
    build, r = run("example-radio", "example-radio")
    assert r.safe and r.verified
    assert r.fit == ["HL.S1.J13_TX", "HL.S2.J13_RX", "PM.P3V3.H1-45.a", "PM.P3V3.H1-45.b", "PM.P3V3.H1-46.a", "PM.P3V3.H1-46.b", "SM.S1.H1-17", "SM.S2.H1-18"]
    assert r.remove == []
    assert r.single_link_tried > 1800
    # the built netlist: both board pins on the 3.3 V net, the serial pins on the harness and nowhere else
    board = board_for(build)
    uf = board.graph(r.closed)
    assert uf.find("J2.H1-45") == uf.find("J2.H1-46") == uf.find("P3V3") == uf.find("J1.H2-27")
    assert uf.find("J2.H1-17") == uf.find("J13.TX") and uf.find("J2.H1-17") != uf.find("J2.H1-18")
    assert len(r.service_lines) == 2


def test_computer_build_moves_the_second_bus_and_blocks_core_positions():
    build, r = run("example-computer", "example-computer")
    assert r.safe and r.verified
    assert set(r.remove) == {"CL.H1-21", "CL.H1-23"}
    board = board_for(build)
    uf = board.graph(r.closed)
    assert uf.find("J2.H1-5") == uf.find("I2C_B_SDA") == uf.find("J1.H1-23")
    assert uf.find("J2.H1-23") != uf.find("I2C_B_SDA")          # the board's own pin on that position is kept off the bus
    assert len(board.components(r.closed)[uf.find("J2.H1-23")]) == 1
    assert "core_blocked_at_board" in r.codes() and "port_class_differs" in r.codes()


def test_unsafe_power_build_is_refused():
    build, r = run("example-eps-unsafe", "example-eps")
    assert not r.safe and not r.verified
    codes = r.codes()
    assert {"inhibit_routed", "power_mismatch", "voltage_range"} <= codes
    by_code = {f.code: f for f in r.errors}
    assert by_code["inhibit_routed"].params["pin"] == "H2-41"
    assert by_code["power_mismatch"].params == {"pin": "H2-35", "backbone": "P5V", "board": "P3V3"}
    assert {f.params["pin"] for f in r.errors if f.code == "voltage_range"} == {"H2-45", "H2-46"}
    text = format_build(r, build, "fr")
    assert "DANGEREUX" in text and "H2-41" in text


def test_safe_power_build_keeps_battery_pins_off_and_leaves_switch_pins_alone():
    build, r = run("example-eps", "example-eps")
    assert r.safe and r.verified
    assert {"CL.H2-45.a", "CL.H2-45.b", "CL.H2-46.a", "CL.H2-46.b"} == set(r.remove)
    board = board_for(build)
    uf = board.graph(r.closed)
    comps = board.components(r.closed)
    for pin in ("H2-41", "H2-42", "H2-45", "H2-46"):
        assert comps[uf.find(f"J2.{pin}")] == [f"J2.{pin}"]
    assert uf.find("J2.H1-47") == uf.find("J10.OUT_A") and uf.find("J2.H1-49") == uf.find("J10.OUT_B")
    assert uf.find("J10.OUT_A") != uf.find("J10.OUT_B")
    assert "single_link_short" not in r.codes()


def test_cli_exit_codes(capsys):
    ok = main(["build", str(EXAMPLES / "build_example-radio.yaml"), "--part", str(EXAMPLES / "part_example-radio.yaml")])
    bad = main(["--lang", "fr", "build", str(EXAMPLES / "build_example-eps-unsafe.yaml"), "--part", str(EXAMPLES / "part_example-eps.yaml")])
    out = capsys.readouterr().out
    assert ok == 0 and bad == 1
    assert "Do not build" not in out.split("example.eps.gc-a.unsafe")[0]
    assert "Ne pas réaliser ce montage" in out


def test_without_a_pin_table_the_result_is_incomplete():
    build = load_build(EXAMPLES / "build_example-radio.yaml")
    r = apply_build(build, board_for(build), None)
    assert r.safe and not r.verified and "pins_unknown" in r.codes()


def test_partial_pin_table_is_incomplete():
    build = load_build(EXAMPLES / "build_example-radio.yaml")
    raw = yaml.safe_load((EXAMPLES / "part_example-radio.yaml").read_text(encoding="utf-8"))
    raw["completeness"]["pins"]["status"] = "partial"
    r = apply_build(build, board_for(build), PartRecord.model_validate(raw))
    assert r.safe and not r.verified and "pins_partial" in r.codes()


def test_inhibit_pin_cannot_be_mapped_blocked_pins_are_fine():
    pins = {"H2-33": {"function": "INH_KILL"}, "H2-29": {"function": "GND"}}
    _, r = make("power_system", pins, mapping=[{"function": "GND", "backbone_pin": "H2-29", "board_pin": "H2-33"}])
    assert not r.safe and "inhibit_routed" in r.codes()
    _, r = make("power_system", pins, mapping=[{"function": "INH_RBF", "backbone_pin": "H2-29", "board_pin": "H2-33"}])
    assert not r.safe and "inhibit_routed" in r.codes()
    _, r = make("power_system", pins, blocked=["H2-33"])
    assert r.safe and r.fit == [] and "inhibit_routed" not in r.codes()


def test_inhibit_pins_include_the_inhibits_section():
    record = PartRecord.model_validate({
        "schema": "gencube.part/1", "id": "example.unit", "identity": {"vendor": "Synthetic", "model": "unit"}, "category": "eps",
        "provenance": {"source": {"title": "test"}, "confidence": "assumed"},
        "stack": {"type": "PC104-H1H2", "pins": {"H2-40": {"function": "INH_SEP"}}},
        "inhibits": [{"kind": "rbf", "connector": "stack", "pins": ["H2-49", "H2-50"]}],
    })
    assert inhibit_pins(record) == {"H2-40", "H2-49", "H2-50"}


def test_rail_onto_a_signal_pin_and_signal_onto_a_rail_are_errors():
    pins = {"H1-10": {"function": "GPIO"}, "H1-12": {"function": "P5V"}}
    _, r = make("load_board", pins, mapping=[{"function": "VBAT", "backbone_pin": "H2-45", "board_pin": "H1-10"}])
    assert "rail_on_signal" in r.codes() and not r.safe
    _, r = make("load_board", pins, mapping=[{"function": "I2C_A_SDA", "backbone_pin": "H1-41", "board_pin": "H1-12"}])
    assert "signal_on_power" in r.codes() and not r.safe


def test_board_using_a_core_position_for_something_else_must_block_it():
    pins = {"H2-45": {"function": "GPIO"}}
    _, r = make("load_board", pins)
    assert "rail_on_signal" in r.codes() and not r.safe          # VBAT would reach a signal pin
    _, r = make("load_board", pins, blocked=["H2-45"])
    assert r.safe and set(r.remove) == {"CL.H2-45.a", "CL.H2-45.b"}


def test_plain_ground_pins_cannot_be_isolated():
    _, r = make("load_board", {"H2-29": {"function": "GPIO"}}, blocked=["H2-29"])
    assert "core_not_isolable" in r.codes() and not r.safe


def test_more_than_eight_service_lines_is_refused():
    pins = {f"H1-{n}": {"function": "GPIO"} for n in range(5, 15)}
    breakouts = [{"port_class": "P2", "board_pins": [f"H1-{n}" for n in range(5, 10)]},
                 {"port_class": "P4", "board_pins": [f"H1-{n}" for n in range(10, 14)]}]
    _, r = make("load_board", pins, breakouts=breakouts)
    assert "too_many_service_lines" in r.codes() and not r.safe


def test_supply_pin_cannot_go_out_through_a_signal_service_line():
    pins = {"H1-47": {"function": "SW_OUT", "channel": "1"}}
    _, r = make("load_board", pins, breakouts=[{"port_class": "P1", "board_pins": ["H1-47"]}])
    assert "power_on_service_line" in r.codes() and not r.safe


def test_path_current_against_the_part_limit():
    pins = {"H1-45": {"function": "P3V3", "current_limit": {"value": 1.5, "unit": "A"}}}
    _, r = make("load_board", pins, mapping=[{"function": "P3V3", "backbone_pin": "H2-27", "board_pin": "H1-45"}])
    assert "path_current" in r.codes() and not r.safe


def test_wrong_blank_and_wrong_part():
    build = load_build(EXAMPLES / "build_example-radio.yaml")
    from gencube.hw.model import load_board

    r = apply_build(build, load_board("gc-blank-computer"), load_part_file(EXAMPLES / "part_example-computer.yaml"))
    assert {"wrong_blank", "wrong_part"} <= r.codes()


def test_catalogue_draft_build_runs_public_only(capsys):
    path = REPO / "catalogue" / "adapters" / "spacelab.obdh2.gc-a.yaml"
    if not path.exists():
        pytest.skip("draft build not in the catalogue")
    code = main(["build", str(path), "--public-only"])
    out = capsys.readouterr().out
    assert code in (0, 2) and "PM.P3V3.H1-45.a" in out
