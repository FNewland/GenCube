"""Mass, power, energy, link and data budgets with margins against the stated margin policy."""

from __future__ import annotations

import numpy as np

from gencube.analysis import link as link_model
from gencube.analysis import orbit, power, providers
from gencube.analysis.common import MU_KM3_S2, RE_KM, Envelope, OutsideGrid, inputs, val
from gencube.analysis.design import PASSIVE_CATEGORIES, ResolvedDesign

from .render import Doc, Join, L, Loc, Num, T, conf, status

EARTH_RATE_RAD_S = 7.2921159e-5


def policy(root=None) -> dict:
    return inputs("margin_policy", root)


def contingency(confidence: str, root=None) -> float:
    table = policy(root)["contingency_by_confidence"]
    return float(table.get(confidence, table["unknown"]))


def _policy_block(doc: Doc, root=None, keys=("mass",)) -> None:
    pol = policy(root)
    doc.h("budget.policy_heading")
    doc.p("budget.policy_intro")
    rows = [[conf(c), Num(100 * v, 0, "%")] for c, v in pol["contingency_by_confidence"].items()]
    doc.table(["col.confidence", "col.contingency"], rows)
    doc.data["margin_policy"] = {"contingency_by_confidence": pol["contingency_by_confidence"], "confidence": pol["provenance"]["confidence"],
                                 "source": pol["provenance"]["source"]["title"]}


# ---------------------------------------------------------------------------------------------
def mass_totals(design: ResolvedDesign, root=None) -> dict:
    basic = with_cont = 0.0
    unknown, items = [], []
    for p in design.parts:
        c = contingency(p.mass.confidence, root)
        total = p.total_mass_g
        if total is None:
            unknown.append(p.designator)
        else:
            basic += total
            with_cont += total * (1 + c)
        items.append({"designator": p.designator, "name": p.name, "part": p.part_id, "quantity": p.quantity, "mass_g": p.mass.value,
                      "confidence": p.mass.confidence, "source": p.mass.source, "contingency": c,
                      "mass_with_contingency_g": None if total is None else total * (1 + c)})
    provider = providers.find(design.launch.get("provider"), root)
    limit, source, limit_conf = providers.mass_limit_kg(design.size, provider, root)
    pol = policy(root)
    margin = None if limit is None else (limit * 1000.0 - with_cont) / (limit * 1000.0)
    if unknown:
        state = "unknown"
    elif margin is None:
        state = "unknown"
    else:
        state = "fail" if margin < 0 else ("ok" if margin >= pol["mass_system_margin"] else "low")
    return {"items": items, "basic_g": basic, "with_contingency_g": with_cont, "unknown": unknown, "limit_kg": limit, "limit_source": source,
            "limit_confidence": limit_conf, "system_margin": margin, "system_margin_policy": pol["mass_system_margin"], "status": state}


def mass_budget(design: ResolvedDesign, root=None) -> Doc:
    doc = Doc("mass_budget", T("mass.title"), design=design)
    m = mass_totals(design, root)
    doc.p("mass.intro")
    rows = []
    for item, p in zip(m["items"], design.parts):
        rows.append([p.designator, Loc(p.name), p.quantity, Num(item["mass_g"], 0), conf(item["confidence"]),
                     Num(100 * item["contingency"], 0, "%"), Num(item["mass_with_contingency_g"], 0)])
    rows.append([T("common.total"), "", "", Num(m["basic_g"], 0), "", "", Num(m["with_contingency_g"], 0)])
    doc.table(["col.designator", "col.item", "col.quantity", "col.mass_each_g", "col.confidence", "col.contingency", "col.mass_total_g"], rows)
    if m["unknown"]:
        doc.p("mass.unknown", items=", ".join(m["unknown"]))
    doc.h("mass.margin_heading")
    doc.table(["col.quantity_name", "col.value", "col.source"], [
        [T("mass.row_basic"), Num(m["basic_g"] / 1000.0, 3, "kg"), T("mass.src_sum")],
        [T("mass.row_contingency"), Num(m["with_contingency_g"] / 1000.0, 3, "kg"), T("mass.src_policy")],
        [T("mass.row_limit"), Num(m["limit_kg"], 2, "kg"), Join([m["limit_source"], conf(m["limit_confidence"])])],
        [T("mass.row_margin"), Num(None if m["system_margin"] is None else 100 * m["system_margin"], 1, "%"),
         T("mass.src_margin", policy=Num(100 * m["system_margin_policy"], 0, "%"))],
        [T("common.status"), status(m["status"]), ""],
    ])
    if providers.find(design.launch.get("provider"), root) is None:
        doc.p("mass.no_provider")
    doc.data.update(m)
    _policy_block(doc, root)
    return doc


# ---------------------------------------------------------------------------------------------
def power_totals(design: ResolvedDesign, root=None) -> dict:
    modes = {}
    for mode in design.modes:
        basic = cont = 0.0
        unknown = []
        for p in design.parts:
            q = p.power_w.get(mode)
            if q is None or q.value is None:
                if p.category not in PASSIVE_CATEGORIES:
                    unknown.append(p.designator)
                continue
            basic += q.value * p.quantity
            cont += q.value * p.quantity * (1 + contingency(q.confidence, root))
        modes[mode] = {"basic_w": basic, "with_contingency_w": cont, "unknown": unknown, "duty": design.modes[mode].get("duty")}
    duties = design.duties()
    average = average_cont = None
    if duties is not None:
        average = sum(duties[m] * modes[m]["basic_w"] for m in modes)
        average_cont = sum(duties[m] * modes[m]["with_contingency_w"] for m in modes)
    return {"modes": modes, "orbit_average_w": average, "orbit_average_with_contingency_w": average_cont,
            "unknown": sorted({u for m in modes.values() for u in m["unknown"]})}


def power_budget(design: ResolvedDesign, root=None) -> Doc:
    doc = Doc("power_budget", T("power.title"), design=design)
    pt = power_totals(design, root)
    pol = policy(root)
    doc.p("power.intro")
    mode_ids = design.mode_ids()
    headers = ["col.designator", "col.item"]
    rows = []
    for p in design.parts:
        if p.category in PASSIVE_CATEGORIES and not any(q.known for q in p.power_w.values()):
            continue
        row = [p.designator, Loc(p.name)]
        for mode in mode_ids:
            q = p.power_w.get(mode)
            row.append(None if q is None or q.value is None else Join([Num(q.value * p.quantity, 2), conf(q.confidence)], sep=" · "))
        rows.append(row)
    for label, key in (("power.row_total", "basic_w"), ("power.row_total_contingency", "with_contingency_w")):
        rows.append([T(label), ""] + [Num(pt["modes"][m][key], 2) for m in mode_ids])
    rows.append([T("power.row_duty"), ""] + [Num(pt["modes"][m]["duty"], 2) for m in mode_ids])
    block_headers = [T(h) for h in headers] + [Join([Loc(design.modes[m]["name"]), "(W)"], sep=" ") for m in mode_ids]
    doc.blocks.append(("table", block_headers, rows))
    if pt["unknown"]:
        doc.p("power.unknown", items=", ".join(pt["unknown"]))
    # generation from the envelope
    doc.h("power.generation_heading")
    gen = {"gen_min_w": None, "gen_mean_w": None, "inside_grid": False, "reason": None}
    case, _ = orbit.orbit_case(design.orbit)
    h = design.orbit.get("altitude_km")
    if case and h is not None and design.panel_layout and design.attitude:
        try:
            env = Envelope.load("power", root)
            coords = dict(size=design.size, layout=design.panel_layout, attitude=design.attitude, orbit_case=case, altitude_km=h)
            g_min, g_mean = env.lookup("gen_min_w", **coords), env.lookup("gen_mean_w", **coords)
            if g_min == g_min:
                gen.update(gen_min_w=g_min, gen_mean_w=g_mean, inside_grid=True)
        except OutsideGrid as exc:
            gen["reason"] = exc.as_dict()
    load = pt["orbit_average_with_contingency_w"]
    margin = None
    if gen["gen_min_w"] is not None and load:
        margin = gen["gen_min_w"] / load - 1.0
    if margin is None or pt["unknown"]:
        state = "unknown" if gen["inside_grid"] or load is None else "needs_analysis"
    else:
        state = "fail" if margin < 0 else ("ok" if margin >= pol["power_system_margin"] else "low")
    doc.table(["col.quantity_name", "col.value", "col.source"], [
        [T("power.row_layout"), Join([design.panel_layout, design.attitude, case, Num(h, 0, "km")], sep=", "), T("power.src_engineering")],
        [T("power.row_average"), Num(pt["orbit_average_w"], 2, "W"), T("power.src_modes")],
        [T("power.row_average_contingency"), Num(load, 2, "W"), T("mass.src_policy")],
        [T("power.row_gen_min"), Num(gen["gen_min_w"], 2, "W"), T("power.src_envelope")],
        [T("power.row_gen_mean"), Num(gen["gen_mean_w"], 2, "W"), T("power.src_envelope")],
        [T("power.row_margin"), Num(None if margin is None else 100 * margin, 1, "%"), T("mass.src_margin", policy=Num(100 * pol["power_system_margin"], 0, "%"))],
        [T("common.status"), status(state), ""],
    ])
    if not gen["inside_grid"]:
        doc.p("power.outside")
    doc.data.update(pt)
    doc.data.update({"generation": gen, "margin": margin, "margin_policy_value": pol["power_system_margin"], "status": state,
                     "panel_layout": design.panel_layout, "attitude": design.attitude, "orbit_case": case})
    _policy_block(doc, root)
    return doc


# ---------------------------------------------------------------------------------------------
def energy_budget(design: ResolvedDesign, results: dict, root=None) -> Doc:
    doc = Doc("energy_budget", T("energy.title"), design=design)
    pol = policy(root)
    pt = power_totals(design, root)
    res_p, res_o, res_t = results["power"], results["orbit"], results["thermal"]
    period = res_o.values.get("period_min")
    ecl = res_o.values.get("eclipse_max_min")
    load = pt["orbit_average_with_contingency_w"]
    gen = res_p.values.get("gen_min_w")
    eclipse_load = res_p.values.get("eclipse_load_w")
    eff = val(inputs("power", root)["battery"]["discharge_efficiency"])
    cap = design.battery_wh.value
    e_gen = None if gen is None or period is None else gen * period / 60.0
    e_use = None if load is None or period is None else load * period / 60.0
    e_ecl = None if eclipse_load is None or ecl is None else eclipse_load * ecl / 60.0 / eff
    dod = None if e_ecl is None or not cap else e_ecl / cap
    heaters = res_t.values.get("heater_w", {})
    heater_missing = res_p.values.get("eclipse_heater_missing") or []
    incomplete = bool(heater_missing or res_p.values.get("eclipse_unknown_power"))
    doc.p("energy.intro")
    rows = [
        [T("energy.row_period"), Num(period, 1, "min"), T("power.src_envelope")],
        [T("energy.row_eclipse"), Num(ecl, 1, "min"), T("power.src_envelope")],
        [T("energy.row_generated"), Num(e_gen, 2, "Wh"), T("energy.src_gen")],
        [T("energy.row_used"), Num(e_use, 2, "Wh"), T("energy.src_use")],
        [T("energy.row_balance"), Num(None if e_gen is None or e_use is None else e_gen - e_use, 2, "Wh"), ""],
        [T("energy.row_eclipse_basic"), Num(res_p.values.get("eclipse_load_basic_w"), 2, "W"), T("energy.src_eclipse_mode", mode=design.eclipse_mode or "-")],
        [T("energy.row_eclipse_contingency"), Num(res_p.values.get("eclipse_load_with_contingency_w"), 2, "W"), T("mass.src_policy")],
        [T("energy.row_eclipse_heater"), Num(None if heater_missing else res_p.values.get("eclipse_heater_w"), 2, "W"), T("energy.src_heater")],
        [T("energy.row_eclipse_load"), Num(eclipse_load, 2, "W"), T("energy.src_eclipse_sum")],
        [T("energy.row_eclipse_energy"), Num(e_ecl, 2, "Wh"), T("energy.src_efficiency", eff=Num(eff, 2))],
        [T("energy.row_capacity"), Num(cap, 1, "Wh"), conf(design.battery_wh.confidence)],
        [T("energy.row_dod"), Num(None if dod is None else 100 * dod, 1, "%"), T("energy.src_dod", limit=Num(100 * pol["dod_limit"], 0, "%"))],
    ]
    state = "unknown" if dod is None else ("ok" if dod <= pol["dod_limit"] else ("low" if dod <= 2 * pol["dod_limit"] else "fail"))
    if incomplete and state != "fail":
        state = "unknown"   # a load or a heater figure is missing: the eclipse energy is a lower bound
    rows.append([T("common.status"), status(state), ""])
    doc.table(["col.quantity_name", "col.value", "col.source"], rows)
    if incomplete:
        doc.p("energy.lower_bound", items=", ".join(list(res_p.values.get("eclipse_unknown_power") or []) + list(heater_missing)))
    if heaters:
        doc.h("energy.heater_heading")
        doc.p("energy.heater_note")
        doc.table(["col.designator", "col.heater_w"], [[k, Num(v, 2, "W")] for k, v in heaters.items()])
    if design.profile != "GC-A":
        doc.p("energy.gc_b")
    doc.data.update({"period_min": period, "eclipse_max_min": ecl, "generated_wh_per_orbit": e_gen, "used_wh_per_orbit": e_use,
                     "eclipse_load_w": eclipse_load, "eclipse_load_basic_w": res_p.values.get("eclipse_load_basic_w"),
                     "eclipse_load_with_contingency_w": res_p.values.get("eclipse_load_with_contingency_w"), "eclipse_heater_w": res_p.values.get("eclipse_heater_w"),
                     "eclipse_lower_bound": incomplete, "eclipse_energy_wh": e_ecl, "battery_wh": cap, "battery_confidence": design.battery_wh.confidence,
                     "depth_of_discharge": dod, "dod_limit": pol["dod_limit"], "heater_w": heaters, "status": state})
    return doc


# ---------------------------------------------------------------------------------------------
def link_budget(design: ResolvedDesign, results: dict, root=None) -> Doc:
    doc = Doc("link_budget", T("link.title"), design=design, legal=True)
    data = inputs("link", root)
    pol = policy(root)
    h = design.orbit.get("altitude_km")
    el_min = float(design.ground.get("min_elevation_deg", 10.0))
    doc.p("link.intro", el=Num(el_min, 0), margin=Num(pol["link_margin_db"], 1))
    doc.data["links"] = []
    doc.data["min_elevation_deg"] = el_min
    doc.data["margin_policy_db"] = pol["link_margin_db"]
    for link in link_model.mission_links(design, root):
        title = f"{link['id']} ({link['band'] or '?'}, {link['direction']})"
        doc.blocks.append(("h", 2, T("link.link_heading", title=title)))
        if link["case"] is None or h is None:
            doc.p("link.outside", band=link["band"] or "?", direction=link["direction"])
            doc.data["links"].append({"id": link["id"], "band": link["band"], "direction": link["direction"], "status": "needs_analysis"})
            continue
        radio = link["radio"]
        band = link_model._band_key(link["band"])
        station = data["station_classes"][link["station"]]
        f = data["bands"][band]["frequency_mhz"]
        g_station = link_model.station_gain_dbi(station, f)
        rng = float(link_model.slant_range_km(h, el_min))
        fspl = float(link_model.free_space_loss_db(rng, f))
        path = float(link_model.path_losses_db(band, el_min, data))
        if link["direction"] == "downlink":
            eirp = radio["tx_power_dbw"] + radio["antenna_gain_dbi"] - radio["line_loss_db"]
            g_t = g_station - val(station["line_loss_db"]) - 10 * np.log10(val(station["system_noise_k"]))
        else:
            eirp = val(station["tx_power_dbw"]) + g_station - val(station["line_loss_db"])
            g_t = radio["antenna_gain_dbi"] - radio["line_loss_db"] - 10 * np.log10(radio["system_noise_k"])
        cn0 = eirp - fspl - path + g_t - data["boltzmann_dbw_k_hz"]
        rate_db = 10 * np.log10(radio["data_rate_bps"])
        impl = val(data["losses"]["implementation_db"])
        margin = cn0 - rate_db - radio["required_ebn0_db"] - impl
        state = "fail" if margin < 0 else ("ok" if margin >= pol["link_margin_db"] else "low")
        rows = [
            [T("link.row_station"), Loc(station["name"]), T("confidence.assumed")],
            [T("link.row_frequency"), Num(f, 1, "MHz"), T("link.src_placeholder")],
            [T("link.row_eirp"), Num(eirp, 1, "dBW"), ""],
            [T("link.row_range"), Num(rng, 0, "km"), T("link.src_geometry", h=Num(h, 0), el=Num(el_min, 0))],
            [T("link.row_fspl"), Num(fspl, 1, "dB"), ""],
            [T("link.row_path"), Num(path, 1, "dB"), T("link.src_losses")],
            [T("link.row_gt"), Num(g_t, 1, "dB/K"), ""],
            [T("link.row_cn0"), Num(cn0, 1, "dBHz"), ""],
            [T("link.row_rate"), Join([Num(radio["data_rate_bps"], 0, "bit/s"), Num(rate_db, 1, "dBHz")]), ""],
            [T("link.row_ebn0"), Num(radio["required_ebn0_db"], 1, "dB"), T("confidence.assumed")],
            [T("link.row_impl"), Num(impl, 1, "dB"), T("confidence.assumed")],
            [T("link.row_margin"), Num(margin, 1, "dB"), T("link.src_margin", policy=Num(pol["link_margin_db"], 1))],
            [T("common.status"), status(state), ""],
        ]
        doc.table(["col.quantity_name", "col.value", "col.source"], rows)
        if link.get("overridden"):
            doc.p("link.overridden", keys=", ".join(link["overridden"]))
        else:
            doc.p("link.reference_radio")
        # margin against elevation, from the envelope table
        env = Envelope.load("link", root)
        delta = margin - (env.lookup("cn0_dbhz", link_case=link["case"], altitude_km=h, elevation_deg=el_min) - rate_db - radio["required_ebn0_db"] - impl)
        els = env.axes["elevation_deg"].values
        by_el = {el: env.lookup("cn0_dbhz", link_case=link["case"], altitude_km=h, elevation_deg=el) + delta - rate_db - radio["required_ebn0_db"] - impl for el in els}
        doc.blocks.append(("table", [T("col.elevation")] + [Num(e, 0) for e in els], [[T("link.row_margin_db")] + [Num(by_el[e], 1) for e in els]]))
        doc.data["links"].append({"id": link["id"], "band": link["band"], "direction": link["direction"], "station_class": link["station"],
                                  "frequency_mhz": f, "eirp_dbw": eirp, "slant_range_km": rng, "free_space_loss_db": fspl, "path_losses_db": path,
                                  "g_over_t_db_k": g_t, "cn0_dbhz": cn0, "data_rate_bps": radio["data_rate_bps"], "required_ebn0_db": radio["required_ebn0_db"],
                                  "implementation_loss_db": impl, "margin_db": margin, "margin_by_elevation_db": {str(k): v for k, v in by_el.items()},
                                  "overridden": link.get("overridden", []), "status": state})
    doc.p("link.frequencies")
    return doc


# ---------------------------------------------------------------------------------------------
def contact_time_s_per_day(altitude_km: float, inclination_deg: float, latitude_deg: float, min_elevation_deg: float,
                           days: float = 12.0, dt_s: float = 10.0) -> float:
    """Mean daily time above the minimum elevation for one station, from a circular-orbit ground track.

    Two-body motion on a rotating spherical Earth, averaged over ``days`` and over eight starting nodes.
    """
    r = RE_KM + altitude_km
    n = np.sqrt(MU_KM3_S2 / r**3)
    tt = np.arange(0.0, days * 86400.0, dt_s)
    inc = np.radians(inclination_deg)
    el = np.radians(min_elevation_deg)
    gamma_max = np.arccos(RE_KM * np.cos(el) / r) - el       # Earth central angle at the minimum elevation
    lat = np.radians(latitude_deg)
    total = 0.0
    nodes = np.linspace(0.0, 2 * np.pi, 8, endpoint=False)
    u = n * tt
    for node in nodes:
        x = np.cos(u) * np.cos(node) - np.sin(u) * np.cos(inc) * np.sin(node)
        y = np.cos(u) * np.sin(node) + np.sin(u) * np.cos(inc) * np.cos(node)
        z = np.sin(u) * np.sin(inc)
        lon = EARTH_RATE_RAD_S * tt
        sx, sy, sz = np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)
        cosg = x * sx + y * sy + z * sz
        total += np.count_nonzero(cosg >= np.cos(gamma_max)) * dt_s
    return float(total / len(nodes) / days)


def data_budget(design: ResolvedDesign, results: dict, root=None) -> Doc:
    doc = Doc("data_budget", T("data.title"), design=design)
    pol = policy(root)
    d = design.data
    h = design.orbit.get("altitude_km")
    inc = results["orbit"].values.get("inclination_deg")
    el_min = float(design.ground.get("min_elevation_deg", 10.0))
    lat = design.ground.get("latitude_deg")
    lat_conf = "assumed"
    if lat is None:
        lat = next((g["latitude_deg"] for g in design.ground_stations if g.get("latitude_deg") is not None), None)
    payload = d.get("payload_mbit_per_day")
    hk = d.get("housekeeping_bps")
    generated = None if payload is None or hk is None else payload + hk * 86400.0 / 1e6
    link_id = d.get("downlink")
    link = next((x for x in link_model.mission_links(design, root) if x["id"] == link_id and x["direction"] == "downlink"), None)
    rate = link["radio"]["data_rate_bps"] if link and link.get("radio") else None
    contact = None
    if h is not None and inc is not None and lat is not None:
        contact = contact_time_s_per_day(h, inc, lat, el_min)
    efficiency = float(d.get("protocol_efficiency", 0.8))
    capacity = None if rate is None or contact is None else rate * contact * efficiency / 1e6
    margin = None if capacity is None or not generated else capacity / generated - 1.0
    state = "unknown" if margin is None else ("fail" if margin < 0 else ("ok" if margin >= pol["data_margin"] else "low"))
    doc.p("data.intro")
    doc.table(["col.quantity_name", "col.value", "col.source"], [
        [T("data.row_payload"), Num(payload, 1, "Mbit"), T("power.src_engineering")],
        [T("data.row_hk"), Num(hk, 0, "bit/s"), T("power.src_engineering")],
        [T("data.row_generated"), Num(generated, 1, "Mbit"), ""],
        [T("data.row_station"), Num(lat, 1, "°"), T("data.src_station", el=Num(el_min, 0))],
        [T("data.row_contact"), Num(None if contact is None else contact / 60.0, 1, "min"), T("data.src_contact")],
        [T("data.row_rate"), Num(rate, 0, "bit/s"), T("data.src_link", link=link_id or "-")],
        [T("data.row_efficiency"), Num(efficiency, 2), conf(lat_conf)],
        [T("data.row_capacity"), Num(capacity, 1, "Mbit"), ""],
        [T("data.row_margin"), Num(None if margin is None else 100 * margin, 0, "%"), T("mass.src_margin", policy=Num(100 * pol["data_margin"], 0, "%"))],
        [T("common.status"), status(state), ""],
    ])
    doc.p("data.note")
    if state == "unknown":
        doc.p("data.unknown")
    doc.data.update({"payload_mbit_per_day": payload, "housekeeping_bps": hk, "generated_mbit_per_day": generated, "station_latitude_deg": lat,
                     "min_elevation_deg": el_min, "contact_s_per_day": contact, "downlink": link_id, "data_rate_bps": rate,
                     "protocol_efficiency": efficiency, "capacity_mbit_per_day": capacity, "margin": margin, "margin_policy_value": pol["data_margin"], "status": state})
    return doc
