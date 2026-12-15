"""Launch package: the list of deliverables with due dates relative to launch, and drafts of the generic ones.

Each deliverable is marked generic to the platform, hybrid (generic body with mission fields) or
mission-specific. Four generic documents are drafted as templates filled from the design: the mass
properties sheet, the materials list skeleton, the battery and inhibit description and the hazard
summary skeleton. They are drafts for the launch provider's own process.
"""

from __future__ import annotations

import calendar
import datetime as dt
import re

from gencube.analysis import providers
from gencube.analysis.common import inputs
from gencube.analysis.design import ResolvedDesign

from .budgets import mass_totals, policy
from .render import Doc, Join, Loc, Num, T, Upload, conf, status


def parse_launch_date(text: str | None) -> tuple[dt.date | None, str]:
    """Read YYYY-MM-DD, YYYY-MM or YYYY-Qn. Returns the date and its precision (day, month, quarter or none).

    A month is read as its first day and a quarter as the first day of its first month: the earliest
    launch date, so that due dates err on the early side.
    """
    if not text:
        return None, "none"
    text = str(text).strip()
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", text)
    if m:
        return dt.date(int(m[1]), int(m[2]), int(m[3])), "day"
    m = re.fullmatch(r"(\d{4})-(\d{2})", text)
    if m:
        return dt.date(int(m[1]), int(m[2]), 1), "month"
    m = re.fullmatch(r"(\d{4})-?[Qq]([1-4])", text)
    if m:
        return dt.date(int(m[1]), 3 * (int(m[2]) - 1) + 1, 1), "quarter"
    return None, "none"


def months_before(date: dt.date, months: float) -> dt.date:
    whole = int(months)
    days = round((months - whole) * 30)
    y, mth = date.year, date.month - whole
    while mth <= 0:
        mth += 12
        y -= 1
    day = min(date.day, calendar.monthrange(y, mth)[1])
    return dt.date(y, mth, day) - dt.timedelta(days=days)


def deliverables(design: ResolvedDesign, root=None) -> list[dict]:
    """The deliverables that apply to the design, with due offsets from the provider where it gives one."""
    table = providers.load("deliverables", root)
    prov = providers.find(design.launch.get("provider"), root)
    chain = []
    if prov:
        chain.append(prov)
        if prov.get("levels_from"):
            chain.append(providers.levels_provider(prov, root))
    by_provider = {}
    for doc in reversed(chain):      # the provider's own entries win over the launcher's
        for entry in doc.get("deliverables") or []:
            by_provider[entry["id"]] = (entry, doc)
    launch, precision = parse_launch_date(design.launch.get("date"))
    out = []
    for item in table["deliverables"]:
        if item.get("baseline") and item["baseline"] != design.launch.get("baseline"):
            continue
        if item.get("condition") == "remote_sensing" and not design.regulatory.get("remote_sensing"):
            continue
        entry = dict(item)
        entry["due_source"] = "research note 03, section 6"
        entry["due_from_provider"] = False
        if item["id"] in by_provider:
            p_entry, p_doc = by_provider[item["id"]]
            if p_entry.get("due_months") is not None:
                entry["due_months"] = p_entry["due_months"]
                entry["due_from_provider"] = True
                entry["due_source"] = p_doc["provenance"]["source"]["title"]
            entry["provider_note"] = p_entry.get("note")
        entry["due_date"] = None
        if launch is not None and entry.get("due_months") is not None:
            entry["due_date"] = months_before(launch, entry["due_months"]).isoformat()
        entry["confidence"] = table["provenance"]["confidence"]
        out.append(entry)
    for doc in chain:      # provider entries that the generic list does not have
        for p_entry in doc.get("deliverables") or []:
            if not any(e["id"] == p_entry["id"] for e in out):
                due = None
                if launch is not None and p_entry.get("due_months") is not None:
                    due = months_before(launch, p_entry["due_months"]).isoformat()
                out.append({"id": p_entry["id"], "class": "mission", "due_months": p_entry.get("due_months"), "due_from_provider": True,
                            "due_source": doc["provenance"]["source"]["title"], "provider_note": p_entry.get("note"), "due_date": due,
                            "confidence": doc["provenance"]["confidence"], "provider_only": True})
    return out


def launch_package(design: ResolvedDesign, root=None) -> Doc:
    doc = Doc("launch_package", T("package.title"), design=design, legal=True)
    items = deliverables(design, root)
    prov = providers.find(design.launch.get("provider"), root)
    launch, precision = parse_launch_date(design.launch.get("date"))
    doc.p("package.intro")
    if prov is None:
        doc.p("package.no_provider")
    else:
        doc.text(Join([T("campaign.provider_line"), Loc(prov["name"])], sep=" "))
    if launch is None:
        doc.p("package.no_date")
    else:
        doc.p(f"package.date_{precision}", date=launch.isoformat(), given=str(design.launch.get("date")))
    doc.h("package.list_heading")
    rows = []
    for item in sorted(items, key=lambda e: (-(e["due_months"] if e.get("due_months") is not None else -1))):
        due = T("package.due_months", months=Num(item["due_months"], 1 if item["due_months"] % 1 else 0)) if item.get("due_months") is not None else T("package.due_none")
        date = item["due_date"] or ""
        basis = T(f"deliverable.{item['id']}.due") if not item["due_from_provider"] else T("package.due_provider", source=item["due_source"])
        template = T("package.template_yes", doc=T(f"{_TEMPLATE_KEYS[item['template']]}.title")) if item.get("template") else ""
        rows.append([T(f"deliverable.{item['id']}.name"), T(f"package.class.{item['class']}"), due, date, basis, template])
    doc.table(["col.deliverable", "col.class", "col.due", "col.due_date", "col.due_basis", "col.template"], rows)
    doc.h("package.classes_heading")
    doc.items([T("package.class_generic_def"), T("package.class_hybrid_def"), T("package.class_mission_def")])
    counts = {c: sum(1 for i in items if i["class"] == c) for c in ("generic", "hybrid", "mission")}
    doc.p("package.counts", generic=counts["generic"], hybrid=counts["hybrid"], mission=counts["mission"])
    doc.p("package.dates_note")
    doc.data.update({"provider": None if prov is None else prov["id"], "launch_date": None if launch is None else launch.isoformat(),
                     "launch_date_precision": precision, "deliverables": items, "counts": counts})
    return doc


_TEMPLATE_KEYS = {"mass_properties_sheet": "massprop", "materials_list": "materials", "battery_inhibit_description": "battery", "hazard_summary": "hazard"}


def mass_properties_sheet(design: ResolvedDesign, root=None) -> Doc:
    doc = Doc("mass_properties_sheet", T("massprop.title"), design=design)
    m = mass_totals(design, root)
    size = inputs("sizes", root)["sizes"][design.size]
    tol = policy(root)["mass_properties_tolerance"]
    predicted = None if m["unknown"] else m["with_contingency_g"] / 1000.0
    final_tol = tol["final_under_10kg"] if (predicted or 0) < 10 else tol["final_10kg_and_above"]
    doc.p("massprop.intro")
    doc.h("massprop.predicted_heading")
    doc.table(["col.quantity_name", "col.value", "col.source"], [
        [T("massprop.row_size"), design.size, T("massprop.src_mission")],
        [T("massprop.row_box"), " x ".join(f"{v:g}" for v in size["box_mm"]) + " mm", T("massprop.src_cds")],
        [T("mass.row_basic"), Num(m["basic_g"] / 1000.0, 3, "kg"), T("mass.src_sum")],
        [T("mass.row_contingency"), Num(predicted, 3, "kg"), T("mass.src_policy")],
        [T("massprop.row_tolerance_initial"), Num(100 * tol["initial"], 0, "%"), tol["source"]["title"]],
        [T("massprop.row_tolerance_final"), Num(100 * final_tol, 0, "%"), tol["source"]["title"]],
        [T("mass.row_limit"), Num(m["limit_kg"], 2, "kg"), Join([m["limit_source"], conf(m["limit_confidence"])])],
        [T("massprop.row_cog_limit"), " / ".join(f"±{v:g}" for v in size["cog_limit_cm"]) + " cm", T("massprop.src_cds")],
        [T("massprop.row_cog_predicted"), T("massprop.not_computed"), T("massprop.src_layout")],
        [T("massprop.row_moi"), T("massprop.not_computed"), T("massprop.src_layout")],
    ])
    if m["unknown"]:
        doc.p("mass.unknown", items=", ".join(m["unknown"]))
    doc.h("massprop.measured_heading")
    doc.p("massprop.measured_intro")
    blank = "________"
    doc.table(["col.quantity_name", "col.measured", "col.method"], [
        [T("massprop.m_serial"), blank, ""],
        [T("massprop.m_mass"), blank, T("massprop.method_scale")],
        [T("massprop.m_cog_x"), blank, T("massprop.method_cog")],
        [T("massprop.m_cog_y"), blank, T("massprop.method_cog")],
        [T("massprop.m_cog_z"), blank, T("massprop.method_cog")],
        [T("massprop.m_rail_length"), blank, T("massprop.method_rail")],
        [T("massprop.m_rail_section"), blank, T("massprop.method_rail")],
        [T("massprop.m_date"), blank, ""],
    ])
    doc.data.update({"size": design.size, "box_mm": size["box_mm"], "basic_mass_kg": m["basic_g"] / 1000.0, "predicted_mass_kg": predicted,
                     "unknown_masses": m["unknown"], "tolerance_initial": tol["initial"], "tolerance_final": final_tol, "mass_limit_kg": m["limit_kg"],
                     "mass_limit_source": m["limit_source"], "cog_limit_cm": size["cog_limit_cm"], "cog_predicted_cm": None, "moments_of_inertia": None,
                     "measured": {"serial": None, "mass_kg": None, "cog_cm": None, "rail_length_mm": None, "rail_cross_section_mm": None}})
    return doc


def materials_list(design: ResolvedDesign, engineering: dict | None = None, root=None) -> Doc:
    doc = Doc("materials_list", T("materials.title"), design=design)
    spx = providers.load("spacex-rpug", root)
    rules = spx["design_rules"]
    eng_parts = {}
    for entry in (engineering or {}).get("extras") or []:
        eng_parts[entry["designator"]] = entry
    for designator, entry in ((engineering or {}).get("parts") or {}).items():
        eng_parts[designator] = entry
    doc.p("materials.intro")
    doc.h("materials.limits_heading")
    doc.items([
        T("materials.limit_outgassing", tml=Num(rules["outgassing"]["rml_max_percent"], 1), cvcm=Num(rules["outgassing"]["cvcm_max_percent"], 1)),
        T("materials.limit_prohibited", items=Join([T("materials.prohibited." + x.replace(" ", "_")) for x in rules["prohibited_materials"]["list"]], sep=", ")),
        T("materials.limit_source", source=f"{spx['provenance']['source']['title']} {spx['provenance']['source']['rev']}", confidence=conf(spx["provenance"]["confidence"])),
    ])
    doc.h("materials.list_heading")
    rows, data = [], []
    for p in design.parts:
        material = (eng_parts.get(p.designator) or {}).get("materials")
        generic = p.kind != "payload"
        rows.append([p.designator, Loc(p.name), material or T("materials.to_complete"), T("materials.unknown_value"), T("materials.unknown_value"),
                     T("materials.scope_platform") if generic else T("materials.scope_payload")])
        data.append({"designator": p.designator, "item": p.name, "materials": material, "tml_percent": None, "cvcm_percent": None,
                     "scope": "platform" if generic else "payload_annex"})
    doc.table(["col.designator", "col.item", "col.materials", "col.tml", "col.cvcm", "col.materials_scope"], rows)
    doc.p("materials.note")
    doc.data.update({"limits": {"tml_max_percent": rules["outgassing"]["rml_max_percent"], "cvcm_max_percent": rules["outgassing"]["cvcm_max_percent"],
                                "prohibited": rules["prohibited_materials"]["list"], "confidence": spx["provenance"]["confidence"]}, "items": data})
    return doc


def battery_inhibit_description(design: ResolvedDesign, root=None) -> Doc:
    doc = Doc("battery_inhibit_description", T("battery.title"), design=design)
    std = providers.load("standards", root)["standards"]
    b = inputs("power", root)["battery"]
    cap = design.battery_wh
    doc.p("battery.intro")
    doc.h("battery.battery_heading")
    gc_a = design.profile == "GC-A"
    rows = [
        [T("battery.row_class"), T("battery.class_2s") if gc_a else T("battery.class_undecided"), T("battery.src_profile", profile=design.profile)],
        [T("battery.row_bus"), f"{b['bus_voltage_v']['min']:g} - {b['bus_voltage_v']['max']:g} V" if gc_a else T("common.unknown"), T("battery.src_profile", profile=design.profile)],
        [T("energy.row_capacity"), Num(cap.value, 1, "Wh"), conf(cap.confidence)],
        [T("battery.row_100wh"), None if cap.value is None else (cap.value <= 100.0), T("battery.src_100wh")],
        [T("battery.row_80wh"), None if cap.value is None else (cap.value <= std["jsc_20793"]["propagation_trigger_wh"]), T("battery.src_80wh")],
        [T("battery.row_chemistry"), T("battery.to_complete"), T("battery.src_vendor")],
        [T("battery.row_cells"), T("battery.to_complete"), T("battery.src_vendor")],
        [T("battery.row_protection"), T("battery.to_complete"), T("battery.src_cds_236")],
    ]
    doc.table(["col.quantity_name", "col.value", "col.source"], rows)
    power_parts = [p for p in design.parts if p.category in ("eps", "battery")]
    missing = [(p.designator, m) for p in power_parts for m in p.missing if m.split(":")[0] in ("inhibits", "electrical_limits")]
    doc.h("battery.inhibit_heading")
    doc.p("battery.inhibit_intro")
    clause_rows = []
    for clause in ("2.3.1", "2.3.2", "2.3.4", "2.3.6", "2.3.7", "2.3.8", "2.4.4", "2.4.5"):
        clause_rows.append([clause, T(f"battery.cds.c{clause.replace('.', '_')}"), T("battery.evidence_open")])
    doc.table(["col.clause", "col.requirement", "col.evidence"], clause_rows)
    doc.p("battery.cds_source", source=f"{std['cds']['source']['title']} {std['cds']['source']['rev']}")
    doc.h("battery.platform_heading")
    doc.items([T("icd.rule_inhibit"), T("battery.rule_switches"), T("battery.rule_timers")])
    lines = [h for h in design.harness if not h.get("port_class") and h.get("basis") != "coax"]   # a coaxial cable is not an inhibit line
    if lines:
        doc.p("battery.harness_lines")
        doc.table(["col.harness_id", "col.from", "col.to", "col.note"],
                  [[h["id"], h["from"], h["to"], Loc(h["note"]) if isinstance(h.get("note"), dict) else (h.get("note") or "")] for h in lines])
    else:
        doc.p("battery.no_harness_lines")
    if missing:
        doc.h("icd.missing_heading")
        doc.p("battery.missing_intro")
        doc.items([Upload(d, m) for d, m in missing])
    doc.data.update({"battery_class": "2S" if gc_a else None, "bus_voltage_v": [b["bus_voltage_v"]["min"], b["bus_voltage_v"]["max"]] if gc_a else None,
                     "capacity_wh": cap.value, "capacity_confidence": cap.confidence,
                     "within_100_wh": None if cap.value is None else cap.value <= 100.0,
                     "within_80_wh": None if cap.value is None else cap.value <= std["jsc_20793"]["propagation_trigger_wh"],
                     "power_parts": [p.designator for p in power_parts], "inhibit_lines": lines,
                     "uploads_needed": [{"designator": d, "item": m} for d, m in missing],
                     "cds_clauses": {c: std["cds"]["clauses"].get(c) for c in ("2.3.1", "2.3.2", "2.3.4", "2.3.6", "2.3.7", "2.3.8", "2.4.4", "2.4.5")}})
    return doc


#: generic hazards of the bus: id, whether it applies (function of the design), verification test ids
_HAZARDS = [
    ("battery", lambda d: True, ["fu_battery_acceptance", "fu_inhibits"]),
    ("rf", lambda d: bool(d.radio_plan), ["fu_inhibits", "fu_functional_final"]),
    ("deployables", lambda d: any(p.category in ("antenna", "deployable", "antenna_release") for p in d.parts), ["qual_deployables", "fu_inhibits"]),
    ("structure", lambda d: True, ["qual_random", "qual_quasi_static", "fu_random"]),
    ("materials", lambda d: True, ["fu_bakeout"]),
    ("pressure", lambda d: any(p.category == "propulsion" for p in d.parts), []),
    ("magnetic", lambda d: any(p.category in ("magnetorquer", "adcs_integrated", "reaction_wheel") for p in d.parts), []),
]


def hazard_summary(design: ResolvedDesign, root=None) -> Doc:
    doc = Doc("hazard_summary", T("hazard.title"), design=design, legal=True)
    doc.p("hazard.intro")
    rows, data = [], []
    for hid, applies, tests in _HAZARDS:
        present = applies(design)
        if hid == "pressure" and not present:
            rows.append([T("hazard.pressure.name"), T("hazard.pressure.absent"), "", "", status("ok")])
            data.append({"id": hid, "applies": False})
            continue
        if not present:
            continue
        verification = Join([T(f"campaign.test.{x}") for x in tests]) if tests else T("hazard.verify_inspection")
        rows.append([T(f"hazard.{hid}.name"), T(f"hazard.{hid}.cause"), T(f"hazard.{hid}.control"), verification, T("hazard.open")])
        data.append({"id": hid, "applies": True, "verification_tests": tests, "status": "open"})
    doc.table(["col.hazard", "col.cause", "col.control", "col.verification", "col.closure"], rows)
    doc.h("hazard.payload_heading")
    doc.p("hazard.payload_note")
    doc.h("hazard.process_heading")
    doc.p("hazard.process_note")
    doc.data.update({"hazards": data, "stored_energy_wh": design.battery_wh.value, "has_propulsion": any(p.category == "propulsion" for p in design.parts)})
    return doc


def envelope_report(design: ResolvedDesign, results: dict) -> Doc:
    """The envelope check of the design as a document: margins inside the grid, analyses needed outside it."""
    from gencube.analysis.i18n import t as ta

    doc = Doc("envelope_check", T("envelope.title"), design=design, legal=True)
    doc.p("envelope.intro")

    class A:
        """A string of the analysis catalogue."""

        def __init__(self, key, params=None):
            self.key, self.params = key, params or {}

        def text(self, lang):
            return ta(self.key, lang, **self.params)

    doc.data["analyses"] = {}
    summary = [[A(f"title.{aid}"), A(f"status.{res.worst}"), T("common.unknown") if res.missing_input else T("common.is_yes") if res.inside else T("common.is_no")] for aid, res in results.items()]
    doc.table(["col.analysis", "col.result", "col.inside_grid"], summary)
    for aid, res in results.items():
        doc.blocks.append(("h", 2, A(f"title.{aid}")))
        if res.checks:
            rows = []
            for c in res.checks:
                label = A(c.key, c.params)
                if c.note_key:
                    label = Join([label, A(c.note_key, c.params)], sep=". ")
                rows.append([label, Num(c.value, 2, c.unit) if c.value is not None else "", Num(c.limit, 2, c.unit) if c.limit is not None else "",
                             Num(c.margin, 2, c.margin_unit) if c.margin is not None else "", A(f"status.{c.status}"), conf(c.confidence)])
            doc.table(["col.check", "col.value", "col.limit", "col.margin", "col.result", "col.confidence"], rows)
        if res.outside:
            doc.p("envelope.outside")
            doc.items([f"{o['axis']} = {o['value']} ({o['grid']})" for o in res.outside])
        if res.needed:
            doc.p("envelope.needed")
            doc.items([A(k, p) for k, p in res.needed])
        doc.data["analyses"][aid] = res.as_dict()
    return doc
