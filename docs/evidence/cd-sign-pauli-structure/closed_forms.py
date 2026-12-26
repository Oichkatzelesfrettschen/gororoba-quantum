"""Closed form of the flip-set sizes |F_p| and the degrees of f_n and of the associator sign, against cd_core.cd_sign.

Usage: closed_forms.py --check | --self-test
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
from cd_core import cd_sign  # noqa: E402
from parallel import ordered_map  # noqa: E402


def require(ok, message):
    if not ok:
        raise ValueError(message)


def size(p, n, first=-1):
    """|F_p| at level n: x = 1 at the seed, then x -> 2x + e for each higher bit, and e changes sign after a bit 1."""
    if not p:
        return 0
    x, e = 1, first
    for j in range(3 if p & 7 else (p & -p).bit_length(), n):
        x = 2 * x + e
        if p >> j & 1:
            e = -e
    return 2 * x


def flip_size(item):
    """|F_p| as the distance of row p to its closest affine function (Walsh transform); n >= 4."""
    n, p = item
    d = 1 << n
    w = [cd_sign(d, p, q) for q in range(d)]
    step = 1
    while step < d:
        for i in range(0, d, 2 * step):
            for j in range(i, i + step):
                w[j], w[j + step] = w[j] + w[j + step], w[j] - w[j + step]
        step *= 2
    return (d - max(map(abs, w))) // 2


def flip_sizes(n):
    return ordered_map(flip_size, [(n, p) for p in range(1 << n)])


def degree(bits, variables):
    a = list(bits)
    for i in range(variables):
        for x in range(1 << variables):
            if x >> i & 1:
                a[x] ^= a[x ^ 1 << i]
    return max((x.bit_count() for x in range(1 << variables) if a[x]), default=-1)


def bits(n):
    d = 1 << n
    return [[int(cd_sign(d, p, q) < 0) for q in range(d)] for p in range(d)]


def t(p, q):
    return int(p > 0 and q > 0 and p != q)


def doubled(f, p, q):
    """f_(m+1) from f_m by the formula of the README, "Degrees for every n"."""
    d = len(f)
    (ph, p0), (qh, q0) = divmod(p, d), divmod(q, d)
    return f[p0][q0] ^ (qh & t(p0, q0)) ^ (ph & (1 ^ int(q0 == 0))) ^ (ph & qh)


def check_doubling(m):
    f, g = bits(m), bits(m + 1)
    require(all(g[p][q] == doubled(f, p, q) for p in range(2 << m) for q in range(2 << m)), f"doubling at m = {m}")


def check_degrees(n):
    f, d = bits(n), 1 << n
    require(degree([f[p][q] for p in range(d) for q in range(d)], 2 * n) == n, f"degree of f_{n}")
    if n < 6:
        s = [f[p][q] ^ f[p ^ q][r] ^ f[q][r] ^ f[p][q ^ r] for p in range(d) for q in range(d) for r in range(d)]
        require(degree(s, 3 * n) == n, f"degree of the associator sign at n = {n}")


def check():
    for n in range(4, 10):
        sizes = flip_sizes(n)
        require(sizes == [size(p, n) for p in range(1 << n)], f"closed form at n = {n}")
        require(max(sizes) == sizes[9] == 2 ** (n - 2) - 2, f"maximum at n = {n}")
    ordered_map(check_doubling, list(range(1, 8)))
    ordered_map(check_degrees, list(range(3, 8)))
    print("closed forms: pass")


def self_test():
    sizes = flip_sizes(5)
    require(sizes != [size(p, 5, first=1) for p in range(32)], "a wrong first sign is rejected")
    f, g = bits(3), bits(4)
    f[1][2] ^= 1
    require(any(g[p][q] != doubled(f, p, q) for p in range(16) for q in range(16)), "a flipped entry is rejected")
    require(degree([0] * 8, 3) == -1 and degree([0] * 7 + [1], 3) == 3, "degree engine")
    print("self-test: 3 controls pass")


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        check()
    elif sys.argv[1:] == ["--self-test"]:
        self_test()
    else:
        raise SystemExit(__doc__)
