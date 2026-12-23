"""Contracts of the span of the matrices L_a^T L_a in the Cayley-Dickson algebras."""

from __future__ import annotations

import left_square_span as span
import pytest
from flint import fmpz_mat


def test_span_dimensions_and_proof_steps() -> None:
    if [span.span_dimension(n) for n in range(3, 7)] != [1, 22, 127, 592]:
        raise AssertionError("span dimensions")
    if [span.proof_steps(n) for n in range(3, 6)] != [7, 15, 31]:
        raise AssertionError("classes checked")


def test_the_class_sum_equals_the_rank_of_the_whole_span() -> None:
    s = span.sign_table(16)

    def square(terms: dict[int, int]) -> list[int]:
        left = [[0] * 16 for _ in range(16)]
        for i, x in terms.items():
            for k in range(16):
                left[i ^ k][k] += x * s[i][k]
        return [sum(r[a] * r[b] for r in left) for a in range(16) for b in range(16)]

    rows = [square({i: 1, j: 1}) for i in range(16) for j in range(i, 16)]
    if int(fmpz_mat(rows).rank()) != span.span_dimension(4):
        raise AssertionError("rank of the 136 squares")


def test_a_wrong_class_rank_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(span, "predicted_rank", lambda m: 0 if m < 9 or m == 16 else 3)
    span.span_dimension(4)
    with pytest.raises(AssertionError, match="class ranks at dimension 32"):
        span.span_dimension(5)


def test_a_changed_sign_breaks_the_block_form() -> None:
    half, s, double = (span.sign_table(d) for d in (8, 16, 32))
    span.check_class(half, s, double, 3)
    s[1][5] = -s[1][5]
    with pytest.raises(AssertionError, match="class 3 at dimension 16"):
        span.check_class(half, s, double, 3)


def test_a_changed_sign_of_the_double_breaks_the_rows() -> None:
    half, s, double = (span.sign_table(d) for d in (8, 16, 32))
    double[2][16 + 5] = -double[2][16 + 5]
    with pytest.raises(AssertionError, match="rows? of class"):
        for m in range(1, 16):
            span.check_class(half, s, double, m)
