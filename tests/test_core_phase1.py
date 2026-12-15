"""Core points settled after Phase 0: new categories, the unspecified CAN line, rail tolerances, I2C-B wording,
the per-pin current assumption, and a public headline record for every commercial part."""

from pathlib import Path

import pytest

from gencube.core import PartRecord, check_boards, format_result, proposal_to_build
from gencube.core.check import AGREE_CLASS, CONFLICT
from gencube.core.i18n import make_translator, t
from gencube.core.signals import guess_function
from gencube.core.vocab import Category, SignalFunction, function_kind, may_be

from conftest import CORE_PINS, REPO, board

PRIVATE = Path("/home/claude/gencube_private")


@pytest.fixture(scope="module")
def profile(public_cat):
    return public_cat.profile("GC-A")


def part(part_id, category="custom", pins=None, **extra) -> PartRecord:
    return PartRecord.model_validate(board(part_id, category, pins, **extra))


def test_new_categories_and_recategorised_parts(public_cat):
    assert Category("carrier_board") and Category("reference_backbone")
    carriers = {"gomspace.nanodock-adcs-6", "gomspace.nanodock-dmc-3", "gomspace.nanodock-sdr", "alen-space.totem-sdr-motherboard"}
    backbones = {"librecube.board-spec.v1-1", "oresat.backplane.v2", "kyutech.birds-backplane.rev-f", "buildacubesat.bacbus.v4r2"}
    for part_id in carriers:
        assert public_cat.part(part_id).category == "carrier_board"
    for part_id in backbones:
        assert public_cat.part(part_id).category == "reference_backbone"
    assert public_cat.part("endurosat.s-band-uhf-transceiver-2016").category == "uhf_radio"
    left = sorted(i for i in public_cat.public_ids("part") if public_cat.part(i).category == "custom")
    assert left == ["satlab.polaris-ais", "satlab.qubeais", "satlab.srx-8"]  # payload receivers: no category fits yet


def test_bare_can_name_becomes_the_unspecified_function():
    assert guess_function("CAN") == SignalFunction.CAN_A_UNSPEC and guess_function("CAN1") == SignalFunction.CAN_A_UNSPEC
    assert guess_function("CANL") == SignalFunction.CAN_A_L and guess_function("CAN2+") == SignalFunction.CAN_B_H
    assert function_kind(SignalFunction.CAN_A_UNSPEC) == "signal"
    assert may_be(SignalFunction.CAN_A_UNSPEC, SignalFunction.CAN_A_L) and may_be(SignalFunction.CAN_A_UNSPEC, SignalFunction.CAN_B_H)
    assert not may_be(SignalFunction.CAN_A_UNSPEC, SignalFunction.GPIO) and not may_be(SignalFunction.CAN_A_L, SignalFunction.CAN_A_H)


def test_unspecified_can_on_the_core_needs_confirmation_and_is_no_conflict(profile):
    pins = dict(CORE_PINS)
    pins.update({"H1-1": {"function": "CAN_A_UNSPEC", "vendor_name": "CAN"}, "H1-3": {"function": "CAN_A_UNSPEC", "vendor_name": "CAN"}})
    result = check_boards(profile, [("obc", part("obc", "obc", pins)), ("eps", part("eps", "eps", CORE_PINS))])
    assert "core_violation" not in result.codes() and not result.errors
    found = [f for f in result.findings if f.code == "needs_confirmation"]
    assert [f.pin for f in found] == ["H1-1", "H1-3"] and all(f.severity == "warning" for f in found)
    assert "needs confirmation" in found[0].message("en") and "à confirmer" in found[0].message("fr")
    assert result.pins["H1-1"].state == AGREE_CLASS
    proposal = result.adapters["obc"]
    assert proposal.confirm_pins == ["H1-1", "H1-3"] and "H1-1" in proposal.mapped_pins and proposal.hazard_pins == []
    build = proposal_to_build(proposal, profile)
    assert any("H1-1, H1-3" in c["en"] for c in build.checks_required)
    assert "to confirm against the vendor document" in format_result(result, "en")


def test_unspecified_can_between_two_boards_off_the_core(profile):
    a = part("a", pins={"H2-1": {"function": "CAN_A_UNSPEC", "vendor_name": "CAN"}})
    b = part("b", pins={"H2-1": {"function": "CAN_A_H", "vendor_name": "CANH"}})
    c = part("c", pins={"H2-1": {"function": "GPIO"}})
    assert check_boards(profile, [("a", a), ("b", b)]).codes() >= {"needs_confirmation_pair"}
    assert not check_boards(profile, [("a", a), ("b", b)]).errors
    assert check_boards(profile, [("a", a), ("c", c)]).pins["H2-1"].state == CONFLICT


def test_other_use_of_the_i2c_b_pins_says_the_board_gets_an_adapter(profile):
    pins = dict(CORE_PINS)
    pins.update({"H1-21": {"function": "OTHER", "vendor_name": "PAYLOAD_I2C"}, "H1-23": {"function": "GPIO", "vendor_name": "IO7"}})
    result = check_boards(profile, [("obc", part("obc", "obc", pins))])
    said = [f for f in result.findings if f.code == "i2c_b_adapter"]
    assert [f.pin for f in said] == ["H1-21", "H1-23"]
    for lang, words in (("en", ("owner ruling", "adapter that leaves the pin open", "harness")), ("fr", ("décision du responsable", "adaptateur qui laisse la broche ouverte", "harnais"))):
        assert all(w in said[0].message(lang) for w in words)
    assert {"H1-21", "H1-23"} <= set(result.adapters["obc"].blocked_pins) and "core_violation" in result.codes()
    # a board that carries I2C on those pins is not told to adapt
    fine = dict(CORE_PINS)
    fine.update({"H1-21": {"function": "I2C_B_SCL"}, "H1-23": {"function": "I2C_B_SDA"}})
    assert "i2c_b_adapter" not in check_boards(profile, [("x", part("x", pins=fine))]).codes()


def test_regulated_rails_have_assumed_tolerances_and_the_check_uses_them(profile, public_cat):
    for profile_id in ("GC-A", "GC-B"):
        rails = public_cat.profile(profile_id).electrical.rails
        assert (rails["P5V"].min, rails["P5V"].max, rails["P5V"].confidence) == (4.75, 5.25, "assumed")
        assert (rails["P3V3"].min, rails["P3V3"].max, rails["P3V3"].confidence) == (3.135, 3.465, "assumed")
        assert "5 %" in rails["P5V"].note and rails["P5V"].source.title
    narrow = part("narrow", pins={"H2-27": {"function": "P3V3", "direction": "in", "voltage": [3.25, 3.35]}})
    wide = part("wide", pins={"H2-27": {"function": "P3V3", "direction": "in", "voltage": [3.0, 3.6]}, "H2-25": {"function": "P5V", "direction": "in", "voltage": [4.5, 5.5]}})
    high = part("high", "eps", pins={"H2-25": {"function": "P5V", "direction": "out", "voltage": [5.0, 5.4]}})
    assert "rail_voltage_in" in check_boards(profile, [("narrow", narrow)]).codes()
    assert not check_boards(profile, [("wide", wide)]).errors
    assert "rail_voltage_out" in check_boards(profile, [("high", high)]).codes()


def test_pin_current_stays_an_assumption_with_its_source(public_cat):
    for profile_id in ("GC-A", "GC-B"):
        current = public_cat.profile(profile_id).electrical.pin_current_max
        assert current.value == 2.0 and current.unit == "A" and current.confidence == "assumed"
        assert "research note 10" in current.source.title and "2.3 A" in current.source.note and "not yet ruled on by the owner" in current.note


def test_every_commercial_part_has_a_public_headline_without_vendor_tables(public_cat):
    ids = public_cat.public_ids("part")
    commercial = [i for i in ids if not public_cat.part(i).open_hardware]
    assert len(commercial) == 74
    for part_id in commercial:
        record = public_cat.part(part_id)
        assert record.identity.vendor and record.identity.model and record.provenance.source.title
        assert record.provenance.source.url or record.identity.url, part_id
        assert record.stack.pins == {} and not record.connectors and not record.buses and record.protocol is None
        assert not record.power.supplies and not record.power.outputs and not record.inhibits
        for group in ("pins", "electrical_limits", "grounding", "command_set", "mechanical_drawing", "thermal_limits", "inhibits"):
            status = record.completeness.group(group)
            assert status.status == "missing" and status.needs_upload and status.needs_upload[0].vendor_document
    watched = [i for i in commercial if public_cat.part(i).category in ("propulsion", "gnss", "star_tracker")]
    assert watched and all(public_cat.part(i).export_control.note for i in watched)


@pytest.mark.skipif(not (PRIVATE / "parts").is_dir(), reason="private store not present")
def test_every_private_record_has_its_public_headline(public_cat):
    private_ids = sorted(p.stem for p in (PRIVATE / "parts").glob("*.yaml"))
    assert len(private_ids) == 74
    assert [i for i in private_ids if i not in public_cat.public_ids("part")] == []


def test_translator_for_another_package(tmp_path):
    (tmp_path / "en.yaml").write_text("greet: 'Hello {name}'\n", encoding="utf-8")
    (tmp_path / "fr.yaml").write_text("greet: 'Bonjour {name}'\n", encoding="utf-8")
    tr = make_translator(tmp_path)
    assert tr("greet", "fr", name="Ada") == "Bonjour Ada" and tr("state.missing", "fr") == t("state.missing", "fr")
    assert tr.has("greet") and tr.has("state.missing") and not tr.has("no.such")
    assert set(tr.catalogue("en")) == {"greet"}
    with pytest.raises(KeyError):
        tr("nothing.here", "en")
