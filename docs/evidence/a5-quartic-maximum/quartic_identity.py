"""Verify the quartic deficit and its nonnegative decomposition in Z[x_0,...,x_31]."""

from __future__ import annotations

import itertools
import json
import math
import sys
from pathlib import Path
from typing import Any

import flint

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import parallel  # noqa: E402
from cd_core import cd_sign  # noqa: E402

DIM = 32
RING = flint.fmpz_mpoly_ctx.get(tuple(f"x{i}" for i in range(DIM)), "degrevlex")
Poly = Any
Vector = list[Poly]
FORM: dict[tuple[int, ...], int] = {
    (1, 2, 4, 7): 1,
    (1, 2, 5, 6): -1,
    (1, 3, 4, 6): -1,
    (1, 3, 5, 7): -1,
    (2, 3, 4, 5): 1,
    (2, 3, 6, 7): -1,
    (4, 5, 6, 7): -1,
}
PAIRS = list(itertools.combinations(range(7), 2))


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ArithmeticError(message)


def dot(lhs: Vector, rhs: Vector) -> Poly:
    return sum((x * y for x, y in zip(lhs, rhs, strict=True)), RING.constant(0))


def norm(vector: Vector) -> Poly:
    return dot(vector, vector)


def combine(lhs: Vector, rhs: Vector, s: Poly, t: Poly) -> Vector:
    return [s * x + t * y for x, y in zip(lhs, rhs, strict=True)]


def column(x: Vector, j: int) -> Vector:
    """Column j of L, the left multiplication by x, from the scalar multiplication law."""
    return [x[r ^ j] * cd_sign(DIM, r ^ j, j) for r in range(DIM)]


def gram_square(pair: tuple[int, int]) -> dict[tuple[int, ...], int]:
    """One term of tr((L^T L)^2): a squared Gram entry, doubled off the diagonal, as exponent-coefficient pairs.

    python-flint 0.9 polynomials do not pickle, so a worker returns the term dictionary of its polynomial.
    """
    i, j = pair
    x = list(RING.gens())
    term = dot(column(x, i), column(x, j)) ** 2 * (1 if i == j else 2)
    return dict(term.to_dict())


def quartic() -> Poly:
    """tr((L^T L)^2) in the generators, its 528 Gram-entry squares spread over the process pool."""
    pairs = [(i, j) for i in range(DIM) for j in range(i, DIM)]
    return sum((RING.from_dict(terms) for terms in parallel.ordered_map(gram_square, pairs)), RING.constant(0))


def sign(indices: tuple[int, ...]) -> int:
    swaps = sum(x > y for x, y in itertools.combinations(indices, 2))
    return -1 if swaps % 2 else 1


def four_form(vectors: tuple[Vector, Vector, Vector, Vector]) -> Poly:
    """The signed sum of seven four-by-four minors, using one-based octonion indices."""
    total = RING.constant(0)
    for minor, coefficient in FORM.items():
        for indices in itertools.permutations(minor):
            total += coefficient * sign(indices) * math.prod(v[i - 1] for v, i in zip(vectors, indices, strict=True))
    return total


def wedge(lhs: Vector, rhs: Vector, pair: tuple[int, int]) -> Poly:
    i, j = pair
    return lhs[i] * rhs[j] - lhs[j] * rhs[i]


def wedge_squares(a: Vector, b: Vector, c: Vector, d: Vector, orientation: int) -> Poly:
    """Pair a,b and c,d; each of 21 row and column pairs occurs on two signed edges."""
    total = RING.constant(0)
    row_count = dict.fromkeys(PAIRS, 0)
    col_count = dict.fromkeys(PAIRS, 0)
    for row, col in itertools.product(PAIRS, repeat=2):
        indices = tuple(i + 1 for i in (*row, *col))
        coefficient = FORM.get(tuple(sorted(indices)), 0) * sign(indices)
        if coefficient:
            total += (wedge(a, b, row) - orientation * coefficient * wedge(c, d, col)) ** 2
            row_count[row] += 1
            col_count[col] += 1
    require(set(row_count.values()) == {2} and set(col_count.values()) == {2}, "four-form pair degrees")
    return total


def deficits(x: Vector) -> tuple[Poly, Poly]:
    alpha, beta, gamma, delta = x[::8]
    u, v, w, y = [x[8 * i + 1 : 8 * i + 8] for i in range(4)]
    a, b = combine(u, y, 1, 1), combine(v, w, 1, -1)
    c, d = combine(u, y, 1, -1), combine(v, w, 1, 1)
    p, q = norm(a) + norm(b), norm(c) + norm(d)
    imag = norm(u) + norm(v) + norm(w) + norm(y)
    s, r = beta**2 + delta**2, alpha**2 + gamma**2
    t = norm(combine(u, w, delta, -beta)) + norm(combine(y, v, beta, -delta))
    squares = (
        (norm(a) - norm(b)) ** 2
        + 4 * dot(a, b) ** 2
        + (norm(c) - norm(d)) ** 2
        + 4 * dot(c, d) ** 2
        + (dot(a, c) + dot(b, d)) ** 2
        + (dot(a, d) - dot(b, c)) ** 2
    )
    alternating = four_form((a, b, c, d))
    grouped = squares + 4 * (p * q - alternating) + 7 * ((imag + s + r) ** 2 - imag**2) - 12 * t
    # psi(A,C,B,D) = -psi(A,B,C,D), psi(A,D,B,C) = psi(A,B,C,D).
    exterior_squares = (
        wedge_squares(a, c, b, d, -1)
        + wedge_squares(a, d, b, c, 1)
        + 2 * sum(dot(lhs, rhs) ** 2 for lhs, rhs in ((a, c), (b, d), (a, d), (b, c)))
    )
    scalar_squares = 12 * (norm(combine(u, w, beta, delta)) + norm(combine(y, v, delta, beta)))
    positive = (
        squares + 2 * p * q + exterior_squares + 2 * s * imag + 7 * s**2 + 7 * r * (2 * (imag + s) + r) + scalar_squares
    )
    return grouped, positive


def main() -> None:
    x = list(RING.gens())
    target = 88 * norm(x) ** 2 - quartic()
    grouped, positive = deficits(x)
    require(target == 8 * grouped, "deficit differs from the four-form identity")
    require(target == 8 * positive, "deficit differs from its nonnegative decomposition")
    # A mutated four-form sign changes 1247. Its coefficient is detected by the single-term minor witness.
    minor = (1, 2, 4, 7)
    FORM[minor] *= -1
    try:
        mutant_grouped, mutant_positive = deficits(x)
    finally:
        FORM[minor] *= -1
    require(target != 8 * mutant_grouped and target != 8 * mutant_positive, "undetected four-form mutation")
    print(
        json.dumps(
            {
                "dimension": DIM,
                "degree_four_monomials": math.comb(DIM + 3, 4),
                "nonzero_deficit_coefficients": len(target),
                "nonzero_identity_residual": len(target - 8 * grouped),
                "nonzero_positive_residual": len(target - 8 * positive),
                "mutated_residual_coefficients": len(target - 8 * mutant_positive),
                "wedge_squares": 84,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
