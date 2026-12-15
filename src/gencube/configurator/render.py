"""Renderers of a design: the machine-readable YAML report and the Markdown report in English or French."""

from __future__ import annotations

from ..core.io import to_yaml as _dump
from ..core.values import local
from .design import Design
from .text import fmt, t

SEVERITIES = ("error", "warning", "info")


def to_yaml(design: Design) -> str:
    """The design report (schema ``gencube.design/1``) as YAML text."""
    head = "# GenCube design report (gencube.design/1), written by gencube.configurator. Texts are held in English and French.\n"
    if design.report["data_tiers"]["private_data_used"]:
        head += "# This report holds values from the private store. Keep it out of the public repository.\n"
    return head + _dump(design.report)


def _table(header: list[str], rows: list[list]) -> list[str]:
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    for row in rows:
        out.append("| " + " | ".join("-" if cell is None or cell == "" else str(cell).replace("|", "/") for cell in row) + " |")
    return out


def _yes(value, lang: str) -> str:
    return t("md.unknown", lang) if value is None else t("md.fits_yes" if value else "md.fits_no", lang)


def to_markdown(design: Design, lang: str | None = None) -> str:
    """The human report. ``lang`` defaults to the mission's language."""
    r = design.report
    lang = lang or r["mission"]["language"] or "en"

    def T(key: str, **params) -> str:
        return t(f"md.{key}", lang, **params)

    def L(text) -> str:
        return local(text, lang)

    def n(value, digits: int = 1) -> str:
        return fmt(value, lang, digits)

    m = r["mission"]
    lines = [f"# {T('title', name=m['name'])}", "", T("subtitle", id=m["id"], size=m["size"], profile=m["profile"], version=m["version"] or "-", date=m["date"] or "-"), ""]
    lines += [f"**{T('status')}** {L(r['completeness']['text'])}", "", T("counts", errors=r["summary"]["errors"], warnings=r["summary"]["warnings"], notes=r["summary"]["notes"]), "", L(r["data_tiers"]["text"]), ""]

    # parameters and assumptions
    lines += [f"## {T('h_assumptions')}", ""]
    pitch = r["parameters"].get("board_pitch_mm", {})
    lines.append("- " + T("pitch", value=n(pitch.get("value"), 2), basis=T("basis_" + str(pitch.get("basis", "assumed")))))
    for a in r["assumptions"]:
        lines.append("- " + L(a["text"]))
    lines.append("")

    # parts
    lines += [f"## {T('h_parts')}", ""]
    rows = []
    for p in r["parts"]:
        if "error" in p:
            rows.append([p["designator"], p["part"], L(p["error"]), "", "", ""])
            continue
        place = f"{p['placement']['stack']} / {p['placement']['position'] or '-'}" if "stack" in p["placement"] else (p["placement"].get("slot") or T("outside"))
        options = ", ".join(f"{k}={v}" for k, v in {**p["options_defaulted"], **p["options"]}.items()) or "-"
        if p["options_open"]:
            options += " ; " + T("options_open", names=", ".join(p["options_open"]))
        tier = T("tier_private") if p["tiers"]["private_data"] else T("tier_public")
        rows.append([p["designator"], f"{p['vendor']} {p['model']}", p["category"], place, options, tier])
    lines += _table([T("c_designator"), T("c_part"), T("c_category"), T("c_place"), T("c_options"), T("c_tier")], rows) + [""]

    # stacks
    lines += [f"## {T('h_stacks')}", ""]
    for name, s in r["stacks"].items():
        lines += [f"### {T('stack', name=name)}", "", T("order_" + s["order_used"], order=", ".join(s["order"]), proposed=", ".join(s["proposed_order"])), ""]
        rows = [[x["position"], x["designator"], x["pitches"], T("hb_" + x["height_basis"]), t("blank." + x["adapter"], lang), n(x["height_mm"], 2), n(x["from_reference_end_mm"], 2)] for x in s.get("slots", [])]
        lines += _table([T("c_position"), T("c_designator"), T("c_pitches"), T("c_height_basis"), T("c_adapter"), T("c_height"), T("c_from_end")], rows)
        lines += ["", T("stack_height", height=n(s.get("height_mm"), 2), column=s.get("column", 0)), ""]
    hb = r["height_budget"]
    if hb["internal_length_mm"] is not None:
        lines += [T("height_budget", rail=n(hb["rail_length_mm"]), internal=n(hb["internal_length_mm"]), payload=n(hb["payload_length_mm"]) if hb["payload_length_mm"] is not None else "-"), ""]
        lines += _table([T("c_column"), T("c_stacks_mm"), T("c_payload_mm"), T("c_margin_mm"), T("c_fits")], [[c["column"], n(c["stacks_mm"], 2), n(c["payload_mm"], 1), n(c["margin_mm"], 2), _yes(c["fits"], lang)] for c in hb["columns"]])
        lines.append("")

    # stack check
    lines += [f"## {T('h_check')}", ""]
    for name, c in r["stack_checks"].items():
        states = ", ".join(f"{t('check.state.' + k, lang)}: {v}" for k, v in c["pin_states"].items() if k != "unused")
        lines += [f"### {T('stack', name=name)}", "", T("pin_states", states=states or "-"), ""]
        for severity in SEVERITIES:
            for f in c["findings"]:
                if f["severity"] == severity:
                    lines.append(f"- [{t('check.severity.' + severity, lang)}] {L(f['text'])}")
        lines.append("")
    lines += [T("check_note"), ""]

    # adapters
    lines += [f"## {T('h_adapters')}", ""]
    rows = []
    for a in r["adapters"]:
        rows.append([a["designator"], t("blank." + a["blank"], lang), T("as_" + a["status"]), a.get("mapped_pins"), a.get("blocked_pins"), ", ".join(a.get("hazard_pins", [])) or "-",
                     ", ".join(f"{k['board_pin']}->{k['backbone_pin']} ({k['link']})" for k in a.get("links", [])) or "-", ", ".join(a.get("confirm_pins", [])) or "-"])
    lines += _table([T("c_designator"), T("c_blank"), T("c_status"), T("c_mapped"), T("c_blocked"), T("c_hazards"), T("c_links"), T("c_confirm")], rows) + [""]
    if r["adapter_builds_shared"]:
        lines += [T("shared_builds", groups="; ".join(", ".join(g) for g in r["adapter_builds_shared"])), ""]
    for a in r["adapters"]:
        if a.get("status") != "proposed":
            continue
        build = a["build"]
        lines += [f"### {T('adapter_for', designator=a['designator'], id=a['build_id'])}", ""]
        lines.append(T("mapping", pins=", ".join(f"{x['function']} {x['backbone_pin']}" + (f"->{x['board_pin']}" if x["board_pin"] != x["backbone_pin"] else "") for x in build.get("mapping", [])) or "-"))
        lines.append(T("blocked", pins=", ".join(build.get("blocked_pins", [])) or "-"))
        for b in build.get("harness_breakouts", []):
            lines.append(T("breakout", port_class=b["port_class"], connector=b.get("connector", "-"), pins=", ".join(b.get("board_pins", []))))
        spare = r["available_breakouts"].get(a["designator"], {})
        if spare:
            lines.append(T("breakout_available", classes="; ".join(f"{k}: {', '.join(v)}" for k, v in sorted(spare.items()))))
        lines += ["", T("checks_header"), ""]
        lines += [f"{i}. {L(c)}" for i, c in enumerate(build.get("checks_required", []), 1)]
        lines.append("")

    # buses
    lines += [f"## {T('h_buses')}", ""]
    for bus_type in ("i2c", "can"):
        for instance, bus in r["buses"][bus_type].items():
            what = "pullups" if bus_type == "i2c" else "terminators"
            lines += [f"### {bus_type.upper()}-{instance}", ""]
            rows = [[x["designator"], T("via_" + x["via"]), x["shown"] if x["shown"] is not None else T("unknown"), x.get("proposed", "-"), t("fitted." + x["pullups" if bus_type == "i2c" else "termination"], lang)] for x in bus["members"]]
            lines += _table([T("c_designator"), T("c_via"), T("c_address" if bus_type == "i2c" else "c_node"), T("c_proposed"), T("c_" + what)], rows)
            w = bus[what]
            lines += ["", T(what + "_line", need=w["needed"], fitted=", ".join(w["fitted"]) or "-", unsure=", ".join(w["not_known_or_selectable"]) or "-", keep=", ".join(w["proposed_at"]) or "-")]
            for s in w["settings"]:
                lines.append("- " + T("setting_" + s["by"], designator=s["designator"], state=t("fitted." + s["set"], lang), option=s.get("option", ""), choice=s.get("choice", "")))
            lines.append("")
    if r["buses"]["option_proposals"]:
        lines += [T("option_proposals"), ""]
        lines += _table([T("c_designator"), T("c_option"), T("c_choice"), T("c_reason"), T("c_result")], [[p["designator"], p["option"], p["choice"], L(p["reason"]), p["result"]] for p in r["buses"]["option_proposals"]])
        lines.append("")
    if not r["buses"]["i2c"] and not r["buses"]["can"]:
        lines += [T("no_buses"), ""]

    # harness
    lines += [f"## {T('h_harness')}", ""]
    rows = []
    for h in r["harness"]:
        cls = h["port_class"] or "-"
        name = L(h["port_class_name"]) if h.get("port_class_name") else (L(h["text"]) if h.get("text") else T("pcb_" + h["port_class_basis"]))
        rows.append([h["id"], h.get("from") or h.get("platform_end") or T("to_assign"), h["unit"], cls, name, T("pcb_" + h["port_class_basis"]), T("pin_" + h["pin_data"]), h["harness_key"]])
    lines += _table([T("c_harness"), T("c_from"), T("c_to"), T("c_class"), T("c_class_name"), T("c_basis"), T("c_pin_data"), T("c_key")], rows) + [""]
    if "link_harness" in r:
        link = r["link_harness"]
        lines += [f"### {T('h_link')}", "", L(link["topology"]), ""]
        lines += _table([T("c_harness"), T("c_kind"), T("c_from"), T("c_to"), T("c_carries")], [[x["id"], T("link_" + x["kind"]), x["from"], x["to"], ", ".join(x["carries"])] for x in link["links"]])
        lines += ["", T("link_signals", signals="; ".join(f"{s['function']} ({T('decided') if s['pins_decided'] else T('undecided')})" for s in link["signals"])), ""]

    # budgets
    mass = r["budgets"]["mass"]
    lines += [f"## {T('h_mass')}", ""]
    rows = [[x["designator"], x["quantity"], n(x["mass_g"]) if x["mass_g"] is not None else T("unknown"), t("confidence." + x["confidence"], lang)] for x in mass["parts"]]
    rows += [[T("row_adapters", count=mass["adapters"]["count"]), mass["adapters"]["count"], n(mass["adapters"]["each_g"]), t("confidence.assumed", lang)]]
    if mass["payload_g"] is not None:
        rows.append([T("row_payload"), 1, n(mass["payload_g"]), "-"])
    elif mass.get("payload_mass_unknown"):
        rows.append([T("row_payload"), 1, T("unknown"), "-"])
    rows.append([T("row_harness"), "", n(mass["harness_allowance_g"]), t("confidence.assumed", lang)])
    rows.append([f"**{T('row_total')}**", "", f"**{n(mass['total_g'])}**", T("lower_bound") if mass["is_lower_bound"] else ""])
    lines += _table([T("c_item"), T("c_quantity"), T("c_mass_g"), T("c_confidence")], rows) + [""]
    rows = [[L(x["name"]), n(x["limit_kg"], 2) if x["limit_kg"] is not None else T("unknown"), n(x["margin_kg"], 3) if x["margin_kg"] is not None else "-",
             T("fits_unknown_lower_bound", total=n(mass["total_kg"], 3)) if x["fits"] is None and mass["is_lower_bound"] and x["limit_kg"] is not None else _yes(x["fits"], lang),
             t("confidence." + x["confidence"], lang)] for x in mass["limits"]]
    lines += _table([T("c_against"), T("c_limit_kg"), T("c_margin_kg"), T("c_fits"), T("c_confidence")], rows) + [""]
    cog = r["budgets"]["centre_of_gravity"]
    lines += [f"### {T('h_cog')}", "", T("cog", cog=", ".join(n(c) for c in cog["estimate_mm"]) if cog["estimate_mm"] else T("unknown")), "", L(cog["assumption"]), ""]
    if cog["limits"]:
        lines += _table([T("c_against"), T("c_limit_mm"), T("c_fits")], [[x["against"], ", ".join(n(v) for v in x["limit_mm"]) if isinstance(x["limit_mm"], list) else T("unknown"), _yes(x["fits"], lang)] for x in cog["limits"]]) + [""]
    power = r["budgets"]["power"]
    lines += [f"## {T('h_power')}", "", L(power["note"]), ""]
    if power["modes"]:
        designators = list(dict.fromkeys(x["designator"] for mode in power["modes"].values() for x in mode["loads"]))
        header = [T("c_mode"), T("c_duty")] + designators + [T("c_total_w"), T("c_bus_a")]
        rows = []
        for mode_id, mode in power["modes"].items():
            by = {x["designator"]: x for x in mode["loads"]}
            cells = [n(by[d]["power_w"], 2) if d in by and by[d]["power_w"] is not None else "?" for d in designators]
            bus = mode.get("battery_bus")
            rows.append([L(mode["name"]) or mode_id, n(mode["duty"], 2) if mode["duty"] is not None else "-"] + cells + [n(mode["total_w"], 2) + (" +" if mode["is_lower_bound"] else ""), f"{n(bus['current_a_at_min_voltage'], 2)} / {n(bus['limit_a'], 1)}" if bus else "-"])
        lines += _table(header, rows) + [""]
        lines += [T("orbit_average", value=n(power["orbit_average_w"], 2)) if power["orbit_average_w"] is not None else T("no_orbit_average"), ""]
        pc = power["pin_current_assumption"]
        lines += [T("pin_current", value=n(pc["value"]), confidence=t("confidence." + pc["confidence"], lang)), ""]
    pcn = r["payload_contract"]
    if pcn and pcn.get("found"):
        lines += [f"## {T('h_contract', contract=pcn['contract'])}", ""]
        lines += _table([T("c_item"), T("c_payload"), T("c_contract"), T("c_fits")], [[t("contract." + x["item"], lang), x["payload"] if x["payload"] is not None else T("unknown"), x["contract"] if x["contract"] is not None else T("unknown"), _yes(x["fits"], lang)] for x in pcn["checks"]]) + [""]

    # thermal and grounding
    th = r["thermal"]
    lines += [f"## {T('h_thermal')}", "", L(th["warning"]), "", T("thermal_basis_" + th["dissipation_basis"]), ""]
    for name, g in th["groups"].items():
        lines += [f"### {T('stack', name=name) if not name.startswith('(') else T('outside_stacks')}", ""]
        rows = [[x["designator"], x["thermal_class"] if x["thermal_class"] != "unknown" else T("unknown"), n(x["dissipation_w"], 2) if x["dissipation_w"] is not None else T("unknown"), n(x.get("capacity_w"), 1) if x.get("capacity_w") is not None else "-", _yes(x.get("fits"), lang) if "fits" in x else "-"] for x in g["units"]]
        lines += _table([T("c_designator"), T("c_class"), T("c_dissipation"), T("c_capacity"), T("c_fits")], rows) + [""]
        if g["sums"]:
            lines += _table([T("c_class"), T("c_units"), T("c_sum_w"), T("c_capacity"), T("c_fits")], [[k, v["units"], n(v["dissipation_w"], 2), n(v["capacity_w"], 1) if v["capacity_w"] is not None else "-", _yes(v["fits"], lang)] for k, v in sorted(g["sums"].items())]) + [""]
    lines += [f"## {T('h_grounding')}", "", L(r["grounding"]["reference"]), ""]
    lines += _table([T("c_class"), T("c_units")], [[t("grounding_class." + k, lang), ", ".join(v)] for k, v in sorted(r["grounding"]["by_class"].items())]) + [""]

    # export
    ex = r["export"]
    lines += [f"## {T('h_export')}", "", L(ex["rule"]), ""]
    if ex["flagged"]:
        lines += _table([T("c_designator"), T("c_part"), T("c_category"), T("c_export_status"), T("c_remark")], [[x["designator"], x["part"], x["category"], x["status"], L(x["text"])] for x in ex["flagged"]]) + [""]
    else:
        lines += [T("export_none"), ""]
    lines += [f"> {L(ex['legal_notice'])}", ""]

    # completeness
    comp = r["completeness"]
    lines += [f"## {T('h_completeness')}", "", f"**{L(comp['text'])}**", ""]
    for p in comp["parts"]:
        lines.append(f"- **{p['part']}** ({', '.join(p['designators'])})")
        for u in p["uploads"]:
            lines.append(f"  - {t('group.' + u['group'], lang)}: {L(u['text'])}")
        for d in p["define"]:
            lines.append(f"  - {L(d['text'])}")
    if comp["unresolved_parts"]:
        lines.append("- " + T("unresolved", parts=", ".join(comp["unresolved_parts"])))
    lines.append("")

    # findings
    lines += [f"## {T('h_findings')}", ""]
    for severity in SEVERITIES:
        for f in r["findings"]:
            if f["severity"] == severity:
                lines.append(f"- [{t('check.severity.' + severity, lang)}] ({T('sec_' + f['section'])}) {L(f['text'])}")
    lines += ["", "---", "", L(r["legal_notice"]), ""]
    return "\n".join(lines)
