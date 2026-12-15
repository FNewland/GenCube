"""Power envelope: orbit-average generation per panel layout, eclipse energy and battery depth of discharge.

Model
-----
* Each body face carries a number of cells; a face at normal incidence gives
  ``cells x cell power x loss factors``. A face turned away from the Sun gives nothing; albedo is not credited.
* Sun direction in the orbit frame (zenith, along-track, orbit normal) at orbit angle ``theta`` from
  orbit noon: ``(cos b cos th, -cos b sin th, sin b)`` with ``b`` the beta angle. The spacecraft is
  eclipsed where ``cos b cos th < -sqrt(1 - (Re/r)^2)``.
* Attitudes: ``tumbling`` (every orientation equally likely: a flat face averages one quarter of its
  normal-incidence power in sunlight); ``nadir`` (+Z to zenith, +X along the velocity, +Y along the
  orbit normal, with a yaw flip so that the better-populated Y face stays on the Sun side); ``sun_pointing`` (the layout's sun face held normal to the Sun in sunlight).
* Orbit-average generation is the integral over one orbit divided by the period. The table keeps the
  least favourable day of the year (``gen_min_w``) and the yearly mean (``gen_mean_w``).
* Battery: energy drawn in the longest eclipse is ``load x eclipse time / discharge efficiency``;
  depth of discharge is that energy over the pack capacity.
"""

from __future__ import annotations

import numpy as np

from . import orbit
from .common import RE_KM, AnalysisResult, Assumption, Axis, Check, Envelope, OutsideGrid, build_envelope, conf, inputs, margin_status, val
from .i18n import t

ID = "power"
FACES = ["+X", "-X", "+Y", "-Y", "+Z", "-Z"]
#: face normals in the orbit frame (zenith, along-track, orbit normal) for the nadir attitude
NADIR_NORMALS = {"+Z": (1, 0, 0), "-Z": (-1, 0, 0), "+X": (0, 1, 0), "-X": (0, -1, 0), "+Y": (0, 0, 1), "-Y": (0, 0, -1)}
LOAD_AXIS_W = [0.5, 1.0, 2.0, 3.0, 5.0, 8.0, 12.0, 20.0, 30.0, 45.0]
_THETA = (np.arange(720) + 0.5) * 2.0 * np.pi / 720


def loss_factor(root=None) -> float:
    losses = inputs("power", root)["losses"]
    return float(np.prod([val(v) for v in losses.values()]))


def face_power_w(size: str, layout: str, root=None) -> dict[str, float] | None:
    """Normal-incidence power of each face in watts, or None when the layout is not defined for the size."""
    data = inputs("power", root)
    entry = data["layouts"].get(size, {}).get(layout)
    if entry is None:
        return None
    per_cell = val(data["cell"]["power_w"]) * loss_factor(root)
    return {face: entry["cells"].get(face, 0) * per_cell for face in FACES}


def sunlit(beta_deg: np.ndarray, altitude_km: float, theta: np.ndarray = _THETA) -> tuple[np.ndarray, np.ndarray]:
    """Sun vectors (n_beta, n_theta, 3) in the orbit frame and the sunlit mask (n_beta, n_theta)."""
    b = np.radians(np.atleast_1d(beta_deg))[:, None]
    s = np.stack([np.cos(b) * np.cos(theta), -np.cos(b) * np.sin(theta), np.sin(b) * np.ones_like(theta)], axis=-1)
    limit = -np.sqrt(1.0 - (RE_KM / (RE_KM + altitude_km)) ** 2)
    return s, s[..., 0] >= limit


def orbit_average_generation(face_w: dict[str, float], attitude: str, beta_deg, altitude_km: float, sun_face: str = "+X") -> np.ndarray:
    """Orbit-average generation in watts for each beta angle given."""
    s, lit = sunlit(beta_deg, altitude_km)
    if attitude == "tumbling":
        return sum(face_w.values()) / 4.0 * lit.mean(axis=1)
    if attitude == "sun_pointing":
        return face_w[sun_face] * lit.mean(axis=1)
    if attitude == "nadir":
        best = None
        for flip in (1.0, -1.0):   # yaw flip: the better-populated Y face is kept on the Sun side of the orbit plane
            total = np.zeros(lit.shape)
            for face, normal in NADIR_NORMALS.items():
                n = np.array(normal, dtype=float)
                if face[1] in "XY":
                    n = n * flip
                total += face_w[face] * np.clip(s @ n, 0.0, None)
            avg = (total * lit).mean(axis=1)
            best = avg if best is None else np.maximum(best, avg)
        return best
    raise ValueError(f"unknown attitude {attitude!r}")


def tumbling_factor_monte_carlo(samples: int = 200000, seed: int = 1) -> float:
    """Mean of max(n.s, 0) over random orientations: the closed form is 1/4 (second check)."""
    rng = np.random.default_rng(seed)
    v = rng.normal(size=(samples, 3))
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    return float(np.clip(v[:, 0], 0.0, None).mean())


def assumptions(root=None) -> list[dict]:
    data = inputs("power", root)
    b = data["battery"]
    items = [
        Assumption("cell_power", val(data["cell"]["power_w"]), "W", conf(data["cell"]["power_w"]), data["cell"]["power_w"]["source"]["title"]),
        Assumption("cells_per_u", val(data["cell"]["cells_per_u_face"]), "", conf(data["cell"]["cells_per_u_face"])),
        Assumption("loss_temperature", val(data["losses"]["temperature"]), "", "assumed"),
        Assumption("loss_conversion", val(data["losses"]["conversion"]), "", "assumed"),
        Assumption("loss_ageing", val(data["losses"]["ageing_and_mismatch"]), "", "assumed"),
        Assumption("no_albedo", confidence="assumed"),
        Assumption("no_shadowing", confidence="assumed"),
        Assumption("attitudes", confidence="assumed"),
        Assumption("discharge_efficiency", val(b["discharge_efficiency"]), "", "assumed"),
        Assumption("dod_limit", val(b["dod_limit"]), "", "assumed"),
        Assumption("bus_voltage", [b["bus_voltage_v"]["min"], b["bus_voltage_v"]["max"]], "V", "confirmed", b["bus_voltage_v"]["source"]["title"]),
        Assumption("gc_b_battery", confidence="assumed"),
    ]
    return [a.as_dict(t.both(f"assume.power.{a.id}")) for a in items]


def run_grid(root=None) -> dict:
    data = inputs("power", root)
    sizes = list(data["layouts"])
    layouts = ["body", "deployable"]
    attitudes = list(data["attitudes"])
    cases = list(orbit.CASES)
    alts = orbit.ALTITUDES_KM
    shape = (len(sizes), len(layouts), len(attitudes), len(cases), len(alts))
    gen_min = np.full(shape, np.nan)
    gen_mean = np.full(shape, np.nan)
    betas = {(c, h): orbit.beta_samples(c, h) for c in cases for h in alts}
    for si, size in enumerate(sizes):
        for li, layout in enumerate(layouts):
            fw = face_power_w(size, layout, root)
            if fw is None:
                continue
            sun_face = data["layouts"][size][layout]["sun_face"]
            for ai, att in enumerate(attitudes):
                for ci, case in enumerate(cases):
                    for hi, h in enumerate(alts):
                        g = orbit_average_generation(fw, att, betas[(case, h)], h, sun_face)
                        gen_min[si, li, ai, ci, hi] = g.min()
                        gen_mean[si, li, ai, ci, hi] = g.mean()
    # battery tables
    eff = val(data["battery"]["discharge_efficiency"])
    caps = list(val(data["battery"]["capacities_wh"]))
    ecl_h = np.zeros((len(cases), len(alts)))
    for ci, case in enumerate(cases):
        for hi, h in enumerate(alts):
            ecl_h[ci, hi] = orbit.eclipse_fraction(h, betas[(case, h)]).max() * orbit.period_s(h) / 3600.0
    energy = ecl_h[:, :, None] * np.array(LOAD_AXIS_W)[None, None, :] / eff
    dod = energy[..., None] / np.array(caps)[None, None, None, :]
    gen_axes = ["size", "layout", "attitude", "orbit_case", "altitude_km"]
    tables = {
        "gen_min_w": {"axes": gen_axes, "unit": "W", "description": t.both("table.power.gen_min_w"), "values": gen_min},
        "gen_mean_w": {"axes": gen_axes, "unit": "W", "description": t.both("table.power.gen_mean_w"), "values": gen_mean},
        "eclipse_energy_wh": {"axes": ["orbit_case", "altitude_km", "load_w"], "unit": "Wh", "description": t.both("table.power.eclipse_energy_wh"), "values": energy},
        "dod": {"axes": ["orbit_case", "altitude_km", "load_w", "capacity_wh"], "unit": "1", "description": t.both("table.power.dod"), "values": dod},
    }
    axes = [Axis("size", sizes), Axis("layout", layouts), Axis("attitude", attitudes), Axis("orbit_case", cases),
            Axis("altitude_km", alts, "km"), Axis("load_w", LOAD_AXIS_W, "W"), Axis("capacity_wh", caps, "Wh")]
    return build_envelope(ID, t.both("title.power"), t.both("model.power"), axes, tables, assumptions(root), __name__,
                          second_check=t.both("second_check.power"))


def lookup(design, root=None, policy: dict | None = None, heater_w: dict | None = None) -> AnalysisResult:
    """Generation margin, eclipse energy, depth of discharge and battery bus current for one design.

    Loads carry the contingency of the margin policy. ``heater_w`` is the heater power per class T3 part from the
    thermal lookup; it is added to the eclipse load. A design with a class T3 part and no heater figure gives unknown.
    """
    res = AnalysisResult(ID)
    env = Envelope.load(ID, root)
    data = inputs("power", root)
    policy = policy or inputs("margin_policy", root)
    case, reason = orbit.orbit_case(design.orbit)
    h = design.orbit.get("altitude_km")
    if case is None or h is None:
        res.no_table_entry(reason or "need.orbit_altitude")
        return res
    load, unknown = design.orbit_average_power()
    res.values["orbit_average_load_w"] = load
    res.values["unknown_power"] = unknown
    if unknown:
        res.need("need.power_unknown", items=", ".join(unknown))
    margin_policy = float(policy["power_system_margin"])
    table = policy["contingency_by_confidence"]
    load_cont = design.orbit_average_power_with_contingency(table)
    res.values["orbit_average_load_with_contingency_w"] = load_cont

    # generation
    layout, attitude = design.panel_layout, design.attitude
    if layout is None or attitude is None:
        res.checks.append(Check("check.power.generation", status="unknown", note_key="note.power.no_layout"))
        res.need("need.power_layout")
    else:
        try:
            gen_min = env.lookup("gen_min_w", size=design.size, layout=layout, attitude=attitude, orbit_case=case, altitude_km=h)
            gen_mean = env.lookup("gen_mean_w", size=design.size, layout=layout, attitude=attitude, orbit_case=case, altitude_km=h)
            if gen_min != gen_min:   # NaN: the layout is not defined for this size
                raise OutsideGrid("layout", f"{design.size}/{layout}", list(data["layouts"].get(design.size, {})))
            res.values.update(gen_min_w=gen_min, gen_mean_w=gen_mean)
            if load is None:
                res.checks.append(Check("check.power.generation", gen_min, "W", status="unknown", note_key="note.power.no_duty"))
            else:
                margin = gen_min / load_cont - 1.0 if load_cont > 0 else None
                status = "unknown" if unknown else margin_status(margin, margin_policy)
                res.checks.append(Check("check.power.generation", gen_min, "W", limit=load_cont, margin=None if margin is None else 100 * margin,
                                        margin_unit="%", status=status, params={"policy": 100 * margin_policy, "layout": layout, "attitude": attitude}))
        except OutsideGrid as exc:
            res.add_outside(exc)
            res.need("need.power_outside", axis=exc.axis, value=str(exc.value))

    # eclipse energy and depth of discharge
    eclipse_basic, eclipse_cont, eclipse_unknown = load, load_cont, list(unknown)
    if design.eclipse_mode and design.eclipse_mode in design.modes:
        eclipse_basic, eclipse_unknown = design.mode_power(design.eclipse_mode)
        eclipse_cont, _ = design.mode_power_with_contingency(design.eclipse_mode, table)
    t3 = [p.designator for p in design.parts if p.thermal_class == "T3"]
    heater_missing = [d for d in t3 if heater_w is None or d not in heater_w]
    heater = sum(float(v) for v in (heater_w or {}).values())
    eclipse_load = None if eclipse_cont is None else eclipse_cont + heater
    # the load used for the eclipse checks: with contingency, plus the heater of each class T3 part
    res.values.update(eclipse_load_w=eclipse_load, eclipse_load_basic_w=eclipse_basic, eclipse_load_with_contingency_w=eclipse_cont,
                      eclipse_heater_w=heater, eclipse_heater_missing=heater_missing, eclipse_unknown_power=eclipse_unknown)
    eclipse_incomplete = bool(eclipse_unknown or heater_missing)
    if heater_missing:
        res.need("need.power_heater", items=", ".join(heater_missing))
    cap = design.battery_wh.value
    if eclipse_load is None:
        res.checks.append(Check("check.power.dod", status="unknown", note_key="note.power.no_duty"))
    else:
        try:
            x = min(max(eclipse_load, LOAD_AXIS_W[0]), 1e9)
            energy = env.lookup("eclipse_energy_wh", orbit_case=case, altitude_km=h, load_w=x) * (eclipse_load / x)
            res.values["eclipse_energy_wh"] = energy
            res.checks.append(Check("check.power.eclipse_energy", energy, "Wh", status="unknown" if eclipse_incomplete else "ok",
                                    params={"basic": round(eclipse_basic, 2), "cont": round(eclipse_cont, 2), "heater": round(heater, 2),
                                            "total": round(eclipse_load, 2)},
                                    note_key="note.power.eclipse_lower_bound" if eclipse_incomplete else "note.power.eclipse_load"))
            if cap is None:
                res.checks.append(Check("check.power.dod", status="unknown", note_key="note.power.no_battery"))
                res.need("need.power_battery")
            else:
                if design.profile != "GC-A":
                    res.need("need.power_gc_b_battery")
                dod = energy / cap
                limit = float(policy["dod_limit"])
                grid = env.axes["capacity_wh"].values
                inside = grid[0] <= cap <= grid[-1]
                if not inside:
                    res.add_outside(OutsideGrid("capacity_wh", cap, grid))
                status = "ok" if dod <= limit else ("low" if dod <= 2 * limit else "fail")
                res.checks.append(Check("check.power.dod", 100 * dod, "%", limit=100 * limit, margin=100 * (limit - dod), margin_unit="%",
                                        status=status if not (unknown or eclipse_incomplete) or status == "fail" else "unknown",
                                        confidence=design.battery_wh.confidence))
        except OutsideGrid as exc:
            res.add_outside(exc)
            res.need("need.power_outside", axis=exc.axis, value=str(exc.value))

    # battery bus current at the lowest bus voltage
    peak = None
    for mode in design.modes:
        p, _ = design.mode_power(mode)
        peak = p if peak is None else max(peak, p)
    pin = design.pin_current_a.value
    if peak is not None and pin is not None and design.profile == "GC-A":
        vmin = data["battery"]["bus_voltage_v"]["min"]
        current = peak / vmin
        limit = pin * val(data["battery"]["bus_pins"])
        res.checks.append(Check("check.power.bus_current", current, "A", limit=limit, margin=100 * (limit / current - 1) if current > 0 else None,
                                margin_unit="%", status="ok" if current <= limit else "fail", confidence=design.pin_current_a.confidence,
                                params={"vmin": vmin, "pins": val(data["battery"]["bus_pins"])}, note_key="note.power.bus_current"))
        res.values["peak_mode_power_w"] = peak
    return res
