"""Thermal conductance of the mid-stack tie used as a class T1 bracket.

One-dimensional conduction with joints in series. The joint between board, spacer and tie is the
uncertain term, so the result is a range between a measured low value and the handbook screw value.
The stack joint conductance must be measured on first hardware. Status: analysis only.
"""

from __future__ import annotations

from dataclasses import dataclass

from .data import load, material, val


def bar(conductivity_w_mk: float, section_mm2: float, length_mm: float) -> float:
    """Conductance of a prismatic bar in W/K: k A / L."""
    return conductivity_w_mk * section_mm2 * 1e-6 / (length_mm * 1e-3)


def series(*conductances: float) -> float:
    """Conductances in series. An infinite term drops out; a zero term gives zero."""
    total = 0.0
    for g in conductances:
        if g == 0:
            return 0.0
        if g != float("inf"):
            total += 1.0 / g
    return float("inf") if total == 0 else 1.0 / total


def parallel(*conductances: float) -> float:
    return sum(conductances)


def reference_bracket() -> float:
    """The bracket of research note 11 (A6, items 7 to 9), recomputed as a check of the method."""
    th = load("thermal")
    ref = th["reference_bracket"]
    k = material("al6061-t6")["conductivity_w_mk"]
    pad = val(th["joints"]["interface_pad_w_cm2k"]) * ref["pad_area_cm2"]
    return series(bar(k, ref["section_mm2"], ref["length_mm"]), pad, pad)


@dataclass
class TieThermal:
    per_corner_low_w_k: float
    per_corner_high_w_k: float
    per_corner_conduction_only_w_k: float
    corners: int
    allowed_rise_k: float

    @property
    def low_w_k(self) -> float:
        return self.corners * self.per_corner_low_w_k

    @property
    def high_w_k(self) -> float:
        return self.corners * self.per_corner_high_w_k

    @property
    def conduction_only_w_k(self) -> float:
        return self.corners * self.per_corner_conduction_only_w_k

    @property
    def capacity_low_w(self) -> float:
        return self.low_w_k * self.allowed_rise_k

    @property
    def capacity_high_w(self) -> float:
        return self.high_w_k * self.allowed_rise_k

    @property
    def meets_t1_only_if_measured(self) -> bool:
        """True when the T1 capacity is reached at the high end only, so a measurement decides."""
        cap = val(load("thermal")["limits"]["t1_capacity_w"])
        return self.capacity_low_w < cap <= self.capacity_high_w


def tie_as_t1(*, spacer_length_mm: float = 7.2, spacer_area_mm2: float = 20.23, plate_thickness_mm: float = 2.0,
              plate_path_width_mm: float = 8.0, plate_path_length_mm: float = 12.0, corners: int = 4,
              material_name: str = "al6061-t6", wall_joint: str = "screw", pad_area_cm2: float = 0.72) -> TieThermal:
    """Conductance from the corners of one board, through spacer and tie, to the structure wall.

    Per corner: board-to-spacer joint, spacer, spacer-to-tie joint, tie plate from the pad to the
    edge boss, boss-to-wall joint. The four corners act in parallel.
    """
    th = load("thermal")
    k = material(material_name)["conductivity_w_mk"]
    g_spacer = bar(k, spacer_area_mm2, spacer_length_mm)
    g_plate = bar(k, plate_thickness_mm * plate_path_width_mm, plate_path_length_mm)
    j = th["joints"]
    if wall_joint == "pad":
        wall_low = wall_high = val(j["interface_pad_w_cm2k"]) * pad_area_cm2
    else:
        wall_low, wall_high = val(j["screw_m3_thin_w_k"]), val(j["screw_m3_stiff_w_k"])
    # low: the measured spacer chain value stands for both contacts of the spacer
    low = series(val(j["spacer_chain_measured_w_k"]), g_spacer, g_plate, wall_low)
    high = series(val(j["screw_m3_stiff_w_k"]), g_spacer, val(j["screw_m3_stiff_w_k"]), g_plate, wall_high)
    return TieThermal(per_corner_low_w_k=low, per_corner_high_w_k=high, per_corner_conduction_only_w_k=series(g_spacer, g_plate),
                      corners=corners, allowed_rise_k=val(th["limits"]["allowed_rise_k"]))
