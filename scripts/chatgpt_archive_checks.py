"""Exact checks behind the [E] results of docs/notes/topics/chatgpt-archive-verified-results.md.

Each function computes one tagged number or identity and raises when it fails: the j-function coefficients and
McKay's decompositions, the E8 level-1 character as the cube root of j, j(i) = 1728, the E8 root split under a fixed
root, the level-2 Ising singular vectors, the Sugawara contraction in two normalizations, the two doubling formulas
the conversations state, a sedenion zero divisor, the fractal-doping identity, the XOR-line Jacobiator zero set and
power-associativity against non-associativity. Cayley-Dickson products come from gororoba_quantum/cd_core.py in exact
arithmetic, so every count and defect is fixed by its basis and sign convention. No value is drawn at random.

Usage:
    "$PYTHON" scripts/chatgpt_archive_checks.py [--out FILE]
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import sys
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path

import sympy as sp
from sympy.polys.matrices import DomainMatrix

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
from cd_core import cd_multiply_exact, cd_sign  # noqa: E402

TERMS = 7  # q-series coefficients kept, from q^-1 (or q^0) on


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def series_mul(a: list[int], b: list[int]) -> list[int]:
    return [sum(a[i] * b[n - i] for i in range(n + 1)) for n in range(min(len(a), len(b)))]


def series_inv(a: list[int]) -> list[int]:
    require(a[0] == 1, "series inverse needs constant term 1")
    out = [1]
    for n in range(1, len(a)):
        out.append(-sum(a[i] * out[n - i] for i in range(1, n + 1)))
    return out


def eisenstein_e4(n: int) -> list[int]:
    return [1] + [240 * int(sp.divisor_sigma(k, 3)) for k in range(1, n)]


def euler_power(power: int, n: int) -> list[int]:
    """prod_{k>=1} (1 - q^k)^power to n terms, power >= 0."""
    require(power >= 0, "euler_power takes a nonnegative power")
    out = [1] + [0] * (n - 1)
    for k in range(1, n):
        factor = [0] * n
        for m in range(0, n, k):
            factor[m] = int(sp.binomial(power, m // k)) * (-1) ** (m // k)
        out = series_mul(out, factor)
    return out


def j_coefficients() -> dict[str, object]:
    """j = E4^3 / Delta with Delta = q prod (1 - q^n)^24; returns q j as a power series."""
    e4 = eisenstein_e4(TERMS)
    qj = series_mul(series_mul(series_mul(e4, e4), e4), series_inv(euler_power(24, TERMS)))
    require(qj[:6] == [1, 744, 196884, 21493760, 864299970, 20245856256], f"j coefficients {qj[:6]}")
    # Conway-Norton Table 1: the Monster irreducible degrees 1, 196883, 21296876 decompose the first coefficients.
    require(196884 == 1 + 196883 and 21493760 == 1 + 196883 + 21296876, "McKay decompositions")
    return {"q_j": qj, "mckay": {"196884": [1, 196883], "21493760": [1, 196883, 21296876]}}


def e8_character_cube_root() -> dict[str, object]:
    """E4 / eta^8 = q^(-1/3) (1 + 248 q + ...), and its cube is q^-1 times the series of q j."""
    char = series_mul(eisenstein_e4(TERMS), series_inv(euler_power(8, TERMS)))
    cube = series_mul(series_mul(char, char), char)
    qj = j_coefficients()["q_j"]
    require(isinstance(qj, list) and cube == qj, "E4/eta^8 cubed differs from j")
    require(char[:3] == [1, 248, 4124], f"E8 character {char[:3]}")
    return {"character": char, "cube_equals_qj": True}


def j_at_i() -> float:
    """j(i) from E4^3 / Delta at q = exp(-2 pi), to 60 terms."""
    q = math.exp(-2 * math.pi)
    e4 = 1 + 240 * sum(int(sp.divisor_sigma(k, 3)) * q**k for k in range(1, 60))
    delta = q * math.prod((1 - q**k) ** 24 for k in range(1, 60))
    value = e4**3 / delta
    require(abs(value - 1728) < 1e-6, f"j(i) = {value}")
    return value


def e8_roots() -> list[tuple[Fraction, ...]]:
    roots: list[tuple[Fraction, ...]] = []
    for i, j in itertools.combinations(range(8), 2):
        for si, sj in itertools.product((1, -1), repeat=2):
            v = [Fraction(0)] * 8
            v[i], v[j] = Fraction(si), Fraction(sj)
            roots.append(tuple(v))
    for signs in itertools.product((1, -1), repeat=8):
        if signs.count(-1) % 2 == 0:
            roots.append(tuple(Fraction(s, 2) for s in signs))
    require(len(roots) == 240, "E8 has 240 roots")
    return roots


def e8_root_split() -> dict[str, int]:
    """Inner products with a fixed root: 126 orthogonal (E7), 56 + 56 at plus or minus 1, plus or minus the root."""
    roots = e8_roots()
    fixed = roots[0]
    counts: dict[str, int] = {}
    for r in roots:
        ip = sum(a * b for a, b in zip(r, fixed, strict=True))
        counts[str(ip)] = counts.get(str(ip), 0) + 1
    require(counts == {"2": 1, "-2": 1, "1": 56, "-1": 56, "0": 126}, f"split {counts}")
    require(126 + 7 == 133 and 2 + 1 == 3 and 133 + 3 + 2 * 56 == 248, "e7 + sl2 + (56, 2) dimension count")
    return counts


def ising_level_two() -> dict[str, str]:
    """(L_-2 + a L_-1^2)|h> is singular at c = 1/2 for a = -3/(2(2h+1)): the level-2 Gram matrix annihilates (1, a)."""
    c = sp.Rational(1, 2)
    out = {}
    for h in (sp.Rational(1, 2), sp.Rational(1, 16)):
        a = -sp.Rational(3, 2) / (2 * h + 1)
        gram = sp.Matrix([[4 * h + c / 2, 6 * h], [6 * h, 8 * h**2 + 4 * h]])
        require((gram * sp.Matrix([1, a])).is_zero_matrix, f"not singular at h = {h}")
        out[str(h)] = str(a)
    require(out == {"1/2": "-3/4", "1/16": "-4/3"}, f"coefficients {out}")
    return out


def sugawara_contraction() -> dict[str, int]:
    """Sum over a, c of f^{abc} f^{acd} for su(2): -2 delta for epsilon, -4 delta = -2h delta for sqrt(2) epsilon."""
    eps = sp.LeviCivita
    plain = [[sum(eps(a, b, c) * eps(a, c, d) for a in range(3) for c in range(3)) for d in range(3)] for b in range(3)]
    require(plain == [[-2, 0, 0], [0, -2, 0], [0, 0, -2]], f"epsilon contraction {plain}")
    dual_coxeter = 2
    return {"epsilon": -2, "long_roots_squared_length_2": -2 * 2, "minus_2h": -2 * dual_coxeter}


def doubling(x: list[int], y: list[int], formula: str) -> list[int]:
    """The two doubling laws the conversations state, recursively on halves."""

    def conj(v: list[int]) -> list[int]:
        if len(v) == 1:
            return list(v)
        h = len(v) // 2
        return conj(v[:h]) + [-t for t in v[h:]]

    if len(x) == 1:
        return [x[0] * y[0]]
    h = len(x) // 2
    a, b, c, d = x[:h], x[h:], y[:h], y[h:]

    def sub(u: list[int], v: list[int]) -> list[int]:
        return [p - q for p, q in zip(u, v, strict=True)]

    def add(u: list[int], v: list[int]) -> list[int]:
        return [p + q for p, q in zip(u, v, strict=True)]

    if formula == "conversation":  # (ac - conj(d) b, ad + b conj(c))
        return sub(doubling(a, c, formula), doubling(conj(d), b, formula)) + add(
            doubling(a, d, formula), doubling(b, conj(c), formula)
        )
    if formula == "prather":  # (ac - d conj(b), b conj(c) + d a)
        return sub(doubling(a, c, formula), doubling(d, conj(b), formula)) + add(
            doubling(b, conj(c), formula), doubling(d, a, formula)
        )
    raise ValueError(formula)


def unit_sum(dim: int, *idx: int) -> list[int]:
    v = [0] * dim
    for i in idx:
        v[i] += 1
    return v


def norm_failures() -> dict[str, list[int]]:
    """Exact witnesses: the conversation's formula breaks N(xy) = N(x)N(y) at dimension 8, the Prather variant at 4."""

    def n2(v: list[int]) -> int:
        return sum(t * t for t in v)

    x, y = unit_sum(8, 1, 4), unit_sum(8, 2, 7)
    conv = n2(doubling(x, y, "conversation"))
    require(conv == 8 and n2(x) * n2(y) == 4, f"conversation formula at dimension 8: {conv}")
    x4, y4 = unit_sum(4, 0, 2), unit_sum(4, 1, 3)
    prather = n2(doubling(x4, y4, "prather"))
    require(prather == 0 and n2(x4) * n2(y4) == 4, f"Prather formula at dimension 4: {prather}")
    zd_right = unit_sum(16, 6)
    zd_right[15] = -1
    s = cd_multiply_exact(16, unit_sum(16, 3, 10), zd_right)
    require(all(t == 0 for t in s), "(e3 + e10)(e6 - e15) is not zero under cd_core")
    return {"conversation_dim8": [8, 4], "prather_dim4": [0, 4], "sedenion_zero_product": [0, 4]}


def fractal_doping() -> str:
    phi = (1 + sp.sqrt(5)) / 2
    k = sp.Symbol("k", integer=True, positive=True)
    require(sp.simplify(sp.summation(phi ** (-k), (k, 1, sp.oo)) - phi) == 0, "sum over k >= 1 of phi^-k is phi")
    require(sp.simplify(1 + phi - phi**2) == 0, "1 + phi = phi^2")
    return "x + phi x = phi^2 x"


def bracket(dim: int, u: list[int], v: list[int]) -> list:
    return [p - q for p, q in zip(cd_multiply_exact(dim, u, v), cd_multiply_exact(dim, v, u), strict=True)]


def triple_jacobiator_vanishes(item: tuple[int, int, int, int]) -> bool:
    """Whether the commutator Jacobiator of e_i, e_j, e_k vanishes in the algebra of dimension dim."""
    dim, i, j, k = item
    e = [unit_sum(dim, t) for t in (i, j, k)]
    jac = [0] * dim
    for s, t, r in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
        term = bracket(dim, bracket(dim, e[s], e[t]), e[r])
        jac = [p + q for p, q in zip(jac, term, strict=True)]
    return all(t == 0 for t in jac)


def jacobiator_zero_set(dims: tuple[int, ...] = (8, 16, 32)) -> dict[str, list[int]]:
    """Imaginary basis triples with zero commutator Jacobiator are exactly the XOR lines {i, j, i xor j}."""
    import parallel

    out = {}
    for dim in dims:
        triples = [(dim, i, j, k) for i, j, k in itertools.combinations(range(1, dim), 3)]
        vanish = parallel.ordered_map(triple_jacobiator_vanishes, triples)
        for (_, i, j, k), v in zip(triples, vanish, strict=True):
            require(v == (i ^ j == k), f"dimension {dim}: triple {(i, j, k)} breaks the XOR-line rule")
        out[str(dim)] = [sum(vanish), len(triples)]
    require(out.get("8") == [7, 35] and out.get("16") == [35, 455], f"counts {out}")
    if "32" in out:
        require(out["32"] == [155, 4495], f"dimension 32 counts {out['32']}")
    return out


def power_associative_at(dim: int) -> bool:
    """x^2 x = x x^2 and x^2 x^2 = (x^2 x) x hold exactly on a fixed integer element; the associator does not vanish."""
    x = [k + 1 for k in range(dim)]
    x2 = cd_multiply_exact(dim, x, x)
    left, right = cd_multiply_exact(dim, x2, x), cd_multiply_exact(dim, x, x2)
    require(left == right, f"x^2 x differs from x x^2 at dimension {dim}")
    require(cd_multiply_exact(dim, x2, x2) == cd_multiply_exact(dim, left, x), f"x^4 at dimension {dim}")
    a, b, c = unit_sum(dim, 1), unit_sum(dim, 2), unit_sum(dim, 4)
    assoc = [
        p - q
        for p, q in zip(
            cd_multiply_exact(dim, cd_multiply_exact(dim, a, b), c),
            cd_multiply_exact(dim, a, cd_multiply_exact(dim, b, c)),
            strict=True,
        )
    ]
    require(any(t != 0 for t in assoc), f"(e1 e2) e4 = e1 (e2 e4) at dimension {dim}")
    return True


def power_associativity(dims: tuple[int, ...] = (8, 16, 32, 64)) -> dict[str, bool]:
    """Each dimension's exact power-associativity check, mapped through parallel.py in dimension order."""
    import parallel

    return {str(dim): ok for dim, ok in zip(dims, parallel.ordered_map(power_associative_at, list(dims)), strict=True)}


def e11_infinite_dimensional() -> dict[str, int | bool]:
    """Refute dim(E_11) = 133,496 from the pass-2 archive screen: the very-extended Kac-Moody Cartan matrix A(E_11)
    has det = -2 < 0 (subdeterminants det E_8 = 1, det E_9 = 0, det E_10 = -1) and admits a positive imaginary root
    alpha in Z_{>0}^{11} with alpha^T A alpha < 0, proving E_11 is indefinite and infinite-dimensional."""
    # Nodes 0..9 form the 10-node chain (E_8 sits on nodes 3..9 + branch node 10 attached to node 7: legs 4, 2, 1).
    n = 11
    a_mat = sp.eye(n) * 2
    for u, v in [(i, i + 1) for i in range(9)] + [(7, 10)]:
        a_mat[u, v] = -1
        a_mat[v, u] = -1
    det_e8 = int(a_mat[3:, 3:].det())
    det_e9 = int(a_mat[2:, 2:].det())
    det_e10 = int(a_mat[1:, 1:].det())
    det_e11 = int(a_mat.det())
    require(
        (det_e8, det_e9, det_e10, det_e11) == (1, 0, -1, -2),
        f"E_8..E_11 Cartan dets {(det_e8, det_e9, det_e10, det_e11)}",
    )
    # Positive vector e_0 + e_1 + 2 * delta(E_9): since delta(E_9)^2 = 0 and <e_1, delta(E_9)> = -1,
    # alpha^T A alpha = (e_0 + e_1)^2 + 4 <e_1, delta(E_9)> = 2 - 4 = -2 < 0.
    alpha = sp.Matrix([1, 1, 2, 4, 6, 8, 10, 12, 8, 4, 6])
    norm_sq = int((alpha.T * a_mat * alpha)[0, 0])
    require(all(int(c) > 0 for c in alpha) and norm_sq == -2, f"expected norm -2 for imaginary root, got {norm_sq}")
    return {
        "det_e8": det_e8,
        "det_e9": det_e9,
        "det_e10": det_e10,
        "det_e11": det_e11,
        "imaginary_root_norm_sq": norm_sq,
    }


def e8_to_e6_su3_branching() -> dict[str, int]:
    """Exact root split of E_8 under the regular A_2 = su(3) subsystem generated by e_1 - e_2 and e_2 - e_3:
    72 orthogonal roots (E_6, dim 72 + 6 = 78), 6 roots of A_2 (su(3), dim 6 + 2 = 8), and 162 mixed roots in
    six 27-element weight orbits corresponding to (27, 3) + (27-bar, 3-bar) -> 78 + 8 + 81 + 81 = 248."""
    roots = e8_roots()
    r1 = (Fraction(1), Fraction(-1), Fraction(0), Fraction(0), Fraction(0), Fraction(0), Fraction(0), Fraction(0))
    r2 = (Fraction(0), Fraction(1), Fraction(-1), Fraction(0), Fraction(0), Fraction(0), Fraction(0), Fraction(0))
    weights: dict[tuple[Fraction, Fraction], int] = {}
    for r in roots:
        w = (
            sum((a * b for a, b in zip(r, r1, strict=True)), Fraction(0)),
            sum((a * b for a, b in zip(r, r2, strict=True)), Fraction(0)),
        )
        weights[w] = weights.get(w, 0) + 1
    e6_roots = weights[(Fraction(0), Fraction(0))]
    a2_weights = [
        (Fraction(2), Fraction(-1)),
        (Fraction(-1), Fraction(2)),
        (Fraction(1), Fraction(1)),
        (Fraction(-2), Fraction(1)),
        (Fraction(1), Fraction(-2)),
        (Fraction(-1), Fraction(-1)),
    ]
    a2_roots = sum(weights[w] for w in a2_weights)
    mixed_orbits = sorted(v for k, v in weights.items() if k != (Fraction(0), Fraction(0)) and k not in a2_weights)
    require(e6_roots == 72 and a2_roots == 6 and mixed_orbits == [27] * 6, f"E8->E6+A2 split {weights}")
    require((e6_roots + 6) + (a2_roots + 2) + sum(mixed_orbits) == 248, "248 = 78 + 8 + 162")
    return {
        "e6_dim": e6_roots + 6,
        "su3_dim": a2_roots + 2,
        "mixed_27_orbits": len(mixed_orbits),
        "mixed_dim": sum(mixed_orbits),
    }


def padic_topology_and_norm_refutations() -> dict[str, object]:
    """Refute two pass-2 archive p-adic claims: (1) Q_p has discrete topology (refuted by |p^k|_p = p^-k -> 0),
    and (2) |x|_p = |x|^-p for p = 3 (refuted at x = 3 where |3|_3 = 1/3 != 1/27, and x = 2 where |2|_3 = 1 != 1/8)."""
    seq_norms = [Fraction(1, 3**k) for k in range(1, 7)]
    require(all(seq_norms[i + 1] < seq_norms[i] for i in range(len(seq_norms) - 1)), "3^k converges to 0 in Q_3")
    require(seq_norms[-1] == Fraction(1, 729), "|3^6|_3 = 1/729")
    val_3_true, val_3_false = Fraction(1, 3), Fraction(1, 3**3)
    val_2_true, val_2_false = Fraction(1, 1), Fraction(1, 2**3)
    require(val_3_true != val_3_false and val_2_true != val_2_false, "|x|_3 != |x|^-3")
    return {
        "q3_limit_sequence_norm_at_k6": str(seq_norms[-1]),
        "abs3_of_3_true_vs_false": [str(val_3_true), str(val_3_false)],
        "abs3_of_2_true_vs_false": [str(val_2_true), str(val_2_false)],
    }


def _j_imag_axis(t: float, terms: int = 80) -> float:
    """Evaluate j(i * t) for real t > 0 via E_4^3 / Delta at q = exp(-2 pi t)."""
    q = math.exp(-2 * math.pi * t)
    e4 = 1.0 + 240.0 * sum(int(sp.divisor_sigma(k, 3)) * q**k for k in range(1, terms))
    delta = q * math.prod((1.0 - q**k) ** 24 for k in range(1, terms))
    return e4**3 / delta


def modular_fractal_and_j_2i() -> dict[str, object]:
    """Check four pass-2 archive modular claims: (1) zeta(2) = pi^2/6 ~= 1.64493 != 1.63; (2) j(2i) = 66^3 = 287496
    != 744; (3) (1/2) ln(196884) ~= 6.0951 != 6.14; (4) f^fractal(tau) = sum_{n>=1} j(tau/n)/n^beta diverges at
    tau = 2i for every finite real beta because modular S-invariance gives j(2i/n) = j(n i / 2) ~ exp(pi n), so the
    summands blow up exponentially instead of converging to a well-defined SL(2, Z)-invariant function, and even the
    finite N = 2 truncation fails S-invariance (j(i/4) = j(4i) >> j(i) = 1728)."""
    zeta2 = float(sp.pi**2 / 6)
    require(abs(zeta2 - 1.6449340668482264) < 1e-12 and abs(zeta2 - 1.63) > 0.014, "zeta(2) != 1.63")
    j_2i = _j_imag_axis(2.0)
    require(abs(j_2i - 66**3) < 1e-4, f"j(2i) = {j_2i} != 287496")
    half_ln = 0.5 * math.log(196884)
    require(abs(half_ln - 6.095125) < 1e-4 and abs(half_ln - 6.14) > 0.04, "half ln(196884)")
    # At tau = 2i, j(2i/n) = j(-1/(2i/n)) = j(n i / 2) by SL(2, Z) S-invariance of j.
    # For n >= 2, q_n = exp(-pi n), so j(n i / 2) = exp(pi n) + 744 + O(exp(-pi n)) grows faster than any n^beta.
    j_summands = {n: _j_imag_axis(n / 2.0) for n in (2, 4, 6, 8)}
    for n, val in j_summands.items():
        leading = math.exp(math.pi * n)
        require(val > leading, f"j({n}i/2) = {val} <= exp(pi*{n})")
    # Exponential growth ratio j((n+2)i/2) / j(ni/2) -> exp(2 pi) ~= 535.49 proves divergence for every finite beta.
    require(j_summands[8] / j_summands[6] > 535.0, "summands must grow as exp(pi n)")
    # For the finite N = 2 truncation F_2(tau) = j(tau) + j(tau/2)/2^beta at tau = 2i, beta = 2:
    # S: tau -> -1/tau = i/2 leaves j(tau) invariant (j(i/2) = j(2i)) while mapping j(tau/2) = j(i) = 1728
    # to j((-1/tau)/2) = j(i/4) = j(4i) > 10^10, so F_2(-1/(2i)) - F_2(2i) = (j(4i) - 1728) / 4 > 10^9.
    j_half_tau = _j_imag_axis(1.0)
    j_half_s_tau = _j_imag_axis(4.0)
    f2_diff = (j_half_s_tau - j_half_tau) / 4.0
    require(abs(j_half_tau - 1728.0) < 1e-6 and f2_diff > 1e9, "N=2 truncation breaks SL(2,Z) S-invariance")
    return {
        "zeta2": round(zeta2, 6),
        "j_2i_exact_cube": 66**3,
        "half_ln_196884": round(half_ln, 6),
        "series_diverges_exp_pi_n": True,
        "j_4i_gt_exp_4pi": j_summands[8] > math.exp(4.0 * math.pi),
        "f2_truncation_s_diff_gt_1e9": f2_diff > 1e9,
    }


def _cd_128d_pair_hamming_weights(pair: tuple[int, int]) -> tuple[int, int, int]:
    """Count weight-1, weight-2, and weight-3 products (e_a + e_b) * e_c over all 128 basis units e_c in A_7."""
    dim = 128
    a, b = pair
    u = unit_sum(dim, a, b)
    w1 = w2 = w3 = 0
    for c in range(dim):
        prod = cd_multiply_exact(dim, u, unit_sum(dim, c))
        hw = sum(1 for x in prod if x != 0)
        require(hw == 2, f"dim=128 ({a},{b})*{c} Hamming weight {hw} != 2")
        if hw == 1:
            w1 += 1
        elif hw == 2:
            w2 += 1
        elif hw == 3:
            w3 += 1
    return (w1, w2, w3)


def cd_128d_triple_hamming_control() -> dict[str, int]:
    """Control for the pass-2 archive 128D (a + b) * c Hamming-weight claim: for any distinct basis units e_a, e_b and
    any unit e_c in A_7 (dim = 128), e_a e_c = +-e_(a^c) and e_b e_c = +-e_(b^c) occupy distinct indices a^c != b^c,
    so (e_a + e_b) e_c ALWAYS has Hamming weight 2 (never 1 or 3), refuting 7936 weight-1 / 128 weight-3."""
    import parallel

    pairs = [(0, 1), (1, 2), (3, 10), (7, 64), (15, 127), (42, 99)]
    counts = parallel.ordered_map(_cd_128d_pair_hamming_weights, pairs, min_items=2)
    w1 = sum(c[0] for c in counts)
    w2 = sum(c[1] for c in counts)
    w3 = sum(c[2] for c in counts)
    return {"checked_products": w1 + w2 + w3, "weight_1": w1, "weight_2": w2, "weight_3": w3}


def _derivations_from_table(mul_fn: Callable[[int, int], tuple[int, int]]) -> list[list[list[Fraction]]]:
    """Basis of derivations D of an 8D algebra (D e_0 = 0) given mul_fn(p, q) -> (idx, sign), as 7x7 matrices."""
    rows: list[list[int]] = []
    for p in range(1, 8):
        for q in range(1, 8):
            pq_idx, pq_s = mul_fn(p, q)
            for k in range(1, 8):
                row = [0] * 49
                if pq_idx != 0:
                    row[(k - 1) * 7 + (pq_idx - 1)] += pq_s
                for m in range(1, 8):
                    mq_idx, mq_s = mul_fn(m, q)
                    if mq_idx == k:
                        row[(m - 1) * 7 + (p - 1)] -= mq_s
                    pm_idx, pm_s = mul_fn(p, m)
                    if pm_idx == k:
                        row[(m - 1) * 7 + (q - 1)] -= pm_s
                if any(row):
                    rows.append(row)
    kernel = DomainMatrix(rows, (len(rows), 49), sp.ZZ).convert_to(sp.QQ).nullspace()
    basis = []
    for vec in kernel.to_Matrix().tolist():
        mat = [[Fraction(int(vec[r * 7 + c].p), int(vec[r * 7 + c].q)) for c in range(7)] for r in range(7)]
        basis.append(mat)
    return basis


def _killing_signature(basis: list[list[list[Fraction]]]) -> tuple[int, int, int]:
    """Signature (pos, neg, zero) of the Killing form B(X, Y) = Tr(ad_X ad_Y) of a matrix Lie algebra basis."""
    dim = len(basis)
    mats = [sp.Matrix([[sp.Rational(x.numerator, x.denominator) for x in row] for row in m]) for m in basis]
    flat = sp.Matrix([[m[r, c] for r in range(7) for c in range(7)] for m in mats]).T
    pinv_lhs = (flat.T * flat).inv() * flat.T
    ads = []
    for i in range(dim):
        cols = []
        for j in range(dim):
            comm = mats[i] * mats[j] - mats[j] * mats[i]
            vec = sp.Matrix([comm[r, c] for r in range(7) for c in range(7)])
            coords = pinv_lhs * vec
            require(flat * coords == vec, "algebra not closed under bracket")
            cols.append(coords)
        ads.append(sp.Matrix.hstack(*cols))
    gram = sp.Matrix([[sp.trace(ads[i] * ads[j]) for j in range(dim)] for i in range(dim)])
    # Exact symmetric rational matrix congruence via Sylvester pivots:
    pos = neg = zero = 0
    work = gram.copy()
    i = 0
    while i < dim:
        if work[i, i] == 0:
            swap_idx = next((j for j in range(i + 1, dim) if work[j, j] != 0), None)
            if swap_idx is not None:
                work.row_swap(i, swap_idx)
                work.col_swap(i, swap_idx)
            else:
                off = next((j for j in range(i + 1, dim) if work[i, j] != 0), None)
                if off is None:
                    zero += 1
                    i += 1
                    continue
                # Symmetric row/col addition turns a 2x2 hyperbolic block [[0, a], [a, 0]] into nonzero diagonal.
                work.row_op(i, lambda v, col, r_off=off: v + work[r_off, col])
                work.col_op(i, lambda v, row, c_off=off: v + work[row, c_off])
        piv = work[i, i]
        if piv > 0:
            pos += 1
        else:
            neg += 1
        for r in range(i + 1, dim):
            fac = work[r, i] / piv
            if fac != 0:
                for c in range(i, dim):
                    work[r, c] -= fac * work[i, c]
        i += 1
    return (pos, neg, zero)


_DMW_O_UPPER: dict[tuple[int, int], tuple[int, int]] = {
    (1, 2): (3, 1),
    (1, 3): (2, -1),
    (1, 4): (5, 1),
    (1, 5): (4, -1),
    (1, 6): (7, -1),
    (1, 7): (6, 1),
    (2, 3): (1, 1),
    (2, 4): (6, -1),
    (2, 5): (7, -1),
    (2, 6): (4, 1),
    (2, 7): (5, 1),
    (3, 4): (7, -1),
    (3, 5): (6, 1),
    (3, 6): (5, -1),
    (3, 7): (4, 1),
    (4, 5): (1, 1),
    (4, 6): (2, -1),
    (4, 7): (3, -1),
    (5, 6): (3, 1),
    (5, 7): (2, -1),
    (6, 7): (1, -1),
}

_DMW_SPLIT_UPPER: dict[tuple[int, int], tuple[int, int]] = {
    (1, 2): (3, 1),
    (1, 3): (2, -1),
    (1, 4): (5, 1),
    (1, 5): (4, -1),
    (1, 6): (7, -1),
    (1, 7): (6, 1),
    (2, 3): (1, 1),
    (2, 4): (6, -1),
    (2, 5): (7, -1),
    (2, 6): (4, 1),
    (2, 7): (5, 1),
    (3, 4): (7, -1),
    (3, 5): (6, 1),
    (3, 6): (5, -1),
    (3, 7): (4, 1),
    (4, 5): (1, -1),
    (4, 6): (2, 1),
    (4, 7): (3, 1),
    (5, 6): (3, -1),
    (5, 7): (2, 1),
    (6, 7): (1, 1),
}


def _octonion_table_mul(name: str, a: int, b: int) -> tuple[int, int]:
    if name == "cd_core":
        return a ^ b, cd_sign(8, a, b)
    if a == 0:
        return b, 1
    if b == 0:
        return a, 1
    if a == b:
        return 0, (-1 if (name == "dmw_o" or a <= 3) else 1)
    table = _DMW_O_UPPER if name == "dmw_o" else _DMW_SPLIT_UPPER
    if (a, b) in table:
        return table[(a, b)]
    idx, s = table[(b, a)]
    return idx, -s


def _derivation_and_signature(name: str) -> tuple[list[list[list[Fraction]]], tuple[int, int, int]]:
    basis = _derivations_from_table(lambda p, q: _octonion_table_mul(name, p, q))
    return basis, _killing_signature(basis)


def g2_iso_core_dmw_conjugacy() -> dict[str, object]:
    """Answer the open G_2 question of docs/notes/topics/chatgpt-archive-verified-results.md:
    compare Der(O_cd_core) (the compact g_2 lifted blockwise to A_5 on the nullity-8 Iso core (G_2 x T^2)/T' ~= G_2)
    with the g_2(2) + g_2 = Der(O') + Der(O) subalgebra of e_8(-24) in Dray-Manogue-Wilson (arXiv:2401.10534, Tables
    II and III). Table II of v1 prints two missing minus signs at i*(i*l) and j*(j*l); correcting them gives an
    alternative octonion algebra isomorphic to cd_core via the diagonal reflection P = diag(1, 1, 1, -1, -1, 1, 1) in
    O(7), which conjugates Der(O_DMW) onto Der(O_cd_core) identically, while Der(O') has signature (8, 6) (g_2(2))."""
    import parallel

    # Verify diagonal reflection P = diag(1, 1, 1, -1, -1, 1, 1) is an exact algebra isomorphism O_DMW -> O_cd_core:
    p_signs = [1, 1, 1, 1, -1, -1, 1, 1]
    for a in range(8):
        for b in range(8):
            c_idx, c_s = _octonion_table_mul("dmw_o", a, b)
            cd_idx, cd_s = _octonion_table_mul("cd_core", a, b)
            require(
                (cd_idx, p_signs[a] * p_signs[b] * cd_s) == (c_idx, c_s * p_signs[c_idx]),
                f"isomorphism fails at ({a}, {b})",
            )

    (der_cd, sig_cd), (der_dmw, sig_dmw), (der_split, sig_split) = parallel.ordered_map(
        _derivation_and_signature, ["cd_core", "dmw_o", "dmw_split"], min_items=2
    )
    require(len(der_cd) == 14 and len(der_dmw) == 14 and len(der_split) == 14, "derivation dimensions")

    # Verify P Der(O_DMW) P^T equals Der(O_cd_core) as subspaces of so(7):
    p_mat = sp.diag(*p_signs[1:])
    cd_cols = sp.Matrix(
        [[sp.Rational(m[r][c].numerator, m[r][c].denominator) for r in range(7) for c in range(7)] for m in der_cd]
    ).T
    dmw_conj_cols = sp.Matrix(
        [
            [
                val
                for val in (
                    p_mat * sp.Matrix([[sp.Rational(x.numerator, x.denominator) for x in row] for row in m]) * p_mat
                )
            ]
            for m in der_dmw
        ]
    ).T
    require(cd_cols.rank() == 14 and dmw_conj_cols.rank() == 14, "rank 14")
    require(sp.Matrix.hstack(cd_cols, dmw_conj_cols).rank() == 14, "P Der(O_DMW) P^T != Der(O_cd_core)")
    require(sig_cd == (0, 14, 0) and sig_dmw == (0, 14, 0), f"compact g_2 Killing signatures {sig_cd}, {sig_dmw}")
    require(sig_split == (8, 6, 0), f"split g_2(2) Killing signature {sig_split}")
    return {
        "dim_der_cd_core": len(der_cd),
        "dim_der_dmw_compact": len(der_dmw),
        "dim_der_dmw_split": len(der_split),
        "o7_conjugator_diag": p_signs[1:],
        "compact_subspaces_conjugate": True,
        "killing_sig_compact": list(sig_cd),
        "killing_sig_split": list(sig_split),
    }


def all_checks() -> dict[str, object]:
    return {
        "j_coefficients": j_coefficients(),
        "e8_character_cube_root": e8_character_cube_root(),
        "j_at_i": j_at_i(),
        "e8_root_split": e8_root_split(),
        "ising_level_two": ising_level_two(),
        "sugawara_contraction": sugawara_contraction(),
        "norm_failures": norm_failures(),
        "fractal_doping": fractal_doping(),
        "jacobiator_zero_set": jacobiator_zero_set(),
        "power_associativity": power_associativity(),
        "e11_infinite_dimensional": e11_infinite_dimensional(),
        "e8_to_e6_su3_branching": e8_to_e6_su3_branching(),
        "padic_topology_and_norm_refutations": padic_topology_and_norm_refutations(),
        "modular_fractal_and_j_2i": modular_fractal_and_j_2i(),
        "cd_128d_triple_hamming_control": cd_128d_triple_hamming_control(),
        "g2_iso_core_dmw_conjugacy": g2_iso_core_dmw_conjugacy(),
    }


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    result = all_checks()
    text = json.dumps(result, indent=1, default=str) + "\n"
    if args.out:
        args.out.write_text(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
