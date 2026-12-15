"""Command line, message catalogue parity, and the documents of the configurator."""

import re
import string
from pathlib import Path

import pytest
import yaml

from gencube.configurator import cli
from gencube.configurator.text import t
from gencube.core import vocab

from cfg_helpers import board, box, REPO  # noqa: F401 (box is a fixture)

SRC = REPO / "src" / "gencube" / "configurator"
DOCS = REPO / "docs" / "configurator"
BANNED = ["crucial", "vital", "pivotal", "seamless", "leverage", "landscape", "foster", "underscore", "holistic", "nuanced", "myriad", "paramount", "genuinely", "truly", "robust"]


def fields(text: str) -> set[str]:
    return {name for _, name, _, _ in string.Formatter().parse(text) if name}


def test_catalogue_parity():
    en, fr = t.catalogue("en"), t.catalogue("fr")
    assert sorted(set(en) ^ set(fr)) == []
    assert {k for k in en if fields(en[k]) != fields(fr[k])} == set()
    assert not [k for k in en if not en[k].strip() or not fr[k].strip()]


def test_every_key_used_in_the_code_exists():
    code = "\n".join(p.read_text(encoding="utf-8") for p in SRC.glob("*.py"))
    used = set(re.findall(r"""\bt\(\s*["']([a-z_.0-9A-Z]+)["']""", code)) | set(re.findall(r"""both\(\s*["']([a-z_.0-9]+)["']""", code))
    used |= {"md." + k for k in re.findall(r"""\bT\(\s*["']([a-z_0-9]+)["']""", code)}
    used |= {"note." + k for k in re.findall(r"""self\.note\(\s*["']([a-z_0-9]+)["']""", code)}
    used |= {"cli.help." + k for k in re.findall(r"""\bh\(["']([a-z_]+)["']\)""", code)}
    used |= {"custom." + k for k in re.findall(r"""add\("(?:missing|warnings)",\s*"([a-z_0-9]+)\"""", code)}
    used |= {"template." + k for k in re.findall(r"""\bc\("([a-z_]+)\"""", code)}
    used |= {"assumption." + k for k in re.findall(r"""self\.assume\("([a-z_]+)\"""", code)}
    used |= {f"note.{w}_{s}" for w in ("pullups", "terminators") for s in ("ok", "too_many", "too_few", "unsure")}
    used |= {"note.i2c_clash", "note.i2c_clash_resolved", "note.can_id_clash", "note.can_id_clash_resolved", "note.design_complete", "note.design_incomplete"}
    used |= {f"confidence.{c}" for c in vocab.Confidence} | {f"fitted.{f}" for f in vocab.Fitted} | {f"grounding_class.{g}" for g in vocab.GroundingClass}
    used |= {f"define.{k}" for k in re.findall(r"""self\.need\([a-z_\[\]"]+,\s*"([a-z_0-9]+)\"""", code)}
    used |= {f"md.sec_{s}" for s in re.findall(r"""self\.note\([^)]*?(?:INFO|WARNING|ERROR),\s*"([a-z]+)\"""", code)}
    used = {k for k in used if not k.endswith((".", "_"))}
    assert sorted(k for k in used if not t.has(k, "en")) == []


def test_cli_design_writes_three_reports_and_the_adapters(box, tmp_path, capsys):
    box.public(board("t.eps", "eps"))
    box.public(board("t.obc", "obc", pins={"H2-29": {"function": "GND"}, "H1-10": {"function": "UART_TX"}}))
    mission = tmp_path / "m.yaml"
    mission.write_text(yaml.safe_dump({"schema": "gencube.mission/1", "id": "cli-test", "identity": {"name": "CLI test"}, "size": "1U", "profile": "GC-A", "language": "fr",
                                       "parts": [{"designator": "eps", "part": "t.eps", "stack": "main", "position": 1}, {"designator": "obc", "part": "t.obc", "stack": "main", "position": 2}]}), encoding="utf-8")
    out = tmp_path / "out"
    code = cli.main(["--root", str(box.root), "--public-only", "design", str(mission), "-o", str(out), "--adapters", "--pitch", "15.24"])
    assert code == 0
    assert {p.name for p in out.iterdir()} == {"cli-test.design.yaml", "cli-test.design.en.md", "cli-test.design.fr.md", "adapters"}
    assert (out / "adapters" / "t.obc.gc-a.yaml").is_file()
    report = yaml.safe_load((out / "cli-test.design.yaml").read_text(encoding="utf-8"))
    assert report["schema"] == "gencube.design/1" and report["parameters"]["board_pitch_mm"]["value"] == 15.24
    assert "COMPLETE" in capsys.readouterr().out
    assert cli.main(["--root", str(box.root), "--public-only", "--lang", "fr", "design", str(mission)]) == 0
    assert "COMPLÈTE" in capsys.readouterr().out


def test_cli_returns_1_on_a_design_error_and_2_on_a_bad_file(box, tmp_path, capsys):
    for i in range(8):
        box.public(board(f"t.b{i}"))
    mission = tmp_path / "m.yaml"
    mission.write_text(yaml.safe_dump({"schema": "gencube.mission/1", "id": "too-tall", "identity": {"name": "Too tall"}, "size": "1U", "profile": "GC-A",
                                       "parts": [{"designator": f"b{i}", "part": f"t.b{i}", "stack": "main", "position": i + 1} for i in range(8)]}), encoding="utf-8")
    assert cli.main(["--root", str(box.root), "--public-only", "design", str(mission)]) == 1
    assert "Height budget" in capsys.readouterr().out
    assert cli.main(["--root", str(box.root), "--public-only", "design", str(tmp_path / "missing.yaml")]) == 2


def test_cli_families_and_form_factor(box, tmp_path, capsys):
    box.public(board("t.obc", "obc", pins={"H2-29": {"function": "GND"}, "H1-10": {"function": "UART_TX"}}))
    assert cli.main(["--root", str(box.root), "--public-only", "families"]) == 0
    assert "t.obc" in capsys.readouterr().out
    target = tmp_path / "f.md"
    assert cli.main(["--root", str(box.root), "--public-only", "--lang", "fr", "families", "--counts-only", "-o", str(target)]) == 0
    assert "t.obc" not in target.read_text(encoding="utf-8") and "Familles" in target.read_text(encoding="utf-8")
    capsys.readouterr()
    assert cli.main(["--root", str(box.root), "--public-only", "form-factor", "6U"]) == 0
    out = capsys.readouterr().out
    assert "366.0" in out and "exolaunch-nova-xl" in out and "365.9" in out


def test_register_adds_the_commands_to_a_parent_parser():
    import argparse

    parser = argparse.ArgumentParser()
    cli.register(parser.add_subparsers(dest="command"), "en")
    args = parser.parse_args(["configurator", "new-part", "team.x"])
    assert args.func is cli.run and args.configurator_command == "new-part"


@pytest.mark.parametrize("name", ["README.md", "README.fr.md", "ADAPTER_FAMILIES.md"])
def test_documents_exist_and_keep_to_the_style_rules(name):
    text = (DOCS / name).read_text(encoding="utf-8")
    assert len(text) > 1500
    assert "—" not in text
    assert not [w for w in BANNED if re.search(rf"\b{w}\b", text, re.I)]


def test_catalogue_and_data_keep_to_the_style_rules():
    files = [*(SRC / "i18n").glob("*.yaml"), *(SRC / "data").glob("*.yaml"), *(REPO / "data" / "form_factors").glob("*.yaml"), *(REPO / "examples" / "configurator").glob("*.yaml")]
    for path in files:
        text = path.read_text(encoding="utf-8")
        assert "—" not in text, path.name
        assert not [w for w in BANNED if re.search(rf"\b{w}\b", text, re.I)], path.name


def test_user_guides_cover_the_same_commands():
    en, fr = (DOCS / "README.md").read_text(encoding="utf-8"), (DOCS / "README.fr.md").read_text(encoding="utf-8")
    for command in ("design", "families", "new-part", "check-part", "form-factor", "--pitch", "--battery-class", "--dispenser", "--adapters"):
        assert command in en and command in fr, command
    assert en.count("\n## ") == fr.count("\n## ")
    assert "not guaranteed" in en and "ne sont pas garantis" in fr


def test_design_schema_copies_agree():
    assert (REPO / "schemas" / "gencube.design.1.schema.json").read_text(encoding="utf-8") == (SRC / "data" / "gencube.design.1.schema.json").read_text(encoding="utf-8")
