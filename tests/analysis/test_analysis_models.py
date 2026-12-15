"""Each envelope analysis against an independent second check: a closed form, a limiting case or a published value."""

from pathlib import Path

import numpy as np
import pytest

from gencube.analysis import lifetime, link, orbit, power, providers, radiation, structure, thermal
from gencube.analysis.common import G0, RE_KM, SIGMA, Envelope, OutsideGrid, inputs, val

REPO = Path(__file__).resolve().parents[2]


# ---- orbit ------------------------------------------------------------------------------------
@pytest.mark.parametrize("h,beta", [(400, 0), (500, 20), (550, 45), (650, 60), (600, 75)])
def test_eclipse_closed_form_matches_point_test(h, beta):
    assert float(orbit.eclipse_fraction(h, beta)) == pytest.approx(orbit.eclipse_fraction_numeric(h, beta), abs=2e-5)


def test_sso_inclination_gives_one_node_revolution_per_year():
    for h in orbit.ALTITUDES_KM:
        rate = orbit.nodal_rate_rad_s(h, orbit.sso_inclination_deg(h))
        assert rate * 86400 * 365.2422 == pytest.approx(2 * np.pi, rel=1e-9)
    assert orbit.sso_inclination_deg(500) == pytest.approx(97.4, abs=0.05)      # textbook figure
    assert orbit.period_s(500) / 60 == pytest.approx(94.6, abs=0.1)


def test_beta_ranges_of_the_cases():
    assert np.abs(orbit.beta_samples("iss", 400)).max() == pytest.approx(51.64 + 23.44, abs=0.3)   # inclination plus obliquity
    assert np.abs(orbit.beta_samples("sso-1200", 500)).max() < 8          # noon orbit: Sun near the orbit plane
    assert np.abs(orbit.beta_samples("sso-0600", 500)).min() > 55         # dawn-dusk orbit


def test_orbit_case_mapping():
    assert orbit.orbit_case({"type": "sso", "ltan": "13:30"}) == ("sso-1030", None)
    assert orbit.orbit_case({"type": "sso", "ltan": "18:00"})[0] == "sso-0600"
    assert orbit.orbit_case({"type": "sso"})[0] is None
    assert orbit.orbit_case({"type": "leo_inclined", "inclination_deg": 30})[1] == "need.orbit_inclined"
    assert orbit.orbit_case({"type": "iss"})[0] == "iss"


# ---- power ------------------------------------------------------------------------------------
def test_tumbling_factor_is_one_quarter():
    assert power.tumbling_factor_monte_carlo() == pytest.approx(0.25, abs=0.003)


def test_generation_limiting_cases():
    fw = {"+X": 10.0, "-X": 0.0, "+Y": 7.0, "-Y": 0.0, "+Z": 0.0, "-Z": 0.0}
    # beta 80 deg at 600 km: no eclipse, so a sun-pointing face gives its normal-incidence power
    assert float(orbit.eclipse_fraction(600, 80)) == 0.0
    assert power.orbit_average_generation(fw, "sun_pointing", 80, 600)[0] == pytest.approx(10.0)
    # nadir attitude at beta 90: only the face along the orbit normal is lit, at normal incidence
    assert power.orbit_average_generation(fw, "nadir", 90, 600)[0] == pytest.approx(7.0, rel=1e-6)
    # tumbling: one quarter of the total, times the sunlit fraction
    lit = 1.0 - float(orbit.eclipse_fraction(500, 0))
    assert power.orbit_average_generation(fw, "tumbling", 0, 500)[0] == pytest.approx(17.0 / 4 * lit, rel=2e-3)


def test_dod_table_is_energy_over_capacity():
    env = Envelope.load("power", REPO)
    e = env.lookup("eclipse_energy_wh", orbit_case="sso-1030", altitude_km=500, load_w=5.0)
    ecl_h = Envelope.load("orbit", REPO).lookup("eclipse_max_min", orbit_case="sso-1030", altitude_km=500) / 60
    assert e == pytest.approx(5.0 * ecl_h / 0.9, rel=1e-3)
    assert env.lookup("dod", orbit_case="sso-1030", altitude_km=500, load_w=5.0, capacity_wh=28.8) == pytest.approx(e / 28.8, rel=1e-3)


# ---- thermal ----------------------------------------------------------------------------------
def test_sink_limiting_case_tumbling_body_in_sunlight():
    env = {"solar_w_m2": 1361.0, "albedo": 0.0, "earth_ir_w_m2": 0.0}
    lo, mean, hi = thermal.sink_cycle(0.06, 0.6, 0.8, env, 85.0, 650.0, 0.0, 1.0, earth=False, orbits=3)
    closed = (0.6 * 1361.0 / (4 * 0.8 * SIGMA)) ** 0.25
    assert float(mean) == pytest.approx(closed, abs=0.01) and float(hi - lo) < 0.01


def test_sink_energy_balance_over_last_orbit():
    env = inputs("thermal", REPO)["environment"]["hot"]
    area, alpha, eps, h, beta, q = 0.1562, 0.61, 0.86, 500.0, 20.0, 3.0
    # a heavy node barely swings, so its temperature must satisfy the orbit-average balance
    _, mean, _ = thermal.sink_cycle(area, alpha, eps, env, beta, h, q, 5000.0, orbits=2)
    F = thermal.earth_view_factor(h)
    lit = 1 - float(orbit.eclipse_fraction(h, beta))
    theta = np.linspace(0, 2 * np.pi, 20001)
    alb = np.clip(np.cos(np.radians(beta)) * np.cos(theta), 0, None).mean()
    q_in = alpha * env["solar_w_m2"] * area / 4 * lit + alpha * env["solar_w_m2"] * env["albedo"] * area * F * alb + eps * env["earth_ir_w_m2"] * area * F + q
    assert float(mean) == pytest.approx((q_in / (eps * SIGMA * area)) ** 0.25, abs=0.3)


def test_sink_brackets_published_3u_case_within_uncertainty():
    """AFRL 3U example at the ISS orbit (research note 11): structure 33 to 35 degC hot at 4.25 W, -13 to +5 degC cold at 0.59 W."""
    env = Envelope.load("thermal", REPO)
    unc = val(inputs("thermal", REPO)["sink_uncertainty_k"])
    hot = env.lookup("sink_hot_max_c", size="3U", orbit_case="iss", altitude_km=400, dissipation_w=4.25)
    cold = env.lookup("sink_cold_min_c", size="3U", orbit_case="iss", altitude_km=400, dissipation_w=0.59)
    assert hot + unc >= 35 and cold - unc <= -13
    assert abs(hot - 34) < 25 and abs(cold - (-13)) < 25


def test_class_conductances_follow_research_values():
    assert thermal.class_conductance_w_k("T0", "measured_low", REPO) == pytest.approx(4 * 0.0125 + 0.025)
    assert thermal.class_conductance_w_k("T0", "measured_high", REPO) == pytest.approx(4 * 0.05 + 0.025)
    assert thermal.class_conductance_w_k("T0", "handbook", REPO) == pytest.approx(4 * 0.26 + 0.025)
    assert thermal.class_conductance_w_k("T1", "measured_low", REPO) == pytest.approx(0.212, abs=1e-3)   # research note 11: 0.21 W/K
    assert thermal.heater_power_w(-13.0, REPO) == pytest.approx(1.8, abs=0.01)                            # research note 11: 1.8 W
    with pytest.raises(ValueError):
        thermal.class_conductance_w_k("T4", "measured_low", REPO)


# ---- link -------------------------------------------------------------------------------------
def test_link_closed_forms():
    assert float(link.free_space_loss_db(1000.0, 437.0)) == pytest.approx(32.45 + 20 * np.log10(437.0) + 60.0, abs=0.01)
    assert float(link.slant_range_km(550, 90)) == pytest.approx(550.0)
    assert float(link.slant_range_km(550, 0)) == pytest.approx(np.sqrt((RE_KM + 550) ** 2 - RE_KM**2))
    assert link.dish_gain_dbi(2.4, 2245.0, 0.55) == pytest.approx(32.4, abs=0.2)


def test_link_table_cell_rebuilt_by_hand():
    env = Envelope.load("link", REPO)
    d = inputs("link", REPO)
    rng = float(link.slant_range_km(500, 30))
    fspl = 20 * np.log10(4 * np.pi * rng * 1e3 * 437e6 / 299792458.0)
    losses = 0.1 / np.sin(np.radians(30)) + 1.0 + 3.0 + 1.0
    cn0 = (0.0 + 0.0 - 1.0) - fspl - losses + (14.0 - 1.5 - 10 * np.log10(800.0)) + 228.6
    assert env.lookup("cn0_dbhz", link_case="uhf_down_yagi_x1", altitude_km=500, elevation_deg=30) == pytest.approx(cn0, abs=0.01)
    margin = cn0 - 10 * np.log10(9600) - 13.5 - val(d["losses"]["implementation_db"])
    assert env.lookup("reference_margin_db", link_case="uhf_down_yagi_x1", altitude_km=500, elevation_deg=30) == pytest.approx(margin, abs=0.01)


# ---- lifetime ---------------------------------------------------------------------------------
def test_density_against_textbook_table():
    ref = inputs("lifetime", REPO)["atmosphere"]["reference_table"]["values"]
    for h, rho in ref.items():
        assert float(lifetime.density_kg_m3(h, 1000.0, REPO)) == pytest.approx(rho, rel=0.20)


def test_lifetime_against_exponential_closed_form():
    h, bc, tinf = 450.0, 50.0, 1000.0
    rho = float(lifetime.density_kg_m3(h, tinf, REPO))
    scale = -1.0 / (np.log(float(lifetime.density_kg_m3(h + 1, tinf, REPO)) / rho))   # local scale height, km
    closed = lifetime.lifetime_closed_form_years(h, bc, rho, scale)
    numeric = float(lifetime.lifetime_years(h, bc, tinf, REPO))
    # the scale height shrinks below the start altitude, so the closed form overstates; same order, within 40 %
    assert 0.6 * closed < numeric <= closed * 1.01


def test_lifetime_scaling_and_order():
    a = float(lifetime.lifetime_years(500, 40.0, 1000.0, REPO))
    assert float(lifetime.lifetime_years(500, 80.0, 1000.0, REPO)) == pytest.approx(2 * a, rel=1e-9)
    env = Envelope.load("lifetime", REPO)
    low, mean, high = (env.lookup("lifetime_years", altitude_km=525, ballistic_kg_m2=50, activity=x) for x in ("low", "mean", "high"))
    assert low > mean > high > 0
    assert env.lookup("lifetime_years", altitude_km=600, ballistic_kg_m2=50, activity="mean") > env.lookup("lifetime_years", altitude_km=500, ballistic_kg_m2=50, activity="mean")


def test_disposal_rules_are_those_of_research_note_02():
    rules = inputs("lifetime", REPO)["rules"]
    assert rules["D10_deorbit_years_after_end_of_life"] == 5.0
    assert rules["D11_disposal_probability_min"] == 0.90
    assert rules["D15_propulsion_above_apogee_km"] == 600.0
    assert "checked against the decision" in rules["note"]


# ---- radiation --------------------------------------------------------------------------------
def test_radiation_table_reproduces_anchors_and_is_monotonic():
    env = Envelope.load("radiation", REPO)
    d = inputs("radiation", REPO)
    for mm, dose in zip(d["annual_dose_krad"]["shield_mm"], d["annual_dose_krad"]["dose"]):
        assert env.lookup("dose_krad_per_year", orbit_family="sso", altitude_km=500, shield_mm=mm) == pytest.approx(dose)
    arr = env.array("dose_krad_per_year")
    assert (np.diff(arr, axis=2) < 0).all() and (np.diff(arr, axis=1) > 0).all()
    assert env.doc["provenance"]["confidence"] == "derived"
    assert any(a["id"] == "estimate" and a["confidence"] == "assumed" for a in env.assumptions())


# ---- structure --------------------------------------------------------------------------------
def test_rod_stress_hand_formula():
    n, m, a = 4, 0.15, 21.3
    L = 5 * 0.015                                    # ruling R1: 15.0 mm pitch, read from the profile
    M = n * m * a * G0 * L / 8                       # simply supported, uniform load
    I_rod = np.pi * 0.003**4 / 64
    sigma = M / 4 * 0.0015 / I_rod                   # four rods share the moment
    assert float(structure.rod_bending_stress_pa(n, m, a, "rods_only", REPO)) == pytest.approx(sigma, rel=1e-9)
    assert float(structure.rod_bending_stress_pa(n, m, a, "rods_with_spacers", REPO)) < sigma


def test_stack_mode_against_rayleigh_quotient():
    n, m = 5, 0.1
    L = float(structure.span_m(n, REPO))
    EI = structure.section_stiffness_nm2("rods_with_spacers", REPO)
    x = np.linspace(0, L, 4001)
    w = np.sin(np.pi * x / L)
    d2 = -(np.pi / L) ** 2 * w
    omega2 = EI * np.trapezoid(d2**2, x) / ((n * m / L) * np.trapezoid(w**2, x))
    assert float(structure.stack_mode_hz(n, m, "rods_with_spacers", REPO)) == pytest.approx(np.sqrt(omega2) / (2 * np.pi), rel=1e-4)


def test_board_mode_is_a_lower_bound_on_published_tests():
    """Research note 10: bare board 397.5 Hz in test, populated about 270 Hz."""
    bare = float(structure.board_mode_hz(structure.bare_board_mass_kg(REPO), REPO))
    assert 0.6 * 397.5 < bare < 397.5
    assert float(structure.board_mode_hz(0.1, REPO)) < 270
    assert structure.bare_board_mass_kg(REPO) == pytest.approx(0.025, abs=0.002)   # research note 10: roughly 25 g


def test_miles_and_steinberg():
    assert float(providers.miles_grms(100.0, 10.0, 0.04)) == pytest.approx(np.sqrt(np.pi / 2 * 100 * 10 * 0.04))
    assert structure.steinberg_allowable_mm(REPO) == pytest.approx(0.00022 * (95.89 / 25.4) / (1.75 * (1.6 / 25.4) * np.sqrt(15 / 25.4)) * 25.4, rel=1e-9)


# ---- provider tables --------------------------------------------------------------------------
def _spectra(node, path=""):
    if isinstance(node, dict):
        if "psd_g2_hz" in node and "grms_stated" in node:
            yield path, node
        for k, v in node.items():
            yield from _spectra(v, f"{path}/{k}")


def test_every_spectrum_reproduces_its_stated_level_or_is_flagged():
    seen = 0
    for pid in providers.all_ids(REPO):
        for path, spec in _spectra(providers.load(pid, REPO)):
            seen += 1
            computed = providers.psd_grms(spec["psd_g2_hz"])
            if spec.get("grms_mismatch"):
                assert abs(computed / spec["grms_stated"] - 1) > 0.02 and spec.get("grms_note"), (pid, path)
            else:
                assert computed == pytest.approx(spec["grms_stated"], rel=0.02), (pid, path)
    assert seen >= 10


def test_flat_spectrum_closed_form_and_envelope():
    assert providers.psd_grms([[20, 0.025], [2000, 0.025]]) == pytest.approx(np.sqrt(0.025 * 1980))
    env = providers.load("platform-envelope", REPO)["environments"]["random"]["psd_g2_hz"]
    gevs = providers.load("standards", REPO)["standards"]["gevs"]["random_qualification"]["psd_g2_hz"]
    spx = providers.psd_scaled(providers.load("spacex-rpug", REPO)["environments"]["random"]["psd_g2_hz"], 3.0)
    for spectrum in (gevs, spx):
        for f, a in spectrum:
            assert float(providers.psd_at(env, f)) >= a * 0.999


def test_provider_files_carry_source_and_confidence():
    for pid in providers.all_ids(REPO):
        doc = providers.load(pid, REPO)
        assert doc["provenance"]["source"]["title"] and doc["provenance"]["confidence"] in ("extracted", "derived")
    assert providers.find("SpaceX", REPO)["id"] == "spacex-rpug"
    assert providers.levels_provider(providers.find("exolaunch", REPO), REPO)["id"] == "spacex-rpug"
    assert providers.find("nobody", REPO) is None
    assert providers.mass_limit_kg("3U", providers.find("exolaunch", REPO), REPO)[0] == 7.0
    assert providers.mass_limit_kg("3U", None, REPO)[0] == 6.0


# ---- the grid store ---------------------------------------------------------------------------
def test_lookup_interpolates_and_refuses_to_extrapolate():
    env = Envelope.load("orbit", REPO)
    a = env.lookup("period_min", orbit_case="iss", altitude_km=500)
    b = env.lookup("period_min", orbit_case="iss", altitude_km=550)
    assert env.lookup("period_min", orbit_case="iss", altitude_km=525) == pytest.approx((a + b) / 2)
    with pytest.raises(OutsideGrid) as exc:
        env.lookup("period_min", orbit_case="iss", altitude_km=700)
    assert exc.value.axis == "altitude_km"
    with pytest.raises(OutsideGrid):
        env.lookup("period_min", orbit_case="geo", altitude_km=500)
