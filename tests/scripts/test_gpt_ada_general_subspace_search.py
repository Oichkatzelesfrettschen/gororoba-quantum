"""Contracts of the numerical norm-multiplicative subspace search on the sedenions."""

from __future__ import annotations

import gpt_ada_general_subspace_search as search

# qrng:docs/evidence/anu_qrng/draw-2026-12-16T055945Z.json#731
SEED = 17622


def test_gradient_matches_central_difference() -> None:
    numeric, analytic = search.gradient_check(16, 3)
    if abs(numeric - analytic) > 1e-6 * abs(analytic):
        raise AssertionError(f"{numeric} against {analytic}")


def test_sedenions_admit_eight_generators_and_refuse_nine() -> None:
    attained = min(search.search(16, 8, starts=2, maxiter=5000, seed=SEED))
    refused = min(search.search(16, 9, starts=2, maxiter=5000, seed=SEED))
    if attained > 1e-18 or refused < 0.5:
        raise AssertionError(f"k = 8 reaches {attained}, k = 9 reaches {refused}")
