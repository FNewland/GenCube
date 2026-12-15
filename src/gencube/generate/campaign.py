"""Acceptance test campaign for the chosen launch provider, on the fleet qualification route.

One qualification unit is built and tested to the platform envelope and never flies; every flight unit
takes acceptance tests at the levels of its own launch. Each test states which of the two it belongs to.
Levels come from data/providers with their sources and confidence; none is set here.
"""

from __future__ import annotations

from gencube.analysis import providers
from gencube.analysis.common import inputs
from gencube.analysis.design import ResolvedDesign

from .render import Doc, Join, Loc, Num, Sig, T, conf


def _source(doc: dict) -> str:
    src = doc["provenance"]["source"]
    return f"{src['title']}, {src.get('rev', '')}".strip(", ")


def acceptance_random(design: ResolvedDesign, root=None) -> dict:
    """Random vibration acceptance level of the mission's provider, with the workmanship floor beside it."""
    std = providers.load("standards", root)["standards"]
    work = std["gevs"]["random_workmanship"]
    out = {"provider": None, "provider_id": None, "psd_g2_hz": None, "grms": None, "duration_s_per_axis": 60, "source": None, "confidence": None,
           "workmanship": {"psd_g2_hz": work["psd_g2_hz"], "grms": providers.psd_grms(work["psd_g2_hz"]), "source": f"{std['gevs']['source']['title']}, {work['reference']}",
                           "confidence": "extracted"},
           "basis": "default"}
    prov = providers.find(design.launch.get("provider"), root)
    if prov is None:
        return out
    out["provider"] = prov["name"]
    out["provider_id"] = prov["id"]
    lev = providers.levels_provider(prov, root)
    random = (lev.get("environments") or {}).get("random")
    if not random or "psd_g2_hz" not in random:
        out["basis"] = "provider_without_numbers"
        return out
    test = ((lev.get("verification") or {}).get("tests") or {}).get("random", {}).get("acceptance", {})
    psd = providers.psd_scaled(random["psd_g2_hz"], test.get("margin_db", 0.0), test.get("psd_factor", 1.0))
    out.update(psd_g2_hz=psd, grms=providers.psd_grms(psd), duration_s_per_axis=test.get("duration_s_per_axis", 60), source=f"{_source(lev)}, {random.get('reference', '')}",
               confidence=lev["provenance"]["confidence"], basis="provider", flowed_down=lev["id"] != prov["id"], levels_id=lev["id"],
               mismatch=bool(random.get("grms_mismatch")), mismatch_note=random.get("grms_note"))
    both = providers.psd_envelope(psd, work["psd_g2_hz"])
    out["with_workmanship_floor"] = {"psd_g2_hz": both, "grms": providers.psd_grms(both)}
    return out


def qualification_coverage(design: ResolvedDesign, root=None) -> dict:
    """Whether the platform envelope spectrum covers the provider's qualification spectrum at every breakpoint."""
    env = providers.load("platform-envelope", root)["environments"]["random"]
    prov = providers.find(design.launch.get("provider"), root)
    out = {"envelope_grms": providers.grms_shown(env["psd_g2_hz"]), "provider_grms": None, "covered": None, "uncovered_hz": []}
    if prov is None:
        return out
    lev = providers.levels_provider(prov, root)
    random = (lev.get("environments") or {}).get("random")
    test = ((lev.get("verification") or {}).get("tests") or {}).get("random", {}).get("qualification")
    if not random or "psd_g2_hz" not in random or not test:
        return out
    qual = providers.psd_scaled(random["psd_g2_hz"], test.get("margin_db", 0.0), test.get("psd_factor", 1.0))
    out["provider_grms"] = providers.grms_shown(qual)
    out["provider_duration_s_per_axis"] = test.get("duration_s_per_axis")
    bad = [f for f, a in qual if float(providers.psd_at(env["psd_g2_hz"], f)) < a * 0.999]
    out["covered"] = not bad
    out["uncovered_hz"] = bad
    return out


def _psd_text(psd, unit: str = "") -> Join:
    return Join([Join([Sig(f), "Hz:", Sig(a)] + ([unit] if unit else []), sep=" ") for f, a in psd], sep=", ")


def build_campaign(design: ResolvedDesign, root=None) -> Doc:
    doc = Doc("test_campaign", T("campaign.title"), design=design)
    camp = providers.load("campaign", root)
    env_doc = providers.load("platform-envelope", root)
    env = env_doc["environments"]
    std = providers.load("standards", root)["standards"]
    acc = acceptance_random(design, root)
    cov = qualification_coverage(design, root)
    prov = providers.find(design.launch.get("provider"), root)
    lev = providers.levels_provider(prov, root) if prov else None
    sizes = inputs("sizes", root)["sizes"][design.size]
    pol = inputs("margin_policy", root)
    route = design.launch.get("route") or "undecided"

    doc.p("campaign.intro")
    doc.p("campaign.route_fleet" if route == "fleet" else "campaign.route_other", route=route)
    if prov is None:
        doc.p("campaign.no_provider" if not design.launch.get("provider") else "campaign.unknown_provider", provider=design.launch.get("provider") or "-")
    else:
        doc.text(Join([T("campaign.provider_line"), Loc(prov["name"]), T("campaign.source_line", source=_source(prov), confidence=conf(prov["provenance"]["confidence"]))], sep=" "))
        if prov.get("baseline") == "iss_deployment":
            doc.p("campaign.iss_variant")
        if prov.get("levels_from"):
            doc.p("campaign.flow_down", source=_source(lev))

    def level_for(test: dict):
        """(level cell, duration cell, source text, confidence) of one test."""
        kind, scope = test["kind"], test["scope"]
        if kind == "random" and scope == "platform_qualification":
            r = env["random"]
            return (T("campaign.level_psd", grms=Num(providers.psd_grms(r["psd_g2_hz"]), 1), psd=_psd_text(r["psd_g2_hz"])),
                    T("campaign.dur_axis", s=r["duration_s_per_axis"]), _source(env_doc), env_doc["provenance"]["confidence"])
        if kind == "random":
            penalty = test.get("condition") == "after_rework"
            if acc["basis"] == "provider":
                dur = 30 if penalty else acc["duration_s_per_axis"]
                return (T("campaign.level_psd", grms=Num(acc["grms"], providers.GRMS_DECIMALS), psd=_psd_text(acc["psd_g2_hz"])), T("campaign.dur_axis", s=dur), acc["source"], acc["confidence"])
            w = acc["workmanship"]
            return (T("campaign.level_default", grms=Num(w["grms"], 1), psd=_psd_text(w["psd_g2_hz"])), T("campaign.dur_axis", s=30 if penalty else 60), w["source"], "derived")
        if kind == "sine":
            s = env["sine"]
            return (T("campaign.level_sine", g=Num(s["level_g"], 1), lo=s["band_hz"][0], hi=s["band_hz"][1]), T("campaign.dur_sweep", rate=s["sweep_oct_min"]), _source(env_doc), "derived")
        if kind == "quasi_static":
            return (T("campaign.level_qs", g=Num(env["quasi_static"]["any_axis_g"], 1)), T("campaign.dur_each_axis"), _source(env_doc), "derived")
        if kind == "shock":
            pts = env["shock_srs_g"]["points"]
            return (T("campaign.level_shock", pts=_psd_text(pts, "g")), T("campaign.dur_hits", n=env["shock_srs_g"]["hits_per_axis"]), _source(env_doc), "derived")
        if kind == "thermal_vacuum":
            tv = env["thermal_vacuum"]
            return (T("campaign.level_tvac", lo=tv["range_c"][0], hi=tv["range_c"][1]), T("campaign.dur_cycles", n=tv["cycles"]), _source(env_doc), "derived")
        if kind == "natural_frequency":
            return (T("campaign.level_modal", hz=env["natural_frequency_min_hz"]["value"]), T("campaign.dur_sweep_low"), _source(env_doc), "derived")
        if kind == "signature_sweep":
            return (T("campaign.level_signature"), T("campaign.dur_sweep_low"), "SpaceX Rideshare Payload User's Guide v11, 6.7.1", "extracted")
        if kind == "bakeout":
            b = std["lsp_req_317"]["bakeout"]
            return (T("campaign.level_bakeout", temp=b["temperature_c"], h=b["dwell_h"], temp2=b["fallback"]["temperature_c"], h2=b["fallback"]["dwell_h"]),
                    T("campaign.dur_bakeout", h=b["dwell_h"]), f"{std['lsp_req_317']['source']['title']} {std['lsp_req_317']['source']['rev']}", "extracted")
        if kind == "inhibit":
            return (T("campaign.level_inhibit"), T("campaign.dur_na"), "CDS Rev 14.1, 2.3.7 and 2.3.8; SpaceX RPUG v11, 6.7.7", "extracted")
        if kind == "measurement":
            limit, source, c = providers.mass_limit_kg(design.size, prov, root)
            tol = pol["mass_properties_tolerance"]
            return (T("campaign.level_measure", limit=Num(limit, 2), cog="/".join(f"{x:g}" for x in sizes["cog_limit_cm"]), tol=Num(100 * tol["final_under_10kg"], 0)),
                    T("campaign.dur_na"), source, c)
        if kind == "fit_check":
            if prov and prov.get("fit_check"):
                return (T("campaign.level_fit_provider"), T("campaign.dur_na"), f"{_source(prov)}, {prov['fit_check']['reference']}", prov["provenance"]["confidence"])
            return (T("campaign.level_fit"), T("campaign.dur_na"), "CDS Rev 14.1, 2.4.7", "extracted")
        if kind == "battery":
            return (T("campaign.level_battery"), T("campaign.dur_na"), f"{std['jsc_20793']['source']['title']}", "extracted")
        if kind == "emc":
            return (T("campaign.level_emc"), T("campaign.dur_na"), "SpaceX RPUG v11, Table 6-2", "extracted")
        if kind == "deployables":
            return (T("campaign.level_deployables"), T("campaign.dur_na"), "CDS Rev 14.1, 2.2.4 and 2.4.4", "extracted")
        return (T("campaign.level_functional"), T("campaign.dur_na"), "NASA CubeSat 101; CDS Rev 14.1, 3.5.1", "extracted")

    doc.data.update({"route": route, "provider": None if prov is None else prov["id"], "acceptance_random": acc, "qualification_coverage": cov, "tests": []})
    for scope, heading in (("platform_qualification", "campaign.qual_heading"), ("flight_unit", "campaign.flight_heading")):
        doc.h(heading)
        doc.p("campaign.qual_intro" if scope == "platform_qualification" else "campaign.flight_intro")
        rows = []
        for i, test in enumerate([x for x in camp["tests"] if x["scope"] == scope], 1):
            level, duration, source, c = level_for(test)
            cond = test.get("condition")
            name = T(f"campaign.test.{test['id']}")
            if cond:
                name = Join([name, T(f"campaign.condition.{cond}")], sep=" ")
            rows.append([i, name, T(f"campaign.scope.{scope}"), level, duration, source, test["asked_by"], conf(c)])
            doc.data["tests"].append({"order": i, "id": test["id"], "scope": scope, "kind": test["kind"], "condition": cond,
                                      "level": {lang: level.text(lang) for lang in ("en", "fr")}, "duration": {lang: duration.text(lang) for lang in ("en", "fr")},
                                      "source": source, "asked_by": test["asked_by"], "confidence": c})
        doc.table(["col.order", "col.test", "col.scope", "col.level", "col.duration", "col.level_source", "col.asked_by", "col.confidence"], rows)
        if scope == "platform_qualification":
            doc.p("campaign.envelope_proposal")
            if cov["covered"] is True:
                doc.p("campaign.coverage_yes", env=Num(cov["envelope_grms"], 1), prov=Num(cov["provider_grms"], 1))
            elif cov["covered"] is False:
                doc.p("campaign.coverage_no", bands=Join([Join([Sig(f), "Hz"], sep=" ") for f in cov["uncovered_hz"]], sep=", "))
            else:
                doc.p("campaign.coverage_unknown")
        else:
            if acc["basis"] == "provider":
                f = acc["with_workmanship_floor"]
                doc.p("campaign.floor_note", grms=Num(f["grms"], providers.GRMS_DECIMALS), work=Num(acc["workmanship"]["grms"], 1))
                if acc.get("mismatch"):
                    doc.p("campaign.mismatch")
            elif acc["basis"] == "provider_without_numbers":
                doc.p("campaign.provider_no_numbers")
            else:
                doc.p("campaign.default_level")
            doc.p("campaign.interface_note")
    doc.h("campaign.config_heading")
    doc.p("campaign.config_note")
    if any(p.kind == "payload" for p in design.parts):
        doc.p("campaign.payload_note")
    return doc
