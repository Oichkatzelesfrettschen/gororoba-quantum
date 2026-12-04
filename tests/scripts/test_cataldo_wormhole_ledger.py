"""Contracts and mutant-killing regressions for scripts/cataldo_wormhole_ledger.py."""

from __future__ import annotations

import math
from fractions import Fraction

import cataldo_wormhole_ledger as cwl


def test_signed_identity_and_regime_iii() -> None:
    res = cwl.signed_mass_identities()
    rows = {r["omega"]: r for r in res["sign_table"]}
    if rows["1"]["two_G_M_over_c2_r0"] != "0" or rows["1"]["G_IV_over_c4_r0_coord_one_side"] != "-1":
        raise AssertionError(f"omega = 1 row moved: {rows['1']}")
    if Fraction(rows["1/2"]["IV_over_Mc2_signed"]) != 3 or rows["1/2"]["sign_M"] >= 0:
        raise AssertionError(f"regime III row moved: {rows['1/2']}")
    if rows["1/2"].get("r_max_over_r0") != "2":
        raise AssertionError(f"r_max moved: {rows['1/2']}")
    if Fraction(rows["3"]["IV_over_Mc2_signed"]) != -2:
        raise AssertionError(f"omega = 3 ratio moved: {rows['3']}")


def test_lateral_full_coefficient_off_throat() -> None:
    r0 = 1.0e8
    rs = cwl._station_radius_w3(r0)
    at_throat = cwl.lateral_coefficient_w3(r0, r0, rs)
    if not math.isclose(at_throat["full"], at_throat["speed_only"], rel_tol=1e-15):
        raise AssertionError(f"potential term must vanish at the throat: {at_throat}")
    off = cwl.lateral_coefficient_w3(2.0 * r0, r0, rs)
    if abs(off["full"] - off["speed_only"]) < 0.5 * abs(off["speed_only"]):
        raise AssertionError(f"off-throat potential term missing: {off}")
    lat = cwl.lateral_tidal_full_w3()
    if not math.isclose(lat["r0_min_finite_station_m"], 9.7509e7, rel_tol=2e-5):
        raise AssertionError(f"finite-station bound moved: {lat}")


def test_transit_regressions_and_scaling() -> None:
    tr = cwl.transit_law_check()
    rows = {r["r0_m"]: r for r in tr["rows"]}
    for r0, (tau_d, tst_d) in cwl.TRANSIT_REGRESSION_DAYS.items():
        if not math.isclose(rows[r0]["proper_quadrature_days"], tau_d, rel_tol=2e-6):
            raise AssertionError(f"traveler days moved at {r0}: {rows[r0]}")
        if not math.isclose(rows[r0]["station_quadrature_days"], tst_d, rel_tol=2e-6):
            raise AssertionError(f"station days moved at {r0}: {rows[r0]}")
    if not 0.9 < tr["log_slope_deviation_vs_r0_over_rs"] < 1.1:
        raise AssertionError(f"deviation scaling moved: {tr['log_slope_deviation_vs_r0_over_rs']}")


def test_schine_and_ring_light() -> None:
    sch = cwl.schine_cone_tip()
    if sch["deficit_angle_over_2pi"] != "2/3" or sch["predicted_dN_lowest_landau_level"]["0"] != "1/3":
        raise AssertionError(f"cone identity moved: {sch}")
    ring = cwl.ring_light_frame_dragging(1.0, 1.0)
    want = 4.0 * math.pi * cwl.G / cwl.C**4
    if not math.isclose(ring["omega_rad_s"], want, rel_tol=1e-14):
        raise AssertionError(f"ring frame dragging moved: {ring}")


def test_qi_curved_background_corrections() -> None:
    qi = cwl.qi_curved_background()
    cur = qi["throat_curvature_r0_units"]
    if (cur["ricci_scalar"], cur["gtt_term"], cur["einstein_tt"]) != ("-1", "-1/6", "-1/3"):
        raise AssertionError(f"throat curvature moved: {cur}")
    if not 3.0e-6 < qi["static_bound_fractional_correction_abs_max_either_R_sign"] < 4.0e-6:
        raise AssertionError(f"static correction moved: {qi}")
    if not math.isclose(qi["free_fall_ratio_sampled"], 7.376e76, rel_tol=1e-3):
        raise AssertionError(f"sampled free-fall ratio moved: {qi}")


def test_qi_curved_background_scales_baseline_with_sampling_fraction() -> None:
    full = cwl.qi_curved_background()
    half = cwl.qi_curved_background(Fraction(1, 200))
    if not math.isclose(half["ctau0_over_r0_static"], full["ctau0_over_r0_static"] / 2.0, rel_tol=1e-12):
        raise AssertionError(f"sampling time did not halve: {half}")
    if not math.isclose(half["static_ratio_flat"], full["static_ratio_flat"] / 16.0, rel_tol=1e-9):
        raise AssertionError(f"baseline ratio ignores the sampling fraction: {half['static_ratio_flat']}")


def test_free_fall_window_average_mutants() -> None:
    t0 = 0.01 * (4.0 / 7.0) * 0.75
    flat = cwl.free_fall_window_average(t0, density=cwl._uniform_density)
    if abs(flat) > 1e-12:
        raise AssertionError(f"a constant density must average to itself: {flat}")
    ratio = cwl.free_fall_window_average(2.0 * t0) / cwl.free_fall_window_average(t0)
    if not 1.95 < ratio < 2.02:
        raise AssertionError(f"window average is not linear in the sampling time: {ratio}")


def test_second_pass_archive_magnitudes() -> None:
    am = cwl.archive_magnitude_checks()
    force = am["ideal_casimir_force_N"]
    want = {"1mm2_100nm": 1.30e-5, "1mm2_1um": 1.30e-9, "1um2_100nm": 1.30e-11, "1cm2_100nm": 1.30e-3}
    for key, value in want.items():
        if not math.isclose(force[key], value, rel_tol=1e-2):
            raise AssertionError(f"ideal plate force {key} moved: {force}")
    if not math.isclose(am["ideal_casimir_abs_energy_1um2_100nm_J"], 4.33e-19, rel_tol=1e-2):
        raise AssertionError(f"plate energy moved: {am}")
    if not math.isclose(am["massless_exhaust_power_for_10uN_W"], 2998.0, rel_tol=1e-3):
        raise AssertionError(f"exhaust power moved: {am}")
    if not math.isclose(am["fractional_offset_10rad_5000s_100Hz"], 3.18e-6, rel_tol=1e-2):
        raise AssertionError(f"fractional offset moved: {am}")
    if not math.isclose(am["ring_impact_parameter_over_r0_claimed"], 1.8e-5, rel_tol=1e-12):
        raise AssertionError(f"ring impact parameter moved: {am}")


def test_self_test_passes() -> None:
    cwl.run_self_test()
