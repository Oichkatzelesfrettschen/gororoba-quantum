"""Bounded checks of the repeated-root record script: detectors against known inputs, and mutated records."""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import cd_repeated_roots as record  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def retained() -> dict[str, object]:
    result = json.loads((ROOT / "docs/evidence/cd-repeated-roots/result.json").read_text(encoding="utf-8"))
    # The digests of the retained record are the gate's check; the content requires are tested here.
    result["sources"] = record.sources()
    return dict(result)


def test_validate_accepts_the_retained_content() -> None:
    record.validate(retained())


@pytest.mark.parametrize(
    ("path", "value"),
    [
        (("orbits", "V", "order"), 2),
        (("orbits", "V", "leading_form_squarefree"), False),
        (("orbits", "W8", "ratios"), ["1/64", "1/65"]),
        (("orbits", "Np", "squarefree"), [True] * 6 + [False]),
        (("orbits", "Iso", "space_dimension"), 0),
        (("orbits", "W8", "orders"), [1, 1]),
        (("orbits", "W8", "factor_degrees"), [[99, 99]]),
        (("orbits", "W8", "space_dimension"), 999),
        (("orbits", "W8", "ratios"), ["-1/64"]),
        (("orbits", "B9", "leading_form_zero"), [False] * 7),
        (("orbits", "Iso", "leading_form_zero"), [True] * 7),
        (("orbits", "Iso", "leading_form_squarefree"), False),
        (("a5_nullity_four", "dim 0, Q = 0, G = 0"), 1343),
        (("a6_four_term", "k 8, dim M 1, criterion True, repeated True"), 1345),
        (("a6_four_term", "k 24, repeated False"), 6183),
        (("a7_boxes", "k14_box", "k 16, repeated False"), 335),
        (("doubles_a5_in_a6", record.DOUBLE_ZERO), 1343),
    ],
)
def test_validate_rejects_a_changed_value(path: tuple[str, ...], value: object) -> None:
    mutant = copy.deepcopy(retained())
    target: dict[str, object] = mutant
    for key in path[:-1]:
        target = target[key]  # type: ignore[assignment]
    target[path[-1]] = value
    with pytest.raises(RuntimeError):
        record.validate(mutant)


def test_validate_rejects_a_failed_certificate() -> None:
    mutant = copy.deepcopy(retained())
    tally = mutant["a6_four_term"]
    if not isinstance(tally, dict):
        raise AssertionError("the A_6 tally is an object")
    key = record.certified_key((20, 9, 2, 6, 495))
    tally[key.replace("rank at most 6 True", "rank at most 6 False")] = tally.pop(key)
    with pytest.raises(RuntimeError):
        record.validate(mutant)


def test_validate_rejects_a_changed_direction_in_both_lists() -> None:
    mutant = copy.deepcopy(retained())
    orbits = mutant["orbits"]
    if not isinstance(orbits, dict):
        raise AssertionError("the orbits are an object")
    for key in ("constant_terms_zero", "leading_form_zero"):
        orbits["B9"][key][0] = False
    with pytest.raises(RuntimeError):
        record.validate(mutant)


def test_validate_rejects_a_renamed_reading() -> None:
    mutant = copy.deepcopy(retained())
    tally = mutant["a6_four_term"]
    if not isinstance(tally, dict):
        raise AssertionError("the A_6 tally is an object")
    tally["k 12, skipped"] = tally.pop("k 12, repeated False")
    with pytest.raises(RuntimeError):
        record.validate(mutant)


def test_rank_certificate_reads_more_than_a_basis() -> None:
    pencil = record.Pencil(5, ((1, 1), (10, 1), (25, 1), (27, 1)))
    ranks = [int(record.fmpz_mat(pencil.forms[u].astype(object).tolist()).rank()) for u in pencil.complex_basis()]
    expect(ranks, [4, 4, 4, 4])
    expect(pencil.rank_certificate(2), (False, 10))


def test_double_of_a_double_has_no_certificate() -> None:
    point = ((1, 1), (10, 1), (23, 1), (24, 1))
    expect(record.root_key(7, point), "k 16, dim M 3, repeated True, no certificate")


def test_double_of_a_singular_point() -> None:
    singular, smooth = ((1, 1), (10, 1), (23, 1), (24, 1)), ((1, 1), (10, 1), (3, 1), (20, 1))
    expect(record.quadric_values(singular), (True, True))
    expect(record.Pencil(5, singular).space_dimension(), 0)
    expect(record.double_key(6, singular, 0), record.DOUBLE_ZERO)
    expect(record.Pencil(5, smooth).k, 8)
    expect(record.quadric_values(smooth) == (True, True), False)


def test_rank_certificate_reads_the_rank() -> None:
    pencil = record.Pencil(6, ((1, 1), (10, 1), (35, 1), (44, 1)))
    expect((pencil.k, pencil.central_multiplicity()), (16, 3))
    expect(pencil.rank_certificate(2), (True, 28))
    expect(pencil.rank_certificate(0)[0], False)
