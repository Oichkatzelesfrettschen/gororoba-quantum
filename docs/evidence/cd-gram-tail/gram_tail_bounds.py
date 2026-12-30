"""Run from the gororoba-quantum root with the pinned replay interpreter."""

import json
import sys
from fractions import Fraction as F
from math import comb, factorial
from pathlib import Path

root = Path(__file__).resolve().parents[3]
folder = root / "docs/evidence/cd-gram-limit"
sys.path[:0] = [str(root / "gororoba_quantum"), str(folder)]
from characters import check, parallel  # noqa: E402

from cd_core import cd_sign  # noqa: E402


def require(test: object, label: str) -> None:
    if not test:
        raise ArithmeticError(label)


def split(pair: tuple[int, int]) -> tuple[int, int]:
    n, r = pair
    d, m, h = 1 << n, 1 << r, 1 << (n - r)
    count = rejected = 0
    for a in range(d):
        u, i = divmod(a, m)
        for b in range(d):
            v, j = divmod(b, m)
            if not (i and j and i != j):
                continue
            expected = cd_sign(d, a, b)
            partial = cd_sign(m, i, j) * 1j ** ((u.bit_count() + v.bit_count()) % 4)
            require(partial * 1j ** ((u ^ v).bit_count() % 4) == expected, "phase")
            count += 1
            rejected += partial != expected
    for mask in range(h):
        trace = sum((-1) ** (u.bit_count() + (u & mask).bit_count()) for u in range(h))
        require(trace == h * (mask == h - 1), "complement pair")
    return count, rejected


def blocks() -> None:
    rows = parallel.ordered_map(split, [(n, r) for n in range(2, 9) for r in range(1, n)])
    require(tuple(map(sum, zip(*rows, strict=True))) == (381696, 286008), "phase coverage")


def coefficient(t: int, moments: list[F]) -> F:
    # Integral of the truncated odd sine series at 2+s and 2-s.
    total = F()
    for j in range(8 * t * t):
        q = 2 * j + 1
        value = sum(comb(q, 2 * k) * 2 ** (q - 2 * k) * moments[k] for k in range(j + 1))
        total += F(2 * (-1) ** j * t**q, factorial(q) * q * (q + 1)) * value
    return total


def main() -> None:
    import sympy as sp

    blocks()
    m = list(map(F, json.loads((folder / "record.json").read_text())["moments"]))
    check()
    require(
        m == list(map(F, ["1", "1", "2", "5", "2216/155", "87970/1953", "63332348/413385", "5019681961/9035415"])),
        "moment inputs",
    )
    # The point mass at s=2 leaves only the argument 4 in the sine sum.
    point = coefficient(8, [F(4**k) for k in range(512)])
    direct = sum(
        (F((-1) ** j * 32 ** (2 * j + 1), factorial(2 * j + 1) * (2 * j + 1) * (2 * j + 2)) for j in range(512)), F()
    )
    require(point == direct, "degree 1023")
    s, u = sp.symbols("s u")
    p = sp.Add(*((-1) ** j * ((2 + s) * u) ** (2 * j + 1) / factorial(2 * j + 1) for j in range(8)))
    both = sp.Poly(sp.integrate(sp.expand((1 - u) * (p + p.subs(s, -s)) / u), (u, 0, 1)), s)
    exact = sum(both.nth(2 * k) * m[k] for k in range(8))
    a = coefficient(1, m)
    require(
        a == F(79254773915775719813311, 47308783921369850880000) and exact == a and both.degree() == 14,
        "Fejer polynomial",
    )
    print("A_0", a)
    poly = 8589885241455 * s**3 - 25645328554860 * s**2 + 13991143394370 * s - 12118769228
    require(all(v > 0 for v in sp.Poly(poly.subs(s, s + 4), s).all_coeffs()), "upper ray")
    upper = sum(sp.Poly(poly**2, s).nth(k) * m[k] for k in range(7)) / poly.subs(s, 4) ** 2
    require(upper == sp.Rational(5637793722697, 195379853383612), "upper bound")
    print("upper", upper)
    w = sum(sp.Poly((s - 4) * (s * (s - 1) * (s - 2)) ** 2, s).nth(k) * m[k] for k in range(8))
    require(w == sp.Rational(197991253, 63247905), "witness value")
    require(w**23 > factorial(23) ** 7 * sp.Rational(8, 10**10) ** 16, "lower")
    print("witness", w)


if __name__ == "__main__":
    main()
