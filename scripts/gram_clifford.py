"""Exact signed Gram checks. Optional package maps use --libraries."""

import argparse
import functools
import itertools
import math
import sys
from pathlib import Path

import numpy as np
import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a5_twist_moments as twist  # noqa: E402

cd_core = twist.cd_core
parallel = twist.parallel


def check(ok, context):
    if not ok:
        raise ValueError(context)


def hyper_row(job):
    import hypercomplex

    n, i = job
    algebra = hypercomplex.cayley_dickson_algebra(n.bit_length() - 1)
    basis = [algebra.e(j) for j in range(n)]
    for j, b in enumerate(basis):
        product = (basis[i] * b).coefficients()
        sign = cd_core.cd_sign(n, i, j)
        check(product == tuple(sign if k == i ^ j else 0 for k in range(n)), ("hypercomplex", n, i, j))
    return n


def left(n, i):
    return np.eye(n, dtype=np.int64)[:, np.arange(n) ^ i] * [cd_core.cd_sign(n, i, j) for j in range(n)]


def clifford(n):
    """Map ordered blades to operator words. Generator action determines every product."""
    from kingdon import Algebra

    m = {4: 2, 8: 7, 16: 8}[n]
    ga = Algebra(p=0, q=m)
    blades = [ga.blades.e]
    ops = [np.eye(n, dtype=np.int64)]
    for i in range(1, m + 1):
        g = ga.blades[f"e{i}"]
        blades.extend([b * g for b in blades])
        ops.extend([a @ left(n, i) for a in ops])
    for i in range(1, m + 1):
        for mask, b in enumerate(blades):
            ((key, sign),) = (ga.blades[f"e{i}"] * b).items()
            check(
                key == mask ^ (1 << (i - 1)) and np.array_equal(left(n, i) @ ops[mask], sign * ops[key]),
                ("kingdon", n, i, mask),
            )
    if n == 4:
        for i, j in itertools.product(range(4), repeat=2):
            check(list((blades[i] * blades[j]).items()) == [(i ^ j, cd_core.cd_sign(4, i, j))], ("quaternion", i, j))
    return (n, m, m * len(ops))


def packages():
    print("Kingdon (dimension, generators, products)", parallel.ordered_map(clifford, [4, 8, 16], min_items=1))
    rows = parallel.ordered_map(hyper_row, [(n, i) for n in (4, 8, 16, 32, 64) for i in range(n)])
    print("hypercomplex basis products", sum(rows))


def double(s, h):
    def sign(i, j):
        a, b = i % h, j % h
        if i < h:
            return s(a, b) if j < h else s(b, a)
        if j < h:
            return -s(a, b) if b else s(a, b)
        return s(b, a) if b else -1

    return sign


def lines(s, h):
    for i in range(h):
        check(s(i, 0) == s(0, i) == 1, "line or doubling identity")
        if i:
            check(s(i, i) == -1, "line or doubling identity")
        for j in range(1, h):
            if i and i != j:
                check(s(i, j) == -s(j, i) == s(j, i ^ j), "line or doubling identity")


def ab(s, t, i, j):
    if i == j:
        return (0, 0)

    def p(w):
        return s(i, t) * s(j, t) * s(i, w) * s(i ^ t, w)

    x, y = p(i ^ j), p(i ^ j ^ t)
    return ((x + y) // 2, (y - x) // 2)


# Every span of three binary labels embeds in F2^3. Its partially
# prescribed line signs extend by arbitrary choices on remaining lines.
triples = [(a, b, a ^ b) for a in range(1, 8) for b in range(a + 1, 8) if b < a ^ b]
check(len(triples) == 7, "line or doubling identity")


def local(signs):
    table = {(i, j): 1 if not i * j else -1 for i in range(8) for j in range(8)}
    for (a, b, c), v in zip(triples, signs, strict=True):
        for i, j in ((a, b), (b, c), (c, a)):
            table[i, j] = v
            table[j, i] = -v

    def s(i, j):
        return table[i, j]

    d = double(s, 8)
    lines(s, 8)
    lines(d, 16)
    for i, j in itertools.product(range(1, 8), repeat=2):
        check(ab(d, 8, i, j) == (0, int(i != j)), "line or doubling identity")
    for u in range(1, 8):
        reps = [i for i in range(1, 8) if i < i ^ u]
        for z in (0, 1):
            t = u + 8 * z
            center = u if z else 8

            def idx(i, r, u=u, z=z):
                return i if not r else (i ^ u if z else i + 8)

            for i, r in itertools.product(reps, range(2)):
                a = idx(i, r)
                check(ab(d, t, a, center) == ab(d, t, center, a) == (0, 1), "line or doubling identity")
                for j, side in itertools.product(reps, range(2)):
                    b = idx(j, side)
                    X, Y = ab(s, u, i, j)[:: 1 - 2 * z]
                    check(
                        ab(d, t, a, b) == (X if r == side or z else -X, Y if r == side else int(i == j) - Y),
                        "line or doubling identity",
                    )


def check_partition(n, t, reps, sign):
    """Check the native representative permutation and both channels before spectral tests."""
    h = n // 2
    u = t % h
    if not u:
        check(reps == list(range(1, h)), ("partition", n, t))
        for i, j in itertools.product(reps, repeat=2):
            check(ab(sign, t, i, j) == (0, int(i != j)), ("central", n, i, j))
        return
    high = t >= h
    center = u if high else h
    old = [i for i in range(1, h) if i < i ^ u]
    pairs = [(i, i ^ u if high else h + i) for i in old]
    check(sorted([center, *itertools.chain.from_iterable(pairs)]) == reps, ("partition", n, t))

    def parent(i, j):
        return cd_core.cd_sign(h, i, j)

    for i in reps:
        if i != center:
            check(ab(sign, t, i, center) == ab(sign, t, center, i) == (0, 1), ("center", n, t, i))
    for (i, r), (j, s) in itertools.product(pairs, repeat=2):
        a, b = ab(parent, u, i, j)
        x, y = (b, a) if high else (a, b)
        cross = (x if high else -x, int(i == j) - y)
        check(ab(sign, t, i, j) == ab(sign, t, r, s) == (x, y), ("same copy", n, t, i, j))
        check(ab(sign, t, i, s) == ab(sign, t, r, j) == cross, ("cross copy", n, t, i, j))


def block(job):
    n, t = job
    reps = [i for i in range(1, n) if i < i ^ t]
    indices = {pair: k for k, pair in enumerate(twist.pairs(n - 1))}
    rows = []

    def sign(i, j):
        return cd_core.cd_sign(n, i, j)

    check_partition(n, t, reps, sign)
    support = {indices[j, j ^ t] for j in reps}
    for i in reps:
        d = i ^ t
        row = dict(twist.phi_row((n, i, d, False)))
        check(all(k in support or not v for k, v in row.items()), ("outside XOR", n, t, i))
        values = [row.get(indices[j, j ^ t], 0) for j in reps]
        check(sum(map(abs, values)) <= n - 3, ("row bound", n, t, i))
        rows.append(values)
        first, second = left(n, i), left(n, d)
        product = first @ second
        check(np.array_equal(product.T, second @ first), "skew generators")
        for j, value in zip(reps, values, strict=True):
            if i == j:
                check(value == -1, "pure diagonal")
                continue
            a, b = ab(sign, t, i, j)
            gauge = sign(i, t) * sign(j, t)
            p, q = int(product[j, j ^ t]), int(product[j ^ t, j])
            check(value == 2 * gauge * a == -(p + q) and p - q == 2 * gauge * b, (n, t, i, j))
    m = sp.Matrix(rows)
    check(m.is_symmetric(), "symmetric block")
    check(min((sp.eye(len(reps)) - m.T * m).charpoly().all_coeffs()) >= 0, ("gap", n, t))
    if job == (64, 33):
        x = sp.Symbol("x")
        expected = (x - 19) ** 2 * (x - 3) ** 8 * (x + 1) ** 16 * (x + 21) * (x + 29) ** 2 * (x * x - 2 * x - 227)
        check(m.charpoly(x).as_expr() == sp.expand(expected), "D64 spectrum")
    return sum(abs(v) == 2 for row in rows for v in row)


@functools.lru_cache(maxsize=1)
def signs(n):
    return np.array([[cd_core.cd_sign(n, i, j) for j in range(n)] for i in range(n)], dtype=np.int64)


def channels(n, t):
    """Representatives and the complete channel matrices A and B of the mixed block t."""
    s = signs(n)
    reps = np.array([i for i in range(1, n) if i < i ^ t])
    i, j = reps[:, None], reps[None, :]
    x, y = (s[i, t] * s[j, t] * s[i, w] * s[i ^ t, w] for w in (i ^ j, i ^ j ^ t))
    a, b = (x + y) // 2, (y - x) // 2
    np.fill_diagonal(a, 0)
    np.fill_diagonal(b, 0)
    return reps, a, b


def spectrum(n, t):
    """Eigenvalues of A and B from the doubling recursion alone, with multiplicity."""
    if n == 2:
        return [], []
    h = n // 2
    u = t % h
    if not u:
        return [0.0] * (h - 1), [h - 2.0] + [-1.0] * (h - 2)
    k = h // 2 - 1
    a, b = spectrum(h, u)
    x, y = (b, a) if t > h else (a, b)
    root = math.sqrt(8 * k + 1)
    border = [(1 - root) / 2, (1 + root) / 2] + [1.0] * (k - 1) if k else [0.0]
    return [2 * v for v in x] + [0.0] * (k + 1), [2 * v - 1 for v in y] + border


def native_ends(job):
    """Extreme eigenvalues of the native A and B, after their spectra match the recursion."""
    n, t = job
    ends = []
    for name, native, derived in zip("AB", channels(n, t)[1:], spectrum(n, t), strict=True):
        check(np.array_equal(native, native.T), ("symmetric channel", name, n, t))
        values = np.linalg.eigvalsh(native.astype(float))
        check(np.allclose(values, sorted(derived), rtol=0, atol=1e-9 * n), ("spectrum", name, n, t))
        ends += [values[0], values[-1]]
    return ends


def difference_low(n):
    """Integer eigenvector of B at t = 1 with eigenvalue 1 - n/4, as a map from label to entry."""
    low = {2: 1, 4: -1}
    m = 8
    while m < n:
        low |= {i + m: -c for i, c in low.items()}
        m *= 2
    return low


def extreme_vectors(n):
    """Integer eigenvectors at both ends of the A and B intervals, for n at least 8."""

    def attained(name, t, which, entries, value):
        reps, *pair = channels(n, t)
        v = np.array([entries.get(int(i), 0) for i in reps])
        check(v.any() and np.array_equal(pair[which] @ v, value * v), (name, n))

    u = n // 4
    attained("B minimum", 1, 1, difference_low(n), 1 - u)
    attained("B maximum", 2 * u, 1, dict.fromkeys(range(1, 2 * u), 1), 2 * u - 2)
    if n == 8:
        check(not any(channels(n, t)[1].any() for t in range(1, n)), ("A vanishes", n))
        return
    low = difference_low(n // 2)
    attained("A minimum", 2 * u + 1, 0, low | {i ^ 1: c for i, c in low.items()}, 2 - u)
    attained("A maximum", 3 * u, 0, {i: 1 for i in range(1, 2 * u) if i != u}, 2 * u - 4)


def check_spectra(n):
    """Compare every native spectrum with the recursion; return the extreme eigenvalues of A and B over t."""
    extreme_vectors(n)
    rows = np.array(parallel.ordered_map(native_ends, [(n, t) for t in range(1, n)]))
    return rows[:, 0].min(), rows[:, 1].max(), rows[:, 2].min(), rows[:, 3].max()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--libraries", action="store_true", help="also check hypercomplex and kingdon")
    args = parser.parse_args()
    parallel.ordered_map(local, list(itertools.product((-1, 1), repeat=7)))
    for n in (4, 8, 16, 32, 64):
        count = sum(parallel.ordered_map(block, [(n, t) for t in range(1, n)]))
        check(count == (n - 2) * (n - 4) * (n - 8) // 8, ("cancellation count", n))
        print(n, "mixed entries of magnitude two", count)
    for n in (8, 16, 32, 64, 128, 256):
        ends = check_spectra(n)
        check(np.allclose(ends, (2 - n / 4, n / 2 - 4, 1 - n / 4, n / 2 - 2), rtol=0, atol=1e-9 * n), ("ends", n))
        print(n, f"spectra match; extreme mixed eigenvalues {2 * ends[0] - 1:.9f} {2 * ends[1] - 1:.9f}")
    if args.libraries:
        packages()


if __name__ == "__main__":
    main()
