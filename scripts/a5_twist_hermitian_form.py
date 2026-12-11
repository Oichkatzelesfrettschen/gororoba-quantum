"""Invariant Hermitian forms of the complex-twisted left multiplications of the Cayley-Dickson algebra A_3.

Claim. docs/evidence/a5-twist-invariant-form/predictions-hermitian.md states the prediction, written before this
producer. For a diagonal complex twist Q of the pure subspace, L^Q_u v = (uv + vu)/2 + Q((uv - vu)/2) is the complex
left multiplication of the twisted product on the complexification of A_3 (dimension 8). H(Q) is the space of Hermitian
8 x 8 matrices H with (L^Q_(e_i))^dagger H + H L^Q_(e_i) = 0 for every pure basis unit e_i. The unknowns are the 36
entries of S symmetric and the 28 of A antisymmetric in H = S + i A, 64 real unknowns, and the equations are the real
and imaginary parts of the matrix equation. The record computes dim H(Q) as 64 minus the rank over Q of that integer
system at six twists at k = 3: Q = I and 3 I (dimension 1, containing the identity), Q = i I and (1 + 2 i) I
(dimension 0) and two non-scalar complex diagonal twists (dimension 0). The criterion A5-745 of the real symmetric
case, F(Q) = R I at scalar Q and 0 otherwise, agrees on all six when "scalar" reads as "real scalar". The record states
finite computations on those six cases and proves nothing beyond them.

Arithmetic. Python int and Fraction; python-flint fmpz_mat ranks. No random draw enters. Items map through
parallel.ordered_map in input order.

    "$PYTHON" -B -W error scripts/a5_twist_hermitian_form.py --out PATH
    "$PYTHON" -B -W error scripts/a5_twist_hermitian_form.py --check PATH
    "$PYTHON" -B -W error scripts/a5_twist_hermitian_form.py --self-test
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

from flint import fmpz_mat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "scripts"))

import cd_core  # noqa: E402
import parallel  # noqa: E402

Matrix = list[list[Fraction]]
Complex = tuple[Fraction, Fraction]

N = 8
ONE: Complex = (Fraction(1), Fraction(0))
IMAG: Complex = (Fraction(0), Fraction(1))


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"a5_twist_hermitian_form: {message}")


def gauss(re: int, im: int) -> Complex:
    return (Fraction(re), Fraction(im))


# Name -> (twist entries on the pure coordinates 1 to 7 as Gaussian integers, real scalar flag).
CASES: dict[str, tuple[tuple[Complex, ...], bool]] = {
    "I": ((ONE,) * 7, True),
    "3I": ((gauss(3, 0),) * 7, True),
    "iI": ((IMAG,) * 7, False),
    "(1+2i)I": ((gauss(1, 2),) * 7, False),
    "diag(i,1,1,1,1,1,1)": ((IMAG,) + (ONE,) * 6, False),
    "diag(1+i,2,1-i,1,1,1,1)": ((gauss(1, 1), gauss(2, 0), gauss(1, -1)) + (ONE,) * 4, False),
}


def basis_product(left: int, right: int) -> list[Fraction]:
    a = [Fraction(int(i == left)) for i in range(N)]
    b = [Fraction(int(i == right)) for i in range(N)]
    return [Fraction(x) for x in cd_core.cd_multiply_exact(N, a, b)]


def twisted_left(unit: int, twist: tuple[Complex, ...], *, flip: bool = False) -> tuple[Matrix, Matrix]:
    """Real and imaginary parts (X, Y) of L^Q_(e_unit): column j is (uv + vu)/2 + Q((uv - vu)/2) for v = e_j.

    flip negates one entry of the commutator part, a deliberately wrong operator for the self-test control."""
    x = [[Fraction(0)] * N for _ in range(N)]
    y = [[Fraction(0)] * N for _ in range(N)]
    for j in range(N):
        uv = basis_product(unit, j)
        vu = basis_product(j, unit)
        for i in range(N):
            half_sum = (uv[i] + vu[i]) / 2
            half_diff = (uv[i] - vu[i]) / 2
            if flip and i == 1 and j == 2 and unit == 3:
                half_diff = -half_diff
            if i == 0:
                x[i][j] = half_sum
            else:
                qr, qi = twist[i - 1]
                x[i][j] = half_sum + qr * half_diff
                y[i][j] = qi * half_diff
    return x, y


def matmul(a: Matrix, b: Matrix) -> Matrix:
    return [[sum((a[i][k] * b[k][j] for k in range(N)), Fraction(0)) for j in range(N)] for i in range(N)]


def transpose(a: Matrix) -> Matrix:
    return [list(row) for row in zip(*a, strict=True)]


def zeros() -> Matrix:
    return [[Fraction(0)] * N for _ in range(N)]


def add(a: Matrix, b: Matrix, sign: int = 1) -> Matrix:
    return [[a[i][j] + sign * b[i][j] for j in range(N)] for i in range(N)]


def unknown_basis() -> list[tuple[Matrix, Matrix]]:
    """The 64 real unknowns of H = S + i A as (S, A) pairs: 36 symmetric units, then 28 antisymmetric units."""
    out: list[tuple[Matrix, Matrix]] = []
    for i in range(N):
        for j in range(i, N):
            s = zeros()
            s[i][j] = Fraction(1)
            s[j][i] = Fraction(1)
            out.append((s, zeros()))
    for i in range(N):
        for j in range(i + 1, N):
            a = zeros()
            a[i][j] = Fraction(1)
            a[j][i] = Fraction(-1)
            out.append((zeros(), a))
    return out


def equation_columns(operators: list[tuple[Matrix, Matrix]], s: Matrix, a: Matrix) -> list[Fraction]:
    """Real and imaginary parts of L^dagger (S + iA) + (S + iA) L over every operator, for one unknown, flattened.

    With L = X + iY: real = X^T S + Y^T A + S X - A Y and imaginary = X^T A - Y^T S + S Y + A X."""
    column: list[Fraction] = []
    for x, y in operators:
        xt, yt = transpose(x), transpose(y)
        real = add(add(matmul(xt, s), matmul(yt, a)), add(matmul(s, x), matmul(a, y), -1))
        imag = add(add(matmul(xt, a), matmul(s, y)), add(matmul(a, x), matmul(yt, s), -1))
        for matrix in (real, imag):
            for row in matrix:
                column.extend(row)
    return column


def integer_system(columns: list[list[Fraction]]) -> list[list[int]]:
    scale = 1
    for column in columns:
        for value in column:
            scale = math.lcm(scale, value.denominator)
    rows = len(columns[0])
    return [[int(columns[c][r] * scale) for c in range(len(columns))] for r in range(rows)]


def hermitian_dimension(twist: tuple[Complex, ...], *, flip: bool = False) -> tuple[int, int]:
    """(unknowns, rank) of the integer system of the invariance equations."""
    operators = [twisted_left(u, twist, flip=flip) for u in range(1, N)]
    columns = [equation_columns(operators, s, a) for s, a in unknown_basis()]
    rank = int(fmpz_mat(integer_system(columns)).rank())
    return len(columns), rank


def identity_invariant(twist: tuple[Complex, ...], *, flip: bool = False) -> bool:
    operators = [twisted_left(u, twist, flip=flip) for u in range(1, N)]
    identity = [[Fraction(int(i == j)) for j in range(N)] for i in range(N)]
    return all(value == 0 for value in equation_columns(operators, identity, zeros()))


def case_item(name: str) -> dict[str, Any]:
    twist, real_scalar = CASES[name]
    unknowns, rank = hermitian_dimension(twist)
    return {
        "case": name,
        "real_scalar": real_scalar,
        "unknowns": unknowns,
        "rank": rank,
        "dimension": unknowns - rank,
        "identity_invariant": identity_invariant(twist),
    }


def build_result() -> dict[str, Any]:
    rows = parallel.ordered_map(case_item, list(CASES), min_items=1)
    result: dict[str, Any] = {"schema": "a5-twist-hermitian-form/1", "level": 3, "cases": rows}
    result["verdicts"] = verdicts(result)
    return result


GROUPS = {
    "G1_controls": ("I", "3I"),
    "G2_non_real_scalar": ("iI", "(1+2i)I"),
    "G3_non_scalar": ("diag(i,1,1,1,1,1,1)", "diag(1+i,2,1-i,1,1,1,1)"),
}


def verdicts(result: dict[str, Any]) -> dict[str, bool]:
    """The verdicts of predictions-hermitian.md; each group needs exactly its named cases, so a missing case fails."""
    rows = {r["case"]: r for r in result["cases"]}
    complete = [r["case"] for r in result["cases"]] == list(CASES)

    def group(names: tuple[str, ...], dimension: int, invariant: bool) -> bool:
        return complete and all(
            rows[n]["dimension"] == dimension and rows[n]["identity_invariant"] is invariant for n in names
        )

    return {
        "G1_controls": group(GROUPS["G1_controls"], 1, True),
        "G2_non_real_scalar": group(GROUPS["G2_non_real_scalar"], 0, False),
        "G3_non_scalar": group(GROUPS["G3_non_scalar"], 0, False),
        "G4_counts": complete
        and all(
            r["unknowns"] == 64 and r["rank"] in (63, 64) and r["rank"] + r["dimension"] == r["unknowns"]
            for r in rows.values()
        ),
        "G5_criterion_agreement": complete
        and all((r["dimension"] == 1) == r["real_scalar"] for r in rows.values())
        and all(r["real_scalar"] == CASES[n][1] for n, r in rows.items()),
    }


def serialize(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=1, sort_keys=True) + "\n"


def self_test() -> None:
    twist = CASES["I"][0]
    require(len(unknown_basis()) == 64, "64 unknowns")
    require(hermitian_dimension(twist) == (64, 63), "dimension 1 at Q = I")
    require(identity_invariant(twist), "the identity is invariant at Q = I")
    require(not identity_invariant(CASES["iI"][0]), "the identity is not invariant at Q = i I")
    require(hermitian_dimension(twist, flip=True)[1] == 64, "a corrupted operator keeps a kernel")
    require(not identity_invariant(twist, flip=True), "a corrupted operator keeps the identity invariant")
    good = {
        "cases": [
            {
                "case": name,
                "real_scalar": flag,
                "unknowns": 64,
                "rank": 63 if flag else 64,
                "dimension": 1 if flag else 0,
                "identity_invariant": flag,
            }
            for name, (_, flag) in CASES.items()
        ]
    }
    require(all(verdicts(good).values()), "a passing record")
    require(not any(verdicts({"cases": []}).values()), "an empty record passed")
    for drop in CASES:
        short = {"cases": [r for r in good["cases"] if r["case"] != drop]}
        require(not all(verdicts(short).values()), f"a record without {drop} passed")
    require(not all(verdicts({"cases": [*good["cases"], good["cases"][0]]}).values()), "a repeated case passed")
    for index, key, bad in (
        (0, "dimension", 0),
        (2, "dimension", 1),
        (4, "identity_invariant", True),
        (1, "rank", 62),
        (0, "rank", 64),
        (2, "rank", 63),
    ):
        rows = [dict(r) for r in good["cases"]]
        rows[index][key] = bad
        require(not all(verdicts({"cases": rows}).values()), f"a mutated {key} of case {index} passed")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    self_test()
    if args.self_test:
        print("self-test passed")
        return
    result = build_result()
    require(all(result["verdicts"].values()), f"a verdict failed: {result['verdicts']}")
    if args.out:
        args.out.write_text(serialize(result), encoding="utf-8")
        print(f"wrote {args.out}")
        return
    require(
        args.check.read_text(encoding="utf-8") == serialize(result), f"{args.check} differs from the recomputed record"
    )
    print(f"{args.check} replays")


if __name__ == "__main__":
    main()
