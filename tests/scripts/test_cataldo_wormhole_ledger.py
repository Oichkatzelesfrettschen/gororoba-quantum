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


def test_self_test_passes() -> None:
    cwl.run_self_test()
