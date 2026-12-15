"""Rod-and-spacer stack cage: section properties, preload budget, bolt and thread checks, span analysis.

Model. Four columns stand at the PC/104 hole positions. Each column is a chain of aluminium
spacers and board corners held in compression by an M3 rod. While the joints stay closed the
column bends as one beam with the section of the spacer, softened by the board laminate in
the chain. The boards are stiff in their plane, so the four columns deflect together and share
a lateral load equally; the boards are far too soft out of plane to act as rungs, so no frame
action is credited. Between two ties the column is taken as pinned at both ends (a clamped
end is the optimistic bound). Status: analysis only, unbuilt, unverified, not for flight.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field, asdict

from . import beam
from .data import load, material, profile_pitch_mm, val
from .loads import G0, design_acceleration, factors, rigid_acceleration_g, spectrum, Spectrum

N_COLUMNS = 4


@dataclass(frozen=True)
class Cage:
    """Geometry and materials of one stack cage."""

    pitch_mm: float = field(default_factory=profile_pitch_mm)   # the profile is the source of the pitch
    board_thickness_mm: float = 1.6
    spacer_od_mm: float = 6.0
    spacer_bore_mm: float = 3.2
    spacer_material: str = "al6061-t6"
    rod_material: str = "a4-80"
    joint_stiffness_factor: float = 1.0   # measured joint stiffness over the computed one; 1.0 until measured
    ends: str = "pinned"

    @classmethod
    def from_data(cls, pitch_mm: float | None = None, **overrides) -> "Cage":
        cage = load("cage")
        fast = load("fasteners")
        args = dict(
            pitch_mm=pitch_mm if pitch_mm is not None else profile_pitch_mm(),
            board_thickness_mm=cage["board"]["thickness_mm"],
            spacer_od_mm=cage["spacer"]["outer_diameter_mm"], spacer_bore_mm=cage["spacer"]["bore_mm"],
            spacer_material=cage["spacer"]["material"], rod_material=fast["proposal"]["rod_material"],
        )
        args.update(overrides)
        return cls(**args)

    # -- spacer section ----------------------------------------------------------------------
    @property
    def spacer_length_mm(self) -> float:
        return self.pitch_mm - self.board_thickness_mm

    @property
    def spacer_area_mm2(self) -> float:
        return math.pi / 4.0 * (self.spacer_od_mm**2 - self.spacer_bore_mm**2)

    @property
    def spacer_inertia_mm4(self) -> float:
        return math.pi / 64.0 * (self.spacer_od_mm**4 - self.spacer_bore_mm**4)

    @property
    def kern_radius_mm(self) -> float:
        """Eccentricity of the clamp force at which one edge of the annulus reaches zero stress: I / (A ro)."""
        return self.spacer_inertia_mm4 / (self.spacer_area_mm2 * self.spacer_od_mm / 2.0)

    # -- column stiffness --------------------------------------------------------------------
    @property
    def column_ei(self) -> float:
        """Bending stiffness of one column in N.m^2: spacer and board laminate in series over one pitch."""
        al, fr4 = material(self.spacer_material), material("fr4")
        i = self.spacer_inertia_mm4 * 1e-12
        flex = (self.spacer_length_mm * 1e-3) / (al["youngs_modulus_gpa"] * 1e9 * i) \
            + (self.board_thickness_mm * 1e-3) / (fr4["youngs_modulus_through_gpa"] * 1e9 * i)
        return self.joint_stiffness_factor * (self.pitch_mm * 1e-3) / flex

    @property
    def column_ei_spacer_only(self) -> float:
        return material(self.spacer_material)["youngs_modulus_gpa"] * 1e9 * self.spacer_inertia_mm4 * 1e-12

    @property
    def stack_ei(self) -> float:
        return N_COLUMNS * self.column_ei

    @property
    def line_mass_kg_m(self) -> float:
        """Mass of rods and spacers per metre of stack, all four columns."""
        fast = load("fasteners")["m3"]
        rod = val(fast["rod_mass_g_per_mm"])  # g/mm = kg/m
        al = material(self.spacer_material)
        spacer = self.spacer_area_mm2 * 1e-6 * al["density_kg_m3"] * self.spacer_length_mm / self.pitch_mm
        return N_COLUMNS * (rod + spacer)

    def spacer_mass_g(self, length_mm: float | None = None) -> float:
        al = material(self.spacer_material)
        length = self.spacer_length_mm if length_mm is None else length_mm
        return self.spacer_area_mm2 * length * al["density_kg_m3"] * 1e-6


# -- preload ---------------------------------------------------------------------------------------

@dataclass
class PreloadBudget:
    torque_nm: float
    nut_factor: float
    scatter: float
    nominal_n: float
    max_install_n: float
    min_install_n: float
    embedment_loss_n: float
    thermal_change_n: float      # magnitude for the temperature swing; gain when hot, loss when cold
    joint_compliance_m_per_n: float
    interfaces: int
    delta_t_k: float

    @property
    def min_launch_n(self) -> float:
        return self.min_install_n - self.embedment_loss_n

    @property
    def max_launch_n(self) -> float:
        return self.max_install_n

    @property
    def min_orbit_n(self) -> float:
        return self.min_launch_n - self.thermal_change_n

    @property
    def max_orbit_n(self) -> float:
        return self.max_install_n + self.thermal_change_n


def preload_from_torque(torque_nm: float, nut_factor: float, diameter_mm: float = 3.0) -> float:
    """F = T / (K d)."""
    return torque_nm / (nut_factor * diameter_mm * 1e-3)


def preload_budget(cage: Cage, stack_length_mm: float, boards: int, *, torque_nm: float | None = None,
                   nut_factor: float | None = None, scatter: float | None = None, delta_t_k: float = 60.0) -> PreloadBudget:
    """Rod preload at installation, after settling, and at the temperature extremes."""
    fast = load("fasteners")
    pre = fast["preload"]
    torque = float(val(fast["proposal"]["rod_nut_torque_nm"]) if torque_nm is None else torque_nm)
    k = float(val(pre["nut_factor"]) if nut_factor is None else nut_factor)
    s = float(val(pre["scatter_dry"]) if scatter is None else scatter)
    nominal = preload_from_torque(torque, k, fast["m3"]["nominal_diameter_mm"])
    rod, al, fr4 = material(cage.rod_material), material(cage.spacer_material), material("fr4")
    a_rod = val(fast["m3"]["stress_area_mm2"]) * 1e-6
    a_sp = cage.spacer_area_mm2 * 1e-6
    l_total = stack_length_mm * 1e-3
    l_fr4 = boards * cage.board_thickness_mm * 1e-3
    l_al = max(l_total - l_fr4, 0.0)
    compliance = l_total / (rod["youngs_modulus_gpa"] * 1e9 * a_rod) + l_al / (al["youngs_modulus_gpa"] * 1e9 * a_sp) \
        + l_fr4 / (fr4["youngs_modulus_through_gpa"] * 1e9 * a_sp)
    interfaces = 2 * boards + 2
    embed = interfaces * val(pre["embedment_um_per_interface"]) * 1e-6 / compliance
    mismatch = delta_t_k * ((al["cte_per_k"] - rod["cte_per_k"]) * l_al + (fr4["cte_through_per_k"] - rod["cte_per_k"]) * l_fr4)
    return PreloadBudget(torque_nm=torque, nut_factor=k, scatter=s, nominal_n=nominal, max_install_n=nominal * (1 + s),
                         min_install_n=nominal * (1 - s), embedment_loss_n=embed, thermal_change_n=abs(mismatch) / compliance,
                         joint_compliance_m_per_n=compliance, interfaces=interfaces, delta_t_k=delta_t_k)


# -- margins ---------------------------------------------------------------------------------------

def margin(allowable: float, applied: float, factor: float = 1.0) -> float:
    """Margin of safety: allowable / (factor x applied) - 1. Infinite when nothing is applied."""
    if applied <= 0:
        return math.inf
    return allowable / (factor * applied) - 1.0


def thread_shear_area_external_mm2(engagement_mm: float, minor_diameter_internal_mm: float) -> float:
    """Shear area of the male thread, sheared at the minor diameter of the female thread over 0.75 of the pitch."""
    return 0.75 * math.pi * minor_diameter_internal_mm * engagement_mm


def thread_shear_area_internal_mm2(engagement_mm: float, major_diameter_mm: float) -> float:
    """Shear area of the female thread, sheared at the major diameter of the male thread; 0.75 kept for tolerance (0.875 ideal)."""
    return 0.75 * math.pi * major_diameter_mm * engagement_mm


@dataclass
class BoltCheck:
    rod_material: str
    torque_nm: float
    preload_nominal_n: float
    preload_max_n: float
    external_per_rod_n: float
    rod_load_factor: float
    rod_force_max_n: float
    utilisation_nominal: float
    mos_rod_yield: float
    mos_rod_ultimate: float
    mos_nut_thread: float
    mos_spacer_yield: float
    bearing_stress_board_mpa: float
    notes: list[str] = field(default_factory=list)

    @property
    def positive(self) -> bool:
        return min(self.mos_rod_yield, self.mos_rod_ultimate, self.mos_nut_thread, self.mos_spacer_yield) >= 0


def bolt_check(cage: Cage, budget: PreloadBudget, *, external_per_rod_n: float = 0.0, column_moment_nm: float = 0.0,
               include_thermal: bool = False, rod_material: str | None = None) -> BoltCheck:
    """Rod tension, nut thread and spacer stress at the largest preload."""
    fast = load("fasteners")["m3"]
    fos = factors()
    rod = material(rod_material or cage.rod_material)
    al = material(cage.spacer_material)
    a_s = val(fast["stress_area_mm2"])
    a_sp = cage.spacer_area_mm2
    k_rod = rod["youngs_modulus_gpa"] * a_s
    k_sp = al["youngs_modulus_gpa"] * a_sp
    phi = k_rod / (k_rod + k_sp)  # share of an external axial load that goes into the rod
    f_max = budget.max_orbit_n if include_thermal else budget.max_launch_n
    rod_force = f_max + phi * external_per_rod_n
    nut_area = thread_shear_area_external_mm2(val(fast["nut_height_mm"]), val(fast["minor_diameter_mm"]))
    z_sp = cage.spacer_inertia_mm4 / (cage.spacer_od_mm / 2.0)
    spacer_stress = (f_max + (1 - phi) * external_per_rod_n) / a_sp + column_moment_nm * 1e3 / z_sp
    return BoltCheck(
        rod_material=rod_material or cage.rod_material, torque_nm=budget.torque_nm,
        preload_nominal_n=budget.nominal_n, preload_max_n=f_max, external_per_rod_n=external_per_rod_n,
        rod_load_factor=phi, rod_force_max_n=rod_force,
        utilisation_nominal=budget.nominal_n / (rod["yield_mpa"] * a_s),
        mos_rod_yield=margin(rod["yield_mpa"] * a_s, rod_force, fos["yield"]),
        mos_rod_ultimate=margin(rod["ultimate_mpa"] * a_s, rod_force, fos["ultimate"]),
        mos_nut_thread=margin(rod["shear_ultimate_mpa"] * nut_area, rod_force, fos["ultimate"]),
        mos_spacer_yield=margin(al["yield_mpa"], spacer_stress, fos["yield"]),
        bearing_stress_board_mpa=f_max / a_sp,
    )


def tapped_hole_check(torque_nm: float, engagement_mm: float, plate_material: str = "al6061-t6", *, nut_factor: float | None = None,
                      scatter: float | None = None, screw_material: str = "a4-80") -> dict[str, float]:
    """An M3 screw into a tapped plate at a given torque: screw tension and stripping of the plate thread."""
    fast = load("fasteners")
    pre = fast["preload"]
    fos = factors()
    k = float(val(pre["nut_factor"]) if nut_factor is None else nut_factor)
    s = float(val(pre["scatter_dry"]) if scatter is None else scatter)
    f_max = preload_from_torque(torque_nm, k) * (1 + s)
    screw, plate = material(screw_material), material(plate_material)
    a_s = val(fast["m3"]["stress_area_mm2"])
    strip = plate["shear_ultimate_mpa"] * thread_shear_area_internal_mm2(engagement_mm, fast["m3"]["nominal_diameter_mm"])
    return {"preload_max_n": f_max, "mos_screw_yield": margin(screw["yield_mpa"] * a_s, f_max, fos["yield"]),
            "mos_screw_ultimate": margin(screw["ultimate_mpa"] * a_s, f_max, fos["ultimate"]),
            "mos_plate_thread": margin(strip, f_max, fos["ultimate"])}


# -- span analysis ---------------------------------------------------------------------------------

@dataclass
class SpanResult:
    span_mm: float
    mass_g: float
    first_mode_hz: float
    design_acceleration_g: float
    random_grms: float
    column_moment_nm: float
    gapping_moment_allowable_nm: float
    preload_needed_n: float
    mos_gapping: float
    mos_spacer_yield: float
    mos_frequency: float
    tie_reaction_n: float
    governing: str

    @property
    def positive(self) -> bool:
        return min(self.mos_gapping, self.mos_spacer_yield, self.mos_frequency) >= 0

    def as_dict(self) -> dict:
        return asdict(self)


def gapping_moment_allowable(cage: Cage, preload_min_n: float) -> float:
    """Column bending moment (N.m) at which the tension edge of the spacer joint reaches zero stress."""
    return preload_min_n * cage.kern_radius_mm * 1e-3


def analyse_span(cage: Cage, span_mm: float, masses: list[tuple[float, float]], preload_min_n: float, *, preload_max_n: float | None = None,
                 q: float | None = None, spec: Spectrum | None = None, target_hz: float | None = None,
                 include_cage_mass: bool = True, axial_compression_per_column_n: float = 0.0, elements: int = 60) -> SpanResult:
    """Lateral check of the stack between two ties. ``masses`` is [(position mm from the lower tie, kg)]."""
    fos = factors()
    tgt = float(val(load("loads")["targets"]["stack_lateral_first_mode_hz"]) if target_hz is None else target_hz)
    length = span_mm * 1e-3
    pts = [(x * 1e-3, m) for x, m in masses]
    mu = cage.line_mass_kg_m if include_cage_mass else 0.0
    modal = beam.solve_beam(length, cage.stack_ei, masses=pts, mu=mu, ends=cage.ends, elements=elements,
                            axial_compression=N_COLUMNS * axial_compression_per_column_n)
    f1 = float(modal.frequencies_hz[0])
    acc = design_acceleration(f1, q, spec=spec)
    static = beam.solve_beam(length, cage.stack_ei, masses=pts, mu=mu, ends=cage.ends, acceleration=acc.total_g * G0, elements=elements,
                             axial_compression=N_COLUMNS * axial_compression_per_column_n)
    m_col = static.max_moment / N_COLUMNS
    allow = gapping_moment_allowable(cage, preload_min_n)
    al = material(cage.spacer_material)
    z_sp = cage.spacer_inertia_mm4 / (cage.spacer_od_mm / 2.0)
    f_max = preload_max_n if preload_max_n is not None else preload_min_n
    stress = f_max / cage.spacer_area_mm2 + m_col * 1e3 / z_sp
    mos = {"gapping": margin(allow, m_col, fos["gapping"]), "spacer_yield": margin(al["yield_mpa"], stress, fos["yield"]),
           "frequency": f1 / tgt - 1.0}
    total = sum(m for _, m in masses) + mu * length
    return SpanResult(span_mm=span_mm, mass_g=1000 * sum(m for _, m in masses), first_mode_hz=f1, design_acceleration_g=acc.total_g,
                      random_grms=acc.random_grms, column_moment_nm=m_col, gapping_moment_allowable_nm=allow,
                      preload_needed_n=fos["gapping"] * m_col / (cage.kern_radius_mm * 1e-3),
                      mos_gapping=mos["gapping"], mos_spacer_yield=mos["spacer_yield"], mos_frequency=mos["frequency"],
                      tie_reaction_n=max(static.reactions), governing=min(mos, key=mos.get))


def axial_stack_mass_limit_kg(cage: Cage, preload_min_n: float, spec: Spectrum | None = None) -> float:
    """Largest stack mass between the end adapters that leaves every spacer in compression under the axial case."""
    fos = factors()
    return N_COLUMNS * preload_min_n / (fos["gapping"] * rigid_acceleration_g(spec) * G0)


def station_mass_limit_kg(cage: Cage, preload_min_n: float, *, lateral_g: float, board_mode_hz: float = 300.0,
                          spec: Spectrum | None = None) -> dict[str, float]:
    """Largest mass of one station: no slip of the clamped corners sideways, no relief of the corner clamp along the stack."""
    fast = load("fasteners")["preload"]
    fos = factors()
    mu = val(fast["friction_board_spacer"])
    slip = N_COLUMNS * 2 * mu * preload_min_n / (fos["slip"] * lateral_g * G0)
    q_board = val(load("loads")["design_case"]["q_board"])
    normal = design_acceleration(board_mode_hz, q_board, spec=spec).total_g
    relief = N_COLUMNS * preload_min_n / (fos["gapping"] * normal * G0)
    return {"slip_kg": slip, "clamp_relief_kg": relief, "limit_kg": min(slip, relief), "board_normal_g": normal}


def worst_lateral_g(f_low: float, f_high: float | None = None, q: float | None = None, spec: Spectrum | None = None) -> float:
    """Largest design acceleration for a first mode anywhere between f_low and f_high."""
    spec = spec or spectrum()
    f_high = f_low if f_high is None else max(f_low, f_high)
    cands = [f_low, f_high] + [f for f, _ in spec.points if f_low < f < f_high]
    return max(design_acceleration(f, q, spec=spec).total_g for f in cands)


# -- spacer joint without tension: one-sided opening -----------------------------------------------

def _annulus_contact(ro: float, ri: float, y0: float, n: int = 800) -> tuple[float, float, float]:
    """Force, moment and peak of a unit-slope compressive stress field max(0, y - y0) on an annulus."""
    import numpy as np

    y = np.linspace(-ro, ro, n + 1)
    width = 2.0 * (np.sqrt(np.clip(ro**2 - y**2, 0, None)) - np.sqrt(np.clip(ri**2 - y**2, 0, None)))
    s = np.clip(y - y0, 0, None)
    f = float(np.trapezoid(s * width, y))
    m = float(np.trapezoid(s * width * y, y))
    return f, m, ro - y0


def contact_peak_factor(cage: Cage, eccentricity_mm: float) -> float:
    """Peak contact stress over mean stress (F / A) of a spacer joint that cannot carry tension.

    Up to the kern radius the joint is closed and the factor is 1 + e / r_kern. Beyond it one side
    opens and the factor is found from the equilibrium of the compressed part.
    """
    ro, ri = cage.spacer_od_mm / 2.0, cage.spacer_bore_mm / 2.0
    rk = cage.kern_radius_mm
    e = abs(eccentricity_mm)
    if e <= rk:
        return 1.0 + e / rk
    if e >= ro:
        return math.inf
    lo, hi = -ro, ro * (1 - 1e-6)
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        f, m, _ = _annulus_contact(ro, ri, mid)
        if m / f < e:
            lo = mid
        else:
            hi = mid
    f, m, peak = _annulus_contact(ro, ri, 0.5 * (lo + hi))
    return peak * cage.spacer_area_mm2 / f


#: largest eccentricity accepted for a partly open joint, as a share of the spacer outer radius (assumed)
OPEN_JOINT_ECCENTRICITY_CAP = 0.6


def column_moment_allowable(cage: Cage, preload_min_n: float, preload_max_n: float, criterion: str = "no_gapping") -> float:
    """Allowable column bending moment in N.m, before the factor of safety on load.

    ``no_gapping``: the joint stays closed at the smallest preload (resultant inside the kern).
    ``partial_opening``: one side may open; the peak contact stress stays under the yield allowable
    at both preload extremes and the resultant stays within a capped eccentricity.
    """
    if criterion == "no_gapping":
        return gapping_moment_allowable(cage, preload_min_n)
    if criterion != "partial_opening":
        raise ValueError("criterion must be no_gapping or partial_opening")
    al = material(cage.spacer_material)
    allow = al["yield_mpa"] / factors()["yield"]
    a = cage.spacer_area_mm2
    e_cap = OPEN_JOINT_ECCENTRICITY_CAP * cage.spacer_od_mm / 2.0

    def ok(moment_nm: float) -> bool:
        for f in (preload_min_n, preload_max_n):
            e = moment_nm * 1e3 / f
            if e > e_cap and f == preload_min_n:
                return False
            if contact_peak_factor(cage, e) * f / a > allow:
                return False
        return True

    lo, hi = 0.0, preload_max_n * cage.spacer_od_mm / 2.0 * 1e-3
    if not ok(1e-9):
        return 0.0
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        if ok(mid):
            lo = mid
        else:
            hi = mid
    return lo
