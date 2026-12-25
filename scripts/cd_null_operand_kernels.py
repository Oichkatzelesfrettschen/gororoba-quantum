"""Kernels of left multiplication by null operands of the Cayley-Dickson algebras.

A null operand is a nonzero x with N(x) = sum x_k^2 = 0 over a field that holds a square root of -1. Its line holds one
idempotent when Re(x) != 0 and square-zero elements when Re(x) = 0 (A5-661). The record holds six parts:

- sampled left nullities of random idempotents and square-zero elements modulo two primes, levels 3 to 7;
- the identity x (x* e_h) = N(x) e_h, h = 2^(n-1), at every polarized basis pair of levels 1 to 8, which puts x* and
  x* e_h in the kernel of L_x at every null x;
- the exact kernels of r i + L_w over Q(i) at six real elements w of A_5 with N(w) = r^2, against the eigenspaces of
  L_w^T L_w for the eigenvalue N(w);
- integer elements of A_5, A_6 and A_7 whose eigenspace for the eigenvalue N(w) has dimension 4;
- the polynomial sections of the kernel over the norm quadric in low degree, and four generators at level 4 that are
  independent at every point of a line on the quadric;
- a mutant sign table on which the identity fails.

Signs come from gororoba_quantum/cd_core.py; ranks from python-flint. Seeds are ANU values cited by file and index.

Usage:
    "$PYTHON" scripts/cd_null_operand_kernels.py (--out FILE | --check FILE | --self-test)
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from collections import Counter
from itertools import combinations, combinations_with_replacement
from math import comb
from pathlib import Path
from typing import Any

from flint import fmpz_mat, nmod_mat, nmod_poly

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
from cd_core import cd_sign  # noqa: E402
from parallel import ordered_map  # noqa: E402
from qrng_seeds import resolve  # noqa: E402

DRAW = "qrng:docs/evidence/anu_qrng/draw-2026-12-24T213726Z.json"
PRIMES = (32009, 65521)
SAMPLES = {3: 48, 4: 48, 5: 48, 6: 24, 7: 12}
KINDS = ("idempotent", "square-zero")
GENERIC = {3: 4, 4: 4, 5: 2, 6: 2, 7: 2}
IDENTITY_LEVELS = range(1, 9)
# Four-unit elements w of A_5, N(w) = 4, with the dimension of their eigenspace for the eigenvalue N(w).
FOUR_UNIT = {
    (1, 2, 12, 25): 4,
    (1, 2, 3, 17): 8,
    (1, 2, 9, 24): 12,
    (1, 2, 3, 9): 16,
    (1, 2, 3, 28): 24,
    (1, 2, 3, 4): 32,
}
MAX_SCALE = 8
# (level, degree) of the kernel sections, with the number modulo the multiples of N that the generators give.
SECTIONS = {(3, 1): 8, (4, 1): 2, (5, 1): 2, (6, 1): 2, (7, 1): 2, (4, 2): 34, (5, 2): 64, (4, 3): 302}
# The line s u + v on the quadric of level 4, coordinates (real, imaginary).
LINE_U = {1: (1, 0), 2: (0, 1), 12: (1, 0), 15: (0, 1)}
LINE_V = {4: (1, 0), 8: (0, 1), 10: (1, 0), 5: (0, 1)}
Table = list[list[int]]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def sign_table(level: int) -> Table:
    dim = 1 << level
    return [[cd_sign(dim, i, j) for j in range(dim)] for i in range(dim)]


def left_rows(signs: Table, x: list[int]) -> list[list[int]]:
    """The matrix of y -> x y: e_i e_k = s(i, k) e_(i xor k)."""
    dim = len(x)
    rows = [[0] * dim for _ in range(dim)]
    for i, value in enumerate(x):
        if value:
            for k in range(dim):
                rows[i ^ k][k] += value * signs[i][k]
    return rows


def square_root(value: int, prime: int) -> int | None:
    return next((r for r in range(prime) if r * r % prime == value % prime), None)


def null_operand(rng: random.Random, dim: int, prime: int, kind: str) -> list[int]:
    """Uniform coordinates 1 to D - 2, Re(x) = 1/2 or 0, and the last coordinate solved from N(x) = 0."""
    real = pow(2, -1, prime) if kind == "idempotent" else 0
    while True:
        head = [real, *(rng.randrange(prime) for _ in range(dim - 2))]
        last = square_root(-sum(v * v for v in head), prime)
        if last is not None and any(head):
            return [*head, last]


def sample_row(item: tuple[int, int, str, int]) -> dict[str, Any]:
    level, prime, kind, seed = item
    rng = random.Random(seed)
    dim = 1 << level
    signs = sign_table(level)
    counts: Counter[int] = Counter()
    for _ in range(SAMPLES[level]):
        x = null_operand(rng, dim, prime, kind)
        rows = [[v % prime for v in row] for row in left_rows(signs, x)]
        counts[dim - nmod_mat(rows, prime).rank()] += 1
    return {
        "level": level,
        "prime": prime,
        "kind": kind,
        "nullities": {str(k): counts[k] for k in sorted(counts)},
    }


def sample_items() -> list[tuple[int, int, str, int]]:
    keys = [(level, prime, kind) for level in SAMPLES for prime in PRIMES for kind in KINDS]
    return [(*key, resolve(f"{DRAW}#{index}")[0]) for index, key in enumerate(keys)]


def identity_failures(signs: Table) -> int:
    """Basis pairs i <= j at which e_i (e_j* e_h) + e_j (e_i* e_h) differs from 2 [i = j] e_h."""
    dim = len(signs)
    half = dim >> 1

    def term(i: int, j: int) -> tuple[int, int]:
        conjugate = 1 if j == 0 else -1
        return i ^ j ^ half, conjugate * signs[j][half] * signs[i][j ^ half]

    failures = 0
    for i in range(dim):
        for j in range(i, dim):
            (index, first), (_, second) = term(i, j), term(j, i)
            wanted = 2 if i == j else 0
            failures += first + second != wanted or (i == j and index != half)
    return failures


def fixed_dimension(signs: Table, w: list[int]) -> int:
    """The dimension of the eigenspace of L_w^T L_w for the eigenvalue N(w)."""
    left = fmpz_mat(left_rows(signs, w))
    gram = left.transpose() * left
    norm = sum(v * v for v in w)
    for i in range(len(w)):
        gram[i, i] = gram[i, i] - norm
    return len(w) - int(gram.rank())


def idempotent_nullity(signs: Table, w: list[int], root: int) -> int:
    """The complex nullity of r i + L_w, a multiple of the left multiplication by the idempotent (1 + w/(r i))/2."""
    dim = len(w)
    left = left_rows(signs, w)
    real = [[0] * (2 * dim) for _ in range(2 * dim)]
    for i in range(dim):
        real[i][dim + i], real[dim + i][i] = -root, root
        for k in range(dim):
            real[i][k] = real[dim + i][dim + k] = left[i][k]
    nullity = 2 * dim - int(fmpz_mat(real).rank())
    require(nullity % 2 == 0, "a complex kernel has even real dimension")
    return nullity // 2


def dictionary_row(item: tuple[tuple[int, ...], int]) -> dict[str, Any]:
    indices, expected = item
    signs = sign_table(5)
    w = [1 if k in indices else 0 for k in range(32)]
    fixed = fixed_dimension(signs, w)
    require(fixed == expected, f"eigenspace of {indices}: {fixed}")
    return {"units": list(indices), "fixed_dimension": fixed, "idempotent_nullity": idempotent_nullity(signs, w, 2)}


def lift(signs: Table, below: list[int]) -> tuple[list[int], list[int]] | None:
    """The first (m below, e_b) with fixed dimension 4, b over the units orthogonal to 1 and the newest one below."""
    half = len(below)
    for scale in range(1, MAX_SCALE + 1):
        for unit in range(1, half):
            if unit == half >> 1:
                continue
            w = [scale * v for v in below] + [1 if k == unit else 0 for k in range(half)]
            if fixed_dimension(signs, w) == 4:
                return w, [scale, unit]
    return None


def witnesses() -> list[dict[str, Any]]:
    w = [1 if k in (1, 2, 12, 25) else 0 for k in range(32)]
    rows: list[dict[str, Any]] = [{"level": 5, "step": None, "fixed_dimension": fixed_dimension(sign_table(5), w)}]
    for level in (6, 7):
        found = lift(sign_table(level), w)
        rows.append({"level": level, "step": found and found[1], "fixed_dimension": 4 if found else None})
        if found is None:
            break
        w = found[0]
    return rows


def section_count(item: tuple[int, int]) -> dict[str, Any]:
    """Forms v of a degree with x v(x) = N(x) w(x), less the multiples of N, one linear system per XOR index."""
    level, degree = item
    signs = sign_table(level)
    dim = 1 << level
    prime = PRIMES[0]
    forms = list(combinations_with_replacement(range(dim), degree))
    lower = list(combinations_with_replacement(range(dim), degree - 1))
    total = 0
    for shift in range(dim):
        rows: dict[tuple[int, ...], dict[int, int]] = {}
        for column, form in enumerate(forms):
            index = shift
            for i in form:
                index ^= i
            for j in range(dim):
                row = rows.setdefault(tuple(sorted((*form, j))), {})
                row[column] = row.get(column, 0) + signs[j][index]
        for column, form in enumerate(lower, len(forms)):
            for j in range(dim):
                row = rows.setdefault(tuple(sorted((*form, j, j))), {})
                row[column] = row.get(column, 0) - 1
        width = len(forms) + len(lower)
        matrix = nmod_mat(len(rows), width, prime)
        for i, row in enumerate(rows.values()):
            for column, value in row.items():
                matrix[i, column] = value % prime
        total += width - matrix.rank()
    multiples = dim * comb(dim + degree - 3, degree - 2) if degree >= 2 else 0
    return {"level": level, "degree": degree, "sections": total - multiples}


def line_rank(prime: int) -> dict[str, int]:
    """The generators x* y, y = 1, e_8, (a, 0), (b, 0), along the line: the degree of the gcd of their maximal minors
    and the rank of their leading coefficients, which are their values at the point u."""
    dim = 16
    signs = sign_table(4)
    root = square_root(-1, prime)
    require(root is not None, "a square root of -1")

    def poly(*coefficients: int) -> nmod_poly:
        return nmod_poly([c % prime for c in coefficients], prime)

    def value(point: dict[int, tuple[int, int]], k: int) -> int:
        real, imaginary = point.get(k, (0, 0))
        return real + (root or 0) * imaginary

    def product(left: list[nmod_poly], right: list[nmod_poly]) -> list[nmod_poly]:
        out = [poly(0) for _ in range(dim)]
        for i in range(dim):
            for k in range(dim):
                out[i ^ k] = out[i ^ k] + signs[i][k] * left[i] * right[k]
        return out

    x = [poly(value(LINE_V, k), value(LINE_U, k)) for k in range(dim)]
    require(sum((c * c for c in x), poly(0)) == poly(0), "the line lies on the quadric")
    star = [x[0], *(-c for c in x[1:])]
    zero = [poly(0)] * 8
    units = [[poly(int(k == unit)) for k in range(dim)] for unit in (0, 8)]
    generators = [product(star, y) for y in (*units, x[:8] + zero, x[8:] + zero)]
    require(all(c == poly(0) for g in generators for c in product(x, g)), "the generators lie in the kernel")

    def minor(columns: tuple[int, ...], rows: tuple[int, ...]) -> nmod_poly:
        if not rows:
            return poly(1)
        out = poly(0)
        for position, column in enumerate(columns):
            rest = columns[:position] + columns[position + 1 :]
            out = out + (-1) ** position * generators[rows[0]][column] * minor(rest, rows[1:])
        return out

    divisor = poly(0)
    for columns in combinations(range(dim), 4):
        divisor = divisor.gcd(minor(columns, (0, 1, 2, 3)))
        if divisor != poly(0) and divisor.degree() == 0:
            break
    leading = [[int(g[k][d]) for k in range(dim)] for g, d in zip(generators, (1, 1, 2, 2), strict=True)]
    return {"prime": prime, "gcd_degree": int(divisor.degree()), "rank_at_u": int(nmod_mat(leading, prime).rank())}


def identity_level(n: int) -> int:
    return identity_failures(sign_table(n))


def mutant_failures() -> int:
    signs = sign_table(3)
    signs[1][2] = -signs[1][2]
    return identity_failures(signs)


def record() -> dict[str, Any]:
    return {
        "schema": "cd-null-operand-kernels-v1",
        "draw": DRAW,
        "samples": ordered_map(sample_row, sample_items(), min_items=2),
        "identity_failures": dict(
            zip(
                map(str, IDENTITY_LEVELS),
                ordered_map(identity_level, list(IDENTITY_LEVELS), min_items=2),
                strict=True,
            )
        ),
        "dictionary": ordered_map(dictionary_row, list(FOUR_UNIT.items()), min_items=2),
        "witnesses": witnesses(),
        "sections": ordered_map(section_count, list(SECTIONS), min_items=2),
        "line": ordered_map(line_rank, list(PRIMES), min_items=2),
        "mutant_identity_failures": mutant_failures(),
    }


def verify(data: dict[str, Any]) -> None:
    require((data["schema"], data["draw"]) == ("cd-null-operand-kernels-v1", DRAW), "schema and draw")
    require(
        [(row["level"], row["prime"], row["kind"]) for row in data["samples"]] == [item[:3] for item in sample_items()],
        "the sampled cases",
    )
    require(list(data["identity_failures"]) == [str(n) for n in IDENTITY_LEVELS], "the levels of the identity")
    require(
        {tuple(row["units"]): row["fixed_dimension"] for row in data["dictionary"]} == FOUR_UNIT,
        "the elements of four units",
    )
    for row in data["samples"]:
        generic = GENERIC[row["level"]]
        counts = {int(k): v for k, v in row["nullities"].items()}
        require(min(counts) == generic, f"smallest nullity of {row}")
        require(max(counts, key=lambda k: counts[k]) == generic, f"commonest nullity of {row}")
        require(sum(counts.values()) == SAMPLES[row["level"]], f"number of draws in {row}")
    require(not any(data["identity_failures"].values()), "x (x* e_h) = N(x) e_h")
    for row in data["dictionary"]:
        require(2 * row["idempotent_nullity"] == row["fixed_dimension"], f"half the eigenspace: {row}")
    require([row["fixed_dimension"] for row in data["witnesses"]] == [4, 4, 4], "witnesses of dimension 4")
    require(
        {(row["level"], row["degree"]): row["sections"] for row in data["sections"]} == SECTIONS,
        "the kernel sections by level and degree",
    )
    require(
        [(row["prime"], row["gcd_degree"], row["rank_at_u"]) for row in data["line"]] == [(p, 0, 4) for p in PRIMES],
        "the four generators of level 4 are independent along the line",
    )
    require(data["mutant_identity_failures"] > 0, "the mutant keeps the identity")


def self_test() -> None:
    signs = sign_table(4)
    zero_divisor = [1 if k in (1, 10) else 0 for k in range(16)]
    require(16 - int(fmpz_mat(left_rows(signs, zero_divisor)).rank()) == 4, "nullity of e_1 + e_10")
    require(identity_failures(signs) == 0 and mutant_failures() > 0, "identity and its mutant")
    x = null_operand(random.Random(sample_items()[0][3]), 8, PRIMES[0], "idempotent")
    rows = left_rows(sign_table(3), x)
    square = [sum(a * b for a, b in zip(row, x, strict=True)) % PRIMES[0] for row in rows]
    require(square == x, "the sampled idempotent satisfies x x = x")
    require(rows != [[-v for v in row] for row in rows], "nonzero matrix")
    require(section_count((3, 1))["sections"] == 8, "the octonions have eight linear sections")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        self_test()
        print("self-test: pass")
        return 0
    data = record()
    text = json.dumps(data, indent=1) + "\n"
    if args.out:
        args.out.write_text(text)
    verify(data)
    if args.check:
        require(args.check.read_text() == text, f"{args.check} differs from the replay")
    print("record: pass")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
