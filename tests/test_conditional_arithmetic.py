"""Falsifiers for conditional arithmetic and its CD convention binding."""

from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest

import conditional_arithmetic as arithmetic
from cd_core import cd_sign


def require(condition: bool) -> None:
    if not condition:
        raise AssertionError("conditional arithmetic invariant failed")


def test_saturation_is_nontrivial_and_not_integer_addition() -> None:
    add, mul = arithmetic.saturated_tables()
    arithmetic.check_semiring_tables(add, mul)
    require(1 + 1 != 3)
    require(add[1][1] == arithmetic.saturate(3))
    require([arithmetic.saturate(n) for n in range(5)] == [0, 1, 2, 2, 2])
    require(add[2][0] == add[2][1] and 0 != 1)


@pytest.mark.parametrize("bad", [-1, True, 1.5])
def test_invalid_counts_fail(bad: Any) -> None:
    with pytest.raises(ValueError, match="nonnegative integer"):
        arithmetic.saturate(bad)
    with pytest.raises(ValueError, match="nonnegative integers"):
        arithmetic.combine_counts(bad, 1)


def test_broken_multiplication_is_rejected() -> None:
    add, mul = arithmetic.saturated_tables()
    for which, source in enumerate((add, mul)):
        for i in range(3):
            for j in range(3):
                for replacement in range(3):
                    if replacement == source[i][j]:
                        continue
                    # Changing 1+1 to 1 gives another lawful semiring. The
                    # following test explicitly keeps that semantic distinction.
                    if which == 0 and (i, j, replacement) == (1, 1, 1):
                        continue
                    mutant = tuple(
                        tuple(replacement if (row, col) == (i, j) else source[row][col] for col in range(3))
                        for row in range(3)
                    )
                    with pytest.raises(ValueError, match="semiring law"):
                        arithmetic.check_semiring_tables(mutant if which == 0 else add, mul if which == 0 else mutant)


def test_lawful_semiring_does_not_automatically_have_requested_numerals() -> None:
    _, mul = arithmetic.saturated_tables()
    idempotent_add = tuple(tuple(max(a, b) for b in range(3)) for a in range(3))
    arithmetic.check_semiring_tables(idempotent_add, mul)
    require(idempotent_add[1][1] == 1)
    require(idempotent_add[1][1] != arithmetic.saturate(3))


@pytest.mark.parametrize("dimension,nonzero", [(4, 0), (8, 168), (16, 1848)])
def test_cd_associator_transport(dimension: int, nonzero: int) -> None:
    record = arithmetic.check_cd_transport(dimension)
    require(record.ordered_triples == dimension**3)
    require(record.positive_associators + record.negative_associators == nonzero)
    require(record.first_nonzero == ((1, 2, 4) if nonzero else None))


def test_coupling_zero_and_negative_coupling() -> None:
    zero = arithmetic.check_cd_transport(8, 0)
    negative = arithmetic.check_cd_transport(8, -2)
    require(zero.zero_associators == 8**3)
    require(negative.first_coefficient == 8)


def test_wrong_product_cannot_pass_generic_associator_identity() -> None:
    unsigned = ((1,) * 8,) * 8
    with pytest.raises(ValueError, match="differs from cd_core"):
        arithmetic.check_cd_transport(8, table=unsigned)
    sign_flip = tuple(
        tuple(-cd_sign(8, i, j) if (i, j) == (1, 2) else cd_sign(8, i, j) for j in range(8)) for i in range(8)
    )
    with pytest.raises(ValueError, match="differs from cd_core"):
        arithmetic.check_cd_transport(8, table=sign_flip)


def test_omitting_the_interaction_fails_associator_transport(monkeypatch: pytest.MonkeyPatch) -> None:
    def additive_only(
        table: arithmetic.Table, first: arithmetic.Sparse, second: arithmetic.Sparse, coupling: int
    ) -> arithmetic.Sparse:
        return arithmetic._add(first, second)

    monkeypatch.setattr(arithmetic, "_combine", additive_only)
    with pytest.raises(RuntimeError, match="deformed associator"):
        arithmetic.check_cd_transport(8)


def test_interference_and_rounding_keep_the_observable_explicit(tmp_path: Path) -> None:
    output = tmp_path / "record.json"
    require(arithmetic.main(["--dimensions", "4", "--output", str(output)]) == 0)
    record = json.loads(output.read_text())
    witnesses = record["witnesses"]
    require(witnesses["ordinary_integer_equation"] is False)
    require(witnesses["interaction"]["ordinary_distributivity_counterexample"] == [6, 8])
    gram = witnesses["gram"]
    require(gram["squared_norms"] == ["1", "1"])
    require(Fraction(gram["cross_term"]) == 1)
    require(Fraction(gram["squared_norm_of_sum"]) == 3)
    require(sum(map(Fraction, gram["normalized_probabilities"])) == 1)
    require(witnesses["rounding"]["displayed_inputs"] == [1, 1])
    require(witnesses["rounding"]["displayed_sum"] == 3)
    require(witnesses["rounding"]["sum_of_displays"] == 2)
