"""Bounded checks of the phase-referenced twist readout: one column, the Gram-blind pair and a wrong table sign."""

from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import a5_twist_moments as tm  # noqa: E402
import a5_twist_phase_reference as record  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def test_reflection_column_is_read_with_its_sign() -> None:
    identity, qind = tm.twist_matrix("scalar:1"), tm.twist_matrix("qind")
    w_i, sigma = record.column_product(identity, 10)
    w_r, _ = record.column_product(qind, 10)
    expect(record.intensities(w_i), record.intensities(w_r))
    expect(record.read_column(w_i, sigma)[9], Fraction(1))
    expect(record.read_column(w_r, sigma)[9], Fraction(-1))


def test_a_wrong_table_sign_flips_the_reading() -> None:
    w, sigma = record.column_product(tm.twist_matrix("q3"), 2)
    expect(record.read_column(w, sigma)[2], Fraction(1, 5))
    expect(record.read_column(w, -sigma)[2], Fraction(-1, 5))
