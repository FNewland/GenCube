"""Pre-analysed stack envelope (table by band) and the lookup that checks a configured stack against it.

The table is written to ``data/mech/stack_envelope.yaml`` by ``python -m gencube.mech envelope --write``.
The lookup reads that file. It uses closed-form statics and two frequency bounds (Dunkerley below,
Rayleigh above), so it needs no finite-element run and never passes a span the direct analysis fails.
Status: analysis only, unbuilt, unverified, not for flight.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from . import beam
from .data import data_dir, load, val
from .loads import G0, GRMS_DECIMALS, factors, spectrum
from .stack import (Cage, N_COLUMNS, analyse_span, axial_stack_mass_limit_kg, column_moment_allowable, preload_budget,
                    station_mass_limit_kg, worst_lateral_g)

ENVELOPE_FILE = "stack_envelope"
CRITERIA = ("no_gapping", "partial_opening")
SPAN_BOARDS = (1, 2, 3, 4, 5, 6, 8, 10, 12)


def _worst_budget(cage: Cage, band: dict[str, Any]):
    """Preload budget of the stack length of the band that leaves the smallest preload."""
    budgets = []
    for length in band["stack_length_max_mm"].values():
        boards = max(1, int((length - 12.6) // cage.pitch_mm) + 1)
        budgets.append(preload_budget(cage, length, boards))
    return min(budgets, key=lambda b: b.min_launch_n)


def _bisect(fn, lo: float, hi: float, steps: int = 26) -> float:
    """Largest x in [lo, hi] with fn(x) true, fn being true at lo and monotone."""
    if not fn(lo):
        return 0.0
    if fn(hi):
        return hi
    for _ in range(steps):
        mid = 0.5 * (lo + hi)
        if fn(mid):
            lo = mid
        else:
            hi = mid
    return lo


def _span_ok(cage: Cage, span_mm: float, masses, f_min: float, f_max: float, allow: float, target: float) -> tuple[bool, Any]:
    """True when the span meets the frequency target and the column moment allowable (which already holds the stress limit)."""
    res = analyse_span(cage, span_mm, masses, f_min, preload_max_n=f_max, target_hz=target, elements=24)
    return (res.first_mode_hz >= target and res.column_moment_nm * factors()["gapping"] <= allow), res


def spread_positions(span_mm: float, boards: int, pitch_mm: float) -> list[float]:
    """Positions of ``boards`` stations one pitch apart, centred in the span."""
    first = (span_mm - (boards - 1) * pitch_mm) / 2.0
    return [first + i * pitch_mm for i in range(boards)]


def build_band(band_id: str, pitch_mm: float | None = None, cage: Cage | None = None) -> dict[str, Any]:
    """Compute the envelope of one band."""
    cage_data = load("cage")
    band = cage_data["bands"][band_id]
    cage = cage or Cage.from_data(pitch_mm)
    budget = _worst_budget(cage, band)
    f_min, f_max = budget.min_launch_n, budget.max_launch_n
    loads = load("loads")
    target = float(val(loads["targets"]["stack_lateral_first_mode_hz"]))
    fos = factors()
    allows = {c: column_moment_allowable(cage, f_min, f_max, c) for c in CRITERIA}
    rows = []
    for k in SPAN_BOARDS:
        span = k * cage.pitch_mm
        if span > max(band["stack_length_max_mm"].values()):
            continue
        row: dict[str, Any] = {"boards_between_ties": k, "span_mm": round(span, 2)}
        for crit in CRITERIA:
            allow = allows[crit]
            mid = _bisect(lambda m: _span_ok(cage, span, [(span / 2, m)], f_min, f_max, allow, target)[0], 1e-4, 20.0)
            pos = spread_positions(span, k, cage.pitch_mm)
            each = _bisect(lambda m: _span_ok(cage, span, [(x, m) for x in pos], f_min, f_max, allow, target)[0], 1e-4, 20.0)
            _, res_mid = _span_ok(cage, span, [(span / 2, max(mid, 1e-4))], f_min, f_max, allow, target)
            _, res_each = _span_ok(cage, span, [(x, max(each, 1e-4)) for x in pos], f_min, f_max, allow, target)
            governing = "frequency" if res_each.first_mode_hz < target * 1.002 else ("joint" if res_each.column_moment_nm * fos["gapping"] > 0.99 * allow else "spacer_yield")
            row[crit] = {
                "max_mass_midspan_g": round(1000 * mid, 1),
                "max_mass_per_board_g": round(1000 * each, 1),
                "max_span_mass_spread_g": round(1000 * each * k, 1),
                "first_mode_at_limit_hz": round(res_each.first_mode_hz, 1),
                "design_acceleration_at_limit_g": round(res_each.design_acceleration_g, 1),
                "tie_reaction_at_limit_n": round(res_each.tie_reaction_n, 1),
                "governing": governing,
                "first_mode_midspan_case_hz": round(res_mid.first_mode_hz, 1),
            }
        rows.append(row)
    # station limit: slip is checked at the worst lateral acceleration anywhere above the target
    lat = worst_lateral_g(target, 2000.0)
    station = station_mass_limit_kg(cage, f_min, lateral_g=lat)
    return {
        "profile": band["profile"],
        "sizes": band["sizes"],
        "stack_length_max_mm": band["stack_length_max_mm"],
        "pitch_mm": cage.pitch_mm,
        "end_condition": cage.ends,
        "stack_ei_nm2": round(cage.stack_ei, 4),
        "cage_line_mass_kg_m": round(cage.line_mass_kg_m, 4),
        "kern_radius_mm": round(cage.kern_radius_mm, 4),
        "preload": {"torque_nm": budget.torque_nm, "nut_factor": budget.nut_factor, "scatter": budget.scatter,
                    "nominal_n": round(budget.nominal_n, 1), "min_launch_n": round(f_min, 1), "max_launch_n": round(f_max, 1),
                    "embedment_loss_n": round(budget.embedment_loss_n, 1), "thermal_change_n": round(budget.thermal_change_n, 1),
                    "min_orbit_n": round(budget.min_orbit_n, 1), "max_orbit_n": round(budget.max_orbit_n, 1)},
        "column_moment_allowable_nm": {c: round(allows[c], 4) for c in CRITERIA},
        "stack_mass_limit_axial_g": round(1000 * axial_stack_mass_limit_kg(cage, f_min), 0),
        "station_mass_limit_g": round(1000 * station["limit_kg"], 0),
        "station_limit_detail": {"slip_g": round(1000 * station["slip_kg"], 0), "clamp_relief_g": round(1000 * station["clamp_relief_kg"], 0),
                                 "lateral_g_used": round(lat, 1), "board_normal_g_used": round(station["board_normal_g"], 1)},
        "spans": rows,
    }


def build_envelope(pitch_mm: float | None = None) -> dict[str, Any]:
    loads = load("loads")
    fos = loads["factors_of_safety"]
    case = loads["design_case"]
    return {
        "schema": "gencube.mech.stack_envelope/1",
        "status": "unbuilt, unverified, not for flight",
        "provenance": {
            "source": {"title": "gencube.mech.envelope, computed from data/mech/cage.yaml, loads.yaml, fasteners.yaml and materials.yaml",
                       "note": "Regenerate with: python -m gencube.mech envelope --write"},
            "confidence": "derived",
        },
        "criterion_of_record": "no_gapping",
        "criteria": {
            "no_gapping": "Every spacer joint stays closed at the smallest preload under the design load times the gapping factor.",
            "partial_opening": "One side of a joint may open; peak contact stress within the yield allowable and the resultant within 0.6 of the spacer outer radius. Candidate for use after first-hardware tests; not of record.",
        },
        "target_first_mode_hz": val(loads["targets"]["stack_lateral_first_mode_hz"]),
        "loads": {"spectrum": case["spectrum"], "grms": round(spectrum().grms(), GRMS_DECIMALS), "quasi_static_g": val(loads["quasi_static"]["any_axis_g"]),
                  "sigma": case["sigma"], "combination": case["combination"], "q_stack_lateral": val(case["q_stack_lateral"]),
                  "q_board": val(case["q_board"])},
        "factors_of_safety": {k: {"value": val(fos[k]), "confidence": fos[k].get("confidence"),
                                  "source": (fos[k].get("source") or {}).get("title") or fos[k].get("note")} for k in ("yield", "ultimate", "gapping", "slip")},
        "measurements_on_first_hardware": ["stack joint conductance (W/K)", "stack joint bending stiffness (joint_stiffness_factor)",
                                           "nut factor and preload retention after settling", "damping Q of the stack lateral mode",
                                           "end fixity at the end adapters and ties"],
        "bands": {band_id: build_band(band_id, pitch_mm) for band_id in load("cage")["bands"]},
    }


def write_envelope(pitch_mm: float | None = None, path: Path | None = None) -> Path:
    path = path or data_dir() / f"{ENVELOPE_FILE}.yaml"
    doc = build_envelope(pitch_mm)
    header = ("# Pre-analysed stack envelope. GENERATED by `python -m gencube.mech envelope --write`; do not edit by hand.\n"
              "# Status: unbuilt, unverified, not for flight. Assumptions and their confidence: docs/hardware/mechanical/STRUCTURAL_MODEL.md\n")
    path.write_text(header + yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=120), encoding="utf-8")
    load.cache_clear()
    return path


# -- lookup ----------------------------------------------------------------------------------------

@dataclass
class Station:
    name: str
    z_mm: float
    mass_g: float | None
    kind: str = "board"          # board, tray, tied_tray
    mass_assumed: bool = False


@dataclass
class SpanCheck:
    lower_mm: float
    upper_mm: float
    stations: list[str]
    mass_g: float
    equivalent_midspan_mass_g: float
    table_limit_midspan_g: float | None
    first_mode_lower_bound_hz: float
    first_mode_upper_bound_hz: float
    design_acceleration_g: float
    column_moment_nm: float
    mos_joint: float
    mos_frequency: float

    @property
    def span_mm(self) -> float:
        return self.upper_mm - self.lower_mm

    @property
    def ok(self) -> bool:
        return self.mos_joint >= 0 and self.mos_frequency >= 0


@dataclass
class Action:
    kind: str                    # add_tie, use_tied_tray, reduce_mass, shorten_stack, upload_mass
    z_mm: float | None = None
    station: str | None = None
    params: dict[str, Any] = field(default_factory=dict)


@dataclass
class StackCheckResult:
    band: str
    criterion: str
    ok: bool
    complete: bool
    spans: list[SpanCheck]
    actions: list[Action]
    ties_mm: list[float]
    proposed_ties_mm: list[float]
    proposed_tied_trays: list[str]
    spans_after: list[SpanCheck]
    total_mass_g: float
    stack_length_mm: float
    messages: list[tuple[str, dict[str, Any]]]


def envelope() -> dict[str, Any]:
    return load(ENVELOPE_FILE)


def _pinned_deflection(length: float, ei: float, x: float, a: float) -> float:
    """Deflection at x of a simply supported beam under a unit load at a."""
    if x > a:
        x, a = a, x
    b = length - a
    return b * x * (length**2 - b**2 - x**2) / (6.0 * ei * length)


def table_limit_midspan_g(band: dict[str, Any], span_mm: float, criterion: str) -> float | None:
    """Mid-span mass limit of the first tabulated span that is at least as long. None beyond the table."""
    for row in band["spans"]:
        if row["span_mm"] >= span_mm - 1e-6:
            return row[criterion]["max_mass_midspan_g"]
    return None


def check_span(band: dict[str, Any], lower_mm: float, upper_mm: float, stations: list[Station], criterion: str,
               target_hz: float, q: float | None = None) -> SpanCheck:
    """Closed-form check of one span between two supports."""
    length = (upper_mm - lower_mm) * 1e-3
    ei = band["stack_ei_nm2"]
    mu = band["cage_line_mass_kg_m"]
    pts = [((s.z_mm - lower_mm) * 1e-3, (s.mass_g or 0.0) * 1e-3) for s in stations]
    # Dunkerley: 1/w^2 <= sum of m_i d_ii, plus the bare cage as a uniform beam
    inv = mu * length**4 / (math.pi**4 * ei) + sum(m * beam.pinned_flexibility(length, ei, x) for x, m in pts)
    f_low = 1.0 / (2 * math.pi * math.sqrt(inv))
    # Rayleigh with the static shape under the station weights (upper bound; cage mass left out of the kinetic term)
    if pts and sum(m for _, m in pts) > 0:
        y = [sum(mj * _pinned_deflection(length, ei, xi, xj) for xj, mj in pts) for xi, _ in pts]
        num = sum(m * yi for (_, m), yi in zip(pts, y))
        den = sum(m * yi**2 for (_, m), yi in zip(pts, y))
        f_high = math.sqrt(num / den) / (2 * math.pi) if den > 0 else f_low
    else:
        f_high = f_low
    acc = worst_lateral_g(f_low, max(f_high, f_low), q)
    unit = beam.pinned_moment_point_loads(length, [(x, m) for x, m in pts]) + mu * length**2 / 8.0
    m_col = unit * acc * G0 / N_COLUMNS
    allow = band["column_moment_allowable_nm"][criterion]
    sf = factors()["gapping"]
    eq_moment = 4.0 * beam.pinned_moment_point_loads(length, pts) / length if pts else 0.0
    eq_freq = sum(m * beam.pinned_flexibility(length, ei, x) for x, m in pts) / (length**3 / (48.0 * ei)) if pts else 0.0
    return SpanCheck(lower_mm=lower_mm, upper_mm=upper_mm, stations=[s.name for s in stations], mass_g=sum(s.mass_g or 0 for s in stations),
                     equivalent_midspan_mass_g=1000 * max(eq_moment, eq_freq),
                     table_limit_midspan_g=table_limit_midspan_g(band, (upper_mm - lower_mm), criterion),
                     first_mode_lower_bound_hz=f_low, first_mode_upper_bound_hz=max(f_high, f_low), design_acceleration_g=acc,
                     column_moment_nm=m_col, mos_joint=(allow / (sf * m_col) - 1.0) if m_col > 0 else math.inf,
                     mos_frequency=f_low / target_hz - 1.0)


def _spans(band, supports: list[float], stations: list[Station], criterion: str, target: float) -> list[SpanCheck]:
    out = []
    for lo, hi in zip(supports, supports[1:]):
        inside = [s for s in stations if lo < s.z_mm < hi and s.kind != "tied_tray"]
        out.append(check_span(band, lo, hi, inside, criterion, target))
    return out


def check_stack(stations: list[Station], stack_length_mm: float, *, band_id: str = "gc-a", size: str | None = None,
                ties_mm: list[float] | None = None, criterion: str | None = None, assumed_mass_g: float = 150.0) -> StackCheckResult:
    """Check a configured stack against the envelope table and say where a tie or a tied tray must go.

    ``stations`` carry their height above the lower end adapter. A station without a mass is given
    ``assumed_mass_g`` and the result is marked incomplete.
    """
    env = envelope()
    band = env["bands"][band_id]
    criterion = criterion or env["criterion_of_record"]
    target = float(env["target_first_mode_hz"])
    pitch = band["pitch_mm"]
    msgs: list[tuple[str, dict[str, Any]]] = []
    actions: list[Action] = []
    stations = sorted((Station(**vars(s)) for s in stations), key=lambda s: s.z_mm)
    complete = True
    for s in stations:
        if s.mass_g is None:
            s.mass_g, s.mass_assumed, complete = assumed_mass_g, True, False
            actions.append(Action("upload_mass", station=s.name, params={"assumed_g": assumed_mass_g}))
    total = sum(s.mass_g for s in stations)
    ok = True
    limit_len = band["stack_length_max_mm"].get(size) if size else max(band["stack_length_max_mm"].values())
    if limit_len is not None and stack_length_mm > limit_len + 1e-6:
        ok = False
        actions.append(Action("shorten_stack", params={"length_mm": stack_length_mm, "limit_mm": limit_len}))
    if total > band["stack_mass_limit_axial_g"]:
        ok = False
        actions.append(Action("reduce_mass", params={"mass_g": total, "limit_g": band["stack_mass_limit_axial_g"]}))
    trays: list[str] = []
    for s in stations:
        if s.kind != "tied_tray" and s.mass_g > band["station_mass_limit_g"]:
            ok = False
            s.kind = "tied_tray"
            trays.append(s.name)
            actions.append(Action("use_tied_tray", z_mm=s.z_mm, station=s.name,
                                  params={"mass_g": s.mass_g, "limit_g": band["station_mass_limit_g"], "reason": "station_limit"}))
    given = sorted(ties_mm or [])

    def supports(extra: list[float]) -> list[float]:
        tied = [s.z_mm for s in stations if s.kind == "tied_tray"]
        return sorted(set([0.0, stack_length_mm] + given + extra + tied))

    # the stack as configured (stations just moved to tied trays still count as plain stations here)
    as_given = sorted(set([0.0, stack_length_mm] + given + [s.z_mm for s in stations if s.kind == "tied_tray" and s.name not in trays]))
    before = []
    for lo, hi in zip(as_given, as_given[1:]):
        inside = [s for s in stations if lo < s.z_mm < hi and not (s.kind == "tied_tray" and s.name not in trays)]
        before.append(check_span(band, lo, hi, inside, criterion, target))
    if any(not sp.ok for sp in before):
        ok = False
    # propose ties
    extra: list[float] = []
    for _ in range(200):
        spans = _spans(band, supports(extra), stations, criterion, target)
        bad = next((sp for sp in spans if not sp.ok), None)
        if bad is None:
            break
        inside = [s for s in stations if bad.lower_mm < s.z_mm < bad.upper_mm and s.kind != "tied_tray"]
        # candidate tie heights: half a pitch above each station but the last, and half a pitch below the first
        cands = sorted({s.z_mm + pitch / 2.0 for s in inside[:-1] if s.z_mm + pitch / 2.0 < bad.upper_mm - 1e-6})
        best = None
        for z in cands:
            lower_part = check_span(band, bad.lower_mm, z, [s for s in inside if s.z_mm < z], criterion, target)
            if lower_part.ok:
                best = z
        if best is None and cands:
            # even the shortest lower part fails: the first station needs its own support
            first = inside[0]
        elif best is None:
            first = max(inside, key=lambda s: s.mass_g)
        else:
            first = None
        if first is not None:
            first.kind = "tied_tray"
            trays.append(first.name)
            actions.append(Action("use_tied_tray", z_mm=first.z_mm, station=first.name,
                                  params={"mass_g": first.mass_g, "limit_g": bad.table_limit_midspan_g, "reason": "span"}))
        else:
            extra.append(best)
            below = max((s for s in inside if s.z_mm < best), key=lambda s: s.z_mm)
            above = min((s for s in inside if s.z_mm > best), key=lambda s: s.z_mm)
            actions.append(Action("add_tie", z_mm=best, params={"below": above.name, "above": below.name}))
    after = _spans(band, supports(extra), stations, criterion, target)
    if ok:
        msgs.append(("check.ok", {}))
    return StackCheckResult(band=band_id, criterion=criterion, ok=ok, complete=complete, spans=before, actions=actions,
                            ties_mm=given, proposed_ties_mm=sorted(extra), proposed_tied_trays=trays, spans_after=after,
                            total_mass_g=total, stack_length_mm=stack_length_mm, messages=msgs)


def layout(masses_g: list[float | None], pitch_mm: float | None = None, first_gap_mm: float | None = None, last_gap_mm: float | None = None,
           names: list[str] | None = None, kinds: list[str] | None = None) -> tuple[list[Station], float]:
    """Stations one pitch apart above the lower end adapter, and the stack length between the end adapters."""
    cage = load("cage")
    pitch = pitch_mm or envelope()["bands"]["gc-a"]["pitch_mm"]
    first = val(cage["layout"]["first_gap_mm"]) if first_gap_mm is None else first_gap_mm
    last = val(cage["layout"]["last_gap_mm"]) if last_gap_mm is None else last_gap_mm
    stations = [Station(name=(names[i] if names else f"S{i + 1}"), z_mm=first + i * pitch, mass_g=m,
                        kind=(kinds[i] if kinds else "board")) for i, m in enumerate(masses_g)]
    length = first + max(len(masses_g) - 1, 0) * pitch + cage["board"]["thickness_mm"] + last
    return stations, length
