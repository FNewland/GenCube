"""Parametric parts: geometry rules, masses, records, drawings and (with CadQuery) solid volumes."""

import xml.etree.ElementTree as ET
from pathlib import Path

import pytest
import yaml

from gencube.mech.data import load, val
from gencube.mech.parts import (BracketPart, CageAssembly, PlatePart, end_adapter, mid_stack_tie, panel_bracket, reference_parts, stack_cage,
                                tie_plate_thickness, unit_tray)
from gencube.mech.records import part_record, upload_list, upload_list_markdown

REPO = Path(__file__).resolve().parents[2]
HW = REPO / "hardware" / "mechanical"
PARTS = reference_parts()


def test_cage_holes_are_the_profile_holes():
    profile = yaml.safe_load((REPO / "data" / "profiles" / "gc-a.yaml").read_text(encoding="utf-8"))
    want = sorted((h["x"], h["y"]) for h in profile["mechanical"]["holes"])
    assert sorted(tuple(h) for h in load("cage")["board"]["holes_mm"]) == want
    for p in PARTS:
        if isinstance(p, PlatePart) and p.parameters.get("cells", 1) == 1:
            assert sorted((h.x, h.y) for h in p.holes if h.purpose == "cage") == want
    assert profile["mechanical"]["rod"] == "M3" and profile["mechanical"]["outline_mm"] == load("cage")["board"]["outline_mm"]


def test_hole_pattern_is_not_symmetric():
    holes = load("cage")["board"]["holes_mm"]
    bx, by = load("cage")["board"]["outline_mm"]
    turned = sorted((round(bx - x, 3), round(by - y, 3)) for x, y in holes)
    assert turned != sorted((x, y) for x, y in holes)


def test_plates_fit_the_module_envelope_and_keep_ligaments():
    env = val(load("cage")["module_envelope_mm"])
    for p in PARTS:
        if not isinstance(p, PlatePart):
            continue
        if p.parameters.get("cells", 1) == 1:
            assert p.outline.w <= env and p.outline.h <= env, p.part_id
        for h in p.holes:
            assert p.outline.x0 + h.d / 2 + 1.0 <= h.x <= p.outline.x1 - h.d / 2 - 1.0, (p.part_id, h.label)
            assert p.outline.y0 + h.d / 2 + 1.0 <= h.y <= p.outline.y1 - h.d / 2 - 1.0, (p.part_id, h.label)
            for c in p.cutouts:   # no hole breaks into a cut-out, with the spacer seat clear for cage holes
                clear = 3.0 if h.purpose == "cage" else h.d / 2 + 0.5
                inside_x = c.x0 - clear < h.x < c.x1 + clear
                inside_y = c.y0 - clear < h.y < c.y1 + clear
                assert not (inside_x and inside_y), (p.part_id, h.label, c.label)


def test_tie_plate_fits_between_board_parts():
    assert tie_plate_thickness(15.0, clearance_mm=0.0) == pytest.approx(2.4)
    tie = mid_stack_tie(1)
    assert tie.thickness == 2.0
    assert tie.parameters["lower_spacer_mm"] + tie.thickness + tie.parameters["upper_spacer_mm"] == pytest.approx(13.4)
    with pytest.raises(ValueError):
        mid_stack_tie(1, pitch_mm=13.0)
    cz = load("cage")["board"]["connector_zone_mm"]
    w = tie.cutouts[0]
    assert w.x0 <= cz["x"][0] and w.x1 >= cz["x"][1] and w.y1 >= cz["y"][1]   # the connector passes through the window


def test_bay_tie_carries_two_cages_in_one_orientation():
    tie = mid_stack_tie(2)
    cage_holes = [h for h in tie.holes if h.purpose == "cage"]
    assert len(cage_holes) == 8 and len(tie.cutouts) == 2
    pitch = val(load("cage")["bands"]["gc-b"]["cell_pitch_mm"])
    first, second = cage_holes[:4], cage_holes[4:]
    assert all(b.x - a.x == pytest.approx(pitch) and b.y == a.y for a, b in zip(first, second))   # translated, never turned


def test_unit_tray_examples_carry_their_confidence():
    wheel = unit_tray("gomspace.nanotorque-gsw-600")
    assert wheel.parameters["unit_mass_g"] == 180 and wheel.parameters["unit_mass_confidence"] == "confirmed"
    assert wheel.parameters["hole_position_confidence"] == "unknown" and wheel.placeholder
    unit_holes = [h for h in wheel.holes if h.purpose == "unit"]
    assert len(unit_holes) == 4 and all(h.confidence == "assumed" and h.thread == "M2" for h in unit_holes)
    fp = wheel.ghost[0]
    assert (fp.w, fp.h) == pytest.approx((44, 44)) and all(fp.x0 < h.x < fp.x1 and fp.y0 < h.y < fp.y1 for h in unit_holes)
    star = load("unit_patterns")["patterns"]["aac-hyperion.st200"]
    assert "20 arcsec" in star["export_note"]                                    # the controlled class is not used as an example
    pack = unit_tray("gomspace.nanopower-bp4", tied=True)
    assert len(pack.bosses) == 4 and not [h for h in pack.holes if h.purpose == "unit"]


def test_cage_arithmetic():
    cage = stack_cage(6)
    assert cage.spacer_lengths == [5.0] + [13.4] * 5 + [8.0]
    assert cage.stack_length == pytest.approx(5 + 5 * 15 + 1.6 + 8)
    assert cage.stack_length <= load("cage")["bands"]["gc-a"]["stack_length_max_mm"]["1U"]
    bom = cage.bill_of_materials()
    assert sum(r["quantity"] for r in bom if r["item"] == "spacer") == 4 * 7
    assert cage.mass_g() == pytest.approx(sum(r["quantity"] * r["mass_each_g"] for r in bom))
    assert stack_cage(6, pitch_mm=16.0).spacer_lengths[1] == pytest.approx(14.4)


def test_mass_estimates_for_both_alloys():
    for p in PARTS:
        if isinstance(p, CageAssembly):
            continue
        assert p.mass_g("al7075-t7351") == pytest.approx(p.mass_g("al6061-t6") * 2810 / 2700)
        assert 1.0 < p.mass_g() < 80.0
    plate = end_adapter(window=False)
    assert plate.mass_g() > end_adapter().mass_g()


def test_records_validate_against_the_core_model_and_are_up_to_date():
    from gencube.core import PartRecord

    for p in PARTS:
        rec = part_record(p)
        model = PartRecord.model_validate(rec)
        assert model.licence == "CERN-OHL-P-2.0" and model.open_hardware
        assert "not for flight" in rec["notes"][0].lower() and "not for flight" in rec["summary"]["en"].lower() and "pas pour le vol" in rec["summary"]["fr"]
        if isinstance(p, CageAssembly):
            assert model.category.value == "structure"
        else:
            assert model.category.value == "mechanical_adapter" and model.mechanical.adapter_kind.value == p.kind
            assert model.mechanical.joins
        on_disk = yaml.safe_load((HW / "records" / f"{p.part_id}.yaml").read_text(encoding="utf-8"))
        assert on_disk == rec, f"{p.part_id}: run python -m gencube.mech build"
        if p.placeholder:
            assert rec["completeness"]["mechanical_drawing"]["status"] == "partial"
            assert rec["completeness"]["mechanical_drawing"]["needs_upload"]


def test_drawings_exist_are_well_formed_and_state_the_status():
    from gencube.mech.drawings import draw

    for p in PARTS:
        path = HW / "drawings" / f"{p.part_id}.svg"
        text = path.read_text(encoding="utf-8")
        ET.fromstring(text)
        assert "NOT FOR FLIGHT" in text and "PAS POUR LE VOL" in text and "CERN-OHL-P-2.0" in text
        assert text == draw(p), f"{p.part_id}: run python -m gencube.mech build"
        if isinstance(p, PlatePart):
            assert "5.080" in text and "90.805" in text       # hole table carries the coordinates


def test_step_files_exist_with_status_header():
    for p in PARTS:
        path = HW / "cad" / "step" / f"{p.part_id}.step"
        head = path.read_text(encoding="utf-8", errors="replace")[:400]
        assert head.startswith("ISO-10303-21") and "not for flight" in head and "CERN-OHL-P-2.0" in head


def test_upload_list_covers_every_vendor_in_both_languages():
    doc = upload_list()
    ip = load("interface_patterns")
    assert set(doc["structure_vendors"]) == set(ip["structure_vendors"]) and len(doc["structure_vendors"]) >= 9
    assert set(doc["panel_vendors"]) == set(ip["panel_vendors"])
    for v in list(doc["structure_vendors"].values()) + list(doc["panel_vendors"].values()):
        assert v["pattern_status"] == "unknown" and len(v["items"]) >= 4
        assert all(set(i["item"]) == {"en", "fr"} for i in v["items"])
    for lang, name in (("en", "UPLOAD_LIST.md"), ("fr", "UPLOAD_LIST.fr.md")):
        text = upload_list_markdown(lang)
        assert (HW / name).read_text(encoding="utf-8") == text
        assert "isispace" in text and "gomspace" in text
    assert "must be checked with the authority concerned" in upload_list_markdown("en")
    assert "auprès de l'autorité concernée" in upload_list_markdown("fr")
    assert yaml.safe_load((REPO / "data" / "mech" / "upload_list.yaml").read_text(encoding="utf-8")) == doc


def test_data_files_carry_schema_and_provenance():
    for path in sorted((REPO / "data" / "mech").glob("*.yaml")):
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        assert str(doc["schema"]).startswith("gencube.mech."), path.name
        assert "provenance" in doc and doc["provenance"].get("confidence"), path.name


def test_cad_volumes_match_closed_forms():
    pytest.importorskip("cadquery")
    from gencube.mech import cad

    for p in (mid_stack_tie(1), unit_tray("gomspace.nanopower-bp4", tied=True), panel_bracket(), end_adapter(tapped_cage_holes=True), stack_cage(3)):
        assert cad.volume_mm3(p) == pytest.approx(p.volume_mm3(), rel=2e-3), p.part_id
