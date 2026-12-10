"""Tests for scripts/spinor_moment_inequality.py."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("spinor_moment", ROOT / "scripts" / "spinor_moment_inequality.py")
if SPEC is None or SPEC.loader is None:
    raise ImportError("scripts/spinor_moment_inequality.py")
moment = importlib.util.module_from_spec(SPEC)
sys.modules["spinor_moment"] = moment
SPEC.loader.exec_module(moment)


def test_theta_is_an_involution_with_fixed_space_of_dimension_16r() -> None:
    for rank in (1, 3):
        if moment.real_basis(rank).shape != (16 * rank, 16 * rank):
            raise AssertionError(rank)


def test_identity_holds_on_the_real_form_and_fails_off_it() -> None:
    rng = np.random.default_rng(np.random.SeedSequence(moment.SEED, spawn_key=(99,)))
    v = moment.gaussian_integer(rng, 3)
    left, right = moment.identity_sides(v + moment.theta(v), 3)
    if left != right:
        raise AssertionError((left, right))
    left, right = moment.identity_sides(v, 3)
    if left == right:
        raise AssertionError("the identity holds off the real form")


def test_sharp_example_matches_the_closed_form() -> None:
    for rank in (1, 2, 3, 4, 5):
        value = moment.sharp_example_value(rank)
        if abs(value - float(moment.predicted_minimum(rank))) > 1e-12:
            raise AssertionError((rank, value))


def test_negated_theta_passes_the_identity_and_fails_the_fixture() -> None:
    """-Theta fixes i V_r, where the phase-invariant identity still holds, so only the coordinate fixture rejects it."""
    rng = np.random.default_rng(np.random.SeedSequence(moment.SEED, spawn_key=(97,)))
    v = moment.gaussian_integer(rng, 2)
    left, right = moment.identity_sides(v - moment.theta(v), 2)
    if left != right:
        raise AssertionError("the identity fails on i V_r")
    low = np.zeros((2, 2, 2, 2, 1), dtype=complex)
    high = np.zeros_like(low)
    low[0, 0, 0, 0, 0] = 1
    high[1, 1, 1, 1, 0] = 1
    if not np.array_equal(moment.theta(low), high) or np.array_equal(-moment.theta(low), high):
        raise AssertionError("the fixture does not separate Theta from -Theta")


def test_normalization_of_the_moment() -> None:
    rng = np.random.default_rng(np.random.SeedSequence(moment.SEED, spawn_key=(98,)))
    basis = moment.real_basis(2)
    psi = (basis @ rng.standard_normal(32)).reshape(2, 2, 2, 2, 2)
    if moment.normalization_error(psi, 2) >= 1e-12:
        raise AssertionError("moment normalization")


def constructed_record() -> dict[str, Any]:
    """A record on which every prediction and control holds."""
    identity = [
        {"rank": r, "real_dimension": 16 * r, "points": 32, "identity_holds": 32, "control_failures": 32}
        for r in moment.RANKS
    ]
    minima = [
        {
            "rank": r,
            "starts_at_predicted": 64,
            "starts_below_predicted": 0,
            "largest_density_deviation": 1e-8 if r == 3 else None,
            "sharp_example_error": 0.0,
            "normalization_error": 0.0,
        }
        for r in moment.RANKS
    ]
    return {"identity": identity, "minima": minima}


def test_verdicts_on_a_constructed_record() -> None:
    """Every verdict holds on the fixture, and each perturbation fails exactly its own verdict; the retained record is
    checked by the --check gate."""
    if not all(moment.verdicts(constructed_record()).values()):
        raise AssertionError(moment.verdicts(constructed_record()))
    perturbations = {
        "P2_identity_at_every_point": lambda r: r["identity"][1].update(identity_holds=31),
        "P3_nothing_below": lambda r: r["minima"][0].update(starts_below_predicted=1),
        "P4_density_at_rank_3": lambda r: r["minima"][2].update(largest_density_deviation=1e-3),
        "C2_sharp_example": lambda r: r["minima"][4].update(sharp_example_error=1e-9),
    }
    for key, change in perturbations.items():
        record = constructed_record()
        change(record)
        failed = [name for name, held in moment.verdicts(record).items() if not held]
        if failed != [key]:
            raise AssertionError((key, failed))
