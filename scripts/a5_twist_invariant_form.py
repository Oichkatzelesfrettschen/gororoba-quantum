"""Common invariant forms of the twisted left multiplications of the Cayley-Dickson algebras.

Claim. docs/evidence/a5-twist-invariant-form/predictions.md states F1 to F5, written before this producer. For a
linear map Q of the pure subspace (symmetry not assumed) and the twisted product
x <>_Q y = (xy + yx)/2 + Q((xy - yx)/2), F(Q) is the space of symmetric matrices M with
(L^Q_(e_i))^T M + M L^Q_(e_i) = 0 for every pure basis unit e_i, and G(Q) the same space without the symmetry of M.
F(Q) is R I at every scalar twist and 0 at every non-scalar twist of the test set, at levels k = 2 to 5 (F1, F2).
The variance ratio R(s) = 60 (1 - s)^2 / (2 + 30 s)^2 of B_t, s = t^2, takes the value 15/289 at s = 1/2 and s = 9
and satisfies R(s) = R((1 + 7 s) / (15 s - 7)) for s > 7/15 (F3). The kernel mutant of A5-729 gives dim F >= 2 at
Q = I (F4). The kernel of A_u on the pure space has dimension 1 + nullity(L_u), which exceeds 1 at a zero divisor (F5).
G(Q) equals F(Q) on that test set except at the associative members k = 2, t = 1 and t = -1, where it has dimension 4.
At k = 2 the reciprocal twists Q = mu b b^T + (1/mu) (I - b b^T), mu outside {0, 1, -1}, have dim F = 0 and a
nonzero G (dim G = 1 on the three members computed); at k = 3 to 5 the twist diag(mu, 1/mu, ..., 1/mu) has
dim G = 0 (section g_reciprocal).

Arithmetic. Python int and Fraction; python-flint fmpz_mat ranks of integer linear systems (each operator is scaled
by the common denominator of its entries, which leaves the homogeneous system's solution space unchanged). No random
draw enters. Items map through parallel.ordered_map in input order.

    "$PYTHON" -B -W error scripts/a5_twist_invariant_form.py --out PATH
    "$PYTHON" -B -W error scripts/a5_twist_invariant_form.py --check PATH
    "$PYTHON" -B -W error scripts/a5_twist_invariant_form.py --self-test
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

import a5_twist_invariants as ti  # noqa: E402
import a5_twist_moments as tm  # noqa: E402

import cd_core  # noqa: E402
import parallel  # noqa: E402

Matrix = list[list[Fraction]]

LEVELS = (2, 3, 4, 5)
SCALARS = ("0", "1/2", "1", "2", "-3")
GENERIC_TWISTS = ("tridiagonal", "two_value_half", "indefinite_half", "shear", "rotation")
LEVEL5_TWISTS = ("q1", "q2", "q3", "q4", "qind")
NON_SYMMETRIC = ("shear", "rotation")
RATIO_COLLISION = Fraction(15, 289)
PARTNER_POINTS = tuple(Fraction(x) for x in ("1/2", "9", "8/15", "2", "4", "1"))
ZERO_DIVISOR = (1, 10)
OPPOSITE = "scalar:-1"
# dim G at the associative members of the scalar family (the quaternions and their opposite algebra), where G is the
# commutant of the left multiplications: the four right multiplications.
ASSOCIATIVE_GENERAL = {(2, "scalar:1"): 4, (2, OPPOSITE): 4}
RECORDED_MUTANT = (2, 2, 2, 2)
# (level, twist) with the recorded (dim F, dim G). At k = 2 a reciprocal twist carries the skew form
# [[0, b^T], [-b, mu A_b]]; three_value is the diagonal twist diag(2, 1/2, 1/3), outside that family.
RECIPROCAL = (
    ((2, "reciprocal:2"), (0, 1)),
    ((2, "reciprocal:-3"), (0, 1)),
    ((2, "reciprocal_rotated"), (0, 1)),
    ((2, "three_value"), (0, 0)),
    ((3, "reciprocal:2"), (0, 0)),
    ((4, "reciprocal:2"), (0, 0)),
    ((5, "reciprocal:2"), (0, 0)),
)
KERNELS = ((2, (1,), 1), (3, (1,), 1), (4, (1,), 1), (5, (1,), 1), (4, ZERO_DIVISOR, 5), (5, ZERO_DIVISOR, 9))


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"a5_twist_invariant_form: {message}")


def twist(name: str, n: int) -> Matrix:
    """The twist of that name on the n - 1 pure units; shear and rotation are not symmetric."""
    if name in LEVEL5_TWISTS:
        require(n == 32, f"{name} is a level-5 twist")
        return tm.twist_matrix(name)
    if name.startswith("reciprocal:"):
        mu = Fraction(name.split(":", 1)[1])
        q = ti.twist(f"scalar:{1 / mu}", n)
        q[0][0] = mu
        return q
    if name in ("reciprocal_rotated", "three_value"):
        require(n == 4, f"{name} is a level-2 twist")
        if name == "three_value":
            return [
                [Fraction(2) if r == c == 0 else Fraction(1, r + 1) if r == c else Fraction(0) for c in range(3)]
                for r in range(3)
            ]
        axis = (Fraction(1, 3), Fraction(2, 3), Fraction(2, 3))
        return [
            [2 * axis[r] * axis[c] + Fraction(1, 2) * ((r == c) - axis[r] * axis[c]) for c in range(3)]
            for r in range(3)
        ]
    if name in NON_SYMMETRIC:
        q = ti.twist("scalar:1", n)
        if name == "shear":
            q[1][2] = Fraction(1)
        else:
            q[1][1] = q[2][2] = Fraction(0)
            q[1][2], q[2][1] = Fraction(-1), Fraction(1)
        return q
    return ti.twist(name, n)


def left_operator(n: int, i: int, q: Matrix, *, mutant: bool = False, transpose_twist: bool = False) -> Matrix:
    """L^Q_(e_i) on e_0..e_(n-1): column j is e_i <>_Q e_j. The two flags build the controls of the self-test."""
    out = [[Fraction(0)] * n for _ in range(n)]
    for j in range(n):
        target = i ^ j
        s_ij, s_ji = tm.sign(n, i, j, mutant), tm.sign(n, j, i, mutant)
        sym, anti = Fraction(s_ij + s_ji, 2), Fraction(s_ij - s_ji, 2)
        if target == 0:
            out[0][j] += sym + anti
            continue
        out[target][j] += sym
        if anti:
            for r in range(n - 1):
                entry = q[target - 1][r] if transpose_twist else q[r][target - 1]
                out[r + 1][j] += anti * entry
    return out


def integer_scaled(matrix: Matrix) -> list[list[int]]:
    scale = math.lcm(*(x.denominator for row in matrix for x in row))
    return [[int(x * scale) for x in row] for row in matrix]


def form_dimension(operators: list[Matrix], *, symmetric: bool) -> int:
    """Dimension of the space of M with L^T M + M L = 0 for every operator L (M symmetric when asked)."""
    n = len(operators[0])
    if symmetric:
        index = {(r, c): k for k, (r, c) in enumerate((r, c) for r in range(n) for c in range(r, n))}
    else:
        index = {(r, c): r * n + c for r in range(n) for c in range(n)}

    def unknown(r: int, c: int) -> int:
        return index[(min(r, c), max(r, c))] if symmetric else index[(r, c)]

    rows: list[dict[int, int]] = []
    for operator in operators:
        scaled = integer_scaled(operator)
        columns = [[(k, scaled[k][c]) for k in range(n) if scaled[k][c]] for c in range(n)]
        for r in range(n):
            # With M symmetric the residual L^T M + M L is symmetric, so the entries r <= c carry the system.
            for c in range(r if symmetric else 0, n):
                row: dict[int, int] = {}
                for k, value in columns[r]:
                    row[unknown(k, c)] = row.get(unknown(k, c), 0) + value
                for k, value in columns[c]:
                    row[unknown(r, k)] = row.get(unknown(r, k), 0) + value
                rows.append(row)
    system = fmpz_mat(len(rows), len(index))
    for r, row in enumerate(rows):
        for c, value in row.items():
            if value:
                system[r, c] = value
    return len(index) - int(system.rank())


def is_skew(matrix: Matrix) -> bool:
    n = len(matrix)
    return all(matrix[r][c] == -matrix[c][r] for r in range(n) for c in range(n))


def form_item(job: tuple[int, str, bool]) -> dict[str, Any]:
    k, name, mutant = job
    n = 2**k
    q = twist(name, n)
    operators = [left_operator(n, i, q, mutant=mutant) for i in range(1, n)]
    return {
        "level": k,
        "twist": name,
        "mutant": mutant,
        "dim_symmetric": form_dimension(operators, symmetric=True),
        "dim_general": form_dimension(operators, symmetric=False),
        "identity_is_invariant": all(is_skew(operator) for operator in operators),
    }


def ratio(s: Fraction) -> Fraction:
    return 60 * (1 - s) ** 2 / (2 + 30 * s) ** 2


def partner(s: Fraction) -> Fraction:
    return (1 + 7 * s) / (15 * s - 7)


def operator_ratio(n: int, t: Fraction) -> Fraction:
    """Squared coefficient of variation of the eigenvalues of G = L^T L for L = L^(t I)_(e_1), from Tr G and Tr G^2."""
    operator = left_operator(n, 1, ti.twist(f"scalar:{t}", n))
    gram = [[sum((operator[k][r] * operator[k][c] for k in range(n)), Fraction(0)) for c in range(n)] for r in range(n)]
    first = sum((gram[r][r] for r in range(n)), Fraction(0))
    second = sum((gram[r][c] * gram[c][r] for r in range(n) for c in range(n)), Fraction(0))
    return n * second / first**2 - 1


def ratio_item() -> dict[str, Any]:
    return {
        "operator_ratio_t3_level5": str(operator_ratio(32, Fraction(3))),
        "closed_form": [{"s": str(s), "ratio": str(ratio(s))} for s in PARTNER_POINTS],
        "partners": [
            {"s": str(s), "partner": str(partner(s)), "ratio_of_partner": str(ratio(partner(s)))}
            for s in PARTNER_POINTS
        ],
    }


def integer_rank(matrix: list[list[int]]) -> int:
    return int(fmpz_mat(matrix).rank())


def kernel_item(job: tuple[int, tuple[int, ...], int]) -> dict[str, Any]:
    """Nullities of A_u on the pure space and of L_u on the algebra for u the sum of the listed basis units."""
    k, support, _ = job
    n = 2**k
    cross = [[0] * (n - 1) for _ in range(n - 1)]
    left = [[0] * n for _ in range(n)]
    for i in support:
        for j in range(n):
            left[i ^ j][j] += cd_core.cd_sign(n, i, j)
            if j not in (0, i):
                cross[(i ^ j) - 1][j - 1] += cd_core.cd_sign(n, i, j)
    return {
        "level": k,
        "support": list(support),
        "pure_cross_nullity": n - 1 - integer_rank(cross),
        "left_nullity": n - integer_rank(left),
    }


def build_result() -> dict[str, Any]:
    scalar_jobs = [(k, f"scalar:{t}", False) for k in LEVELS for t in SCALARS]
    twist_jobs = [(k, name, False) for k in LEVELS for name in GENERIC_TWISTS] + [
        (5, name, False) for name in LEVEL5_TWISTS
    ]
    mutant_jobs = [(k, "scalar:1", True) for k in LEVELS]
    opposite_jobs = [(k, OPPOSITE, False) for k in LEVELS]
    reciprocal_jobs = [(k, name, False) for (k, name), _ in RECIPROCAL]
    jobs = scalar_jobs + twist_jobs + mutant_jobs + opposite_jobs + reciprocal_jobs
    forms = parallel.ordered_map(form_item, jobs, min_items=2)
    mutant_end = len(scalar_jobs) + len(twist_jobs) + len(mutant_jobs)
    return {
        "f1_scalar": forms[: len(scalar_jobs)],
        "f2_twists": forms[len(scalar_jobs) : len(scalar_jobs) + len(twist_jobs)],
        "f3_ratio": ratio_item(),
        "f4_mutant": forms[len(scalar_jobs) + len(twist_jobs) : mutant_end],
        "g_opposite": forms[mutant_end : mutant_end + len(opposite_jobs)],
        "g_reciprocal": forms[mutant_end + len(opposite_jobs) :],
        "f5_kernels": parallel.ordered_map(kernel_item, list(KERNELS), min_items=2),
    }


def validate(result: dict[str, Any]) -> None:
    expected_scalars = [(k, f"scalar:{t}") for k in LEVELS for t in SCALARS]
    require([(r["level"], r["twist"]) for r in result["f1_scalar"]] == expected_scalars, "F1: job set")
    for row in result["f1_scalar"]:
        where = f"{row['twist']} at level {row['level']}"
        require(row["dim_symmetric"] == 1 and not row["mutant"], f"F1: dim F of {where}")
        require(row["identity_is_invariant"], f"F1: the identity at {where}")
    expected_twists = [(k, name) for k in LEVELS for name in GENERIC_TWISTS] + [(5, name) for name in LEVEL5_TWISTS]
    require([(r["level"], r["twist"]) for r in result["f2_twists"]] == expected_twists, "F2: job set")
    for row in result["f2_twists"]:
        where = f"{row['twist']} at level {row['level']}"
        require(row["dim_symmetric"] == 0 and not row["mutant"], f"F2: dim F of {where}")
        require(not row["identity_is_invariant"], f"F2: the identity is invariant at {where}")
    require([(r["level"], r["twist"]) for r in result["g_opposite"]] == [(k, OPPOSITE) for k in LEVELS], "G: job set")
    for row in result["f1_scalar"] + result["f2_twists"] + result["g_opposite"]:
        where = f"{row['twist']} at level {row['level']}"
        expected = ASSOCIATIVE_GENERAL.get((row["level"], row["twist"]), row["dim_symmetric"])
        require(row["dim_general"] == expected, f"G: dim G of {where}")
    for row in result["g_opposite"]:
        require(row["dim_symmetric"] == 1 and row["identity_is_invariant"], f"G: dim F at level {row['level']}")
    require(len(result["g_reciprocal"]) == len(RECIPROCAL), "reciprocal: job set")
    for row, ((k, name), (dim_f, dim_g)) in zip(result["g_reciprocal"], RECIPROCAL, strict=True):
        require((row["level"], row["twist"]) == (k, name) and not row["mutant"], f"reciprocal: job {name} at level {k}")
        require(row["dim_symmetric"] == dim_f, f"reciprocal: dim F of {name} at level {k}")
        require(row["dim_general"] == dim_g, f"reciprocal: dim G of {name} at level {k}")
    ratios = result["f3_ratio"]
    require(Fraction(ratios["operator_ratio_t3_level5"]) == RATIO_COLLISION, "F3: operator ratio at t = 3")
    closed = {row["s"]: Fraction(row["ratio"]) for row in ratios["closed_form"]}
    require(list(closed) == [str(s) for s in PARTNER_POINTS], "F3: point set")
    require(closed["1/2"] == closed["9"] == RATIO_COLLISION, "F3: collision at s = 1/2 and s = 9")
    for row in ratios["partners"]:
        s, other = Fraction(row["s"]), Fraction(row["partner"])
        require(s > Fraction(7, 15), f"F3: {s} lies outside the domain of the involution")
        require(other == partner(s) and partner(other) == s, f"F3: partner of {s}")
        require(Fraction(row["ratio_of_partner"]) == closed[row["s"]], f"F3: ratio of the partner of {s}")
        require((other == s) == (s == 1), f"F3: fixed point at {s}")
    require([r["level"] for r in result["f4_mutant"]] == list(LEVELS), "F4: level set")
    for row in result["f4_mutant"]:
        require(row["mutant"] and row["dim_symmetric"] >= 2, f"F4: mutant dim F at level {row['level']}")
    require(tuple(r["dim_symmetric"] for r in result["f4_mutant"]) == RECORDED_MUTANT, "recorded mutant dim F")
    require(len(result["f5_kernels"]) == len(KERNELS), "F5: job set")
    for row, (k, support, expected) in zip(result["f5_kernels"], KERNELS, strict=True):
        where = f"{support} at level {k}"
        require((row["level"], tuple(row["support"])) == (k, support), f"F5: job {where}")
        require(row["pure_cross_nullity"] == expected, f"F5: kernel of A_u at {where}")
        require(row["pure_cross_nullity"] == 1 + row["left_nullity"], f"F5: 1 + nullity at {where}")


def serialize(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=1, sort_keys=True) + "\n"


def self_test() -> None:
    controls = 0

    def control(holds: bool, fails: bool, label: str) -> None:
        nonlocal controls
        require(holds, f"self-test: {label} fails on the record input")
        require(not fails, f"self-test: {label} passes on its mutant")
        controls += 1

    control(
        form_item((3, "scalar:2", False))["dim_symmetric"] == 1,
        form_item((3, "two_value_half", False))["dim_symmetric"] == 1,
        "dim F = 1 at 2 I against the two-value twist",
    )
    control(
        form_item((3, "scalar:1", False))["dim_symmetric"] == 1,
        form_item((3, "scalar:1", True))["dim_symmetric"] == 1,
        "dim F = 1 at I against the kernel mutant",
    )
    n = 8
    tridiagonal = twist("tridiagonal", n)
    reference = ti.left_operator(n, 2, tridiagonal)
    ours = left_operator(n, 2, tridiagonal)
    wrong = left_operator(n, 2, tridiagonal, mutant=True)

    def agrees(candidate: Matrix) -> bool:
        return all(
            Fraction(int(reference[r, c].p), int(reference[r, c].q)) == candidate[r][c]
            for r in range(n)
            for c in range(n)
        )

    control(agrees(ours), agrees(wrong), "agreement with the left operator of the twist-invariant record")
    shear = twist("shear", 32)
    columns = [tm.twisted_product(shear, tm.unit(2), tm.unit(j)) for j in range(32)]

    def matches_product(candidate: Matrix) -> bool:
        return all(candidate[r][j] == columns[j][r] for r in range(32) for j in range(32))

    control(
        matches_product(left_operator(32, 2, shear)),
        matches_product(left_operator(32, 2, shear, transpose_twist=True)),
        "the non-symmetric twist acts as Q, not Q^T, in the product built from cd_core",
    )
    control(
        ratio(Fraction(9)) == RATIO_COLLISION,
        ratio(Fraction(4)) == RATIO_COLLISION,
        "ratio 15/289 at s = 9 against s = 4",
    )
    control(
        kernel_item((4, (1,), 1))["pure_cross_nullity"] == 1,
        kernel_item((4, ZERO_DIVISOR, 5))["pure_cross_nullity"] == 1,
        "kernel of A_u is a line at a basis unit against the zero divisor e_1 + e_10",
    )
    result = build_result()
    validate(result)
    control(
        form_item((2, "scalar:1", False))["dim_general"] == 4,
        form_item((2, "scalar:2", False))["dim_general"] == 4,
        "dim G = 4 at the quaternions against the non-associative 2 I",
    )
    control(
        form_item((2, "reciprocal:2", False))["dim_general"] == 1,
        form_item((2, "three_value", False))["dim_general"] == 1,
        "dim G = 1 at a reciprocal twist of the quaternions against diag(2, 1/2, 1/3)",
    )
    tampers = (
        ("g_reciprocal", 0, "dim_general", 0),
        ("f1_scalar", 0, "dim_symmetric", 0),
        ("f2_twists", 0, "dim_symmetric", 1),
        ("g_opposite", 0, "dim_general", 1),
    )
    for section, index, key, value in tampers:
        tampered = json.loads(serialize(result))
        tampered[section][index][key] = value
        try:
            validate(tampered)
        except SystemExit:
            controls += 1
        else:
            require(False, f"self-test: validate accepts a tampered {section}")
    print(f"a5_twist_invariant_form self-test: {controls} controls passed")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    result = build_result()
    validate(result)
    text = serialize(result)
    if args.out:
        args.out.write_text(text)
        print(f"wrote {args.out}")
    else:
        require(args.check.read_text() == text, f"{args.check} differs from the recomputed record")
        print(f"{args.check} matches")


if __name__ == "__main__":
    main()
