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


def printed_element():
    """((0, t), (t + i t, 1 + i + j)) of A_5, Question 9.2 of arXiv 0905.2987, from i = e_1, j = e_2, t = e_4 in A_3."""
    one, i, j, t = (np.eye(8, dtype=np.int64)[k] for k in (0, 1, 2, 4))
    return np.concatenate([0 * t, t, t + left(i) @ t, one + i + j]).tolist()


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


def partner_nullity(item):
    """Nullity in A_(n+1) of (a, a e_k), for a pure a of A_n with a_k = 0; the two halves have equal norm."""
    a, k = item
    b = left(a)[:, k].tolist()
    require(sum(x * y for x, y in zip(a, b, strict=True)) == 0 and b[0] == 0, "a e_k is pure and orthogonal to a")
    return nullity(left([*a, *b]))


def partner_items():
    """Pure elements with a component at the newest unit, whose doubly pure part has the four-dimensional kernel."""
    tilted = [3 * x for x in witness()]
    tilted[16] = 8
    out = [(tilted, k) for k in range(1, 32) if tilted[k] == 0]
    for level in (3, 4, 5, 6):
        a = sample(level, 3)
        a[1 << (level - 1)] = 7
        out += [(a, k) for k in range(1, 1 << level) if a[k] == 0]
        a = [*a]
        a[1] = a[2] = a[-1] = 0
        out += [(a, k) for k in (1, 2, len(a) - 1)]
    return out


def slice_identity(level):
    """U = -T R_v on W, for v = 3 e_1 + 4 e_2: T x = a x - (x v)(a v) and U x = (x v) a + (a v) x, times |v|^2 = 25."""
    d = 1 << level
    v = np.zeros(d, dtype=np.int64)
    v[1:3] = 3, 4
    a = np.array(sample(level, 3), dtype=np.int64)
    a[d // 2] = 7
    a = 25 * a - int(a @ v) * v
    one = np.eye(d, dtype=np.int64)
    units = [left(row) for row in one.tolist()]

    def right(y):
        return np.stack([m @ y for m in units], axis=1)

    rv = right(v)
    av = left(a.tolist()) @ v
    w = 25 * one - np.outer(v, v)
    w[0, 0] = 0
    t = 25 * left(a.tolist()) - right(av) @ rv
    u = right(a) @ rv + left(av.tolist())
    require(not ((25 * u + t @ rv) @ w).any(), "the two halves of the product")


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
    printed = printed_element()
    require(printed == [int(i in (12, 20, 21, 24, 25, 26)) for i in range(32)], "the coordinates of Question 9.2")
    require(nullity(shifted_square(printed)) == 4 and nullity(left(printed)) == 0, "the element of Question 9.2")
    for level in (3, 4, 5):
        slice_identity(level)
    items = [(level, base) for level in range(3, 8) for base in (3, 5)]
    found = dict(zip(items, ordered_map(unit_nullity, items), strict=True))
    require(all(v == (8 if n < 5 else 4) for (n, _), v in found.items()), f"nullities {found}")
    partners = ordered_map(partner_nullity, partner_items())
    require(min(partners) >= 4, "a partner a e_k that is no zero divisor")
    print(f"unit eigenspace: pass, {len(partners)} partners")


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
    # a + 5 u with b = (5 / 2) a~ is a rotation of (a, |a| u) and stays invertible, so a partner can fail.
    b = left(a)[:, 16]
    require(
        nullity(left([*(3 * np.array(a) + 8 * np.eye(32, dtype=np.int64)[16]).tolist(), *(5 * b).tolist()])) == 0,
        "a bad partner",
    )
    print("self-test: 4 controls pass")


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        check()
    elif sys.argv[1:] == ["--self-test"]:
        self_test()
    else:
        raise SystemExit(__doc__)
