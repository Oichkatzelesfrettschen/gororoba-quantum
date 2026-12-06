"""Contracts for scripts/cataldo_stability_continuation.py: neutral norm of the complex pair, odd-branch controls."""

from __future__ import annotations

import copy
import json
from fractions import Fraction
from pathlib import Path

import cataldo_stability_continuation as csc
import cataldo_wormhole_stability as cws
import numpy as np
import pytest

POINTS_COARSE = 20


@pytest.mark.audit
def test_real_growing_mode_has_negative_finite_part_norm() -> None:
    real = csc.regularized_norm(("isotropic", "-", complex(0.8684, 0.0), 30.0, 1e-5, cws.SHOOT_MATCH_FAST))
    if real["finite_part_over_scale"] > -0.5 or abs(real["A"] - 16.0 / 9.0) > 1e-6:
        raise AssertionError(f"real growing mode lost its negative norm: {real}")


@pytest.mark.audit
def test_complex_pair_is_neutral_with_the_outer_flux() -> None:
    # At C = 4 the mode has not decayed by l_out, so the raw finite part is -0.28 of its scale and only the outer-flux
    # correction with the right sign returns it to zero; at C = 10 either sign passes.
    s4 = complex(-0.19178877209413311, 0.00033867365037011833)
    pair = csc.regularized_norm(("stiff", "4", s4, 2000.0, 1e-6, cws.SHOOT_MATCH))
    if abs(pair["corrected_over_scale"]) > 1e-3 or pair["finite_part_over_scale"] > -0.1:
        raise AssertionError(f"complex pair is not neutral after the flux correction: {pair}")


@pytest.mark.audit
def test_lagrange_identity_on_the_pair() -> None:
    lg = csc.lagrange_identity(("even", "10", csc.S2_START, 200.0, 1e-5))
    if lg["relative_mismatch"] > 1e-3:
        raise AssertionError(f"Lagrange identity fails: {lg}")


@pytest.mark.audit
def test_odd_solver_is_not_the_even_solver() -> None:
    ctrl = csc.odd_control(("isotropic", complex(0.8684, 0.0), 30.0))
    if ctrl["odd_normalized_w_at_even_root"] < 0.5:
        raise AssertionError(f"odd W vanishes at the even root: {ctrl}")
    prob = csc._Odd("stiff:10", 300.0, 1e-3)
    x0, _, _, _ = prob._starts(np.array([0.5 + 0j]), "robin")
    if abs(x0[0] - 1e-9) > 1e-21:
        raise AssertionError(f"odd start is not y0^3: {x0}")


@pytest.mark.audit
def test_bracket_counts_the_pair_and_rejects_an_empty_rectangle() -> None:
    hit = csc.bracket_count(("10", csc.S2_START, 0.05, 200.0, 60, 0.0))
    if hit["count"] != 1 or max(hit["max_phase_step"]) >= 1.0:
        raise AssertionError(f"rectangle about the C = 10 pair misses it: {hit}")
    empty = csc.bracket_count(("10", csc.S2_START + 0.3, 0.05, 200.0, 60, 0.0))
    if empty["count"] != 0 or max(empty["max_phase_step"]) >= 1.0:
        raise AssertionError(f"rectangle away from the pair counts a root: {empty}")


@pytest.mark.parametrize(("shift", "expected"), [(0.0, 1), (0.3, 0)])
def test_coarse_bracket_counts_the_pair_and_rejects_an_empty_rectangle(shift: float, expected: int) -> None:
    # The pull-request counterpart of the audit test above: the same two rectangles at a coarser perimeter sampling.
    found = csc.bracket_count(("10", csc.S2_START + shift, 0.05, 200.0, POINTS_COARSE, 0.0))
    if found["count"] != expected or max(found["max_phase_step"]) >= 1.0:
        raise AssertionError(
            f"coarse rectangle shifted by {shift}: expected count {expected}, phase steps below 1: {found}"
        )


RECORD = Path(__file__).resolve().parents[2] / "docs/evidence/cataldo-stability-continuation/continuation.json"


def test_tail_exact_matches_the_isotropic_limit_and_the_record() -> None:
    if csc.tail_exact(Fraction(0)) != 6.0 or abs(csc.tail_exact(Fraction(4)) - 5.75) > 1e-15:
        raise AssertionError("tail formula moved")
    rec = json.loads(RECORD.read_text())
    tail = rec["threshold"]["tail"]
    if abs(tail["extrapolated"] - csc.tail_exact(Fraction(rec["threshold"]["tail_exact"]["c"]))) > 2e-3:
        raise AssertionError(f"numeric tail drifted from the exact one: {tail}")


def _rejects(rec: dict, why: str) -> None:
    try:
        csc.validate(rec)
    except RuntimeError:
        return
    raise AssertionError(f"validate() accepted a mutant: {why}")


def test_record_validates_and_its_mutants_fail() -> None:
    rec = json.loads(RECORD.read_text())
    csc.validate(rec)
    m = copy.deepcopy(rec)
    m["track"][1]["rows"][3]["predictor_error"] = 999.0
    _rejects(m, "predictor error")
    m = copy.deepcopy(rec)
    m["track"][0]["stop"] = "lost"
    _rejects(m, "anchor leg stopped")
    m = copy.deepcopy(rec)
    m["threshold"]["real_mode_link"]["zero_crossing_c"] = 999.0
    _rejects(m, "zero crossing")
    m = copy.deepcopy(rec)
    m["wide_count_at_last_anchor"][0]["count_by_sampling"] = [2, 2]
    _rejects(m, "wide count")
    m = copy.deepcopy(rec)
    complex_rows = [rn for rn in m["regularized_norm"] if rn["s2"][1] != 0]
    complex_rows[-1]["corrected_over_scale"] = -0.5
    _rejects(m, "non-neutral complex norm")
    m = copy.deepcopy(rec)
    m["threshold"]["threshold_direct"][0]["c"] = 3.2
    _rejects(m, "direct threshold")
