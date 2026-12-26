"""Exact checks of statements derived from the surreal spine: python3 -I surreal_derive.py
D1 birthday as code length; D2 the archive's entropy and recursion formulas; D3 rank of a tensor with surreal entries;
D4 valuations of the coordinates of a sedenion zero divisor over an ordered valued field; D5 the four halves of a
vanishing sedenion product, and the halves of zero divisors at level 5; D6 the exact criterion at level 5.
Exact arithmetic only (int, Fraction, the CNF class of surreal_core)."""

import itertools
import random
import sys
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gororoba_quantum"))
from surreal_core import (  # noqa: E402
    CNF,
    CZERO,
    EPS,
    OMEGA,
    ONE,
    _c,
    dyadic_birthday,
    sign_expansion,
    simplest_between,
)

from parallel import ordered_map  # noqa: E402


def require(c, msg):
    if not c:
        raise AssertionError(msg)


# ---- D1: birthday = code length ---------------------------------------------------------------------------------
def d1():
    vals = {F(0)}
    per_day = {0: 1}
    for n in range(1, 11):
        cur = sorted(vals)
        new = {
            simplest_between(cur[i - 1] if i else None, cur[i] if i < len(cur) else None) for i in range(len(cur) + 1)
        }
        vals |= new
        per_day[n] = len(new)
        require(len(new) == 2**n and all(len(sign_expansion(v)) == n for v in new), f"day {n} census")
        require(sum(F(1, 2 ** dyadic_birthday(v)) for v in new) == 1, f"Kraft equality on day {n}")
    # stopping walk: at each number stop with probability 1/2, else step to its left or right child with probability
    # 1/4 each.

    # A number of birthday n has mass 2^-(2n+1): a prefix code of 2n + 1 bits (two per sign, one to stop). Day n has
    # mass 2^-(n+1).

    N = 10
    mass = sum(F(per_day[n], 2 ** (2 * n + 1)) for n in range(N + 1))
    require(mass == 1 - F(1, 2 ** (N + 1)), "stopping measure")
    mean = sum(F(n * per_day[n], 2 ** (2 * n + 1)) for n in range(N + 1))
    require(mean == 1 - F(N + 2, 2 ** (N + 1)), "mean birthday tends to 1")
    require(sum(F(n, 2**n) for n in range(1, N + 1)) == 2 - F(N + 2, 2**N), "sum n 2^-n = 2 - (N+2) 2^-N")
    return (
        "D1: day n holds 2^n new numbers for n = 1..10, each with a sign expansion of n signs; sum over a day of "
        "2^-birthday = 1; the stopping walk gives code length 2 birthday + 1 and mean birthday 1"
    )


# ---- D2: the archive formulas, as identities in the coefficient of ln 2 --------------------------------------------
def d2():
    def S(x):
        return F(x, 2**x)  # S(A_x) / ln 2 = x 2^-x = -p log2 p at p = 2^-x

    for x in range(3, 40):
        require(S(x - 1) - S(x) == F(x - 2, 2**x), "difference")  # exact: (x - 2) 2^-x, positive for x > 2
        require(S(x - 1) - S(x) != -F(1, 2**x), "archive value")  # the archive states about -2^-x for large x
    require(S(0) - S(1) == -F(1, 2), "the two expressions agree at x = 1 only")

    # S_(n+1) = S_n / 2 + f(n): closed form, and the forward difference is -S_n/2 + f(n) (f, not f')
    def f(n):
        return F(n * n + 1, 3)

    s = F(5)
    for n in range(12):
        closed = F(5, 2**n) + sum(f(k) / 2 ** (n - 1 - k) for k in range(n))
        require(closed == s, "closed form")
        require((s / 2 + f(n)) - s == -s / 2 + f(n), "difference form")
        s = s / 2 + f(n)
    return (
        "D2: S(A_(x-1)) - S(A_x) = (x - 2) 2^-x ln 2 (the archive value -2^-x ln 2 fails); the recursion has "
        "forward difference -S/2 + f"
    )


# ---- D3: tensors with surreal entries ----------------------------------------------------------------------------
def hyperdet(t):
    def a(i, j, k):
        return t[(i, j, k)]

    return (
        a(0, 0, 0) * a(0, 0, 0) * a(1, 1, 1) * a(1, 1, 1)
        + a(0, 0, 1) * a(0, 0, 1) * a(1, 1, 0) * a(1, 1, 0)
        + a(0, 1, 0) * a(0, 1, 0) * a(1, 0, 1) * a(1, 0, 1)
        + a(1, 0, 0) * a(1, 0, 0) * a(0, 1, 1) * a(0, 1, 1)
        - 2
        * (
            a(0, 0, 0) * a(0, 0, 1) * a(1, 1, 0) * a(1, 1, 1)
            + a(0, 0, 0) * a(0, 1, 0) * a(1, 0, 1) * a(1, 1, 1)
            + a(0, 0, 0) * a(1, 0, 0) * a(0, 1, 1) * a(1, 1, 1)
            + a(0, 0, 1) * a(0, 1, 0) * a(1, 0, 1) * a(1, 1, 0)
            + a(0, 0, 1) * a(1, 0, 0) * a(0, 1, 1) * a(1, 1, 0)
            + a(0, 1, 0) * a(1, 0, 0) * a(0, 1, 1) * a(1, 0, 1)
        )
        + 4 * (a(0, 0, 0) * a(0, 1, 1) * a(1, 0, 1) * a(1, 1, 0) + a(0, 0, 1) * a(0, 1, 0) * a(1, 0, 0) * a(1, 1, 1))
    )


def rank1(u, v, w):
    return {(i, j, k): u[i] * v[j] * w[k] for i in (0, 1) for j in (0, 1) for k in (0, 1)}


def d3():
    idx = list(itertools.product((0, 1), repeat=3))
    W = {i: _c(1 if sum(i) == 1 else 0) for i in idx}  # a(x)a(x)b + a(x)b(x)a + b(x)a(x)a, a = e0, b = e1
    require(hyperdet(W) == CZERO, "W has zero hyperdeterminant")
    # slices M0 = [[0,1],[1,0]] (invertible), M1 = [[1,0],[0,0]]: M0^-1 M1 = [[0,0],[1,0]] is nilpotent and nonzero,
    # so the pencil is

    # not diagonalizable and the rank of W exceeds 2 over every field
    s = [[[W[(i, j, k)].terms[0][1] if W[(i, j, k)].terms else F(0) for k in (0, 1)] for j in (0, 1)] for i in (0, 1)]
    det = s[0][0][0] * s[0][1][1] - s[0][0][1] * s[0][1][0]
    require(det == -1, "the first slice of W is invertible")
    inv = [[s[0][1][1] / det, -s[0][0][1] / det], [-s[0][1][0] / det, s[0][0][0] / det]]
    N = [[sum(inv[i][k] * s[1][k][j] for k in (0, 1)) for j in (0, 1)] for i in (0, 1)]
    N2 = [[sum(N[i][k] * N[k][j] for k in (0, 1)) for j in (0, 1)] for i in (0, 1)]
    require(N2 == [[0, 0], [0, 0]] and N != [[0, 0], [0, 0]], "nilpotent pencil")
    e = EPS
    u = (ONE, e)  # a + eps b
    p, q = rank1(u, u, u), rank1((ONE, CZERO), (ONE, CZERO), (ONE, CZERO))
    T = {i: OMEGA * (p[i] - q[i]) for i in idx}  # omega ((a + eps b)^(x)3 - a^(x)3): two rank-one terms
    diff = {i: T[i] - W[i] for i in idx}
    require(all(d == CZERO or d.valuation() > CZERO for d in diff.values()), "T - W is infinitesimal in every entry")
    require(any(d != CZERO for d in diff.values()), "nonzero difference")
    # lambda u^(x)3 + mu v^(x)3 has hyperdeterminant (lambda mu)^2 det[u v]^6: here (omega^2)^2 eps^6 = eps^2,
    # positive and infinitesimal

    hd = hyperdet(T)
    require(hd == e * e and hd > CZERO, "hyperdeterminant of T is eps^2")
    # a generic two-term tensor at infinitesimal distance: omega ((a + eps b)^(x)3 - (a - eps b)^(x)3) / 2 has
    # positive hyperdeterminant

    um = (ONE, -e)
    p2 = rank1(um, um, um)
    T2 = {i: OMEGA * (p[i] - p2[i]) * F(1, 2) for i in idx}
    d2_ = {i: T2[i] - W[i] for i in idx}
    require(all(d == CZERO or d.valuation() > CZERO for d in d2_.values()), "T2 - W infinitesimal")
    h2 = hyperdet(T2)
    require(h2 == 4 * e * e and h2.valuation() == _c(2), "hyperdeterminant of T2 is 4 eps^2")
    require(d2_[(1, 1, 1)] == e * e and sum(1 for d in d2_.values() if d != CZERO) == 1, "T2 - W = eps^2 b^(x)3")
    return (
        "D3: W has rank 3 and hyperdeterminant 0; omega((a+eps b)^3 - a^3) has hyperdeterminant eps^2; "
        "omega((a+eps b)^3 - (a-eps b)^3)/2 = W + eps^2 b^3 has hyperdeterminant 4 eps^2 > 0"
    )


# ---- D4: sedenion zero divisors over an ordered valued field -----------------------------------------------------
def conj(x):
    return [x[0]] + [-c for c in x[1:]]


def cd_mul(x, y):
    """Cayley-Dickson product (a, b)(c, d) = (ac - d* b, da + b c*), any commutative coefficient ring."""
    n = len(x)
    if n == 1:
        return [x[0] * y[0]]
    h = n // 2
    a, b, c, d = x[:h], x[h:], y[:h], y[h:]
    ac = cd_mul(a, c)
    dsb = cd_mul(conj(d), b)
    da = cd_mul(d, a)
    bcs = cd_mul(b, conj(c))
    return [p - q for p, q in zip(ac, dsb, strict=False)] + [p + q for p, q in zip(da, bcs, strict=False)]


@lru_cache(None)
def sign_table(n):
    """s with e_i e_j = s[i][j] e_(i xor j), read from the n products e_i (1, 2, ..., n)."""
    table = []
    for i in range(n):
        product = cd_mul([int(k == i) for k in range(n)], list(range(1, n + 1)))
        require(all(abs(product[i ^ j]) == j + 1 for j in range(n)), "a unit times a unit is a signed unit")
        table.append([product[i ^ j] // (j + 1) for j in range(n)])
    return table


def left_matrix(x):
    """The matrix of y -> x y, assembled from the sign table by bilinearity."""
    n = len(x)
    s = sign_table(n)
    return [[x[i ^ j] * s[i ^ j][j] for j in range(n)] for i in range(n)]


def rank(M):
    M = [r[:] for r in M]
    r = 0
    n = len(M)
    for c in range(len(M[0])):
        p = next((i for i in range(r, n) if M[i][c] != 0), None)
        if p is None:
            continue
        M[r], M[p] = M[p], M[r]
        for i in range(r + 1, n):
            if M[i][c] != 0:
                f = M[i][c] / M[r][c]
                M[i] = [a - f * b for a, b in zip(M[i], M[r], strict=False)]
        r += 1
    return r


def criterion(x):
    a, b = x[:8], x[8:]
    return (
        a[0] == 0
        and b[0] == 0
        and sum(p * q for p, q in zip(a, b, strict=False)) == 0
        and sum(p * p for p in a) == sum(q * q for q in b)
        and any(a)
    )


def left_rank(x):
    return rank(left_matrix(x))


def products(al, be):
    """The valuations al_i + be_i; None stands for infinity."""
    return [None if p is None or q is None else p + q for p, q in zip(al, be, strict=True)]


def least(vs):
    return min((v for v in vs if v is not None), default=None)


def pattern_kind(al, be):
    """The first of T1 and T2 that the pattern breaks, or "built" when it meets both."""
    if least(al) != least(be):
        return "T1"
    sums = products(al, be)
    e = least(sums)
    return "built" if e is None or sums.count(e) >= 2 else "T2"


def check_pattern(item):
    """One pattern of coordinate valuations: an orthogonal pair that realizes it, with norms of equal valuation, or the
    obstruction T1 or T2 on the drawn representatives."""
    al, be, units, scales = item
    a, b = (
        [CZERO if v is None else CNF(((_c(-v), F(c)),)) for v, c in zip(vals, cs, strict=True)]
        for vals, cs in zip((al, be), units, strict=True)
    )
    na, nb = (sum((z * z for z in v), CZERO).valuation() for v in (a, b))
    require(na == _c(2 * least(al)) and nb == _c(2 * least(be)), "valuation of a sum of squares")
    kind = pattern_kind(al, be)
    sums = products(al, be)
    e = least(sums)
    if kind == "T1":
        require(na != nb, "T1 fails: the norms have different valuation")
        return
    if kind == "T2":  # the least term stands alone: no signs or units make the dot product vanish
        for scale in scales:
            total = sum((p * q * c for p, q, c in zip(a, b, scale, strict=True)), CZERO)
            require(total.valuation() == _c(e), "T2 fails: dot product of valuation e")
        return
    if e is not None:
        p = sums.index(e)
        s = sum((a[i] * b[i] for i in range(7) if i != p), CZERO)
        require(s.valuation() == _c(e), "positive terms do not cancel")
        (ya, ca) = a[p].leading()
        b[p] = -s * CNF(((-ya, 1 / ca),))
    require(sum((p * q for p, q in zip(a, b, strict=True)), CZERO) == CZERO, "constructed pair is orthogonal")
    require(na == sum((z * z for z in b), CZERO).valuation(), "norm ratio has valuation 0")
    require(
        all((z == CZERO) if v is None else (z != CZERO and z.valuation() == _c(v)) for z, v in zip(b, be, strict=True)),
        "pattern realized",
    )


def d4():
    rng = random.Random(49423)  # index 0 of docs/evidence/anu_qrng/draw-2026-12-26T061839Z.json
    # (i) the criterion against exact ranks: x = (a, b) is a zero divisor iff a, b are pure, orthogonal, of equal
    # nonzero norm

    samples = []
    n_on = 0
    for trial in range(400):
        if trial % 2:
            x = [F(rng.randint(-3, 3)) for _ in range(16)]
        else:  # a point on the cone: Pythagorean pure a, b
            while True:
                a = [0] + [rng.randint(-2, 2) for _ in range(7)]
                b = [0] + [rng.randint(-2, 2) for _ in range(7)]
                if (
                    any(a)
                    and sum(p * q for p, q in zip(a, b, strict=False)) == 0
                    and sum(p * p for p in a) == sum(q * q for q in b)
                ):
                    break
            x = [F(v) for v in a + b]
            n_on += 1
        samples.append(x)
    hits = 0
    for x, r in zip(samples, ordered_map(left_rank, samples), strict=True):
        c = criterion(x)
        require((r < 16) == c, f"criterion fails at {x!r}")
        require(r in (16, 12), "nullity is 0 or 4")
        hits += c
    require(n_on == 200 and hits >= 200, "both classes sampled")
    # near misses at points of the cone: x3 breaks the equality of the norms alone and x5 orthogonality alone; a real
    # part added to a half (x1, x2) and a changed coordinate (x4) move the norm as well
    cone, near = [], []
    while len(cone) < 60:
        a = [0] + [rng.randint(-2, 2) for _ in range(7)]
        b = [0] + [rng.randint(-2, 2) for _ in range(7)]
        if not (
            any(a)
            and sum(p * q for p, q in zip(a, b, strict=False)) == 0
            and sum(p * p for p in a) == sum(q * q for q in b)
        ):
            continue
        x = [F(v) for v in a + b]
        cone.append(x)
        x1 = x[:]
        x1[0] = F(rng.choice((-2, -1, 1, 2)))  # real part in the first half
        x2 = x[:]
        x2[8] = F(rng.choice((-2, -1, 1, 2)))  # real part in the second half
        x3 = x[:8] + [2 * c for c in x[8:]]  # unequal norms, still orthogonal
        j = next(i for i in range(1, 8) if x[i] != 0)
        x4 = x[:]
        x4[8 + j] += 1  # dot product a_j != 0 (norms may differ too)
        x5 = x[:8] + x[:8]  # b = a: pure, equal norms, not orthogonal
        near += [x1, x2, x3, x4, x5]
    require(set(ordered_map(left_rank, cone, min_items=2)) == {12}, "nullity 4 on the cone")
    for xx, r in zip(near, ordered_map(left_rank, near), strict=True):
        require(not criterion(xx) and r == 16, f"a near miss is singular at {xx!r}")
    # one condition broken alone: a real part in the first half, one in the second, orthogonality (e1 + e9), the norms
    for support, scale in (((0, 1, 10, 11), 1), ((2, 3, 8, 9), 1), ((1, 9), 1), ((1, 10), 2)):
        y = [F(0)] * 16
        for i in support:
            y[i] = F(scale if i >= 8 else 1)
        require(not criterion(y) and left_rank(y) == 16, f"the support {support} carries no zero divisor")
    # (i') T1, T2 and the sufficiency construction, exact in normal forms: valuations 0..3 or infinite on seven
    # coordinates

    patterns, count = [], {"built": 0, "T1": 0, "T2": 0}
    while count["built"] < 60 or count["T1"] < 20 or count["T2"] < 20:
        require(len(patterns) < 2000, "all three kinds of pattern occur")
        al, be = ([rng.choice((0, 1, 2, 3, None)) for _ in range(7)] for _ in range(2))
        if al.count(None) == 7 or be.count(None) == 7:
            continue
        units = [[rng.randint(1, 5) for _ in range(7)] for _ in range(2)]
        kind = pattern_kind(al, be)
        scales = [[rng.choice((-3, -1, 1, 2)) for _ in range(7)] for _ in range(4)] if kind == "T2" else []
        patterns.append((al, be, units, scales))
        count[kind] += 1
    ordered_map(check_pattern, patterns)
    # (ii) a zero divisor with coordinates in three valuation classes, exact in a parameter u (u infinitesimal after u
    # -> eps):

    #      a = (1 - u^2) e1 + 2u e2, b = (1 + u^2) e3: pure, disjoint supports, |a|^2 = (1 + u^2)^2 = |b|^2
    for u in (F(1, 3), F(1, 7), F(-2, 5), F(1, 10**6)):
        x = [F(0)] * 16
        x[1] = 1 - u * u
        x[2] = 2 * u
        x[8 + 3] = 1 + u * u
        require(criterion(x) and rank(left_matrix(x)) == 12, f"three-class zero divisor at u = {u}")
    e = EPS
    xs = [CZERO] * 16
    xs[1] = ONE - e * e
    xs[2] = 2 * e
    xs[11] = ONE + e * e
    na = sum((c * c for c in xs[:8]), CZERO)
    nb = sum((c * c for c in xs[8:]), CZERO)
    require(
        na == nb and sum((p * q for p, q in zip(xs[:8], xs[8:], strict=False)), CZERO) == CZERO,
        "surreal instance on the cone",
    )

    def val(v):
        return min(c.valuation() for c in v if c != CZERO)

    require(val([OMEGA, _c(2)]) == _c(-1) and val([e * e, e]) == _c(1), "the least valuation in the order of the group")
    require(
        val(xs[:8]) == CZERO and val(xs[8:]) == CZERO and xs[2].valuation() == _c(1),
        "halves of valuation 0, one coordinate of valuation 1",
    )
    # (iii) necessity of equal half valuations: scaling one half by eps leaves the cone
    ys = [c for c in xs[:8]] + [e * c for c in xs[8:]]
    require(
        sum((c * c for c in ys[:8]), CZERO) != sum((c * c for c in ys[8:]), CZERO), "unequal classes leave the cone"
    )
    for u in (F(1, 3), F(1, 7)):
        x = [F(0)] * 16
        x[1] = 1 - u * u
        x[2] = 2 * u
        x[11] = u * (1 + u * u)
        require(rank(left_matrix(x)) == 16, "a half scaled by u is no zero divisor")
    # (iv) the level-5 boundary: (z, 0) with z a sedenion zero divisor is a zero divisor of A_5 whose halves have
    # unequal valuation

    z = [F(0)] * 16
    z[1] = F(1)
    z[10] = F(1)
    x5 = z + [F(0)] * 16
    require(rank(left_matrix(x5)) < 32, "(z, 0) is a zero divisor of A_5")
    # (v) the product named in the archive audit, in this convention
    w = [F(0)] * 16
    w[5] = F(1)
    w[14] = F(1)
    pr = cd_mul(z, w)
    alt = [F(0)] * 16
    alt[5] = F(1)
    alt[14] = F(-1)
    pr2 = cd_mul(z, alt)
    require(any(pr) != any(pr2), "exactly one of (e1+e10)(e5+e14), (e1+e10)(e5-e14) vanishes in this sign convention")
    return (
        "D4: criterion matches exact rank on 400 rational samples (nullity 0 or 4) and five kinds of near miss; "
        f"T1, T2 and the construction checked on {len(patterns)} patterns; "
        "three-class zero divisor exact; level-5 boundary; "
        f"(e1+e10)(e5{'+' if not any(pr) else '-'}e14) = 0 here"
    )


def null_vectors(x):
    """A basis of the y with x y = 0, by row reduction of y -> x y on the unit vectors."""
    n = len(x)
    units = [[F(int(i == j)) for i in range(n)] for j in range(n)]
    rows = [list(column) + u for column, u in zip(zip(*left_matrix(x), strict=True), units, strict=True)]
    r = 0
    for c in range(n):
        p = next((i for i in range(r, n) if rows[i][c] != 0), None)
        if p is None:
            continue
        rows[r], rows[p] = rows[p], rows[r]
        for i in range(r + 1, n):
            if rows[i][c] != 0:
                f = rows[i][c] / rows[r][c]
                rows[i] = [s - f * t for s, t in zip(rows[i], rows[r], strict=True)]
        r += 1
    return [row[n:] for row in rows[r:]]


def dot(p, q):
    return sum((s * t for s, t in zip(p, q, strict=True)), F(0))


def check_vanishing_halves(item):
    """The halves of x and of five y with x y = 0 are pure, pairwise orthogonal and of equal norm in y."""
    x, coeffs = item
    kernel = null_vectors(x)
    require(len(kernel) == 4, "the kernel of a sedenion zero divisor has dimension 4")
    for y in [*kernel, [dot(coeffs, col) for col in zip(*kernel, strict=True)]]:
        require(not any(cd_mul(x, y)), "y lies in the kernel")
        halves = (x[:8], x[8:], y[:8], y[8:])
        require(all(h[0] == 0 for h in halves), "the halves are pure")
        require(all(dot(p, q) == 0 for p, q in itertools.combinations(halves, 2)), "the halves are orthogonal")
        require(dot(y[:8], y[:8]) == dot(y[8:], y[8:]), "the halves of y have equal norm")


def check_defect_form(i):
    """(e_i x e_j).(e_k x e_m) - (e_i.e_k)(e_j.e_m) + (e_i.e_m)(e_j.e_k) = -<e_i, [e_j, e_k, e_m]> / 2 on R^7."""
    units = [[int(p == q) for p in range(8)] for q in range(8)]
    table = [[cd_mul(p, q) for q in units] for p in units]
    for j, k, m in itertools.product(range(1, 8), repeat=3):
        left = sum(table[i][j][c] * table[k][m][c] for c in range(1, 8)) - (i == k) * (j == m) + (i == m) * (j == k)
        assoc = cd_mul(table[j][k], units[m])[i] - cd_mul(units[j], table[k][m])[i]
        require(2 * left == -assoc, f"defect form at {(i, j, k, m)}")


def norm_terms(a):
    """N(a)^2 - 4 W(a) for a = (p, q) with p_0 = 0, W = |p|^2 |q'|^2 - <p, q'>^2 and q' the pure part of q, as the sum
    of (|p|^2 - |q'|^2)^2, 4 <p, q'>^2 and r (2 |p|^2 + 2 |q'|^2 + r) with r = q_0^2."""
    p, q = a[1:8], a[9:]
    pp, qq, pq, r = dot(p, p), dot(q, q), dot(p, q), a[8] * a[8]
    terms = ((pp - qq) ** 2, 4 * pq * pq, r * (2 * pp + 2 * qq + r))
    require(a[0] == 0 and sum(terms) == dot(a, a) ** 2 - 4 * (pp * qq - pq * pq), "the three terms sum to the quartic")
    return terms


def level_five_bounded(x):
    """N(a)^2 - 4 w(a)^2 <= 4 N(a) N(b) and the same with a and b exchanged, for halves with real part zero."""
    a, b = x[:16], x[16:]
    return a[0] == b[0] == 0 and max(sum(norm_terms(a)), sum(norm_terms(b))) <= 4 * dot(a, a) * dot(b, b)


def bivector_norms(x):
    """|p ^ q' - r ^ s'|^2 and |p ^ s' + r ^ q'|^2 for the pure parts of the halves of x."""
    p, q, r, s = x[1:8], x[9:16], x[17:24], x[25:]

    def wedge(u, v, w, z):  # <u ^ v, w ^ z>
        return dot(u, w) * dot(v, z) - dot(u, z) * dot(v, w)

    return (
        wedge(p, q, p, q) - 2 * wedge(p, q, r, s) + wedge(r, s, r, s),
        wedge(p, s, p, s) + 2 * wedge(p, s, r, q) + wedge(r, q, r, q),
    )


def level_five_sharp(x):
    """Three laws of a zero divisor (a, b) = ((p, q), (r, s)), with pure parts written q', s' and b' = (r, s'):
    q_0^2 <= |b'|^2 + 2 |r ^ s'| and the same with a and b exchanged; (N(a) - N(b))^2 <= 4 |p ^ q' - r ^ s'|^2;
    <a, b>^2 <= |p ^ s' + r ^ q'|^2."""
    a, b = x[:16], x[16:]
    p, q, r, s = a[1:8], a[9:], b[1:8], b[9:]

    def real_part(m, u, v):
        excess = m * m - dot(u, u) - dot(v, v)
        return excess <= 0 or excess * excess <= 4 * (dot(u, u) * dot(v, v) - dot(u, v) ** 2)

    difference, mixed = bivector_norms(x)
    return (
        real_part(a[8], r, s) and real_part(b[8], p, q),
        (dot(a, a) - dot(b, b)) ** 2 <= 4 * difference,
        dot(a, b) ** 2 <= mixed,
    )


def level_five_zero_divisor(item):
    """An x with x y = 0 for y = e_i + s e_j, drawn from the kernel of y, or None when y is regular."""
    i, j, s, coeffs = item
    y = [F(0)] * 32
    y[i], y[j] = F(1), F(s)
    kernel = null_vectors(y)
    if not kernel:
        return None
    x = [dot(coeffs[: len(kernel)], col) for col in zip(*kernel, strict=True)]
    require(not any(cd_mul(x, y)), "x y = 0")
    return x if any(x) else None


def vanishing_equations(supports):
    """The terms (sign, coordinate, coordinate) of the 16 coordinates of (a, b)(c, d) and of the six dot products of its
    halves, for halves with the given supports in e_1, ..., e_7; a coordinate is (half, index)."""
    s = sign_table(16)
    products = [[] for _ in range(16)]
    for g, h in itertools.product((0, 1), repeat=2):
        for m, n in itertools.product(sorted(supports[g]), sorted(supports[2 + h])):
            i, j = 8 * g + m, 8 * h + n
            products[i ^ j].append((s[i][j], (g, m), (2 + h, n)))
    dots = [
        [(1, (g, i), (h, i)) for i in sorted(supports[g] & supports[h])] for g, h in itertools.combinations(range(4), 2)
    ]
    return products, dots


def balanced_signs(supports):
    """Signs of the coordinates that give every nonempty equation terms of both signs, or None."""
    products, dots = vanishing_equations(supports)
    keys = [(h, i) for h in range(4) for i in sorted(supports[h])]
    equations = [q for q in products + dots if q]
    for signs in itertools.product((1, -1), repeat=len(keys)):
        value = dict(zip(keys, signs, strict=True))
        if all(len({e * value[x] * value[y] for e, x, y in q}) == 2 for q in equations):
            return value
    return None


def check_term_conditions():
    """Two patterns with all valuations 0 that meet Corollary 3 of D4 and the condition on the terms of each coordinate:
    three halves in a plane, without balanced signs, and one with balanced signs. The note proves that neither has a
    vanishing product; the four equations that its second proof uses are checked here."""
    plane = tuple(map(frozenset, ((1, 2), (1, 2), (1, 2), (4, 7))))
    signed = tuple(map(frozenset, ((1, 2, 7), (1, 2, 6), (1, 3, 6, 7), (4, 5))))
    for supports in (plane, signed):
        products, dots = vanishing_equations(supports)
        require(all(len(q) != 1 for q in products + dots), "no coordinate and no dot product has a single term")
    require(balanced_signs(plane) is None and balanced_signs(signed) is not None, "the signs separate the two patterns")
    units = tuple(map(frozenset, ((1,), (2,), (3,), (4,))))
    require(any(len(q) == 1 for q in vanishing_equations(units)[0]), "(e1, e2)(e3, e4) has single terms")
    # four halves on e1, e2, e3: signs balance the dot products and not the coordinates of the product
    three = (frozenset((1, 2, 3)),) * 4
    require(balanced_signs(three) is None, "four halves on three units have no balanced signs")
    # four halves on e1, e2: signs balance the coordinates of the product and not the dot products
    require(balanced_signs((frozenset((1, 2)),) * 4) is None, "four halves on two units have no balanced signs")
    # the signed pattern: these four coordinates are a_1 c_6 + b_2 d_5, a_1 d_5 + b_2 c_6, a_2 c_7 + b_1 d_4 and
    # a_2 d_4 + b_1 c_7 up to sign, so c_6^2 = d_5^2 and c_7^2 = d_4^2, and N(c) = N(d) leaves c_1^2 + c_3^2 = 0
    a, b, c, d = range(4)
    want = {
        7: {((a, 1), (c, 6)), ((b, 2), (d, 5))},
        12: {((a, 1), (d, 5)), ((b, 2), (c, 6))},
        5: {((a, 2), (c, 7)), ((b, 1), (d, 4))},
        14: {((a, 2), (d, 4)), ((b, 1), (c, 7))},
    }
    products, _ = vanishing_equations(signed)
    for k, terms in want.items():
        require({(x, y) for _, x, y in products[k]} == terms, f"the terms of coordinate {k}")
        require(len({e for e, _, _ in products[k]}) == 1, f"the terms of coordinate {k} have one sign")


def d5():
    rng = random.Random(38156)  # index 1 of docs/evidence/anu_qrng/draw-2026-12-26T061839Z.json
    # (i) x y = 0 in A_4: the four halves are pure and pairwise orthogonal, and the halves of y have equal norm
    items = []
    while len(items) < 60:
        x = [F(v) for _ in range(2) for v in [0, *(rng.randint(-2, 2) for _ in range(7))]]
        if criterion(x):
            items.append((x, [F(rng.randint(-3, 3)) for _ in range(4)]))
    ordered_map(check_vanishing_halves, items, min_items=2)
    # (ii) these conditions do not describe the pairs: (e1, e2) annihilates no nonzero (s e3, t e4)
    x = [F(0)] * 16
    x[1] = x[8 + 2] = F(1)
    e3 = [F(int(i == 3)) for i in range(16)]
    e4 = [F(int(i == 8 + 4)) for i in range(16)]
    require(rank([cd_mul(x, e3), cd_mul(x, e4)]) == 2, "(e1, e2)(s e3, t e4) = 0 forces s = t = 0")
    check_term_conditions()
    # (iii) level 5: (s z, t z)(y, 0) = 0 whenever z y = 0 in A_4, so the halves take any two scales
    z = [F(0)] * 16
    z[1] = z[10] = F(1)
    y = null_vectors(z)[0]
    for s, t in ((F(1), F(0)), (F(0), F(1)), (F(1), F(1, 10**6)), (F(-7, 3), F(5))):
        u = [s * c for c in z] + [t * c for c in z]
        require(not any(cd_mul(u, y + [F(0)] * 16)), "(s z, t z)(y, 0) = 0")
    # (iv) level 5: a leading residue that is a zero divisor does not suffice: (e1 + e10 + c e2, 0) is regular
    for c in (F(1), F(1, 1000), F(-3, 7)):
        w = [F(0)] * 32
        w[1] = w[10] = F(1)
        w[2] = c
        require(rank(left_matrix(w)) == 32, "e1 + e10 + c e2 is regular at level 5")
    # (v) the norm defect of the sedenion product is the coassociative form of R^7: for pure octonions
    # (u x w).(r x s) - (u.r)(w.s) + (u.s)(w.r) = -<u, [w, r, s]> / 2 on every basis quadruple, both sides multilinear
    ordered_map(check_defect_form, range(1, 8), min_items=2)
    # (vi) level 5: every zero divisor (a, b) meets N(a)^2 - 4 w(a)^2 <= 4 N(a) N(b), the bound on the sum of the three
    # terms; a regular (a, b) breaks it, and singular ones with a small second half and one more coordinate of the same
    # size keep it. The control has terms 0, 4 and 5 against 6, so each term alone passes and the sum fails
    control = [F(0)] * 32
    control[1] = control[8] = control[9] = F(1)
    control[17] = control[18] = F(1, 2)
    require(max(norm_terms(control[:16])) <= 6 and not level_five_bounded(control), "the sum is bounded, not each term")
    items = []
    for _ in range(160):
        i, j = sorted(rng.sample(range(1, 32), 2))
        items.append((i, j, rng.choice((-1, 1)), [F(rng.randint(-3, 3)) for _ in range(32)]))
    found = [x for x in ordered_map(level_five_zero_divisor, items) if x is not None]
    both = [x for x in found if any(x[:16]) and any(x[16:])]
    require(len(both) >= 40 and all(level_five_bounded(x) for x in found), "the bound of level 5")
    t = F(1, 10)
    for extra in (8, 2):
        for s, want in ((t, 28), (t / 1000, 32)):
            w = [F(0)] * 32
            w[1] = w[10] = F(1)
            w[extra], w[17] = t, s
            require(rank(left_matrix(w)) == want, f"rank of (e1 + e10 + t e{extra}, s e1) at s = {s}")
            require(level_five_bounded(w) == (want == 28), "the bound separates the two sizes of s")
    # (vii) the bound and a singular leading residue do not suffice: e1 + e18 is singular, and e1 + e18 + t (e3 + e19)
    # keeps the bound and is regular
    for t, want in ((F(0), 20), (F(1, 1000), 32), (F(-2, 7), 32)):
        w = [F(0)] * 32
        w[1] = w[18] = F(1)
        w[3] = w[19] = t
        require(level_five_bounded(w) and rank(left_matrix(w)) == want, f"rank of e1 + e18 + t (e3 + e19) at t = {t}")
    return (
        "D5: halves of 60 x 5 vanishing sedenion products are pure, pairwise orthogonal and of equal norm in each "
        "factor; (e1, e2) and (e3, e4) meet these conditions and form no such pair; two patterns of coordinates meet "
        "the condition on terms too, one of them with balanced signs; at level 5 (s z, t z) is "
        "singular for every (s, t) != 0, e1 + e10 + c e2 is regular, and the bound 4 N(a) N(b) holds on "
        f"{len(both)} zero divisors with two nonzero halves"
    )


# ---- D6: the zero divisors of level 5, exactly -------------------------------------------------------------------
def complex_mul(x, y):
    return (x[0] * y[0] - x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def complex_dot(x, y):
    """The bilinear sum of x_i y_i over pairs (real part, imaginary part), without conjugation."""
    terms = [complex_mul(p, q) for p, q in zip(x, y, strict=True)]
    return (sum(t[0] for t in terms), sum(t[1] for t in terms))


def level_five_forms(x):
    """Q and G at z = a + i b for x = (a, b), G once as Q^2 - 4 (U V - W^2) and once as f^2 g^2 + 2 m^2 f.g + m^4."""
    z = [(x[k], x[16 + k]) for k in range(16)]
    u, m, v = z[1:8], z[8], z[9:16]
    uu, vv, uv, mm = complex_dot(u, u), complex_dot(v, v), complex_dot(u, v), complex_mul(m, m)
    q = (uu[0] + vv[0] + mm[0], uu[1] + vv[1] + mm[1])
    qq, prod, square = complex_mul(q, q), complex_mul(uu, vv), complex_mul(uv, uv)
    g = tuple(qq[k] - 4 * (prod[k] - square[k]) for k in (0, 1))
    plus = [(p[0] - r[1], p[1] + r[0]) for p, r in zip(u, v, strict=True)]  # f = u + i v
    minus = [(p[0] + r[1], p[1] - r[0]) for p, r in zip(u, v, strict=True)]  # g = u - i v
    ff_gg = complex_mul(complex_dot(plus, plus), complex_dot(minus, minus))
    cross, m4 = complex_mul(mm, complex_dot(plus, minus)), complex_mul(mm, mm)
    require(g == tuple(ff_gg[k] + 2 * cross[k] + m4[k] for k in (0, 1)), "the two forms of G agree")
    return q, g


def level_five_parts(x):
    """(real parts vanish, Q = 0, G = 0) for a nonzero x of A_5."""
    q, g = level_five_forms(x)
    return x[0] == x[16] == 0, q == (0, 0), g == (0, 0)


def check_level_five(x):
    """x is singular exactly when its two real parts vanish and Q or G does; returns the parts."""
    pure, q, g = level_five_parts(x)
    require((left_rank(x) < 32) == (pure and (q or g)), f"the criterion of level 5 at {x!r}")
    return pure, q, g


def sparse(entries):
    x = [F(0)] * 32
    for k, value in entries.items():
        x[k] = F(value)
    return x


def real_part_sides(x):
    """The sides mu^2 + 2 mu M and nu^2 + 4 nu kappa + 4 alpha^2 + 4 beta^2 of Corollary 4 of D6 and the sum of squares
    by which the real part of G exceeds their difference."""
    p, q0, q, r, s0, s = x[1:8], x[8], x[9:16], x[17:24], x[24], x[25:]
    m = dot(p, p) + dot(q, q) - dot(r, r) - dot(s, s)
    mu, nu = q0 * q0 - s0 * s0, 2 * q0 * s0
    alpha, beta, kappa = dot(p, r) - dot(q, s), dot(p, s) + dot(r, q), dot(p, r) + dot(q, s)
    squares = (dot(p, p) - dot(r, r) - dot(q, q) + dot(s, s)) ** 2 + 4 * (dot(p, q) - dot(r, s)) ** 2
    return mu * mu + 2 * mu * m, nu * nu + 4 * nu * kappa + 4 * alpha * alpha + 4 * beta * beta, squares


def real_part_bound(x):
    left, right, _ = real_part_sides(x)
    return left <= right


def real_part_by_bivectors(x):
    """The real part (N(a) - N(b))^2 - 4 |X|^2 - 4 <a, b>^2 + 4 |Y|^2 of G, with X and Y of Corollary 3 of D6."""
    a, b = x[:16], x[16:]
    x2, y2 = bivector_norms(x)
    return (dot(a, a) - dot(b, b)) ** 2 - 4 * x2 - 4 * dot(a, b) ** 2 + 4 * y2


def check_real_part(x):
    """The real part of G from the sides of Corollary 4 of D6 and from the bivectors of Corollary 3, for pure halves."""
    left, right, squares = real_part_sides(x)
    require(level_five_forms(x)[1][0] == left - right + squares, "the real part of G by the sides of Corollary 4")
    require(level_five_forms(x)[1][0] == real_part_by_bivectors(x), "the real part of G by the two bivectors")


def coupled_bounds(x):
    """|Y|^2 <= <a, b>^2 + |X|^2 and 4 |X|^2 <= (N(a) - N(b))^2 + 4 |Y|^2, for the zeros of G."""
    a, b = x[:16], x[16:]
    x2, y2 = bivector_norms(x)
    return y2 <= dot(a, b) ** 2 + x2, 4 * x2 <= (dot(a, a) - dot(b, b)) ** 2 + 4 * y2


def plane_factors(x):
    """The product of m^2 + (u_1 + y_2)^2 + (u_2 - y_1)^2 and m^2 + (u_1 - y_2)^2 + (u_2 + y_1)^2, which is G when the
    halves have no coordinates but the real ones and those of e1 and e2."""
    u1, u2, m, y1, y2 = ((x[k], x[16 + k]) for k in (1, 2, 8, 9, 10))
    factors = []
    for s in (1, -1):
        parts = [m, tuple(p + s * q for p, q in zip(u1, y2, strict=True))]
        parts.append(tuple(p - s * q for p, q in zip(u2, y1, strict=True)))
        squares = [complex_mul(w, w) for w in parts]
        factors.append(tuple(sum(w[k] for w in squares) for k in (0, 1)))
    return complex_mul(*factors)


def planar_zero_divisor(s, t, u):
    """An element with G = 0 for complex rational s, t and u = (u_1, u_2): m = i (s^2 + t^2) and y in the span of e1 and
    e2 with (u_1 + y_2)^2 + (u_2 - y_1)^2 + m^2 = 0, a factor of G on that plane."""
    ss, tt, st = complex_mul(s, s), complex_mul(t, t), complex_mul(s, t)
    m = (-ss[1] - tt[1], ss[0] + tt[0])
    y1 = tuple(u[1][k] - 2 * st[k] for k in (0, 1))
    y2 = tuple(ss[k] - tt[k] - u[0][k] for k in (0, 1))
    z = {1: u[0], 2: u[1], 8: m, 9: y1, 10: y2}
    return {i + 16 * k: value[k] for i, value in z.items() for k in (0, 1)}


def separate_planes(p1, q0, q2, r3, s4):
    """p = p1 e1, q = q0 + q2 e2, r = r3 e3, s = s4 e4."""
    return sparse({1: p1, 8: q0, 10: q2, 19: r3, 28: s4})


def level_five_case(x):
    """(left rank, the three sharper laws) of x."""
    return left_rank(x), level_five_sharp(x)


def d6():
    # (i) one element for each way to meet or miss the criterion: G alone, Q alone, neither, and a real part alone
    t = F(1, 1000)
    named = [
        ({1: 1, 10: 1, 24: 2}, (True, False, True)),
        ({1: 1, 9: 2, 10: 2, 24: 3}, (True, True, False)),
        ({1: 1, 18: 1, 3: t, 19: t}, (True, False, False)),
        ({1: 1, 10: 1, 2: t}, (True, False, False)),
        ({0: 1, 1: 1, 10: 1}, (False, False, True)),
    ]
    # q_0 = s_0 = 0: the pair (p - s, q + r) decides. With p = e1, s = e1 - t e2, q = (t - 1) e3, r = e3 the leading
    # terms cancel, p - s and q + r have size t, and x is singular with Q != 0; with s = 2 e1 - t e2, of the same
    # coordinate valuations, p - s keeps the size of e1 and x is regular
    for t in (F(1, 1000), F(-2, 7)):
        cancel = {1: 1, 11: t - 1, 19: 1, 25: 1, 26: -t}
        named += [(cancel, (True, False, True)), (cancel | {25: 2}, (True, False, False))]
    # p = e1 + e2, q = 0, r = s = e1: <a, b> = 1, and the pair (p - s, q + r) = (e2, e1) needs p_1 = s_1
    named.append(({1: 1, 2: 1, 17: 1, 25: 1}, (True, False, True)))
    # p = p_1 e1, q = q_0, r = 0, s = s_0 + s_2 e2 has X = 0, so G = 0 would force |q_0 s_0| = |p_1 s_2|; with equal
    # norms it keeps the three laws and is regular
    balanced = {1: 1, 8: 1, 24: F(1, 29), 26: F(41, 29)}
    named.append((balanced, (True, False, False)))
    # p = p_1 e1, q = q_0 + q_2 e2, r = r_3 e3, s = s_4 e4 with small q_0, r and s: G is the sum of squares below plus
    # 2 q_0^2 (p_1^2 + q_2^2 - r_3^2 - s_4^2), so x is regular for q_0 != 0; at q_0 = 0 and p_1 = q_2 it is singular
    t = F(1, 1000)
    apart = {1: 1, 8: t, 10: 1, 19: t, 28: t}
    named += [(apart, (True, False, False)), (apart | {8: 0}, (True, False, True))]
    for p1, q0, q2, r3, s4 in ((1, t, 1, t, t), (3, F(1, 2), -2, 1, F(2, 3)), (5, -1, 7, F(1, 9), 2)):
        form = (q0**4 + 2 * q0**2 * (p1**2 + q2**2 - r3**2 - s4**2) + (p1**2 - q2**2 - r3**2 + s4**2) ** 2, 0)
        require(level_five_forms(separate_planes(p1, q0, q2, r3, s4))[1] == form, "G on four separate units")
    require(not real_part_bound(sparse(apart)) and real_part_bound(sparse(apart | {8: 0})), "Corollary 4 excludes q_0")
    # p = p_1 e1, q = q_0 + q_2 e2, r = r_1 e1, s = s_0: with P = p_1 + i r_1 the form G is the product of
    # m^2 + (P + q_2)^2 and m^2 + (P - q_2)^2, so G = 0 forces |q_0| = |r_1|; split has v(q_0) = 2 v(r_1)
    split = {1: 1 - 5 * t / 4, 8: -t * t, 10: 1, 17: t, 24: t}
    named += [(split, (True, False, False)), ({1: 1 + t / 2, 8: -t, 10: 1, 17: t, 24: t / 2}, (True, False, True))]
    # zero divisors for which nu, alpha, beta and kappa differ from 0
    named += [
        (planar_zero_divisor((1, 1), (2, -1), ((1, 2), (3, -1))), (True, False, True)),
        (planar_zero_divisor((2, 1), (1, -3), ((-1, 1), (2, 5))), (True, False, True)),
        (planar_zero_divisor((1, 0), (F(1, 2), 1), ((3, 1), (1, -2))), (True, False, True)),
        ({1: 1, 8: 1, 24: 1, 26: 1}, (True, False, True)),  # singular, with the valuations of the balanced element
    ]
    got = ordered_map(check_level_five, [sparse(entries) for entries, _ in named], min_items=2)
    for (entries, want), parts in zip(named, got, strict=True):
        require(parts == want, f"parts of {entries}")
    # (ii) kernel elements x of y = e_i +- e_j, and the same x with one coordinate moved
    items = [
        (i, j, s, [F((5 * i + 3 * j + 2 * k) % 7 - 3) for k in range(32)])
        for i in range(1, 32)
        for j in range(i + 1, 32)
        for s in (-1, 1)
        if (i + 2 * j + s) % 11 == 0
    ]
    found = [x for x in ordered_map(level_five_zero_divisor, items) if x is not None]
    moved = [[c + (k == 1 + n % 31) for k, c in enumerate(x)] for n, x in enumerate(found)]
    parts = ordered_map(check_level_five, found + moved)
    hits = parts[: len(found)]
    require(sum(not q for _, q, _ in hits) >= 10 and sum(not g for _, _, g in hits) >= 5, "both components are met")
    require(sum(not (p and (q or g)) for p, q, g in parts[len(found) :]) >= 10, "regular neighbors are met")
    # (iii) the three sharper laws hold on the kernel elements and at the balanced element. Each case below also runs
    # with the halves exchanged. With a = e1 + (s + t) e8 + e10 and b = s e2 + t e9 the first law is an equality and x
    # is singular; at s = 2, t = 1 the coefficient 301/100 in place of 3 breaks the first two laws, with its square
    # still under 2 |b'|^2. At a = 3 e1 + e10, b = e2 + e9 the norms meet N(a) - N(b) = 2 w(a) + 2 w(b)
    every = (True, True, True)
    # z -> (1 + i) z takes the balanced element to turned and exchanges the roles of X and Y
    turned = {1: 1, 8: F(28, 29), 10: F(-41, 29), 17: 1, 24: F(30, 29), 26: F(41, 29)}
    breaks_real_part = apart | {17: t / 2}
    cases = [
        ({1: 1, 8: 3, 10: 1, 18: 2, 25: 1}, 28, every),
        ({1: 1, 8: F(301, 100), 10: 1, 18: 2, 25: 1}, 32, (False, False, True)),
        ({1: 1, 8: F(16, 3), 10: 1, 18: F(1, 3), 25: 5}, 28, every),
        ({1: 1, 8: 2, 10: 1, 25: 2}, 28, every),
        ({1: 3, 10: 1, 18: 1, 25: 1}, 28, every),
        (balanced, 32, every),
        (apart, 32, every),
        (split, 32, every),
        (turned, 32, every),
        (breaks_real_part, 32, every),
        # e1 breaks the second law alone, (e1, e1) the third alone and the next element the first alone; the others
        # stand between a law and a weaker one, with a sum of areas or a product of norms in place of an area
        ({1: 1}, 32, (True, False, True)),
        ({1: 1, 17: 1}, 32, (True, True, False)),
        ({1: 2, 8: 2, 10: 2, 24: 2, 26: -1}, 32, (False, True, True)),
        ({1: 1, 8: 1, 10: 1, 17: 2, 24: F(1, 2), 26: -1}, 32, (True, True, False)),
        ({2: 2, 3: 1, 8: 2, 9: -2, 24: -2, 26: -2}, 32, (True, True, False)),
        ({1: 2, 10: 1, 17: 1, 26: 1}, 32, (True, False, True)),
        ({1: 1, 9: 1}, 32, (True, False, True)),
        ({8: F(3, 2), 17: 1, 25: 1}, 32, (False, False, True)),
    ]
    elements = [sparse(entries) for entries, _, _ in cases]
    got = ordered_map(level_five_case, elements + [x[16:] + x[:16] for x in elements], min_items=2)
    for (entries, want, laws), one, two in zip(cases, got[: len(cases)], got[len(cases) :], strict=True):
        require(one == two == (want, laws), f"the rank and the laws at {entries}")
    require(all(laws == every for laws in ordered_map(level_five_sharp, found)), "the sharper laws of level 5")
    # the real part of G = 0 and Corollary 4 of D6 on the zero divisors above, with the halves exchanged as well; split
    # keeps Corollary 4 and the inequalities that follow from the real part, and the balanced element breaks one
    singular = found + [x for x, (_, r, _) in zip(elements, cases, strict=True) if r < 32]
    singular += [sparse(entries) for entries, (pure, q, g) in named if pure and (q or g)]
    generic = [x for x in singular if not level_five_parts(x)[1]]
    uneven = sum(dot(x[:16], x[:16]) != dot(x[16:], x[16:]) for x in generic)
    require(8 <= uneven < len(generic), "zero divisors with Q != 0, of equal and of different norms")
    require(all(real_part_bound(y) for x in generic for y in (x, x[16:] + x[:16])), "Corollary 4 of D6")
    pure = [x for x in moved + [sparse(entries) for entries, _ in named] if x[0] == x[16] == 0]
    require((len(found), len(pure)) == (51, 67), "49 of 51 neighbors and 18 named elements have halves of real part 0")
    ordered_map(check_real_part, pure, min_items=2)
    zeros = [x for x in singular if level_five_parts(x)[2]]
    require(all(coupled_bounds(x) == (True, True) for x in zeros), "the bounds between X and Y")
    # three of the regular cases: the balanced element breaks the first of these bounds alone and turned the second
    for entries, want in ((balanced, (False, True)), (turned, (True, False)), (split, (True, True))):
        require(coupled_bounds(sparse(entries)) == want, "regular elements against the bounds between X and Y")
        require(real_part_bound(sparse(entries)), "Corollary 4 holds at these elements")
    # the sides of Corollary 4 by hand, and a regular element with a positive right side that breaks it
    require(real_part_sides(sparse({1: 2, 8: 1, 17: 1})) == (7, 16, 9), "the sides at 2 e1 + e8 + e17")
    by_hand = sparse({1: 2, 8: 1, 9: 1, 17: 1, 24: 3, 26: 1})
    require(real_part_sides(by_hand) == (16, 104, 25), "the sides with nu, alpha, beta and kappa different from 0")
    x = sparse(breaks_real_part)
    left, right, _ = real_part_sides(x)
    require(left > right > 0 and not real_part_bound(x), "Corollary 4 fails with right side > 0")
    # Corollary 5: G is a product on the elements with coordinates in the plane of e1 and e2
    plane = [k + h for h in (0, 16) for k in (1, 2, 8, 9, 10)]
    in_plane = [sparse({k: pow(k + 2, n + 1, 101) % 7 - 3 for k in plane}) for n in range(40)]
    varied = all(any(x[j] != x[k] for x in in_plane) for j, k in itertools.combinations(plane, 2))
    require(varied and len({tuple(x) for x in in_plane}) == 40, "40 elements, no two coordinates equal on all of them")
    require(plane_factors(sparse({1: 1})) == (1, 0) and plane_factors(sparse({8: 2})) == (16, 0), "G at e1 and at 2 e8")
    require(sum(any(plane_factors(x)) for x in in_plane) >= 30, "elements of the plane with G != 0")
    require(all(plane_factors(x) == level_five_forms(x)[1] for x in in_plane), "G as a product on a plane")
    return (
        f"D6: singular exactly when the real parts vanish and Q or G does, on {len(found)} kernel elements, as many "
        f"neighbors and {len(named)} named elements; the two forms of G agree on each; the sharper laws hold there"
    )


if __name__ == "__main__":
    for fn in (d1, d2, d3, d4, d5, d6):
        print(fn())
