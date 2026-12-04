"""Contracts for scripts/cataldo_qi_compact.py: window calibration, first-order Ricci term, static zero-mode gate."""

from __future__ import annotations

import cataldo_qi_compact as cqc


def test_gaussian_calibration_reproduces_kontou_olum_eq130() -> None:
    got = cqc.ko_coefficients(cqc.window_integrals("gauss"))
    for g, want in zip(got, cqc.KO_GAUSSIAN_EQ130, strict=True):
        if abs(g - want) > 0.006 * want + 0.006:
            raise AssertionError(f"{got} against eq. (130) {cqc.KO_GAUSSIAN_EQ130}")


def test_bump_window_mean_and_ricci_term() -> None:
    w = cqc.window_integrals("bump")
    half = cqc.bump_half_width(w)
    if abs(half - 0.01163234) > 5e-9:
        raise AssertionError(f"half width {half}")
    ff = cqc.free_fall_compact(half, w)
    if abs(ff["window_mean_density_over_throat_minus_1"] + 19.61e-6) > 0.02e-6:
        raise AssertionError(f"window mean {ff}")
    if abs(ff["ricci_first_order_relative"] - 3.60e-6) > 0.01e-6:
        raise AssertionError(f"first-order Ricci term {ff}")
    # Kontou-Olum's sign convention flips R_ab against (-,+,+,+): with the other sign the term would lower the bound.
    if ff["ricci_ko_throat"]["ii_minus_7tt"] >= 0:
        raise AssertionError(f"Ricci sign convention moved: {ff['ricci_ko_throat']}")


def test_static_zero_mode_gate_and_mutant() -> None:
    exact = cqc.zero_mode_exact()["slope_optical"]
    if abs(exact - cqc.ZERO_MODE_SLOPE) > 1e-11:
        raise AssertionError(f"exact slope {exact}")
    if abs(cqc.static_radial_slope() - exact) > 1e-8:
        raise AssertionError("static solver misses the zero mode")
    if abs(cqc.static_radial_slope(lapse=False) - exact) < 1e-2:
        raise AssertionError("dropping the lapse leaves the slope unchanged")
