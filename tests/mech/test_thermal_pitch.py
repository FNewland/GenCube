"""Thermal conductance of the tie and the pitch decision table."""

import math

import pytest

from gencube.mech.pitch import adapter_fit, boards_per_height, engagement_mm, pitch_for_engagement, pitch_row, pitch_table, proposal
from gencube.mech.thermal import bar, parallel, reference_bracket, series, tie_as_t1


def test_reference_bracket_reproduces_the_research_value():
    assert bar(167.9, 60.0, 30.0) == pytest.approx(0.336, abs=0.001)
    assert reference_bracket() == pytest.approx(0.137, abs=0.001)


def test_spacer_conductance_matches_research_note():
    assert bar(167.9, 20.2, 15.0) == pytest.approx(0.226, abs=0.001)


def test_series_and_parallel_limits():
    assert series(1.0, 1.0) == 0.5
    assert series(2.0, math.inf) == 2.0
    assert series(2.0, 0.0) == 0.0
    assert parallel(0.1, 0.2) == pytest.approx(0.3)


def test_tie_range_and_limiting_case():
    r = tie_as_t1()
    assert r.low_w_k < r.high_w_k < r.conduction_only_w_k          # joints only ever lower the conductance
    assert r.per_corner_low_w_k < 0.0125                           # the measured spacer joint dominates the low end
    assert r.capacity_low_w == pytest.approx(r.low_w_k * 20.0)
    assert r.capacity_low_w < 4.0 <= r.capacity_high_w and r.meets_t1_only_if_measured
    assert tie_as_t1(corners=2).high_w_k == pytest.approx(r.high_w_k / 2)
    assert tie_as_t1(plate_path_length_mm=24.0).conduction_only_w_k < r.conduction_only_w_k


def test_engagement_values_of_research_note():
    assert engagement_mm(15.0) == pytest.approx(8.24)
    assert engagement_mm(15.24) == pytest.approx(8.00)
    assert engagement_mm(16.0) == pytest.approx(7.24)
    assert pitch_for_engagement(engagement_mm(15.7)) == pytest.approx(15.7)
    lo, hi = proposal()["catalogue_compliant_pitch_range_mm"]
    assert lo == pytest.approx(16.89) and hi == pytest.approx(19.56)


def test_no_candidate_is_inside_the_catalogue_line():
    rows = pitch_table()
    assert [r.pitch_mm for r in rows] == [15.0, 15.24, 16.0, 16.84]
    assert not any(r.engagement_within_catalogue for r in rows)
    assert rows[-1].engagement_over_catalogue_max_mm == pytest.approx(0.05, abs=0.01)   # the 15.24 mm spacer reading lands on the maximum
    assert rows[-1].confidence == "derived"


def test_heights_and_boards_per_u():
    r15, r16 = pitch_row(15.0), pitch_row(16.0)
    assert r15.free_height_mm == pytest.approx(13.4) and r15.socket_to_board_gap_mm == pytest.approx(2.35)
    assert r15.fits_pumpkin_heights and r16.fits_librecube_heights
    assert r15.tie_plate_band_mm == pytest.approx(2.4)
    assert (r15.boards_per_1u, r16.boards_per_1u) == (6, 5)
    assert r15.boards_per_1u_with_one_blank == r15.boards_per_1u - 1
    assert boards_per_height(15.0, 92.0, 5.0, 8.0, 1.6) == 6 and boards_per_height(15.0, 89.5, 5.0, 8.0, 1.6) == 5


def test_adapter_blank_takes_one_slot():
    a = adapter_fit(15.0)
    assert a.fits and a.minimum_pair_pitch_mm == pytest.approx(28.6)        # research note 10, B1.4: 28 to 29 mm
    assert a.pair_pitch_mm == pytest.approx(28.6)        # ruling R3: one pitch plus the hardware design's 13.6 mm, no longer two pitches
    assert 3.68 <= a.lower_engagement_mm <= 6.35 and 4.34 <= a.upper_engagement_mm <= 7.24
    assert a.lower_spacer_mm + 1.6 + a.upper_spacer_mm + 1.6 == pytest.approx(28.6)   # ruling R3: was 30.0 (two pitches)
    assert a.confidence == "unknown"                                         # rests on two body heights that were not read
    # ruling R3: the spacing with a blank is the hardware design's figure at any pitch, so a 13 mm pitch no longer fails for lack of room
    assert adapter_fit(13.0).pair_pitch_mm == pytest.approx(28.6) and adapter_fit(16.0).pair_pitch_mm == pytest.approx(28.6)


def test_proposal_is_a_proposal():
    p = proposal()
    assert p["pitch_mm"] == 15.0 and p["status"].startswith("decided")   # ruling R1: 15.0 mm, read from the profile
