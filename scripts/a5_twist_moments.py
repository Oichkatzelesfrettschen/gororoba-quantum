"""Gram quadratic form and mixed operator moments of the definite twists of A_5 against the scalar mutations B_t.

Claim. docs/evidence/a5-twist-moments/predictions.md states T1 to T5, written before the first run. For a symmetric
definite map Q of the 31-dimensional pure subspace P of the cd_core algebra A_5, x <>_Q y = (xy + yx)/2 +
Q((xy - yx)/2), and Q = t I is the scalar mutation B_t (scalar-mutation record, statement 5). The Gram quadratic form
h_Q(u) = Tr((L^Q_u)^T L^Q_u) on P equals 2 B(u, u) + Tr(Q^2 A_u A_u^T), A_u v the pure part of uv (T1). The linear map
Phi from the 496 coordinates of a symmetric H on P to the 496 coefficients of u -> Tr(H A_u A_u^T) has full rank, so
h_Q determines Q^2, and for a definite Q an isotropic Gram form forces Q = t I with t != 0 (T2, T3); the same rank
is computed one level down at
dimensions 4, 8 and 16 (T4). For distinct imaginary units the mixed moments M1 to M6 (and M0 on every unit) are
computed as exact polynomials in t for B_t and as numbers for the twists Q1, Q2 and the small-anisotropy twist Q4, and
a moment separates a twist from {B_t} when no real t matches it on every pair (T5).

Arithmetic. Python int and Fraction; python-flint fmpz_mat for ranks and fmpq_poly for polynomial gcds; SymPy's exact
real-root count (Sturm sequences over QQ). A left multiplication by a unit is a weighted signed permutation, so every
moment of T5 is a sum of monomials in t, kept as degree -> Fraction maps. No random draw enters. Independent items map
through parallel.ordered_map in input order.

    "$PYTHON" -B -W error scripts/a5_twist_moments.py --out PATH
    "$PYTHON" -B -W error scripts/a5_twist_moments.py --check PATH
    "$PYTHON" -B -W error scripts/a5_twist_moments.py --self-test
"""

from __future__ import annotations

import argparse
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import sympy
from flint import fmpq, fmpq_poly, fmpz_mat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import cd_core  # noqa: E402
import parallel  # noqa: E402

DIMENSION = 32
PURE = DIMENSION - 1
SYMMETRIC = PURE * (PURE + 1) // 2
"""The kernel mutant of T2 zeroes every structure constant whose three indices include the top unit e_(dim - 1)."""
LOWER_DIMENSIONS = (4, 8, 16)
Q4_SEPARATES: dict[str, bool] = {"M0": True, "M3": True, "M4": True, "M5": True, "M6": True}
Q4_WITNESSES: dict[str, int] = {"M0": 0, "M3": 0, "M4": 0, "M5": 0, "M6": 0}
"""Recorded outcomes for the small-anisotropy twist Q4, filled from the first run after review."""
Matrix = list[list[Fraction]]
Poly = dict[int, Fraction]
Weighted = tuple[tuple[int, ...], tuple[Poly, ...]]
"""A weighted permutation: column q goes to row perm[q] with weight weights[q], a polynomial in t."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"a5_twist_moments: {message}")


def sign(dim: int, p: int, q: int, mutant: bool = False) -> int:
    if mutant and dim - 1 in (p, q, p ^ q):
        return 0
    return cd_core.cd_sign(dim, p, q)


def pairs(n: int) -> list[tuple[int, int]]:
    """Index pairs a <= b of the pure units 1..n, the coordinates of a symmetric map and of a quadratic form."""
    return [(a, b) for a in range(1, n + 1) for b in range(a, n + 1)]


def phi_row(job: tuple[int, int, int, bool]) -> list[tuple[int, int]]:
    """Row (c, d) of Phi as (column, value) entries: Tr(H A_c A_d^T) = sum over w of s(c, w) s(d, w) H[d ^ w, c ^ w]."""
    dim, c, d, mutant = job
    column = {pair: index for index, pair in enumerate(pairs(dim - 1))}
    row: dict[int, int] = {}
    for w in range(1, dim):
        if w in (c, d):
            continue
        a, b = d ^ w, c ^ w
        value = sign(dim, c, w, mutant) * sign(dim, d, w, mutant)
        if value:
            key = column[(min(a, b), max(a, b))]
            row[key] = row.get(key, 0) + value
    return sorted(row.items())


def phi_matrix(dim: int, mutant: bool = False) -> list[list[int]]:
    rows_index = pairs(dim - 1)
    entries = parallel.ordered_map(phi_row, [(dim, c, d, mutant) for c, d in rows_index], min_items=8)
    matrix = [[0] * len(rows_index) for _ in rows_index]
    for r, row in enumerate(entries):
        for key, value in row:
            matrix[r][key] = value
    return matrix


def phi_rank(dim: int, mutant: bool = False) -> int:
    return int(fmpz_mat(phi_matrix(dim, mutant)).rank())


def identity_image(dim: int) -> dict[str, Any]:
    """T3: Phi(I) against (dim - 2) times the coefficients of B (1 on the diagonal pairs, 0 elsewhere)."""
    matrix = phi_matrix(dim)
    index = pairs(dim - 1)
    image = [sum(row[k] for k, (a, b) in enumerate(index) if a == b) for row in matrix]
    target = [(dim - 2) * int(a == b) for a, b in index]
    return {"phi_identity_equals_scaled_b": image == target, "scale": dim - 2}


# T1: the Gram form of a twist from the product itself.


def twist_matrix(name: str) -> Matrix:
    q = [[Fraction(int(r == c)) for c in range(PURE)] for r in range(PURE)]
    if name in ("q1", "q2"):
        first = 1 if name == "q1" else 3
        q[first][first], q[first + 1][first + 1] = Fraction(7, 5), Fraction(1, 5)
    elif name == "q3":
        q[1][2] = q[2][1] = Fraction(1, 5)
    elif name == "q4":
        q[1][1] = Fraction(11, 10)
    elif name == "qind":
        q[9][9] = Fraction(-1)
    elif name.startswith("scalar:"):
        value = Fraction(name.split(":")[1])
        q = [[value * entry for entry in row] for row in q]
    return q


def twisted_product(q: Matrix, x: list[Fraction], y: list[Fraction]) -> list[Fraction]:
    xy = list(cd_core.cd_multiply_exact(DIMENSION, x, y))
    yx = list(cd_core.cd_multiply_exact(DIMENSION, y, x))
    symmetric = [(a + b) / 2 for a, b in zip(xy, yx, strict=True)]
    anti = [(a - b) / 2 for a, b in zip(xy, yx, strict=True)]
    pure = [sum((q[r][c] * anti[c + 1] for c in range(PURE)), Fraction(0)) for r in range(PURE)]
    return [symmetric[0] + anti[0], *(symmetric[k + 1] + pure[k] for k in range(PURE))]


def unit(index: int) -> list[Fraction]:
    return [Fraction(int(k == index)) for k in range(DIMENSION)]


def left_columns(job: tuple[str, int]) -> list[list[Fraction]]:
    name, a = job
    q = twist_matrix(name)
    return [twisted_product(q, unit(a), unit(w)) for w in range(DIMENSION)]


def gram_form(name: str) -> dict[tuple[int, int], Fraction]:
    """Coefficients h[c, d] = <L_c, L_d>_F of the Gram form, from the product definition (serial: t1_item is the unit
    the pool maps)."""
    columns = [left_columns((name, a)) for a in range(1, DIMENSION)]
    out = {}
    for c, d in pairs(PURE):
        lc, ld = columns[c - 1], columns[d - 1]
        out[(c, d)] = sum(
            (x * y for col_c, col_d in zip(lc, ld, strict=True) for x, y in zip(col_c, col_d, strict=True)), Fraction(0)
        )
    return out


def predicted_gram_form(name: str, *, square: bool = True, with_b: bool = True) -> dict[tuple[int, int], Fraction]:
    """2 B(u, u) + Tr(Q^2 A_u A_u^T), with the mutants Q in place of Q^2 and the form without 2 B."""
    q = twist_matrix(name)
    h = [[sum((q[r][k] * q[k][c] for k in range(PURE)), Fraction(0)) for c in range(PURE)] for r in range(PURE)]
    if not square:
        h = q
    out = {}
    for c, d in pairs(PURE):
        value = Fraction(2 * int(c == d)) if with_b else Fraction(0)
        for w in range(1, DIMENSION):
            if w not in (c, d):
                value += sign(DIMENSION, c, w) * sign(DIMENSION, d, w) * h[(d ^ w) - 1][(c ^ w) - 1]
        out[(c, d)] = value
    return out


# T5: mixed moments of weighted signed permutations.


def monomial(coefficient: Fraction, degree: int) -> Poly:
    return {degree: coefficient} if coefficient else {}


def poly_mul(a: Poly, b: Poly) -> Poly:
    out: Poly = {}
    for i, x in a.items():
        for j, y in b.items():
            out[i + j] = out.get(i + j, Fraction(0)) + x * y
    return {k: v for k, v in out.items() if v}


def poly_add(a: Poly, b: Poly) -> Poly:
    out = dict(a)
    for k, v in b.items():
        out[k] = out.get(k, Fraction(0)) + v
    return {k: v for k, v in out.items() if v}


def unit_operator(i: int, kind: str, *, placement: str = "output") -> Weighted:
    """L_(e_i) for B_t (kind "bt", weights monomials in t) or a diagonal twist ("q1", "q2", "q4", weights numbers).

    A twist scales the pure output coordinate i XOR col; placement "input" scales the input coordinate col instead,
    the weight-placement mutant of the self-test."""
    q = twist_matrix(kind) if kind != "bt" else None
    perm, weights = [], []
    for col in range(DIMENSION):
        perm.append(i ^ col)
        if col == 0:
            weights.append(monomial(Fraction(1), 0))
        elif col == i:
            weights.append(monomial(Fraction(-1), 0))
        elif q is None:
            weights.append(monomial(Fraction(cd_core.cd_sign(DIMENSION, i, col)), 1))
        else:
            k = (i ^ col) if placement == "output" else col
            weights.append(monomial(cd_core.cd_sign(DIMENSION, i, col) * q[k - 1][k - 1], 0))
    return tuple(perm), tuple(weights)


def transpose(op: Weighted) -> Weighted:
    perm, weights = op
    inverse = [0] * DIMENSION
    for col, row in enumerate(perm):
        inverse[row] = col
    return tuple(inverse), tuple(weights[inverse[col]] for col in range(DIMENSION))


def compose(*ops: Weighted) -> Weighted:
    """The product ops[0] ops[1] ... ops[-1]."""
    perm, weights = list(range(DIMENSION)), [monomial(Fraction(1), 0) for _ in range(DIMENSION)]
    for op in reversed(ops):
        new_perm, new_weights = [], []
        for col in range(DIMENSION):
            new_weights.append(poly_mul(weights[col], op[1][perm[col]]))
            new_perm.append(op[0][perm[col]])
        perm, weights = new_perm, new_weights
    return tuple(perm), tuple(weights)


def trace(op: Weighted) -> Poly:
    out: Poly = {}
    for col in range(DIMENSION):
        if op[0][col] == col:
            out = poly_add(out, op[1][col])
    return out


MOMENTS = ("M0", "M1", "M2", "M3", "M4", "M5", "M6")
TWISTS = ("q1", "q2", "q4")


def moments(u: Weighted, v: Weighted) -> dict[str, Poly]:
    ut, vt = transpose(u), transpose(v)
    return {
        "M0": trace(compose(ut, u)),
        "M1": trace(compose(ut, v)),
        "M2": trace(compose(u, v)),
        "M3": trace(compose(ut, u, vt, v)),
        "M4": trace(compose(u, v, u, v)),
        "M5": trace(compose(u, u, v, v)),
        "M6": trace(compose(ut, v, ut, v)),
    }


def pair_item(job: tuple[int, int]) -> dict[str, dict[str, list[list[str]]]]:
    i, j = job
    out = {}
    for kind in ("bt", *TWISTS):
        values = moments(unit_operator(i, kind), unit_operator(j, kind))
        out[kind] = {name: [[str(k), str(v)] for k, v in sorted(p.items())] for name, p in values.items()}
    return out


def to_poly(entries: list[list[str]]) -> Poly:
    return {int(k): Fraction(v) for k, v in entries}


def to_fmpq_poly(p: Poly) -> fmpq_poly:
    if not p:
        return fmpq_poly()
    coefficients = [fmpq(0)] * (max(p) + 1)
    for k, v in p.items():
        coefficients[k] = fmpq(v.numerator, v.denominator)
    return fmpq_poly(coefficients)


def real_roots(p: fmpq_poly) -> int:
    if p.degree() < 1:
        return 0
    t = sympy.Symbol("t")
    coefficients = [sympy.Rational(int(c.p), int(c.q)) for c in p.coeffs()]
    return int(sympy.Poly(list(reversed(coefficients)), t, domain="QQ").count_roots())


def no_real_root(difference: Poly) -> bool:
    """A nonzero difference polynomial without a real root: one pair alone excludes every real t."""
    p = to_fmpq_poly(difference)
    return p.degree() >= 0 and real_roots(p) == 0


def separation(differences: list[Poly]) -> dict[str, Any]:
    """Whether no real t matches every pair, and how many single pairs alone exclude every real t."""
    polys = [to_fmpq_poly(d) for d in differences]
    nonzero = [p for p in polys if p.degree() >= 0]
    witnesses = sum(parallel.ordered_map(no_real_root, differences, min_items=64))
    if not nonzero:
        return {"separates": False, "single_pair_witnesses": 0, "gcd_degree": -1}
    g = nonzero[0]
    for p in nonzero[1:]:
        g = g.gcd(p)
    return {"separates": real_roots(g) == 0, "single_pair_witnesses": witnesses, "gcd_degree": int(g.degree())}


def moment_table() -> dict[str, Any]:
    jobs = [(i, j) for i in range(1, DIMENSION) for j in range(i + 1, DIMENSION)]
    rows = parallel.ordered_map(pair_item, jobs, min_items=8)
    # M0 depends on u alone, so it is compared on all 31 units; the pairs i < j never put e_31 first.
    units = parallel.ordered_map(pair_item, [(i, 1 if i != 1 else 2) for i in range(1, DIMENSION)], min_items=8)
    out: dict[str, Any] = {"pairs": len(jobs), "units": len(units)}
    for name in MOMENTS:
        source = units if name == "M0" else rows
        bt = [to_poly(r["bt"][name]) for r in source]
        entry: dict[str, Any] = {"bt_distinct": sorted({json.dumps(r["bt"][name]) for r in source})}
        for twist in TWISTS:
            tw = [to_poly(r[twist][name]) for r in source]
            entry[twist] = separation([poly_add(b, {k: -v for k, v in w.items()}) for b, w in zip(bt, tw, strict=True)])
            entry[twist]["distinct_values"] = len({json.dumps(r[twist][name]) for r in source})
        out[name] = entry
    return out


T1_TWISTS = ("q1", "q2", "q3", "qind", "scalar:2", "scalar:1/2")
"""qind = -1 on e_10 is indefinite: Q^2 = I, so its Gram form is isotropic although it is no B_t."""


def separating_pair(direct: dict[tuple[int, int], Fraction]) -> list[int] | None:
    """A pair of units whose Gram coefficients fit no B_t: unequal diagonal values or a nonzero cross coefficient."""
    for (c, d), value in sorted(direct.items()):
        if c != d and value:
            return [c, d]
        if c == d and value != direct[(1, 1)]:
            return [1, c]
    return None


def t1_item(name: str) -> dict[str, Any]:
    direct = gram_form(name)
    return {
        "equals_prediction": direct == predicted_gram_form(name),
        "equals_q_not_squared": direct == predicted_gram_form(name, square=False),
        "equals_without_2b": direct == predicted_gram_form(name, with_b=False),
        "isotropic": all(v == (direct[(1, 1)] if c == d else 0) for (c, d), v in direct.items()),
        "separating_pair": separating_pair(direct),
    }


def build_result() -> dict[str, Any]:
    t1 = dict(zip(T1_TWISTS, parallel.ordered_map(t1_item, list(T1_TWISTS), min_items=2), strict=True))
    return {
        "t1_gram_form": t1,
        "t2_rank": {
            "symmetric_dimension": SYMMETRIC,
            "rank": phi_rank(DIMENSION),
            "mutant_rank": phi_rank(DIMENSION, True),
        },
        "t3_identity_image": identity_image(DIMENSION),
        "t4_lower_dimensions": {
            str(dim): {"symmetric_dimension": (dim - 1) * dim // 2, "rank": phi_rank(dim)} for dim in LOWER_DIMENSIONS
        },
        "t5_moments": moment_table(),
    }


def validate(result: dict[str, Any]) -> None:
    require(sorted(result["t1_gram_form"]) == sorted(T1_TWISTS), "T1: twist set")
    for name, row in result["t1_gram_form"].items():
        require(row["equals_prediction"], f"T1: {name} departs from 2 B + Tr(Q^2 A A^T)")
        require(not row["equals_without_2b"], f"T1: {name} matches the form without 2 B")
        isotropic = name.startswith("scalar:") or name == "qind"
        require(row["isotropic"] == isotropic, f"T1: isotropy of {name}")
        require(name == "qind" or not row["equals_q_not_squared"], f"T1: {name} matches Q in place of Q^2")
        # The corollary of T2 and T3: a non-scalar definite twist has a pair of units that fits no B_t.
        require((row["separating_pair"] is None) == isotropic, f"T1: separating pair of {name}")
    t2 = result["t2_rank"]
    require(t2["symmetric_dimension"] == 496 and t2["rank"] == 496, f"T2: rank {t2['rank']}")
    require(t2["mutant_rank"] <= 465, f"T2: mutant rank {t2['mutant_rank']}")
    t3 = result["t3_identity_image"]
    require(t3["phi_identity_equals_scaled_b"] and t3["scale"] == 30, "T3: Phi(I) is not 30 B")
    t5 = result["t5_moments"]
    require(t5["pairs"] == 465 and t5["units"] == 31, "T5: pair and unit counts")
    require(t5["M0"]["bt_distinct"] == [json.dumps([["0", "2"], ["2", "30"]])], "T5: M0 at B_t")
    require(sorted(result["t4_lower_dimensions"]) == ["16", "4", "8"], "T4: dimension set")
    for name in ("M1", "M2"):
        require(t5[name]["bt_distinct"] == ["[]"], f"T5: {name} is not zero at B_t")
        for twist in TWISTS:
            require(not t5[name][twist]["separates"], f"T5: {name} separates {twist}")
    require(t5["M3"]["bt_distinct"] == [json.dumps([["0", "1"], ["2", "2"], ["4", "29"]])], "T5: M3 at B_t")
    for name in ("M0", "M3"):
        for twist in ("q1", "q2"):
            require(t5[name][twist]["separates"], f"T5: {name} does not separate {twist}")
    # Recorded outcomes the README states (T4 and the unpredicted part of T5).
    require(t2["mutant_rank"] == 303, f"T2: the README states mutant rank 303, got {t2['mutant_rank']}")
    for dim, row in result["t4_lower_dimensions"].items():
        require(row["rank"] == row["symmetric_dimension"], f"T4: rank at dimension {dim}")
    require(t5["M5"]["bt_distinct"] == t5["M3"]["bt_distinct"], "T5: M5 differs from M3 at B_t")
    for name, witnesses in (("M0", 0), ("M3", 0), ("M5", 0), ("M4", 48), ("M6", 24)):
        for twist in ("q1", "q2"):
            row = t5[name][twist]
            require(row["separates"], f"T5: {name} does not separate {twist}")
            require(row["single_pair_witnesses"] == witnesses, f"T5: {name} witnesses for {twist}")
    # Added after review (outcome recorded, not predicted): the small-anisotropy twist Q4 = diag(11/10) on e_2.
    for name in ("M0", "M3", "M4", "M5", "M6"):
        row = t5[name]["q4"]
        require(row["separates"] == Q4_SEPARATES[name], f"T5: {name} separation of q4")
        require(row["single_pair_witnesses"] == Q4_WITNESSES[name], f"T5: {name} witnesses for q4")
    for name in ("M4", "M6"):
        expected = sorted(json.dumps([["2", "-4"], ["4", str(c)]]) for c in (-12, -28, 20, 4))
        require(t5[name]["bt_distinct"] == expected, f"T5: {name} at B_t")


def self_test() -> None:
    controls = 0

    def control(holds: bool, fails: bool, label: str) -> None:
        nonlocal controls
        require(holds, f"self-test: {label} fails on the record input")
        require(not fails, f"self-test: {label} passes on its mutant")
        controls += 1

    control(phi_rank(8) == 28, phi_rank(8, mutant=True) == 28, "rank at dimension 8 against the e_7 kernel mutant")
    u, v = unit_operator(1, "bt"), unit_operator(2, "bt")
    control(
        trace(compose(transpose(u), u)) == {0: Fraction(2), 2: Fraction(30)},
        trace(compose(u, u)) == {0: Fraction(2), 2: Fraction(30)},
        "unit Gram trace 2 + 30 t^2 against Tr(L L)",
    )
    control(trace(compose(u, v)) == {}, trace(compose(u, transpose(u))) == {}, "M2 zero against Tr(L L^T)")
    w2, w3 = unit_operator(2, "q1"), unit_operator(3, "q1")
    v2, v3 = unit_operator(2, "q1", placement="input"), unit_operator(3, "q1", placement="input")
    m3_output = trace(compose(transpose(w2), w2, transpose(w3), w3))
    m3_input = trace(compose(transpose(v2), v2, transpose(v3), v3))
    control(
        trace(compose(transpose(w2), w2)) == {0: Fraction(776, 25)},
        m3_input == m3_output,
        "twist weight on the output coordinate against the input coordinate (M3 at e_2, e_3)",
    )
    control(
        predicted_gram_form("scalar:2")[(1, 1)] == 2 + 30 * 4,
        predicted_gram_form("scalar:2", square=False)[(1, 1)] == 2 + 30 * 4,
        "Gram coefficient 2 + 30 t^2 at t = 2 against Q in place of Q^2",
    )
    control(
        predicted_gram_form("scalar:1")[(1, 1)] == 32,
        predicted_gram_form("scalar:1", with_b=False)[(1, 1)] == 32,
        "Gram coefficient 32 at A_5 against the form without 2 B",
    )
    separated = separation([{0: Fraction(1)}, {2: Fraction(1), 0: Fraction(1)}])
    joined = separation([{1: Fraction(1)}, {2: Fraction(1), 1: Fraction(-1)}])
    control(separated["separates"], joined["separates"], "separation against a common root t = 0")
    result = build_result()
    validate(result)
    tampered = json.loads(serialize(result))
    tampered["t2_rank"]["rank"] = 495
    try:
        validate(tampered)
    except SystemExit:
        controls += 1
    else:
        require(False, "self-test: validate accepts a tampered rank")
    print(f"a5_twist_moments self-test: {controls} controls passed")


def serialize(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=1, sort_keys=True) + "\n"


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
