"""Tests for the owner rulings and review defects of 15 December 2026 that touch the electrical hardware (R3, R5, D5, D16)."""

from __future__ import annotations

import pytest

from gencube.core import Catalogue
from gencube.core.adapter import AdapterBuild
from gencube.core.part import PartRecord
from gencube.hw.build import apply_build, board_for
from gencube.hw.check import HAZARDS, check_board
from gencube.hw.cli import format_checks, main
from gencube.hw.layout import adapter_height_mm, height_budget
from gencube.hw.model import load_board

from .support import BLANKS, EXAMPLES, REPO, variant


def result(board, code):
    return next(r for r in check_board(board) if r.code == code)


def test_r3_adapter_height_is_the_figure_hw_height_prints():
    for blank, board_id in (("load_board", "gc-blank-load"), ("power_system", "gc-blank-power"), ("computer", "gc-blank-computer")):
        value, known = adapter_height_mm(blank)
        budget = height_budget(load_board(board_id))
        assert value == 13.6 == budget["extra_over_pitch_mm"]["15.0"]
        assert known is budget["all_values_known"] is False      # two connector body heights are still estimates


def test_r5_computer_blank_has_a_can_node_connector_like_the_load_blank():
    load, computer = load_board("gc-blank-load"), load_board("gc-blank-computer")
    p3_load = next(c for c in load.connectors.values() if c.port_class == "P3")
    p3 = [c for c in computer.connectors.values() if c.port_class == "P3"]
    assert len(p3) == 1 and list(p3[0].pins) == list(p3_load.pins) == ["P3V3", "P5V", "VBAT", "GND", "CAN_L", "CAN_H"]
    cid = p3[0].id
    assert {f"HP.{cid}_P3V3", f"HP.{cid}_P5V", f"HP.{cid}_VBAT", f"BT.{cid}_CAN_L", f"BT.{cid}_CAN_H"} <= set(computer.links)
    assert all(computer.links[link].default == "open" for link in computer.links if link.startswith((f"HP.{cid}", f"BT.{cid}")))
    assert not [r.code for r in check_board(computer) if r.passed is False]


def _obc_build():
    """The adapter build the configurator proposes for the computer of the 3U reference (public tier)."""
    from gencube.configurator import configure

    cat = Catalogue(root=REPO, use_private=False)
    design = configure(cat, REPO / "examples" / "configurator" / "ref-3u-gc-a.yaml")
    return design.builds["obc"], cat.part("acubesat.obc-adcs.v2-5")


def test_r5_reference_3u_computer_build_finds_its_can_connector():
    build, part = _obc_build()
    assert [str(b.port_class) for b in build.harness_breakouts] == ["P3"]
    built = apply_build(build, board_for(build), part)
    codes = {f.code for f in built.findings}
    assert "no_harness_connector" not in codes and not built.errors
    assert [row.target for row in built.plan if row.what == "breakout"] == ["J13.CAN_L", "J13.CAN_H"]


def test_d5_build_that_leaves_the_supply_inputs_open_is_not_a_pass():
    """The record as it stood before the 3.3 V default of 15 December: supply pins of unidentified rail, left open."""
    build, part = _obc_build()
    pins = ("H1-47", "H1-48", "H1-49", "H1-50")
    raw = part.model_dump(mode="json", by_alias=True, exclude_none=True)
    for pin in pins:
        raw["stack"]["pins"][pin] = {"function": "P_OTHER", "vendor_name": raw["stack"]["pins"][pin]["vendor_name"]}
    part = PartRecord.model_validate(raw)
    build = build.model_copy(update={"mapping": [m for m in build.mapping if m.board_pin not in pins]})
    built = apply_build(build, board_for(build), part)
    finding = next(f for f in built.findings if f.code == "board_supply_undefined")
    assert finding.severity == "incomplete" and all(pin in finding.params["pins"] for pin in pins)
    assert built.safe and not built.verified          # reported as incomplete: never "no error found" on its own


def test_reference_3u_computer_is_fed_from_the_3v3_rail_by_default():
    build, part = _obc_build()
    fed = {m.board_pin: (str(m.function), m.backbone_pin) for m in build.mapping if m.board_pin in ("H1-47", "H1-48", "H1-49", "H1-50")}
    assert len(fed) == 4 and all(f == "P3V3" and b in ("H2-27", "H2-28") for f, b in fed.values())
    assert all(str(part.stack.pins[p].confidence) == "assumed" for p in fed)


def _synthetic(pins: dict, mapping=(), blocked=()):
    record = PartRecord.model_validate({
        "schema": "gencube.part/1", "id": "example.unit", "identity": {"vendor": "Synthetic", "model": "unit"}, "category": "obc",
        "provenance": {"source": {"title": "test"}, "confidence": "assumed"}, "stack": {"type": "PC104-H1H2", "pins": pins},
        "completeness": {"pins": {"status": "complete"}},
    })
    build = AdapterBuild.model_validate({
        "schema": "gencube.adapter/1", "id": "example.unit.gc-a", "blank": "computer", "target_part": "example.unit", "profile": "GC-A",
        "mapping": list(mapping), "blocked_pins": list(blocked),
    })
    return apply_build(build, board_for(build), record)


def test_d5_named_rail_input_left_open_is_an_error_and_a_mapped_one_is_not():
    pins = {"H2-27": {"function": "P3V3", "direction": "in", "voltage": {"min": 3.0, "max": 3.6, "unit": "V"}},
            "H2-29": {"function": "GND"}, "H2-30": {"function": "GND"}, "H2-32": {"function": "GND"}}
    grounds = [{"function": "GND", "backbone_pin": p, "board_pin": p} for p in ("H2-29", "H2-30", "H2-32")]
    unpowered = _synthetic(pins, mapping=grounds, blocked=["H2-27"])
    assert "board_unpowered" in {f.code for f in unpowered.errors} and not unpowered.safe
    powered = _synthetic(pins, mapping=grounds + [{"function": "P3V3", "backbone_pin": "H2-27", "board_pin": "H2-27"}])
    assert not {"board_unpowered", "board_supply_undefined", "board_supply_unknown"} & {f.code for f in powered.findings}


def test_d16_hazard_answered_not_addressed_is_not_a_pass(capsys):
    for board_id in BLANKS:
        board = load_board(board_id)
        r = result(board, "hazard_coverage")
        assert r.passed is not True and r.status == "open" and r.open_items
        text = format_checks(board, check_board(board), "en")
        assert "[not addressed]" in text and "every check that applies passes" not in text and "This is not a pass" in text
        assert "non traité" in format_checks(board, check_board(board), "fr")
    assert main(["check", "gc-blank-load"]) == 2

    def all_addressed(raw):
        for name, answer in raw["hazards"].items():
            if answer.get("by") == "not_addressed":
                raw["hazards"][name] = {"by": "procedure", "note": "test"}
    board = variant("gc-blank-load", all_addressed)
    assert result(board, "hazard_coverage").passed is True
    assert "every check that applies passes" in format_checks(board, check_board(board), "en")
    assert set(HAZARDS) >= set(board.hazards)


@pytest.mark.parametrize("lang, phrase", [("en", "cannot be used"), ("fr", "est inutilisable")])
def test_d16_invalid_part_file_gives_a_translated_error_not_a_traceback(tmp_path, capsys, lang, phrase):
    bad = tmp_path / "bad_part.yaml"
    bad.write_text("schema: gencube.part/1\nid: x\ncategory: nonsense\n", encoding="utf-8")
    code = main(["--lang", lang, "build", str(EXAMPLES / "build_example-eps.yaml"), "--part", str(bad)])
    err = capsys.readouterr().err
    assert code == 3 and phrase in err and "bad_part.yaml" in err and "category" in err and "Traceback" not in err
    broken = tmp_path / "bad_build.yaml"
    broken.write_text("schema: gencube.adapter/1\nid: x\nblank: nothing\n", encoding="utf-8")
    assert main(["--lang", lang, "build", str(broken)]) == 3 and phrase in capsys.readouterr().err
    assert main(["--lang", lang, "height", "gc-bench-mb"]) == 3 and capsys.readouterr().err.strip()
