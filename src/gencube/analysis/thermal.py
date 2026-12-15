"""Thermal envelope: structure sink temperature by size and orbit, then board and unit temperatures by class.

Model
-----
Sink (one node). The spacecraft is one isothermal node of mass ``m`` and specific heat ``c``. It absorbs

* direct sunlight on its mean projected area, ``alpha S A/4`` in sunlight (a convex body in random
  orientation shows one quarter of its surface);
* albedo, ``alpha S a A F max(cos psi, 0)`` with ``psi`` the angle from the subsolar point;
* Earth infrared, ``eps q_ir A F``, with ``F = (1 - sqrt(1 - (Re/r)^2)) / 2`` the fraction of each
  surface element's view filled by the Earth, averaged over orientations;
* the internal dissipation ``Q``;

and radiates ``eps sigma A T^4`` to space. The node is stepped through several orbits until the cycle
repeats. The hot case uses the hot environment and the beta angle with the shortest eclipse; the cold
case the cold environment and the longest eclipse. Each case is run for two surface property sets and
the warmer (hot) or colder (cold) result is kept.

Boards and units. A part's temperature is the sink temperature, widened by the model uncertainty,
plus its own dissipation over the conductance of its thermal class:

* T0: four corner paths (default range 0.0125 to 0.05 W/K each; 0.26 W/K as the optimistic case) plus
  radiation to the structure;
* T1: the T0 path plus one bracket;
* T2: an interface pad to a radiating face, with a power limit per unit of face area;
* T3: a battery held above its charge limit by a heater sized against the cold sink;
* T4: no standard capacity; the lookup answers that a full thermal analysis is needed.
"""

from __future__ import annotations

import numpy as np

from . import orbit
from .common import RE_KM, SIGMA, AnalysisResult, Assumption, Axis, Check, Envelope, OutsideGrid, build_envelope, conf, inputs, val
from .i18n import t

ID = "thermal"
CLASSES = ["T0", "T1", "T2"]
#: categories outside the board and unit class scheme (structure, panels, antennas, harness)
OUTSIDE_CLASSES = {"structure", "mechanical_adapter", "harness_adapter", "solar_panel", "antenna", "deployable"}


def surface_area_m2(size: str, root=None) -> float:
    x, y, z = (v / 1000.0 for v in inputs("sizes", root)["sizes"][size]["box_mm"])
    return 2.0 * (x * y + y * z + x * z)


def earth_view_factor(altitude_km: float) -> float:
    return 0.5 * (1.0 - np.sqrt(1.0 - (RE_KM / (RE_KM + altitude_km)) ** 2))


def equilibrium_temperature_k(q_w: np.ndarray | float, area_m2: float, epsilon: float) -> np.ndarray:
    return (np.asarray(q_w, dtype=float) / (epsilon * SIGMA * area_m2)) ** 0.25


def sink_cycle(area_m2, alpha, epsilon, env: dict, beta_deg, altitude_km, q_int_w, mass_kg, specific_heat: float = 900.0,
               earth: bool = True, orbits: int = 10, steps: int = 300):
    """Temperature of the one-node spacecraft over the last of ``orbits`` orbits.

    Every argument may be an array; they are broadcast against each other. ``env`` holds
    ``solar_w_m2``, ``albedo`` and ``earth_ir_w_m2`` (numbers or arrays). Returns (min, mean, max) in kelvin.
    """
    area, alpha, epsilon, beta, alt, q_int, mass, solar, albedo, ir = np.broadcast_arrays(
        *[np.asarray(x, dtype=float) for x in (area_m2, alpha, epsilon, beta_deg, altitude_km, q_int_w, mass_kg,
                                                env["solar_w_m2"], env["albedo"], env["earth_ir_w_m2"])])
    period = 2.0 * np.pi * np.sqrt((RE_KM + alt) ** 3 / orbit.MU_KM3_S2)
    dt = period / steps
    theta = (np.arange(steps) + 0.5) * 2.0 * np.pi / steps
    cos_psi = np.cos(np.radians(beta))[..., None] * np.cos(theta)
    shadow = np.sqrt(1.0 - (RE_KM / (RE_KM + alt)) ** 2)
    lit = cos_psi >= -shadow[..., None]
    F = 0.5 * (1.0 - shadow) if earth else np.zeros_like(shadow)
    q_ext = (alpha * solar * area / 4.0)[..., None] * lit
    q_ext = q_ext + (alpha * solar * albedo * area * F)[..., None] * np.clip(cos_psi, 0.0, None)
    q_ext = q_ext + (epsilon * ir * area * F)[..., None]
    k = epsilon * SIGMA * area
    T = ((q_ext.mean(axis=-1) + q_int) / k) ** 0.25
    C = mass * specific_heat
    lo = np.full(T.shape, np.inf)
    hi = np.full(T.shape, -np.inf)
    total = np.zeros(T.shape)
    for orb in range(orbits):
        last = orb == orbits - 1
        for i in range(steps):
            T = T + dt * (q_ext[..., i] + q_int - k * T**4) / C
            if last:
                lo = np.minimum(lo, T)
                hi = np.maximum(hi, T)
                total += T
    return lo, total / steps, hi


def class_conductance_w_k(thermal_class: str, case: str, root=None) -> float:
    """Part-to-sink conductance of a thermal class for one corner-path conductance case."""
    data = inputs("thermal", root)
    per_corner = data["conductance_cases"][case]["per_corner_w_k"]
    c = data["classes"]
    t0 = 4.0 * per_corner + c["T0"]["board_radiation_w_k"]
    if thermal_class == "T0":
        return t0
    if thermal_class == "T1":
        return t0 + c["T1"]["bracket_w_k"]
    if thermal_class == "T2":
        return c["T2"]["interface_dry_w_k"] if case == "measured_low" else c["T2"]["interface_w_k"]
    raise ValueError(f"class {thermal_class} has no standard conductance")


def heater_power_w(cold_sink_c: float, root=None) -> float:
    """Heater power of a class T3 battery against a cold sink, at the duty limit."""
    c = inputs("thermal", root)["classes"]["T3"]
    set_point = c["charge_limits_c"][0] + c["set_point_above_charge_limit_k"]
    return max(0.0, c["loss_w_k"] * (set_point - cold_sink_c) / c["heater_duty_limit"])


def assumptions(root=None) -> list[dict]:
    d = inputs("thermal", root)
    cc = d["conductance_cases"]
    items = [
        Assumption("one_node", confidence="assumed"),
        Assumption("tumbling_area", confidence="assumed"),
        Assumption("environment_hot", d["environment"]["hot"], "", "extracted", d["environment"]["source"]["title"]),
        Assumption("environment_cold", d["environment"]["cold"], "", "extracted", d["environment"]["source"]["title"]),
        Assumption("optical_sets", {k: [v["alpha"], v["epsilon"]] for k, v in d["optical_sets"].items()}, "", "extracted"),
        Assumption("thermal_mass", val(inputs("sizes", root)["reference_mass"]["value_kg_per_u"]), "kg/U", "assumed"),
        Assumption("specific_heat", val(d["specific_heat_j_kg_k"]), "J/kg/K", "assumed"),
        Assumption("sink_uncertainty", val(d["sink_uncertainty_k"]), "K", conf(d["sink_uncertainty_k"]), d["sink_uncertainty_k"]["source"]["title"]),
        Assumption("design_margin", val(d["design_margin_k"]), "K", conf(d["design_margin_k"]), d["design_margin_k"]["source"]["title"]),
        Assumption("allowed_rise", val(d["allowed_rise_k"]), "K", "assumed"),
        Assumption("corner_measured_low", cc["measured_low"]["per_corner_w_k"], "W/K", "extracted", cc["measured_low"]["source"]["title"]),
        Assumption("corner_measured_high", cc["measured_high"]["per_corner_w_k"], "W/K", "assumed"),
        Assumption("corner_handbook", cc["handbook"]["per_corner_w_k"], "W/K", "extracted", cc["handbook"]["source"]["title"]),
        Assumption("class_capacities", {"T0": d["classes"]["T0"]["capacity_w"], "T1": d["classes"]["T1"]["capacity_w"],
                                        "T2_per_u_face": d["classes"]["T2"]["capacity_w_per_u_face"]}, "W", "assumed",
                   "GenCube research note 11, section A6 (synthesis)"),
        Assumption("t3_heater", {"loss_w_k": d["classes"]["T3"]["loss_w_k"], "duty_limit": d["classes"]["T3"]["heater_duty_limit"]}, "", "assumed"),
        Assumption("no_gradients", confidence="assumed"),
    ]
    return [a.as_dict(t.both(f"assume.thermal.{a.id}")) for a in items]


def run_grid(root=None) -> dict:
    d = inputs("thermal", root)
    sizes_data = inputs("sizes", root)
    sizes = list(sizes_data["sizes"])
    cases = list(orbit.CASES)
    alts = orbit.ALTITUDES_KM
    q_axis = list(d["dissipation_axis_w"])
    c_p = val(d["specific_heat_j_kg_k"])
    # broadcast shape: size, case, altitude, optical set, dissipation
    area = np.array([surface_area_m2(s, root) for s in sizes])[:, None, None, None, None]
    mass = np.array([sizes_data["sizes"][s]["u"] * val(sizes_data["reference_mass"]["value_kg_per_u"]) for s in sizes])[:, None, None, None, None]
    alt = np.array(alts)[None, None, :, None, None]
    alpha = np.array([o["alpha"] for o in d["optical_sets"].values()])[None, None, None, :, None]
    eps = np.array([o["epsilon"] for o in d["optical_sets"].values()])[None, None, None, :, None]
    q = np.array(q_axis)[None, None, None, None, :]
    beta_hot = np.zeros((len(cases), len(alts)))
    beta_cold = np.zeros((len(cases), len(alts)))
    for ci, case in enumerate(cases):
        for hi_, h in enumerate(alts):
            beta = np.abs(orbit.beta_samples(case, h))
            frac = orbit.eclipse_fraction(h, beta)
            beta_hot[ci, hi_] = beta[np.argmin(frac)] if frac.min() < frac.max() else beta.max()
            beta_cold[ci, hi_] = beta[np.argmax(frac)]
    _, mean, mx = sink_cycle(area, alpha, eps, d["environment"]["hot"], beta_hot[None, :, :, None, None], alt, q, mass, c_p)
    hot_max = mx.max(axis=3) - 273.15
    hot_mean = mean.max(axis=3) - 273.15
    mn, mean, _ = sink_cycle(area, alpha, eps, d["environment"]["cold"], beta_cold[None, :, :, None, None], alt, q, mass, c_p)
    cold_min = mn.min(axis=3) - 273.15
    cold_mean = mean.min(axis=3) - 273.15
    cond_cases = list(d["conductance_cases"])
    cond = np.array([[class_conductance_w_k(c, k, root) for k in cond_cases] for c in CLASSES])
    capacity = cond * val(d["allowed_rise_k"])
    sink_axes = ["size", "orbit_case", "altitude_km", "dissipation_w"]
    tables = {
        "sink_hot_max_c": {"axes": sink_axes, "unit": "degC", "description": t.both("table.thermal.sink_hot_max_c"), "values": hot_max},
        "sink_hot_mean_c": {"axes": sink_axes, "unit": "degC", "description": t.both("table.thermal.sink_hot_mean_c"), "values": hot_mean},
        "sink_cold_min_c": {"axes": sink_axes, "unit": "degC", "description": t.both("table.thermal.sink_cold_min_c"), "values": cold_min},
        "sink_cold_mean_c": {"axes": sink_axes, "unit": "degC", "description": t.both("table.thermal.sink_cold_mean_c"), "values": cold_mean},
        "class_conductance_w_k": {"axes": ["thermal_class", "conductance_case"], "unit": "W/K", "description": t.both("table.thermal.class_conductance_w_k"), "values": cond},
        "class_power_at_allowed_rise_w": {"axes": ["thermal_class", "conductance_case"], "unit": "W", "description": t.both("table.thermal.class_power_at_allowed_rise_w"), "values": capacity},
    }
    axes = [Axis("size", sizes), Axis("orbit_case", cases), Axis("altitude_km", alts, "km"), Axis("dissipation_w", q_axis, "W"),
            Axis("thermal_class", CLASSES), Axis("conductance_case", cond_cases)]
    return build_envelope(ID, t.both("title.thermal"), t.both("model.thermal"), axes, tables, assumptions(root), __name__,
                          second_check=t.both("second_check.thermal"))


def lookup(design, root=None) -> AnalysisResult:
    """Sink temperatures of the design's orbit and the temperature margin of each part by thermal class."""
    res = AnalysisResult(ID)
    env = Envelope.load(ID, root)
    d = inputs("thermal", root)
    case, reason = orbit.orbit_case(design.orbit)
    h = design.orbit.get("altitude_km")
    if case is None or h is None:
        res.inside = False
        res.need(reason or "need.orbit_altitude")
        return res
    # dissipation: orbit-average power in the hot case (highest mode power when duties are missing),
    # lowest mode power in the cold case; unknown power counts as zero and is reported by the power lookup
    powers = [design.mode_power(m)[0] for m in design.modes] or [0.0]
    average, _ = design.orbit_average_power()
    q_hot, q_cold = (average if average is not None else max(powers)), min(powers)
    q_grid = env.axes["dissipation_w"].values
    unc = val(d["sink_uncertainty_k"])
    margin_k = val(d["design_margin_k"])
    try:
        if q_hot > q_grid[-1]:
            raise OutsideGrid("dissipation_w", q_hot, q_grid)
        hot = env.lookup("sink_hot_max_c", size=design.size, orbit_case=case, altitude_km=h, dissipation_w=q_hot)
        cold = env.lookup("sink_cold_min_c", size=design.size, orbit_case=case, altitude_km=h, dissipation_w=q_cold)
    except OutsideGrid as exc:
        res.add_outside(exc)
        res.need("need.thermal_outside", axis=exc.axis, value=str(exc.value))
        return res
    hot_u, cold_u = hot + unc, cold - unc
    res.values.update(sink_hot_c=hot, sink_cold_c=cold, sink_hot_with_uncertainty_c=hot_u, sink_cold_with_uncertainty_c=cold_u,
                      dissipation_hot_w=q_hot, dissipation_cold_w=q_cold, uncertainty_k=unc)
    res.checks.append(Check("check.thermal.sink_hot", hot_u, "degC", status="ok", confidence="assumed", params={"raw": round(hot, 1), "unc": unc}))
    res.checks.append(Check("check.thermal.sink_cold", cold_u, "degC", status="ok", confidence="assumed", params={"raw": round(cold, 1), "unc": unc}))
    if design.attitude and design.attitude != "tumbling":
        res.need("need.thermal_gradients", attitude=design.attitude)
    classes = d["classes"]
    for part in design.parts:
        if part.category in OUTSIDE_CLASSES:
            continue
        cls = part.thermal_class
        params = {"part": part.designator, "cls": cls}
        if cls == "unknown":
            res.checks.append(Check("check.thermal.part", status="unknown", params=params, note_key="note.thermal.no_class"))
            res.need("need.thermal_class", part=part.designator)
            continue
        if cls == "T4":
            res.checks.append(Check("check.thermal.part", status="needs_analysis", params=params, note_key="note.thermal.t4"))
            res.need("need.thermal_t4", part=part.designator)
            continue
        p_avg = design.part_average_power(part)
        p_peak = max((q.value for q in part.power_w.values() if q.value is not None), default=None)
        if cls == "T3":
            heater = heater_power_w(cold_u, root)
            res.checks.append(Check("check.thermal.heater", heater, "W", status="ok", confidence="assumed",
                                    params=dict(params, raw=round(heater_power_w(cold, root), 2)), note_key="note.thermal.heater"))
            res.values.setdefault("heater_w", {})[part.designator] = heater
            limit_hot = classes["T3"]["charge_limits_c"][1]
            g_low = class_conductance_w_k("T0", "measured_low", root)
            t_hot = hot_u + (p_avg or 0.0) / g_low
            m = limit_hot - margin_k - t_hot
            status = "ok" if m >= 0 else ("low" if m + unc >= 0 else "fail")
            res.checks.append(Check("check.thermal.part_hot", t_hot, "degC", limit=limit_hot, margin=m, margin_unit="K",
                                    status=status, confidence="assumed", params=params))
            if status != "ok":
                res.need("need.thermal_margin", part=part.designator)
            continue
        if p_avg is None:
            res.checks.append(Check("check.thermal.part", status="unknown", params=params, note_key="note.thermal.no_power"))
            continue
        # capacity of the class
        if cls == "T2":
            capacity = classes["T2"]["capacity_w_per_u_face"] * (part.u_faces or 1.0)
        else:
            capacity = classes[cls]["capacity_w"]
        cap_status = "ok" if p_avg <= capacity else "needs_analysis"
        res.checks.append(Check("check.thermal.capacity", p_avg, "W", limit=capacity, margin=capacity - p_avg, margin_unit="W", status=cap_status,
                                confidence="assumed", params=params))
        if cap_status != "ok":
            res.need("need.thermal_capacity", part=part.designator, cls=cls, power=round(p_avg, 2), capacity=capacity)
        if cls == "T0" and p_peak is not None and p_peak > classes["T0"]["single_part_limit_w"]:
            res.need("need.thermal_spreading", part=part.designator)
        g_low = class_conductance_w_k(cls, "measured_low", root)
        g_high = class_conductance_w_k(cls, "measured_high", root)
        g_opt = class_conductance_w_k(cls, d["optimistic_case"], root)
        t_hot_low, t_hot_high, t_hot_opt = hot_u + p_avg / g_low, hot_u + p_avg / g_high, hot_u + p_avg / g_opt
        params = dict(params, t_low=round(t_hot_low, 1), t_high=round(t_hot_high, 1), t_opt=round(t_hot_opt, 1))
        if part.operating_c is None:
            res.checks.append(Check("check.thermal.part_hot", t_hot_low, "degC", status="unknown", confidence="assumed", params=params, note_key="note.thermal.no_range"))
            res.checks.append(Check("check.thermal.part_cold", cold_u, "degC", status="unknown", confidence="assumed", params=params, note_key="note.thermal.no_range"))
            continue
        lo, hi = part.operating_c
        m_hot = hi - margin_k - t_hot_low
        m_cold = cold_u - (lo + margin_k)
        # a margin that is negative only because of the model uncertainty is marginal: the one-node model cannot settle it
        s_hot = "ok" if m_hot >= 0 else ("low" if (m_hot + unc >= 0 or hi - margin_k - t_hot_high >= 0) else "fail")
        s_cold = "ok" if m_cold >= 0 else ("low" if m_cold + unc >= 0 else "fail")
        res.checks.append(Check("check.thermal.part_hot", t_hot_low, "degC", limit=hi, margin=m_hot, margin_unit="K",
                                status=s_hot, confidence="assumed", params=params))
        res.checks.append(Check("check.thermal.part_cold", cold_u, "degC", limit=lo, margin=m_cold, margin_unit="K",
                                status=s_cold, confidence="assumed", params=params, note_key="note.thermal.cold_unpowered"))
        if s_hot != "ok" or s_cold != "ok":
            res.need("need.thermal_margin", part=part.designator)
    return res
