"""Tests of the regulatory pack: data files, path validity, pack, route, timeline, debris, CLI."""

from __future__ import annotations

import re
from datetime import date
from pathlib import Path

import pytest
import yaml
from pydantic import BaseModel

from gencube.core import MissionProject
from gencube.regulatory import build_pack, check_debris, load_all, load_filings, load_pending, load_routes, load_timelines, recommend, write_pack
from gencube.regulatory import timeline as tl
from gencube.regulatory.cli import main
from gencube.regulatory.context import build_context, load_mission
from gencube.regulatory.i18n import LANGS, catalogue, notice
from gencube.regulatory.inputs import RegulatoryInputs, load_inputs
from gencube.regulatory.organisation import Organisation, find_organisation, load_organisation_file
from gencube.regulatory.pack import evaluate

REPO = Path(__file__).resolve().parents[2]
EX = REPO / "examples" / "regulatory"
ORG = EX / "organisation_example.yaml"
TODAY = date(2026, 12, 15)
EXPECTED = {"debris-assessment", "itu-filing", "ised-space-station", "ised-earth-station", "iaru-coordination", "rsssa-licence",
            "export-permit", "launch-licence-evidence", "space-object-registration"}
BANNED = ("crucial", "vital", "pivotal", "seamless", "leverage", "landscape", "foster", "underscore", "holistic", "nuanced", "myriad", "paramount", "genuinely", "truly")


def ctx3(**kw):
    return load_all(EX / "mission_3u_eo.yaml", ORG, EX / "inputs_3u_eo.yaml", today=TODAY, root=REPO, **kw)


def ctx1(**kw):
    return load_all(EX / "mission_1u_amateur.yaml", ORG, EX / "inputs_1u_amateur.yaml", today=TODAY, root=REPO, **kw)


def test_i18n_parity_and_style():
    en, fr = catalogue("en"), catalogue("fr")
    assert set(en) == set(fr)
    for key in en:
        assert sorted(re.findall(r"\{(\w+)\}", en[key])) == sorted(re.findall(r"\{(\w+)\}", fr[key])), key
    text = " ".join(en.values()).lower()
    for word in BANNED:
        assert not re.search(rf"\b{word}\b", text), word
    assert "not legal advice" in notice("en") and "avis juridique" in notice("fr")


def test_all_filings_load_with_both_languages():
    filings = load_filings(REPO)
    assert set(filings) == EXPECTED
    assert [f.order for f in filings.values()] == sorted(f.order for f in filings.values())
    total = 0
    for filing in filings.values():
        ids = [f"{g.id}.{f.id}" for g, f in filing.all_fields()]
        assert len(ids) == len(set(ids)), filing.id
        for text in (filing.title, filing.authority, filing.submission):
            assert set(text) == set(LANGS)
        for group, field in filing.all_fields():
            total += 1
            assert set(field.label) == set(LANGS) and all(field.label.values())
            src = filing.field_source(group, field)
            assert src["document"] and src["clause"] and src["confidence"]
    assert total > 250


def _has_path(model: type[BaseModel], steps: list[str]) -> bool:
    import typing

    if not steps:
        return True
    step = steps[0].removesuffix("[]")
    alias = {(f.alias or n): f for n, f in model.model_fields.items()}
    if step not in alias:
        return False
    stack, seen = [alias[step].annotation], []
    while stack:
        ann = stack.pop()
        args = typing.get_args(ann)
        if isinstance(ann, type) and issubclass(ann, BaseModel):
            seen.append(ann)
        stack.extend(args)
    if len(steps) == 1:
        return True
    if not seen:  # a plain mapping or a core Value: anything may follow one level down
        return len(steps) <= 3
    return any(_has_path(m, steps[1:]) for m in seen)


def test_every_field_path_exists_in_its_model():
    models = {"mission": MissionProject, "organisation": Organisation, "inputs": RegulatoryInputs}
    ctx = ctx3()
    bad = []
    for filing in load_filings(REPO).values():
        paths = [f.from_ for _, f in filing.all_fields() if f.from_]
        paths += [p for r in filing.rules for p in ([r.input] if r.input else []) + r.inputs + [x for x in (r.requires, r.condition, r.also_if_no_propulsion) if x]]
        for path in paths:
            root, _, rest = path.partition(".")
            if root == "computed":
                node, ok = ctx.computed, True
                for step in rest.split("."):
                    key = step.removesuffix("[]")
                    if not isinstance(node, dict) or key not in node:
                        ok = False
                        break
                    node = node[key]
                    if step.endswith("[]"):
                        node = next(iter(node.values()))
                if not ok:
                    bad.append(path)
            elif root in ("inputs",) and rest.startswith(("links[].", "filings.")):
                from gencube.regulatory.inputs import FilingState, LinkDetail

                leaf = rest.split(".")[-1]
                if leaf not in LinkDetail.model_fields and leaf not in FilingState.model_fields:
                    bad.append(path)
            elif root == "organisation" and rest.startswith("earth_stations[]."):
                from gencube.regulatory.organisation import EarthStation

                if not _has_path(EarthStation, rest.split(".")[1:]):
                    bad.append(path)
            elif not _has_path(models[root], rest.split(".")):
                bad.append(path)
    assert not bad, bad


def test_data_files_carry_dates_and_pending_marks():
    data = load_timelines(REPO)
    assert data["recorded"] and data["durations"]["ised_space_station"]["days"] == 126
    assert data["durations"]["rsssa_licence"]["days"] == 180 and data["durations"]["iaru_coordination"]["days"] is None
    for fee in data["fees"]:
        assert fee["confidence"] and set(fee["basis"]) == set(LANGS)
    assert {m["months_before_launch"] for m in data["launch_provider"]["milestones"]} >= {6, 2}
    pending = load_pending(REPO)["items"]
    assert {"bill-c-28", "space-act-consultation", "s-band-framework"} <= {p["id"] for p in pending}
    assert all(p["status"] == "pending" for p in pending)
    assert "not settled" in load_routes(REPO)["open_point"]["en"]


def test_organisation_profile_and_private_lookup(tmp_path):
    org = load_organisation_file(ORG)
    assert org.synthetic and org.id == "example-university"
    assert ".invalid" in org.contacts.regulatory.email
    with pytest.raises(Exception):
        Organisation.model_validate({"schema": "gencube.organisation/1", "id": "x", "legal_name": "X", "surprise": 1})
    (tmp_path / "organisations").mkdir()
    (tmp_path / "organisations" / "example-university.yaml").write_text(ORG.read_text(encoding="utf-8"), encoding="utf-8")
    assert find_organisation("example-university", private=tmp_path).legal_name == org.legal_name
    assert find_organisation("nobody", private=tmp_path) is None
    # the mission file holds a reference only
    assert yaml.safe_load((EX / "mission_3u_eo.yaml").read_text(encoding="utf-8"))["organisation"] == "example-university"


def test_pack_statuses_and_paths():
    ctx = ctx3()
    results = {r.definition.id: r for r in build_pack(ctx, root=REPO).results}
    ised = {f.key: f for f in results["ised-space-station"].fields}
    assert ised["general.applicant_name"].status == "filled" and ised["general.applicant_name"].value == "Example Northern University"
    freq = ised["general.frequencies"]
    assert freq.status == "missing" and freq.complete_at == ["mission.radio_plan[data-down].frequency_mhz"]
    assert freq.value["tc-up"] == 450.0
    assert ised["affidavit.affidavit"].status == "to_write"
    assert ised["canadian_control.third_party_letter"].status == "not_applicable"
    assert ised["collision.propulsion_statement"].status == "not_applicable"  # apogee 500 km
    assert ised["general.licence_category"].value == "developmental"
    assert ised["technical_plan.smallest_dimension"].value == 10.0
    assert results["iaru-coordination"].applies is False
    assert all(f.status == "not_applicable" for f in results["iaru-coordination"].fields)
    assert results["rsssa-licence"].applies is True
    itu = {f.key: f for f in results["itu-filing"].fields}
    assert itu["sdm.sdm_commitment"].status == "not_applicable"
    assert itu["emissions.emission_designator"].value["tm-down"] == "15K4F1D"
    assert itu["notice.notifying_administration"].value == "CAN"


def test_pack_without_organisation_lists_profile_paths():
    mission = load_mission(EX / "mission_3u_eo.yaml", REPO)
    ctx = build_context(mission, None, load_inputs(EX / "inputs_3u_eo.yaml"), today=TODAY, root=REPO)
    result = evaluate(ctx, load_filings(REPO)["ised-space-station"])
    name = next(f for f in result.fields if f.key == "general.applicant_name")
    assert name.status == "missing" and name.complete_at == ["organisation.legal_name"]


def test_sdm_variant_and_amateur_pack():
    sdm = {f.key: f for f in evaluate(ctx3(variant="res32_sdm"), load_filings(REPO)["itu-filing"]).fields}
    assert sdm["sdm.sdm_commitment"].status == "to_write" and sdm["sdm.sdm_satellite_count"].value == 1
    ctx = ctx1()
    results = {r.definition.id: r for r in build_pack(ctx, root=REPO).results}
    assert results["iaru-coordination"].applies is True and results["rsssa-licence"].applies is False
    iaru = {f.key: f for f in results["iaru-coordination"].fields}
    assert iaru["licensee.licensee_call_sign"].value == "VE0XXX"
    assert iaru["mission_spectrum.emission_designator"].value == {"up": "2K64F1D", "down": "15K4F1D"}
    assert iaru["telecommand.tc_frequencies"].value == {"up": 145.9}
    assert results["export-permit"].applies is True


def test_write_pack_files(tmp_path):
    pack = build_pack(ctx3(), root=REPO)
    files = write_pack(pack, tmp_path, root=REPO)
    assert len(files) == 9 + 3 + 2 * (9 + 4)
    for lang in LANGS:
        for path in (tmp_path / lang).glob("*.md"):
            assert notice(lang) in path.read_text(encoding="utf-8"), path
    values = yaml.safe_load((tmp_path / "values" / "03-ised-space-station.yaml").read_text(encoding="utf-8"))
    assert values["schema"] == "gencube.filing_values/1" and set(values["notice"]) == set(LANGS)
    assert sum(values["summary"].values()) == len(values["fields"])
    entry = values["fields"]["general.frequencies"]
    assert entry["status"] == "missing" and entry["complete_at"] and entry["source"]["clause"]
    fr = (tmp_path / "fr" / "03-ised-space-station.md").read_text(encoding="utf-8")
    assert "Demandeur (dénomination sociale)" in fr and "à rédiger" in fr
    index = (tmp_path / "en" / "index.md").read_text(encoding="utf-8")
    assert "invented people" in index and "Pending law" in index


def test_route_recommendations():
    rec = recommend(ctx3(), root=REPO)
    assert rec.recommended == "developmental" and rec.eligible["amateur"] is False
    assert "not settled" in rec.open_point["en"] and "IARU" not in " ".join(rec.filings).upper().replace("IARU-", "")
    assert any(r.key == "ttc_not_developmental" for r in rec.assessments["developmental"])
    rec1 = recommend(ctx1(), root=REPO)
    assert rec1.recommended == "amateur" and rec1.ised_category == "standard" and "iaru-coordination" in rec1.filings
    for lang in LANGS:
        assert notice(lang) in rec1.to_markdown(lang)
    # no purpose given: no recommendation, and the open point is still stated
    mission = load_mission(EX / "mission_3u_eo.yaml", REPO)
    bare = recommend(build_context(mission, None, None, today=TODAY, root=REPO), root=REPO)
    assert bare.recommended is None and bare.open_point["fr"]
    # a commercial mission in amateur bands is excluded from the amateur route
    inputs = load_inputs(EX / "inputs_1u_amateur.yaml")
    inputs.purpose.categories = ["commercial"]
    inputs.purpose.revenue = True
    com = recommend(build_context(load_mission(EX / "mission_1u_amateur.yaml", REPO), None, inputs, today=TODAY, root=REPO), root=REPO)
    assert com.recommended == "standard" and com.eligible["amateur"] is False and com.eligible["developmental"] is False


def test_timeline_dates_and_flags():
    assert tl.parse_date("2027-Q2") == date(2027, 4, 1) and tl.parse_date("2029-06") == date(2029, 6, 1) and tl.parse_date("soon") is None
    assert tl.add_months(date(2029, 6, 15), -2) == date(2029, 4, 15) and tl.add_months(date(2029, 3, 31), -1) == date(2029, 2, 28)
    line = tl.build(ctx3(), root=REPO)
    steps = {s.id: s for s in line.steps}
    assert line.can_be_met
    assert steps["launch-evidence"].needed_by == date(2029, 4, 15)
    assert steps["provider-l-6"].needed_by == date(2028, 12, 15)
    assert steps["rsssa"].start_by == date(2029, 4, 15) - tl.timedelta(days=180)
    assert steps["ised-space-station"].needed_by == steps["rsssa"].start_by
    assert steps["ised-space-station"].start_by == steps["rsssa"].start_by - tl.timedelta(days=126)
    assert steps["itu-api"].start_by == steps["ised-space-station"].start_by
    assert "iaru" not in steps
    late = tl.build(ctx1(), root=REPO)
    assert not late.can_be_met and "ised-space-station" in [s.id for s in late.late]
    assert late.steps and {s.id: s for s in late.steps}["iaru"].state == "unknown"
    assert "launch_date_coarse" in late.assumptions and "api_advisory_missed" in late.assumptions
    assert tl.build(ctx3(), launch_date="2027-01-15", root=REPO).can_be_met is False
    # a filing already submitted is not counted as late
    ctx = ctx1()
    for key in ("ised_space_station", "itu_api", "debris_assessment"):
        ctx.inputs["filings"][key] = {"status": "submitted"}
    assert tl.build(ctx, root=REPO).can_be_met


def test_timeline_without_date():
    mission = load_mission(REPO / "examples" / "mission_3u.yaml", REPO)
    assert tl.build(build_context(mission, None, None, today=TODAY, root=REPO), root=REPO) is None


def test_debris_rules():
    report = check_debris(ctx3(), root=REPO)
    by = {r.rule.id: r for r in report.results}
    assert by["D9"].state == "pass" and by["D9"].detail_key == "meets_exactly"
    assert by["D10"].state == "pass" and by["D11"].state == "pass" and by["D11"].detail_key == "below_encouraged"
    assert by["D15"].state == "not_applicable" and by["D6"].state == "pass" and by["D7"].state == "pass"
    assert by["D1"].state == "unknown" and "inputs.debris.objects_within_30km" in by["D1"].complete_at
    assert by["D8"].state == "unknown" and by["D8"].complete_at == ["inputs.debris.alternative_measures"]
    assert by["D4-D5"].complete_at == ["organisation.ssa.provider"]
    assert by["D18-D19"].detail_key == "conditions_apply"
    assert report.state == "unknown" and len(report.open_points) == 2
    bad = check_debris(ctx1(), root=REPO)
    assert bad.state == "fail" and {r.rule.id: r for r in bad.results}["D10"].state == "fail"
    assert {r.rule.id: r for r in bad.results}["D18-D19"].detail_key == "conditions_before"
    # above 600 km without propulsion fails D15; with propulsion it passes
    inputs = load_inputs(EX / "inputs_3u_eo.yaml")
    inputs.orbit.apogee_km = 650
    mission = load_mission(EX / "mission_3u_eo.yaml", REPO)
    high = {r.rule.id: r for r in check_debris(build_context(mission, None, inputs, today=TODAY, root=REPO), root=REPO).results}
    assert high["D15"].state == "fail"
    inputs.platform.propulsion = True
    high = {r.rule.id: r for r in check_debris(build_context(mission, None, inputs, today=TODAY, root=REPO), root=REPO).results}
    assert high["D15"].state == "pass"
    inputs.debris.collision_probability_large = 0.001
    edge = {r.rule.id: r for r in check_debris(build_context(mission, None, inputs, today=TODAY, root=REPO), root=REPO).results}
    assert edge["D6"].state == "fail"  # the limit is "below 0.001"


def test_cli(tmp_path, capsys):
    base = [str(EX / "mission_3u_eo.yaml"), "--org", str(ORG), "--inputs", str(EX / "inputs_3u_eo.yaml"), "--today", "2026-12-15", "--root", str(REPO)]
    assert main(["pack", *base, "-o", str(tmp_path / "pack")]) == 0
    assert (tmp_path / "pack" / "fr" / "index.md").is_file()
    assert main(["--lang", "fr", "route", *base]) == 0
    assert "Filière recommandée" in capsys.readouterr().out
    assert main(["timeline", *base, "--format", "yaml"]) == 0
    assert yaml.safe_load(capsys.readouterr().out.split("Wrote")[-1])["can_be_met"] is True
    amateur = [str(EX / "mission_1u_amateur.yaml"), "--org", str(ORG), "--inputs", str(EX / "inputs_1u_amateur.yaml"), "--today", "2026-12-15", "--root", str(REPO)]
    assert main(["timeline", *amateur]) == 1
    assert main(["debris", *amateur]) == 1
    capsys.readouterr()
    for cmd in ("filings", "fees", "pending"):
        assert main([cmd, "--root", str(REPO)]) == 0
        assert notice("en") in capsys.readouterr().out
    assert main(["organisation", "check", str(ORG)]) == 0
    assert main(["organisation", "template"]) == 0
    assert "gencube.organisation/1" in capsys.readouterr().out
    assert main(["route", str(tmp_path / "absent.yaml")]) == 2


def test_no_personal_or_real_data_in_examples():
    text = ORG.read_text(encoding="utf-8")
    emails = re.findall(r"[\w.]+@[\w.]+", text)
    assert emails and all(e.endswith(".invalid") for e in emails)
    assert "invented" in text.lower()
