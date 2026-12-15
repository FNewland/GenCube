"""The two message catalogues must hold the same keys and the same parameters."""

import re
import string
from pathlib import Path

import pytest

from gencube.core import vocab
from gencube.core.i18n import LANGS, catalogue, t

SRC = Path(__file__).resolve().parents[1] / "src" / "gencube"


def fields(text: str) -> set[str]:
    return {name for _, name, _, _ in string.Formatter().parse(text) if name}


def test_parity_of_keys():
    en, fr = catalogue("en"), catalogue("fr")
    assert sorted(set(en) - set(fr)) == [], "keys missing from fr.yaml"
    assert sorted(set(fr) - set(en)) == [], "keys missing from en.yaml"


def test_parity_of_parameters():
    en, fr = catalogue("en"), catalogue("fr")
    assert {k for k in en if fields(en[k]) != fields(fr[k])} == set()


def test_no_empty_text():
    for lang in LANGS:
        assert not [k for k, v in catalogue(lang).items() if not v.strip()]


def test_every_key_used_in_the_code_exists():
    # the core catalogue serves the core and the main command line; each other package tests its own catalogue
    code = "\n".join(p.read_text(encoding="utf-8") for p in [*(SRC / "core").rglob("*.py"), SRC / "cli.py"])
    used = set(re.findall(r"""\bt\(\s*["']([a-z_.]+)["']""", code))
    used |= set(re.findall(r"""Error\(\s*["']((?:error)\.[a-z_]+)["']""", code))
    used |= {f"check.{c}" for c in re.findall(r"""Finding\(\s*["']([a-z0-9_]+)["']""", code)}
    used |= {f"check.{w}_{s}" for w in ("pullups", "terminators") for s in ("too_many", "too_few", "unsure", "ok")}
    used |= {"check.i2c_address_unknown", "check.can_id_unknown", "check.i2c_clash", "check.can_id_clash", "check.rail_voltage_out", "check.rail_voltage_in"}
    used |= {f"check.{c}" for c in ("power_vs_ground", "power_vs_signal", "ground_vs_signal", "voltage_mismatch", "two_drivers", "function_mismatch")}
    used |= {f"cli.help.{k}" for k in re.findall(r"""\bh\(["']([a-z_]+)["']\)""", code)}
    en = catalogue("en")
    assert sorted(k for k in used if k not in en) == []


def test_vocabulary_words_have_text():
    en = catalogue("en")
    wanted = [f"group.{g}" for g in vocab.DataGroup] + [f"state.{s}" for s in vocab.GroupState]
    wanted += [f"upload.how.{h}" for h in vocab.HowToObtain] + [f"blank.{b}" for b in vocab.AdapterBlank]
    wanted += [f"upload.item.group.{g}" for g in vocab.DataGroup]
    assert [k for k in wanted if k not in en] == []


def test_t():
    assert t("state.missing", "fr") == "manquant"
    assert "x.yaml" in t("error.file_not_found", "en", path="x.yaml")
    with pytest.raises(KeyError):
        t("no.such.key", "en")
    with pytest.raises(KeyError):
        t("error.file_not_found", "en")
    with pytest.raises(ValueError):
        t("state.missing", "de")
