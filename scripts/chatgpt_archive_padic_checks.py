"""Exact checks behind the p-adic section of docs/notes/topics/chatgpt-archive-verified-results.md.

Each function decides one class of the claims that a screen of the ChatGPT export returned about p-adic numbers, and
raises when its statement fails: the product formula, sums of squares that vanish in Q_p with the octonion zero divisor
over Z/2^16 they give, the domains of the exponential and logarithm series, real series with p-adic weights, the basic
facts of Q_p and Z_p, three proposed norms on Cayley-Dickson algebras over Q_p and a fourth doubling formula, the
identities that a constant factor p^(-nu) leaves in place, finite geometric sums, the Connes distance on a complete
graph, cuts and covers of an interval of leaves in a binary tree, a carry lemma on bit streams, the solutions of
x^2 = 1 modulo p^n, the Vladimirov operator on Z/p^N with Kozyrev's eigenvalues, a lattice sum against Sierpinski's
constant, and the integer matrix K of scripts/sedenion_norm_defect_checks.py read modulo 2 and 3.

Arithmetic is exact (int, Fraction, sympy, python-flint) with three named exceptions: finite_sums and
lattice_inverse_squares compare floats (the second also 40-digit numbers) with stated values, and connes_distance
multiplies Gaussian integers below 2^53 as complex floats, which is exact. No value is drawn at random. Every loop
is serial and under 100 ms. Measured on the build host with the CI interpreter (CPython 3.14.7), warm, in two
sessions of different load: algebra_norms 33 to 66 ms, connes_distance 16 to 30 ms, vladimirov_on_ball 24 to 27 ms,
dyadic_tree 22 to 24 ms, carry_lemma 10 to 20 ms, weighted_real_series 10 ms, every other loop under 6 ms;
small_identities takes 0.10 to 0.15 s in SymPy simplification and lattice_inverse_squares 0.17 s in two Stieltjes
constants, which are no loops over items.

Usage:
    "$PYTHON" scripts/chatgpt_archive_padic_checks.py [--out FILE]
"""

from __future__ import annotations

import argparse
import functools
import itertools
import json
import math
import sys
from fractions import Fraction
from pathlib import Path

import mpmath
import sympy as sp
from flint import fmpz_mat, nmod_mat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "scripts"))
import sedenion_norm_defect_checks as norm_defect  # noqa: E402

from cd_core import cd_multiply_exact  # noqa: E402


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def vp(x: Fraction | int, p: int) -> int:
    """The p-adic valuation of a nonzero rational."""
    x = Fraction(x)
    require(x != 0, "the valuation of 0 is infinite")
    n, d, v = x.numerator, x.denominator, 0
    while n % p == 0:
        n //= p
        v += 1
    while d % p == 0:
        d //= p
        v -= 1
    return v


def abs_p(x: Fraction | int, p: int) -> Fraction:
    return Fraction(0) if x == 0 else Fraction(p) ** (-vp(x, p))


def vp_factorial(n: int, p: int) -> int:
    """Legendre's formula for v_p(n!)."""
    v = 0
    while n:
        n //= p
        v += n
    return v


def product_formula() -> dict[str, str]:
    """The product of |x|_p over the finite primes is 1/|x|, so it is 1 only at x = 1 or -1."""
    out = {}
    for x in (Fraction(12), Fraction(1, 7), Fraction(-45, 28), Fraction(1)):
        primes = {int(p) for p in sp.primefactors(x.numerator)} | {int(p) for p in sp.primefactors(x.denominator)}
        value = math.prod((abs_p(x, p) for p in sorted(primes)), start=Fraction(1))
        require(value == 1 / abs(x), f"product formula at {x}")
        out[str(x)] = str(value)
    require(out["12"] == "1/12" and out["1"] == "1", "the product is 1/12 at 12 and 1 at 1")
    return out


def hensel_sqrt(c: int, root: int, p: int, k: int) -> int:
    """A square root of c modulo p^k for odd p, from a unit root modulo p, by Newton steps."""
    require((root * root - c) % p == 0 and root % p != 0, f"{root} is no unit root of {c} modulo {p}")
    modulus, x = p, root % p
    while modulus < p**k:
        modulus = min(modulus * modulus, p**k)
        x = (x - (x * x - c) * pow(2 * x, -1, modulus)) % modulus
    require((x * x - c) % p**k == 0, f"the lift of {root} fails modulo {p}^{k}")
    return x


def sums_of_squares() -> dict[str, object]:
    """-1 is a sum of two squares in Q_p for odd p and of four in Q_2, with the octonion zero divisor that follows.

    Controls: 1 + a^2 is nonzero modulo a prime p = 3 (mod 4), and 1 + a^2 + b^2 + c^2 is nonzero modulo 8, so one
    square fewer does not suffice there.
    """
    k = 8
    odd = {}
    for p in (3, 5, 7, 11, 13):
        a, b = next((a, b) for b in range(p) for a in range(1, p) if (a * a + b * b + 1) % p == 0)
        lifted = hensel_sqrt(-(b * b + 1), a, p, k)
        require((lifted * lifted + b * b + 1) % p**k == 0, f"sum of squares modulo {p}^{k}")
        odd[str(p)] = [lifted, b]
        if p % 4 == 3:
            require(all((1 + a * a) % p for a in range(p)), f"-1 is a square modulo {p}")
    bits = 16
    x = 1
    for j in range(3, bits):
        require((x * x + 7) % 2**j == 0, f"x^2 + 7 modulo 2^{j}")
        if (x * x + 7) % 2 ** (j + 1):
            x += 2 ** (j - 1)
    require((x * x + 7) % 2**bits == 0 and x % 2 == 1, "x^2 = -7 modulo 2^16")
    require(
        all((1 + a * a + b * b + c * c) % 8 for a, b, c in itertools.product(range(8), repeat=3)),
        "four squares modulo 8",
    )
    w = [x, 2, 1, 1, 1, 0, 0, 0]
    conjugate = [w[0]] + [-v for v in w[1:]]
    product = cd_multiply_exact(8, w, conjugate)
    require(all(int(v) % 2**bits == 0 for v in product), "w conj(w) vanishes modulo 2^16")
    return {"odd_primes_modulus_power": k, "odd_primes": odd, "two_adic_bits": bits, "two_adic_root_of_minus_7": x}


def exp_log_series() -> dict[str, object]:
    """Where sum x^n/n! and sum (-1)^(n-1) x^n/n converge: by the valuations of their terms."""
    out: dict[str, object] = {}
    for p in (2, 3, 5, 7):
        low = [-vp_factorial(p**j, p) for j in (1, 2, 3, 4)]
        require(low == [-(p**j - 1) // (p - 1) for j in (1, 2, 3, 4)], f"v_{p}(1/n!) at powers of {p}")
        out[f"exp_at_1_p{p}"] = low
    for p in (3, 5, 7):
        require(all((n - vp_factorial(n, p)) * (p - 1) >= n * (p - 2) for n in range(1, 400)), f"exp({p}) in Q_{p}")
    require(all(n - vp_factorial(n, 2) == n.bit_count() for n in range(1, 2000)), "v_2(2^n/n!) is the digit sum of n")
    require(all(2**j - vp_factorial(2**j, 2) == 1 for j in range(11)), "the terms of exp(2) in Q_2 do not tend to 0")
    require(all(2 * n - vp_factorial(n, 2) > n for n in range(1, 2000)), "exp(4) in Q_2")
    partial = sum((Fraction(9**n, math.factorial(n)) for n in range(41)), start=Fraction(0))
    require(all(2 * n - vp_factorial(n, 3) > 41 for n in range(41, 400)), "tail of exp(9) in Q_3")
    require(vp(partial - 1, 3) == 2 and vp(partial - 10, 3) == 4, "exp(9) = 10 modulo 81 and no further")
    out["exp_9_minus_10_valuation"] = vp(partial - 10, 3)
    require(all(vp(Fraction(1, n), 7) <= 0 for n in range(1, 344)), "the terms of log(1 + 1) in Q_7")
    require(all(vp(Fraction(1, 7 * j + 1), 7) == 0 for j in range(49)), "infinitely many terms are units")
    return out


def weighted_real_series() -> dict[str, object]:
    """Real series with p-adic weights that the archive calls convergent, and one infinite product."""
    fibonacci = [0, 1]
    while len(fibonacci) < 301:
        fibonacci.append(fibonacci[-1] + fibonacci[-2])
    power = (1, 0)  # phi^n as a + b phi with phi^2 = phi + 1, phi = (1 + sqrt 5)/2
    for n in range(1, 301):
        power = (power[1], power[0] + power[1])
        require(power == (fibonacci[n - 1], fibonacci[n]), f"phi^{n} = F_{n - 1} + F_{n} phi")
        require(abs_p(n, 3) == (1 if n % 3 else Fraction(1, 3 ** vp(n, 3))), f"|{n}|_3")
    growth = [fibonacci[n] for n in (31, 61, 91)]  # phi^n >= F_n, and |n|_3 = 1 for n = 1 (mod 3)
    require(growth[0] < growth[1] < growth[2], "the lower bounds F_n of the terms |n|_3 phi^n grow")
    units = {str(p): sum(1 for n in range(1, 1001) if abs_p(n, p) == 1) for p in (2, 3, 5)}
    require(units == {"2": 500, "3": 667, "5": 800}, f"terms equal to 1 below 1001: {units}")
    for p in (2, 3):
        require(math.prod(Fraction(1, p**n) for n in range(1, 11)) == Fraction(1, p**55), "partial product of p^(-n)")
    return {"fibonacci_lower_bounds": growth, "unit_terms_below_1001": units}


def qp_basic_facts() -> dict[str, object]:
    """Z_p against Q_p, one-sided expansions, the norm of 1/3, and the 3-adic digits of 1/5."""
    for p, n in itertools.product((2, 3, 5), range(1, 7)):
        require(all((p * x - 1) % p**n for x in range(p**n)), f"p is a unit modulo {p}^{n}")
    require([abs_p(Fraction(1, 3**j), 3) for j in (1, 2, 3)] == [3, 9, 27], "|3^(-k)|_3 = 3^k")
    require(abs_p(Fraction(1, 3), 3) == 3 and abs_p(2, 3) == 1, "|1/3|_3 = 3 and |2|_3 = 1")
    v = vp(18, 3)
    require(
        v == 2 and 18 % 3**v == 0 and 18 % 3 ** (v + 1) != 0,
        "v_3(18) = 2 is the exponent of the largest power of 3 dividing 18",
    )
    require(abs_p(1000, 2) == Fraction(1, 8) and abs_p(1000, 5) == Fraction(1, 125), "|1000|_2 and |1000|_5")
    inverse = pow(5, -1, 3**9)
    digits = [(inverse // 3**i) % 3 for i in range(9)]
    require(digits == [2, 0, 1, 2, 1, 0, 1, 2, 1], f"3-adic digits of 1/5: {digits}")
    return {"digits_of_one_fifth_base_3": digits}


def doubled_variant(x: list[int], y: list[int]) -> list[int]:
    """(a, b)(c, d) = (a c - d conj(b), conj(a) d + c b), applied recursively to halves."""
    n = len(x)
    if n == 1:
        return [x[0] * y[0]]
    h = n // 2
    a, b, c, d = x[:h], x[h:], y[:h], y[h:]
    star_a, star_b = [a[0]] + [-v for v in a[1:]], [b[0]] + [-v for v in b[1:]]
    left = [u - v for u, v in zip(doubled_variant(a, c), doubled_variant(d, star_b), strict=True)]
    right = [u + v for u, v in zip(doubled_variant(star_a, d), doubled_variant(c, b), strict=True)]
    return left + right


def composition_defect(dim: int) -> tuple[int, int, int, int] | None:
    """The first basis quadruple at which N(x y) = N(x) N(y) fails for doubled_variant, by the polarized identity.

    N(x y) = N(x) N(y) for all x, y is the statement that <e_i e_k, e_j e_l> + <e_i e_l, e_j e_k> equals
    2 [i = j] [k = l] for all basis indices; every product of two basis elements is a signed basis element.
    """
    table = []
    for i in range(dim):
        row = []
        for k in range(dim):
            product = doubled_variant([int(t == i) for t in range(dim)], [int(t == k) for t in range(dim)])
            support = [t for t in range(dim) if product[t]]
            require(len(support) == 1 and abs(product[support[0]]) == 1, f"e_{i} e_{k} is no signed basis element")
            row.append((support[0], product[support[0]]))
        table.append(row)

    def inner(a: tuple[int, int], b: tuple[int, int]) -> int:
        return a[1] * b[1] if a[0] == b[0] else 0

    for i, j, k, m in itertools.product(range(dim), repeat=4):
        if inner(table[i][k], table[j][m]) + inner(table[i][m], table[j][k]) != 2 * int(i == j) * int(k == m):
            return (i, j, k, m)
    return None


def algebra_norms() -> dict[str, object]:
    """Three candidate norms on Cayley-Dickson algebras over Q_p, and the doubling formula of one conversation."""
    x, y = [1, 1], [1, -1]
    pair = [Fraction(v) for v in cd_multiply_exact(2, x, y)]
    require(pair == [2, 0], f"(1, 1)(1, -1) = {pair}")
    squares = [sum(abs_p(v, 3) ** 2 for v in vector) for vector in (x, y, pair)]
    require(squares == [2, 2, 1], f"sum of squared 3-adic norms: {squares}")
    require(min(abs_p(v, 3) for v in (1, 0, 0, 0)) == 0, "the minimum of the coordinate norms vanishes at 1")
    maxima = {}
    for p, u, v in ((2, [1, 1, 0, 0], [1, -1, 0, 0]), (5, [1, 2, 0, 0], [1, -2, 0, 0])):
        product = cd_multiply_exact(4, u, v)
        norms = [max(abs_p(Fraction(t), p) for t in vector) for vector in (u, v, product)]
        require(norms[0] * norms[1] == 1 and norms[2] == Fraction(1, p), f"maximum norm at p = {p}: {norms}")
        maxima[str(p)] = str(norms[2])
    defects = {dim: composition_defect(dim) for dim in (2, 4, 8, 16)}
    require(
        all(defects[dim] is None for dim in (2, 4, 8)) and defects[16] is not None, f"composition defects {defects}"
    )
    return {
        "squared_norm_sum": [str(s) for s in squares],
        "maximum_norm_of_product": maxima,
        "first_composition_defect_of_the_doubling": {str(dim): defect for dim, defect in defects.items()},
    }


def small_identities() -> dict[str, object]:
    """phi_p = 1 + p/phi_p, 4 + phi^3 and the periods of 2^k modulo p^m."""
    p = sp.symbols("p", positive=True)
    positive_root = (1 + sp.sqrt(1 + 4 * p)) / 2
    require(sp.simplify(positive_root - 1 - p / positive_root) == 0, "the positive root of x^2 - x - p is 1 + p/x")
    for q in (2, 6, 12):  # x^2 - x - q has the integer root 2, 3, 4
        root = (1 + math.isqrt(1 + 4 * q)) // 2
        require(root * root - root - q == 0, f"{root} is no root of x^2 - x - {q}")
        require(root == 1 + Fraction(q, root) and 1 + Fraction(1, root + q) != root, f"the two recurrences at q = {q}")
    small = (sp.sqrt(5) - 1) / 2
    require(sp.simplify(4 + small**3 - (2 + sp.sqrt(5))) == 0, "4 + ((sqrt 5 - 1)/2)^3 = 2 + sqrt 5")
    periods = {str(q): [int(sp.n_order(2, q**m)) for m in (1, 2, 3, 4)] for q in (3, 5, 7)}
    require(
        periods == {"3": [2, 6, 18, 54], "5": [4, 20, 100, 500], "7": [3, 21, 147, 1029]}, f"orders of 2: {periods}"
    )
    return {"orders_of_2_modulo_p_to_m": periods}


Matrix2 = tuple[tuple[Fraction, Fraction], tuple[Fraction, Fraction]]


def times_2x2(a: Matrix2, b: Matrix2) -> Matrix2:
    return (
        (a[0][0] * b[0][0] + a[0][1] * b[1][0], a[0][0] * b[0][1] + a[0][1] * b[1][1]),
        (a[1][0] * b[0][0] + a[1][1] * b[1][0], a[1][0] * b[0][1] + a[1][1] * b[1][1]),
    )


def scale_2x2(c: Fraction, a: Matrix2) -> Matrix2:
    return ((c * a[0][0], c * a[0][1]), (c * a[1][0], c * a[1][1]))


def constant_rescaling() -> dict[str, object]:
    """What multiplying by the real constant p^(-nu) does: nothing to shape statistics, a rescaling to a flow."""
    sample = [Fraction(k * k % 11) for k in range(1, 12)]

    def shape(values: list[Fraction]) -> tuple[Fraction, Fraction]:
        mean = sum(values, start=Fraction(0)) / len(values)
        m2, m3, m4 = (sum(((v - mean) ** r for v in values), start=Fraction(0)) / len(values) for r in (2, 3, 4))
        return m3**2 / m2**3, m4 / m2**2

    base = shape(sample)
    for q in (3, 5, 7):
        require(shape([v / q for v in sample]) == base, f"skewness and kurtosis under the factor 1/{q}")
    c, nu, p, beta, gamma, delta = sp.symbols("C_p nu p beta gamma delta", positive=True)
    unscaled = p**nu * c
    flow = sp.expand(p ** (-nu) * (-beta * unscaled + gamma * unscaled**2 + delta * unscaled**3))
    stated = -beta * c + gamma * p**nu * c**2 + delta * p ** (2 * nu) * c**3
    require(sp.simplify(sp.powsimp(flow - stated)) == 0, "flow of C_p = p^(-nu) C")
    fixed = -beta + gamma * c + delta * c**2  # its roots are the nonzero fixed points of the first flow
    moved = -beta + gamma * p**nu * (c / p**nu) + delta * p ** (2 * nu) * (c / p**nu) ** 2
    require(
        sp.simplify(sp.powsimp(moved - fixed)) == 0, "the fixed points of the second flow are p^(-nu) times the first"
    )
    quarter_turn = ((Fraction(0), Fraction(-1)), (Fraction(1), Fraction(0)))  # the generator of Z/4 acting on the plane
    scaled = scale_2x2(Fraction(1, 3), quarter_turn)
    square = times_2x2(quarter_turn, quarter_turn)
    require(times_2x2(scaled, scaled) == scale_2x2(Fraction(1, 9), square), "(c T(g))^2 = c^2 T(g^2)")
    require(times_2x2(scaled, scaled) != scale_2x2(Fraction(1, 3), square), "c T is a representation at c = 1/3")
    return {"squared_skewness": str(base[0]), "kurtosis": str(base[1])}


def finite_sums() -> dict[str, float]:
    """sum_(k=0)^N p^(-k(1-alpha)) at the four stated parameter sets, each to half a unit of its last stated digit."""
    stated = {
        (3, 0.5, 12): (2.364, 5e-4),
        (3, 1.0, 12): (13.0, 5e-2),
        (3, 1.5, 12): (1723.47, 5e-3),
        (5, 0.25, 10): (1.427, 5e-4),
    }
    out = {}
    for (p, alpha, n), (value, tolerance) in stated.items():
        total = math.fsum(p ** (-k * (1 - alpha)) for k in range(n + 1))
        require(abs(total - value) < tolerance, f"sum at {(p, alpha, n)}: {total}")
        out[f"{p},{alpha},{n}"] = round(total, 4)
    return out


def connes_distance() -> dict[str, object]:
    """On the complete graph K_n with every Dirac entry m, the squared distance of two points is 2/(n |m|^2).

    For a = diag(f) the commutator has entries m (f_j - f_i). M = 1 f^T - f 1^T satisfies (M M^T)^2 = c M M^T with
    c = n |f|^2 - (sum f)^2 and trace 2 c, so its norm is sqrt(c); and n (f_1 - f_2)^2 <= 2 c, with equality at
    f = e_1 - e_2, where c = 2 n. For complex f the same holds with M M^* and c = n |f|^2 - |sum f|^2, which is the sum
    of |f_i - f_j|^2 over pairs. The difference 2 c - n |f_1 - f_2|^2 is the sum of |f_1 + f_2 - 2 f_k|^2 over k > 2 and
    of 2 |f_i - f_j|^2 over the pairs beyond 2, so equality holds exactly when every other f_k is the mean of f_1 and
    f_2. The cycle C_n has effective resistance d (n - d)/n at graph distance d.
    """
    squared = {}
    for n in range(2, 7):
        vectors = [[1, -1] + [0] * (n - 2), [k * k % 5 - 2 for k in range(n)], [(-1) ** k * (k + 1) for k in range(n)]]
        for f in vectors:
            c = n * sum(v * v for v in f) - sum(f) ** 2
            m = fmpz_mat([[f[j] - f[i] for j in range(n)] for i in range(n)])
            g = m * m.transpose()
            require(g * g == c * g and sum(int(g[i, i]) for i in range(n)) == 2 * c, f"norm of the commutator at {f}")
            require(n * (f[0] - f[1]) ** 2 <= 2 * c, f"distance bound at {f}")
        squared[str(n)] = str(Fraction(2, n))
    for n in range(2, 6):  # Gaussian integers, whose products stay exact in complex floats
        z = [complex(k * k % 3 - 1, k * (k + 1) % 4 - 1) for k in range(n)]
        total = sum(z)
        c_complex = n * sum(v.real**2 + v.imag**2 for v in z) - (total.real**2 + total.imag**2)
        rows = [[z[j] - z[i] for j in range(n)] for i in range(n)]
        gram = [[sum(rows[i][k] * rows[j][k].conjugate() for k in range(n)) for j in range(n)] for i in range(n)]
        square = [[sum(gram[i][k] * gram[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
        require(
            c_complex > 0 and square == [[c_complex * v for v in row] for row in gram], f"complex commutator at {z}"
        )
        gap = z[0] - z[1]
        require(n * (gap.real**2 + gap.imag**2) <= 2 * c_complex, f"complex distance bound at {z}")
    for n in (3, 4):
        for point in itertools.product(range(-2, 3), repeat=n):
            bound = 2 * (n * sum(v * v for v in point) - sum(point) ** 2)
            rest = sum((point[0] + point[1] - 2 * v) ** 2 for v in point[2:])
            rest += 2 * sum((u - v) ** 2 for u, v in itertools.combinations(point[2:], 2))
            require(bound - n * (point[0] - point[1]) ** 2 == rest, f"sum-of-squares form of the bound at {point}")
    for n in (5, 6, 7):
        laplacian = sp.zeros(n, n)
        for i in range(n):
            laplacian[i, i] = 2
            laplacian[i, (i + 1) % n] = laplacian[i, (i - 1) % n] = -1
        reduced = laplacian[1:, 1:]  # vertex 0 grounded
        for d in range(1, n):
            source = sp.zeros(n - 1, 1)
            source[d - 1] = 1
            require(reduced.LUsolve(source)[d - 1] == sp.Rational(d * (n - d), n), f"resistance on C_{n} at {d}")
    return {"squared_distance_times_m_squared": squared}


UNREACHABLE = 1 << 30  # the cost of a leaf labeled against its membership; above every cut count


def cover(lo: int, hi: int, start: int, end: int) -> int:
    """Number of maximal aligned blocks of [lo, hi) inside [start, end)."""
    if end <= lo or hi <= start:
        return 0
    if start <= lo and hi <= end:
        return 1
    mid = (lo + hi) // 2
    return cover(lo, mid, start, end) + cover(mid, hi, start, end)


def cut(lo: int, hi: int, start: int, end: int) -> tuple[int, int]:
    """Fewest tree edges cut below [lo, hi) with its root on the side of the interval, and on the other side."""
    if hi - lo == 1:
        return (0, UNREACHABLE) if start <= lo < end else (UNREACHABLE, 0)
    if start <= lo and hi <= end:
        return 0, 2  # a root on the other side of its own leaves loses both child edges
    if end <= lo or hi <= start:
        return 2, 0
    mid = (lo + hi) // 2
    left, right = cut(lo, mid, start, end), cut(mid, hi, start, end)
    inside = min(left[0], left[1] + 1) + min(right[0], right[1] + 1)
    outside = min(left[1], left[0] + 1) + min(right[1], right[0] + 1)
    return inside, outside


def fewest_blocks(depth: int, start: int, end: int) -> int:
    """Fewest aligned blocks of the tree of this depth that partition [start, end), over every such partition."""
    best = [0] * (end + 1)
    for position in range(end - 1, start - 1, -1):
        sizes = [1 << k for k in range(depth + 1) if position % (1 << k) == 0 and position + (1 << k) <= end]
        best[position] = 1 + min(best[position + size] for size in sizes)
    return best[start]


def greedy_cover(depth: int, start: int, length: int) -> int:
    blocks, position, end = 0, start, start + length
    while position < end:
        size = 1 << depth if position == 0 else position & -position
        while position + size > end:
            size //= 2
        position += size
        blocks += 1
    return blocks


def dyadic_tree() -> dict[str, object]:
    """Intervals of leaves of the binary tree: partitions into aligned blocks at depths 3 to 6, edge cuts to depth 10.

    The canonical cover is compared with the minimum over every partition at depths 3 to 5. With a(D) the number of
    lengths 0 < L < 2^D whose interval [0, L) is cut off by fewer edges than the binary digit sum of L,
    b(D) = 2^D - a(D) satisfies b(D) = b(D - 1) + 2 b(D - 2) - b(D - 3) at D = 6 to 10.
    """
    below: dict[str, list[int]] = {}
    excess = -UNREACHABLE
    for depth in range(3, 7):
        n = 1 << depth
        for length in range(1, n + 1):
            require(cover(0, n, 0, length) == length.bit_count(), f"cover of [0, {length}) at depth {depth}")
            for start in range(n - length + 1):
                blocks = cover(0, n, start, start + length)
                require(greedy_cover(depth, start, length) == blocks, f"greedy cover at {(depth, start, length)}")
                if depth <= 5:
                    fewest = fewest_blocks(depth, start, start + length)
                    require(fewest == blocks, f"fewest blocks at {(depth, start, length)}: {fewest}")
                excess = max(excess, blocks - length.bit_count() - (length.bit_length() - 1))
        below[str(depth)] = [L for L in range(1, n) if min(cut(0, n, 0, L)) < L.bit_count()]
        require(min(cut(0, n, 0, 7)) == (1 if depth == 3 else 2), f"cuts of [0, 7) at depth {depth}")
    require(excess == 0 and below["3"] == [6, 7], f"excess {excess}, lengths below the digit sum {below['3']}")
    for depth in range(7, 11):
        below[str(depth)] = [L for L in range(1, 1 << depth) if min(cut(0, 1 << depth, 0, L)) < L.bit_count()]
    rest = {depth: (1 << depth) - len(below[str(depth)]) for depth in range(3, 11)}
    require(all(rest[d] == rest[d - 1] + 2 * rest[d - 2] - rest[d - 3] for d in range(6, 11)), f"recurrence of {rest}")
    return {
        "lengths_cut_below_digit_sum": {d: len(v) for d, v in below.items()},
        "largest_cover_excess_over_bound": excess,
    }


def carry_lemma() -> dict[str, object]:
    """v2(Phi f) >= v2(f) - 1 for Phi f = f xor (f and (f >> 1)) xor theta on bit streams, v2 the lowest set bit.

    The archived lemma assumes v2(theta) >= k for an arbitrary k and fails at k = 0. On b-bit streams the bound fails
    exactly when theta != 0 and v2(theta) < v2(f) - 1, at (2 4^(b-1) + 4)/3 - 2^b pairs; a pair with Phi f = 0 counts as
    holding, and there are 2^b - 1 of those. For every b >= 2: g = f xor (f and (f >> 1)) keeps the highest bit of f and
    has no bit below r = v2(f), so v2(g xor theta) = v2(theta) when v2(theta) < r, and it is at least r - 1 otherwise.
    The count is the sum over r = 2 to b - 1 of 2^(b-1-r) values f times 2^b - 2^(b-r+1) values theta. The loop replays
    b = 2 to 7.
    """

    def v2(value: int) -> int:
        return (value & -value).bit_length() - 1

    def phi(f: int, theta: int) -> int:
        return f ^ (f & (f >> 1)) ^ theta

    require(v2(phi(8, 1)) == 0 and v2(8) == 3, "f = 8, theta = 1 gives v2(Phi f) = 0 against v2(f) - 1 = 2")
    counts = {}
    for bits in range(2, 8):
        violations = zero_images = 0
        for f, theta in itertools.product(range(1, 1 << bits), range(1 << bits)):
            image = phi(f, theta)
            zero_images += image == 0
            fails = image != 0 and v2(image) < v2(f) - 1
            require(fails == (theta != 0 and v2(theta) < v2(f) - 1), f"the bound at f = {f}, theta = {theta}")
            violations += fails
        require(violations == (2 * 4 ** (bits - 1) + 4) // 3 - 2**bits, f"{violations} violations at {bits} bits")
        require(zero_images == 2**bits - 1, f"{zero_images} zero images at {bits} bits")
        counts[bits] = (violations, zero_images)
    pairs = 63 * 64
    return {
        "bits": 6,
        "violations": counts[6][0],
        "pairs_within_the_repaired_hypothesis": pairs - counts[6][0],
        "zero_images": counts[6][1],
        "violations_at_2_to_7_bits": [counts[bits][0] for bits in range(2, 8)],
    }


def unit_square_roots() -> dict[str, object]:
    """The number of x modulo p^n with x^2 = 1, against the stated coefficient (p - 1) p^(n - 1) of t^n."""
    counts, stated, first_difference = {}, {}, {}
    for p in (2, 3, 5):
        counts[str(p)] = [sum(1 for x in range(p**n) if (x * x - 1) % p**n == 0) for n in range(1, 5)]
        stated[str(p)] = [(p - 1) * p ** (n - 1) for n in range(1, 5)]
        first_difference[str(p)] = next(n for n in range(1, 5) if counts[str(p)][n - 1] != stated[str(p)][n - 1])
    require(counts == {"2": [1, 2, 4, 4], "3": [2, 2, 2, 2], "5": [2, 2, 2, 2]}, f"solutions of x^2 = 1: {counts}")
    require(
        first_difference == {"2": 4, "3": 2, "5": 1},
        f"first n at which the stated coefficient fails: {first_difference}",
    )
    return {"solutions": counts, "first_difference": first_difference}


@functools.cache
def vladimirov_weights(p: int, depth: int, alpha: int) -> tuple[int, ...]:
    """p^(v_p(z) (1 + alpha)) for the residues 0 < z < p^depth, and 0 at z = 0."""
    return (0, *(p ** (vp(z, p) * (1 + alpha)) for z in range(1, p**depth)))


def vladimirov_apply(p: int, depth: int, alpha: int, f: list[int]) -> list[int]:
    """(L f)(x) = sum over y != x of p^(k (1 + alpha)) (f(x) - f(y)), k = v_p(x - y), on Z/p^depth."""
    n = p**depth
    weight = vladimirov_weights(p, depth, alpha)
    return [sum(weight[(x - y) % n] * (f[x] - f[y]) for y in range(n)) for x in range(n)]


def vladimirov_on_ball() -> dict[str, list[int]]:
    """The Vladimirov operator of integer order alpha on functions on Z/p^N, with Kozyrev's eigenvalues.

    (L f)(x) = sum over y != x of p^(k (1 + alpha)) (f(x) - f(y)), k = v_p(x - y), is the integral of
    (f(x) - f(y)) |x - y|_p^(-(1 + alpha)) over Z_p times p^N, for f constant modulo p^N. W_j holds the f that depend on
    x modulo p^j and sum to 0 over each class modulo p^(j - 1); it has dimension (p - 1) p^(j - 1), and L acts on it as
    Lambda_j = p^N p^((j - 1) alpha) + p^(N - 1) (p - 1) (1 + p^alpha + ... + p^((j - 2) alpha)). For x in Z_p the
    integral over the complement of Z_p adds t f(x), t = (1 - 1/p)/(p^alpha - 1), so with the constant
    c = (p^alpha - 1)/(1 - p^(-1 - alpha)) of D^alpha the eigenvalue is c (Lambda_j / p^N + t) = p^(alpha j): the
    eigenvalue p^(alpha (1 - gamma)) of Kozyrev's wavelets (arXiv math-ph/0012019, Theorem 2) at scale gamma = 1 - j.

    With A_k the average over the classes modulo p^k and Lambda_0 = 0, L = Lambda_N - sum over k < N of
    (Lambda_(k+1) - Lambda_k) A_k. The A_k are nested projections, and W_j is the image of A_j - A_(j-1).
    """
    out = {}
    for p, depth, alpha in ((2, 4, 1), (3, 3, 1), (3, 3, 2), (5, 2, 1)):
        n = p**depth
        weight = vladimirov_weights(p, depth, alpha)
        apply = functools.partial(vladimirov_apply, p, depth, alpha)

        require(apply([1] * n) == [0] * n, "L annihilates the constants")
        point = apply([1] + [0] * (n - 1))
        require(any(point[1:]), "the indicator of a point is no eigenvector")
        eigenvalues: list[int] = []
        total = 1
        for j in range(1, depth + 1):
            eigenvalue = n * p ** ((j - 1) * alpha) + p ** (depth - 1) * (p - 1) * sum(
                p ** (k * alpha) for k in range(j - 1)
            )
            basis = []
            for a, (c, d) in itertools.product(range(p ** (j - 1)), itertools.combinations(range(p), 2)):
                low, high = a + c * p ** (j - 1), a + d * p ** (j - 1)
                f = [int(x % p**j == low) - int(x % p**j == high) for x in range(n)]
                require(apply(f) == [eigenvalue * v for v in f], f"L f = Lambda_{j} f at {(p, depth, alpha, a, c, d)}")
                if eigenvalues:
                    require(
                        apply(f) != [eigenvalues[0] * v for v in f],
                        f"a level {j} function has the eigenvalue of level 1",
                    )
                if c == 0:
                    basis.append(f)
            dimension = int(fmpz_mat(basis).rank())
            require(dimension == (p - 1) * p ** (j - 1), f"dim W_{j} = {dimension}")
            constant = Fraction(p**alpha - 1) / (1 - Fraction(1, p ** (1 + alpha)))
            tail = Fraction(p - 1, p) / (p**alpha - 1)
            require(constant * (Fraction(eigenvalue, n) + tail) == p ** (alpha * j), f"Kozyrev eigenvalue at level {j}")
            eigenvalues.append(eigenvalue)
            total += dimension
        levels = [0, *eigenvalues]
        require(sorted(set(levels)) == levels and total == n, f"{total} of {n} dimensions in distinct eigenspaces")
        row = [sum(weight)] + [-w for w in weight[1:]]  # L is a circulant; this is its row at x = 0
        for z in range(n):
            averaged = sum((levels[k + 1] - levels[k]) * p**k for k in range(depth) if z % p**k == 0)
            require(n * row[z] == (levels[depth] * n if z == 0 else 0) - averaged, f"averaging form at z = {z}")
        out[f"{p},{depth},{alpha}"] = eigenvalues
    require(out["3,3,1"] == [27, 99, 315], f"eigenvalues at p = 3, N = 3, alpha = 1: {out['3,3,1']}")
    return out


def lattice_inverse_squares() -> dict[str, float]:
    """The sum of |n|^(-2) over 0 < |n| <= R in Z^2 is 2 pi log R + K + o(1), K Sierpinski's constant 2.58498...

    The limit: let N(t) count the points with 0 < |n|^2 <= t, so N(t) = pi t + E(t) with E(t) = O(sqrt t). Partial
    summation turns the sum into pi log R^2 + pi + E(R^2)/R^2 + the integral of E(t)/t^2 over 1 < t < R^2, which gives
    K = pi + the integral of E(t)/t^2 over t > 1. The same summation of |n|^(-2 s), s > 1, gives
    pi s/(s - 1) + s times the integral of E(t)/t^(s + 1), so K is the finite part at s = 1 of the sum of |n|^(-2 s),
    which is 4 zeta(s) beta(s) with beta the L-function of the character modulo 4: K = pi gamma + 4 beta'(1).

    The function computes beta'(1) from Stieltjes constants at 1/4 and 3/4 and compares K at 30 digits with the closed
    form pi (2 gamma + 4 log Gamma(3/4) - log pi). The archive reports the difference near 2.58 and an extrapolated
    2.59295; the first agrees with K to two decimals and the second misses it by 0.008.
    """
    with mpmath.workdps(40):
        low, high = mpmath.mpf(1) / 4, mpmath.mpf(3) / 4
        digammas = mpmath.digamma(high) - mpmath.digamma(low)
        stieltjes = mpmath.stieltjes(1, high) - mpmath.stieltjes(1, low)
        beta_derivative = (stieltjes - mpmath.log(4) * digammas) / 4
        finite_part = mpmath.pi * mpmath.euler + 4 * beta_derivative
        closed_form = mpmath.pi * (2 * mpmath.euler + 4 * mpmath.loggamma(high) - mpmath.log(mpmath.pi))
        require(abs(finite_part - closed_form) < mpmath.mpf(10) ** -30, f"{finite_part} against {closed_form}")
        constant = float(finite_part)
    radius = 200
    quadrant = math.fsum(
        1 / (a * a + b * b) for a in range(1, radius + 1) for b in range(radius + 1) if a * a + b * b <= radius * radius
    )
    difference = 4 * quadrant - 2 * math.pi * math.log(radius)
    require(abs(difference - constant) < 2e-3, f"lattice sum minus 2 pi log R at R = {radius}: {difference}")
    require(abs(2.58 - constant) < 5e-3 and abs(2.59295 - constant) > 7e-3, "the two reported values against K")
    return {"sierpinski_constant": round(constant, 9), "difference_at_radius_200": round(difference, 5)}


def k_matrix_at_2_and_3() -> dict[str, int]:
    """K of sedenion_norm_defect_checks.py: det 2^7, rank 14 modulo 2, and K + 1 nilpotent of rank 7 modulo 3."""
    rows = norm_defect.defect_matrix()
    k = fmpz_mat(rows)
    one = fmpz_mat([[int(i == j) for j in range(21)] for i in range(21)])
    require(k * (k - one) == 2 * one, "K (K - 1) = 2")
    determinant = int(k.det())
    require(determinant == 2**7, f"det K = {determinant}")
    rank_2 = int(nmod_mat(rows, 2).rank())
    shifted = [[rows[i][j] + int(i == j) for j in range(21)] for i in range(21)]
    rank_3 = int(nmod_mat(shifted, 3).rank())
    require((k + one) * (k + one) == 3 * (k + one), "(K + 1)^2 = 3 (K + 1)")
    other = 2 * one - k
    require(other * other == 3 * other and other * (k + one) == 0 * one, "(2 - K)/3 is the complementary projector")
    require(rank_2 == 14 and rank_3 == 7, f"ranks modulo 2 and 3: {rank_2}, {rank_3}")
    return {
        "det": determinant,
        "two_adic_valuation_of_det": vp(determinant, 2),
        "rank_mod_2": rank_2,
        "rank_of_k_plus_1_mod_3": rank_3,
    }


def all_checks() -> dict[str, object]:
    return {
        "product_formula": product_formula(),
        "sums_of_squares": sums_of_squares(),
        "exp_log_series": exp_log_series(),
        "weighted_real_series": weighted_real_series(),
        "qp_basic_facts": qp_basic_facts(),
        "algebra_norms": algebra_norms(),
        "small_identities": small_identities(),
        "constant_rescaling": constant_rescaling(),
        "finite_sums": finite_sums(),
        "connes_distance": connes_distance(),
        "dyadic_tree": dyadic_tree(),
        "carry_lemma": carry_lemma(),
        "unit_square_roots": unit_square_roots(),
        "vladimirov_on_ball": vladimirov_on_ball(),
        "lattice_inverse_squares": lattice_inverse_squares(),
        "k_matrix_at_2_and_3": k_matrix_at_2_and_3(),
    }


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    text = json.dumps(all_checks(), indent=1, default=str) + "\n"
    if args.out:
        args.out.write_text(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
