"""Spectra, Miles' equation and the beam solver, each against an independent result."""

import math

import pytest

from gencube.mech import beam
from gencube.mech.loads import design_acceleration, factors, miles_grms, rigid_acceleration_g, sdof_response_grms, spectrum


@pytest.mark.parametrize("name,stated", [("qualification_composite", 14.5), ("gevs_qualification", 14.1), ("gevs_acceptance", 10.0), ("gevs_workmanship", 6.8)])
def test_grms_closed_form_numerical_and_stated(name, stated):
    s = spectrum(name)
    assert s.grms() == pytest.approx(s.grms_numerical(), rel=1e-4)
    assert s.grms() == pytest.approx(stated, abs=0.06)


def test_psd_interpolation_at_breakpoints_and_slope():
    s = spectrum("qualification_composite")
    assert s.psd(50) == pytest.approx(0.16)
    assert s.psd(400) == pytest.approx(0.16)
    assert s.psd(1350) == pytest.approx(0.056)
    assert s.psd(1600) == pytest.approx(0.056)
    # -6 dB per octave above 800 Hz: a quarter at twice the frequency would be 0.04, the floor of 0.056 comes first
    assert s.psd(1000) == pytest.approx(0.16 * (800 / 1000) ** 2, rel=0.01)
    assert s.psd(5) == s.psd(20) and s.psd(5000) == s.psd(2000)


@pytest.mark.parametrize("f,q", [(150, 10), (300, 15), (500, 29)])
def test_miles_matches_integrated_response_on_the_plateau(f, q):
    assert miles_grms(f, q, 0.16) == pytest.approx(sdof_response_grms(f, q, spectrum()), rel=0.02)


def test_design_acceleration_sum_and_rss():
    a = design_acceleration(300, 15)
    assert a.total_g == pytest.approx(21.3 + 3 * math.sqrt(math.pi / 2 * 300 * 15 * 0.16), rel=1e-6)
    b = design_acceleration(300, 15, combination="rss")
    assert b.total_g < a.total_g
    assert rigid_acceleration_g() == pytest.approx(21.3 + 3 * spectrum().grms())


def test_factors_of_safety_values():
    f = factors()
    assert f["yield"] == 1.1 and f["ultimate"] == 1.25


L, EI = 0.1, 8.0


def test_uniform_beam_pinned():
    r = beam.solve_beam(L, EI, mu=5.0, acceleration=100.0)
    assert r.frequencies_hz[0] == pytest.approx(beam.f_uniform(L, EI, 5.0), rel=1e-5)
    assert r.max_moment == pytest.approx(5.0 * 100.0 * L**2 / 8, rel=1e-6)
    assert r.reactions[0] == pytest.approx(5.0 * 100.0 * L / 2, rel=1e-6)
    assert r.max_deflection == pytest.approx(5 * 5.0 * 100.0 * L**4 / (384 * EI), rel=1e-5)


def test_uniform_beam_fixed():
    r = beam.solve_beam(L, EI, mu=5.0, ends="fixed", acceleration=100.0)
    assert r.frequencies_hz[0] == pytest.approx(beam.f_uniform(L, EI, 5.0, "fixed"), rel=1e-4)
    assert r.max_moment == pytest.approx(5.0 * 100.0 * L**2 / 12, rel=1e-6)


@pytest.mark.parametrize("ends", ["pinned", "fixed"])
def test_central_mass(ends):
    r = beam.solve_beam(L, EI, masses=[(L / 2, 0.5)], ends=ends, acceleration=100.0)
    assert r.frequencies_hz[0] == pytest.approx(beam.f_central_mass(L, EI, 0.5, ends), rel=1e-6)
    assert r.max_moment == pytest.approx(0.5 * 100.0 * L / (4 if ends == "pinned" else 8), rel=1e-6)


def test_axial_compression_lowers_frequency_as_root_of_one_minus_ratio():
    p = 0.5 * beam.euler_load(L, EI)
    r = beam.solve_beam(L, EI, mu=5.0, axial_compression=p)
    assert r.frequencies_hz[0] == pytest.approx(beam.f_uniform(L, EI, 5.0) * math.sqrt(0.5), rel=1e-4)


def test_point_load_statics_match_the_solver():
    loads = [(0.03, 1.0), (0.07, 2.0), (0.09, 0.5)]
    r = beam.solve_beam(L, EI, masses=loads, acceleration=10.0)
    assert beam.pinned_moment_point_loads(L, [(x, m * 10.0) for x, m in loads]) == pytest.approx(r.max_moment, rel=1e-6)


def test_dunkerley_is_a_lower_bound():
    masses = [(0.02, 0.2), (0.05, 0.1), (0.08, 0.3)]
    exact = beam.solve_beam(L, EI, masses=masses).frequencies_hz[0]
    inv = sum(m * beam.pinned_flexibility(L, EI, x) for x, m in masses)
    assert 1 / (2 * math.pi * math.sqrt(inv)) <= exact * (1 + 1e-9)


def test_mass_outside_span_is_refused():
    with pytest.raises(ValueError):
        beam.solve_beam(L, EI, masses=[(0.2, 1.0)])
