"""Link envelope: carrier-to-noise density against elevation for UHF and S band and stated ground station classes.

Model
-----
* Slant range of a circular orbit at elevation ``el``:
  ``d = sqrt((Re + h)^2 - Re^2 cos^2 el) - Re sin el``.
* Free-space loss ``20 log10(4 pi d / lambda)``.
* ``C/N0 = EIRP - losses + G/T + 228.6`` in dB-Hz, with G/T of the receiving end from its antenna gain,
  line loss and system noise temperature. A dish gain is ``eta (pi D / lambda)^2``.
* Losses: atmosphere (zenith value over the sine of the elevation, capped), ionosphere, polarisation, pointing.
* Margin: ``C/N0 - 10 log10(bit rate) - required Eb/N0 - implementation loss``.

The table holds C/N0 for the reference radios of ``data/envelope/inputs/link.yaml``. A mission with another
transmit power, antenna gain, data rate or required Eb/N0 is handled in the lookup by the difference in dB.
"""

from __future__ import annotations

import numpy as np

from . import orbit
from .common import RE_KM, AnalysisResult, Assumption, Axis, Check, Envelope, OutsideGrid, build_envelope, conf, inputs, margin_status, val
from .i18n import t

ID = "link"
C_KM_S = 299792.458


def slant_range_km(altitude_km, elevation_deg) -> np.ndarray:
    el = np.radians(np.asarray(elevation_deg, dtype=float))
    r = RE_KM + np.asarray(altitude_km, dtype=float)
    return np.sqrt(r**2 - (RE_KM * np.cos(el)) ** 2) - RE_KM * np.sin(el)


def free_space_loss_db(distance_km, frequency_mhz) -> np.ndarray:
    return 20.0 * np.log10(4.0 * np.pi * np.asarray(distance_km, dtype=float) * 1e3 * np.asarray(frequency_mhz, dtype=float) * 1e6 / (C_KM_S * 1e3))


def dish_gain_dbi(diameter_m: float, frequency_mhz: float, efficiency: float) -> float:
    wavelength = C_KM_S * 1e3 / (frequency_mhz * 1e6)
    return float(10.0 * np.log10(efficiency * (np.pi * diameter_m / wavelength) ** 2))


def station_gain_dbi(station: dict, frequency_mhz: float) -> float:
    if "antenna_gain_dbi" in station:
        return float(val(station["antenna_gain_dbi"]))
    return dish_gain_dbi(val(station["dish_diameter_m"]), frequency_mhz, val(station["aperture_efficiency"]))


def path_losses_db(band: str, elevation_deg, data: dict) -> np.ndarray:
    L = data["losses"]
    el = np.radians(np.asarray(elevation_deg, dtype=float))
    atmosphere = np.minimum(L["atmosphere_zenith_db"][band] / np.sin(el), 3.0)
    return atmosphere + L["ionosphere_db"][band] + L["polarisation_db"][band] + L["pointing_db"][band]


def cn0_dbhz(case: dict, altitude_km, elevation_deg, data: dict) -> np.ndarray:
    """C/N0 of one link case with its reference radio."""
    radio = data["reference_radios"][case["radio"]]
    station = data["station_classes"][case["station"]]
    band = radio["band"]
    f = data["bands"][band]["frequency_mhz"]
    g_station = station_gain_dbi(station, f)
    loss = free_space_loss_db(slant_range_km(altitude_km, elevation_deg), f) + path_losses_db(band, elevation_deg, data)
    if radio["direction"] == "downlink":
        eirp = val(radio["tx_power_dbw"]) + val(radio["antenna_gain_dbi"]) - val(radio["line_loss_db"])
        g_over_t = g_station - val(station["line_loss_db"]) - 10.0 * np.log10(val(station["system_noise_k"]))
    else:
        eirp = val(station["tx_power_dbw"]) + g_station - val(station["line_loss_db"])
        g_over_t = val(radio["antenna_gain_dbi"]) - val(radio["line_loss_db"]) - 10.0 * np.log10(val(radio["system_noise_k"]))
    return eirp - loss + g_over_t - data["boltzmann_dbw_k_hz"]


def reference_margin_db(case: dict, cn0, data: dict) -> np.ndarray:
    radio = data["reference_radios"][case["radio"]]
    return cn0 - 10.0 * np.log10(val(radio["data_rate_bps"])) - val(radio["required_ebn0_db"]) - val(data["losses"]["implementation_db"])


def assumptions(root=None) -> list[dict]:
    d = inputs("link", root)
    items = [Assumption("geometry", confidence="assumed"), Assumption("losses", d["losses"]["polarisation_db"], "dB", "assumed"),
             Assumption("implementation", val(d["losses"]["implementation_db"]), "dB", "assumed"),
             Assumption("frequencies", {b: v["frequency_mhz"] for b, v in d["bands"].items()}, "MHz", "assumed")]
    out = [a.as_dict(t.both(f"assume.link.{a.id}")) for a in items]
    for sid, st in d["station_classes"].items():
        figures = {k: val(v) for k, v in st.items() if k not in ("band", "name")}
        out.append(Assumption(f"station.{sid}", figures, "", "assumed").as_dict(st["name"]))
    for rid, radio in d["reference_radios"].items():
        figures = {k: val(v) for k, v in radio.items() if k not in ("band", "direction")}
        worst = "assumed" if any(conf(v, "assumed") == "assumed" for k, v in radio.items() if isinstance(v, dict)) else "extracted"
        sources = "; ".join(v["source"]["title"] for v in radio.values() if isinstance(v, dict) and "source" in v)
        out.append(Assumption(f"radio.{rid}", figures, "", worst, sources or None).as_dict(t.both("assume.link.radio", radio=rid)))
    return out


def run_grid(root=None) -> dict:
    d = inputs("link", root)
    cases = d["link_cases"]
    alts = orbit.ALTITUDES_KM
    els = list(d["elevations_deg"])
    A, E = np.meshgrid(alts, els, indexing="ij")
    cn0 = np.stack([cn0_dbhz(c, A, E, d) for c in cases])
    margin = np.stack([reference_margin_db(c, cn0[i], d) for i, c in enumerate(cases)])
    rng = slant_range_km(A, E)
    axes3 = ["link_case", "altitude_km", "elevation_deg"]
    tables = {
        "cn0_dbhz": {"axes": axes3, "unit": "dBHz", "description": t.both("table.link.cn0_dbhz"), "values": cn0},
        "reference_margin_db": {"axes": axes3, "unit": "dB", "description": t.both("table.link.reference_margin_db"), "values": margin},
        "slant_range_km": {"axes": ["altitude_km", "elevation_deg"], "unit": "km", "description": t.both("table.link.slant_range_km"), "values": rng},
    }
    axes = [Axis("link_case", [c["id"] for c in cases]), Axis("altitude_km", alts, "km"), Axis("elevation_deg", els, "deg")]
    return build_envelope(ID, t.both("title.link"), t.both("model.link"), axes, tables, assumptions(root), __name__,
                          second_check=t.both("second_check.link"))


def _band_key(band: str | None) -> str | None:
    if not band:
        return None
    b = band.strip().lower()
    return {"uhf": "uhf", "s": "s", "s-band": "s", "sband": "s"}.get(b)


def mission_links(design, root=None) -> list[dict]:
    """Expand the mission's radio plan into one entry per direction with its grid case and radio settings."""
    d = inputs("link", root)
    out = []
    for entry in design.radio_plan:
        band = _band_key(entry.get("band"))
        directions = ["downlink", "uplink"] if entry["direction"] == "both" else [entry["direction"]]
        for direction in directions:
            item = {"id": entry["id"], "band": entry.get("band"), "direction": direction, "case": None, "radio": None}
            ref_id = None if band is None else f"{band}_{'down' if direction == 'downlink' else 'up'}"
            if ref_id in d["reference_radios"]:
                station = (design.ground.get("station_class") or {}).get(band) or (design.ground.get("station_class") or {}).get(band.upper())
                candidates = [c for c in d["link_cases"] if c["radio"] == ref_id and (station is None or c["station"] == station)]
                if candidates:
                    item["case"] = candidates[0]["id"]
                    item["station"] = candidates[0]["station"]
                    item["station_assumed"] = station is None
                # mission radio settings override the reference, key by key
                radio = {k: val(v) for k, v in d["reference_radios"][ref_id].items() if k not in ("band", "direction")}
                reference = dict(radio)
                override = (design.radios.get(entry["id"]) or design.radios.get(band) or {}).get(direction, {})
                radio.update({k: val(v) for k, v in override.items()})
                item["radio"], item["reference"], item["overridden"] = radio, reference, sorted(override)
            out.append(item)
    return out


def lookup(design, root=None, policy: dict | None = None) -> AnalysisResult:
    """Margin of each radio link of the mission at the minimum elevation, and the elevation above which it closes."""
    res = AnalysisResult(ID)
    env = Envelope.load(ID, root)
    d = inputs("link", root)
    policy = policy or inputs("margin_policy", root)
    need_db = float(policy["link_margin_db"])
    h = design.orbit.get("altitude_km")
    if h is None:
        res.inside = False
        res.need("need.orbit_altitude")
        return res
    el_min = float(design.ground.get("min_elevation_deg", 10.0))
    els = env.axes["elevation_deg"].values
    res.values["min_elevation_deg"] = el_min
    res.values["links"] = []
    if not design.radio_plan:
        res.need("need.link_no_plan")
    for link in mission_links(design, root):
        params = {"link": link["id"], "direction": link["direction"], "band": link["band"] or "?"}
        if link["case"] is None:
            res.inside = False
            res.outside.append({"axis": "link_case", "value": f"{link['band']} {link['direction']}", "grid": env.axes["link_case"].values})
            res.checks.append(Check("check.link.margin", status="needs_analysis", params=params))
            res.need("need.link_outside", link=link["id"], band=link["band"] or "?", direction=link["direction"])
            continue
        radio, ref = link["radio"], link["reference"]

        def delta() -> float:
            dd = 0.0
            for key in ("tx_power_dbw", "antenna_gain_dbi"):
                if key in radio:
                    dd += radio[key] - ref[key]
            if "line_loss_db" in radio:
                dd -= radio["line_loss_db"] - ref["line_loss_db"]
            if "system_noise_k" in radio:
                dd -= 10.0 * np.log10(radio["system_noise_k"] / ref["system_noise_k"])
            return dd

        try:
            def margin_at(el: float) -> float:
                cn0 = env.lookup("cn0_dbhz", link_case=link["case"], altitude_km=h, elevation_deg=el) + delta()
                return cn0 - 10.0 * np.log10(radio["data_rate_bps"]) - radio["required_ebn0_db"] - val(d["losses"]["implementation_db"])

            m = margin_at(el_min)
            closes = next((el for el in els if margin_at(el) >= need_db), None)
        except OutsideGrid as exc:
            res.add_outside(exc)
            res.need("need.link_grid", axis=exc.axis, value=str(exc.value))
            continue
        params.update(station=link["station"], rate=radio["data_rate_bps"], el=el_min, closes=closes if closes is not None else "-")
        res.checks.append(Check("check.link.margin", m, "dB", limit=need_db, margin=m - need_db, margin_unit="dB",
                                status=margin_status(m, need_db), confidence="assumed", params=params,
                                note_key="note.link.station_assumed" if link.get("station_assumed") else None))
        res.values["links"].append({"id": link["id"], "direction": link["direction"], "band": link["band"], "case": link["case"],
                                    "station": link["station"], "margin_db": m, "closes_above_deg": closes,
                                    "data_rate_bps": radio["data_rate_bps"], "overridden": link["overridden"]})
    return res
