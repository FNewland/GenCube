"""Radiation screening: total ionising dose per year by orbit family, altitude and aluminium shielding.

Model
-----
An engineering estimate, not a transport calculation. The table is a set of anchor values for a
sun-synchronous orbit at 500 km (dose behind a solid aluminium sphere against thickness), scaled by an
altitude factor and an orbit-family factor. Between anchors the dose is interpolated on logarithmic axes.
The mission dose is the annual dose times the planned life; a design margin factor is applied before the
comparison with a part's tolerance. The estimate may be wrong by the stated uncertainty factor either way.
A design whose margin is small needs a run of a trapped-particle and solar-proton tool for its orbit.
"""

from __future__ import annotations

import numpy as np

from .common import AnalysisResult, Assumption, Axis, Check, Envelope, OutsideGrid, build_envelope, inputs, val
from .i18n import t

ID = "radiation"


def assumptions(root=None) -> list[dict]:
    d = inputs("radiation", root)
    items = [
        Assumption("estimate", confidence="assumed"),
        Assumption("anchors", dict(zip([str(x) for x in d["annual_dose_krad"]["shield_mm"]], d["annual_dose_krad"]["dose"])), "krad/a", "assumed"),
        Assumption("altitude_factor", dict(zip([str(x) for x in d["altitude_factor"]["altitude_km"]], d["altitude_factor"]["factor"])), "", "assumed"),
        Assumption("orbit_factor", d["orbit_factor"], "", "assumed"),
        Assumption("uncertainty", val(d["uncertainty_factor"]), "", "assumed"),
        Assumption("design_margin", val(d["design_margin_factor"]), "", "assumed"),
        Assumption("screening_tolerance", val(d["screening_tolerance_krad"]), "krad", "assumed"),
        Assumption("no_see", confidence="assumed"),
    ]
    return [a.as_dict(t.both(f"assume.radiation.{a.id}")) for a in items]


def run_grid(root=None) -> dict:
    d = inputs("radiation", root)
    families = list(d["orbit_factor"])
    alts = list(d["altitude_factor"]["altitude_km"])
    shields = list(d["annual_dose_krad"]["shield_mm"])
    dose = (np.array([d["orbit_factor"][f] for f in families])[:, None, None]
            * np.array(d["altitude_factor"]["factor"])[None, :, None]
            * np.array(d["annual_dose_krad"]["dose"])[None, None, :])
    tables = {"dose_krad_per_year": {"axes": ["orbit_family", "altitude_km", "shield_mm"], "unit": "krad/a", "interpolation": "log",
                                     "description": t.both("table.radiation.dose_krad_per_year"), "values": dose}}
    axes = [Axis("orbit_family", families), Axis("altitude_km", alts, "km"), Axis("shield_mm", shields, "mm")]
    return build_envelope(ID, t.both("title.radiation"), t.both("model.radiation"), axes, tables, assumptions(root), __name__,
                          second_check=t.both("second_check.radiation"))


def lookup(design, root=None) -> AnalysisResult:
    res = AnalysisResult(ID)
    env = Envelope.load(ID, root)
    d = inputs("radiation", root)
    kind = design.orbit.get("type")
    family = {"sso": "sso", "iss": "iss"}.get(kind)
    if kind == "leo_inclined":
        inc = design.orbit.get("inclination_deg")
        family = "iss" if inc is not None and inc <= 60.0 else ("sso" if inc is not None else None)
    h = design.orbit.get("altitude_km")
    years = design.orbit.get("lifetime_years")
    shield = design.shielding_mm_al.value if design.shielding_mm_al.known else val(d["default_shield_mm"])
    if family is None or h is None:
        res.inside = False
        res.need("need.orbit_undecided" if family is None else "need.orbit_altitude")
        return res
    try:
        annual = env.lookup("dose_krad_per_year", orbit_family=family, altitude_km=h, shield_mm=shield)
    except OutsideGrid as exc:
        res.add_outside(exc)
        res.need("need.radiation_outside", axis=exc.axis, value=str(exc.value))
        return res
    res.values.update(annual_krad=annual, shield_mm=shield, uncertainty_factor=val(d["uncertainty_factor"]))
    res.checks.append(Check("check.radiation.annual", annual, "krad/a", status="ok", confidence="assumed",
                            params={"shield": shield, "factor": val(d["uncertainty_factor"])}, note_key="note.radiation.estimate"))
    if years is None:
        res.checks.append(Check("check.radiation.mission", status="unknown", note_key="note.radiation.no_life"))
        res.need("need.radiation_life")
        return res
    rdm = val(d["design_margin_factor"])
    tol = val(d["screening_tolerance_krad"])
    dose = annual * years
    margin = tol / (dose * rdm) - 1.0
    unc = val(d["uncertainty_factor"])
    # the estimate can clear a design only when the pessimistic end passes, and reject it only when the optimistic end fails
    if dose * rdm * unc <= tol:
        status = "ok"
    elif dose * rdm / unc > tol:
        status = "fail"
    else:
        status = "needs_analysis"
    res.values.update(mission_krad=dose, design_margin_factor=rdm, screening_tolerance_krad=tol)
    res.checks.append(Check("check.radiation.mission", dose * rdm, "krad", limit=tol, margin=100 * margin, margin_unit="%", status=status,
                            confidence="assumed", params={"years": years, "rdm": rdm}, note_key="note.radiation.estimate"))
    if status != "ok":
        res.need("need.radiation_transport")
    return res
