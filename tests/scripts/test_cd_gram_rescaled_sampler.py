"""Bounded checks of the rescaled-sampler producer: identities, block routes, bound, validate."""

from __future__ import annotations

import copy
import functools
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import cd_gram_rescaled_sampler as record  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


@functools.cache
def small() -> tuple[dict[str, Any], list[int], tuple[list[tuple[int, int]], int]]:
    prep = record.prep_item((4, (1, 2, 10)))
    defect = tuple(tuple(pair) for pair in prep["defect"])
    top = record.top_item(prep)
    sums = [record.block_sums((4, defect, d, top)) for d in range(16)]
    return prep, [sum(col) for col in zip(*sums, strict=True)], record.pauli_spectrum(prep)


def test_the_full_rescaled_sum_equals_the_moment() -> None:
    prep, _, _ = small()
    for k in (8, 16):
        trunc = record.truncation(prep, k)
        full = sum((g * t for g, t in zip(trunc["gamma"], trunc["tau"], strict=True)), Fraction(0))
        expect(full, trunc["exact"])
        for centered in (False, True):
            ser = record.series(prep, k, centered)
            expect(sum((a * t for a, t in zip(ser["a"], ser["traces"], strict=True)), Fraction(0)), trunc["exact"])


def test_the_shift_identity_matches_enumeration() -> None:
    prep, totals, _ = small()
    mats = record.letter_matrices(4, prep)
    identity = np.eye(16, dtype=np.int64)
    for c, w in ((3, 1), (0, 1), (7, 2)):
        maps = ([(identity, c)] if c else []) + [(mat, w) for mat in mats]
        total = c + w * len(mats)
        expect(record.shifted_q(totals, c, w, total, 16, 2)[2], record.enumerate_q(maps, total, 16, 2))


def test_chebyshev_basis_of_known_polynomials() -> None:
    expect(record.chebyshev_basis([Fraction(1)]), [Fraction(1)])
    expect(
        record.chebyshev_basis([Fraction(0), Fraction(0), Fraction(0), Fraction(4)]), [0, Fraction(3), 0, Fraction(1)]
    )


MONOMIAL = {"rate_micro": 10**7, "log2_samples_micro": 10**9}


@functools.cache
def cached_row() -> dict[str, Any]:
    prep, totals, spectrum = small()
    original = record.monomial_cells
    record.monomial_cells = lambda: {(4, (1, 2, 10), str(k)): MONOMIAL for k in prep["degrees"]}
    try:
        return record.summary_item((prep, totals, spectrum))
    finally:
        record.monomial_cells = original


def row(monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    prep, _, _ = small()
    monkeypatch.setattr(record, "monomial_cells", lambda: {(4, (1, 2, 10), str(k)): MONOMIAL for k in prep["degrees"]})
    return copy.deepcopy(cached_row())


def test_a_summary_row_respects_the_proved_bound(monkeypatch: pytest.MonkeyPatch) -> None:
    for cell in row(monkeypatch)["cells"].values():
        expect(cell["moment_bracket_nano"][1] <= 10**9, True)
        expect(cell["pauli_moment_bracket_nano"][1] <= 10**9, True)
        for entry in cell["series"].values():
            expect(entry["moment_bracket_nano"][1] <= 10**9, True)
        expect(cell["truncation_within_tolerance"], True)


def minimal(monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    one = row(monkeypatch)
    monkeypatch.setattr(record, "supports", lambda: [(4, (1, 2, 10))])
    monkeypatch.setattr(record, "degrees_for", lambda n, m: tuple(int(k) for k in one["cells"]))
    monkeypatch.setattr(record, "sources", lambda: {})
    result: dict[str, Any] = {"schema": record.SCHEMA, "sources": {}, "rows": [one]}
    result["verdicts"] = record.verdicts(result)
    return result


def test_validate_accepts_a_consistent_record(monkeypatch: pytest.MonkeyPatch) -> None:
    record.validate(minimal(monkeypatch))


def test_validate_rejects_a_wrong_alpha(monkeypatch: pytest.MonkeyPatch) -> None:
    result = minimal(monkeypatch)
    result["rows"][0]["alpha"] = "1"
    with pytest.raises(RuntimeError):
        record.validate(result)


@pytest.mark.parametrize(
    "field, value",
    [
        ("log2_samples_micro", 0),
        ("moment_bracket_nano", [5, 1]),
        ("L", 10**6),
        ("pauli_log2_samples_micro", 0),
        ("best", "other"),
        ("pauli_rate_micro", 1),
        ("pauli_log2_samples_micro_shift", 1000),
        ("series", {}),
        ("lowest", "other"),
    ],
)
def test_validate_rejects_a_tampered_cell(monkeypatch: pytest.MonkeyPatch, field: str, value: object) -> None:
    result = minimal(monkeypatch)
    first = next(iter(result["rows"][0]["cells"]))
    cell = result["rows"][0]["cells"][first]
    if field.endswith("_shift"):
        cell[field.removesuffix("_shift")] += value
    else:
        cell[field] = value
    with pytest.raises(RuntimeError):
        record.validate(result)


def test_validate_rejects_a_tampered_series(monkeypatch: pytest.MonkeyPatch) -> None:
    result = minimal(monkeypatch)
    first = next(iter(result["rows"][0]["cells"]))
    result["rows"][0]["cells"][first]["series"]["centered"]["log2_samples_micro"] += 1000
    with pytest.raises(RuntimeError):
        record.validate(result)
