"""Phi at every Cayley-Dickson level and the single-pair invariant J of the definite twists (MATH-306).

Claim. docs/evidence/a5-twist-invariants/predictions.md states R1 to R3 and J1 to J6, written before the first run.
Lead 1: the map Phi of A5-729 (a symmetric H on the m = n - 1 pure units to the coefficients of u -> Tr(H A_u A_u^T))
splits into the block J - I on the diagonal pairs and a block X on the off-diagonal pairs that is the identity modulo 2,
so it has full rank at every level k >= 2; the record checks the three structural facts and the rank at k = 1 to 6.
Lead 2: for the twisted product x <>_Q y = (xy + yx)/2 + Q((xy - yx)/2) with symmetric Q,
S(u) = Tr(L_u^T L_u) + Tr(L_u^2) and V(u) = (Tr((L_u^T L_u)^2) - 2)/(n - 2) - ((Tr(L_u^T L_u) - 2)/(n - 2))^2,
J = S(e_1) + S(e_2) + V(e_1)^2 + V(e_2)^2 vanishes at every B_t = (t I) and is positive on every non-scalar definite
twist of a test set at k = 2 to 6, with the identities the proof uses (A_u^2 = -P on u^perp, S = ||[Q, A_u]||^2 / 2).

Arithmetic. Python int and Fraction; python-flint fmpz_mat for ranks and determinants and fmpq_mat for the operators.
J at B_t is a polynomial in t of degree at most 8 (L_u is affine in t), so its vanishing at the ten points of T_POINTS
proves it identically zero. No random draw enters. Items map through parallel.ordered_map in input order.

    "$PYTHON" -B -W error scripts/a5_twist_invariants.py --out PATH
    "$PYTHON" -B -W error scripts/a5_twist_invariants.py --check PATH
    "$PYTHON" -B -W error scripts/a5_twist_invariants.py --self-test
"""

from __future__ import annotations

import argparse
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

from flint import fmpq, fmpq_mat, fmpz_mat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "scripts"))

import a5_twist_moments as tm  # noqa: E402

import cd_core  # noqa: E402
import parallel  # noqa: E402

LEVELS = (1, 2, 3, 4, 5, 6)
TWIST_LEVELS = (2, 3, 4, 5, 6)
T_POINTS = tuple(Fraction(x) for x in ("-3", "-2", "-1", "-1/2", "0", "1/3", "1/2", "1", "2", "3"))
LEVEL5_TWISTS = ("q1", "q2", "q3", "q4")
"""The twists of A5-729 and A5-730 (a5_twist_moments.twist_matrix), defined at level 5 only."""
GENERIC_TWISTS = ("scalar:2", "scalar:1/2", "indefinite_half", "two_value_half", "tridiagonal")
"""At every level: two scalars, diag(+1 below n/2, -1 above), diag(1 below n/2, 2 above), and 3 I + T with T the
path adjacency matrix (ones on the two off-diagonals, zeros on the diagonal; eigenvalues in [1, 5], definite and
non-diagonal)."""
MUTANT_RANKS = (0, 9, 64, 303, 1294)
"""Recorded outcome (not predicted): the kernel-mutant ranks of Phi at k = 2 to 6."""
Q4_J = "10002019241/1000000000000"
"""Recorded outcome: J of the small twist Q4 = diag(11/10) on e_2 at k = 5."""
BLOCK_TWISTS = ("two_value_half", "scalar:2")
"""Commuting twists of the J6 block check (two_value_half for k >= 3); scalar:2 puts 4, not 1, on the complement."""
NON_SCALAR_DEFINITE = ("two_value_half", "tridiagonal", *LEVEL5_TWISTS)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"a5_twist_invariants: {message}")


# Lead 1.


def phi_structure(job: tuple[int, bool]) -> dict[str, Any]:
    """Block form, parity and rank of Phi at dimension n = 2^k (mutant: the kernel mutant of A5-729)."""
    k, mutant = job
    n = 2**k
    m = n - 1
    index = tm.pairs(m)
    rows = [tm.phi_row((n, c, d, mutant)) for c, d in index]
    diagonal = [r for r, (a, b) in enumerate(index) if a == b]
    position = {r: i for i, r in enumerate(diagonal)}
    cross = 0
    block_jmi = True
    parity_identity = True
    for r, row in enumerate(rows):
        c, d = index[r]
        entries = dict(row)
        if c == d:
            cross += sum(1 for col in entries if col not in position)
            for col in diagonal:
                expected = 0 if position[col] == position[r] else 1
                block_jmi &= entries.get(col, 0) == expected
        else:
            cross += sum(1 for col in entries if col in position)
            for col, value in entries.items():
                if col == r:
                    parity_identity &= value % 2 == 1
                elif col not in position:
                    parity_identity &= value % 2 == 0
            parity_identity &= r in entries
    dense = [[0] * len(index) for _ in index]
    for r, row in enumerate(rows):
        for col, value in row:
            dense[r][col] = value
    jmi = fmpz_mat([[dense[r][s] for s in diagonal] for r in diagonal])
    return {
        "level": k,
        "mutant": mutant,
        "symmetric_dimension": len(index),
        "cross_entries": cross,
        "diagonal_block_is_j_minus_i": block_jmi,
        "off_diagonal_block_identity_mod_2": parity_identity,
        "det_j_minus_i": int(jmi.det()),
        "rank": int(fmpz_mat(dense).rank()),
    }


# Lead 2.


def twist(name: str, n: int) -> list[list[Fraction]]:
    m = n - 1
    if name in LEVEL5_TWISTS:
        require(n == 32, f"{name} is a level-5 twist")
        return tm.twist_matrix(name)
    q = [[Fraction(int(r == c)) for c in range(m)] for r in range(m)]
    if name.startswith("scalar:"):
        value = Fraction(name.split(":")[1])
        return [[value * x for x in row] for row in q]
    if name in ("indefinite_half", "two_value_half"):
        high = Fraction(-1) if name == "indefinite_half" else Fraction(2)
        for r in range(m):
            q[r][r] = Fraction(1) if r + 1 < n // 2 else high
        return q
    if name == "tridiagonal":
        for r in range(m):
            q[r][r] = Fraction(3)
            if r + 1 < m:
                q[r][r + 1] = q[r + 1][r] = Fraction(1)
        return q
    raise SystemExit(f"a5_twist_invariants: unknown twist {name}")


def to_fmpq(matrix: list[list[Fraction]]) -> fmpq_mat:
    return fmpq_mat([[fmpq(x.numerator, x.denominator) for x in row] for row in matrix])


def left_operator(n: int, i: int, q: list[list[Fraction]]) -> fmpq_mat:
    """L^Q_(e_i) on the basis e_0..e_(n-1): column j is e_i <>_Q e_j."""
    out = [[Fraction(0)] * n for _ in range(n)]
    for j in range(n):
        target = i ^ j
        s_ij, s_ji = cd_core.cd_sign(n, i, j), cd_core.cd_sign(n, j, i)
        sym, anti = Fraction(s_ij + s_ji, 2), Fraction(s_ij - s_ji, 2)
        if target == 0:
            out[0][j] += sym + anti
            continue
        out[target][j] += sym
        if anti:
            for r in range(n - 1):
                out[r + 1][j] += anti * q[r][target - 1]
    return to_fmpq(out)


def pure_cross(n: int, i: int) -> fmpq_mat:
    """A_(e_i): the pure part of e_i v on the pure units."""
    m = n - 1
    out = [[Fraction(0)] * m for _ in range(m)]
    for j in range(1, n):
        if j != i:
            out[(i ^ j) - 1][j - 1] = Fraction(cd_core.cd_sign(n, i, j))
    return to_fmpq(out)


def trace(a: fmpq_mat) -> Fraction:
    value = sum((a[r, r] for r in range(a.nrows())), fmpq(0))
    return Fraction(int(value.p), int(value.q))


def frobenius_squared(a: fmpq_mat) -> Fraction:
    return trace(a.transpose() * a)


def unit_invariants(n: int, i: int, q: list[list[Fraction]]) -> tuple[Fraction, Fraction, Fraction]:
    """S(e_i), V(e_i) and ||[Q, A_(e_i)]||^2 / 2."""
    lu = left_operator(n, i, q)
    gram = lu.transpose() * lu
    second = trace(gram)
    s = second + trace(lu * lu)
    fourth = trace(gram * gram)
    v = (fourth - 2) / (n - 2) - ((second - 2) / (n - 2)) ** 2
    qm, a = to_fmpq(q), pure_cross(n, i)
    commutator = qm * a - a * qm
    return s, v, frobenius_squared(commutator) / 2


def invariant(n: int, q: list[list[Fraction]]) -> dict[str, Any]:
    s1, v1, c1 = unit_invariants(n, 1, q)
    s2, v2, c2 = unit_invariants(n, 2, q)
    return {
        "J": str(s1 + s2 + v1 * v1 + v2 * v2),
        "J_S": str(s1 + s2),
        "S_is_half_commutator_norm": s1 == c1 and s2 == c2,
    }


def twist_item(job: tuple[int, str]) -> dict[str, Any]:
    k, name = job
    n = 2**k
    return {"level": k, "twist": name, **invariant(n, twist(name, n))}


def scalar_item(job: tuple[int, str]) -> dict[str, Any]:
    """J at B_t: Q = t I."""
    k, t_text = job
    n = 2**k
    t = Fraction(t_text)
    q = [[t * int(r == c) for c in range(n - 1)] for r in range(n - 1)]
    return {"level": k, "t": t_text, **invariant(n, q)}


def alternativity_item(k: int) -> dict[str, Any]:
    """J1: A_(e_i)^2 = -P on the complement of e_i in the pure space, for every pure unit."""
    n = 2**k
    m = n - 1
    failures = 0
    for i in range(1, n):
        a = pure_cross(n, i)
        square = a * a
        for r in range(m):
            for c in range(m):
                expected = -1 if (r == c and r != i - 1) else 0
                failures += square[r, c] != expected
    return {"level": k, "units": m, "failures": int(failures)}


def commuting_block_item(job: tuple[int, str]) -> dict[str, Any]:
    """J6: at a twist that commutes with A_(e_1) and A_(e_2), L^T L = I on span(1, u) and Q^2 on the complement."""
    k, name = job
    n = 2**k
    q = twist(name, n)
    out: dict[str, Any] = {"twist": name}
    for i in (1, 2):
        gram = left_operator(n, i, q).transpose() * left_operator(n, i, q)
        holds = True
        for r in range(n):
            for c in range(n):
                if r in (0, i) or c in (0, i):
                    expected = Fraction(int(r == c))
                else:
                    expected = q[r - 1][c - 1] ** 2 if r == c else Fraction(0)
                holds &= Fraction(int(gram[r, c].p), int(gram[r, c].q)) == expected
        out[f"e{i}"] = holds
    return {"level": k, **out}


def build_result() -> dict[str, Any]:
    phi_jobs = [(k, False) for k in LEVELS] + [(k, True) for k in TWIST_LEVELS]
    structures = parallel.ordered_map(phi_structure, phi_jobs, min_items=2)
    phi, mutants = structures[: len(LEVELS)], structures[len(LEVELS) :]
    twist_jobs = [(k, name) for k in TWIST_LEVELS for name in GENERIC_TWISTS] + [(5, name) for name in LEVEL5_TWISTS]
    scalar_jobs = [(k, str(t)) for k in TWIST_LEVELS for t in T_POINTS]
    twists = parallel.ordered_map(twist_item, twist_jobs, min_items=2)
    scalars = parallel.ordered_map(scalar_item, scalar_jobs, min_items=2)
    return {
        "r_phi": phi,
        "r_phi_mutant": mutants,
        "j1_alternativity": parallel.ordered_map(alternativity_item, list(TWIST_LEVELS), min_items=2),
        "j3_scalar": scalars,
        "j4_twists": twists,
        "j6_commuting_block": parallel.ordered_map(
            commuting_block_item, [(k, name) for k in TWIST_LEVELS for name in BLOCK_TWISTS], min_items=2
        ),
    }


def validate(result: dict[str, Any]) -> None:
    for row in result["r_phi"]:
        k, m = row["level"], 2 ** row["level"] - 1
        require(row["symmetric_dimension"] == m * (m + 1) // 2, f"R1: dimension at level {k}")
        require(row["cross_entries"] == 0, f"R1: cross entries at level {k}")
        require(row["diagonal_block_is_j_minus_i"], f"R1: diagonal block at level {k}")
        require(row["off_diagonal_block_identity_mod_2"], f"R1: parity at level {k}")
        require(row["det_j_minus_i"] == (-1) ** (m - 1) * (m - 1), f"R2: det(J - I) at level {k}")
        full = row["symmetric_dimension"] if k >= 2 else 0
        require(row["rank"] == full, f"R2: rank {row['rank']} at level {k}")
    require([r["level"] for r in result["r_phi"]] == list(LEVELS), "R: level set")
    require([r["level"] for r in result["r_phi_mutant"]] == list(TWIST_LEVELS), "R3: level set")
    require(tuple(r["rank"] for r in result["r_phi_mutant"]) == MUTANT_RANKS, "R3: recorded mutant ranks")
    for row in result["r_phi_mutant"]:
        k = row["level"]
        require(not row["off_diagonal_block_identity_mod_2"], f"R3: mutant parity holds at level {k}")
        require(row["rank"] < row["symmetric_dimension"], f"R3: mutant rank full at level {k}")
    require([r["level"] for r in result["j1_alternativity"]] == list(TWIST_LEVELS), "J1: level set")
    for row in result["j1_alternativity"]:
        require(row["failures"] == 0 and row["units"] == 2 ** row["level"] - 1, f"J1 at level {row['level']}")
    for row in result["j3_scalar"]:
        require(row["J"] == "0" and row["S_is_half_commutator_norm"], f"J3: B_{row['t']} at level {row['level']}")
    expected_points = [(k, str(t)) for k in TWIST_LEVELS for t in T_POINTS]
    require([(r["level"], r["t"]) for r in result["j3_scalar"]] == expected_points, "J3: point set")
    for row in result["j4_twists"]:
        where = f"{row['twist']} at level {row['level']}"
        require(row["S_is_half_commutator_norm"], f"J2: {where}")
        # Recorded deviation from J5: at level 2 the top index bit is the bit e_2 flips, so the half twists do not
        # commute with A_(e_2); there J = 0 forces Q scalar without definiteness, and the indefinite control is
        # positive.
        positive = row["twist"] in NON_SCALAR_DEFINITE or (row["twist"] == "indefinite_half" and row["level"] == 2)
        require((Fraction(row["J"]) > 0) == positive, f"J4/J5: J of {where}")
        require(Fraction(row["J"]) >= 0, f"J: negative at {where}")
        if row["twist"] == "two_value_half":
            require((row["J_S"] == "0") == (row["level"] >= 3), f"J5: the V-free mutant at {where}")
    expected_twists = [(k, name) for k in TWIST_LEVELS for name in GENERIC_TWISTS] + [(5, n) for n in LEVEL5_TWISTS]
    require([(r["level"], r["twist"]) for r in result["j4_twists"]] == expected_twists, "J4: twist set")
    q4 = [r["J"] for r in result["j4_twists"] if r["twist"] == "q4"]
    require(q4 == [Q4_J], f"J4: recorded J of q4 {q4}")
    expected_blocks = [(k, name) for k in TWIST_LEVELS for name in BLOCK_TWISTS]
    require([(r["level"], r["twist"]) for r in result["j6_commuting_block"]] == expected_blocks, "J6: job set")
    for row in result["j6_commuting_block"]:
        # At level 2 the two-value twist commutes with A_(e_1) only (the deviation above).
        both = row["twist"] == "scalar:2" or row["level"] >= 3
        require(row["e1"] and row["e2"] == both, f"J6: block form of {row['twist']} at level {row['level']}")


def serialize(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=1, sort_keys=True) + "\n"


def self_test() -> None:
    controls = 0

    def control(holds: bool, fails: bool, label: str) -> None:
        nonlocal controls
        require(holds, f"self-test: {label} fails on the record input")
        require(not fails, f"self-test: {label} passes on its mutant")
        controls += 1

    good, bad = phi_structure((3, False)), phi_structure((3, True))
    control(good["off_diagonal_block_identity_mod_2"], bad["off_diagonal_block_identity_mod_2"], "parity at level 3")
    control(good["rank"] == 28, bad["rank"] == 28, "rank 28 at level 3 against the kernel mutant")
    n = 8
    control(
        invariant(n, twist("scalar:2", n))["J"] == "0",
        invariant(n, twist("two_value_half", n))["J"] == "0",
        "J zero at 2 I against the two-value twist",
    )
    control(
        invariant(n, twist("two_value_half", n))["J_S"] == "0",
        invariant(n, twist("tridiagonal", n))["J_S"] == "0",
        "S zero at a commuting twist against the tridiagonal twist",
    )
    s, _, half = unit_invariants(n, 1, twist("tridiagonal", n))
    control(s == half, s == 2 * half, "S equals half the commutator norm, not the whole")
    result = build_result()
    validate(result)
    tampered = json.loads(serialize(result))
    tampered["j4_twists"][0]["J"] = "1"
    try:
        validate(tampered)
    except SystemExit:
        controls += 1
    else:
        require(False, "self-test: validate accepts a tampered J")
    print(f"a5_twist_invariants self-test: {controls} controls passed")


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
