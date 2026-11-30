"""Bounded checks of the SELECT sign-network record script: one exact item each, with its mutant."""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import a5_select_sign_mutation as record  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def test_doubling_product_matches_cd_core_and_the_mutant_convention_does_not() -> None:
    expect(record.table_mismatches(record.product_table()), 0)
    expect(record.table_mismatches(record.product_table("mutant")) > 0, True)


def test_basis_products_are_monomials_in_t() -> None:
    columns = {t: {k: record.unit_columns((k, t)) for k in (0, 1, 3)} for t in (Fraction(0), Fraction(1))}
    expect(columns[Fraction(0)][1][3], (2, Fraction(0)))
    expect(columns[Fraction(1)][1][3][1] != 0, True)
    expect(columns[Fraction(0)][1][1], (0, Fraction(-1)))
    expect(columns[Fraction(0)][0][3], (3, Fraction(1)))


def test_negative_t_pattern_is_the_s_gauge_and_positive_t_keeps_a5() -> None:
    ts = (Fraction(1), Fraction(1, 2), Fraction(-1, 2))
    columns = {t: {k: record.unit_columns((k, t)) for k in (1, 18)} for t in ts}
    base = record.pattern(record.dense(columns, Fraction(1), {1: 1, 18: 1}))
    expect(record.pattern(record.dense(columns, Fraction(1, 2), {1: 1, 18: 1})), base)
    negative = record.pattern(record.dense(columns, Fraction(-1, 2), {1: 1, 18: 1}))
    expect(negative, record.gauge(base, -1))
    expect(negative == record.gauge(base, 1), False)


def test_closed_form_reproduces_a_kernel_map_member_and_rejects_a_flip() -> None:
    a5 = record.product_table()
    specs = record.member_specs()
    ideals = record.recorded_members(record.RUNS["kernel_map_ibm_fez"])
    name = "kmap_e1pe18_minus"
    expect(record.deviation(record.closed_law(specs[name], a5, a5), ideals[name]) <= record.IDEAL_TOLERANCE, True)
    mutant = record.closed_law(specs[name], a5, a5, flip_at=5)
    expect(record.deviation(mutant, ideals[name]) > 1 / 64, True)


def test_bt_design_keeps_the_signed_law_and_moves_the_cocycle_free_control() -> None:
    a5 = record.product_table()
    specs = record.member_specs()
    t = Fraction(-3)
    signed, free = specs["kmap_e1pe18_plus"], specs["kmap_xor_e1pe18_plus"]
    bt = record.b_table(t)
    expect(record.closed_law(signed, bt, bt), record.closed_law(signed, a5, a5))
    expect(record.changed_labels(free, record.closed_law(free, bt, bt), record.closed_law(free, a5, a5)), [1, 18])
    expect(record.changed_labels(signed, record.closed_law(signed, bt, a5), record.closed_law(signed, a5, a5)), [1, 18])


@pytest.mark.parametrize(
    ("path", "value"),
    [
        (("p2_monomial_form", "pairs_of_degree_one"), 929),
        (("p5_builder_table_mismatches", "2", "e1pe18", "mismatches"), 1),
        (("p7_p9_member_laws", "kernel_map_ibm_fez", "cocycle_free_changed_labels_as_expected"), 0),
        (("p10_compiled", "coset_map_ibm_fez", "within_tolerance"), 0),
    ],
)
def test_validate_rejects_a_tampered_record(path: tuple[str, ...], value: object) -> None:
    result = json.loads((ROOT / "docs" / "evidence" / "a5-select-sign-mutation" / "result.json").read_text())
    record.validate(result)
    node = result
    for key in path[:-1]:
        node = node[key]
    node[path[-1]] = value
    with pytest.raises(SystemExit):
        record.validate(result)
