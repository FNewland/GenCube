"""Stack conflict checker on constructed cases and on the examples."""

import pytest

from gencube.core import PartRecord, check_boards, check_stack, format_result, proposal_to_build
from gencube.core.check import AGREE, AGREE_CLASS, CONFLICT, CORE_VIOLATION, SINGLE, UNUSED
from gencube.core.vocab import AdapterBlank

from conftest import CORE_PINS, REPO, board


@pytest.fixture(scope="module")
def profile(public_cat):
    return public_cat.profile("GC-A")


def part(part_id, category="custom", pins=None, **extra) -> PartRecord:
    return PartRecord.model_validate(board(part_id, category, pins, **extra))


def run(profile, *parts):
    return check_boards(profile, [(p.id, p) for p in parts])


def test_boards_on_the_core_only_agree_and_need_no_adapter(profile):
    result = run(profile, part("a", pins=CORE_PINS), part("b", pins=CORE_PINS))
    assert not result.errors
    assert result.pins["H1-41"].state == AGREE and result.pins["H1-5"].state == UNUSED
    assert all(a.blank == AdapterBlank.none and not a.blocked_pins for a in result.adapters.values())
    assert len(result.adapters["a"].mapped_pins) == len(CORE_PINS)


def test_power_against_ground_and_signal(profile):
    a = part("a", pins={"H1-45": {"function": "P3V3", "vendor_name": "VCC"}, "H1-47": {"function": "SW_OUT"}})
    b = part("b", pins={"H1-45": {"function": "GND"}, "H1-47": {"function": "GPIO"}})
    result = run(profile, a, b)
    codes = {(f.pin, f.code) for f in result.errors}
    assert ("H1-45", "power_vs_ground") in codes and ("H1-47", "power_vs_signal") in codes
    assert result.pins["H1-45"].state == CONFLICT
    assert result.adapters["a"].hazard_pins == ["H1-45", "H1-47"] == result.adapters["a"].blocked_pins


def test_voltage_mismatch_two_drivers_and_function_mismatch(profile):
    a = part("a", pins={
        "H1-10": {"function": "P_OTHER", "voltage": [11, 13]}, "H1-11": {"function": "P5V"},
        "H1-12": {"function": "UART_TX", "direction": "out"}, "H1-13": {"function": "GPIO"}, "H1-14": {"function": "GPIO", "direction": "in"},
        "H1-15": {"function": "GND"},
    })
    b = part("b", pins={
        "H1-10": {"function": "P_OTHER", "voltage": [3, 3.6]}, "H1-11": {"function": "VBAT"},
        "H1-12": {"function": "UART_TX", "direction": "out"}, "H1-13": {"function": "SPI_SCK"}, "H1-14": {"function": "GPIO", "direction": "out"},
        "H1-15": {"function": "AGND"},
    })
    result = run(profile, a, b)
    got = {f.pin: f.code for f in result.errors}
    assert got == {"H1-10": "voltage_mismatch", "H1-11": "voltage_mismatch", "H1-12": "two_drivers", "H1-13": "function_mismatch"}
    assert result.pins["H1-14"].state == AGREE and result.pins["H1-15"].state == AGREE_CLASS


def test_core_violation_names_the_board_and_blocks_the_pin(profile):
    good = part("good", pins=CORE_PINS)
    bad = part("bad", "obc", pins={**CORE_PINS, "H1-41": {"function": "GPIO", "vendor_name": "IO.7"}, "H2-45": {"function": "GND"}})
    result = run(profile, good, bad)
    violations = [f for f in result.errors if f.code == "core_violation"]
    assert {(f.pin, f.parts) for f in violations} == {("H1-41", ("bad",)), ("H2-45", ("bad",))}
    assert result.pins["H1-41"].state == CORE_VIOLATION
    proposal = result.adapters["bad"]
    assert proposal.blank == AdapterBlank.computer and {"H1-41", "H2-45"} <= set(proposal.blocked_pins)
    assert "H1-41" not in proposal.mapped_pins and "H1-43" in proposal.mapped_pins
    assert result.adapters["good"].blank == AdapterBlank.none
    assert "IO.7" in violations[0].message("en") and "noyau" in format_result(result, "fr")


def test_other_bus_instance_on_a_core_pin_is_a_note_not_a_violation(profile):
    result = run(profile, part("a", pins={"H1-41": {"function": "I2C_B_SDA"}}))
    assert result.pins["H1-41"].state == AGREE_CLASS and not result.errors
    assert "core_class_only" in result.codes()


def test_rail_voltage_against_the_profile(profile):
    feeder = part("feeder", "eps", pins={"H2-45": {"function": "VBAT", "direction": "out", "voltage": [12.0, 16.8]}})
    load = part("load", pins={"H2-45": {"function": "VBAT", "direction": "in", "voltage": [6.5, 8.4]}})
    fine = part("fine", pins={"H2-45": {"function": "VBAT", "direction": "in", "voltage": [5.0, 18.0]}})
    result = run(profile, feeder, load, fine)
    got = {f.parts[0]: f.code for f in result.errors}
    assert got == {"feeder": "rail_voltage_out", "load": "rail_voltage_in"}
    assert result.adapters["feeder"].blank == AdapterBlank.power_system


def test_two_sources_on_a_core_rail_is_a_warning(profile):
    a = part("a", "eps", pins={"H2-25": {"function": "P5V", "direction": "out"}})
    b = part("b", "eps", pins={"H2-25": {"function": "P5V", "direction": "out"}})
    result = run(profile, a, b)
    assert not result.errors and "two_rail_sources" in result.codes()


def _bus_board(name, **bus):
    return part(name, pins=CORE_PINS, buses=[bus])


def test_i2c_address_clash_and_pullup_counts(profile):
    a = _bus_board("a", type="i2c", instance="A", address=0x20, pullups="fitted")
    b = _bus_board("b", type="i2c", instance="A", address=0x20, pullups="fitted")
    c = _bus_board("c", type="i2c", instance="A", address=0x21, pullups="not_fitted")
    result = run(profile, a, b, c)
    clash = next(f for f in result.errors if f.code == "i2c_clash")
    assert clash.parts == ("a", "b") and "0x20" in clash.message("en") and "0x20" in clash.message("fr")
    assert "pullups_too_many" in result.codes()
    assert "pullups_ok" in run(profile, a, c).codes()
    none = _bus_board("d", type="i2c", instance="A", address=0x22, pullups="not_fitted")
    assert "pullups_too_few" in run(profile, c, none).codes()
    unknown = _bus_board("e", type="i2c", instance="A")
    codes = run(profile, c, unknown).codes()
    assert {"pullups_unsure", "i2c_address_unknown"} <= codes
    # the same address on the two bus instances is no clash
    other_bus = _bus_board("f", type="i2c", instance="B", address=0x20, pullups="fitted")
    assert "i2c_clash" not in run(profile, a, other_bus).codes()


def test_can_node_clash_and_terminator_counts(profile):
    a = _bus_board("a", type="can", instance="A", node_id=5, termination="fitted")
    b = _bus_board("b", type="can", instance="A", node_id=5, termination="fitted")
    c = _bus_board("c", type="can", instance="A", node_id=6, termination="fitted")
    result = run(profile, a, b, c)
    assert {"can_id_clash", "terminators_too_many"} <= result.codes()
    assert "terminators_ok" in run(profile, a, c).codes()
    d = _bus_board("d", type="can", instance="A", node_id=7, termination="not_fitted")
    assert "terminators_too_few" in run(profile, a, d).codes()
    second = _bus_board("g", type="can", instance="B", node_id=1)
    assert "bus_not_in_profile" in run(profile, second).codes()  # GC-A has one CAN bus on the backbone


def test_grounding_mix_hazards(profile):
    eps = part("eps", "eps", pins=CORE_PINS, grounding={"grounding_class": "hard_tied"})
    obc = part("obc", "obc", pins=CORE_PINS, grounding={"grounding_class": "hard_tied"})
    radio = part("radio", "uhf_radio", pins=CORE_PINS, grounding={"grounding_class": "rf"})
    sensor = part("sensor", pins=CORE_PINS)
    quiet = part("quiet", pins=CORE_PINS, grounding={"grounding_class": "rc_tied"})
    result = run(profile, eps, obc, radio, sensor, quiet)
    by_code = {f.code: f for f in result.findings if f.code.startswith("ground_")}
    assert by_code["ground_multiple_hard"].parts == ("eps", "obc") and by_code["ground_multiple_hard"].severity == "error"
    assert by_code["ground_hard_not_eps"].parts == ("obc",)
    assert by_code["ground_unknown"].parts == ("sensor",) and by_code["ground_rf"].parts == ("radio",)
    assert not [f for f in run(profile, eps, quiet).findings if f.code.startswith("ground_")]


def test_blank_by_category_and_not_connected_pins(profile):
    extra = {"H1-47": {"function": "GPIO"}, "H1-48": {"function": "NC"}}
    result = run(profile, part("p", "battery", pins=extra), part("c", "obc", pins=extra), part("l", "camera", pins=extra))
    assert [a.blank for a in result.adapters.values()] == [AdapterBlank.power_system, AdapterBlank.computer, AdapterBlank.load_board]
    assert result.adapters["p"].blocked_pins == ["H1-47"] and result.adapters["p"].hazard_pins == []
    assert result.pins["H1-48"].state == UNUSED and result.pins["H1-47"].state == AGREE


def test_displaced_rail_is_linked_by_the_adapter(profile):
    odd = part("odd", "obc", pins={"H1-45": {"function": "P3V3"}, "H1-46": {"function": "P3V3"}, "H2-29": {"function": "GND"}, "H1-33": {"function": "GND"}})
    result = run(profile, odd)
    assert result.adapters["odd"].remapped == {"H1-45": "H2-27", "H1-46": "H2-28"}
    build = proposal_to_build(result.adapters["odd"], profile)
    assert build.blank == AdapterBlank.computer and build.verification.status == "not_started"
    linked = {m.board_pin: (m.backbone_pin, m.link) for m in build.mapping if m.link}
    assert linked == {"H1-45": ("H2-27", "L1"), "H1-46": ("H2-28", "L2")}
    assert "H1-33" in build.blocked_pins


def test_check_stack_applies_options_and_reports_missing_data(sandbox):
    record = board(
        "acme.opt", "eps",
        pins={"H1-41": {"function": "GPIO"}},
        options={"i2c": {"default": None, "choices": {"fitted": {"patch": {"stack": {"pins": {"H1-41": {"function": "I2C_A_SDA"}}}}}}}},
        completeness={"pins": {"status": "partial", "needs_upload": [{"item": "verify_pin_table", "vendor_document": "ACME ICD", "how_to_obtain": "nda"}]}},
    )
    sandbox.public(record)
    cat = sandbox.cat()
    plain = check_stack(cat, "GC-A", [("acme.opt", {})])
    assert "core_violation" in plain.codes()
    chosen = check_stack(cat, "GC-A", [("acme.opt", {"i2c": "fitted"}), ("acme.opt", {"i2c": "fitted"})])
    assert "core_violation" not in chosen.codes() and chosen.boards == ["acme.opt", "acme.opt#2"]
    assert chosen.incomplete and "incomplete" in chosen.codes()
    assert any(u.vendor_document == "ACME ICD" for u in chosen.completeness.uploads)
    text = format_result(chosen, "en")
    assert "INCOMPLETE" in text and "ACME ICD" in text and "non-disclosure" in text


def test_example_stack_shows_conflict_and_adapter(public_cat):
    doc = public_cat.load_file(REPO / "examples" / "stack_conflict.yaml")
    result = check_stack(public_cat, doc.profile, [(b.part, b.options) for b in doc.boards])
    assert ("H1-45", "power_vs_ground") in {(f.pin, f.code) for f in result.errors}
    assert not [f for f in result.errors if f.code == "core_violation"]
    obdh = result.adapters["spacelab.obdh2"]
    assert obdh.blank == AdapterBlank.computer and "H1-45" in obdh.hazard_pins and obdh.remapped["H1-45"] == "H2-27"
    assert result.adapters["libre-space.satnogs-comms.v0-3"].blank == AdapterBlank.load_board
    assert result.incomplete
    stored = public_cat.adapter("spacelab.obdh2.gc-a")
    from gencube.core import dump_model

    assert dump_model(stored) == dump_model(proposal_to_build(obdh, public_cat.profile("GC-A"))), "catalogue/adapters example is out of date"
    for lang in ("en", "fr"):
        assert format_result(result, lang, all_pins=True)


def test_example_missions_check(public_cat):
    for name in ("mission_1u.yaml", "mission_3u.yaml"):
        mission = public_cat.load_file(REPO / "examples" / name)
        assert all(public_cat.has("part", p.part) for p in mission.parts), "examples use public parts only"
        result = check_stack(public_cat, mission.profile, [(p.part, p.options) for p in mission.stack_parts("main")])
        assert result.incomplete  # the commercial power system has no public pin table
        assert "no_pin_table" in result.codes()
