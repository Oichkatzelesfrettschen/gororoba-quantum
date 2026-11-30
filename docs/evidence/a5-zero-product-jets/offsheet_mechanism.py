"""Mechanism of the reciprocal ratio rule at the off-sheet VB x VB zero pairs of A_5 (ledger A5-719, pool row MATH-299).

The rule (vb_offsheet_ratio_rank.py): rank dmu is 26 exactly when the Gaussian product r_P r_Q of the two boost ratios
is 1, and 28 at every other off-sheet pair, product -1 included. Two hypotheses name a mechanism; their predictions and
falsifiers are in PREDICTIONS-mechanism.md, committed before the first run of this script.

- H-agy, test A: dmu = [R_Q | L_P] is a 32 x 64 matrix, and its cokernel is { lam in Q^32 : lam dmu = 0 } of dimension
  32 - rank. The mu component of lam is read on the supporting coordinate pair (lam_8, lam_24): the split coordinate
  mu = z'_8 of zero_product_jets.split_coordinates is (y_24, -y_8) after its phase -i, an invertible rotation of that
  pair, so every projection dimension is the same. The script records dim pi_mu(coker), with the
  dimensions of the projections on the other blocks (u: k = 1..7, v: k = 9..15, identity: k = 0, each with k + 16),
  for the first and the last pair of every ratio-pair label of the point set of vb_offsheet_ratio_rank.
- H-codex, test C: four VB two-terms x, x~, y, y~ (x~ twin of x with unit b, y~ twin of y with unit b'), all four
  products x y, x y~, x~ y, x~ y~ zero, give the family P(t) = x + t x~, Q(t') = y + t' y~ of zero pairs with ratios
  r_P = t b, r_Q = t' b' and product u t t' for u = b b'. At a rational t0 the matrix dmu(t) = [R_Q(t0) | L_P(t)] is
  linear in t over Q[t]; its invariant factors d_1 | d_2 | ... are computed exactly (fmpq_poly Euclidean
  elimination), and likewise over Q[t'] with t = t0 (role 1). The number of nonzero invariant factors is the generic
  rank, and for every rational tau the rank of dmu(tau) is the number of d_k with d_k(tau) != 0, which the script
  checks against the direct rank at eight values of tau, and at the root of the factor in a real family.

The extension (PREDICTIONS-mechanism.md, addendum) adds test A at every ordered pair of the point set (P-A4), the rank
over Q(i) at the complex roots of the families with u = +-i (P-C5), and the exponent pair of the factor in d_27 and
d_28 (P-C6).

Every enumeration is exhaustive over the listed families and t0; the script draws no random value.

--self-test checks that the verdict fails when any one held prediction is false, and runs four mutants, each of
which must be rejected for its named reason: the cokernel of dmu without
its L_P block (dimension of the cokernel differs from 32 - rank), the rank labels 26 and 28 exchanged (P-A1 and P-A2
turn false), the claimed factor 1 + u t t0 in place of 1 - u t t0 (it divides no invariant factor of a real
family, which fails the P-C1 test applied to it), and a complex family read at the wrong t0 (the quadratic of that
t0 fails the P-C6 exponent test).

Usage:
    "$PYTHON" -B -W error docs/evidence/a5-zero-product-jets/offsheet_mechanism.py --self-test
    "$PYTHON" -B -W error docs/evidence/a5-zero-product-jets/offsheet_mechanism.py --time-unit
    "$PYTHON" -B -W error docs/evidence/a5-zero-product-jets/offsheet_mechanism.py \
        --out docs/evidence/a5-zero-product-jets/offsheet-mechanism.json
    "$PYTHON" -B -W error docs/evidence/a5-zero-product-jets/offsheet_mechanism.py --check
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from fractions import Fraction
from pathlib import Path
from typing import Any

from flint import fmpq, fmpq_poly

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import vb_offsheet_ratio_rank as vor  # noqa: E402
import vb_sheet_rank as vsr  # noqa: E402
import zero_product_jets as zpj  # noqa: E402

RESULT = HERE / "offsheet-mechanism.json"
N = 5
DIM = 1 << N
BLOCKS: dict[str, tuple[int, ...]] = {
    "identity": (0, 16),
    "u": tuple(i for k in range(1, 8) for i in (k, k + 16)),
    "mu": (8, 24),
    "v": tuple(i for k in range(9, 16) for i in (k, k + 16)),
}
T0S = (Fraction(2), Fraction(3), Fraction(-2), Fraction(1, 2), Fraction(-1, 3), Fraction(5))
TAUS = (Fraction(0), Fraction(1), Fraction(-1), Fraction(2), Fraction(-2), Fraction(1, 2), Fraction(3), Fraction(7))
PER_CLASS = 3
UNITS = {(1, 0): "1", (-1, 0): "-1", (0, 1): "i", (0, -1): "-i"}
Pair = tuple[list[int], list[int], str, str]
Family = tuple[list[int], list[int], zpj.Gauss, list[int], list[int], zpj.Gauss]


# ---- test A: the mu component of the cokernel -------------------------------------------------------------------


def cokernel(x: list[int], y: list[int], drop_left: bool = False) -> list[list[Fraction]]:
    """A basis of { lam : lam dmu = 0 }, the cokernel of dmu = [R_y | L_x], or of R_y alone with drop_left."""
    dmu = zpj.dmu_matrix(N, x, y)
    if drop_left:
        dmu = [row[:DIM] for row in dmu]
    return zpj.nullspace(zpj.transpose(dmu))


def block_dims(coker: list[list[Fraction]]) -> dict[str, int]:
    return {name: (zpj.rank([[v[i] for i in idx] for v in coker]) if coker else 0) for name, idx in BLOCKS.items()}


def pair_row(item: Pair) -> dict[str, Any]:
    x, y, label, product = item
    zpj.require(zpj.is_zero(zpj.mul(N, x, y)), "pair_row: not a zero pair")
    coker = cokernel(x, y)
    return {
        "label": label,
        "product": product,
        "rank": DIM - len(coker),
        "coker_dim": len(coker),
        "dims": block_dims(coker),
    }


def pair_row_without_left(item: Pair) -> dict[str, Any]:
    """The mutant: rank of the full dmu, cokernel of the matrix without its L_P block."""
    x, y, label, product = item
    row = pair_row(item)
    coker = cokernel(x, y, drop_left=True)
    return {**row, "coker_dim": len(coker), "dims": block_dims(coker)}


_PAIRS: list[Pair] | None = None
_SELECTION: list[Pair] | None = None


def product_class(r: vor.Ratio, s: vor.Ratio) -> str:
    p = vor.gauss_product(r, s)
    return "1" if p == (Fraction(1), Fraction(0)) else ("-1" if p == (Fraction(-1), Fraction(0)) else "other")


def all_pairs() -> list[Pair]:
    """Every ordered pair of the offsheet point set, in the enumeration order of vb_offsheet_ratio_rank."""
    global _PAIRS
    if _PAIRS is None:
        pts, ratio_of = vor.points()
        found = zpj.parallel.ordered_map(vor.partners, [(i, pts) for i in range(len(pts))], min_items=1)
        _PAIRS = [
            (
                list(pts[i]),
                list(pts[j]),
                f"({vor.label(ratio_of[pts[i]])}, {vor.label(ratio_of[pts[j]])})",
                product_class(ratio_of[pts[i]], ratio_of[pts[j]]),
            )
            for i, js in enumerate(found)
            for j in js
        ]
    return _PAIRS


def pair_selection() -> list[Pair]:
    """The first and the last pair, in enumeration order, of every ratio-pair label of the offsheet point set."""
    global _SELECTION
    if _SELECTION is None:
        first: dict[str, int] = {}
        last: dict[str, int] = {}
        pairs = all_pairs()
        for k, p in enumerate(pairs):
            first.setdefault(p[2], k)
            last[p[2]] = k
        _SELECTION = [pairs[k] for label in sorted(first) for k in sorted({first[label], last[label]})]
    return _SELECTION


def pair_shape(item: Pair) -> tuple[int, str, int, int]:
    """(rank dmu, product class, dim pi_mu(coker), dim coker) of one pair."""
    x, y, _, product = item
    coker = cokernel(x, y)
    return DIM - len(coker), product, block_dims(coker)["mu"], len(coker)


def exhaustive_a() -> dict[str, Any]:
    pairs = all_pairs()
    shapes = zpj.parallel.ordered_map(pair_shape, pairs, min_items=1)
    tally: dict[str, int] = {}
    for rk, product, mu, cd in shapes:
        key = f"rank {rk}, product {product}, mu {mu}, coker {cd}"
        tally[key] = tally.get(key, 0) + 1
    return {
        "pairs": len(shapes),
        "shape_tally": dict(sorted(tally.items())),
        "P_A4_every_pair": all(
            cd == DIM - rk and rk == (26 if product == "1" else 28) and mu == (2 if rk == 26 else 0)
            for rk, product, mu, cd in shapes
        ),
    }


def verdict_a(rows: list[dict[str, Any]]) -> dict[str, bool]:
    ranks = {r["rank"] for r in rows}
    zpj.require(ranks == {26, 28}, "verdict_a: the rows lack rank 26 or rank 28")
    return {
        "P_A0_coker_dim_and_rank_rule": all(
            r["coker_dim"] == DIM - r["rank"] and r["rank"] == (26 if r["product"] == "1" else 28) for r in rows
        ),
        "P_A1_rank_28_has_mu_zero": all(r["dims"]["mu"] == 0 for r in rows if r["rank"] == 28),
        "P_A2_rank_26_has_mu_nonzero": all(r["dims"]["mu"] >= 1 for r in rows if r["rank"] == 26),
        "P_A3_rank_26_has_mu_two": all(r["dims"]["mu"] == 2 for r in rows if r["rank"] == 26),
    }


def tally_a(rows: list[dict[str, Any]]) -> dict[str, dict[str, int]]:
    out: dict[str, dict[str, int]] = {}
    for r in rows:
        key = f"rank {r['rank']}, product {r['product']}"
        shape = ", ".join(f"{k} {v}" for k, v in r["dims"].items()) + f", coker {r['coker_dim']}"
        out.setdefault(key, {}).setdefault(shape, 0)
        out[key][shape] += 1
    return {k: dict(sorted(v.items())) for k, v in sorted(out.items())}


# ---- test C: invariant factors over Q[t] ------------------------------------------------------------------------


def families_of(item: tuple[list[int], list[vsr.Elem]]) -> list[Family]:
    """Every (x, x~, y, y~) with x on the u sheet, y on the u sheet, and the four products zero, for one x."""
    x, vb = item
    twins_x = [(xt, vsr.twin_unit(x, xt)) for _, xt in vb if vsr.sheet(xt) == "v" and vsr.proportional(x, xt)]
    out: list[Family] = []
    for _, y in vb:
        if vsr.sheet(y) != "u" or vsr.proportional(x, y) or not zpj.is_zero(zpj.mul(N, x, y)):
            continue
        twins_y = [(yt, vsr.twin_unit(y, yt)) for _, yt in vb if vsr.sheet(yt) == "v" and vsr.proportional(y, yt)]
        for xt, b in twins_x:
            if not zpj.is_zero(zpj.mul(N, xt, y)):
                continue
            for yt, b2 in twins_y:
                if zpj.is_zero(zpj.mul(N, x, yt)) and zpj.is_zero(zpj.mul(N, xt, yt)):
                    out.append((x, xt, b, y, yt, b2))
    return out


def select_families() -> tuple[dict[str, int], dict[str, list[Family]]]:
    vb = vsr.vb_two_terms()
    found = zpj.parallel.ordered_map(families_of, [(x, vb) for _, x in vb if vsr.sheet(x) == "u"], min_items=1)
    every = sorted((f for chunk in found for f in chunk), key=lambda f: (f[0], f[1], f[3], f[4]))
    by_class: dict[str, list[Family]] = {}
    for f in every:
        by_class.setdefault(UNITS[zpj.gmul(f[2], f[5])], []).append(f)
    chosen: dict[str, list[Family]] = {}
    for unit, fams in sorted(by_class.items()):
        picks = sorted({0, len(fams) // 2, len(fams) - 1})[:PER_CLASS]
        chosen[unit] = [fams[k] for k in picks]
    return {u: len(f) for u, f in sorted(by_class.items())}, chosen


def to_poly(c0: Fraction, c1: Fraction) -> Any:
    return fmpq_poly([fmpq(c0.numerator, c0.denominator), fmpq(c1.numerator, c1.denominator)])


def pencil(fam: Family, t0: Fraction, role: int) -> tuple[zpj.Mat, zpj.Mat]:
    """M0, M1 with dmu = M0 + t M1: P(t) = x + t x~ against Q(t0) (role 0), or P(t0) against Q(t) (role 1)."""
    x, xt, _, y, yt, _ = fam
    zero: zpj.Vec = [0] * DIM
    if role == 0:
        q: zpj.Vec = [a + t0 * c for a, c in zip(y, yt, strict=True)]
        return zpj.dmu_matrix(N, x, q), zpj.dmu_matrix(N, xt, zero)
    p: zpj.Vec = [a + t0 * c for a, c in zip(x, xt, strict=True)]
    return zpj.dmu_matrix(N, p, y), zpj.dmu_matrix(N, zero, yt)


def smith_diagonal(a: list[list[Any]]) -> list[Any]:
    """The nonzero diagonal of the Smith form over Q[t] of a, each entry monic, d_k dividing d_(k+1)."""
    m, n = len(a), len(a[0])
    diag: list[Any] = []
    for k in range(min(m, n)):
        while True:
            best: tuple[int, int] | None = None
            best_deg = 0
            for i in range(k, m):
                for j in range(k, n):
                    d = a[i][j].degree()
                    if d >= 0 and (best is None or d < best_deg):
                        best, best_deg = (i, j), d
            if best is None:
                return diag
            i0, j0 = best
            a[k], a[i0] = a[i0], a[k]
            if j0 != k:
                for row in a:
                    row[k], row[j0] = row[j0], row[k]
            piv = a[k][k]
            changed = False
            for i in range(k + 1, m):
                if a[i][k] != 0:
                    q = a[i][k] // piv
                    if q != 0:
                        a[i] = a[i][:k] + [a[i][j] - q * a[k][j] for j in range(k, n)]
                    changed = changed or a[i][k] != 0
            for j in range(k + 1, n):
                if a[k][j] != 0:
                    q = a[k][j] // piv
                    if q != 0:
                        for i in range(k, m):
                            a[i][j] = a[i][j] - q * a[i][k]
                    changed = changed or a[k][j] != 0
            if changed:
                continue
            bad = next(
                (i for i in range(k + 1, m) for j in range(k + 1, n) if (a[i][j] % piv) != 0),
                None,
            )
            if bad is None:
                break
            a[k] = a[k][:k] + [a[k][j] + a[bad][j] for j in range(k, n)]
        lead = piv.coeffs()[-1]
        diag.append(piv / lead)
    return diag


def poly_key(p: Any) -> tuple[str, ...]:
    return tuple(str(Fraction(int(c.p), int(c.q))) for c in p.coeffs())


def factor_keys(d: Any) -> dict[tuple[str, ...], int]:
    _, facs = d.factor()
    out: dict[tuple[str, ...], int] = {}
    for f, e in facs:
        if f.degree() > 0:
            out[poly_key(f / f.coeffs()[-1])] = int(e)
    return out


def monic_key(*coeffs: Fraction) -> tuple[str, ...]:
    return tuple(str(c / coeffs[-1]) for c in coeffs)


def specialization_rank(job: tuple[Any, Any, Fraction]) -> int:
    """The exact rank of dmu(tau) = m0 + tau m1, one pool item."""
    m0, m1, tau = job
    return int(zpj.rank([[p + tau * q for p, q in zip(r0, r1, strict=True)] for r0, r1 in zip(m0, m1, strict=True)]))


def smith_case(item: tuple[Family, Fraction, int]) -> dict[str, Any]:
    fam, t0, role = item
    u = UNITS[zpj.gmul(fam[2], fam[5])]
    m0, m1 = pencil(fam, t0, role)
    a = [
        [to_poly(Fraction(p), Fraction(q)) for p, q in zip(r0, r1, strict=True)] for r0, r1 in zip(m0, m1, strict=True)
    ]
    diag = smith_diagonal(a)
    factors = [factor_keys(d) for d in diag]
    # Direct rank of dmu(tau) against the number of invariant factors that do not vanish at tau.
    consistent = True
    direct: dict[str, int] = {}
    taus = list(TAUS)
    if u in ("1", "-1"):
        taus.append(Fraction(1, 1) / (Fraction(int(u)) * t0))
    # Each specialization is an independent exact rank; inside a pooled Smith case the pool runs it in process.
    ranks = zpj.parallel.ordered_map(specialization_rank, [(m0, m1, tau) for tau in taus], min_items=2)
    for tau, rk in zip(taus, ranks, strict=True):
        count = sum(1 for d in diag if d(fmpq(tau.numerator, tau.denominator)) != 0)
        direct[str(tau)] = rk
        consistent = consistent and rk == count
    roots: list[int] = []
    if u in ("i", "-i"):
        roots = [complex_root_rank(fam, t0, role, s) for s in (1, -1)]
    return {
        "complex_root_ranks": roots,
        "unit": u,
        "x": list(fam[0]),
        "y": list(fam[3]),
        "t0": str(t0),
        "role": role,
        "generic_rank": len(diag),
        "nonunit_invariant_factors": {
            str(k + 1): [[list(key), e] for key, e in sorted(f.items())] for k, f in enumerate(factors) if f
        },
        "direct_rank_at_tau": direct,
        "specialization_consistent": consistent,
        "_factors": factors,
    }


def complex_root_rank(fam: Family, t0: Fraction, role: int, sign: int) -> int:
    """Rank over Q(i) of dmu at t = sign i / t0, as half the real rank of the block matrix [[A, -B], [B, A]]."""
    m0, m1 = pencil(fam, t0, role)
    c = Fraction(sign) / t0
    a: zpj.Mat = m0
    b: zpj.Mat = [[c * v for v in row] for row in m1]
    block: zpj.Mat = [ra + [-v for v in rb] for ra, rb in zip(a, b, strict=True)]
    block += [rb + ra for ra, rb in zip(a, b, strict=True)]
    r = zpj.rank(block)
    zpj.require(r % 2 == 0, "complex_root_rank: odd real rank of the block matrix")
    return r // 2


def quadratic_exponents(case: dict[str, Any]) -> tuple[int, int]:
    """The exponents of 1 + t0^2 t^2 in d_27 and d_28 (monic: t^2 + 1 / t0^2)."""
    t0 = Fraction(case["t0"])
    target = monic_key(1 / (t0 * t0), Fraction(0), Fraction(1))
    f = case["_factors"]
    return f[26].get(target, 0), f[27].get(target, 0)


def quadratic_count(case: dict[str, Any]) -> int:
    """The number of invariant factors divisible by 1 + t0^2 t^2."""
    t0 = Fraction(case["t0"])
    target = monic_key(1 / (t0 * t0), Fraction(0), Fraction(1))
    return sum(1 for f in case["_factors"] if target in f)


def linear_exponents(case: dict[str, Any]) -> tuple[int, int]:
    """The exponents of 1 - u t t0 in d_27 and d_28 of a real case."""
    t0 = Fraction(case["t0"])
    target = monic_key(Fraction(-1) / (int(case["unit"]) * t0), Fraction(1))
    f = case["_factors"]
    return f[26].get(target, 0), f[27].get(target, 0)


def claim_holds(case: dict[str, Any], sign: int) -> bool:
    """The factor 1 - sign u t t0 divides exactly the last two invariant factors, each exactly once."""
    u = case["unit"]
    t0 = Fraction(case["t0"])
    factors: list[dict[tuple[str, ...], int]] = case["_factors"]
    if u in ("1", "-1"):
        # 1 - sign u s t = 0 at s = 1 / (sign u t0)  ->  monic factor s - 1 / (sign u t0)
        target = monic_key(Fraction(-1) / (sign * int(u) * t0), Fraction(1))
    else:
        target = monic_key(1 / (t0 * t0), Fraction(0), Fraction(1))
    rank = case["generic_rank"]
    hits = {k + 1: f[target] for k, f in enumerate(factors) if target in f}
    return rank == 28 and hits == {rank - 1: 1, rank: 1}


def divides_any(case: dict[str, Any], sign: int) -> bool:
    u = case["unit"]
    t0 = Fraction(case["t0"])
    target = monic_key(Fraction(-1) / (sign * int(u) * t0), Fraction(1))
    return any(target in f for f in case["_factors"])


def verdict_c(cases: list[dict[str, Any]]) -> dict[str, Any]:
    real = [c for c in cases if c["unit"] in ("1", "-1")]
    cplx = [c for c in cases if c["unit"] in ("i", "-i")]
    zpj.require(bool(real), "verdict_c: no real family")
    root_rank_26 = all(
        c["direct_rank_at_tau"][str(Fraction(1) / (Fraction(int(c["unit"])) * Fraction(c["t0"])))] == 26 for c in real
    )
    return {
        "P_C1_two_invariant_factors_carry_1_minus_product": all(claim_holds(c, 1) for c in real),
        "P_C2_product_minus_1_factor_absent": not any(divides_any(c, -1) for c in real),
        "P_C3_complex_quadratic_on_last_two": (all(claim_holds(c, 1) for c in cplx) if cplx else None),
        "P_C4_rank_26_at_root_and_specialization_consistent": root_rank_26
        and all(c["specialization_consistent"] for c in cases),
        "P_C5_complex_roots_have_rank_27": bool(cplx)
        and all(c["complex_root_ranks"] == [27, 27] and c["generic_rank"] - quadratic_count(c) == 27 for c in cplx),
        "P_C6_exponent_pairs": bool(cplx)
        and all(quadratic_exponents(c) == (0, 1) for c in cplx)
        and all(linear_exponents(c) == (1, 1) for c in real),
    }


# ---- record -----------------------------------------------------------------------------------------------------


def public(case: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in case.items() if not k.startswith("_")}


def build() -> dict[str, Any]:
    sel = pair_selection()
    rows = zpj.parallel.ordered_map(pair_row, sel, min_items=1)
    a = verdict_a(rows)
    counts, chosen = select_families()
    items = [(f, t0, role) for fams in chosen.values() for f in fams for t0 in T0S for role in (0, 1)]
    cases = zpj.parallel.ordered_map(smith_case, items, min_items=1)
    c = verdict_c(cases)
    exhaustive = exhaustive_a()
    agy, codex, conjugate, integrity = verdict_parts(a, c, exhaustive)
    return {
        "test_A": {
            "ratio_pair_labels": len({r["label"] for r in rows}),
            "pairs_tested": len(rows),
            "shape_by_rank_and_product": tally_a(rows),
            "predictions": a,
            "exhaustive": exhaustive,
        },
        "test_C": {
            "families_by_unit": counts,
            "families_tested": {u: len(f) for u, f in chosen.items()},
            "cases": [public(x) for x in cases],
            "predictions": c,
        },
        "hypothesis_H_agy_survives": agy,
        "hypothesis_H_codex_holds_on_real_families": codex,
        "hypothesis_H_codex_holds_on_complex_families_as_worded": c["P_C3_complex_quadratic_on_last_two"],
        "post_hoc_conjugate_factor_reading_supported": conjugate,
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "vb_offsheet_ratio_rank_sha256": hashlib.sha256((HERE / "vb_offsheet_ratio_rank.py").read_bytes()).hexdigest(),
        "vb_sheet_rank_sha256": hashlib.sha256((HERE / "vb_sheet_rank.py").read_bytes()).hexdigest(),
        "zero_product_jets_sha256": hashlib.sha256((HERE / "zero_product_jets.py").read_bytes()).hexdigest(),
        "pass": verdict_pass(a, c, exhaustive) and bool(cases),
    }


def verdict_parts(a: dict[str, Any], c: dict[str, Any], exhaustive: dict[str, Any]) -> tuple[bool, bool, bool, bool]:
    """The H-agy, H-codex (real families), conjugate-factor and integrity predicates of the record."""
    agy = (
        a["P_A1_rank_28_has_mu_zero"]
        and a["P_A2_rank_26_has_mu_nonzero"]
        and a["P_A3_rank_26_has_mu_two"]
        and exhaustive["P_A4_every_pair"]
    )
    codex = c["P_C1_two_invariant_factors_carry_1_minus_product"] and c["P_C2_product_minus_1_factor_absent"]
    conjugate = c["P_C5_complex_roots_have_rank_27"] and c["P_C6_exponent_pairs"]
    integrity = a["P_A0_coker_dim_and_rank_rule"] and c["P_C4_rank_26_at_root_and_specialization_consistent"]
    return agy, codex, conjugate, integrity


def verdict_pass(a: dict[str, Any], c: dict[str, Any], exhaustive: dict[str, Any]) -> bool:
    """Every held prediction; P-C3 failed as recorded in PREDICTIONS-mechanism.md and stays out."""
    return all(verdict_parts(a, c, exhaustive))


def self_test() -> list[str]:
    failures: list[str] = []
    sel = pair_selection()
    one = [p for p in sel if p[3] == "1"][:2]
    other = [p for p in sel if p[3] == "other"][:2] + [p for p in sel if p[3] == "-1"][:2]
    sample = one + other
    rows = [pair_row(p) for p in sample]
    if not verdict_a(rows)["P_A0_coker_dim_and_rank_rule"]:
        failures.append("known-good: the genuine rows fail the cokernel and rank rule")
    if verdict_a([pair_row_without_left(p) for p in sample])["P_A0_coker_dim_and_rank_rule"]:
        failures.append("the cokernel without the L_P block passed the cokernel dimension check")
    swapped = [{**r, "rank": 54 - r["rank"]} for r in rows]
    v = verdict_a(swapped)
    if v["P_A1_rank_28_has_mu_zero"] or v["P_A2_rank_26_has_mu_nonzero"]:
        failures.append("exchanged rank labels passed P-A1 or P-A2 of test A")
    _, chosen = select_families()
    fam = chosen["1"][0]
    case = smith_case((fam, Fraction(2), 0))
    if not (case["generic_rank"] == 28 and case["specialization_consistent"]):
        failures.append("known-good: the family at t0 = 2 lacks generic rank 28 or consistency")
    if claim_holds(case, -1):
        failures.append("the factor 1 + u t t0 passed the P-C1 test of a real family")
    if not divides_any(case, 1):
        failures.append("known-good: the factor 1 - u t t0 divides no invariant factor of a real family")
    ccase = smith_case((chosen["i"][0], Fraction(2), 0))
    if quadratic_exponents(ccase) != (0, 1) or ccase["complex_root_ranks"] != [27, 27]:
        failures.append("known-good: the complex family at t0 = 2 lacks the exponent pair (0, 1) or rank 27")
    held_a = {
        k: True
        for k in (
            "P_A0_coker_dim_and_rank_rule",
            "P_A1_rank_28_has_mu_zero",
            "P_A2_rank_26_has_mu_nonzero",
            "P_A3_rank_26_has_mu_two",
        )
    }
    held_c = {
        k: True
        for k in (
            "P_C1_two_invariant_factors_carry_1_minus_product",
            "P_C2_product_minus_1_factor_absent",
            "P_C4_rank_26_at_root_and_specialization_consistent",
            "P_C5_complex_roots_have_rank_27",
            "P_C6_exponent_pairs",
        )
    }
    held_x = {"P_A4_every_pair": True}
    if not verdict_pass(held_a, held_c, held_x):
        failures.append("known-good: the verdict fails with every held prediction true")
    for table in (held_a, held_c, held_x):
        for key in list(table):
            table[key] = False
            if verdict_pass(held_a, held_c, held_x):
                failures.append(f"the verdict passed with {key} false")
            table[key] = True
    wrong = {**ccase, "t0": "1"}  # the quadratic t^2 + 1 / t0^2 of the wrong t0 divides another factor or none
    if quadratic_exponents(wrong) == (0, 1):
        failures.append("the quadratic of the wrong t0 passed the P-C6 exponent test")
    return failures


def main() -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("--out", type=Path)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--time-unit", action="store_true")
    args = ap.parse_args()
    if args.time_unit:
        t = time.perf_counter()
        sel = pair_selection()
        print(f"pair_selection: {len(sel)} pairs in {time.perf_counter() - t:.1f} s")
        t = time.perf_counter()
        row = pair_row(sel[0])
        print(f"pair_row: {row['rank']} {row['dims']} in {time.perf_counter() - t:.2f} s")
        t = time.perf_counter()
        counts, chosen = select_families()
        print(f"select_families: {counts} in {time.perf_counter() - t:.1f} s")
        t = time.perf_counter()
        case = smith_case((next(iter(chosen.values()))[0], Fraction(2), 0))
        print(f"smith_case: rank {case['generic_rank']} in {time.perf_counter() - t:.1f} s")
        return 0
    if args.self_test:
        failures = self_test()
        for line in failures:
            print("FAIL", line)
        print(f"offsheet_mechanism self-test: {len(failures)} failures")
        return 1 if failures else 0
    report = build()
    text = json.dumps(report, indent=1, sort_keys=True) + "\n"
    if args.check:
        same = RESULT.read_text(encoding="utf-8") == text
        print("check:", "bytes equal" if same else "bytes differ")
        return 0 if same and report["pass"] else 1
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k not in ("test_C",)}, indent=1))
    print(json.dumps(report["test_C"]["predictions"], indent=1), json.dumps(report["test_C"]["families_by_unit"]))
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
