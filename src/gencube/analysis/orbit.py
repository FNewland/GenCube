"""Orbit and eclipse geometry for circular low Earth orbits, 400 to 650 km.

Model
-----
* Two-body circular orbit: period ``T = 2 pi sqrt(a^3 / mu)``.
* Sun-synchronous inclination from the J2 nodal rate set equal to the mean motion of the Sun,
  ``cos i = -2 n_sun a^3.5 / (3 J2 Re^2 sqrt(mu))``.
* Beta angle (Sun elevation above the orbit plane) from the orbit normal and a low-precision
  solar ephemeris. A sun-synchronous case is named by its local time of ascending node (LTAN);
  the node sits at the right ascension of the mean Sun plus ``15 deg x (LTAN - 12 h)``.
  The ISS-inclination case (51.64 deg) drifts through every node, so beta is sampled over all
  nodes and all days.
* Eclipse from a cylindrical Earth shadow: the eclipsed fraction of the orbit is
  ``acos( sqrt(h^2 + 2 Re h) / ((Re + h) cos beta) ) / pi`` and zero when the argument exceeds 1.

Cases with an afternoon node mirror the morning ones (13:30 behaves as 10:30) and are folded
onto them by :func:`orbit_case`.
"""

from __future__ import annotations

import numpy as np

from .common import (ISS_INCLINATION_DEG, J2, MU_KM3_S2, OBLIQUITY_DEG, RE_KM, TROPICAL_YEAR_D, AnalysisResult, Assumption, Axis,
                     Check, Envelope, OutsideGrid, build_envelope)
from .i18n import t

ID = "orbit"
ALTITUDES_KM = [400.0, 450.0, 500.0, 550.0, 600.0, 650.0]
#: case id -> LTAN in hours (None for the ISS-inclination case)
CASES: dict[str, float | None] = {"sso-0600": 6.0, "sso-0730": 7.5, "sso-0900": 9.0, "sso-1030": 10.5, "sso-1200": 12.0, "iss": None}
#: a mission LTAN is matched to a case when it is within this many hours of it
LTAN_TOLERANCE_H = 0.76
_DAYS = np.arange(0.0, 365.0, 5.0)
_NODES_DEG = np.arange(0.0, 360.0, 15.0)


def period_s(altitude_km: float) -> float:
    a = RE_KM + altitude_km
    return float(2.0 * np.pi * np.sqrt(a**3 / MU_KM3_S2))


def nodal_rate_rad_s(altitude_km: float, inclination_deg: float) -> float:
    """Secular J2 drift of the ascending node of a circular orbit."""
    a = RE_KM + altitude_km
    n = np.sqrt(MU_KM3_S2 / a**3)
    return float(-1.5 * J2 * (RE_KM / a) ** 2 * n * np.cos(np.radians(inclination_deg)))


def sso_inclination_deg(altitude_km: float) -> float:
    a = RE_KM + altitude_km
    n_sun = 2.0 * np.pi / (TROPICAL_YEAR_D * 86400.0)
    cos_i = -2.0 * n_sun * a**3.5 / (3.0 * J2 * RE_KM**2 * np.sqrt(MU_KM3_S2))
    return float(np.degrees(np.arccos(cos_i)))


def sun(day: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Unit vector to the Sun (equatorial frame) and right ascension of the mean Sun in degrees.

    ``day`` counts from the J2000 epoch. Low-precision ephemeris, good to about 0.01 deg.
    """
    day = np.asarray(day, dtype=float)
    mean_longitude = 280.460 + 0.9856474 * day
    g = np.radians(357.528 + 0.9856003 * day)
    lam = np.radians(mean_longitude + 1.915 * np.sin(g) + 0.020 * np.sin(2 * g))
    eps = np.radians(OBLIQUITY_DEG)
    s = np.stack([np.cos(lam), np.cos(eps) * np.sin(lam), np.sin(eps) * np.sin(lam)], axis=-1)
    return s, mean_longitude % 360.0


def beta_deg(inclination_deg: float, node_deg: np.ndarray, sun_vector: np.ndarray) -> np.ndarray:
    i = np.radians(inclination_deg)
    node = np.radians(node_deg)
    normal = np.stack([np.sin(i) * np.sin(node), -np.sin(i) * np.cos(node), np.cos(i) * np.ones_like(node)], axis=-1)
    return np.degrees(np.arcsin(np.clip(np.sum(normal * sun_vector, axis=-1), -1.0, 1.0)))


def beta_samples(case: str, altitude_km: float) -> np.ndarray:
    """Beta angles met over a year, in degrees: one per sampled day (and per node for the ISS case)."""
    s, mean_ra = sun(_DAYS)
    ltan = CASES[case]
    if ltan is None:
        days, nodes = np.meshgrid(np.arange(len(_DAYS)), _NODES_DEG, indexing="ij")
        return beta_deg(ISS_INCLINATION_DEG, nodes.ravel(), s[days.ravel()])
    node = mean_ra + 15.0 * (ltan - 12.0)
    return beta_deg(sso_inclination_deg(altitude_km), node, s)


def eclipse_fraction(altitude_km, beta: np.ndarray | float) -> np.ndarray:
    """Fraction of the orbit in the Earth's cylindrical shadow (closed form)."""
    r = RE_KM + np.asarray(altitude_km, dtype=float)
    arg = np.sqrt(r**2 - RE_KM**2) / (r * np.cos(np.radians(np.asarray(beta, dtype=float))))
    return np.where(arg >= 1.0, 0.0, np.arccos(np.clip(arg, -1.0, 1.0)) / np.pi)


def eclipse_fraction_numeric(altitude_km: float, beta: float, steps: int = 200000) -> float:
    """The same fraction by testing each point of the orbit against the shadow cylinder (second check)."""
    theta = (np.arange(steps) + 0.5) * 2.0 * np.pi / steps
    b = np.radians(beta)
    r = RE_KM + altitude_km
    # orbit in its own plane; Sun at elevation beta above it, towards theta = 0
    pos = r * np.stack([np.cos(theta), np.sin(theta), np.zeros_like(theta)], axis=-1)
    s = np.array([np.cos(b), 0.0, np.sin(b)])
    along = pos @ s
    off_axis = np.linalg.norm(pos - np.outer(along, s), axis=1)
    return float(np.mean((along < 0.0) & (off_axis < RE_KM)))


def orbit_case(orbit: dict) -> tuple[str | None, str | None]:
    """Map a mission orbit to a grid case. Returns (case id, reason key when there is none)."""
    kind = orbit.get("type")
    if kind == "iss":
        return "iss", None
    if kind == "leo_inclined":
        inc = orbit.get("inclination_deg")
        if inc is not None and abs(inc - ISS_INCLINATION_DEG) <= 1.0:
            return "iss", None
        return None, "need.orbit_inclined"
    if kind == "sso":
        ltan = orbit.get("ltan")
        if not ltan:
            return None, "need.orbit_ltan"
        try:
            hh, mm = str(ltan).split(":")[:2]
            hours = int(hh) + int(mm) / 60.0
        except ValueError:
            return None, "need.orbit_ltan"
        folded = 12.0 - abs(12.0 - (hours % 24.0))      # 13:30 behaves as 10:30, 18:00 as 06:00
        folded = abs(folded)
        best = min((c for c, v in CASES.items() if v is not None), key=lambda c: abs(CASES[c] - folded))
        if abs(CASES[best] - folded) > LTAN_TOLERANCE_H:
            return None, "need.orbit_ltan_outside"
        return best, None
    return None, "need.orbit_undecided"


def assumptions() -> list[dict]:
    items = [
        Assumption("circular", confidence="assumed"),
        Assumption("cylindrical_shadow", confidence="assumed"),
        Assumption("j2_only", J2, confidence="confirmed", source="EGM-96 second zonal harmonic"),
        Assumption("iss_inclination", ISS_INCLINATION_DEG, "deg", confidence="assumed"),
        Assumption("ltan_fold", LTAN_TOLERANCE_H, "h", confidence="assumed"),
        Assumption("sun_model", confidence="assumed"),
    ]
    return [a.as_dict(t.both(f"assume.orbit.{a.id}")) for a in items]


def run_grid() -> dict:
    cases = list(CASES)
    shape = (len(cases), len(ALTITUDES_KM))
    names = ["period_min", "inclination_deg", "beta_abs_min_deg", "beta_abs_max_deg", "eclipse_fraction_max",
             "eclipse_fraction_min", "eclipse_fraction_mean", "eclipse_max_min", "eclipse_min_min"]
    out = {n: np.zeros(shape) for n in names}
    for ci, case in enumerate(cases):
        for hi, h in enumerate(ALTITUDES_KM):
            beta = beta_samples(case, h)
            frac = eclipse_fraction(h, beta)
            T = period_s(h) / 60.0
            out["period_min"][ci, hi] = T
            out["inclination_deg"][ci, hi] = ISS_INCLINATION_DEG if CASES[case] is None else sso_inclination_deg(h)
            out["beta_abs_min_deg"][ci, hi] = np.abs(beta).min()
            out["beta_abs_max_deg"][ci, hi] = np.abs(beta).max()
            out["eclipse_fraction_max"][ci, hi] = frac.max()
            out["eclipse_fraction_min"][ci, hi] = frac.min()
            out["eclipse_fraction_mean"][ci, hi] = frac.mean()
            out["eclipse_max_min"][ci, hi] = frac.max() * T
            out["eclipse_min_min"][ci, hi] = frac.min() * T
    units = {"period_min": "min", "inclination_deg": "deg", "beta_abs_min_deg": "deg", "beta_abs_max_deg": "deg",
             "eclipse_max_min": "min", "eclipse_min_min": "min"}
    tables = {
        n: {"axes": ["orbit_case", "altitude_km"], "unit": units.get(n, "1"), "description": t.both(f"table.orbit.{n}"), "values": out[n]}
        for n in names
    }
    return build_envelope(
        ID, t.both("title.orbit"), t.both("model.orbit"),
        [Axis("orbit_case", cases), Axis("altitude_km", ALTITUDES_KM, "km")],
        tables, assumptions(), __name__, second_check=t.both("second_check.orbit"),
    )


def lookup(design, root=None) -> AnalysisResult:
    """Orbit figures of a mission: period, eclipse range, beta range."""
    res = AnalysisResult(ID)
    env = Envelope.load(ID, root)
    case, reason = orbit_case(design.orbit)
    h = design.orbit.get("altitude_km")
    if case is None:
        reason = reason or "need.orbit_undecided"
        if reason not in res.MISSING_INPUT_KEYS:   # a stated orbit the grid does not hold; a missing input is not "outside the grid"
            res.outside.append({"axis": "orbit_case", "value": design.orbit.get("ltan") or design.orbit.get("type"), "grid": list(CASES)})
        res.no_table_entry(reason)
    if h is None:
        res.need_input("need.orbit_altitude")
    if not res.inside:
        return res
    try:
        for name in env.tables:
            res.values[name] = env.lookup(name, orbit_case=case, altitude_km=h)
    except OutsideGrid as exc:
        res.add_outside(exc)
        res.need("need.orbit_altitude_outside", low=ALTITUDES_KM[0], high=ALTITUDES_KM[-1])
        return res
    res.values["orbit_case"] = case
    for name, unit in (("period_min", "min"), ("eclipse_max_min", "min"), ("eclipse_min_min", "min"), ("beta_abs_min_deg", "deg"), ("beta_abs_max_deg", "deg")):
        res.checks.append(Check(f"check.orbit.{name}", res.values[name], unit, status="ok", confidence="derived"))
    return res
