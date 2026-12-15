"""Completeness report and the upload mechanism: status, template, import, attach."""

import pytest
import yaml

from gencube.core import DataError, design_completeness, format_design, format_status, import_overlay, part_status, template_for
from gencube.core.vocab import DataGroup, GroupState, Tier

from conftest import board

DOC = "ACME EPS Interface Control Document"


def _headline(sandbox):
    need = lambda item: {"status": "missing", "needs_upload": [{"item": item, "vendor_document": DOC, "how_to_obtain": "vendor_request"}]}  # noqa: E731
    record = board("acme.eps", "eps")
    record["stack"] = {"type": "PC104-H1H2"}
    record["completeness"] = {
        "pins": need("stack_pin_table"), "electrical_limits": need("electrical_limits"), "grounding": need("grounding_scheme"),
        "command_set": {"status": "not_applicable"}, "mechanical_drawing": {"status": "complete"},
        "thermal_limits": need("thermal_limits"), "inhibits": need("inhibit_wiring"),
    }
    sandbox.public(record)
    return sandbox.cat()


def test_status_lists_what_is_missing_and_where_it_is(sandbox):
    cat = _headline(sandbox)
    status = part_status(cat, "acme.eps")
    assert not status.complete
    pins = status.group(DataGroup.pins)
    assert pins.status == GroupState.missing and pins.held_in == "none"
    assert pins.needs_upload[0].vendor_document == DOC
    assert status.group(DataGroup.mechanical_drawing).held_in == "public"
    en, fr = format_status(status, "en"), format_status(status, "fr")
    assert "pin tables: missing [no data]" in en and DOC in en and "ask the maker for it" in en
    assert "brochages : manquant [aucune donnée]" in fr and DOC in fr and "à demander au fabricant" in fr


def test_design_on_missing_data_is_incomplete_with_upload_list(sandbox):
    cat = _headline(sandbox)
    sandbox.public(board("acme.done", completeness={g.value: {"status": "complete"} for g in DataGroup}))
    report = design_completeness(cat, ["acme.eps", "acme.done", "acme.eps"])
    assert not report.complete
    assert {u.part for u in report.uploads} == {"acme.eps"} and len(report.uploads) == 5
    assert {u.vendor_document for u in report.uploads} == {DOC}
    assert "INCOMPLETE" in format_design(report, "en") and "INCOMPLÈTE" in format_design(report, "fr")
    assert design_completeness(cat, ["acme.done"]).complete
    only_mech = design_completeness(cat, ["acme.eps"], (DataGroup.mechanical_drawing,))
    assert only_mech.complete


def test_template_import_round_trip(sandbox, tmp_path):
    cat = _headline(sandbox)
    text = template_for(cat, "acme.eps", "en")
    assert text.startswith("# Fill-in data file for part acme.eps") and DOC in text
    assert template_for(cat, "acme.eps", "fr").startswith("# Fichier de données à remplir")
    skeleton = yaml.safe_load(text)
    assert skeleton["id"] == "acme.eps" and skeleton["provenance"]["source"]["title"] == DOC
    assert {"stack", "power", "grounding", "thermal", "inhibits"} <= set(skeleton) and "protocol" not in skeleton

    # an untouched template names its source (pre-filled) but holds placeholders only: it imports and adds nothing harmful
    filled = {
        "schema": "gencube.part/1",
        "id": "acme.eps",
        "provenance": {"source": {"title": DOC, "rev": "C", "page": "12"}, "confidence": "confirmed"},
        "stack": {"pins": {"H2-45": {"function": "VBAT", "vendor_name": "VBAT_OUT", "direction": "out", "voltage": [6.0, 8.4]}, "H1-47": {"function": "SW_OUT", "vendor_name": "OUT1"}}},
        "power": {"outputs": [{"name": "OUT1", "voltage": [4.9, 5.1], "current_limit": 1.5, "switched": True, "channels": 1}]},
        "grounding": {"grounding_class": "rc_tied", "mounting_holes": {"tie": "1 Mohm and 10 nF", "resistance_ohm": 1000000.0}},
        "inhibits": [{"kind": "rbf", "wiring": "", "connector": "", "pins": []}],
        "completeness": {"pins": {"status": "complete", "needs_upload": []}, "grounding": {"status": "complete", "needs_upload": []}},
    }
    path = tmp_path / "filled.yaml"
    path.write_text(yaml.safe_dump(filled, sort_keys=False))
    part_id, stored = import_overlay(cat, path)
    assert part_id == "acme.eps" and str(stored).startswith(str(sandbox.private_dir))

    loaded = cat.load("part", "acme.eps")
    part = loaded.model
    pin = part.stack.pins["H2-45"]
    assert pin.tier == Tier.private and pin.source.title == DOC and pin.source.rev == "C" and pin.confidence == "confirmed"
    out = part.power.outputs[0]
    assert out.current_limit.value == 1.5 and out.current_limit.source.title == DOC and out.voltage.source.title == DOC and out.channels == 1
    assert part.grounding.mounting_holes.source.title == DOC and part.grounding.grounding_class == "rc_tied"
    status = part_status(cat, "acme.eps")
    assert status.group(DataGroup.pins).status == GroupState.complete and status.group(DataGroup.pins).held_in == "private"
    assert status.group(DataGroup.thermal_limits).status == GroupState.missing
    assert "[private store]" in format_status(status, "en")
    # nothing of it reached the repository
    assert "VBAT_OUT" not in sandbox.repo_files_text()
    # a second import adds to the first
    more = {"schema": "gencube.part/1", "id": "acme.eps", "thermal": {"operating": [-40, 85]}, "completeness": {"thermal_limits": {"status": "complete"}}}
    path.write_text(yaml.safe_dump(more))
    import_overlay(cat, path, source_title="ACME EPS datasheet", source_rev="2")
    part = cat.part("acme.eps")
    assert part.thermal.operating.max == 85 and part.thermal.operating.source.title == "ACME EPS datasheet"
    assert "H2-45" in part.stack.pins


def test_import_needs_a_source_and_a_valid_file(sandbox, tmp_path):
    cat = _headline(sandbox)
    path = tmp_path / "f.yaml"
    path.write_text(yaml.safe_dump({"schema": "gencube.part/1", "id": "acme.eps", "thermal": {"operating": [-40, 85]}}))
    with pytest.raises(DataError) as err:
        import_overlay(cat, path)
    assert err.value.key == "error.import_no_source"
    path.write_text(yaml.safe_dump({"schema": "gencube.part/1", "id": "acme.eps", "thermal": {"operating": [-40, 85], "colour": "red"}}))
    with pytest.raises(DataError) as err:
        import_overlay(cat, path, source_title="X")
    assert err.value.key == "error.validation"
    assert not (sandbox.private_dir / "parts" / "acme.eps.yaml").exists()
    path.write_text("schema: gencube.mission/1\nid: x\n")
    with pytest.raises(DataError) as err:
        import_overlay(cat, path, source_title="X")
    assert err.value.key == "error.import_not_part"


def test_attach_copies_and_hashes_without_parsing(sandbox, tmp_path):
    cat = _headline(sandbox)
    doc = tmp_path / "icd.pdf"
    doc.write_bytes(b"%PDF-1.4 not really a pdf")
    entry = cat.private.attach("acme.eps", doc, title=DOC)
    import hashlib

    assert entry["sha256"] == hashlib.sha256(doc.read_bytes()).hexdigest() and entry["bytes"] == doc.stat().st_size
    assert (sandbox.private_dir / entry["file"]).read_bytes() == doc.read_bytes()
    cat.private.attach("acme.eps", doc, title=DOC)  # attaching again replaces the entry
    assert len(cat.private.documents("acme.eps")) == 1
    status = part_status(cat, "acme.eps")
    assert status.documents and DOC in format_status(status, "en")
    assert not list(sandbox.root.rglob("*.pdf"))
    assert status.group(DataGroup.pins).status == GroupState.missing  # attaching a document fills in no value
