"""Grid runners, table files, mission lookups, command line and the message catalogues."""

import io
import re
import time
from pathlib import Path

import pytest
import yaml

from gencube.analysis import envelope, resolve
from gencube.analysis.cli import main
from gencube.analysis.common import ENVELOPE_SCHEMA, read_yaml
from gencube.analysis.design import ResolvedDesign
from gencube.analysis.i18n import LANGS, number, t

REPO = Path(__file__).resolve().parents[2]
EX = REPO / "examples" / "engineering"


def design(size):
    return resolve(EX / size / "mission.yaml", EX / size / "engineering.yaml")


def test_grids_run_fast_and_match_the_committed_tables(tmp_path):
    for analysis_id, path, seconds in envelope.run(root=REPO, out_dir=tmp_path):
        assert seconds < 60, analysis_id
        assert read_yaml(path) == read_yaml(REPO / "data" / "envelope" / f"{analysis_id}.yaml"), f"{analysis_id}: run python -m gencube.analysis run"


def test_table_files_carry_axes_assumptions_and_status():
    for analysis_id in envelope.ANALYSES:
        doc = read_yaml(REPO / "data" / "envelope" / f"{analysis_id}.yaml")
        assert doc["schema"] == ENVELOPE_SCHEMA and doc["status"] == "analysis"
        assert "qualification unit" in doc["status_note"]["en"] and "unité de qualification" in doc["status_note"]["fr"]
        assert doc["axes"] and doc["tables"] and doc["second_check"]["en"]
        for a in doc["assumptions"]:
            assert a["confidence"] in ("confirmed", "extracted", "second_hand", "derived", "assumed"), (analysis_id, a["id"])
            assert a["text"]["en"] and a["text"]["fr"]
        names = {a["name"] for a in doc["axes"]}
        for table in doc["tables"].values():
            assert set(table["axes"]) <= names and table["description"]["fr"]


def test_input_files_have_schema_and_provenance():
    for path in (REPO / "data" / "envelope" / "inputs").glob("*.yaml"):
        doc = read_yaml(path)
        assert doc["schema"] == "gencube.envelope_input/1" and doc["provenance"]["confidence"], path.name


@pytest.mark.parametrize("size", ["1u", "3u", "6u"])
def test_examples_resolve_and_check(size):
    d = design(size)
    results = envelope.check(d, REPO)
    assert set(results) == set(envelope.ANALYSES)
    assert results["orbit"].inside and results["power"].values["gen_min_w"] > 0
    for res in results.values():
        for c in res.checks:
            for lang in LANGS:
                assert t(c.key, lang, **c.params)
                if c.note_key:
                    assert t(c.note_key, lang, **c.params)
        for key, params in res.needed:
            for lang in LANGS:
                assert t(key, lang, **params)
    # the rule text caveat is always raised
    assert ("need.lifetime_rule_text", {}) in results["lifetime"].needed
    again = ResolvedDesign.from_dict(yaml.safe_load(yaml.safe_dump(d.to_dict())))
    assert again.to_dict() == d.to_dict()


def test_outside_the_grid_names_the_analysis_needed():
    d = design("3u")
    d.orbit["altitude_km"] = 800.0
    results = envelope.check(d, REPO)
    assert not results["orbit"].inside and results["orbit"].worst == "needs_analysis"
    assert results["orbit"].needed[0][0] == "need.orbit_altitude_outside"
    assert not results["lifetime"].inside
    assert any(c.key == "check.lifetime.propulsion" and c.status == "fail" for c in results["lifetime"].checks)   # above 600 km, no propulsion
    d = design("3u")
    d.orbit.update(type="leo_inclined", inclination_deg=20.0)
    assert envelope.check(d, REPO)["power"].needed[0][0] == "need.orbit_inclined"
    d = design("6u")
    link_res = envelope.check(d, REPO)["link"]
    assert any(k == "need.link_outside" and p["band"] == "X" for k, p in link_res.needed)
    d = design("1u")
    d.panel_layout = "deployable"                    # not defined for a 1U
    assert not envelope.check(d, REPO)["power"].inside


def test_unknown_values_stay_unknown():
    d = resolve(REPO / "examples" / "mission_3u.yaml")           # no engineering file: catalogue headline data only
    results = envelope.check(d, REPO)
    assert results["power"].worst in ("unknown", "needs_analysis")
    assert any(c.status == "unknown" for c in results["thermal"].checks)
    assert any(k == "need.structure_mass" for k, _ in results["structure"].needed)
    assert all(p.mass.confidence == "unknown" for p in d.parts if p.mass.value is None)


def test_thermal_class_t4_and_capacity():
    d = design("3u")
    d.part("payload").thermal_class = "T4"
    d.part("obc").power_w = {m: type(q)(3.0, "W", "assumed") for m, q in d.part("obc").power_w.items()}
    res = envelope.check(d, REPO)["thermal"]
    assert any(k == "need.thermal_t4" for k, _ in res.needed)
    assert any(k == "need.thermal_capacity" and p["part"] == "obc" for k, p in res.needed)


def test_engineering_file_is_checked(tmp_path):
    bad = tmp_path / "e.yaml"
    bad.write_text("schema: gencube.engineering/1\nmission: eng-example-1u\nwrong_key: 1\n", encoding="utf-8")
    with pytest.raises(ValueError):
        resolve(EX / "1u" / "mission.yaml", bad)
    bad.write_text("schema: gencube.engineering/1\nmission: eng-example-1u\nparts: {nobody: {mass: 1}}\n", encoding="utf-8")
    with pytest.raises(ValueError):
        resolve(EX / "1u" / "mission.yaml", bad)


def test_cli_check_and_list():
    for lang in LANGS:
        out = io.StringIO()
        code = main(["--lang", lang, "--root", str(REPO), "check", str(EX / "1u" / "mission.yaml"), "-e", str(EX / "1u" / "engineering.yaml")], out)
        assert code in (0, 1)
        assert ("qualification unit" if lang == "en" else "unité de qualification") in out.getvalue()
    out = io.StringIO()
    assert main(["--root", str(REPO), "list"], out) == 0 and "thermal" in out.getvalue()
    out = io.StringIO()
    main(["--root", str(REPO), "check", str(EX / "3u" / "mission.yaml"), "-e", str(EX / "3u" / "engineering.yaml"), "--yaml"], out)
    assert set(yaml.safe_load(out.getvalue())) == set(envelope.ANALYSES)


def test_catalogue_parity_and_keys_used_exist():
    en, fr = t.catalogue("en"), t.catalogue("fr")
    assert set(en) == set(fr)
    for key in en:
        assert set(re.findall(r"\{(\w+)\}", en[key])) == set(re.findall(r"\{(\w+)\}", fr[key])), key
    src = "\n".join(p.read_text(encoding="utf-8") for p in (REPO / "src" / "gencube" / "analysis").glob("*.py"))
    for key in set(re.findall(r'"((?:need|check|note|status|cli|title|model|second_check)\.[a-z0-9_.]+)"', src)):
        if not key.endswith("."):
            assert key in en, key
    assert number(1234.5, 1, "fr") == "1 234,5" and number(1234.5, 1, "en") == "1 234.5"


def test_decay_curve_reads_the_lifetime_table():
    """decay_curve gives the same decay times as the lifetime lookup, at every altitude of the grid."""
    from pathlib import Path

    from gencube.analysis import envelope, lifetime, resolve
    from gencube.analysis.common import Envelope

    ex = Path(__file__).resolve().parents[2] / "examples" / "worked" / "3u-teaching"
    design = resolve(ex / "out" / "design" / "worked-3u-teaching.design.yaml", ex / "engineering.yaml")
    mass, unknown = envelope.predicted_mass_kg(design)
    assert not unknown
    curve = lifetime.decay_curve(design, None, mass)
    looked_up = lifetime.lookup(design, None, mass_kg=mass).values["lifetime_years"]
    at_design = next(p for p in curve["points"] if p["altitude_km"] == curve["altitude_km"])
    assert {k: at_design[k] for k in ("low", "mean", "high")} == looked_up
    assert curve["limit_years"] == 5 and curve["planned_years"] == 0.5
    assert [p["altitude_km"] for p in curve["points"]] == [float(v) for v in Envelope.load("lifetime").axes["altitude_km"].values]
    assert all(p["grid"] for p in curve["points"])
    # an altitude between two grid points is interpolated and marked; one outside the grid is left out
    extra = lifetime.decay_curve(design, None, mass, altitudes_km=[460, 99999])
    assert [(p["altitude_km"], p["grid"]) for p in extra["points"]] == [(460.0, False)]
    # no mass, no curve: an unknown is never drawn
    for part in design.parts:
        part.mass.value = None
    assert lifetime.decay_curve(design, None, None) is None
