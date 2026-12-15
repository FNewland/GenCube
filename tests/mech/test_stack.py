"""Stack cage model: section properties, preload budget, bolt and thread checks, span analysis."""

import math

import pytest

from gencube.mech import beam
from gencube.mech.data import load, material, val
from gencube.mech.loads import G0, design_acceleration
from gencube.mech.stack import (Cage, analyse_span, axial_stack_mass_limit_kg, bolt_check, column_moment_allowable, contact_peak_factor,
                                gapping_moment_allowable, margin, preload_budget, preload_from_torque, station_mass_limit_kg,
                                tapped_hole_check, thread_shear_area_external_mm2, worst_lateral_g)

CAGE = Cage.from_data(15.0)
BUDGET = preload_budget(CAGE, 89.6, 6)


def test_spacer_section_closed_forms():
    ro, ri = 3.0, 1.6
    assert CAGE.spacer_length_mm == pytest.approx(13.4)
    assert CAGE.spacer_area_mm2 == pytest.approx(math.pi * (ro**2 - ri**2))
    assert CAGE.kern_radius_mm == pytest.approx((ro**2 + ri**2) / (4 * ro))
    # same section as research note 11 A6 (20.2 mm2), so thermal and structural models describe one part
    assert CAGE.spacer_area_mm2 == pytest.approx(20.2, abs=0.05)


def test_column_stiffness_is_softened_by_the_board_laminate():
    assert CAGE.column_ei < CAGE.column_ei_spacer_only
    stiff = Cage.from_data(15.0, board_thickness_mm=1e-9)
    assert stiff.column_ei == pytest.approx(stiff.column_ei_spacer_only, rel=1e-6)
    assert Cage.from_data(15.0, joint_stiffness_factor=0.5).stack_ei == pytest.approx(0.5 * CAGE.stack_ei)


def test_nut_factor_against_the_ecss_m4_row():
    """ECSS-E-HB-32-23A: 1.7 N.m gives 2970 N on an unlubricated A2-70 M4, so K = 0.143; 0.2 is the lower-preload side."""
    row = load("fasteners")["torque_values"]["ecss_m4_a2_70_unlubricated"]
    k = row["nominal_nm"] / (0.004 * row["preload_n"])
    assert k == pytest.approx(0.143, abs=0.001)
    assert preload_from_torque(1.7, k, 4.0) == pytest.approx(2970, rel=1e-6)
    assert val(load("fasteners")["preload"]["nut_factor"]) > k


def test_preload_budget_arithmetic():
    b = BUDGET
    assert b.nominal_n == pytest.approx(1.0 / (0.2 * 0.003))
    assert b.max_install_n == pytest.approx(1.35 * b.nominal_n) and b.min_install_n == pytest.approx(0.65 * b.nominal_n)
    assert b.interfaces == 14
    assert b.min_launch_n == pytest.approx(b.min_install_n - b.embedment_loss_n)
    assert 0 < b.min_orbit_n < b.min_launch_n < b.nominal_n < b.max_launch_n < b.max_orbit_n


def test_thermal_preload_change_limit_cases():
    assert preload_budget(CAGE, 89.6, 6, delta_t_k=0.0).thermal_change_n == 0.0
    same = Cage.from_data(15.0, spacer_material="a4-80")
    al, st, fr4 = material("al6061-t6"), material("a4-80"), material("fr4")
    # steel spacers on a steel rod leave only the laminate mismatch
    b = preload_budget(same, 89.6, 6)
    expected = 60.0 * (fr4["cte_through_per_k"] - st["cte_per_k"]) * 6 * 1.6e-3 / b.joint_compliance_m_per_n
    assert b.thermal_change_n == pytest.approx(expected, rel=1e-9)
    assert preload_budget(CAGE, 89.6, 6).thermal_change_n > 0 and al["cte_per_k"] > st["cte_per_k"]


def test_margin_definition():
    assert margin(110.0, 100.0, 1.1) == pytest.approx(0.0)
    assert margin(100.0, 0.0) == math.inf


def test_bolt_check_findings_with_research_torques():
    ok = bolt_check(CAGE, preload_budget(CAGE, 89.6, 6, torque_nm=1.0))
    assert ok.positive and ok.mos_rod_yield == pytest.approx(600 * 5.03 / (1.1 * 2250) - 1, rel=1e-6)
    assert 0.5 <= ok.utilisation_nominal <= 0.8  # inside the ECSS guidance
    hot = bolt_check(CAGE, preload_budget(CAGE, 89.6, 6, torque_nm=1.0), include_thermal=True)
    assert 0 <= hot.mos_rod_yield < ok.mos_rod_yield
    b122 = preload_budget(CAGE, 89.6, 6, torque_nm=1.22)
    assert bolt_check(CAGE, b122).mos_rod_yield < 0.005                 # the GomSpace M3 value leaves no yield margin on A4-80 with dry scatter
    assert bolt_check(CAGE, b122, rod_material="a2-70").mos_rod_yield < -0.2
    assert bolt_check(CAGE, preload_budget(CAGE, 89.6, 6, torque_nm=1.0), rod_material="a2-70").mos_rod_yield < 0


def test_external_load_goes_to_rod_by_stiffness_share():
    c = bolt_check(CAGE, BUDGET, external_per_rod_n=100.0)
    k_rod, k_sp = 193 * 5.03, 68.9 * CAGE.spacer_area_mm2
    assert c.rod_load_factor == pytest.approx(k_rod / (k_rod + k_sp))
    assert c.rod_force_max_n == pytest.approx(BUDGET.max_launch_n + c.rod_load_factor * 100.0)


def test_thread_checks():
    assert thread_shear_area_external_mm2(2.4, 2.459) == pytest.approx(0.75 * math.pi * 2.459 * 2.4)
    tap = tapped_hole_check(1.0, 3.0)
    assert tap["mos_plate_thread"] > 0 and tap["mos_screw_yield"] > 0
    assert tapped_hole_check(1.22, 1.5)["mos_plate_thread"] < 0   # too little thread strips


def test_contact_factor_limits_and_continuity():
    rk = CAGE.kern_radius_mm
    assert contact_peak_factor(CAGE, 0.0) == 1.0
    assert contact_peak_factor(CAGE, rk) == pytest.approx(2.0)
    assert contact_peak_factor(CAGE, rk * 1.001) == pytest.approx(2.0, abs=0.01)   # closed and open branches meet
    vals = [contact_peak_factor(CAGE, e) for e in (1.0, 1.4, 1.8, 2.2, 2.6)]
    assert vals == sorted(vals)
    assert contact_peak_factor(CAGE, 3.0) == math.inf


def test_moment_allowables():
    f_min, f_max = BUDGET.min_launch_n, BUDGET.max_launch_n
    strict = column_moment_allowable(CAGE, f_min, f_max)
    assert strict == pytest.approx(f_min * CAGE.kern_radius_mm * 1e-3) == gapping_moment_allowable(CAGE, f_min)
    relaxed = column_moment_allowable(CAGE, f_min, f_max, "partial_opening")
    assert strict < relaxed <= f_min * 0.6 * 3.0e-3 * (1 + 1e-6)
    with pytest.raises(ValueError):
        column_moment_allowable(CAGE, f_min, f_max, "other")


def test_span_analysis_against_hand_calculation():
    span, m = 60.0, 0.1
    r = analyse_span(CAGE, span, [(span / 2, m)], BUDGET.min_launch_n, preload_max_n=BUDGET.max_launch_n, include_cage_mass=False)
    f = beam.f_central_mass(span / 1000, CAGE.stack_ei, m)
    assert r.first_mode_hz == pytest.approx(f, rel=1e-6)
    acc = design_acceleration(f)
    assert r.design_acceleration_g == pytest.approx(acc.total_g)
    m_col = m * acc.total_g * G0 * (span / 1000) / 4 / 4
    assert r.column_moment_nm == pytest.approx(m_col, rel=1e-6)
    assert r.mos_gapping == pytest.approx(BUDGET.min_launch_n * CAGE.kern_radius_mm * 1e-3 / (1.1 * m_col) - 1, rel=1e-6)
    assert r.preload_needed_n == pytest.approx(1.1 * m_col / (CAGE.kern_radius_mm * 1e-3), rel=1e-6)
    assert r.tie_reaction_n == pytest.approx(m * acc.total_g * G0 / 2, rel=1e-6)


def test_fixed_ends_are_the_stiffer_bound():
    pinned = analyse_span(CAGE, 90.0, [(45.0, 0.3)], BUDGET.min_launch_n)
    fixed = analyse_span(Cage.from_data(15.0, ends="fixed"), 90.0, [(45.0, 0.3)], BUDGET.min_launch_n)
    assert fixed.first_mode_hz > 1.8 * pinned.first_mode_hz


def test_station_and_axial_limits():
    lat = worst_lateral_g(150.0, 2000.0)
    assert lat == pytest.approx(design_acceleration(800.0).total_g)   # the peak of f x PSD is at the end of the plateau
    st = station_mass_limit_kg(CAGE, BUDGET.min_launch_n, lateral_g=lat)
    assert st["slip_kg"] == pytest.approx(4 * 2 * 0.2 * BUDGET.min_launch_n / (1.1 * lat * G0))
    assert st["limit_kg"] == min(st["slip_kg"], st["clamp_relief_kg"])
    assert axial_stack_mass_limit_kg(CAGE, BUDGET.min_launch_n) > 2.0
