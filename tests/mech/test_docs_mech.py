"""Documents of stream E2: both languages exist, state the status, and quote numbers that match the data."""

import re
from pathlib import Path

import pytest

from gencube.mech import docsgen
from gencube.mech.envelope import envelope
from gencube.mech.stack import Cage, bolt_check, preload_budget

REPO = Path(__file__).resolve().parents[2]
DOCS = REPO / "docs" / "hardware" / "mechanical"
HW = REPO / "hardware" / "mechanical"
PAIRS = [(DOCS, "README"), (DOCS, "STRUCTURAL_MODEL"), (DOCS, "PITCH_DECISION"), (DOCS, "ENVELOPE_TABLE"), (DOCS, "PITCH_TABLE"),
         (DOCS, "PARTS_AND_MASS"), (HW, "README"), (HW, "LOAD_PATH"), (HW, "UPLOAD_LIST")]
BANNED = ["crucial", "vital", "pivotal", "seamless", "leverage", "landscape", "foster", "underscore", "holistic", "nuanced", "myriad",
          "paramount", "genuinely", "truly", "robust"]


@pytest.mark.parametrize("folder,stem", PAIRS)
def test_both_languages_with_status(folder, stem):
    en = (folder / f"{stem}.md").read_text(encoding="utf-8")
    fr = (folder / f"{stem}.fr.md").read_text(encoding="utf-8")
    assert "not for flight" in en.lower()
    assert "pas pour le vol" in fr.lower()
    assert len(re.findall(r"^#+ ", en, flags=re.M)) == len(re.findall(r"^#+ ", fr, flags=re.M))   # same sections
    for word in BANNED:
        assert not re.search(rf"\b{word}", en, flags=re.I), (stem, word)


def test_generated_tables_are_up_to_date():
    for lang, suffix in (("en", ".md"), ("fr", ".fr.md")):
        assert (DOCS / f"ENVELOPE_TABLE{suffix}").read_text(encoding="utf-8") == docsgen.envelope_table(lang)
        assert (DOCS / f"PITCH_TABLE{suffix}").read_text(encoding="utf-8") == docsgen.pitch_table_md(lang)
        assert (DOCS / f"PARTS_AND_MASS{suffix}").read_text(encoding="utf-8") == docsgen.mass_table(lang)


def test_structural_model_quotes_current_numbers():
    text = (DOCS / "STRUCTURAL_MODEL.md").read_text(encoding="utf-8")
    band = envelope()["bands"]["gc-a"]
    rows = {r["boards_between_ties"]: r for r in band["spans"]}
    for k in (2, 3, 4, 5, 6):
        a, b = rows[k]["no_gapping"], rows[k]["partial_opening"]
        line = f"| {k} | {rows[k]['span_mm']:g} mm | {a['max_mass_per_board_g']:.0f} g | {a['max_mass_midspan_g']:.0f} g | {b['max_mass_per_board_g']:.0f} g | {b['max_mass_midspan_g']:.0f} g |"
        assert line in text, line
    assert f"{band['station_mass_limit_g']:.0f} g" in text
    assert f"{band['preload']['min_launch_n']:.0f} to {band['preload']['max_launch_n']:.0f} N" in text
    cage = Cage.from_data(15.0)
    for torque, mat in ((1.0, "a4-80"), (1.0, "a2-70"), (1.22, "a2-70")):
        c = bolt_check(cage, preload_budget(cage, 89.6, 6, torque_nm=torque), rod_material=mat)
        assert f"{c.mos_rod_yield:+.2f}" in text


def test_legal_notice_where_export_or_licence_content_appears():
    assert "must be checked with the authority concerned" in (HW / "README.md").read_text(encoding="utf-8")
    assert "auprès de l'autorité concernée" in (HW / "README.fr.md").read_text(encoding="utf-8")
