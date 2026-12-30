"""Bounded checks of the kernel-limit tree record: item functions on small inputs and one mutant each."""

from __future__ import annotations

import copy
import json
import sys
from fractions import Fraction
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import a5_kernel_limit_tree as record  # noqa: E402

RECORD = ROOT / "docs" / "evidence" / "a5-kernel-limit-tree" / "result.json"


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def test_the_frame_is_skew_with_an_eight_dimensional_kernel_and_the_invertible_control_has_none() -> None:
    base = record.frame()
    expect((base["skew"], record.columns(base["kernel"])), (True, 8))
    expect(record.columns(record.frame(record.INVERTIBLE)["kernel"]), 0)


def test_a_statement_three_direction_has_a_certified_first_order_plane() -> None:
    row = record.direction_item(((9, 1, 26), record.Y0))
    expect((row["rank1"], row["nullity_s1"], row["certificate_equals_plane"]), (4, 4, True))


def test_a_rank_eight_direction_leaves_the_locus_at_first_order() -> None:
    row = record.direction_item(((1, 1, 2), record.Y0))
    expect((row["rank1"], row["nullity_s1"], "plane" in row), (8, 0, False))


@pytest.mark.parametrize("n", [2, 3, 4])
def test_the_recursion_and_its_unrolled_form_match_cd_core_and_the_dropped_partner_mutant_does_not(n: int) -> None:
    rows = [record.sign_item((n, m)) for m in range(1 << n)]
    expect(sum(r["mismatches"] for r in rows), 0)
    expect(sum(r["unrolled_mismatches"] for r in rows), 0)
    expect(sum(r["control"] for r in rows), 2 ** (2 * n - 1))
    expect(max(r["indicators"] for r in rows), 2 * (n - 1))


def test_the_valuations_read_from_jet_kernels_and_an_unreached_order_is_refused() -> None:
    expect(record.valuations([9, 16, 23, 28, 33, 38], 5), [1, 1, 3, 3])
    with pytest.raises(ValueError, match="jet orders"):
        record.valuations([9, 16, 23], 5)


def test_equal_spans_have_one_canonical_form_and_different_spans_two() -> None:
    a = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(1)], [Fraction(0), Fraction(0)]]
    b = [[Fraction(1), Fraction(1)], [Fraction(1), Fraction(-1)], [Fraction(0), Fraction(0)]]
    c = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(0)], [Fraction(0), Fraction(1)]]
    expect(record.canonical(a) == record.canonical(b), True)
    expect(record.canonical(a) == record.canonical(c), False)


def test_validate_accepts_the_retained_record_and_rejects_a_changed_count() -> None:
    held = json.loads(RECORD.read_text(encoding="utf-8"))
    record.validate(held)
    bad = copy.deepcopy(held)
    bad["first_order"]["rank_counts"]["4"] = 31
    with pytest.raises(ValueError, match="E2"):
        record.validate(bad)
