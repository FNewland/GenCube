"""Board first mode: Ritz plate model against a closed form, limiting cases and the published range."""

import math

import pytest

from gencube.mech.board import (PlateModel, board_mode, corner_supported_square_closed_form, pc104_board, steinberg_allowable_mm,
                                tray_first_mode)


def test_square_plate_on_four_corners_matches_closed_form():
    side, h, e, rho = 0.1, 0.0016, 22e9, 1850.0
    model = PlateModel(a=side, b=side, thickness=h, youngs_modulus=e, poisson=0.3, density=rho,
                       supports=[(0, 0), (side, 0), (0, side), (side, side)])
    assert model.first_mode() == pytest.approx(corner_supported_square_closed_form(side, h, e, rho), rel=0.01)


def test_converged_with_polynomial_degree():
    low, high = pc104_board(degree=7).first_mode(), pc104_board(degree=11).first_mode()
    assert low == pytest.approx(high, rel=0.01)
    # the clamped-pad value converges slowly from above; it is reported as an upper estimate
    c17, c19, c21 = (pc104_board(clamped_pads=True, degree=d).first_mode() for d in (17, 19, 21))
    assert c17 > c19 > c21 and c19 == pytest.approx(c21, rel=0.02)


def test_frequency_scales_with_inverse_root_of_mass():
    bare = pc104_board()
    heavy = pc104_board(4 * bare.plate_mass)
    assert heavy.first_mode() == pytest.approx(bare.first_mode() / 2.0, rel=1e-6)


def test_frequency_scales_with_root_of_modulus():
    assert pc104_board(youngs_modulus_gpa=26.0).first_mode() / pc104_board(youngs_modulus_gpa=13.0).first_mode() == pytest.approx(math.sqrt(2), rel=1e-6)


def test_real_hole_positions_are_used_and_matter():
    real = pc104_board()
    expected = sorted([(0.00508, 0.00508), (0.08509, 0.00508), (0.00889, 0.090805), (0.08255, 0.090805)])
    assert all(a == pytest.approx(b) for got, want in zip(sorted(real.supports), expected) for a, b in zip(got, want))
    corners = PlateModel(a=real.a, b=real.b, thickness=real.thickness, youngs_modulus=real.youngs_modulus, poisson=real.poisson,
                         density=real.density, supports=[(0, 0), (real.a, 0), (0, real.b), (real.a, real.b)])
    assert real.first_mode() > 1.2 * corners.first_mode()  # supports inset from the corners stiffen the board


def test_clamped_pads_are_stiffer_than_point_supports():
    r = board_mode(100.0)
    assert r.lower_hz < r.nominal_point_hz < r.nominal_clamped_hz < r.upper_hz


def test_bare_board_brackets_the_measured_value():
    """Cal Poly measured 397.5 Hz for a bare board on four screws (research note 10, A6.1)."""
    r = board_mode()
    assert r.mass_g == pytest.approx(25.6, abs=0.3)
    assert r.nominal_point_hz < 397.5 < r.nominal_clamped_hz


@pytest.mark.parametrize("mass", [None, 60.0, 100.0])
def test_bracket_overlaps_published_range(mass):
    assert board_mode(mass).overlaps_published


def test_added_mass_lowers_the_mode():
    values = [board_mode(m).nominal_point_hz for m in (60.0, 100.0, 150.0)]
    assert values == sorted(values, reverse=True)


def test_point_mass_at_centre_is_worse_than_spread_mass():
    spread = pc104_board(0.1).first_mode()
    base = pc104_board()
    lumped = pc104_board(point_masses=[(base.a / 2, base.b / 2, 0.1 - base.plate_mass)]).first_mode()
    assert lumped < spread


def test_steinberg_formula_value():
    # Z = 0.00022 x 3.55 / (1 x 0.063 x 1 x 1) inches for a one-inch part on a PC/104 edge
    assert steinberg_allowable_mm(90.17, 25.4) == pytest.approx(0.00022 * 3.55 / 0.06299 * 25.4, rel=1e-3)
    assert steinberg_allowable_mm(90.17, 25.4, component_constant=2.25) < steinberg_allowable_mm(90.17, 25.4)


def test_tray_with_wheel_meets_target():
    f = tray_first_mode(2.5, 180.0, (45.085, 42.0))
    assert f > 150.0
    assert tray_first_mode(1.0, 180.0, (45.085, 42.0)) < f
