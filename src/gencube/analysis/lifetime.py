"""Lifetime and disposal envelope: decay time of a circular orbit by altitude, ballistic coefficient and solar activity.

Model
-----
* Atmosphere: static diffusion model above 120 km. Temperature follows a Bates profile,
  ``T(z) = Tinf - (Tinf - T120) exp(-sigma zeta)`` with ``zeta`` the geopotential height above 120 km;
  each species (N2, O2, O, He) follows Walker's closed form for diffusive equilibrium in that profile.
  Solar activity enters through the exospheric temperature ``Tinf`` of three cases (low, mean, high).
* Decay of a circular orbit under drag: ``da/dt = -rho sqrt(mu a) / B`` with the ballistic coefficient
  ``B = m / (Cd A)`` in kg/m2. The lifetime from altitude ``h0`` is the integral of ``B / (rho sqrt(mu a))``
  from the re-entry altitude to ``h0``. Activity is held constant over the decay.
* Mission lookup: ``A`` is one quarter of the body surface (random tumbling, deployables not counted,
  which lengthens the predicted life), ``m`` the predicted mass with contingency.

Disposal rules are those of ISED Decision SMSE-009-26 as recorded in research note 02. The rule text
must be checked against the decision before a filing relies on this table.
"""

from __future__ import annotations

import numpy as np

from .common import AMU, G0, K_BOLTZMANN, MU_KM3_S2, RE_KM, YEAR_S, AnalysisResult, Assumption, Axis, Check, Envelope, OutsideGrid, build_envelope, inputs, val
from .i18n import t

ID = "lifetime"
ALTITUDES_KM = [400.0, 450.0, 500.0, 550.0, 600.0, 650.0]
_MASS_AMU = {"N2": 28.0134, "O2": 31.9988, "O": 15.9994, "He": 4.0026}
_RE_GEOPOTENTIAL_M = 6356.766e3


def density_kg_m3(altitude_km, exospheric_temperature_k: float, root=None) -> np.ndarray:
    """Total mass density of the static diffusion atmosphere above 120 km."""
    atm = inputs("lifetime", root)["atmosphere"]
    z = np.asarray(altitude_km, dtype=float) * 1e3
    z0 = atm["boundary_altitude_km"] * 1e3
    t0 = atm["boundary_temperature_k"]
    tinf = float(exospheric_temperature_k)
    g = G0 * (_RE_GEOPOTENTIAL_M / (_RE_GEOPOTENTIAL_M + z0)) ** 2
    zeta = (z - z0) * (_RE_GEOPOTENTIAL_M + z0) / (_RE_GEOPOTENTIAL_M + z)
    x = (tinf - 800.0) / (750.0 + 1.722e-4 * (tinf - 800.0) ** 2)
    sigma = 0.0291e-3 * np.exp(-x * x / 2.0) + 1.0 / (_RE_GEOPOTENTIAL_M + z0)
    a = (tinf - t0) / tinf
    rho = np.zeros_like(z)
    for species, n0 in atm["boundary_density_m3"].items():
        m = _MASS_AMU[species] * AMU
        alpha = atm["thermal_diffusion_he"] if species == "He" else 0.0
        gamma = m * g / (sigma * K_BOLTZMANN * tinf)
        n = n0 * ((1.0 - a) / (1.0 - a * np.exp(-sigma * zeta))) ** (1.0 + alpha + gamma) * np.exp(-sigma * gamma * zeta)
        rho = rho + n * m
    return rho


def lifetime_years(altitude_km: float, ballistic_kg_m2, exospheric_temperature_k: float, root=None, samples: int = 4000) -> np.ndarray:
    """Decay time from a circular orbit at ``altitude_km`` down to the re-entry altitude."""
    floor = inputs("lifetime", root)["reentry_altitude_km"]
    h = np.linspace(floor, altitude_km, samples)
    a_m = (RE_KM + h) * 1e3
    integrand = 1.0 / (density_kg_m3(h, exospheric_temperature_k, root) * np.sqrt(MU_KM3_S2 * 1e9 * a_m))
    seconds = np.trapezoid(integrand, h * 1e3)
    return np.asarray(ballistic_kg_m2, dtype=float) * seconds / YEAR_S


def lifetime_closed_form_years(altitude_km: float, ballistic_kg_m2: float, density: float, scale_height_km: float) -> float:
    """Lifetime in an exponential atmosphere of fixed scale height, taking sqrt(mu a) as constant (second check).

    ``t = B H / (rho0 sqrt(mu a0))`` for a decay of many scale heights.
    """
    a_m = (RE_KM + altitude_km) * 1e3
    return float(ballistic_kg_m2 * scale_height_km * 1e3 / (density * np.sqrt(MU_KM3_S2 * 1e9 * a_m)) / YEAR_S)


def ballistic_coefficient(design, root=None, mass_kg: float | None = None) -> tuple[float | None, dict]:
    """Ballistic coefficient m / (Cd A) of a design with A one quarter of the body surface."""
    box = [v / 1000.0 for v in inputs("sizes", root)["sizes"][design.size]["box_mm"]]
    area = 2.0 * (box[0] * box[1] + box[1] * box[2] + box[0] * box[2]) / 4.0
    cd = design.drag_cd.value or val(inputs("lifetime", root)["drag_coefficient"])
    if mass_kg is None:
        return None, {"area_m2": area, "cd": cd}
    return mass_kg / (cd * area), {"area_m2": area, "cd": cd, "mass_kg": mass_kg}


def assumptions(root=None) -> list[dict]:
    d = inputs("lifetime", root)
    items = [
        Assumption("atmosphere", d["atmosphere"]["boundary_density_m3"], "1/m3", "assumed"),
        Assumption("activity", {k: v["exospheric_temperature_k"] for k, v in d["activity_cases"].items()}, "K", "assumed"),
        Assumption("constant_activity", confidence="assumed"),
        Assumption("circular", confidence="assumed"),
        Assumption("reentry", d["reentry_altitude_km"], "km", "assumed"),
        Assumption("drag_coefficient", val(d["drag_coefficient"]), "", "assumed"),
        Assumption("area", confidence="assumed"),
        Assumption("rules", {k: v for k, v in d["rules"].items() if k[0] == "D" and not k.endswith("note")}, "", d["rules"]["confidence"], d["rules"]["source"]["title"]),
        Assumption("rules_check", confidence="extracted", source=d["rules"]["source"]["title"]),
    ]
    return [a.as_dict(t.both(f"assume.lifetime.{a.id}")) for a in items]


def run_grid(root=None) -> dict:
    d = inputs("lifetime", root)
    bcs = list(d["ballistic_axis_kg_m2"])
    acts = list(d["activity_cases"])
    life = np.zeros((len(ALTITUDES_KM), len(bcs), len(acts)))
    dens = np.zeros((len(ALTITUDES_KM), len(acts)))
    for ai, act in enumerate(acts):
        tinf = d["activity_cases"][act]["exospheric_temperature_k"]
        dens[:, ai] = density_kg_m3(ALTITUDES_KM, tinf, root)
        for hi, h in enumerate(ALTITUDES_KM):
            life[hi, :, ai] = lifetime_years(h, bcs, tinf, root)
    tables = {
        "lifetime_years": {"axes": ["altitude_km", "ballistic_kg_m2", "activity"], "unit": "a", "interpolation": "log",
                           "description": t.both("table.lifetime.lifetime_years"), "values": life},
        "density_kg_m3": {"axes": ["altitude_km", "activity"], "unit": "kg/m3", "interpolation": "log",
                          "description": t.both("table.lifetime.density_kg_m3"), "values": dens},
    }
    axes = [Axis("altitude_km", ALTITUDES_KM, "km"), Axis("ballistic_kg_m2", bcs, "kg/m2"), Axis("activity", acts)]
    return build_envelope(ID, t.both("title.lifetime"), t.both("model.lifetime"), axes, tables, assumptions(root), __name__,
                          second_check=t.both("second_check.lifetime"))


def lookup(design, root=None, mass_kg: float | None = None, mass_unknown: list[str] | None = None) -> AnalysisResult:
    """Decay lifetime of a design in the three activity cases and the disposal checks.

    ``mass_unknown`` names the items left out of ``mass_kg``. A lighter body decays sooner, so with a mass
    missing the decay time is a lower bound and the disposal check answers unknown unless it already fails.
    """
    res = AnalysisResult(ID)
    env = Envelope.load(ID, root)
    rules = inputs("lifetime", root)["rules"]
    h = design.orbit.get("altitude_km")
    if h is None:
        res.need_input("need.orbit_altitude")
        return res
    res.need("need.lifetime_rule_text")
    # rules that do not need the table
    limit_h = rules["D15_propulsion_above_apogee_km"]
    has_propulsion = any(p.category == "propulsion" for p in design.parts)
    status = "ok" if (h <= limit_h or has_propulsion) else "fail"
    res.checks.append(Check("check.lifetime.propulsion", h, "km", limit=limit_h, margin=limit_h - h, margin_unit="km", status=status,
                            confidence=rules["confidence"], params={"propulsion": has_propulsion}, note_key="note.lifetime.rule_text"))
    smallest = min(inputs("sizes", root)["sizes"][design.size]["box_mm"]) / 10.0
    res.checks.append(Check("check.lifetime.smallest_dimension", smallest, "cm", limit=rules["D9_smallest_dimension_cm"],
                            margin=smallest - rules["D9_smallest_dimension_cm"], margin_unit="cm",
                            status="ok" if smallest >= rules["D9_smallest_dimension_cm"] else "fail", confidence=rules["confidence"], note_key="note.lifetime.rule_text"))
    bc, detail = ballistic_coefficient(design, root, mass_kg)
    res.values.update(detail)
    if bc is None:
        res.checks.append(Check("check.lifetime.disposal", status="unknown", note_key="note.lifetime.no_mass"))
        res.need("need.lifetime_mass")
        return res
    res.values["ballistic_kg_m2"] = bc
    try:
        life = {act: env.lookup("lifetime_years", altitude_km=h, ballistic_kg_m2=bc, activity=act) for act in env.axes["activity"].values}
    except OutsideGrid as exc:
        res.add_outside(exc)
        res.need("need.lifetime_outside", axis=exc.axis, value=round(float(exc.value), 1) if isinstance(exc.value, (int, float)) else str(exc.value))
        return res
    res.values["lifetime_years"] = life
    limit = rules["D10_deorbit_years_after_end_of_life"]
    status = "ok" if life["low"] <= limit else ("low" if life["mean"] <= limit else "fail")
    partial = bool(mass_unknown)
    if partial and status != "fail":
        status = "unknown"   # the real body is heavier and stays up longer: no pass on a partial mass
    res.values["mass_partial"] = partial
    res.checks.append(Check("check.lifetime.disposal", life["low"], "a", limit=limit, margin=limit - life["low"], margin_unit="a", status=status,
                            confidence="assumed", params={"low": round(life["low"], 1), "mean": round(life["mean"], 1), "high": round(life["high"], 1), "bc": round(bc, 1),
                                                          "items": ", ".join(mass_unknown or [])},
                            note_key="note.lifetime.disposal_partial" if partial else "note.lifetime.disposal"))
    res.checks.append(Check("check.lifetime.reliability", 100 * rules["D11_disposal_probability_min"], "%", status="ok" if status == "ok" else "unknown",
                            confidence=rules["confidence"], note_key="note.lifetime.reliability"))
    planned = design.orbit.get("lifetime_years")
    if planned is not None:
        m = life["high"] - planned
        res.checks.append(Check("check.lifetime.mission_life", life["high"], "a", limit=planned, margin=m, margin_unit="a",
                                status="ok" if m >= 0 else ("unknown" if partial else "low" if life["mean"] >= planned else "fail"), confidence="assumed",
                                params={"mean": round(life["mean"], 1)}, note_key="note.lifetime.mission_life"))
    if status != "ok":
        res.need("need.lifetime_disposal")
    return res


def decay_curve(design, root=None, mass_kg: float | None = None, altitudes_km=None) -> dict | None:
    """Decay time against altitude for one design, read from the lifetime table (no new computation).

    Returns the ballistic coefficient, the disposal limit, the planned life, the altitude of the design and one point
    per altitude with the decay time in years in each activity case. ``altitudes_km`` defaults to the altitudes of the grid.
    An altitude outside the grid is left out. Returns None when the ballistic coefficient is unknown (no mass) or outside the grid.
    """
    env = Envelope.load(ID, root)
    bc, _ = ballistic_coefficient(design, root, mass_kg)
    if bc is None:
        return None
    grid = [float(v) for v in env.axes["altitude_km"].values]
    points = []
    for h in (altitudes_km if altitudes_km is not None else grid):
        try:
            life = {act: env.lookup("lifetime_years", altitude_km=h, ballistic_kg_m2=bc, activity=act) for act in env.axes["activity"].values}
        except OutsideGrid as exc:
            if exc.axis != "altitude_km":
                return None
            continue
        points.append({"altitude_km": float(h), "grid": float(h) in grid, **life})
    rules = inputs("lifetime", root)["rules"]
    return {"ballistic_kg_m2": bc, "limit_years": rules["D10_deorbit_years_after_end_of_life"], "planned_years": design.orbit.get("lifetime_years"),
            "altitude_km": design.orbit.get("altitude_km"), "points": points}
