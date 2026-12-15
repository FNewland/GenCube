"""Cross-package checks added after the independent review of 15 December 2026."""

import io
from contextlib import redirect_stdout

import yaml

from gencube.cli import main
from gencube.mech.mission import stack_names
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
EX = REPO / "examples" / "configurator"


def _run(argv):
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = main(argv)
    return code, buf.getvalue()


def test_size_tables_agree_on_rail_length():
    sizes = yaml.safe_load((REPO / "data/envelope/inputs/sizes.yaml").read_text(encoding="utf-8"))["sizes"]
    assert sizes["3U"]["box_mm"][2] == 340.5
    assert sizes["6U"]["box_mm"][2] == 366.0 and sizes["12U"]["box_mm"][2] == 366.0


def test_mech_checks_every_stack_of_a_mission():
    mission = str(EX / "ref-6u-gc-b.yaml")
    names = stack_names(mission, root=REPO)
    assert len(names) == 3
    _, text = _run(["mech", "check-stack", mission, "--root", str(REPO)])
    assert text.count("Stack check") == 3


def test_configurator_adapters_reach_the_hardware_builder(tmp_path):
    """A proposed adapter build names no connector the blank lacks, and a supply pin without a voltage is never a clean pass."""
    code, _ = _run(["--public-only", "configurator", "design", str(EX / "ref-1u-gc-a.yaml"), "-o", str(tmp_path), "--adapters"])
    assert code == 0
    builds = sorted((tmp_path / "adapters").glob("*.yaml"))
    assert builds
    for build in builds:
        _, text = _run(["hw", "build", "--public-only", str(build)])
        assert "J-P" not in text
    _, text = _run(["hw", "build", "--public-only", str(next(b for b in builds if "satnogs" in b.name))])
    assert "gives no voltage" in text and "incomplete" in text


# ---- owner rulings and review defects of 15 December 2026 ---------------------------------------------------------------

ENG = REPO / "examples" / "engineering"


def test_r1_board_pitch_has_one_source():
    from gencube.analysis import structure
    from gencube.core import Catalogue
    from gencube.mech.data import load, profile_pitch_mm
    from gencube.mech.stack import Cage

    cat = Catalogue(root=REPO, use_private=False)
    assert cat.profile("GC-A").board_pitch.value == 15.0 == cat.profile("GC-B").board_pitch.value
    assert structure.pitch_mm(REPO) == profile_pitch_mm() == Cage.from_data().pitch_mm == 15.0
    # the other packages read the profile; they do not restate the value
    assert "pitch_mm" not in yaml.safe_load((REPO / "data/envelope/inputs/structure.yaml").read_text(encoding="utf-8"))
    assert "pitch_mm" not in load("pitch_options")["proposal"]
    assert float(structure.span_m(4, REPO)) == 5 * 0.015
    span = next(a for a in yaml.safe_load((REPO / "data/envelope/structure.yaml").read_text(encoding="utf-8"))["assumptions"] if a["id"] == "span")
    assert span["value"] == 15.0


def test_r2_first_mode_target_has_one_source():
    from gencube.analysis import envelope, resolve, structure
    from gencube.mech.data import load, val

    target = val(load("loads")["targets"]["stack_lateral_first_mode_hz"])
    assert target == 150 == structure.stack_mode_target_hz(REPO)
    design = resolve(ENG / "3u" / "mission.yaml", ENG / "3u" / "engineering.yaml")
    checks = [c for c in envelope.check(design, REPO)["structure"].checks if c.key == "check.structure.stack_mode"]
    assert checks and all(c.limit == 150 for c in checks)


def test_r6_no_public_protocol_record_cites_a_gpl_source():
    from gencube.fsw.records import ProtocolStore

    public = ProtocolStore(root=REPO, use_private=False).public_ids()
    assert "pni.rm3100" not in public and {"st.lis3mdl", "ublox.ubx-nav-pvt"} <= set(public)
    for path in (REPO / "data" / "protocols").rglob("*.yaml"):
        assert "GPL" not in path.read_text(encoding="utf-8"), path.name
    assert "rm3100" not in (REPO / "examples/fsw/bindings_demo_3u.yaml").read_text(encoding="utf-8")


def test_d6_configurator_report_feeds_analysis_and_generate(tmp_path):
    from gencube.analysis import envelope, resolve

    for name in ("ref-1u-gc-a", "ref-3u-gc-a", "ref-6u-gc-b"):
        out = tmp_path / name
        engineering = EX / "engineering" / f"{name}.engineering.yaml"
        assert _run(["--public-only", "configurator", "design", str(EX / f"{name}.yaml"), "-o", str(out)])[0] == 0
        report = out / f"{name}.design.yaml"
        code, text = _run(["analysis", "check", str(report), "-e", str(engineering)])
        assert code in (0, 1) and "unknown schema" not in text and "Orbit and eclipse geometry: meets" in text
        assert _run(["generate", str(report), "-e", str(engineering), "-o", str(out / "documents"), "--languages", "en"])[0] == 0
        mass = (out / "documents" / "mass_budget.en.md").read_text(encoding="utf-8")
        assert "unknown" in mass and "In-stack adapters" in mass
        # the report beside the mission file gives the same design as the report alone
        alone = resolve(report, engineering)
        beside = resolve(EX / f"{name}.yaml", engineering, design_report=report)
        assert alone.to_dict() == beside.to_dict()
        plain = resolve(EX / f"{name}.yaml", engineering)
        doc = yaml.safe_load(report.read_text(encoding="utf-8"))
        adapters = doc["budgets"]["mass"]["adapters"]
        assert alone.part("adapters").quantity == adapters["count"] and plain.part("adapters") is None
        # a value the report holds as unknown stays unknown
        for row in doc["budgets"]["mass"]["parts"]:
            if row["mass_g"] is None:
                assert alone.part(row["designator"]).mass.value is None
        assert envelope.check(alone, REPO)["power"].worst in ("unknown", "ok", "low", "fail")


def test_d6_report_of_another_mission_is_refused(tmp_path):
    from gencube.analysis import resolve

    import pytest

    assert _run(["--public-only", "configurator", "design", str(EX / "ref-1u-gc-a.yaml"), "-o", str(tmp_path)])[0] == 0
    with pytest.raises(ValueError, match="design report is for mission"):
        resolve(EX / "ref-3u-gc-a.yaml", None, design_report=tmp_path / "ref-1u-gc-a.design.yaml")


def _debris(orbital=None, post=None, life=2.0, lifetime=None):
    from datetime import date

    from gencube.regulatory import check_debris
    from gencube.regulatory.context import build_context, load_mission
    from gencube.regulatory.inputs import load_inputs

    reg = REPO / "examples" / "regulatory"
    inputs = load_inputs(reg / "inputs_3u_eo.yaml")
    inputs.debris.orbital_lifetime_years, inputs.debris.post_mission_lifetime_years = orbital, post
    mission = load_mission(reg / "mission_3u_eo.yaml", REPO)
    if life is None:
        mission.orbit.lifetime_years = None
    else:
        mission.orbit.lifetime_years.value = life
    ctx = build_context(mission, None, inputs, today=date(2026, 12, 15), root=REPO, lifetime=lifetime)
    return {r.rule.id: r for r in check_debris(ctx, root=REPO).results}["D10"], ctx


def test_d11_debris_rule_uses_the_orbital_lifetime_less_the_operational_life():
    # the defect: 25 years in orbit, a 2-year mission, and a typed post-mission figure under the limit
    d10, _ = _debris(orbital=25, post=3)
    assert d10.state == "fail" and d10.value == 23 and d10.detail_key == "lifetime_inconsistent"
    d10, _ = _debris(orbital=25, post=None)
    assert d10.state == "fail" and d10.value == 23 and d10.detail_key == "lifetime_declared_orbital"
    assert "Declared, not computed" in d10.detail("en") and "Déclaré, non calculé" in d10.detail("fr")
    d10, _ = _debris(orbital=4.5, post=2.5)
    assert d10.state == "pass" and d10.value == 2.5 and d10.detail_key == "lifetime_declared_orbital"
    d10, _ = _debris(orbital=None, post=2.5)
    assert d10.state == "pass" and d10.detail_key == "lifetime_declared_post" and "Declared" in d10.detail("en")
    d10, _ = _debris(orbital=None, post=None)
    assert d10.state == "unknown" and d10.complete_at == ["inputs.debris.post_mission_lifetime_years"]
    d10, _ = _debris(orbital=25, post=None, life=None)
    assert d10.state == "unknown" and d10.complete_at == ["mission.orbit.lifetime_years"]


def test_d11_regulatory_takes_the_lifetime_the_analysis_computed():
    from gencube.regulatory.context import analysis_lifetime

    computed = {"available": True, "years": 9.0, "case": "low", "all": {"low": 9.0, "mean": 3.0, "high": 1.0}}
    d10, ctx = _debris(orbital=4.5, post=2.5, lifetime=computed)       # the typed 4.5 years no longer decides
    assert d10.state == "fail" and d10.value == 7.0 and d10.detail_key == "lifetime_inconsistent"
    d10, ctx = _debris(orbital=4.5, post=None, lifetime=computed)
    assert d10.state == "fail" and d10.detail_key == "lifetime_computed_orbital" and "Computed" in d10.detail("en")
    assert ctx.computed["debris"]["orbital_lifetime_years"] == 9.0 and ctx.computed["debris"]["orbital_basis"] == "computed"
    # the analysis gives a figure for a design whose masses are all known, and none while a mass is missing
    full = analysis_lifetime(ENG / "3u" / "mission.yaml", ENG / "3u" / "engineering.yaml", None, REPO)
    assert full["available"] and full["case"] == "low" and full["years"] == max(full["all"].values())
    partial = analysis_lifetime(EX / "ref-3u-gc-a.yaml", None, None, REPO)
    assert partial["available"] is False and partial["reason"] == "mass_unknown" and "obc" in partial["items"]


def test_d12_reference_1u_analyses_and_a_missing_local_time_is_unknown_not_outside_the_grid():
    from gencube.analysis import envelope, resolve
    from gencube.core import Catalogue

    cat = Catalogue(root=REPO, use_private=False)
    results = envelope.check(resolve(EX / "ref-1u-gc-a.yaml", None, cat), REPO)
    assert results["orbit"].inside and results["orbit"].worst == "ok" and results["orbit"].values["orbit_case"] == "sso-1030"
    mission = cat.load_file(EX / "ref-1u-gc-a.yaml")
    mission.orbit.ltan = None
    results = envelope.check(resolve(mission, None, cat), REPO)
    for key in ("orbit", "power", "thermal"):
        res = results[key]
        assert res.missing_input and res.worst == "unknown" and res.outside == [], key
        assert ("need.orbit_ltan", {}) in res.needed
    from gencube.analysis.i18n import t

    assert "orbit.ltan" in t("need.orbit_ltan", "en") and "orbit.ltan" in t("need.orbit_ltan", "fr")


def test_d13_english_documents_keep_english_item_names_for_a_french_mission(tmp_path):
    from gencube.generate import generate

    assert "language: fr" in (ENG / "3u" / "mission.yaml").read_text(encoding="utf-8")
    generate(ENG / "3u" / "mission.yaml", ENG / "3u" / "engineering.yaml", tmp_path, only=["mass_budget", "materials_list"], root=REPO)
    en, fr = (tmp_path / "mass_budget.en.md").read_text(encoding="utf-8"), (tmp_path / "mass_budget.fr.md").read_text(encoding="utf-8")
    assert "3U structure with rods and spacers" in en and "Structure 3U avec tiges" not in en
    assert "Structure 3U avec tiges et entretoises" in fr and "3U structure with rods" not in fr
    assert "Harness and fasteners" in (tmp_path / "materials_list.en.md").read_text(encoding="utf-8")


def test_d14_eclipse_energy_uses_contingency_and_the_heater():
    from gencube.analysis import envelope, power, resolve
    from gencube.analysis.common import inputs

    design = resolve(ENG / "3u" / "mission.yaml", ENG / "3u" / "engineering.yaml")
    results = envelope.check(design, REPO)
    values = results["power"].values
    heater = sum(results["thermal"].values["heater_w"].values())
    table = inputs("margin_policy", REPO)["contingency_by_confidence"]
    mode = design.eclipse_mode
    basic, _ = design.mode_power(mode)
    cont, _ = design.mode_power_with_contingency(mode, table)
    assert heater > 4 and cont > basic
    assert values["eclipse_load_basic_w"] == basic and values["eclipse_heater_w"] == heater
    assert values["eclipse_load_w"] == cont + heater
    orbit_values = results["orbit"].values
    eff = inputs("power", REPO)["battery"]["discharge_efficiency"]
    eff = eff["value"] if isinstance(eff, dict) else eff
    assert values["eclipse_energy_wh"] == pytest_approx((cont + heater) * orbit_values["eclipse_max_min"] / 60 / eff)
    # with a class T3 battery and no heater figure the eclipse energy is a lower bound: unknown, never "meets"
    alone = power.lookup(design, REPO)
    energy = next(c for c in alone.checks if c.key == "check.power.eclipse_energy")
    dod = next(c for c in alone.checks if c.key == "check.power.dod")
    assert energy.status == "unknown" and dod.status == "unknown" and alone.values["eclipse_heater_missing"]
    assert ("need.power_heater", {"items": ", ".join(alone.values["eclipse_heater_missing"])}) in alone.needed
    # the generation margin also uses the load with contingency, as the generated power budget does
    gen = next(c for c in results["power"].checks if c.key == "check.power.generation")
    assert gen.limit == design.orbit_average_power_with_contingency(table) > design.orbit_average_power()[0]


def pytest_approx(value):
    import pytest

    return pytest.approx(value, rel=2e-3)


def test_d15_grms_has_one_source_and_one_rounding_rule():
    from gencube.analysis import providers
    from gencube.generate.campaign import qualification_coverage
    from gencube.analysis import resolve
    from gencube.mech import envelope as mech_envelope
    from gencube.mech.data import load
    from gencube.mech.loads import spectrum

    env = providers.load("platform-envelope", REPO)["environments"]["random"]
    composite = load("loads")["random"]["qualification_composite"]
    assert "breakpoints_hz_g2hz" not in composite and "grms_stated" not in composite      # read from the provider file
    assert [list(p) for p in spectrum("qualification_composite").points] == [[float(f), float(a)] for f, a in env["psd_g2_hz"]]
    assert spectrum("qualification_composite").grms() == pytest_approx(providers.psd_grms(env["psd_g2_hz"]))
    shown = providers.grms_shown(env["psd_g2_hz"])
    assert shown == 14.5 == env["grms_stated"] == mech_envelope.envelope()["loads"]["grms"]
    design = resolve(ENG / "3u" / "mission.yaml", ENG / "3u" / "engineering.yaml")
    assert qualification_coverage(design, REPO)["envelope_grms"] == 14.5
    for path in ("docs/hardware/mechanical/ENVELOPE_TABLE.md", "docs/hardware/mechanical/STRUCTURAL_MODEL.md", "examples/engineering/3u/out/test_campaign.en.md"):
        text = (REPO / path).read_text(encoding="utf-8")
        assert "14.5 g rms" in text and "14.55" not in text, path


def test_lifetime_with_a_mass_missing_is_unknown_not_met():
    from gencube.analysis import envelope, resolve

    design = resolve(ENG / "3u" / "mission.yaml", ENG / "3u" / "engineering.yaml")
    full = next(c for c in envelope.check(design, REPO)["lifetime"].checks if c.key == "check.lifetime.disposal")
    assert full.status in ("ok", "low", "fail")
    design.part("obc").mass.value = None
    partial = next(c for c in envelope.check(design, REPO)["lifetime"].checks if c.key == "check.lifetime.disposal")
    assert partial.status in ("unknown", "fail") and partial.note_key == "note.lifetime.disposal_partial" and "obc" in partial.params["items"]


def test_harness_plan_of_the_design_report_reaches_the_documents(tmp_path):
    """The configurator and the generators state one harness list for one mission: planned harnesses are not dropped."""
    name = "ref-3u-gc-a"
    assert _run(["--public-only", "configurator", "design", str(EX / f"{name}.yaml"), "-o", str(tmp_path)])[0] == 0
    report = tmp_path / f"{name}.design.yaml"
    planned = {h["id"] for h in yaml.safe_load(report.read_text(encoding="utf-8"))["harness"]}
    assert {"W1", "W2", "W-sun-port1", "W-antenna-rf", "W-inhibits"} <= planned
    docs = tmp_path / "documents"
    assert _run(["generate", str(report), "-e", str(EX / "engineering" / f"{name}.engineering.yaml"), "-o", str(docs)])[0] == 0
    listed = {h["id"]: h for h in yaml.safe_load((docs / "harness_list.yaml").read_text(encoding="utf-8"))["data"]["harness"]}
    assert set(listed) == planned
    assert listed["W-antenna-rf"]["from"] == "radio" and listed["W-antenna-rf"]["port_class"] is None
    assert listed["W-sun-port1"]["port_class"] == "P5" and listed["W1"]["note"] == "CAN and power to the camera"   # the mission's own entry is kept as written
    en, fr = (docs / "harness_list.en.md").read_text(encoding="utf-8"), (docs / "harness_list.fr.md").read_text(encoding="utf-8")
    assert "## Coaxial cables" in en and "## Câbles coaxiaux" in fr and "{'en'" not in en + fr
    # the inhibit harness the configurator plans is the one the battery and inhibit description shows; the coaxial cable is not an inhibit line
    battery = (docs / "battery_inhibit_description.en.md").read_text(encoding="utf-8")
    assert "| W-inhibits | switches | eps |" in battery and "W-antenna-rf" not in battery and "lists no harness for the switch" not in battery
    # without a design report nothing is added to what the mission file lists
    from gencube.analysis import resolve

    assert [h["id"] for h in resolve(EX / f"{name}.yaml", None).harness] == ["W1", "W2"]
