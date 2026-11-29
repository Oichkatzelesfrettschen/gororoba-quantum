"""Jets of the zero-product scheme of A_4 and A_5 at two-term and orbit-representative zero pairs, from cd_core.

For x0 y0 = 0 in A_n, the scheme Z = {(x, y) : x y = 0} is cut out by the 2^n bilinear coordinates of the product.
Along an arc x = x0 + t x1 + t^2 x2 + ..., y = y0 + t y1 + ..., the coefficient of t^m in x y is
sum_(i + j = m) x_i y_j, so

    c1 = dmu(x1, y1),                    dmu = [R_(y0) | L_(x0)] acting on (a, b) as a y0 + x0 b,
    c2 = dmu(x2, y2) + x1 y1,
    c3 = dmu(x3, y3) + x1 y2 + x2 y1.

The order of the first nonzero c_m is the valuation jump v(x y) - v(x) - v(y) of the arc over Q((t)). When dmu is
onto, every 1-jet in ker dmu extends to every order (Z is smooth of dimension 2^n there). A nonzero functional lam on
coker dmu gives the second-order obstruction form Q_lam(x1, y1) = lam(x1 y1) on ker dmu; a 1-jet with some
Q_lam != 0 has c2 != 0 for every (x2, y2), so its arcs have jump exactly 2. Fixing a 1-jet makes c2 = c3 = 0 a
linear system in (x2, y2, x3, y3), which decides extension to order 3.

The record decides:

- convention: the cd_core sign table equals the doubling (a, b)(c, d) = (a c - conj(d) b, d a + b conj(c)) on every
  basis pair at n = 4 and 5, (e_1 + e_10)(e_4 - e_15) = 0, and the ordered two-term zero pairs number 336 and 5040;
- classes: the two-term zero pairs grouped by (nullity L_x, nullity R_y), with the type (rank dmu, coker dimension,
  obstruction-form ranks) at the pair and at one generic partner y in ker L_x of its representative;
- nullity12: for every two-term x0 of A_5 with nullity L_x0 = 12, its orbit label from the closure equations of the
  strata-regularity record (split coordinates of the strata record) and its type at four generic partners;
- orbit_reps: the type at two generic partners of each of the twelve orbit representatives of that record;
- point_p: at p = (e_1 + e_18, e_4 - e_23) the type, the types along y = e_4 - e_23 + w / 1000 for generic w in
  ker L_(e_1 + e_18), and extension to order 3 of eight generic 1-jets in ker dmu;
- controls: extension to order 3 at three points where dmu is onto (known-good inputs of the order-3 solver);
- mirror: every nullity-12 two-term y0 with generic partners x0 in its left annihilator;
- all_pairs_A4, all_pairs_A5: rank dmu at every ordered two-term zero pair, by class, and the identity
  dim coker dmu = dim (ker L_x0 n ker R_y0) at each.

A generic partner is a combination of a rational basis of ker L_x with coefficients drawn from the nonzero integers
of [-50, 50] by random.Random(SEED); every draw happens in the parent before the parallel map. Every rank is an exact
Fraction elimination.

--self-test runs four controls, each of which must fail: a sign table with one negated entry (the binding and the
witness), the order-3 system with the x1 y1 term dropped and with the cross terms x1 y2, x2 y1 dropped (in each
case the obstruction at p disappears), and a rank routine that returns one less than the rank.

Usage:
    "$PYTHON" -B -W error docs/evidence/a5-zero-product-jets/zero_product_jets.py --self-test
    "$PYTHON" -B -W error docs/evidence/a5-zero-product-jets/zero_product_jets.py \
        --out docs/evidence/a5-zero-product-jets/result.json
    "$PYTHON" -B -W error docs/evidence/a5-zero-product-jets/zero_product_jets.py --check
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
from collections.abc import Sequence
from fractions import Fraction
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import cd_core  # noqa: E402
import parallel  # noqa: E402

# Value 4 of docs/evidence/anu_qrng/draw-2026-11-28T081947Z.json: the generator state of every generic draw.
SEED = 56305
BOUND = 50
RESULT = HERE / "result.json"
Scalar = int | Fraction
Vec = list[Scalar]
Mat = list[list[Scalar]]

_TABLES: dict[tuple[int, tuple[int, int] | None], list[list[int]]] = {}


def require(ok: bool, message: str) -> None:
    if not ok:
        raise SystemExit(message)


def table(n: int, flip: tuple[int, int] | None = None) -> list[list[int]]:
    """cd_core.cd_sign as a table; flip negates one entry (a self-test mutant)."""
    key = (n, flip)
    if key not in _TABLES:
        dim = 1 << n
        signs = [[cd_core.cd_sign(dim, p, q) for q in range(dim)] for p in range(dim)]
        if flip is not None:
            signs[flip[0]][flip[1]] = -signs[flip[0]][flip[1]]
        _TABLES[key] = signs
    return _TABLES[key]


def mul(n: int, x: Sequence[Scalar], y: Sequence[Scalar], flip: tuple[int, int] | None = None) -> Vec:
    signs = table(n, flip)
    dim = 1 << n
    out: Vec = [0] * dim
    for p in range(dim):
        if x[p]:
            row = signs[p]
            for q in range(dim):
                if y[q]:
                    out[p ^ q] += row[q] * x[p] * y[q]
    return out


def doubling(x: Sequence[Scalar], y: Sequence[Scalar]) -> Vec:
    if len(x) == 1:
        return [x[0] * y[0]]
    h = len(x) // 2
    a, b, c, d = list(x[:h]), list(x[h:]), list(y[:h]), list(y[h:])

    def conj(v: Vec) -> Vec:
        return [v[0], *(-t for t in v[1:])]

    left = [s - t for s, t in zip(doubling(a, c), doubling(conj(d), b), strict=True)]
    right = [s + t for s, t in zip(doubling(d, a), doubling(b, conj(c)), strict=True)]
    return left + right


def unit(dim: int, i: int) -> Vec:
    return [1 if k == i else 0 for k in range(dim)]


def is_zero(v: Sequence[Scalar]) -> bool:
    return all(t == 0 for t in v)


def left_matrix(n: int, x: Sequence[Scalar]) -> Mat:
    dim = 1 << n
    cols = [mul(n, x, unit(dim, q)) for q in range(dim)]
    return [[cols[q][i] for q in range(dim)] for i in range(dim)]


def right_matrix(n: int, y: Sequence[Scalar]) -> Mat:
    dim = 1 << n
    cols = [mul(n, unit(dim, p), y) for p in range(dim)]
    return [[cols[p][i] for p in range(dim)] for i in range(dim)]


def rref(m: Sequence[Sequence[Scalar]]) -> tuple[list[list[Fraction]], list[int]]:
    a = [[Fraction(v) for v in row] for row in m]
    rows = len(a)
    cols = len(a[0]) if a else 0
    pivots: list[int] = []
    r = 0
    for c in range(cols):
        k = next((i for i in range(r, rows) if a[i][c] != 0), None)
        if k is None:
            continue
        a[r], a[k] = a[k], a[r]
        inv = 1 / a[r][c]
        a[r] = [v * inv for v in a[r]]
        for i in range(rows):
            if i != r and a[i][c] != 0:
                f = a[i][c]
                a[i] = [vi - f * vr for vi, vr in zip(a[i], a[r], strict=True)]
        pivots.append(c)
        r += 1
        if r == rows:
            break
    return a[:r], pivots


def rank(m: Sequence[Sequence[Scalar]], offset: int = 0) -> int:
    return len(rref(m)[1]) - offset


def nullspace(m: Sequence[Sequence[Scalar]]) -> list[list[Fraction]]:
    r, pivots = rref(m)
    cols = len(m[0])
    basis = []
    for f in (c for c in range(cols) if c not in pivots):
        v = [Fraction(0)] * cols
        v[f] = Fraction(1)
        for i, c in enumerate(pivots):
            v[c] = -r[i][f]
        basis.append(v)
    return basis


def transpose(m: Sequence[Sequence[Scalar]]) -> Mat:
    return [list(r) for r in zip(*m, strict=True)]


def combine(basis: Sequence[Sequence[Scalar]], coeffs: Sequence[int], length: int) -> Vec:
    out: Vec = [Fraction(0)] * length
    for b, c in zip(basis, coeffs, strict=True):
        for i in range(length):
            out[i] += c * b[i]
    return out


def draw(rng: random.Random, count: int) -> list[int]:
    values = [c for c in range(-BOUND, BOUND + 1) if c]
    return [rng.choice(values) for _ in range(count)]


def dmu_matrix(n: int, x: Sequence[Scalar], y: Sequence[Scalar]) -> Mat:
    lx, ry = left_matrix(n, x), right_matrix(n, y)
    return [ry[i] + lx[i] for i in range(1 << n)]


def point_type(item: tuple[int, Vec, Vec]) -> dict[str, Any]:
    """rank dmu, nullity R_y and the rank of each second-order obstruction form at (x, y)."""
    n, x, y = item
    dim = 1 << n
    require(is_zero(mul(n, x, y)), "point_type: not a zero pair")
    dmu = dmu_matrix(n, x, y)
    coker = nullspace(transpose(dmu))
    ranks: list[int] = []
    grams: list[list[list[Fraction]]] = []
    ker: list[list[Fraction]] = []
    if coker:
        ker = nullspace(dmu)
        prods = {(s, t): mul(n, ker[s][:dim], ker[t][dim:]) for s in range(len(ker)) for t in range(len(ker))}
        for lam in coker:

            def ev(v: Vec, lam: list[Fraction] = lam) -> Fraction:
                return sum((a * b for a, b in zip(lam, v, strict=True)), Fraction(0))

            gram = [[(ev(prods[(s, t)]) + ev(prods[(t, s)])) / 2 for t in range(len(ker))] for s in range(len(ker))]
            ranks.append(rank(gram))
            grams.append(gram)
    pencil = (
        rank([[sum((i + 1) * g[s][t] for i, g in enumerate(grams)) for t in range(len(ker))] for s in range(len(ker))])
        if grams
        else 0
    )
    common = len(nullspace(left_matrix(n, x) + right_matrix(n, y)))
    return {
        "rank_dmu": dim - len(coker),
        "nullity_R_y": dim - rank(right_matrix(n, y)),
        "form_ranks": ranks,
        "pencil_generic_rank": pencil,
        "coker_dim_equals_common_kernel": common == len(coker),
    }


def lifts_to_order3(item: tuple[int, Vec, Vec, Vec, Vec, bool], drop_cross: bool = False) -> bool:
    """Solve c2 = c3 = 0 for (x2, y2, x3, y3); drop_quadratic removes x1 y1 from c2 and drop_cross removes x1 y2
    and x2 y1 from c3 (self-test mutants)."""
    n, x0, y0, x1, y1, drop_quadratic = item
    dim = 1 << n
    zeros: Vec = [0] * dim
    cols: list[Vec] = []
    for i in range(dim):
        cols.append(mul(n, unit(dim, i), y0) + (zeros if drop_cross else mul(n, unit(dim, i), y1)))
    for i in range(dim):
        cols.append(mul(n, x0, unit(dim, i)) + (zeros if drop_cross else mul(n, x1, unit(dim, i))))
    for i in range(dim):
        cols.append(zeros + mul(n, unit(dim, i), y0))
    for i in range(dim):
        cols.append(zeros + mul(n, x0, unit(dim, i)))
    quad: Vec = zeros if drop_quadratic else [-t for t in mul(n, x1, y1)]
    rhs: Vec = quad + zeros
    aug = [[cols[c][r] for c in range(4 * dim)] + [rhs[r]] for r in range(2 * dim)]
    return 4 * dim not in rref(aug)[1]


def lifts_without_cross_terms(item: tuple[int, Vec, Vec, Vec, Vec, bool]) -> bool:
    return lifts_to_order3(item, drop_cross=True)


def octonion_derivation(a: Vec, b: Vec) -> list[list[Scalar]]:
    """Matrix of D_(a,b)(x) = [[a, b], x] - 3 (a, b, x) on the octonions (Schafer, An Introduction to Nonassociative
    Algebras, III.8: the inner derivations of an alternative algebra)."""

    def comm(p: Vec, q: Vec) -> Vec:
        return [s - t for s, t in zip(mul(3, p, q), mul(3, q, p), strict=True)]

    def assoc(p: Vec, q: Vec, r: Vec) -> Vec:
        return [s - t for s, t in zip(mul(3, mul(3, p, q), r), mul(3, p, mul(3, q, r)), strict=True)]

    ab = comm(a, b)
    cols = []
    for i in range(8):
        e = unit(8, i)
        cols.append([s - 3 * t for s, t in zip(comm(ab, e), assoc(a, b, e), strict=True)])
    return [[cols[c][r] for c in range(8)] for r in range(8)]


def apply_block_derivation(d: list[list[Scalar]], x: Sequence[Scalar]) -> Vec:
    """A derivation of the octonions that commutes with conjugation acts on each octonion block of A_5."""
    out: Vec = []
    for blk in range(len(x) // 8):
        part = x[8 * blk : 8 * blk + 8]
        out.extend(sum((d[r][c] * part[c] for c in range(8)), Fraction(0)) for r in range(8))
    return out


def two_terms(n: int) -> list[tuple[tuple[int, int, int], Vec]]:
    dim = 1 << n
    out = []
    for i in range(1, dim):
        for j in range(i + 1, dim):
            for s in (1, -1):
                v: Vec = [0] * dim
                v[i], v[j] = 1, s
                out.append(((i, j, s), v))
    return out


def left_kernel(item: tuple[int, Vec]) -> list[list[Fraction]]:
    n, x = item
    return nullspace(left_matrix(n, x))


def right_kernel(item: tuple[int, Vec]) -> list[list[Fraction]]:
    n, y = item
    return nullspace(right_matrix(n, y))


def left_nullity(item: tuple[int, Vec]) -> int:
    n, x = item
    return (1 << n) - rank(left_matrix(n, x))


def zero_partners(item: tuple[int, int]) -> list[int]:
    n, k = item
    tt = two_terms(n)
    x = tt[k][1]
    return [m for m, (_, y) in enumerate(tt) if is_zero(mul(n, x, y))]


# Split coordinates of the strata record: z_k = y_k + i y_(16 + k) = i^popcount(k) z'_k for k = 1..15, with
# u' = z'_1..z'_7, mu' = z'_8, v' = z'_9..z'_15, and eta = diag(-, -, +, -, +, +, -) on the split octonion module.
ETA = (-1, -1, 1, -1, 1, 1, -1)
Gauss = tuple[int, int]


def gmul(a: Gauss, b: Gauss) -> Gauss:
    return (a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0])


def split_coordinates(y: Sequence[int]) -> list[Gauss]:
    phase = ((1, 0), (0, -1), (-1, 0), (0, 1))  # (-i)^popcount(k)
    return [gmul((y[k], y[16 + k]), phase[bin(k).count("1") % 4]) for k in range(1, 16)]


def orbit_label(y: Sequence[int]) -> str:
    """The open nullity-12 orbit whose closure equations hold at y (VB, V, V^a_+, V^a_-), else "other"."""
    z = split_coordinates(y)
    u, mu, v = z[:7], z[7], z[8:]

    def form(a: Sequence[Gauss], b: Sequence[Gauss]) -> Gauss:
        terms = [gmul(p, q) for p, q in zip(a, b, strict=True)]
        return (
            sum(e * t[0] for e, t in zip(ETA, terms, strict=True)),
            sum(e * t[1] for e, t in zip(ETA, terms, strict=True)),
        )

    zero = (0, 0)
    eu, ev, euv = form(u, u), form(v, v), form(u, v)
    mu2 = gmul(mu, mu)
    q = (eu[0] - mu2[0] - ev[0], eu[1] - mu2[1] - ev[1])
    rank1 = all(gmul(u[i], v[j]) == gmul(u[j], v[i]) for i in range(7) for j in range(i + 1, 7))
    isotropic = eu == zero and ev == zero and euv == zero
    if mu == zero and isotropic and rank1:
        return "VB"
    if mu == zero and list(u) == list(v) and eu != zero:
        return "V^a_+"
    if mu == zero and list(u) == [(-a, -b) for a, b in v] and eu != zero:
        return "V^a_-"
    if mu != zero and rank1 and q == zero:
        return "V"
    return "other"


# Split octonion signs of a5_zero_divisor_strata.SPLIT: (-1)^popcount(p & q) cd_sign(16, p, q) on e'_0 .. e'_7.
SPLIT8 = [[(-1) ** bin(p & q).count("1") * cd_core.cd_sign(16, p, q) for q in range(8)] for p in range(8)]


def null_direction(y: Sequence[int]) -> list[Gauss]:
    z = split_coordinates(y)
    u, v = z[:7], z[8:]
    return list(u) if any(c != (0, 0) for c in u) else list(v)


def vb_pair_invariants(x: Sequence[int], y: Sequence[int]) -> str:
    """(proportional, eta(w_x, w_y) = 0, eta(w_x, conj w_y) = 0) for the null directions of a VB x VB pair."""
    a, b = null_direction(x), null_direction(y)
    prop = all(gmul(a[i], b[j]) == gmul(a[j], b[i]) for i in range(7) for j in range(i + 1, 7))

    def eta(p: Sequence[Gauss], q: Sequence[Gauss]) -> Gauss:
        t = [gmul(s, r) for s, r in zip(p, q, strict=True)]
        return (sum(e * c[0] for e, c in zip(ETA, t, strict=True)), sum(e * c[1] for e, c in zip(ETA, t, strict=True)))

    conj_b = [(c[0], -c[1]) for c in b]
    cross = [(0, 0)] * 8
    for i in range(1, 8):
        for j in range(1, 8):
            if i != j:
                s = SPLIT8[i][j]
                t = gmul(a[i - 1], b[j - 1])
                cross[i ^ j] = (cross[i ^ j][0] + s * t[0], cross[i ^ j][1] + s * t[1])
    cross0 = all(c == (0, 0) for c in cross[1:])
    return f"proportional={prop} eta0={eta(a, b) == (0, 0)} eta_conj0={eta(a, conj_b) == (0, 0)} cross0={cross0}"


def y_from_split(u: dict[int, int], mu: int, v: dict[int, int]) -> list[int]:
    """a5_zero_divisor_strata.y_from_split for an integer split point."""
    zp = [0] * 15
    for j, c in u.items():
        zp[j - 1] += c
    zp[7] = mu
    for j, c in v.items():
        zp[7 + j] += c
    y = [0] * 32
    for k in range(1, 16):
        p = bin(k).count("1") % 4
        y[k] = zp[k - 1] * (1, 0, -1, 0)[p]
        y[16 + k] = zp[k - 1] * (0, 1, 0, -1)[p]
    return y


# REPS of strata_regularity.py: n = e'_1 + e'_3, k = e'_4 + e'_6, A = e'_2 + e'_3.
REPS: dict[str, tuple[dict[int, int], int, dict[int, int]]] = {
    "W8": ({1: 1}, 0, {3: 1}),
    "Ehat": ({1: 3, 2: 1, 3: 1}, 4, {1: 5, 2: 2, 3: 2}),
    "Iso": ({1: 1, 3: 1}, 0, {2: 1, 5: 1}),
    "Xp": ({1: 1, 2: 1, 3: 1}, 0, {1: 1}),
    "Xm": ({1: 1, 2: 1, 3: 1}, 0, {1: -1}),
    "B9": ({1: 1, 3: 1, 4: 2, 6: 2}, 0, {1: 3, 3: 3, 4: 5, 6: 5}),
    "V": ({1: 3}, 4, {1: 5}),
    "VB": ({1: 1, 3: 1}, 0, {}),
    "Vap": ({1: 1}, 0, {1: 1}),
    "Vam": ({1: 1}, 0, {1: -1}),
    "VB_alt1": ({1: 1, 3: 1}, 0, {1: 3, 3: 3}),
    "VB_alt2": ({4: 2, 6: 2}, 0, {4: 5, 6: 5}),
    "Np": ({1: 1, 3: 1}, 0, {1: 1, 3: 1}),
    "Nm": ({1: 1, 3: 1}, 0, {1: -1, 3: -1}),
}


def type_key(t: dict[str, Any]) -> list[Any]:
    return [t["nullity_R_y"], t["rank_dmu"], t["form_ranks"], t["pencil_generic_rank"]]


def pair_rank(item: tuple[int, Vec, Vec]) -> tuple[int, bool]:
    """rank dmu at a zero pair, and whether coker dmu has the dimension of ker L_x n ker R_y."""
    n, x, y = item
    dmu = dmu_matrix(n, x, y)
    r = rank(dmu)
    common = len(nullspace(left_matrix(n, x) + right_matrix(n, y)))
    return r, common == (1 << n) - r


def all_pairs(n: int) -> dict[str, Any]:
    """rank dmu at every ordered two-term zero pair, grouped by the class key of classes()."""
    tt = two_terms(n)
    nullities = parallel.ordered_map(left_nullity, [(n, v) for _, v in tt])
    rnull = parallel.ordered_map(right_nullity, [(n, v) for _, v in tt])
    partner_lists = parallel.ordered_map(zero_partners, [(n, k) for k in range(len(tt))])
    pairs = [(k, m) for k, ps in enumerate(partner_lists) for m in ps]
    results = parallel.ordered_map(pair_rank, [(n, tt[k][1], tt[m][1]) for k, m in pairs])
    ranks: dict[str, list[int]] = {}
    orbit_pairs: dict[str, int] = {}
    vb_pairs: dict[str, int] = {}
    for (k, m), (r, _) in zip(pairs, results, strict=True):
        ranks.setdefault(f"{nullities[k]},{rnull[m]}", []).append(r)
        if n == 5 and nullities[k] == 12 and rnull[m] == 12:
            xi, yi = [int(c) for c in tt[k][1]], [int(c) for c in tt[m][1]]
            tag = f"{orbit_label(xi)} x {orbit_label(yi)} rank {r}"
            orbit_pairs[tag] = orbit_pairs.get(tag, 0) + 1
            if orbit_label(xi) == "VB" and orbit_label(yi) == "VB":
                vtag = f"{vb_pair_invariants(xi, yi)} rank {r}"
                vb_pairs[vtag] = vb_pairs.get(vtag, 0) + 1
    return {
        "orbit_pair_ranks_12_12": dict(sorted(orbit_pairs.items())),
        "vb_pair_invariant_ranks": dict(sorted(vb_pairs.items())),
        "pairs": len(pairs),
        "rank_dmu_by_class": {key: sorted(set(v)) for key, v in sorted(ranks.items())},
        "coker_equals_common_kernel": all(ok for _, ok in results),
    }


def convention() -> dict[str, Any]:
    binds = {}
    for n in (4, 5):
        dim = 1 << n
        binds[f"A{n}"] = all(
            mul(n, unit(dim, p), unit(dim, q)) == doubling(unit(dim, p), unit(dim, q))
            for p in range(dim)
            for q in range(dim)
        )
    x = [0] * 16
    x[1] = x[10] = 1
    y = [0] * 16
    y[4], y[15] = 1, -1
    return {"cd_sign_equals_doubling": binds, "e1_e10_times_e4_m_e15_zero": is_zero(mul(4, x, y))}


def classes(n: int, rng: random.Random) -> dict[str, Any]:
    tt = two_terms(n)
    nullities = parallel.ordered_map(left_nullity, [(n, v) for _, v in tt])
    partner_lists = parallel.ordered_map(zero_partners, [(n, k) for k in range(len(tt))])
    rnull = parallel.ordered_map(right_nullity, [(n, v) for _, v in tt])
    groups: dict[tuple[int, int], list[tuple[int, int]]] = {}
    for k, partners in enumerate(partner_lists):
        for m in partners:
            groups.setdefault((nullities[k], rnull[m]), []).append((k, m))
    keys = sorted(groups)
    reps = [groups[key][0] for key in keys]
    kernels = parallel.ordered_map(left_kernel, [(n, tt[k][1]) for k, _ in reps], min_items=1)
    generic = [combine(ker, draw(rng, len(ker)), 1 << n) for ker in kernels]
    at_pair = parallel.ordered_map(point_type, [(n, tt[k][1], tt[m][1]) for k, m in reps], min_items=1)
    at_generic = parallel.ordered_map(
        point_type, [(n, tt[k][1], g) for (k, _), g in zip(reps, generic, strict=True)], min_items=1
    )
    rows = []
    for key, (k, m), a, g in zip(keys, reps, at_pair, at_generic, strict=True):
        rows.append(
            {
                "nullities": list(key),
                "count": len(groups[key]),
                "representative": [list(tt[k][0]), list(tt[m][0])],
                "type_at_pair": type_key(a),
                "type_at_generic_partner": type_key(g),
            }
        )
    return {"zero_pairs": sum(len(v) for v in groups.values()), "classes": rows}


def right_nullity(item: tuple[int, Vec]) -> int:
    n, y = item
    return (1 << n) - rank(right_matrix(n, y))


def nullity12(rng: random.Random) -> dict[str, Any]:
    tt = two_terms(5)
    nullities = parallel.ordered_map(left_nullity, [(5, v) for _, v in tt])
    chosen = [k for k, nu in enumerate(nullities) if nu == 12]
    kernels = parallel.ordered_map(left_kernel, [(5, tt[k][1]) for k in chosen])
    items = [
        (5, tt[k][1], combine(ker, draw(rng, len(ker)), 32))
        for k, ker in zip(chosen, kernels, strict=True)
        for _ in range(4)
    ]
    types = parallel.ordered_map(point_type, items)
    rows = []
    tally: dict[str, int] = {}
    for idx, k in enumerate(chosen):
        keys = sorted({json.dumps(type_key(t)) for t in types[4 * idx : 4 * idx + 4]})
        label = orbit_label([int(c) for c in tt[k][1]])
        rows.append({"x": list(tt[k][0]), "orbit": label, "types": [json.loads(s) for s in keys]})
        tag = label + " " + "; ".join(keys)
        tally[tag] = tally.get(tag, 0) + 1
    obstructed_iff_vb = all((r["orbit"] == "VB") == any(t[2] for t in r["types"]) for r in rows)
    single_type = all(len(r["types"]) == 1 for r in rows)
    return {"rows": rows, "tally": dict(sorted(tally.items())), "pass": obstructed_iff_vb and single_type}


def mirror(rng: random.Random) -> dict[str, Any]:
    """Every nullity-12 two-term y0 with four generic partners x0 in its left annihilator ker R_(y0)."""
    tt = two_terms(5)
    nullities = parallel.ordered_map(left_nullity, [(5, v) for _, v in tt])
    chosen = [k for k, nu in enumerate(nullities) if nu == 12]
    kernels = parallel.ordered_map(right_kernel, [(5, tt[k][1]) for k in chosen])
    require(all(len(ker) == 12 for ker in kernels), "mirror: a two-term with left nullity 12 has right nullity != 12")
    xs = [combine(ker, draw(rng, len(ker)), 32) for ker in kernels for _ in range(4)]
    items = [(5, x, tt[k][1]) for k, x in zip([k for k in chosen for _ in range(4)], xs, strict=True)]
    types = parallel.ordered_map(point_type, items)
    xnull = parallel.ordered_map(left_nullity, [(5, x) for x in xs])
    tally: dict[str, int] = {}
    ok = True
    for idx, k in enumerate(chosen):
        label = orbit_label([int(c) for c in tt[k][1]])
        keys = sorted({json.dumps(type_key(t)) for t in types[4 * idx : 4 * idx + 4]})
        nulls = sorted(set(xnull[4 * idx : 4 * idx + 4]))
        tag = f"{label} {'; '.join(keys)} left nullity of x0 {nulls}"
        tally[tag] = tally.get(tag, 0) + 1
        obstructed = any(json.loads(s)[2] for s in keys)
        ok = ok and obstructed == (label == "VB") and len(keys) == 1
    return {"tally": dict(sorted(tally.items())), "pass": ok}


def orbit_reps(rng: random.Random) -> dict[str, Any]:
    names = list(REPS)
    points = [y_from_split(*REPS[name]) for name in names]
    kernels = parallel.ordered_map(left_kernel, [(5, p) for p in points], min_items=1)
    items = [
        (5, p, combine(ker, draw(rng, len(ker)), 32)) for p, ker in zip(points, kernels, strict=True) for _ in range(2)
    ]
    types = parallel.ordered_map(point_type, items, min_items=1)
    out: dict[str, dict[str, Any]] = {}
    for i, name in enumerate(names):
        out[name] = {"nullity_L": len(kernels[i]), "types": [type_key(t) for t in types[2 * i : 2 * i + 2]]}
    obstructed = sorted(name for name, r in out.items() if any(t[2] for t in r["types"]))
    labels = {name: orbit_label(points[i]) for i, name in enumerate(names) if name.startswith("VB")}
    support = {name: sum(1 for c in points[i] if c) for i, name in enumerate(names)}
    ok = obstructed == ["VB", "VB_alt1", "VB_alt2"] and all(v == "VB" for v in labels.values())
    return {"representatives": out, "obstructed": obstructed, "vb_labels": labels, "support_size": support, "pass": ok}


def point_p(rng: random.Random, drop_quadratic: bool = False, drop_cross: bool = False) -> dict[str, Any]:
    x0: Vec = [0] * 32
    x0[1] = x0[18] = 1
    y0: Vec = [0] * 32
    y0[4], y0[23] = 1, -1
    ker_l = nullspace(left_matrix(5, x0))
    at_p = point_type((5, x0, y0))
    nearby = [
        [a + Fraction(1, 1000) * b for a, b in zip(y0, combine(ker_l, draw(rng, len(ker_l)), 32), strict=True)]
        for _ in range(3)
    ]
    limit = parallel.ordered_map(point_type, [(5, x0, y) for y in nearby], min_items=1)
    ker = nullspace(dmu_matrix(5, x0, y0))
    jets = [combine(ker, draw(rng, len(ker)), 64) for _ in range(8)]
    solver = lifts_without_cross_terms if drop_cross else lifts_to_order3
    lifts = parallel.ordered_map(solver, [(5, x0, y0, j[:32], j[32:], drop_quadratic) for j in jets], min_items=1)
    ker_r = nullspace(right_matrix(5, y0))
    zero32: Vec = [0] * 32
    known_good = lifts_to_order3((5, x0, y0, combine(ker_r, draw(rng, len(ker_r)), 32), zero32, False))
    derivations = [(a, b, octonion_derivation(unit(8, a), unit(8, b))) for a in range(1, 8) for b in range(a + 1, 8)]
    deriv = derivations[0][2]
    leibniz = all(
        apply_block_derivation(deriv, mul(5, unit(32, i), unit(32, j)))
        == [
            s + t
            for s, t in zip(
                mul(5, apply_block_derivation(deriv, unit(32, i)), unit(32, j)),
                mul(5, unit(32, i), apply_block_derivation(deriv, unit(32, j))),
                strict=True,
            )
        ]
        for i in range(32)
        for j in range(32)
    )
    jets_d = [(a, b, apply_block_derivation(d, x0), apply_block_derivation(d, y0)) for a, b, d in derivations]
    nonzero = [(a, b) for a, b, dx, dy in jets_d if not is_zero(mul(5, dx, dy))]
    lifted = parallel.ordered_map(lifts_to_order3, [(5, x0, y0, dx, dy, False) for _, _, dx, dy in jets_d], min_items=1)
    derivation_jet_quadratic_nonzero = bool(nonzero)
    derivation_jet_lifts = all(lifted)
    ok = (
        known_good
        and leibniz
        and derivation_jet_quadratic_nonzero
        and derivation_jet_lifts
        and all(t["pencil_generic_rank"] == 4 for t in limit)
        and at_p["rank_dmu"] == 28
        and all(r == 0 for r in at_p["form_ranks"])
        and all(t["rank_dmu"] == 30 and t["form_ranks"] == [4, 4] for t in limit)
        and not any(lifts)
    )
    return {
        "type_at_p": type_key(at_p),
        "types_near_p": [type_key(t) for t in limit],
        "lifts_to_order3": lifts,
        "known_good_jet_lifts": known_good,
        "derivation_is_leibniz_on_basis": leibniz,
        "derivation_jet_x1y1_nonzero": derivation_jet_quadratic_nonzero,
        "derivations_with_x1y1_nonzero": [list(t) for t in nonzero],
        "derivation_jet_lifts": derivation_jet_lifts,
        "pass": ok,
    }


def controls(rng: random.Random) -> dict[str, Any]:
    cases = []
    for n, xs, ys in ((4, (1, 10, 1), (4, 15, -1)), (5, (1, 26, 1), (2, 25, 1))):
        dim = 1 << n
        x: Vec = [0] * dim
        x[xs[0]], x[xs[1]] = 1, xs[2]
        y: Vec = [0] * dim
        y[ys[0]], y[ys[1]] = 1, ys[2]
        cases.append((n, x, y))
    x5: Vec = [0] * 32
    x5[8], x5[25] = 1, 1
    ker5 = nullspace(left_matrix(5, x5))
    cases.append((5, x5, combine(ker5, draw(rng, len(ker5)), 32)))
    items = []
    for n, x, y in cases:
        ker = nullspace(dmu_matrix(n, x, y))
        require(len(ker) == 1 << n, "control point is not a point where dmu is onto")
        for _ in range(4):
            j = combine(ker, draw(rng, len(ker)), 2 << n)
            items.append((n, x, y, j[: 1 << n], j[1 << n :], False))
    lifts = parallel.ordered_map(lifts_to_order3, items, min_items=1)
    return {"lifts_to_order3": lifts, "pass": all(lifts)}


def build() -> dict[str, Any]:
    rng = random.Random(SEED)
    report: dict[str, Any] = {"seed": SEED, "coefficient_bound": BOUND}
    report["convention"] = convention()
    report["A4"] = classes(4, rng)
    report["A5"] = classes(5, rng)
    report["A4"]["pass"] = report["A4"]["zero_pairs"] == 336 and all(
        r["type_at_pair"][1] == 16 and r["type_at_generic_partner"][1] == 16 for r in report["A4"]["classes"]
    )
    report["A5"]["pass"] = report["A5"]["zero_pairs"] == 5040 and [
        (r["nullities"], r["type_at_pair"][1], r["type_at_generic_partner"][1]) for r in report["A5"]["classes"]
    ] == [([4, 4], 32, 32), ([4, 12], 32, 32), ([8, 8], 32, 32), ([12, 4], 32, 32), ([12, 12], 28, 30)]
    report["nullity12"] = nullity12(rng)
    report["orbit_reps"] = orbit_reps(rng)
    report["point_p"] = point_p(rng)
    report["controls"] = controls(rng)
    report["mirror"] = mirror(rng)
    report["all_pairs_A4"] = all_pairs(4)
    report["all_pairs_A5"] = all_pairs(5)
    report["all_pairs_A4"]["pass"] = (
        report["all_pairs_A4"]["rank_dmu_by_class"] == {"4,4": [16]}
        and report["all_pairs_A4"]["coker_equals_common_kernel"]
    )
    report["all_pairs_A5"]["pass"] = report["all_pairs_A5"]["coker_equals_common_kernel"] and report["all_pairs_A5"][
        "rank_dmu_by_class"
    ] == {"12,12": [24, 26, 28, 32], "12,4": [32], "4,12": [32], "4,4": [32], "8,8": [32]}
    report["script_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    return report


def self_test() -> list[str]:
    failures = []
    x = [0] * 16
    x[1] = x[10] = 1
    y = [0] * 16
    y[4], y[15] = 1, -1
    if is_zero(mul(4, x, y, flip=(1, 4))):
        failures.append("a negated sign table entry kept the zero product")
    p = point_p(random.Random(SEED), drop_quadratic=True)
    if not any(p["lifts_to_order3"]):
        failures.append("the order-3 system without x1 y1 still reports the obstruction at p")
    q = point_p(random.Random(SEED), drop_cross=True)
    if not all(q["lifts_to_order3"]):
        failures.append("the order-3 system without the cross terms still reports an obstruction at p")
    if rank([[1, 0], [0, 1]], offset=1) == 2:
        failures.append("a rank routine off by one passed the identity check")
    return failures


def main() -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("--out", type=Path)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        failures = self_test()
        for line in failures:
            print("FAIL", line)
        print(f"zero_product_jets self-test: {4 - len(failures)} of 4 controls behaved as required")
        return 1 if failures else 0
    report = build()
    text = json.dumps(report, indent=1, sort_keys=True) + "\n"
    failed = [k for k, v in report.items() if isinstance(v, dict) and v.get("pass") is False]
    if (
        not all(report["convention"]["cd_sign_equals_doubling"].values())
        or not report["convention"]["e1_e10_times_e4_m_e15_zero"]
    ):
        failed.append("convention")
    if args.check:
        same = RESULT.read_text(encoding="utf-8") == text
        print("check:", "bytes equal" if same else "bytes differ")
        return 0 if same and not failed else 1
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    print(json.dumps(report["nullity12"]["tally"], indent=1))
    print("failed:", ", ".join(failed) or "none")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
