"""Bounded checks of the spectral-clock record script: exact items with their mutants and one float cross-check."""

from __future__ import annotations

import math
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.linalg import expm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import a5_spectral_clock as record  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def test_rates_are_one_on_the_reference_plane_and_t_elsewhere() -> None:
    row = record.rate_item(("a5", Fraction(2)))
    signs = record.plane_signs()
    expect(row["skew"], True)
    expect(row["forward"], ["1", *(str(2 * s) for s in signs[1:])])
    expect(record.rate_item(("single", Fraction(2)))["skew"], False)


def test_exact_evolution_equals_the_matrix_exponential() -> None:
    theta = 4 * math.atan2(4, 3)
    for t in record.RATE_TS:
        generator = np.array([[float(v) for v in row] for row in record.left("a5", t, record.unit(1))])
        exact = np.array([[float(v) for v in row] for row in record.evolution(t)])
        if not np.allclose(expm(theta * generator), exact, atol=1e-12):
            raise AssertionError(f"exp(theta J_t) differs from the plane rotations at t={t}")


def test_reference_phase_pairs_and_aliases() -> None:
    expect(record.reference_phase(1)["ordinary_transfer"], "1/2")
    expect(record.reference_phase(2)["ordinary_transfer"], "1")
    expect(record.reference_phase(-3), record.reference_phase(1))
    expect(record.alias_set((4,)), ["-7", "-3", "1", "5"])
    expect(record.alias_set((1, 2, 4)), ["1"])


def test_left_and_right_evolutions_compose_to_the_clock() -> None:
    row = record.left_right_item(("a5", Fraction(1, 2)))
    expect(row, {"generator_is_combination": True, "product_equals_evolution": True, "mutated_right_differs": True})
    expect(record.left_right_item(("orient", Fraction(1, 2)))["generator_is_combination"], False)


def test_reference_phase_follows_the_generator() -> None:
    def no_antisymmetric_part(kind: str, t: Fraction, x: list[Fraction]) -> list[list[Fraction]]:
        return original(kind, Fraction(0), x)

    original = record.left
    record.left = no_antisymmetric_part
    try:
        expect(record.reference_phase(2)["ordinary_transfer"], "0")
    finally:
        record.left = original
    expect(record.reference_phase(2)["ordinary_transfer"], "1")


def test_quarter_turn_echo_marks_the_inputs_with_kernel_weight() -> None:
    expect(record.quarter_turn_echo("e1+e9"), {"diagonal": True, "equals_square_of_product": True, "plus_one": []})
    expect(record.quarter_turn_echo("e1+e10")["plus_one"], [j for j in range(32) if j & 4])


def test_twists_have_no_skew_generator() -> None:
    expect(record.twist_item("q1")["square"], "-7/25")
    expect(record.twist_item("qind")["square"], "1")
    expect(record.twist_item("qind")["skew"], False)


def test_zero_divisor_generator_has_static_fast_and_slow_planes() -> None:
    expect(record.generator_item(("e1+e10", Fraction(2), "e1+e10"))["charpoly_matches"], True)
    expect(record.generator_item(("e1+e9", Fraction(2), "e1+e10"))["charpoly_matches"], False)
    classes = record.basis_weights("e1+e10")["weight_classes"]
    expect(sorted(len(v) for v in classes.values()), [16, 16])
