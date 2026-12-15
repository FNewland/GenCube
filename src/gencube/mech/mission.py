"""Build the stack configuration of a MissionProject from the catalogue and check it against the envelope."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .envelope import Station, StackCheckResult, check_stack, envelope

BAND_OF_PROFILE = {"GC-A": "gc-a", "GC-B": "gc-b"}


class MassCountError(ValueError):
    """The list of working masses does not have one value per station of the stack."""

    def __init__(self, given: int, stations: int, stack: str | None):
        super().__init__(f"{given} mass value(s) given and stack {stack} has {stations} station(s)")
        self.given, self.stations, self.stack = given, stations, stack


def stations_from_mission(mission: Any, catalogue: Any, stack: str | None = None,
                          masses_g: list[float | None] | None = None) -> tuple[list[Station], float, dict[str, Any]]:
    """Stations of one stack of the mission, in position order, with masses from the part records.

    A part without a recorded mass keeps ``mass_g = None``; the check then assumes a mass and marks
    the result incomplete. ``masses_g`` gives working masses in position order for the stations whose
    record holds none yet (None keeps the record value); the details name them, so the output can say
    that they were not read from a part record. Returns the stations, the stack length and details for the report.
    """
    from gencube.configurator.design import configure  # the configurator's slot plan is the one description of the stack
    from .pitch import stack_layout

    band_id = BAND_OF_PROFILE.get(mission.profile, "gc-a")
    band = envelope()["bands"][band_id]
    pitch = band["pitch_mm"]
    stacks = sorted({p.stack for p in mission.parts if p.stack is not None})
    chosen = stack or (stacks[0] if stacks else None)
    parts = mission.stack_parts(chosen) if chosen else []
    plan = configure(catalogue, mission).report.get("stacks", {}).get(chosen, {}) if chosen else {}
    planned = {s["designator"]: (int(s["pitches"]), float(s["adapter_height_mm"])) for s in plan.get("slots", [])}
    slots = [planned.get(sel.designator, (1, 0.0)) for sel in parts]   # a part the catalogue does not hold takes one pitch
    heights, length = stack_layout(slots, pitch)
    if masses_g is not None and len(masses_g) != len(parts):
        raise MassCountError(len(masses_g), len(parts), chosen)
    given: list[tuple[str, float]] = []
    stations: list[Station] = []
    for i, sel in enumerate(parts):
        mass = None
        kind = "board"
        try:
            rec = catalogue.part(sel.part)
            if rec.mechanical and rec.mechanical.mass is not None and rec.mechanical.mass.value is not None:
                mass = float(rec.mechanical.mass.value) * sel.quantity
            if rec.mechanical and rec.mechanical.adapter_kind is not None and str(rec.mechanical.adapter_kind.value) == "unit_tray":
                kind = "tray"
        except Exception:  # an unknown part is reported as a missing mass
            mass = None
        if masses_g is not None and masses_g[i] is not None:
            mass = float(masses_g[i])
            given.append((sel.designator, mass))
        stations.append(Station(name=sel.designator, z_mm=heights[i], mass_g=mass, kind=kind))
    return stations, length, {"band": band_id, "stack": chosen, "stacks": stacks, "pitch_mm": pitch, "size": str(mission.size.value), "masses_given": given,
                              "adapters": [sel.designator for sel, slot in zip(parts, slots) if slot[1] > 0]}


def check_mission(mission_file: str | Path, *, root: str | Path | None = None, use_private: bool = False,
                  ties_mm: list[float] | None = None, criterion: str | None = None, stack: str | None = None,
                  masses_g: list[float | None] | None = None) -> tuple[StackCheckResult, dict[str, Any]]:
    """Load a mission file with the core catalogue and check its stack."""
    from gencube.core import Catalogue, MissionProject  # the core stays an optional import for the pure analysis modules

    cat = Catalogue(root=root, use_private=use_private)
    mission = cat.load_file(mission_file)
    if not isinstance(mission, MissionProject):
        raise ValueError(f"{mission_file} is not a gencube.mission file")
    stations, length, info = stations_from_mission(mission, cat, stack, masses_g)
    result = check_stack(stations, length, band_id=info["band"], size=info["size"], ties_mm=ties_mm, criterion=criterion)
    info["mission"] = mission.id
    return result, info


def stack_names(mission_file: str | Path, *, root: str | Path | None = None) -> list[str]:
    """Names of all stacks of a mission file, in alphabetical order."""
    from gencube.core import Catalogue, MissionProject

    mission = Catalogue(root=root, use_private=False).load_file(mission_file)
    if not isinstance(mission, MissionProject):
        raise ValueError(f"{mission_file} is not a gencube.mission file")
    return sorted({p.stack for p in mission.parts if p.stack is not None})
