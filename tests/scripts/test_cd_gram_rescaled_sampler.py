"""Bounded checks of the rescaled-sampler producer: exact identity, weighted block route, bound, validate."""

from __future__ import annotations

import functools
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import cd_gram_rescaled_sampler as record  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


@functools.cache
def small() -> tuple[dict[str, Any], list[list[int]]]:
    prep = record.prep_item((4, (1, 2, 10)))
    c_id, c_letter, _ = record.weights(prep)
    defect = tuple(tuple(pair) for pair in prep["defect"])
    top = record.top_item(prep)
    return prep, [record.block_sums((4, defect, d, max(top, 2), c_id, c_letter)) for d in range(16)]


def test_the_full_rescaled_sum_equals_the_moment() -> None:
    prep, _ = small()
    for k in (8, 16):
        trunc = record.truncation(prep, k)
        full = sum((g * t for g, t in zip(trunc["gamma"], trunc["tau"], strict=True)), Fraction(0))
        expect(full, trunc["exact"])


def test_the_weighted_block_route_matches_enumeration() -> None:
    prep, sums = small()
    _, _, total = record.weights(prep)
    expect(Fraction(sum(s[2] for s in sums), total**2 * 256), record.enumerated_q(4, prep, 2))


def test_chebyshev_basis_of_known_polynomials() -> None:
    expect(record.chebyshev_basis([Fraction(1)]), [Fraction(1)])
    expect(
        record.chebyshev_basis([Fraction(0), Fraction(0), Fraction(0), Fraction(4)]), [0, Fraction(3), 0, Fraction(1)]
    )


def test_a_summary_row_respects_the_proved_bound(monkeypatch: pytest.MonkeyPatch) -> None:
    prep, sums = small()
    monomial = {(4, (1, 2, 10), str(k)): {"rate_micro": 10**7, "log2_samples_micro": 10**9} for k in prep["degrees"]}
    monkeypatch.setattr(record, "monomial_cells", lambda: monomial)
    row = record.summary_item((prep, sums, record.pauli_q((prep, len(sums[0]) - 1))))
    for cell in row["cells"].values():
        expect(cell["moment_bracket_nano"][1] <= 10**9, True)
        expect(cell["truncation_within_tolerance"], True)


def minimal(monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    prep, sums = small()
    monomial = {(4, (1, 2, 10), str(k)): {"rate_micro": 10**7, "log2_samples_micro": 10**9} for k in prep["degrees"]}
    monkeypatch.setattr(record, "monomial_cells", lambda: monomial)
    row = record.summary_item((prep, sums, record.pauli_q((prep, len(sums[0]) - 1))))
    monkeypatch.setattr(record, "supports", lambda: [(4, (1, 2, 10))])
    monkeypatch.setattr(record, "degrees_for", lambda n, m: tuple(int(k) for k in row["cells"]))
    monkeypatch.setattr(record, "sources", lambda: {})
    result: dict[str, Any] = {"schema": "cd-gram-rescaled-sampler-v2", "sources": {}, "rows": [row]}
    result["verdicts"] = record.verdicts(result)
    return result


def test_validate_rejects_a_wrong_alpha(monkeypatch: pytest.MonkeyPatch) -> None:
    result = minimal(monkeypatch)
    result["rows"][0]["alpha"] = "1"
    with pytest.raises(RuntimeError):
        record.validate(result)


def test_validate_accepts_a_consistent_record(monkeypatch: pytest.MonkeyPatch) -> None:
    record.validate(minimal(monkeypatch))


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
    ],
)
def test_validate_rejects_a_tampered_cell(monkeypatch: pytest.MonkeyPatch, field: str, value: object) -> None:
    result = minimal(monkeypatch)
    first = next(iter(result["rows"][0]["cells"]))
    if field.endswith("_shift"):
        name = field.removesuffix("_shift")
        result["rows"][0]["cells"][first][name] += value
    else:
        result["rows"][0]["cells"][first][field] = value
    with pytest.raises(RuntimeError):
        record.validate(result)
