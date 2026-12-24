"""Kernels of left multiplication by null operands of the Cayley-Dickson algebras.

A null operand is a nonzero x with N(x) = sum x_k^2 = 0 over a field that holds a square root of -1. Its line holds one
idempotent when Re(x) != 0 and square-zero elements when Re(x) = 0 (A5-661). The record holds five parts:

- sampled left nullities of random idempotents and square-zero elements modulo two primes, levels 3 to 7;
- the identity x (x* e_h) = N(x) e_h, h = 2^(n-1), at every polarized basis pair of levels 1 to 8, which puts x* and
  x* e_h in the kernel of L_x at every null x;
- the exact kernels of r i + L_w over Q(i) at six real elements w of A_5 with N(w) = r^2, against the eigenspaces of
  L_w^T L_w for the eigenvalue N(w);
- integer elements of A_5, A_6 and A_7 whose eigenspace for the eigenvalue N(w) has dimension 4;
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
from pathlib import Path
from typing import Any

from flint import fmpz_mat, nmod_mat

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


def mutant_failures() -> int:
    signs = sign_table(3)
    signs[1][2] = -signs[1][2]
    return identity_failures(signs)


def record() -> dict[str, Any]:
    return {
        "schema": "cd-null-operand-kernels-v1",
        "draw": DRAW,
        "samples": ordered_map(sample_row, sample_items(), min_items=2),
        "identity_failures": {str(n): identity_failures(sign_table(n)) for n in IDENTITY_LEVELS},
        "dictionary": ordered_map(dictionary_row, list(FOUR_UNIT.items()), min_items=2),
        "witnesses": witnesses(),
        "mutant_identity_failures": mutant_failures(),
    }


def verify(data: dict[str, Any]) -> None:
    for row in data["samples"]:
        generic = GENERIC[row["level"]]
        counts = {int(k): v for k, v in row["nullities"].items()}
        require(min(counts) == generic, f"smallest nullity of {row}")
        require(max(counts, key=lambda k: counts[k]) == generic, f"commonest nullity of {row}")
    require(not any(data["identity_failures"].values()), "x (x* e_h) = N(x) e_h")
    for row in data["dictionary"]:
        require(2 * row["idempotent_nullity"] == row["fixed_dimension"], f"half the eigenspace: {row}")
    require([row["fixed_dimension"] for row in data["witnesses"]] == [4, 4, 4], "witnesses of dimension 4")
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
