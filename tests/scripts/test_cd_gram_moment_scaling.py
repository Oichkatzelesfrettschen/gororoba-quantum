"""Bounded checks of the moment-scaling producer: the second solver, the coefficient laws, J and the greedy rule."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import cd_gram_moment_levels as levels  # noqa: E402
import cd_gram_moment_scaling as record  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def test_the_second_solver_matches_eigvalsh_and_sees_a_dropped_unit() -> None:
    support = (1, 6, 11, 12, 13, 40, 33, 50)
    dense = record.dense_gram(6, tuple((p, 1) for p in support))
    theta, residual = record.lanczos_top(record.gram_operator(6, support), 64, 40)
    expect(abs(theta - float(np.linalg.eigvalsh(dense)[-1])) < 1e-8, True)
    expect(residual < 1e-6, True)
    dropped, _ = record.lanczos_top(record.gram_operator(6, support[:-1]), 64, 40)
    expect(abs(dropped - theta) > 1e-3, True)


def test_coefficient_laws_read_bytes_as_stated() -> None:
    expect(record.coefficient("A", levels.Cursor([0x0100])), (2, 0))
    expect(record.coefficient("B", levels.Cursor([0x0300])), (4, 0))
    expect(record.coefficient("C", levels.Cursor([0xFC04])), (2, 1))
    expect(record.coefficient("C", levels.Cursor([0x0500])), (3, 0))


def test_truncation_on_unit_coefficients_matches_the_levels_rule() -> None:
    support = (3, 12, 20, 27, 5, 9)
    mine = record.truncation_family_item(("G", 5, tuple((p, 1) for p in support)))
    poly = record.gram_record.gram(5, record.gram_record.units(support)).charpoly()
    sums = record.gram_record.power_sums(poly, 112)
    expect(mine["degrees"]["112"]["degree"], levels.truncation(sums, levels.chebyshev(112)[:113], 36, 32))


def test_greedy_growth_adds_the_largest_eigenvalue_index() -> None:
    grown = record.greedy_support((4, 0))
    expect(len(grown), 8)
    expect(len(set(grown)), 8)
    expect(grown[0], 0)
