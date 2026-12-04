"""Contracts for scripts/cataldo_stability_continuation.py: neutral norm of the complex pair, odd-branch controls."""

from __future__ import annotations

import cataldo_stability_continuation as csc
import cataldo_wormhole_stability as cws
import numpy as np
import pytest


def test_real_growing_mode_has_negative_finite_part_norm() -> None:
    real = csc.regularized_norm(("isotropic", "-", complex(0.8684, 0.0), 30.0, 1e-5, cws.SHOOT_MATCH_FAST))
    if real["finite_part_over_scale"] > -0.5 or abs(real["A"] - 16.0 / 9.0) > 1e-6:
        raise AssertionError(f"real growing mode lost its negative norm: {real}")


@pytest.mark.audit
def test_complex_pair_is_neutral() -> None:
    pair = csc.regularized_norm(("stiff", "10", csc.S2_START, 200.0, 1e-5, cws.SHOOT_MATCH))
    if abs(pair["finite_part_over_scale"]) > 1e-3:
        raise AssertionError(f"complex pair has a finite-part norm: {pair}")


@pytest.mark.audit
def test_lagrange_identity_on_the_pair() -> None:
    lg = csc.lagrange_identity(("even", "10", csc.S2_START, 200.0, 1e-5))
    if lg["relative_mismatch"] > 1e-3:
        raise AssertionError(f"Lagrange identity fails: {lg}")


def test_odd_solver_is_not_the_even_solver() -> None:
    ctrl = csc.odd_control(("isotropic", complex(0.8684, 0.0), 30.0))
    if ctrl["odd_normalized_w_at_even_root"] < 0.5:
        raise AssertionError(f"odd W vanishes at the even root: {ctrl}")
    prob = csc._Odd("stiff:10", 300.0, 1e-3)
    x0, _, _, _ = prob._starts(np.array([0.5 + 0j]), "robin")
    if abs(x0[0] - 1e-9) > 1e-21:
        raise AssertionError(f"odd start is not y0^3: {x0}")


def test_bracket_counts_the_pair_and_rejects_an_empty_rectangle() -> None:
    hit = csc.bracket_count(("10", csc.S2_START, 0.05, 200.0, 150, 0.0))
    if hit["count"] != 1:
        raise AssertionError(f"rectangle about the C = 10 pair misses it: {hit}")
    empty = csc.bracket_count(("10", csc.S2_START + 0.3, 0.05, 200.0, 150, 0.0))
    if empty["count"] != 0:
        raise AssertionError(f"rectangle away from the pair counts a root: {empty}")
