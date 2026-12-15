"""The four board descriptions keep the profile's rules, and the checker notices when a description breaks one."""

from __future__ import annotations

import pytest

from gencube.hw.check import HAZARDS, check_board, single_link_shorts, stack_pad_positions
from gencube.hw.model import STACK_PINS, BoardError, board_ids, load_board

from .support import BENCH, BLANKS, PROFILES, boards, variant  # noqa: F401


def result(board, code):
    return next(r for r in check_board(board) if r.code == code)


def test_four_boards():
    assert sorted(board_ids()) == sorted(BLANKS + [BENCH])


@pytest.mark.parametrize("profile", PROFILES)
@pytest.mark.parametrize("board_id", BLANKS + [BENCH])
def test_every_check_passes(boards, board_id, profile):
    failed = [(r.code, r.details[:3]) for r in check_board(boards[(board_id, profile)]) if r.passed is False]
    assert failed == []


@pytest.mark.parametrize("board_id", BLANKS + [BENCH])
def test_status_is_stated(boards, board_id):
    board = boards[(board_id, "GC-A")]
    assert board.status == {"state": "unbuilt, unverified, not for flight", "built": False, "verified": False, "flight": False}
    assert board.licence == "CERN-OHL-P-2.0"


@pytest.mark.parametrize("board_id", BLANKS)
def test_blank_core_and_open_pins(boards, board_id):
    board = boards[(board_id, "GC-A")]
    uf = board.graph(board.state("default"))
    for pin, function in board.core.items():
        assert uf.find(f"J1.{pin}") == uf.find(f"J2.{pin}") == uf.find(function)
    comps = board.components(board.state("default"))
    for pin in STACK_PINS:
        if pin not in board.core:
            assert comps[uf.find(f"J1.{pin}")] == [f"J1.{pin}"], "a lower non-core pin has no copper beyond its pad"
            members = comps[uf.find(f"J2.{pin}")]
            assert [m for m in members if m in board.pin_owner] == [f"J2.{pin}"]
    assert len(board.service_lines) == 8
    assert not [n for n in board.nets.values() if n.inhibit]


@pytest.mark.parametrize("board_id", BLANKS)
def test_blank_applicable_checks_all_ran(boards, board_id):
    results = check_board(boards[(board_id, "GC-A")])
    ran = {r.code for r in results if r.passed is True}
    assert {"core_continuity", "non_core_open", "no_inhibit_routing", "power_pin_current", "single_link_power_short",
            "two_link_rule", "service_lines", "bus_rules", "mechanical", "link_area", "status"} <= ran
    # defect D16: the blanks answer two hazards with not_addressed, so the hazard check is open, no longer a pass
    hazards = next(r for r in results if r.code == "hazard_coverage")
    assert hazards.status == "open" and hazards.passed is None and hazards.open_items == ["logic_levels", "i2c_multi_master"]


def test_bench_applicable_checks_all_ran(boards):
    results = check_board(boards[(BENCH, "GC-A")])
    ran = {r.code for r in results if r.passed is True}
    assert {"non_core_open", "bench_default_isolated", "slot_isolation", "bench_core_bus", "no_inhibit_routing",
            "power_pin_current", "single_link_power_short", "two_link_rule", "bus_rules", "ground_reference", "mechanical"} <= ran
    # defect D16: one hazard of the bench board is answered not_addressed, so the hazard check is open, no longer a pass
    hazards = next(r for r in results if r.code == "hazard_coverage")
    assert hazards.status == "open" and hazards.open_items == ["i2c_multi_master"]


def test_bench_slots(boards):
    board = boards[(BENCH, "GC-A")]
    slots = board.stack_connectors()
    assert len(slots) == 6 and all(len(c.pins) == 104 for c in slots)
    # every pin of every slot has its own patch post
    uf = board.graph(set())
    for conn in slots:
        n = conn.slot[1:]
        for pin in conn.pins:
            assert uf.find(conn.node(pin)) == uf.find(f"PF{n}.{pin}")
    # per slot: a switch and a sense resistor on each of the three rails, and a monitor
    for n in range(1, 7):
        for rail in ("VBAT", "P5V", "P3V3"):
            assert board.parts[f"U{n}_{rail}"].role == "supply_switch"
            assert board.parts[f"RS{n}_{rail}"].role == "current_sense"
        assert board.parts[f"U{n}_MON"].role == "current_sense"
    # supply rails are not offered on the backbone patch posts
    assert not [p for p in board.connectors["PBB"].pins if p in ("VBAT", "P5V", "P3V3")]


def test_bench_inhibit_switches_reach_only_their_connector(boards):
    board = boards[(BENCH, "GC-A")]
    comps = board.components(board.state("all_closed"))
    uf = board.graph(board.state("all_closed"))
    for net in [n.name for n in board.nets.values() if n.inhibit]:
        pins = [m for m in comps[uf.find(net)] if m in board.pin_owner]
        assert pins and all(board.pin_owner[m].id == "J_INH" for m in pins)


def test_per_pin_current_comes_from_the_profile(boards):
    board = boards[("gc-blank-load", "GC-A")]
    r = result(board, "power_pin_current")
    assert r.params["per_pin"] == board.profile.electrical.pin_current_max.value == 2.0
    assert any("GND: 4 pins, 8.0 A available, 7.0 A stated" in row for row in r.params["rows"])


# ---- the checker notices broken descriptions


def test_detects_overstated_load():
    board = variant("gc-blank-load", lambda raw: raw["design_loads"]["values"].update({"P5V": 4.5}))
    r = result(board, "power_pin_current")
    assert r.passed is False and any("P5V" in d for d in r.details)


def test_detects_ground_return_overload():
    board = variant("gc-blank-load", lambda raw: raw["design_loads"]["values"].update({"VBAT": 4.0, "P5V": 3.0, "P3V3": 3.0}))
    r = result(board, "power_pin_current")
    assert r.passed is False and any("GND" in d for d in r.details)


def test_detects_non_core_pin_wired():
    def edit(raw):
        raw["links"]["X1"] = {"a": "J1.H1-10", "b": "J2.H1-10", "default": "closed", "rating_a": 0.5}
    assert result(variant("gc-blank-load", edit), "non_core_open").passed is False


def test_detects_broken_core():
    def edit(raw):
        raw["generate"]["CL"]["upper_via"]["default"] = "open"
    assert result(variant("gc-blank-computer", edit), "core_continuity").passed is False


def test_detects_inhibit_on_a_blank():
    def edit(raw):
        raw["nets"]["KILL"] = {"inhibit": True, "nodes": ["J2.H2-41"]}
    assert result(variant("gc-blank-power", edit), "no_inhibit_routing").passed is False


def test_detects_inhibit_reaching_a_slot_or_a_link():
    def to_post(raw):
        raw["connectors"]["PX"] = {"kind": "patch", "pins": {"1": "INH_RBF_A"}}
    r = result(variant(BENCH, to_post), "no_inhibit_routing")
    assert r.passed is False and any("PX.1" in d for d in r.details)
    # joining an inhibit net to a named slot net is refused when the description is loaded
    with pytest.raises(BoardError):
        variant(BENCH, lambda raw: raw["nets"]["INH_RBF_A"].update({"nodes": ["JS2.H2-41"]}))

    def to_link(raw):
        raw["links"]["BAD"] = {"a": "INH_SEP1_A", "b": "BB_VBAT", "default": "open", "rating_a": 1.0}
    assert result(variant(BENCH, to_link), "no_inhibit_routing").passed is False


def test_detects_single_link_rail_short():
    def edit(raw):
        raw["links"]["SEL"] = {"a": "P5V", "b": "P3V3", "default": "open", "rating_a": 1.0}
    r = result(variant("gc-blank-load", edit), "single_link_power_short")
    assert r.passed is False and any("SEL" in d and "P3V3" in d and "P5V" in d for d in r.details)


def test_detects_power_field_that_is_not_doubled():
    def edit(raw):
        raw["generate"]["PM"]["series"] = 1
    board = variant("gc-blank-load", edit)
    assert result(board, "two_link_rule").passed is False
    # and the consequence: with one pin on 3.3 V, one more link joins it to 5 V
    closed = board.state("default") | {"PM.P3V3.H1-45"}
    tried, shorts = single_link_shorts(board, closed)
    assert any("PM.P5V.H1-45" in s for s in shorts)


def test_doubled_power_field_has_no_single_link_short_from_any_one_pin_build(boards):
    board = boards[("gc-blank-load", "GC-A")]
    for pin in ("H1-45", "H2-10", "H2-25"):
        closed = (board.state("default") - set(board.core_links.get(f"J2.{pin}", []))) | {f"PM.P3V3.{pin}.a", f"PM.P3V3.{pin}.b"}
        tried, shorts = single_link_shorts(board, closed)
        assert tried > 1800 and shorts == []


def test_detects_slots_joined():
    def edit(raw):
        raw["parts"]["RX"] = {"kind": "series", "pins": {"1": "JS1.H1-9", "2": "JS2.H1-9"}}
    assert result(variant(BENCH, edit), "slot_isolation").passed is False
    # the same fault written as one net over two slots is refused when the description is loaded
    with pytest.raises(BoardError):
        variant(BENCH, lambda raw: raw["nets"].update({"SHARED": {"nodes": ["JS1.H1-9", "JS2.H1-9"]}}))


def test_detects_slot_hardwired_to_backbone():
    def edit(raw):
        raw["parts"]["RX"] = {"kind": "series", "pins": {"1": "JS3.H1-1", "2": "BB_CAN_A_L"}}
    board = variant(BENCH, edit)
    assert result(board, "slot_isolation").passed is False
    assert result(board, "bench_default_isolated").passed is False


def test_detects_second_ground_reference_and_tied_holes():
    def second(raw):
        raw["links"]["GRP2"] = {"a": "GND", "b": "CHASSIS", "default": "open", "rating_a": 10.0}
    assert result(variant(BENCH, second), "ground_reference").passed is False

    def tied(raw):
        raw["generate"][0]["body"]["links"]["MHL{n}"]["default"] = "closed"
    assert result(variant(BENCH, tied), "ground_reference").passed is False


def test_detects_terminator_fitted_by_default_and_wrong_count():
    def fitted(raw):
        raw["links"]["TERM.A1.H"]["default"] = "closed"
    assert result(variant(BENCH, fitted), "bus_rules").passed is False

    def third(raw):
        raw["parts"]["RT_A3"] = {"kind": "load", "part": "can_split_terminator", "role": "can_terminator", "bus": "CAN_A", "pins": {"H": "RT_A3_H", "L": "RT_A3_L"}}
        raw["links"]["TERM.A3.H"] = {"a": "RT_A3_H", "b": "BB_CAN_A_H", "default": "open", "rating_a": 1.0}
    assert result(variant(BENCH, third), "bus_rules").passed is False


def test_detects_missing_hazard_answer_and_false_status():
    def no_answer(raw):
        del raw["hazards"]["battery_class"]
    assert result(variant("gc-blank-load", no_answer), "hazard_coverage").passed is False

    def claims_built(raw):
        raw["status"]["verified"] = True
    assert result(variant("gc-blank-load", claims_built), "status").passed is False
    assert set(HAZARDS) >= {"battery_class", "inhibits", "back_powering", "can_termination", "i2c_pullups"}


def test_link_field_that_does_not_fit_is_reported():
    def edit(raw):
        raw["generate"]["PM"]["cell_mm"] = [3.0, 3.0]
    r = result(variant("gc-blank-load", edit), "link_area")
    assert r.passed is False and "does not fit" in r.details[0]


def test_pad_positions_follow_the_recorded_template():
    pos = stack_pad_positions()
    assert pos["H1-1"] == (13.97, 83.185) and pos["H1-2"] == (13.97, 85.725)
    assert pos["H2-1"] == (13.97, 88.265) and pos["H2-52"] == (77.47, 90.805)
    assert len(set(pos.values())) == 104


def test_unknown_generator_and_bad_ids_are_refused():
    with pytest.raises(BoardError):
        variant("gc-blank-load", lambda raw: raw["generate"].update({"ZZ": {"type": "nonsense"}}))
    with pytest.raises(BoardError):
        load_board("../etc/passwd")
    with pytest.raises(BoardError):
        load_board("_blank-base")
