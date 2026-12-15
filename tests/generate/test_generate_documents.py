"""The generators: budgets, ICD and harness list, test campaign, launch package, in English and French."""

import datetime as dt
import io
import re
from pathlib import Path

import numpy as np
import pytest
import yaml

from gencube.analysis import envelope, providers, resolve
from gencube.analysis.common import MU_KM3_S2, RE_KM
from gencube.analysis.design import load_engineering
from gencube.analysis.i18n import LANGS
from gencube.generate import DOCUMENTS, build_all, generate
from gencube.generate import budgets, campaign, launch_package
from gencube.generate.cli import main
from gencube.generate.render import render_markdown, render_yaml, t

REPO = Path(__file__).resolve().parents[2]
EX = REPO / "examples" / "engineering"
BANNED = ["crucial", "vital", "pivotal", "seamless", "leverage", "landscape", "foster", "underscore", "holistic", "nuanced", "myriad",
          "paramount", "genuinely", "truly"]


def design(size):
    eng = load_engineering(EX / size / "engineering.yaml")
    return resolve(EX / size / "mission.yaml", eng), eng


@pytest.fixture(scope="module")
def docs():
    out = {}
    for size in ("1u", "3u", "6u"):
        d, eng = design(size)
        out[size] = build_all(d, eng, root=REPO)
    return out


def test_every_document_renders_in_both_languages(docs):
    for size, built in docs.items():
        assert list(built) == DOCUMENTS
        for doc in built.values():
            en, fr = render_markdown(doc, "en"), render_markdown(doc, "fr")
            assert "qualification unit has been built and tested" in en
            assert "unité de qualification a été construite et essayée" in fr
            assert "{" not in en and "{" not in fr, (size, doc.id)           # no unfilled parameter, no raw dictionary
            assert en != fr
            data = yaml.safe_load(render_yaml(doc))
            assert data["schema"] == "gencube.generated/1" and data["document"] == doc.id and data["status"] == "analysis"
            if doc.legal:
                assert "Check it with the authority concerned" in en and "auprès de l'autorité concernée" in fr and "legal_notice" in data
    for doc_id in ("launch_package", "link_budget", "hazard_summary", "envelope_check"):
        assert docs["1u"][doc_id].legal


def test_mass_budget_arithmetic_and_margin(docs):
    d, _ = design("3u")
    m = budgets.mass_totals(d, REPO)
    assert m["basic_g"] == pytest.approx(sum(p.mass.value * p.quantity for p in d.parts))
    pol = budgets.policy(REPO)["contingency_by_confidence"]
    assert m["with_contingency_g"] == pytest.approx(sum(p.mass.value * p.quantity * (1 + pol[p.mass.confidence]) for p in d.parts))
    assert m["limit_kg"] == 6.0 and m["limit_confidence"] == "extracted"          # SpaceX has no CubeSat table: CDS typical maximum
    assert m["system_margin"] == pytest.approx(1 - m["with_contingency_g"] / 6000.0)
    assert budgets.mass_totals(design("1u")[0], REPO)["limit_kg"] == 2.5          # Exolaunch Nova
    # an unknown mass leaves the budget incomplete
    d.part("obc").mass.value = None
    m = budgets.mass_totals(d, REPO)
    assert m["status"] == "unknown" and m["unknown"] == ["obc"]


def test_power_and_energy_budget(docs):
    d, _ = design("6u")
    pt = budgets.power_totals(d, REPO)
    duties = d.duties()
    assert pt["orbit_average_w"] == pytest.approx(sum(duties[m] * pt["modes"][m]["basic_w"] for m in duties))
    assert pt["orbit_average_with_contingency_w"] > pt["orbit_average_w"]
    data = docs["6u"]["power_budget"].data
    assert data["margin"] == pytest.approx(data["generation"]["gen_min_w"] / pt["orbit_average_with_contingency_w"] - 1)
    e = docs["6u"]["energy_budget"].data
    assert e["eclipse_energy_wh"] == pytest.approx(e["eclipse_load_w"] * e["eclipse_max_min"] / 60 / 0.9)
    assert e["depth_of_discharge"] == pytest.approx(e["eclipse_energy_wh"] / 77.0) and e["heater_w"]


def test_link_budget_agrees_with_the_envelope_lookup(docs):
    for size in ("1u", "3u"):
        d, _ = design(size)
        looked = {(x["id"], x["direction"]): x["margin_db"] for x in envelope.check(d, REPO)["link"].values["links"]}
        for entry in docs[size]["link_budget"].data["links"]:
            assert entry["margin_db"] == pytest.approx(looked[(entry["id"], entry["direction"])], abs=0.05)
            assert entry["margin_by_elevation_db"]["90.0"] > entry["margin_by_elevation_db"]["5.0"]
    x_band = [x for x in docs["6u"]["link_budget"].data["links"] if x["band"] == "X"]
    assert x_band and x_band[0]["status"] == "needs_analysis"


def test_contact_time_limiting_case_station_at_the_pole():
    """A polar orbit passes over the pole every revolution: contact per day follows from the central angle."""
    h, el = 500.0, 10.0
    r = RE_KM + h
    gamma = np.arccos(RE_KM * np.cos(np.radians(el)) / r) - np.radians(el)
    n = np.sqrt(MU_KM3_S2 / r**3)
    expected = 2 * gamma / n * (86400 * n / (2 * np.pi))
    assert budgets.contact_time_s_per_day(h, 90.0, 90.0, el) == pytest.approx(expected, rel=0.02)
    assert budgets.contact_time_s_per_day(h, 0.0, 80.0, el) == 0.0     # equatorial orbit never seen from 80 degrees north


def test_data_budget(docs):
    data = docs["3u"]["data_budget"].data
    assert data["capacity_mbit_per_day"] == pytest.approx(data["data_rate_bps"] * data["contact_s_per_day"] * 0.8 / 1e6)
    assert data["margin"] == pytest.approx(data["capacity_mbit_per_day"] / data["generated_mbit_per_day"] - 1)


def test_icd_and_harness(docs):
    icd = docs["3u"]["electrical_icd"].data
    pins = {p["pin"]: p["function"] for p in icd["backbone_pins"]}
    assert pins["H1-41"] == "I2C_A_SDA" and pins["H2-45"] == "VBAT" and pins["H1-1"] == "CAN_A_L"      # owner ruling, read from the profile
    assert icd["incomplete"] and any(u["designator"] == "eps" for u in icd["uploads_needed"])
    harness = {h["id"]: h for h in docs["3u"]["harness_list"].data["harness"]}
    assert harness["W1"]["port_class"] == "P3" and "CAN_A_H" in harness["W1"]["signals"]
    assert harness["W3"]["port_class"] is None and all(h["ends_resolved"] for h in harness.values())
    assert "Signals carried between stacks" in render_markdown(docs["6u"]["electrical_icd"], "en")
    assert "Les lignes d'inhibition passent uniquement par harnais" in render_markdown(docs["3u"]["harness_list"], "fr")


def test_campaign_levels_come_from_the_provider_tables(docs):
    spx = providers.load("spacex-rpug", REPO)
    data = docs["3u"]["test_campaign"].data
    acc = data["acceptance_random"]
    assert acc["basis"] == "provider" and acc["psd_g2_hz"] == [[float(f), float(a)] for f, a in spx["environments"]["random"]["psd_g2_hz"]]
    assert acc["grms"] == pytest.approx(5.57, abs=0.02) and acc["duration_s_per_axis"] == 60 and acc["confidence"] == "extracted"
    assert data["qualification_coverage"]["covered"] is True
    assert data["qualification_coverage"]["provider_grms"] == pytest.approx(5.57 * 10 ** (3 / 20), abs=0.05)
    scopes = {x["id"]: x["scope"] for x in data["tests"]}
    assert scopes["qual_random"] == "platform_qualification" and scopes["fu_random"] == "flight_unit"
    assert {"fu_inhibits", "fu_mass_rail", "fu_fit_check", "fu_bakeout", "fu_functional_final"} <= set(scopes)
    assert all(x["source"] and x["confidence"] for x in data["tests"])
    # Exolaunch flows the SpaceX levels down; no provider falls back on the stated default
    one = docs["1u"]["test_campaign"].data["acceptance_random"]
    assert one["flowed_down"] and one["levels_id"] == "spacex-rpug"
    six = docs["6u"]["test_campaign"].data
    assert six["provider"] is None and six["acceptance_random"]["basis"] == "default" and six["qualification_coverage"]["covered"] is None
    text = render_markdown(docs["6u"]["test_campaign"], "en")
    assert "No launch provider is chosen" in text and "minimum workmanship spectrum" in text
    d, _ = design("3u")
    d.launch["provider"] = "rocketlab"
    assert campaign.acceptance_random(d, REPO)["basis"] == "provider_without_numbers"
    d.launch["provider"] = "arianespace"
    assert campaign.acceptance_random(d, REPO)["mismatch"]          # the flagged spectrum is reported, not hidden


def test_launch_package_dates_and_classes(docs):
    assert launch_package.parse_launch_date("2028-06-15") == (dt.date(2028, 6, 15), "day")
    assert launch_package.parse_launch_date("2028-Q3") == (dt.date(2028, 7, 1), "quarter")
    assert launch_package.parse_launch_date("soon") == (None, "none")
    assert launch_package.months_before(dt.date(2028, 3, 31), 1) == dt.date(2028, 2, 29)
    assert launch_package.months_before(dt.date(2028, 1, 15), 3.5) == dt.date(2027, 9, 30)
    items = {i["id"]: i for i in docs["1u"]["launch_package"].data["deliverables"]}
    assert items["range_safety"]["due_months"] == 6 and items["range_safety"]["due_date"] == "2027-12-15" and items["range_safety"]["due_from_provider"]
    assert items["materials_list"]["class"] == "generic" and items["mass_properties_measured"]["class"] == "mission"
    assert items["mass_properties_predicted"]["template"] == "mass_properties_sheet" and items["cad_model"]["due_date"] is None
    assert "safety_data_package" not in items and "remote_sensing_licence" not in items       # ISS only; no imager on the 1U
    assert "remote_sensing_licence" in {i["id"] for i in docs["3u"]["launch_package"].data["deliverables"]}
    assert all(i["due_date"] is None for i in docs["6u"]["launch_package"].data["deliverables"])
    for i in items.values():
        for lang in LANGS:
            assert t(f"deliverable.{i['id']}.name", lang)


def test_generic_templates_are_filled_from_the_design(docs):
    mp = docs["3u"]["mass_properties_sheet"].data
    assert mp["predicted_mass_kg"] == pytest.approx(docs["3u"]["mass_budget"].data["with_contingency_g"] / 1000)
    assert mp["cog_limit_cm"] == [2.0, 2.0, 7.0] and mp["cog_predicted_cm"] is None and mp["tolerance_initial"] == 0.15
    mat = docs["3u"]["materials_list"].data
    assert mat["limits"]["tml_max_percent"] == 1.0 and mat["limits"]["cvcm_max_percent"] == 0.1
    assert {i["scope"] for i in mat["items"]} == {"platform", "payload_annex"} and all(i["tml_percent"] is None for i in mat["items"])
    bat = docs["3u"]["battery_inhibit_description"].data
    assert bat["battery_class"] == "2S" and bat["bus_voltage_v"] == [6.0, 8.4] and bat["capacity_wh"] == 28.8 and bat["within_80_wh"]
    assert bat["inhibit_lines"] and "2.3.7" in bat["cds_clauses"]
    assert docs["6u"]["battery_inhibit_description"].data["battery_class"] is None           # GC-B: undecided
    haz = {h["id"]: h for h in docs["3u"]["hazard_summary"].data["hazards"]}
    assert haz["battery"]["applies"] and not haz["pressure"]["applies"] and haz["deployables"]["status"] == "open"


def test_cli_writes_markdown_and_yaml(tmp_path):
    out = io.StringIO()
    code = main(["--root", str(REPO), str(EX / "1u" / "mission.yaml"), "-e", str(EX / "1u" / "engineering.yaml"), "-o", str(tmp_path), "--doc", "mass_budget"], out)
    assert code == 0
    assert sorted(p.name for p in tmp_path.iterdir()) == ["mass_budget.en.md", "mass_budget.fr.md", "mass_budget.yaml"]
    paths = generate(EX / "3u" / "mission.yaml", EX / "3u" / "engineering.yaml", tmp_path / "all", root=REPO)
    assert len(paths) == 3 * len(DOCUMENTS)


def test_committed_example_outputs_are_current(tmp_path):
    for size in ("1u", "3u", "6u"):
        generate(EX / size / "mission.yaml", EX / size / "engineering.yaml", tmp_path / size, root=REPO)
        for path in (tmp_path / size).iterdir():
            assert path.read_text(encoding="utf-8") == (EX / size / "out" / path.name).read_text(encoding="utf-8"), f"{size}/{path.name}: regenerate the examples"


def test_catalogue_parity_keys_and_style():
    en, fr = t.catalogue("en"), t.catalogue("fr")
    assert set(en) == set(fr)
    for key in en:
        assert set(re.findall(r"\{(\w+)\}", en[key])) == set(re.findall(r"\{(\w+)\}", fr[key])), key
    src = "\n".join(p.read_text(encoding="utf-8") for p in (REPO / "src" / "gencube" / "generate").glob("*.py"))
    for key in set(re.findall(r'T\("([a-z0-9_.]+)"', src)) | set(re.findall(r'doc\.[ph]\("([a-z0-9_.]+)"', src)) | set(re.findall(r'"(col\.[a-z_]+)"', src)):
        if not key.endswith("."):
            assert key in en, key
    for text in list(en.values()) + list(fr.values()):
        low = text.lower()
        for word in BANNED:
            assert not re.search(rf"\b{word}\b", low), (word, text)
