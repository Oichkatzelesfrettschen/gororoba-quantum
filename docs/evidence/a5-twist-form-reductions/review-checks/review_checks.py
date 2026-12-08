#!/usr/bin/env python3
"""Exact checks of the proofs in ../proofs.md: forms without symmetry, Hermitian forms, slice compression.

Usage: python review_checks.py SRC_ROOT OUT_JSON
SRC_ROOT holds scripts/ and gororoba_quantum/ of the a5-twist-form-reductions branch; only the twist
definitions and cd_core.cd_sign (for a cross-check) are taken from it. Signs come from an independent
doubling recursion. Every rank is exact over Q except where 'mod p' is stated (p = 2^61 - 1; a nullity
mod p bounds the nullity over Q from above).
"""

from __future__ import annotations

import json
import random
import sys
import time
from fractions import Fraction as Fr
from functools import lru_cache
from pathlib import Path

from flint import fmpq, fmpq_mat, fmpz_mat, nmod_mat

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "scripts"))
import a5_twist_invariants as ti  # noqa: E402
import a5_twist_moments as tm  # noqa: E402

import cd_core  # noqa: E402
from parallel import ordered_map  # noqa: E402

PRIME = (1 << 61) - 1
OUT: dict = {}
FAIL: list = []


# Every random twist is drawn before any rank case maps, from QRNG seeds:
# docs/evidence/anu_qrng/draw-2026-11-30T214535Z.json, indices 22 (real) and 23 (complex); indices 20
# (K2 block identities) and 21 (C5 random off-blocks) of the same draw seed the two section draws.
def _draw_real_twists():
    rng = random.Random(56175)
    out = {}
    for n in (4, 8, 16, 32):
        m = n - 1
        for name in ("random_a", "random_b", "random_singular"):
            out[(name, n)] = [[Fr(rng.randint(-9, 9), rng.randint(1, 7)) for _ in range(m)] for _ in range(m)]
    return out


def _draw_complex_twists():
    rng = random.Random(20016)
    out = {}
    for n in (4, 8, 16, 32):
        m = n - 1
        for name in ("rand_c", "rand_r", "rand_herm"):
            re = [[Fr(rng.randint(-6, 6), rng.randint(1, 5)) for _ in range(m)] for _ in range(m)]
            im = [[Fr(rng.randint(-6, 6), rng.randint(1, 5)) for _ in range(m)] for _ in range(m)]
            out[(name, n)] = (re, im)
    return out


RANDOM_REAL = _draw_real_twists()
RANDOM_COMPLEX = _draw_complex_twists()


def need(cond: bool, msg: str) -> None:
    if not cond:
        FAIL.append(msg)


@lru_cache(None)
def s(n: int, i: int, j: int) -> int:
    """e_i e_j = s e_(i xor j) by (a, b)(c, d) = (ac - d* b, da + b c*)."""
    if n == 1:
        return 1
    h = n // 2
    if i < h and j < h:
        return s(h, i, j)
    if i < h:
        return s(h, j - h, i)
    if j < h:
        return (1 if j == 0 else -1) * s(h, i - h, j)
    d, b = j - h, i - h
    return -(1 if d == 0 else -1) * s(h, d, b)


def zeros(r, c):
    return [[Fr(0)] * c for _ in range(r)]


def eye(m, t=1):
    z = zeros(m, m)
    for a in range(m):
        z[a][a] = Fr(t)
    return z


def mm(a, b):
    bt = list(zip(*b, strict=True))
    return [[sum((x * y for x, y in zip(row, col, strict=True)), Fr(0)) for col in bt] for row in a]


def tr(a):
    return [list(r) for r in zip(*a, strict=True)]


def add(a, b, c=1):
    return [[x + c * y for x, y in zip(ra, rb, strict=True)] for ra, rb in zip(a, b, strict=True)]


def scal(a, c):
    return [[c * x for x in r] for r in a]


def A(n, i):
    """A_(e_i) on the pure units e_1..e_(n-1)."""
    m = n - 1
    z = zeros(m, m)
    for j in range(1, n):
        if j != i:
            z[(i ^ j) - 1][j - 1] = Fr(s(n, i, j))
    return z


def Avec(n, x):
    m = n - 1
    z = zeros(m, m)
    for i in range(1, n):
        if x[i - 1]:
            z = add(z, A(n, i), x[i - 1])
    return z


def L(n, i, q):
    """[[0, -u^T], [u, Q A_u]] for u = e_i."""
    z = zeros(n, n)
    z[0][i] = Fr(-1)
    z[i][0] = Fr(1)
    qa = mm(q, A(n, i))
    for r in range(1, n):
        for c in range(1, n):
            z[r][c] = qa[r - 1][c - 1]
    return z


def rank_q(rows):
    if not rows:
        return 0
    d = 1
    for r in rows:
        for x in r:
            d = d * x.denominator // __import__("math").gcd(d, x.denominator)
    return fmpz_mat([[int(x * d) for x in r] for r in rows]).rank()


def modp(x: Fr) -> int:
    return (x.numerator % PRIME) * pow(x.denominator % PRIME, -1, PRIME) % PRIME


def nullity_iter_modp(basis_vecs, maps):
    """Nullity of the intersection of kernels of linear maps on span(basis) mod p.
    basis_vecs: list of parameter objects; maps: list of functions param -> flat list of Fr."""
    d = len(basis_vecs)
    images = [[f(b) for b in basis_vecs] for f in maps]
    k = nmod_mat(d, d, [int(a == b) for a in range(d) for b in range(d)], PRIME)
    for img in images:
        rows = len(img[0])
        mat = nmod_mat(rows, d, [modp(img[c][r]) for r in range(rows) for c in range(d)], PRIME)
        cur = mat * k
        ns, nul = cur.nullspace()
        if nul == 0:
            return 0
        sub = nmod_mat(k.ncols(), nul, [int(ns[r, c]) for r in range(k.ncols()) for c in range(nul)], PRIME)
        k = k * sub
    return k.ncols()


def nullity_exact(basis_vecs, maps):
    cols = [[x for f in maps for x in f(b)] for b in basis_vecs]
    rows = [list(r) for r in zip(*cols, strict=True)]
    return len(basis_vecs) - rank_q(rows)


def flat(m):
    return [x for r in m for x in r]


# ---------- the twists ----------
def twist(name, n):
    m = n - 1
    if name.startswith("scalar:"):
        return eye(m, Fr(name.split(":")[1]))
    if name.startswith("recip:"):
        mu = Fr(name.split(":")[1])
        q = eye(m, 1 / mu)
        q[0][0] = mu
        return q
    if name.startswith("recip_axis:"):
        mu = Fr(name.split(":")[1])
        b = [Fr(1, 3), Fr(2, 3), Fr(2, 3)] + [Fr(0)] * (m - 3)
        return [[mu * b[r] * b[c] + (1 / mu) * ((r == c) - b[r] * b[c]) for c in range(m)] for r in range(m)]
    if name == "three_value":
        return [[Fr(2) if r == c == 0 else Fr(1, r + 1) if r == c else Fr(0) for c in range(m)] for r in range(m)]
    if name in ("nonsym_a", "nonsym_b"):
        q = eye(m, Fr(1, 2))
        q[0][0] = Fr(2)
        if name == "nonsym_a":
            q[1][2] = Fr(1)
        else:
            q[0][1] = Fr(1)
        return q
    if name == "rank_one":
        q = zeros(m, m)
        q[0][0] = Fr(1)
        return q
    if name == "shear":
        q = eye(m)
        q[1][2] = Fr(1)
        return q
    if name == "rotation":
        q = eye(m)
        q[1][1] = q[2][2] = Fr(0)
        q[1][2], q[2][1] = Fr(-1), Fr(1)
        return q
    if name.startswith("random"):
        q = [row[:] for row in RANDOM_REAL[(name, n)]]
        if name == "random_singular":
            for r in range(m):
                q[r][m - 1] = Fr(0)
        return q
    if name in ("q1", "q2", "q3", "q4", "qind"):
        if name == "qind":
            import a5_twist_invariant_form as tf

            return tf.twist("qind", n)
        return tm.twist_matrix(name)
    if name in ("tridiagonal", "two_value_half", "indefinite_half"):
        return ti.twist(name, n)
    raise SystemExit(name)


def recip_b(n, mu, sv, tv):
    den = sv * sv + tv * tv + 1
    b = [2 * sv / den, 2 * tv / den, (sv * sv + tv * tv - 1) / den] + [Fr(0)] * (n - 4)
    m = n - 1
    return [[mu * b[r] * b[c] + (1 / mu) * ((r == c) - b[r] * b[c]) for c in range(m)] for r in range(m)], b


def phi(n, a, b, c):  # <e_a, A_b e_c>
    return s(n, b, c) if (b != c and (b ^ c) == a) else 0


def dot(a, b):
    return sum((s_ * t_ for s_, t_ in zip(a, b, strict=True)), Fr(0))


def mv(M_, a):
    return [dot(r, a) for r in M_]


if __name__ == "__main__":
    t0 = time.time()


def section(name):
    print(f"[{time.time() - t0:7.1f}s] {name}", flush=True)
    OUT[name] = {}
    return OUT[name]


# ---------- K0: sign table ----------
if __name__ == "__main__":
    sec = section("K0_signs")
    for k in range(1, 6):
        n = 1 << k
        agree = all(s(n, i, j) == cd_core.cd_sign(n, i, j) for i in range(n) for j in range(n))
        sec[f"k{k}_agrees_cd_core"] = agree
        need(agree, f"K0 k={k}")
    for k in range(2, 9):
        n = 1 << k
        ok = all(s(n, i, j) == -s(n, j, i) for i in range(1, n) for j in range(1, n) if i != j)
        ok2 = all(s(n, i, i) == -1 for i in range(1, n))
        sec[f"k{k}_anticommute_and_square"] = ok and ok2
        need(ok and ok2, f"K0b k={k}")

    # ---------- K1: A_i^2 = -(I - e_i e_i^T), phi antisymmetric ----------
    sec = section("K1_basis_identities")
    for k in range(2, 9):
        n = 1 << k
        ok = all(s(n, i, j) * s(n, i, i ^ j) == -1 for i in range(1, n) for j in range(1, n) if j != i)
        sec[f"k{k}_Ai_squared"] = ok
        need(ok, f"K1 Ai^2 k={k}")
    for k in range(2, 7):
        n = 1 << k
        ok = all(
            phi(n, a, b, c) == -phi(n, b, a, c) == -phi(n, a, c, b)
            for a in range(1, n)
            for b in range(1, n)
            for c in range(1, n)
        )
        sec[f"k{k}_phi_antisymmetric"] = ok
        need(ok, f"K1 phi k={k}")
    # k = 2: A_x A_p = p x^T - (p.x) I on basis pairs
    n = 4
    ok = True
    for a in range(1, 4):
        for b in range(1, 4):
            lhs = mm(A(n, a), A(n, b))
            rhs = [
                [Fr(int(r == b - 1 and c == a - 1)) - Fr(int(a == b)) * (r == c) for c in range(3)] for r in range(3)
            ]
            ok &= lhs == rhs
    OUT["K1_basis_identities"]["k2_AxAp_identity"] = ok
    need(ok, "K1 k2 identity")

    # ---------- K2: block identities of the general equation (N1) ----------
    sec = section("K2_block_identities")
    rng = random.Random(30465)  # draw-2026-11-30T214535Z.json index 20
    for k in (3, 4, 5):
        n = 1 << k
        m = n - 1
        rf = lambda: Fr(rng.randint(-5, 5), rng.randint(1, 4))  # noqa: E731
        q = [[rf() for _ in range(m)] for _ in range(m)]
        mval = rf()
        p = [rf() for _ in range(m)]
        qv = [rf() for _ in range(m)]
        N = [[rf() for _ in range(m)] for _ in range(m)]
        ui = rng.randrange(1, n)
        u = [Fr(int(a == ui - 1)) for a in range(m)]
        Mg = zeros(n, n)
        Mg[0][0] = mval
        for a in range(m):
            Mg[0][a + 1] = p[a]
            Mg[a + 1][0] = qv[a]
            for b in range(m):
                Mg[a + 1][b + 1] = N[a][b]
        Lu = L(n, ui, q)
        res = add(mm(tr(Lu), Mg), mm(Mg, Lu))
        Au = A(n, ui)
        qt = tr(q)
        col = lambda v: [[x] for x in v]  # noqa: E731
        row = lambda v: [list(v)]  # noqa: E731
        b00 = sum((uu * (a + b) for uu, a, b in zip(u, qv, p, strict=True)), Fr(0))
        b01 = add(add(mm(row(u), N), row(u), -mval), mm(mm(row(p), q), Au))
        b10 = add(add(scal(col(u), -mval), mm(mm(Au, qt), col(qv)), -1), mm(N, col(u)))
        b11 = add(
            add(add(scal(mm(col(u), row(p)), -1), mm(mm(Au, qt), N), -1), mm(col(qv), row(u)), -1), mm(mm(N, q), Au)
        )
        ok = (
            res[0][0] == b00
            and res[0][1:] == b01[0]
            and [r[0] for r in res[1:]] == [r[0] for r in b10]
            and [r[1:] for r in res[1:]] == b11
        )
        # derived M with q = -p, N = m I + A_w
        w = [sum((qt[a][c] * p[c] for c in range(m)), Fr(0)) for a in range(m)]
        Aw = Avec(n, w)
        Md = zeros(n, n)
        Md[0][0] = mval
        for a in range(m):
            Md[0][a + 1] = p[a]
            Md[a + 1][0] = -p[a]
            for b in range(m):
                Md[a + 1][b + 1] = mval * (a == b) + Aw[a][b]
        resd = add(mm(tr(Lu), Md), mm(Md, Lu))
        sym = add(mm(q, Au), mm(Au, qt), -1)
        E = add(add(add(mm(mm(Aw, q), Au), mm(mm(Au, qt), Aw), -1), mm(col(u), row(p)), -1), mm(col(p), row(u)))
        ok2 = (
            resd[0] == [Fr(0)] * n
            and all(r[0] == 0 for r in resd)
            and [r[1:] for r in resd[1:]] == add(scal(sym, mval), E)
            and E == scal(tr(E), -1)
            and sym == tr(sym)
        )
        # e, g, t identities at random x, v with R = Q^T A_w
        R = mm(qt, Aw)
        x = [rf() for _ in range(m)]
        v = [rf() for _ in range(m)]

        def tf_(x_, v_, n=n, R=R, p=p, m=m):
            a1 = mv(Avec(n, x_), mv(R, v_))
            return [a1[i] - dot(x_, v_) * p[i] + dot(p, x_) * v_[i] for i in range(m)]

        def e(x_, v_, n=n, R=R, p=p, m=m):
            a1 = mv(Avec(n, x_), mv(R, v_))
            a2 = mv(Avec(n, v_), mv(R, x_))
            return [a1[i] - a2[i] - dot(p, v_) * x_[i] + dot(p, x_) * v_[i] for i in range(m)]

        g = lambda x_: tf_(x_, x_)  # noqa: E731
        Eu_xv = dot(x, mv(E, v))
        xv = [a + b for a, b in zip(x, v, strict=True)]
        ok3 = (
            Eu_xv == dot(u, e(x, v))
            and dot(g(x), v) == dot(e(x, v), x)
            and e(x, v) == [a - b for a, b in zip(tf_(x, v), tf_(v, x), strict=True)]
            and [2 * a for a in tf_(x, v)]
            == [a + b - c - d for a, b, c, d in zip(e(x, v), g(xv), g(x), g(v), strict=True)]
        )
        nonzero = any(any(r) for r in E) and any(e(x, v)) and any(g(x)) and any(tf_(x, v))
        sec[f"k{k}"] = {"general_blocks": ok, "derived_split": ok2, "e_g_t": ok3, "terms_nonzero": nonzero}
        need(ok and ok2 and ok3 and nonzero, f"K2 k={k}")

    # ---------- K3: combinatorial lemmas ----------
    sec = section("K3_combinatorics")
    for k in range(3, 10):
        n = 1 << k
        ok = all(
            any(ip not in (j, i, i ^ j) and ip != 0 for ip in range(1, n))
            for j in range(1, n)
            for i in range(1, n)
            if i != j
        )
        sec[f"k{k}_disjoint_column_supports"] = ok
        need(ok, f"K3 k={k}")
    n = 4
    OUT["K3_combinatorics"]["k2_no_disjoint_pair"] = all(
        not any(ip not in (j, i, i ^ j) for ip in range(1, n)) for j in range(1, n) for i in range(1, n) if i != j
    )


def witness(n, m_):
    h = n // 2
    if m_ < h:
        return m_ + h, (1 if m_ != 1 else 2)
    if m_ > h:
        mp = m_ - h
        return mp, (1 if mp != 1 else 2)
    return 1, 2


if __name__ == "__main__":
    for k in range(3, 10):
        n = 1 << k
        ok = True
        for m_ in range(1, n):
            i, j = witness(n, m_)
            conds = j not in (i, m_, m_ ^ i) and (i ^ j) != m_ and (m_ ^ j) != i and i != m_ and i != 0
            left = s(n, i, j) * s(n, m_, i ^ j)  # e_m (e_i e_j)
            right = s(n, m_, j) * s(n, i, m_ ^ j)  # e_i (e_m e_j)
            ok &= conds and left == -right and (m_ ^ i ^ j) != 0
        sec[f"k{k}_doubling_witness_every_m"] = ok
        need(ok, f"K3 witness k={k}")
    for k in range(3, 6):
        n = 1 << k
        ok = True
        for m_ in range(1, n):
            i, j = witness(n, m_)
            ok &= cd_core.cd_sign(n, i, j) * cd_core.cd_sign(n, m_, i ^ j) == -cd_core.cd_sign(
                n, m_, j
            ) * cd_core.cd_sign(n, i, m_ ^ j)
        sec[f"k{k}_witness_in_cd_core"] = ok
        need(ok, f"K3 witness cd_core k={k}")

    # ---------- K4: dimensions F, S, G ----------
    sec = section("K4_dimensions")


def dim_S(n, q):
    m = n - 1
    qt = tr(q)
    cols = []
    As = [A(n, a) for a in range(1, n)]
    for b in range(m):
        w = [qt[r][b] for r in range(m)]
        R = mm(qt, Avec(n, w))
        colv = []
        for a in range(m):
            Z = mm(As[a], R)
            for r in range(m):
                for c in range(m):
                    Z[r][c] -= Fr(int(r == b and c == a))
                    if r == c and a == b:
                        Z[r][c] += 1
            colv.extend(flat(Z))
        cols.append(colv)
    return m - rank_q([list(r) for r in zip(*cols, strict=True)])


def op_entries(n, terms):
    """Sparse entries of sum coef * (X kron I) or coef * (I kron X) on row-major vec(M), n^2 x n^2."""
    ent = {}
    for kind, X, coef in terms:
        for a in range(n):
            for b in range(n):
                x = X[a][b]
                if not x:
                    continue
                for c in range(n):
                    key = (a * n + c, b * n + c) if kind == "L" else (c * n + a, c * n + b)
                    ent[key] = ent.get(key, Fr(0)) + coef * x
    return ent


def sym_param(n, skew=False):
    """Columns: vec of E_ab + E_ba (a <= b), or E_ab - E_ba (a < b)."""
    cols = []
    for a in range(n):
        for b in range(a, n):
            if skew and a == b:
                continue
            ent = {a * n + b: Fr(1)}
            if a != b:
                ent[b * n + a] = Fr(-1) if skew else Fr(1)
            elif not skew:
                ent[a * n + a] = Fr(2)
            cols.append(ent)
    return cols


def dense(rows, cols, ent, mode):
    if mode == "p":
        flatv = [0] * (rows * cols)
        for (r, c), v in ent.items():
            flatv[r * cols + c] = modp(v)
        return nmod_mat(rows, cols, flatv, PRIME)
    return ent


def nullity(blocks_list, param_cols, n2, mode):
    """blocks_list: per unit, list of (row_offset, sparse n2 x n2 entries applied to the parameter vector
    split as [first n2 | second n2] or single). param_cols: list of sparse column vectors of length P."""
    plen = max(max(e) for e in param_cols if e) + 1
    plen = n2 if plen <= n2 else 2 * n2
    d = len(param_cols)
    if mode == "q":
        rows = []
        for ops in blocks_list:
            for _off_rows, ent in ops:
                # ent maps (row, col over plen) -> value; apply to every parameter column
                byrow = {}
                for (r, c), v in ent.items():
                    byrow.setdefault(r, []).append((c, v))
                for items in byrow.values():
                    rowv = [sum((v * pc.get(c, 0) for c, v in items), Fr(0)) for pc in param_cols]
                    if any(rowv):
                        rows.append(rowv)
        return d - rank_q(rows)
    flatp = [0] * (plen * d)
    for j, pc in enumerate(param_cols):
        for r, v in pc.items():
            flatp[r * d + j] = modp(v)
    K = nmod_mat(plen, d, flatp, PRIME)
    for ops in blocks_list:
        mats = []
        for _off_rows, ent in ops:
            flatv = [0] * (n2 * plen)
            for (r, c), v in ent.items():
                flatv[r * plen + c] = (flatv[r * plen + c] + modp(v)) % PRIME
            mats.append(nmod_mat(n2, plen, flatv, PRIME))
        cur_rows = sum(m_.nrows() for m_ in mats)
        stacked = [int(m_[r, c]) for m_ in mats for r in range(m_.nrows()) for c in range(plen)]
        T = nmod_mat(cur_rows, plen, stacked, PRIME)
        ns, nul = (T * K).nullspace()
        if nul == 0:
            return 0
        K = K * nmod_mat(K.ncols(), nul, [int(ns[r, c]) for r in range(K.ncols()) for c in range(nul)], PRIME)
    return K.ncols()


def real_ops(n, q):
    """Per unit: the map M -> L^T M + M L as one sparse block."""
    out = []
    for u in range(1, n):
        Lu = L(n, u, q)
        out.append([(0, op_entries(n, [("L", tr(Lu), Fr(1)), ("R", tr(Lu), Fr(1))]))])
    return out


def dims_FG(n, q, mode):
    n2 = n * n
    ops = real_ops(n, q)
    full = [{i: Fr(1)} for i in range(n2)]
    return nullity(ops, sym_param(n), n2, mode), nullity(ops, full, n2, mode)


def k4_case(item):
    k, name = item
    n = 1 << k
    q = twist(name, n)
    dF, dG = dims_FG(n, q, "q" if k <= 4 else "p")
    scalar = all(q[r][c] == (q[0][0] if r == c else 0) for r in range(n - 1) for c in range(n - 1))
    return dim_S(n, q), dF, dG, scalar


if __name__ == "__main__":
    SETS = {
        2: [
            "scalar:1",
            "scalar:-1",
            "scalar:0",
            "scalar:1/2",
            "scalar:2",
            "recip:2",
            "recip:-3",
            "recip_axis:5/7",
            "three_value",
            "nonsym_a",
            "nonsym_b",
            "random_a",
            "random_b",
            "rank_one",
            "random_singular",
        ],
        3: [
            "scalar:0",
            "scalar:1/2",
            "scalar:1",
            "scalar:-1",
            "scalar:2",
            "recip:2",
            "recip:-3",
            "recip_axis:2",
            "random_a",
            "random_b",
            "rank_one",
            "shear",
            "rotation",
            "random_singular",
        ],
    }
    SETS[4] = SETS[3]
    SETS[5] = SETS[3] + ["q1", "q2", "q3", "q4", "qind"]
    cases4 = [(k, name) for k in (2, 3, 4, 5) for name in SETS[k]]
    found4 = dict(zip(cases4, ordered_map(k4_case, cases4, min_items=1), strict=True))
    for k in (2, 3, 4, 5):
        n = 1 << k
        res = {}
        for name in SETS[k]:
            dS, dF, dG, scalar = found4[(k, name)]
            how = "exact" if k <= 4 else "mod p upper bound"
            if k == 2:
                expS = 3 if name in ("scalar:1", "scalar:-1") else 1 if name.startswith("recip") else 0
            else:
                expS = 0
            expF = 1 if scalar else 0
            res[name] = {"dim_F": dF, "dim_S": dS, "dim_G": dG, "method_F_G": how}
            need(dS == expS and dF == expF and dG == dF + dS, f"K4 k={k} {name}: F={dF} S={dS} G={dG}")
        sec[f"k{k}"] = res
    # k = 2 family on rational unit axes, and a near-family control
    fam = {}
    for mu, sv, tv in ((Fr(3), Fr(1, 2), Fr(2)), (Fr(-2, 5), Fr(3), Fr(-1, 3)), (Fr(7), Fr(0), Fr(5, 2))):
        q, b = recip_b(4, mu, sv, tv)
        fam[str((mu, sv, tv))] = dim_S(4, q)
        need(fam[str((mu, sv, tv))] == 1, "K4 family")
        q2 = [r[:] for r in q]
        q2[0][1] += Fr(1, 11)
        fam[str((mu, sv, tv)) + "+E12/11"] = dim_S(4, q2)
        need(fam[str((mu, sv, tv)) + "+E12/11"] == 0, "K4 family control")
    sec["k2_family_rational_axes"] = fam

    # ---------- K5: Hermitian forms (Part 2) ----------
    sec = section("K5_hermitian")


def cmm(a, b):  # complex matrices as (re, im)
    return (add(mm(a[0], b[0]), mm(a[1], b[1]), -1), add(mm(a[0], b[1]), mm(a[1], b[0])))


def cadj(a):
    return (tr(a[0]), scal(tr(a[1]), -1))


def cL(n, i, Qc):
    Au = A(n, i)
    re, im = zeros(n, n), zeros(n, n)
    re[0][i], re[i][0] = Fr(-1), Fr(1)
    qa = (mm(Qc[0], Au), mm(Qc[1], Au))
    for r in range(1, n):
        for c in range(1, n):
            re[r][c], im[r][c] = qa[0][r - 1][c - 1], qa[1][r - 1][c - 1]
    return (re, im)


def h_ops(n, Qc, transpose=False):
    """Per unit: rows [Re; Im] of La M + M L for M = Mr + i Mi, parameters [vec Mr | vec Mi] (2 n^2).
    La is L^* (or L^T for the control)."""
    n2 = n * n
    out = []
    for u in range(1, n):
        Lr, Li = cL(n, u, Qc)
        ar, ai = tr(Lr), (tr(Li) if transpose else scal(tr(Li), -1))  # La = ar + i ai
        # Re = ar Mr - ai Mi + Mr Lr - Mi Li ; Im = ar Mi + ai Mr + Mr Li + Mi Lr
        ent = {}

        def put(rowoff, coloff, terms, ent=ent):
            for (r, c), v in op_entries(n, terms).items():
                key = (r + rowoff, c + coloff)
                ent[key] = ent.get(key, Fr(0)) + v

        put(0, 0, [("L", ar, Fr(1)), ("R", tr(Lr), Fr(1))])
        put(0, n2, [("L", ai, Fr(-1)), ("R", tr(Li), Fr(-1))])
        put(n2, 0, [("L", ai, Fr(1)), ("R", tr(Li), Fr(1))])
        put(n2, n2, [("L", ar, Fr(1)), ("R", tr(Lr), Fr(1))])
        out.append(ent)
    return out


def dim_H(n, Qc, mode, transpose=False):
    n2 = n * n
    params = [dict(c) for c in sym_param(n)] + [{k_ + n2: v for k_, v in c.items()} for c in sym_param(n, skew=True)]
    ents = h_ops(n, Qc, transpose)
    if mode == "q":
        rows = []
        for ent in ents:
            byrow = {}
            for (r, c), v in ent.items():
                byrow.setdefault(r, []).append((c, v))
            for items in byrow.values():
                rowv = [sum((v * pc.get(c, 0) for c, v in items), Fr(0)) for pc in params]
                if any(rowv):
                    rows.append(rowv)
        return len(params) - rank_q(rows)
    d = len(params)
    flatp = [0] * (2 * n2 * d)
    for j, pc in enumerate(params):
        for r, v in pc.items():
            flatp[r * d + j] = modp(v)
    K = nmod_mat(2 * n2, d, flatp, PRIME)
    for ent in ents:
        flatv = [0] * (2 * n2 * 2 * n2)
        for (r, c), v in ent.items():
            flatv[r * 2 * n2 + c] = (flatv[r * 2 * n2 + c] + modp(v)) % PRIME
        T = nmod_mat(2 * n2, 2 * n2, flatv, PRIME)
        ns, nul = (T * K).nullspace()
        if nul == 0:
            return 0
        K = K * nmod_mat(K.ncols(), nul, [int(ns[r, c]) for r in range(K.ncols()) for c in range(nul)], PRIME)
    return K.ncols()


def ctwist(name, n):
    m = n - 1
    Z = zeros(m, m)
    if name == "iI":
        return (Z, eye(m))
    if name == "(1+i)I":
        return (eye(m), eye(m))
    if name.startswith("real:"):
        return (twist(name[5:], n), Z)
    if name.startswith("-iA:"):
        r = {"e1": [Fr(1)] + [Fr(0)] * (m - 1), "122": [Fr(1), Fr(2), Fr(2)] + [Fr(0)] * (m - 3)}[name[4:]]
        return (Z, scal(Avec(n, r), -1))
    if name.startswith("rand"):
        re, im = ([row[:] for row in part] for part in RANDOM_COMPLEX[(name, n)])
        if name == "rand_herm":
            re = [[(re[r][c] + re[c][r]) / 2 for c in range(m)] for r in range(m)]
            im = [[(im[r][c] - im[c][r]) / 2 for c in range(m)] for r in range(m)]
        return (re, im)
    if name.startswith("fam:"):  # k = 2 family Q* = (t I - i A_r)(I - i t A_r)^(-1)
        t_, r = {
            "a": (Fr(1, 2), [Fr(1), Fr(0), Fr(0)]),
            "b": (Fr(2), [Fr(1, 3), Fr(2, 3), Fr(-1, 5)]),
            "c": (Fr(0), [Fr(1), Fr(2), Fr(2)]),
        }[name[4:]]
        Ar = Avec(4, r)
        num = (eye(3, t_), scal(Ar, -1))
        den = (eye(3), scal(Ar, -t_))
        # inverse of den via sympy-free Gauss on the 6 x 6 real form
        big = [den[0][r_] + scal(den[1], -1)[r_] for r_ in range(3)] + [den[1][r_] + den[0][r_] for r_ in range(3)]
        inv = fmpq_mat(6, 6, [fmpq(x.numerator, x.denominator) for row in big for x in row]).inv()
        invr = [[Fr(int(inv[r_, c].p), int(inv[r_, c].q)) for c in range(6)] for r_ in range(6)]
        dinv = ([row[:3] for row in invr[:3]], [row[:3] for row in invr[3:]])
        qs = cmm(num, dinv)
        return cadj(qs)
    raise SystemExit(name)


def k5_case(item):
    k, name, transpose = item
    n = 1 << k
    return dim_H(n, ctwist(name, n), "q" if k <= 4 else "p", transpose=transpose)


if __name__ == "__main__":
    HSETS = {
        2: [
            "real:scalar:2",
            "real:scalar:1",
            "iI",
            "(1+i)I",
            "-iA:e1",
            "-iA:122",
            "real:recip:2",
            "real:three_value",
            "fam:a",
            "fam:b",
            "fam:c",
            "rand_c",
            "rand_r",
        ],
        3: [
            "real:scalar:2",
            "real:scalar:1",
            "iI",
            "(1+i)I",
            "-iA:e1",
            "-iA:122",
            "rand_c",
            "real:random_a",
            "rand_herm",
            "real:recip:2",
        ],
    }
    HSETS[4] = HSETS[3]
    HSETS[5] = HSETS[3]
    HEXP2 = {
        "real:scalar:2": 1,
        "real:scalar:1": 4,
        "iI": 0,
        "(1+i)I": 0,
        "-iA:e1": 1,
        "-iA:122": 1,
        "real:recip:2": 1,
        "real:three_value": 0,
        "fam:a": 1,
        "fam:b": 1,
        "fam:c": 1,
        "rand_c": 0,
        "rand_r": 0,
    }
    cases5 = [(k, name, False) for k in (2, 3, 4, 5) for name in HSETS[k]] + [(k, "iI", True) for k in (2, 3, 4, 5)]
    found5 = dict(zip(cases5, ordered_map(k5_case, cases5, min_items=1), strict=True))
    for k in (2, 3, 4, 5):
        n = 1 << k
        res = {}
        for name in HSETS[k]:
            dH = found5[(k, name, False)]
            exp = HEXP2[name] if k == 2 else (1 if name in ("real:scalar:2", "real:scalar:1") else 0)
            res[name] = dH
            need(dH == exp, f"K5 k={k} {name}: H={dH} expected {exp}")
        # H5 control: transpose in place of the adjoint at i I
        ctl = found5[(k, "iI", True)]
        res["control_transpose_at_iI"] = ctl
        need(ctl == 1, f"K5 control k={k}: {ctl}")
        sec[f"k{k}"] = res
    # H6 witness at k = 2
    n = 4
    Qc = ctwist("fam:a", n)
    r = [Fr(1), Fr(0), Fr(0)]
    qs = cadj(Qc)
    sreal = (
        [sum((qs[0][a][c] * r[c] for c in range(3)), Fr(0)) for a in range(3)],
        [sum((qs[1][a][c] * r[c] for c in range(3)), Fr(0)) for a in range(3)],
    )
    need(not any(sreal[1]), "H6 s real")
    As_ = Avec(n, sreal[0])
    Mre, Mim = eye(4), zeros(4, 4)
    for a in range(3):
        Mim[0][a + 1] = -r[a]
        Mim[a + 1][0] = r[a]
        for b in range(3):
            Mim[a + 1][b + 1] = -As_[a][b]
    ok = all(
        not any(flat(add(cmm(cadj(cL(n, u, Qc)), (Mre, Mim))[z], cmm((Mre, Mim), cL(n, u, Qc))[z])))
        for u in range(1, 4)
        for z in (0, 1)
    )
    OUT["K5_hermitian"]["H6_witness_residual_zero"] = ok
    need(ok, "H6")
    # H4 support: [A_m, A_i] + e_m e_i^T - e_i e_m^T supported on (m xor i xor j, j)
    for k in (3, 4, 5):
        n = 1 << k
        ok = True
        for mm_ in range(1, n):
            for i in range(1, n):
                if i == mm_:
                    continue
                Am, Ai = A(n, mm_), A(n, i)
                Z = add(mm(Am, Ai), mm(Ai, Am), -1)
                Z[mm_ - 1][i - 1] += 1
                Z[i - 1][mm_ - 1] -= 1
                ok &= all(
                    Z[rr][cc] == 0 or (rr + 1) == (mm_ ^ i ^ (cc + 1)) for rr in range(n - 1) for cc in range(n - 1)
                )
        OUT["K5_hermitian"][f"H4_support_k{k}"] = ok
        need(ok, f"H4 k={k}")

    # ---------- K6: slices (Part 3) ----------
    sec = section("K6_slices")
    n = 32


def comp_invariants(q, idx, anchored):
    out = {}
    jv = Fr(0)
    for u in (1, 2):
        Lu = L(n, u, q)
        C = [[Lu[r][c] for c in idx] for r in idx]
        G = mm(tr(C), C)
        t2 = sum((G[a][a] for a in range(16)), Fr(0))
        CC = mm(C, C)
        t2c = sum((CC[a][a] for a in range(16)), Fr(0))
        GG = mm(G, G)
        t4 = sum((GG[a][a] for a in range(16)), Fr(0))
        S_ = t2 + t2c
        V_ = (t4 - 2) / 14 - ((t2 - 2) / 14) ** 2 if anchored else t4 / 16 - (t2 / 16) ** 2
        out[f"S_e{u}"], out[f"V_e{u}"] = str(S_), str(V_)
        jv += S_ + V_ * V_
    out["J"] = str(jv)
    return out, jv


def full_J(q, nn=32):
    jv = Fr(0)
    for u in (1, 2):
        Lu = L(nn, u, q)
        G = mm(tr(Lu), Lu)
        t2 = sum((G[a][a] for a in range(nn)), Fr(0))
        CC = mm(Lu, Lu)
        t2c = sum((CC[a][a] for a in range(nn)), Fr(0))
        GG = mm(G, G)
        t4 = sum((GG[a][a] for a in range(nn)), Fr(0))
        V_ = (t4 - 2) / (nn - 2) - ((t2 - 2) / (nn - 2)) ** 2
        jv += t2 + t2c + V_ * V_
    return jv


if __name__ == "__main__":
    LO, HI = list(range(16)), list(range(16, 32))
    P0 = [j for j in range(32) if not j & 8]
    P1 = [j for j in range(32) if j & 8]


def qx(a, b):
    q = eye(31)
    q[a - 1][b - 1] += Fr(1, 5)
    q[b - 1][a - 1] += Fr(1, 5)
    return q


def tri_hi_id():
    q = eye(31)
    t = ti.twist("tridiagonal", 16)
    for r in range(15):
        for c in range(15):
            q[r][c] = t[r][c]
    return q


def id_lo_tri_hi():
    q = eye(31)
    for r in range(15, 31):
        q[r][r] = Fr(3)
        if r + 1 < 31:
            q[r][r + 1] = q[r + 1][r] = Fr(1)
    return q


def c5_random():
    q = ti.twist("tridiagonal", 32)
    rngc = random.Random(26549)  # draw-2026-11-30T214535Z.json index 21
    for r in range(31):
        for c in range(31):
            if not (r < 15 and c < 15):
                q[r][c] = Fr(rngc.randint(-4, 4), rngc.randint(1, 3))
    return q


def c6():
    q = eye(31)
    for r in range(15, 31):
        q[r][r] = Fr(1) if r + 1 < 20 else Fr(-1)
    return q


if __name__ == "__main__":
    cases = {
        "scalar:1/2": twist("scalar:1/2", 32),
        "scalar:1": twist("scalar:1", 32),
        "scalar:2": twist("scalar:2", 32),
        "tridiagonal": twist("tridiagonal", 32),
        "two_value_half": twist("two_value_half", 32),
        "indefinite_half": twist("indefinite_half", 32),
        "q1": twist("q1", 32),
        "q2": twist("q2", 32),
        "q3": twist("q3", 32),
        "q4": twist("q4", 32),
        "qind": twist("qind", 32),
        "tri_lo_id_hi": tri_hi_id(),
        "id_lo_tri_hi": id_lo_tri_hi(),
        "C5_random_offblocks": c5_random(),
        "C6_hi_indefinite": c6(),
        "Qx_cross_2_10": qx(2, 10),
        "Qy_within_2_3": qx(2, 3),
    }
    for name, q in cases.items():
        lo, jlo = comp_invariants(q, LO, True)
        hi, jhi = comp_invariants(q, HI, False)
        p0, jp0 = comp_invariants(q, P0, True)
        p1, jp1 = comp_invariants(q, P1, False)
        # level-4 J of the leading 15 x 15 block (C1)
        q4b = [row[:15] for row in q[:15]]
        j4 = full_J(q4b, 16)
        sec[name] = {
            "J_level5": str(full_J(q)),
            "lo": lo,
            "hi": hi,
            "P0": p0,
            "P1": p1,
            "J_level4_of_lo_block": str(j4),
            "C1_J_lo_equals_level4": jlo == j4,
        }
        need(jlo == j4, f"C1 {name}")
        if name.startswith("scalar"):
            need(jlo == 0 and jhi == 0 and jp0 == 0 and jp1 == 0, f"C2 {name}")
    jv = lambda nm, key: Fr(sec[nm][key]["J"]) if key != "J_level5" else Fr(sec[nm]["J_level5"])  # noqa: E731
    need(jv("two_value_half", "J_level5") == Fr(6272, 625), "definite half J")
    need(jv("two_value_half", "lo") == 0 and jv("two_value_half", "hi") == 0, "C3 definite half")
    need(
        jv("indefinite_half", "J_level5") == 0
        and jv("indefinite_half", "lo") == 0
        and jv("indefinite_half", "hi") == 0,
        "C3 indef",
    )
    need(jv("tri_lo_id_hi", "hi") == 0 and jv("id_lo_tri_hi", "lo") == 0, "C3 blocks")
    need(jv("tridiagonal", "lo") > 0 and jv("tridiagonal", "hi") > 0, "C4")
    need(sec["C5_random_offblocks"]["lo"] == sec["tridiagonal"]["lo"], "C5")
    need(jv("C6_hi_indefinite", "hi") == 0, "C6")
    need(jv("Qx_cross_2_10", "J_level5") > 0, "X1")
    need(jv("Qx_cross_2_10", "P0") == 0 and jv("Qx_cross_2_10", "P1") == 0, "X2")
    need(jv("Qx_cross_2_10", "lo") > 0 and jv("Qx_cross_2_10", "hi") == 0, "X3")
    need(jv("Qy_within_2_3", "P0") > 0 and jv("Qy_within_2_3", "P1") == 0, "X4")
    # X5: Q = 2 I on P0, both normalizations at e_1
    Lu = L(32, 1, twist("scalar:2", 32))
    C = [[Lu[r][c] for c in P0] for r in P0]
    G = mm(tr(C), C)
    t2 = sum((G[a][a] for a in range(16)), Fr(0))
    GG = mm(G, G)
    t4 = sum((GG[a][a] for a in range(16)), Fr(0))
    anch = (t4 - 2) / 14 - ((t2 - 2) / 14) ** 2
    plain = t4 / 16 - (t2 / 16) ** 2
    sec["X5_2I_P0_e1"] = {"anchored": str(anch), "plain": str(plain)}
    need(anch == 0 and plain != 0, "X5")

# ---------- K7: symbolic T2, T3 ----------
import sympy as sp  # noqa: E402

if __name__ == "__main__":
    sec = section("K7_symbolic")
    mu, sv_, tv_ = sp.symbols("mu s t")
    den = sv_**2 + tv_**2 + 1
    bsym = sp.Matrix([2 * sv_, 2 * tv_, sv_**2 + tv_**2 - 1]) / den
    Qs = mu * bsym * bsym.T + (1 / mu) * (sp.eye(3) - bsym * bsym.T)


def symA(i):
    z = sp.zeros(3, 3)
    for j in range(1, 4):
        if j != i:
            z[(i ^ j) - 1, j - 1] = s(4, i, j)
    return z


if __name__ == "__main__":
    Ab = sum((bsym[i] * symA(i + 1) for i in range(3)), sp.zeros(3, 3))
    Ms = sp.zeros(4, 4)
    for a in range(3):
        Ms[0, a + 1] = bsym[a]
        Ms[a + 1, 0] = -bsym[a]
        for c in range(3):
            Ms[a + 1, c + 1] = mu * Ab[a, c]
    ok = True
    for us in (1, 2, 3):
        Lu = sp.zeros(4, 4)
        Lu[0, us], Lu[us, 0] = -1, 1
        Lu[1:, 1:] = Qs * symA(us)
        ok &= all(sp.simplify(x) == 0 for x in (Lu.T * Ms + Ms * Lu))
    sec["T2_sufficiency"] = ok
    need(ok, "T2")
    Rs = sp.Matrix(3, 3, sp.symbols("r0:9"))
    xs, vs = sp.Matrix(sp.symbols("x0:3")), sp.Matrix(sp.symbols("v0:3"))
    lhs = (Rs * xs).cross(vs) + xs.cross(Rs * vs)
    rhs = (Rs.trace() * sp.eye(3) - Rs.T) * xs.cross(vs)
    ok = all(sp.expand(x) == 0 for x in (lhs - rhs))
    sec["T3a_cross_identity"] = ok
    need(ok, "T3a")
    qsym = sp.Matrix(3, 3, sp.symbols("q11 q12 q13 q21 q22 q23 q31 q32 q33"))
    p = sp.Matrix([1, 0, 0])
    w = qsym.T * p
    Aw = sum((w[i] * symA(i + 1) for i in range(3)), sp.zeros(3, 3))
    eqs = list(qsym.T * Aw - symA(1))
    gb = sp.groebner([e for e in eqs if e != 0], *qsym, order="lex")
    sec["T3b_groebner"] = [str(x) for x in gb.exprs]
    q11, q12, q13, q21, q22, q23, q31, q32, q33 = qsym
    target = [q12, q13, q21, q31, q23, q32, q22 - q33, q11 * q22 - 1]
    ok = all(gb.contains(x) for x in target) and all(
        sp.groebner(target, *qsym, order="lex").contains(x) for x in gb.exprs
    )
    sec["T3b_ideal_equals_target"] = ok
    need(ok, "T3b")

    # ---------- N5 control: kernel mutant breaks the octonion-block certificate ----------
    sec = section("N5_mutant")
    n = 8
    mut = lambda i, j: tm.sign(n, i, j, True)  # noqa: E731
    okm = all(mut(i, j) * mut(i, i ^ j) == -1 for i in range(1, 8) for j in range(1, 8) if j != i)
    sec["mutant_Ai_squared_holds"] = okm
    need(not okm, "N5 mutant should break A_i^2")

    OUT["failures"] = FAIL
    OUT["seconds"] = round(time.time() - t0, 1)
    Path(sys.argv[2]).write_text(json.dumps(OUT, indent=1, sort_keys=True))
    print("FAILURES", len(FAIL))
    for f in FAIL:
        print(" ", f)
