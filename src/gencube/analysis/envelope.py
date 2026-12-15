"""Run every grid, and check one design against every envelope."""

from __future__ import annotations

import time
from pathlib import Path

from . import lifetime, link, orbit, power, radiation, structure, thermal
from .common import AnalysisResult, Envelope, envelope_dir, inputs, write_envelope

ANALYSES = {m.ID: m for m in (orbit, power, thermal, link, lifetime, radiation, structure)}


def run(only: list[str] | None = None, root=None, out_dir=None) -> list[tuple[str, Path, float]]:
    """Run the grid of each analysis and write its table. Returns (id, path, seconds) per analysis."""
    done = []
    for analysis_id, module in ANALYSES.items():
        if only and analysis_id not in only:
            continue
        start = time.perf_counter()
        doc = module.run_grid() if analysis_id == "orbit" else module.run_grid(root)
        path = write_envelope(doc, root, out_dir)
        done.append((analysis_id, path, time.perf_counter() - start))
    return done


def missing_tables(root=None) -> list[str]:
    return [a for a in ANALYSES if not (envelope_dir(root) / f"{a}.yaml").exists()]


def predicted_mass_kg(design, root=None) -> tuple[float | None, list[str]]:
    """Mass with the contingency of the margin policy, and the designators whose mass is unknown."""
    policy = inputs("margin_policy", root)["contingency_by_confidence"]
    total, unknown = 0.0, []
    for part in design.parts:
        if part.mass.value is None:
            unknown.append(part.designator)
            continue
        total += part.mass.value * part.quantity * (1.0 + policy.get(part.mass.confidence, policy["unknown"]))
    return (None if unknown and total == 0 else total / 1000.0), unknown


def check(design, root=None) -> dict[str, AnalysisResult]:
    """Look one design up in every envelope. Returns the results by analysis id."""
    mass, unknown = predicted_mass_kg(design, root)
    thermal_result = thermal.lookup(design, root)
    results = {
        "orbit": orbit.lookup(design, root),
        # the heater power of the thermal lookup is part of the eclipse load
        "power": power.lookup(design, root, heater_w=thermal_result.values.get("heater_w")),
        "thermal": thermal_result,
        "link": link.lookup(design, root),
        "lifetime": lifetime.lookup(design, root, mass_kg=mass, mass_unknown=unknown),
        "radiation": radiation.lookup(design, root),
        "structure": structure.lookup(design, root),
    }
    if unknown:
        results["lifetime"].need("need.lifetime_mass_partial", items=", ".join(unknown))
    return results


def envelope_summary(root=None) -> list[dict]:
    """Id, title, axes and tables of each envelope file present."""
    out = []
    for analysis_id in ANALYSES:
        if not (envelope_dir(root) / f"{analysis_id}.yaml").exists():
            continue
        env = Envelope.load(analysis_id, root)
        out.append({"id": analysis_id, "title": env.doc["title"], "axes": env.doc["axes"], "tables": list(env.tables),
                    "assumptions": len(env.doc["assumptions"])})
    return out
