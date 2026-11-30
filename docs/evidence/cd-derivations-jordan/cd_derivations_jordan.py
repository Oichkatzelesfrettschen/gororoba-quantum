"""Exact derivation dimensions of the Cayley-Dickson algebras through D = 32 and the Jordan identity of H_3(A).

Derivations: d(xy) = d(x) y + x d(y) on the cd_core structure constants, with d an unknown D x D matrix, is a linear
system of D^3 equations in D^2 unknowns with integer coefficients. Its solution space over GF(p) has dimension at least
the rational one (a rank over Q bounds the rank mod p from above). For the lower bound the record takes the integer
nullspace basis of the D = 8 system, extends each derivation block-diagonally over the D/8 copies of the octonions, and
checks exactly that the extensions solve the D = 16 and D = 32 systems with rank 14. Both bounds meet at 14. The value
is the one attributed to Schafer, Amer. J. Math. 76 (1954) 435-446 (Zbl 0059.02901); the record checks it in the
cd_core convention and does not rely on the citation.

Jordan identity: H_3(A) is the space of Hermitian 3 x 3 matrices over A with X o Y = XY + YX (twice the Jordan
product, which leaves the identity's truth unchanged). The record checks (X^2 o Y) o X = X^2 o (Y o X) exactly over the
integers on a finite family: X with diagonal (1, 2, 3) and off-diagonal entries e_a, e_b, e_c (a, b, c imaginary units),
Y the same shape with diagonal (0, 0, 0) and units (1, 2, 3) mod D. The identity holds on the whole family at D = 1, 2,
4, 8 and fails at D = 16; the first failing triple is the witness.

Anticommutator: for distinct nonzero i, j the sum of the squared entries of L_i L_j + L_j L_i equals eight times the
aligned-pair count of e_i + e_j (the nullity of its left multiplication), the identity
`Tower.sum_sq_anticommEntry_eq_finrank` of gororoba-math; the record checks it on every pair at D = 8, 16, 32, 64 and
counts the pairs whose anticommutator is nonzero.

Modes: --out PATH writes the record, --check PATH recomputes and compares, --self-test checks the octonion derivations
and, as a smoke check of the Jordan test, that flipping the single structure constant e_1 e_2 at D = 8 (which also
breaks anticommutativity and the involution, so it is no alternativity control) makes the test fail.
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import flint  # noqa: E402

import cd_core  # noqa: E402
import parallel  # noqa: E402

PRIME = 1000003
DER_DIMS = (4, 8, 16, 32)
ANTICOMM_DIMS = (8, 16, 32, 64)
JORDAN_DIMS = (1, 2, 4, 8, 16)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def derivation_dimension(dim: int, prime: int = PRIME) -> int:
    rows = dim * dim * dim
    matrix = flint.nmod_mat(rows, dim * dim, prime)
    row = 0
    for a in range(dim):
        for b in range(dim):
            s = cd_core.cd_sign(dim, a, b)
            ab = a ^ b
            for r in range(dim):
                entries: dict[int, int] = {}
                entries[r * dim + ab] = entries.get(r * dim + ab, 0) + s
                k = r ^ b
                entries[k * dim + a] = entries.get(k * dim + a, 0) - cd_core.cd_sign(dim, k, b)
                k2 = r ^ a
                entries[k2 * dim + b] = entries.get(k2 * dim + b, 0) - cd_core.cd_sign(dim, a, k2)
                for column, value in entries.items():
                    matrix[row, column] = value % prime
                row += 1
    return dim * dim - matrix.rank()


def anticommutator_pair(task: tuple[int, int, int]) -> tuple[int, int]:
    """(sum of squared entries of L_i L_j + L_j L_i, aligned-pair count of e_i + e_j) for one pair."""
    dim, i, j = task
    li, lj = _left(dim, i), _left(dim, j)
    total = 0
    for c in range(dim):
        column = [0] * dim
        for left, right in ((li, lj), (lj, li)):
            k, s1 = right[c]
            r, s2 = left[k]
            column[r] += s1 * s2
        total += sum(v * v for v in column)
    m = i ^ j
    aligned = sum(
        1
        for x in range(dim)
        if x < x ^ m
        and cd_core.cd_sign(dim, i, x) * cd_core.cd_sign(dim, i, x ^ m)
        == cd_core.cd_sign(dim, j, x) * cd_core.cd_sign(dim, j, x ^ m)
    )
    return total, aligned


def _left(dim: int, p: int) -> list[tuple[int, int]]:
    """Left multiplication by e_p as a signed permutation: column c maps to (row, sign)."""
    return [(p ^ c, cd_core.cd_sign(dim, p, c)) for c in range(dim)]


def anticommutator_census(dim: int) -> dict[str, int]:
    tasks = [(dim, i, j) for i in range(1, dim) for j in range(i + 1, dim)]
    results = parallel.ordered_map(anticommutator_pair, tasks)
    return {
        "pairs": len(tasks),
        "identity_violations": sum(total != 8 * aligned for total, aligned in results),
        "noncommuting_pairs": sum(total != 0 for total, _ in results),
    }


def derivation_rows(dim: int) -> list[dict[int, int]]:
    rows: list[dict[int, int]] = []
    for a in range(dim):
        for b in range(dim):
            s = cd_core.cd_sign(dim, a, b)
            for r in range(dim):
                entries: dict[int, int] = {}
                entries[r * dim + (a ^ b)] = entries.get(r * dim + (a ^ b), 0) + s
                k = r ^ b
                entries[k * dim + a] = entries.get(k * dim + a, 0) - cd_core.cd_sign(dim, k, b)
                k2 = r ^ a
                entries[k2 * dim + b] = entries.get(k2 * dim + b, 0) - cd_core.cd_sign(dim, a, k2)
                rows.append(entries)
    return rows


def octonion_derivation_basis() -> list[list[int]]:
    rows = derivation_rows(8)
    matrix = flint.fmpz_mat(len(rows), 64)
    for i, row in enumerate(rows):
        for column, value in row.items():
            matrix[i, column] = value
    kernel, nullity = matrix.nullspace()
    return [[int(kernel[c, j]) for c in range(64)] for j in range(nullity)]


def extension_rank(dim: int) -> int:
    """Rank of the block-diagonal extensions of the octonion derivations, each checked exactly against the D system."""
    rows = derivation_rows(dim)
    extensions = []
    for octonion in octonion_derivation_basis():
        flat = [0] * (dim * dim)
        for block in range(dim // 8):
            for r in range(8):
                for c in range(8):
                    flat[(block * 8 + r) * dim + block * 8 + c] = octonion[r * 8 + c]
        require(all(sum(v * flat[c] for c, v in row.items()) == 0 for row in rows), f"an extension fails at D = {dim}")
        extensions.append(flat)
    return int(flint.fmpz_mat(len(extensions), dim * dim, [x for e in extensions for x in e]).rank())


def mul(dim: int, x: list[int], y: list[int], sign: int = 1) -> list[int]:
    out = [0] * dim
    for a, xa in enumerate(x):
        if xa:
            for b, yb in enumerate(y):
                if yb:
                    s = cd_core.cd_sign(dim, a, b)
                    if sign < 0 and (a, b) == (1, 2):
                        s = -s
                    out[a ^ b] += s * xa * yb
    return out


def conj(x: list[int]) -> list[int]:
    return [x[0]] + [-v for v in x[1:]]


Matrix = list[list[list[int]]]


def hermitian(dim: int, diagonal: tuple[int, int, int], units: tuple[int, int, int]) -> Matrix:
    def unit(k: int) -> list[int]:
        v = [0] * dim
        v[k % dim] = 1
        return v

    h: Matrix = [[[0] * dim for _ in range(3)] for _ in range(3)]
    for i in range(3):
        h[i][i][0] = diagonal[i]
    for (i, j), k in zip(((0, 1), (0, 2), (1, 2)), units, strict=True):
        h[i][j] = unit(k)
        h[j][i] = conj(unit(k))
    return h


def mmul(dim: int, a: Matrix, b: Matrix, sign: int) -> Matrix:
    c: Matrix = [[[0] * dim for _ in range(3)] for _ in range(3)]
    for i in range(3):
        for j in range(3):
            acc = [0] * dim
            for k in range(3):
                acc = [u + v for u, v in zip(acc, mul(dim, a[i][k], b[k][j], sign), strict=True)]
            c[i][j] = acc
    return c


def jordan(dim: int, a: Matrix, b: Matrix, sign: int) -> Matrix:
    ab, ba = mmul(dim, a, b, sign), mmul(dim, b, a, sign)
    return [[[u + v for u, v in zip(ab[i][j], ba[i][j], strict=True)] for j in range(3)] for i in range(3)]


def identity_holds(task: tuple[int, tuple[int, int, int], int]) -> bool:
    dim, units, sign = task
    x = hermitian(dim, (1, 2, 3), units)
    y = hermitian(dim, (0, 0, 0), (1, 2, 3))
    x2 = jordan(dim, x, x, sign)
    return jordan(dim, jordan(dim, x2, y, sign), x, sign) == jordan(dim, x2, jordan(dim, y, x, sign), sign)


def family(dim: int) -> list[tuple[int, int, int]]:
    units = range(1, dim) if dim > 1 else range(1)
    return [(a, b, c) for a, b, c in itertools.product(units, units, units)]


def jordan_census(dim: int, sign: int = 1) -> dict[str, Any]:
    triples = family(dim)
    held = parallel.ordered_map(identity_holds, [(dim, t, sign) for t in triples])
    failing = [t for t, ok in zip(triples, held, strict=True) if not ok]
    return {"family": len(triples), "failures": len(failing), "first_failure": list(failing[0]) if failing else None}


def compute() -> dict[str, Any]:
    return {
        "schema": "cd-derivations-jordan-v1",
        "prime": PRIME,
        "derivation_dimension_mod_p": dict(
            zip(
                (str(d) for d in DER_DIMS),
                parallel.ordered_map(derivation_dimension, list(DER_DIMS), min_items=1),
                strict=True,
            )
        ),
        "derivation_lower_bound_extension_rank": dict(
            zip(("16", "32"), parallel.ordered_map(extension_rank, [16, 32], min_items=1), strict=True)
        ),
        "jordan_identity_H3": {str(d): jordan_census(d) for d in JORDAN_DIMS},
        "anticommutator_census": {str(d): anticommutator_census(d) for d in ANTICOMM_DIMS},
    }


def validate(result: dict[str, Any]) -> None:
    der = result["derivation_dimension_mod_p"]
    require(der == {"4": 3, "8": 14, "16": 14, "32": 14}, f"derivation dimensions {der}")
    low = result["derivation_lower_bound_extension_rank"]
    require(low == {"16": 14, "32": 14}, f"extension ranks {low}")
    jor = result["jordan_identity_H3"]
    require(isinstance(jor, dict), "jordan_identity_H3 is not a mapping")
    for d in ("1", "2", "4", "8"):
        require(jor[d]["failures"] == 0, f"H3 Jordan identity fails at D = {d}")
    require(jor["16"]["failures"] > 0, "H3 Jordan identity holds on the D = 16 family")
    anti = result["anticommutator_census"]
    require(all(anti[d]["identity_violations"] == 0 for d in anti), "sum of squares differs from 8 N on some pair")
    require([anti[d]["noncommuting_pairs"] for d in ("8", "16", "32", "64")] == [0, 42, 294, 1518], f"census {anti}")


def self_test() -> None:
    require(derivation_dimension(8, PRIME) == 14, "octonion derivations")
    flipped = jordan_census(8, sign=-1)
    require(flipped["failures"] > 0, "flipping the sign of e_1 e_2 keeps the H3 Jordan identity")
    require(jordan_census(8)["failures"] == 0, "the unmutated octonion family fails")
    print("self-test: octonion derivations 14; flipping the sign of e_1 e_2 breaks the H3 Jordan identity at D = 8")


def dumps(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=1, sort_keys=True) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    result = compute()
    validate(result)
    if args.out:
        args.out.write_text(dumps(result))
        print(f"wrote {args.out}")
        return 0
    require(args.check.read_text() == dumps(result), f"{args.check} differs from its recomputation")
    print("record matches its recomputation")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
