"""CLI smoke tests, in both languages."""

import io

import pytest
import yaml

from gencube.cli import main

from conftest import REPO, board


def run(*argv):
    out = io.StringIO()
    code = main(list(argv), out=out)
    return code, out.getvalue()


def base(sandbox):
    return ["--root", str(sandbox.root), "--private", str(sandbox.private_dir)]


@pytest.fixture
def seeded(sandbox):
    need = {"status": "missing", "needs_upload": [{"item": "stack_pin_table", "vendor_document": "ACME ICD", "how_to_obtain": "vendor_download"}]}
    sandbox.public(board("acme.eps", "eps", completeness={"pins": need}))
    sandbox.public(board("acme.obc", "obc", pins={"H1-41": {"function": "GND"}}))
    return sandbox


def test_data_status_both_languages(seeded):
    code, en = run(*base(seeded), "data", "status")
    assert code == 0 and "acme.eps" in en and "ACME ICD" in en and "2 part(s) shown of 2" in en
    code, fr = run(*base(seeded), "--lang", "fr", "data", "status", "--part", "acme.eps")
    assert code == 0 and "brochages : manquant" in fr and "1 pièce(s) affichée(s) sur 1" in fr


def test_template_import_attach_cycle(seeded, tmp_path):
    target = tmp_path / "fill.yaml"
    code, out = run(*base(seeded), "data", "template", "acme.eps", "-o", str(target))
    assert code == 0 and target.is_file()
    data = yaml.safe_load(target.read_text())
    data["stack"]["pins"] = {"H2-45": {"function": "VBAT", "vendor_name": "BATT"}}
    data["completeness"]["pins"] = {"status": "complete", "needs_upload": []}
    target.write_text(yaml.safe_dump(data))
    code, out = run(*base(seeded), "data", "import", str(target), "--source-rev", "B")
    assert code == 0 and "private store" in out and "pin tables: complete [private store]" in out
    assert "BATT" not in seeded.repo_files_text()
    doc = tmp_path / "acme_icd.pdf"
    doc.write_bytes(b"binary")
    code, out = run(*base(seeded), "--lang", "fr", "data", "attach", "acme.eps", str(doc), "--title", "ACME ICD")
    assert code == 0 and "sha256" in out and (seeded.private_dir / "documents" / "acme.eps" / "acme_icd.pdf").is_file()
    code, out = run(*base(seeded), "--public-only", "data", "status", "--part", "acme.eps")
    assert "pin tables: missing" in out


def test_check_stack_exit_code_and_language(seeded, tmp_path):
    stack = tmp_path / "stack.yaml"
    stack.write_text(yaml.safe_dump({"schema": "gencube.stack/1", "profile": "GC-A", "boards": [{"part": "acme.obc"}]}))
    code, out = run(*base(seeded), "check", "stack", str(stack))
    assert code == 1 and "core violation" in out and "computer blank" in out
    code, out = run(*base(seeded), "--lang", "fr", "check", "stack", str(stack), "--all-pins")
    assert code == 1 and "violation du noyau" in out and "carte vierge d'ordinateur" in out


def test_errors_are_reported_in_the_chosen_language(seeded, capsys):
    code, _ = run(*base(seeded), "--lang", "fr", "data", "status", "--part", "nope")
    assert code == 2 and "Erreur" in capsys.readouterr().err
    code, _ = run("--root", str(seeded.root), "--private", str(seeded.root / "inside"), "data", "status")
    assert code == 2 and "Refused" in capsys.readouterr().err


def test_repository_examples_through_the_cli():
    common = ["--root", str(REPO), "--public-only"]
    code, out = run(*common, "validate", "examples/mission_1u.yaml" if False else str(REPO / "examples" / "mission_1u.yaml"))
    assert code == 0 and "valid gencube.mission/1" in out and "INCOMPLETE" in out
    code, out = run(*common, "check", "stack", str(REPO / "examples" / "stack_conflict.yaml"))
    assert code == 1 and "power against ground" in out
    code, out = run(*common, "--lang", "fr", "check", "stack", str(REPO / "examples" / "mission_3u.yaml"))
    assert "Empilement main" in out
    code, out = run(*common, "data", "status", "--incomplete")
    assert code == 0 and "gomspace.nanopower-p31u" in out


def test_schema_export(tmp_path):
    code, out = run("--root", str(REPO), "schema", "export", "-o", str(tmp_path))
    assert code == 0 and len(list(tmp_path.glob("*.schema.json"))) == 8


def test_help_is_localised(capsys):
    with pytest.raises(SystemExit):
        main(["--lang", "fr", "--help"])
    assert "langue des messages" in capsys.readouterr().out
