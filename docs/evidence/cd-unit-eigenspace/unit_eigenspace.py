"""The eigenspace of L_a^2 at -|a|^2 for doubly pure a, against Moreno's Theorem 3.5; exact arithmetic.

Usage: unit_eigenspace.py --check | --self-test
Notation of the README: A_n has dimension d = 2^n and newest unit u = e_(d/2); H_a = span(e_0, a, a u, u).
"""

import sys
from pathlib import Path

import flint
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
from cd_core import cd_sign  # noqa: E402
from parallel import ordered_map  # noqa: E402

WITNESS = (1, 2, 12, 25)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def left(y):
    d = len(y)
    m = np.zeros((d, d), dtype=np.int64)
    for i in range(d):
        if y[i]:
            for j in range(d):
                m[i ^ j, j] = cd_sign(d, i, j) * y[i]
    return m


def witness():
    return [int(i in WITNESS) for i in range(32)]


def shifted_square(y):
    """S = L_y^2 + |y|^2."""
    m = left(y)
    return m @ m + sum(v * v for v in y) * np.eye(len(y), dtype=np.int64)


def nullity(m):
    return len(m) - flint.fmpz_mat(m.tolist()).rank()


def sample(level, base):
    """A doubly pure element with fixed small integer coordinates."""
    d = 1 << level
    y = [pow(base, 40 + i, 10007) % 13 - 6 for i in range(d)]
    y[0] = y[d // 2] = 0
    return y


def unit_nullity(item):
    s = shifted_square(sample(*item))
    require(int(np.trace(s)) == 0, "trace of L_a^2 + |a|^2")
    return nullity(s)


def certificate(a):
    """T and F = 4 P with T S = 16 - 4 F, for P the orthogonal projection onto H_a, |a|^2 = 4."""
    s, one = shifted_square(a), np.eye(32, dtype=np.int64)
    b = left(a)[:, 16]
    f = np.outer(a, a) + np.outer(b, b)
    f[0, 0] += 4
    f[16, 16] += 4
    # q(x) = (x^2 + 8 x + 8)(x^2 - 8)(x - 2)(x - 4) = x r(x) - 512, and T = r(S) / 32.
    q = np.poly1d([1, 8, 8]) * np.poly1d([1, 0, -8]) * np.poly1d([1, -2]) * np.poly1d([1, -4])
    t = np.zeros((32, 32), dtype=np.int64)
    for c in q.coeffs[:-1]:
        t = t @ s + int(c) * one
    require(not (t % 32).any(), "T is integral")
    return t // 32, f, s


def check_certificate(t, f, s):
    require(np.array_equal(t @ s, 16 * np.eye(32, dtype=np.int64) - 4 * f), "T S = 16 - 4 F")


def check():
    a = witness()
    t, f, s = certificate(a)
    check_certificate(t, f, s)
    require(not (s @ f).any() and nullity(s) == 4, "the kernel of S is H_a")
    for c in (2, -2):
        require(nullity(left(a + [c * int(i == 16) for i in range(32)])) == 0, "(a, +-2 u) is invertible")
    items = [(level, base) for level in range(3, 8) for base in (3, 5)]
    found = dict(zip(items, ordered_map(unit_nullity, items), strict=True))
    require(all(v == (8 if n < 5 else 4) for (n, _), v in found.items()), f"nullities {found}")
    print("unit eigenspace: pass")


def self_test():
    a = witness()
    t, f, s = certificate(a)
    s[0, 13] += 1
    try:
        check_certificate(t, f, s)
    except ValueError:
        pass
    else:
        raise RuntimeError("accepted a wrong matrix")
    # An alternative element: e_1 has S = 0, so the nullity engine must read 32 there.
    require(nullity(shifted_square([int(i == 1) for i in range(32)])) == 32, "e_1 is alternative")
    # e_1 + e_10 is a zero divisor of A_4 in A_5, so the invertibility test can fail.
    require(nullity(left([int(i in (1, 10)) for i in range(16)])) == 4, "a zero divisor is seen")
    print("self-test: 3 controls pass")


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        check()
    elif sys.argv[1:] == ["--self-test"]:
        self_test()
    else:
        raise SystemExit(__doc__)
