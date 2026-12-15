"""Documents: generated references are current, bilingual files exist, style rules hold."""

import importlib.util
import re
from pathlib import Path

import pytest
import yaml

from gencube.core import validate

from conftest import REPO

BANNED = ["crucial", "vital", "pivotal", "robust", "seamless", "leverage", "landscape", "foster", "underscore", "holistic",
          "nuanced", "myriad", "paramount", "genuinely", "truly"]


def _gen():
    spec = importlib.util.spec_from_file_location("gen_schema_doc", REPO / "tools" / "gen_schema_doc.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_bilingual_documents_exist():
    for name in ("README.md", "README.fr.md", "LICENSE", "LICENSES.md", "docs/CORE_SCHEMA.md", "docs/CORE_SCHEMA.fr.md",
                 "docs/DATA_TIERS.md", "docs/DATA_TIERS.fr.md", "docs/CONTRIBUTING.md"):
        assert (REPO / name).is_file(), name


def test_french_field_descriptions_cover_every_field():
    gen = _gen()
    fr = yaml.safe_load((REPO / "docs" / "fields.fr.yaml").read_text(encoding="utf-8"))
    keys = gen.all_keys()
    assert sorted(set(keys) - set(fr)) == [], "fields without a French description"
    assert sorted(set(fr) - set(keys)) == [], "French descriptions of fields that no longer exist"
    assert all(str(v).strip() for v in fr.values())


@pytest.mark.parametrize("lang, name", [("en", "CORE_SCHEMA.md"), ("fr", "CORE_SCHEMA.fr.md")])
def test_schema_reference_is_current(lang, name):
    assert (REPO / "docs" / name).read_text(encoding="utf-8") == _gen().render(lang), "run: python tools/gen_schema_doc.py"


def test_schema_reference_documents_every_model_and_field():
    gen = _gen()
    text = (REPO / "docs" / "CORE_SCHEMA.md").read_text(encoding="utf-8")
    for bucket in gen.models_in_order().values():
        for model in bucket:
            assert f"#### `{model.__name__}`" in text
            for name, field in gen.own_fields(model):
                assert f"| `{field.alias or name}` |" in text


def test_worked_examples_parse_and_the_part_example_is_valid():
    sections = yaml.safe_load((REPO / "docs" / "schema_text.yaml").read_text(encoding="utf-8"))["sections"]
    for key, section in sections.items():
        assert yaml.safe_load(section["example"]) is not None, key
        assert set(section["title"]) == set(section["body"]) == set(section["example_note"]) == {"en", "fr"}
    for key in ("gencube.part/1", "gencube.payload_contract/1", "gencube.stack/1", "gencube.protocol/1"):
        validate(yaml.safe_load(sections[key]["example"]), f"example of {key}")


def test_style_rules():
    files = [REPO / "README.md", REPO / "README.fr.md", REPO / "LICENSES.md", *(REPO / "docs").glob("*.md"), *(REPO / "docs").glob("*.yaml"),
             *(REPO / "src" / "gencube" / "core" / "i18n").glob("*.yaml"), *(REPO / "data").rglob("*.yaml"), *(REPO / "examples").glob("*.yaml")]
    for path in files:
        if path.name == "BUILD_BRIEF.md":
            continue
        text = path.read_text(encoding="utf-8")
        found = [w for w in BANNED if re.search(rf"\b{w}\b", text, re.I)]
        assert not found, f"{path.name}: {found}"
        assert text.count("—") == 0, f"{path.name}: em dash"
