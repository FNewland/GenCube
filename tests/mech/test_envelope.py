"""Pre-analysed envelope table and the stack lookup."""

import random
from pathlib import Path

import pytest

from gencube.mech import beam
from gencube.mech.envelope import (CRITERIA, Station, build_band, check_span, check_stack, envelope, layout, table_limit_midspan_g)
from gencube.mech.loads import factors
from gencube.mech.stack import Cage, analyse_span, column_moment_allowable

REPO = Path(__file__).resolve().parents[2]
ENV = envelope()
BAND = ENV["bands"]["gc-a"]
CAGE = Cage.from_data(BAND["pitch_mm"])


def test_table_file_states_status_factors_and_measurements():
    assert ENV["schema"] == "gencube.mech.stack_envelope/1"
    assert "not for flight" in ENV["status"]
    assert ENV["criterion_of_record"] == "no_gapping"
    assert ENV["factors_of_safety"]["yield"]["value"] == 1.1 and "ECSS" in ENV["factors_of_safety"]["yield"]["source"]
    assert ENV["factors_of_safety"]["gapping"]["confidence"] == "assumed"
    joined = " ".join(ENV["measurements_on_first_hardware"])
    assert "joint conductance" in joined and "stiffness" in joined
    assert set(ENV["bands"]) == {"gc-a", "gc-b"}


def test_table_on_disk_matches_the_code():
    fresh = build_band("gc-a", BAND["pitch_mm"])
    assert fresh["preload"] == BAND["preload"]
    assert fresh["column_moment_allowable_nm"] == BAND["column_moment_allowable_nm"]
    assert fresh["station_mass_limit_g"] == BAND["station_mass_limit_g"]
    for a, b in zip(fresh["spans"], BAND["spans"]):
        assert a["span_mm"] == b["span_mm"]
        for c in CRITERIA:
            assert a[c]["max_mass_midspan_g"] == pytest.approx(b[c]["max_mass_midspan_g"], rel=1e-3)
            assert a[c]["max_mass_per_board_g"] == pytest.approx(b[c]["max_mass_per_board_g"], rel=1e-3)


def test_limits_fall_with_span_and_relaxed_criterion_allows_more():
    for c in CRITERIA:
        mids = [r[c]["max_mass_midspan_g"] for r in BAND["spans"]]
        assert mids == sorted(mids, reverse=True)
    for r in BAND["spans"]:
        assert r["partial_opening"]["max_mass_midspan_g"] >= r["no_gapping"]["max_mass_midspan_g"]
        assert r["no_gapping"]["first_mode_at_limit_hz"] >= ENV["target_first_mode_hz"] - 0.5
        assert r["no_gapping"]["max_span_mass_spread_g"] >= r["no_gapping"]["max_mass_midspan_g"] - 0.2


@pytest.mark.parametrize("criterion", CRITERIA)
def test_tabulated_limit_has_zero_margin_in_the_direct_analysis(criterion):
    """Margins are positive just under the tabulated mass and negative just over it."""
    allow = BAND["column_moment_allowable_nm"][criterion]
    sf = factors()["gapping"]
    for row in BAND["spans"][1:6]:
        span, m = row["span_mm"], row[criterion]["max_mass_midspan_g"] / 1000.0
        f_min = BAND["preload"]["min_launch_n"]
        under = analyse_span(CAGE, span, [(span / 2, 0.98 * m)], f_min)
        over = analyse_span(CAGE, span, [(span / 2, 1.02 * m)], f_min)
        assert under.column_moment_nm * sf <= allow and under.first_mode_hz >= ENV["target_first_mode_hz"]
        assert over.column_moment_nm * sf > allow or over.first_mode_hz < ENV["target_first_mode_hz"]


def test_moment_allowables_in_table_match_stack_model():
    f_min, f_max = BAND["preload"]["min_launch_n"], BAND["preload"]["max_launch_n"]
    for c in CRITERIA:
        assert BAND["column_moment_allowable_nm"][c] == pytest.approx(column_moment_allowable(CAGE, f_min, f_max, c), rel=2e-3)


def test_lookup_agrees_with_table_for_a_mass_at_mid_span():
    """The closed-form lookup reproduces the finite-element table for the tabulated case, a few per cent on the safe side."""
    f_min = BAND["preload"]["min_launch_n"]
    for row in BAND["spans"][1:7]:
        span, limit = row["span_mm"], row["no_gapping"]["max_mass_midspan_g"]
        assert table_limit_midspan_g(BAND, span, "no_gapping") == limit
        at_limit = check_span(BAND, 0.0, span, [Station("a", span / 2, limit)], "no_gapping", ENV["target_first_mode_hz"])
        direct = analyse_span(CAGE, span, [(span / 2, limit / 1000.0)], f_min)
        assert 1.0 - 1e-3 <= at_limit.column_moment_nm / direct.column_moment_nm <= 1.08
        assert -0.08 <= at_limit.mos_joint <= 1e-3
        assert check_span(BAND, 0.0, span, [Station("a", span / 2, 0.85 * limit)], "no_gapping", ENV["target_first_mode_hz"]).ok
        assert not check_span(BAND, 0.0, span, [Station("a", span / 2, 1.03 * limit)], "no_gapping", ENV["target_first_mode_hz"]).ok
        assert at_limit.equivalent_midspan_mass_g == pytest.approx(limit, rel=1e-6)


def test_lookup_never_passes_a_span_the_direct_analysis_fails():
    rng = random.Random(7)
    f_min = BAND["preload"]["min_launch_n"]
    allow = BAND["column_moment_allowable_nm"]["no_gapping"]
    sf = factors()["gapping"]
    passed = 0
    for _ in range(120):
        span = rng.choice([30.0, 45.0, 60.0, 75.0, 90.0, 120.0])
        n = rng.randint(1, 5)
        xs = sorted(rng.uniform(0.05 * span, 0.95 * span) for _ in range(n))
        ms = [rng.uniform(5.0, 160.0) / n for _ in range(n)]
        look = check_span(BAND, 0.0, span, [Station(f"s{i}", x, m) for i, (x, m) in enumerate(zip(xs, ms))], "no_gapping", ENV["target_first_mode_hz"])
        direct = analyse_span(CAGE, span, [(x, m / 1000.0) for x, m in zip(xs, ms)], f_min)
        assert look.first_mode_lower_bound_hz <= direct.first_mode_hz * (1 + 1e-6) <= look.first_mode_upper_bound_hz * (1 + 0.02) or n == 1
        assert look.column_moment_nm >= direct.column_moment_nm * (1 - 1e-6)
        if look.ok:
            passed += 1
            assert direct.column_moment_nm * sf <= allow and direct.first_mode_hz >= ENV["target_first_mode_hz"]
    assert 10 < passed < 110   # the sample holds both verdicts


def test_light_stack_inside_envelope_needs_nothing():
    stations, length = layout([40.0, 40.0])
    r = check_stack(stations, length, size="1U")
    assert r.ok and r.complete and not r.actions and not r.proposed_ties_mm
    assert r.messages == [("check.ok", {})]


def test_heavy_stack_gets_ties_between_stations_and_then_passes():
    masses = [100.0, 120.0, 80.0, 90.0, 110.0, 70.0]
    stations, length = layout(masses)
    r = check_stack(stations, length, size="1U")
    assert not r.ok and r.proposed_ties_mm
    zs = [s.z_mm for s in stations]
    for z in r.proposed_ties_mm:
        assert any(a < z < b and z == pytest.approx(a + BAND["pitch_mm"] / 2) for a, b in zip(zs, zs[1:]))   # a tie sits in a gap between boards
    assert all(sp.ok for sp in r.spans_after)
    again = check_stack(stations, length, size="1U", ties_mm=r.proposed_ties_mm)
    assert again.ok and not again.proposed_ties_mm


def test_relaxed_criterion_needs_no_more_ties():
    stations, length = layout([100.0, 120.0, 80.0, 90.0, 110.0, 70.0])
    strict = check_stack(stations, length, size="1U")
    relaxed = check_stack(stations, length, size="1U", criterion="partial_opening")
    assert len(relaxed.proposed_ties_mm) <= len(strict.proposed_ties_mm)


def test_station_over_limit_goes_on_a_tied_tray():
    stations, length = layout([60.0, BAND["station_mass_limit_g"] + 50.0, 60.0])
    r = check_stack(stations, length, size="1U")
    assert not r.ok and r.proposed_tied_trays == ["S2"]
    assert any(a.kind == "use_tied_tray" and a.params["reason"] == "station_limit" for a in r.actions)
    assert all(sp.ok for sp in r.spans_after)


def test_missing_mass_marks_result_incomplete():
    stations, length = layout([40.0, None])
    r = check_stack(stations, length, size="1U")
    assert not r.complete and any(a.kind == "upload_mass" and a.station == "S2" for a in r.actions)


def test_stack_longer_than_the_size_allows_is_flagged():
    stations, length = layout([20.0] * 7)
    r = check_stack(stations, length, size="1U")
    assert any(a.kind == "shorten_stack" for a in r.actions) and not r.ok


def test_equivalent_mass_of_uniform_spread_is_half_for_moment():
    span = 90.0
    st = [Station(f"s{i}", x, 10.0) for i, x in enumerate([7.5 + 15 * k for k in range(6)])]
    sp = check_span(BAND, 0.0, span, st, "no_gapping", 150.0)
    unit = beam.pinned_moment_point_loads(0.09, [(s.z_mm / 1000, 0.01) for s in st])
    assert unit == pytest.approx(0.06 * 0.09 / 8, rel=0.05)      # close to w L^2 / 8
    assert 28.0 < sp.equivalent_midspan_mass_g < 36.0             # about half of the 60 g in the span


def test_mission_example_from_catalogue():
    from gencube.mech.mission import check_mission

    result, info = check_mission(REPO / "examples" / "mech" / "mission_1u_stack.yaml", root=REPO)
    assert info["band"] == "gc-a" and info["size"] == "1U"
    assert [s for sp in result.spans for s in sp.stations] == ["battery", "eps", "obc", "radio", "pack2"]
    assert not result.complete                      # the BP4 record has no public mass
    assert result.proposed_ties_mm and all(sp.ok for sp in result.spans_after)
