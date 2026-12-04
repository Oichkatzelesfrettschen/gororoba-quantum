"""Bounded checks of the zero-divisor clock record script: exact items with their mutants and float cross-checks."""

from __future__ import annotations

import math
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.linalg import expm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import a5_spectral_clock as clock  # noqa: E402
import a5_zero_divisor_clock as record  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def test_left_unit_agrees_with_the_spectral_clock_operators() -> None:
    for t in (Fraction(1), Fraction(2), Fraction(-1, 2)):
        for p in (1, 9, 10):
            expect(record.left_unit("a5", t, p), clock.left("a5", t, clock.unit(p)))


def test_blocks_partition_the_basis() -> None:
    for b in record.OPERANDS.values():
        blocks = record.blocks(b)
        expect(len(blocks), 8)
        expect(sorted(j for block in blocks for j in block), list(range(32)))


def test_survival_laws_against_the_matrix_exponential() -> None:
    theta = 0.25
    for t in (1.0, 2.0, -2.0):
        fraction = Fraction(t)
        for name, law in (
            ("e1+e10", math.cos(t * theta) ** 4),
            ("e1+e9", math.cos(math.sqrt(2) * t * theta) ** 2),
        ):
            a_rows, b_rows = record.operators("a5", name, fraction)
            generator = np.array([[float(v) for v in row] for row in record.plus(a_rows, b_rows)])
            evolved = expm(theta * generator)
            if not math.isclose(evolved[record.PROBE, record.PROBE] ** 2, law, abs_tol=1e-12):
                raise AssertionError(f"survival of the probe under {name} at t={t}")
            reference = evolved[record.REFERENCE, record.REFERENCE] ** 2
            if not math.isclose(reference, math.cos(math.sqrt(2) * theta) ** 2, abs_tol=1e-12):
                raise AssertionError(f"survival of the reference under {name} at t={t}")


def test_one_symmetric_step_gives_no_contrast() -> None:
    theta, t = 0.25, 2.0
    amplitudes = []
    for name in record.OPERANDS:
        a_rows, b_rows = record.operators("a5", name, Fraction(t))
        a = np.array([[float(v) for v in row] for row in a_rows])
        b = np.array([[float(v) for v in row] for row in b_rows])
        step = expm(theta / 2 * a) @ expm(theta * b) @ expm(theta / 2 * a)
        amplitudes.append(step[record.PROBE, record.PROBE])
    if not math.isclose(amplitudes[0], amplitudes[1], abs_tol=1e-12):
        raise AssertionError(f"one-step amplitudes differ: {amplitudes}")
    if not math.isclose(amplitudes[0], math.cos(t * theta) ** 2, abs_tol=1e-12):
        raise AssertionError("the one-step amplitude is not cos^2(t theta)")


def test_plane_mutant_exchanges_the_laws() -> None:
    two = Fraction(2)
    expect(record.algebra_item(("a5", "e1+e10", two))["probe"]["law"], "cos^4(t theta)")
    expect(record.algebra_item(("plane4", "e1+e10", two))["probe"]["law"], "cos^2(sqrt 2 t theta)")
    expect(record.algebra_item(("plane4", "e1+e9", two))["probe"]["law"], "cos^4(t theta)")


def test_budget_is_met_from_seven_steps_at_t_two() -> None:
    steps = record.numeric_item(("a5", 2))["steps"]
    expect([steps[str(n)]["below_budget"] for n in record.STEPS], [n >= 7 for n in range(1, 17)])
    expect(steps["1"]["contrast"], "0.000000000000")


def test_echo_is_a_sign_at_t_one_only() -> None:
    expect(record.echo_item(("a5", "e1+e10", Fraction(1)))["plus_one"], [j for j in range(32) if j & 4])
    expect(record.echo_item(("a5", "e1+e10", Fraction(2)))["orthogonal"], False)


def test_far_table_reverses_two_products_and_the_reference_blocks_are_sign_conjugate() -> None:
    expect(record.reversed_products("far"), [[2, 4], [4, 2]])
    expect(record.reversed_products("a5"), [])
    expect(record.reference_blocks_conjugate(("a5", Fraction(2))), True)
    one = [[Fraction(0), Fraction(1)], [Fraction(-1), Fraction(0)]]
    other = [[Fraction(0), Fraction(2)], [Fraction(-2), Fraction(0)]]
    expect(record.sign_conjugate((one, one), (one, other)), False)


def test_decimal_rounds_the_midpoint_exactly() -> None:
    record.ctx.prec = record.PRECISION
    expect(record.decimal(record.ball(Fraction(-1, 8))), "-0.125000000000")
    expect(record.decimal(record.ball(Fraction(1, 3))), "0.333333333333")
    expect(record.decimal(record.ball(0)), "0.000000000000")


def test_product_formula_on_the_eight_blocks() -> None:
    zero_divisor = record.block_item(("e1+e10", 2))
    control = record.block_item(("e1+e9", 2))
    expect((zero_divisor["commuting_blocks"], zero_divisor["anticommuting_blocks"]), (4, 3))
    expect((control["commuting_blocks"], control["anticommuting_blocks"]), (0, 7))
    expect(zero_divisor["steps"]["8"]["commuting_entries_agree"], True)
    expect(zero_divisor["steps"]["8"]["anticommuting_survival_error"], "0.000227509171")
    expect(zero_divisor["steps"]["8"]["reference_survival_errors"], control["steps"]["8"]["reference_survival_errors"])
