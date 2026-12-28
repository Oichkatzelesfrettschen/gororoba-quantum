"""Exact checks behind docs/notes/topics/gpt-ada-physics-crosswalk.md.

Each function computes one tagged number or identity of the note and raises when it fails:

- the largest span of e_0 and pairwise anticommuting imaginary basis units of A_n, against the Hurwitz-Radon number
  rho(2^n) and the closed form n + 5 for n >= 3, with exact norm residuals on the chain span e_0..e_7, e_8, e_16, ...;
- the Kitaev-Wen register count of the Craig construction (64 Majorana components, eleven anticommuting generators);
- the two three-term balances of the De Luca-Silverstein-Torroba volume potential (the tier-one perfect square and the
  tier-two window 1/4 < A C / B^2 < 49/192) and the radial exponents implied by its scaling ansatz;
- the ratio A C / B^2 at the lengths and fluxes the paper prints, with the Casimir winding sum in double precision;
- the octonion associator that the n = 3 Stasheff relation with m_1 = 0 forbids, and the derivations of O that leave
  m_1 = 0 as the only differential beside the octonion product;
- the conserved barycenter and the disagreement decay of the two-state FoldMerge update;
- the two surreal sedenion zero-divisor pairs, in exact arithmetic that carries to every field of characteristic 0;
- the Neuberger overlap operator, Ginsparg-Wilson relation, Luscher modified chirality, chiral projectors, and Jacobian
  index trace of Craig (arXiv:2610.09093v1, eqs. 1-7) over 4D Euclidean Dirac matrices;
- the (2,2) Klein-signature split-quaternion spinor isomorphism M_2(R) ~= ParamTower(-1, +1) and the half-collinear R_1
  single-minus gluon amplitude product formula vs Berends-Giele recursion (arXiv:2602.12176v2, eqs. 5, 18-22, 39;
  gororoba-open C-777).

Cayley-Dickson products come from gororoba_quantum/cd_core.py in exact arithmetic, so every count is fixed by its
basis and sign convention. The printed-minimum ratio is the one floating-point value. No value is drawn at random.

Usage:
    "$PYTHON" scripts/gpt_ada_crosswalk_checks.py [--max-level 7] [--out FILE]
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import TypedDict

import numpy as np
import sympy as sp
from sympy.polys.matrices import DomainMatrix

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
from cd_core import cd_multiply_exact, cd_sign, sedenion_zero_divisor_corpus  # noqa: E402
from parallel import ordered_map  # noqa: E402


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def hurwitz_radon(m: int) -> int:
    """rho(m) = 8a + 2^b for m = 2^(4a + b) times an odd number, 0 <= b <= 3."""
    require(m > 0, "rho takes a positive integer")
    a, b = divmod((m & -m).bit_length() - 1, 4)
    return 8 * a + 2**b


def anticommute(dim: int, i: int, j: int) -> bool:
    """L_{e_i} L_{e_j} + L_{e_j} L_{e_i} = 0 on every basis vector of A_n (dim = 2^n)."""
    return all(
        cd_sign(dim, i, j ^ q) * cd_sign(dim, j, q) + cd_sign(dim, j, i ^ q) * cd_sign(dim, i, q) == 0
        for q in range(dim)
    )


def maximum_cliques(adjacency: list[int]) -> tuple[int, int]:
    """Size and number of maximum cliques of a graph given by neighbor bitmasks (Bron-Kerbosch with pivot)."""
    best = [0, 0]

    def extend(chosen: int, size: int, candidates: int, excluded: int) -> None:
        if not candidates and not excluded:
            if size > best[0]:
                best[0], best[1] = size, 1
            elif size == best[0]:
                best[1] += 1
            return
        if size + candidates.bit_count() < best[0]:
            return
        pivot = ((candidates | excluded) & -(candidates | excluded)).bit_length() - 1
        pending = candidates & ~adjacency[pivot]
        while pending:
            bit = pending & -pending
            vertex = bit.bit_length() - 1
            extend(chosen | bit, size + 1, candidates & adjacency[vertex], excluded & adjacency[vertex])
            candidates &= ~bit
            excluded |= bit
            pending &= ~bit

    extend(0, 0, (1 << len(adjacency)) - 1, 0)
    return best[0], best[1]


def chain(level: int) -> list[int]:
    """Imaginary units e_1..e_7 (or fewer below the octonions) and the doubling units e_8, e_16, ... of A_level."""
    return list(range(1, min(2**level, 8))) + [2**k for k in range(3, level)]


def exact_vector(dim: int, label: int) -> list[Fraction]:
    """A fixed rational vector indexed by label, from a modular formula; no generator is involved."""
    return [Fraction((label * 7919 + 104729 * k) % 23 - 11, 1 + (label + k) % 5) for k in range(dim)]


def norm_squared(vector: tuple[Fraction, ...] | list[Fraction]) -> Fraction:
    return sum((x * x for x in vector), Fraction(0))


def level_report(level: int) -> dict[str, int | bool]:
    dim = 2**level
    units = list(range(1, dim))
    adjacency = [0] * len(units)
    pairs = 0
    for a, b in itertools.combinations(range(len(units)), 2):
        if anticommute(dim, units[a], units[b]):
            adjacency[a] |= 1 << b
            adjacency[b] |= 1 << a
            pairs += 1
    size, count = maximum_cliques(adjacency)
    span = chain(level)
    residuals = []
    for label in range(4):
        coefficients = exact_vector(len(span) + 1, label)
        a_vec = [Fraction(0)] * dim
        a_vec[0] = coefficients[0]
        for value, index in zip(coefficients[1:], span, strict=True):
            a_vec[index] = value
        x_vec = exact_vector(dim, label + 100)
        residuals.append(norm_squared(cd_multiply_exact(dim, a_vec, x_vec)) - norm_squared(a_vec) * norm_squared(x_vec))
    # L(e_i) e_q = s(i, q) e_(i^q), so L(e_i)^2 = -I and L(e_i)^T = -L(e_i) both read s(i, q) s(i, i^q) = -1.
    units_are_complex_structures = all(
        cd_sign(dim, i, q) * cd_sign(dim, i, i ^ q) == -1 for i in units for q in range(dim)
    )
    generic = exact_vector(dim, 999)
    other = exact_vector(dim, 1000)
    product_norm = norm_squared(cd_multiply_exact(dim, generic, other))
    generic_residual = product_norm - norm_squared(generic) * norm_squared(other)
    return {
        "level": level,
        "dim": dim,
        "rho": hurwitz_radon(dim),
        "anticommuting_pairs": pairs,
        "max_span": size + 1,
        "maximal_spans": count,
        "units_are_complex_structures": units_are_complex_structures,
        "chain_is_anticommuting": all(anticommute(dim, x, y) for x, y in itertools.combinations(span, 2)),
        "chain_residuals_zero": all(r == 0 for r in residuals),
        "generic_residual_zero": generic_residual == 0,
    }


def hurwitz_radon_table(max_level: int) -> list[dict[str, int | bool]]:
    require(max_level >= 2, "the table starts at A_2")
    rows: list[dict[str, int | bool]] = ordered_map(level_report, list(range(2, max_level + 1)), min_items=2)
    for row in rows:
        level = int(row["level"])
        expected = 2**level if level <= 3 else level + 5
        require(row["max_span"] == expected, f"A_{level} basis span {row['max_span']} against {expected}")
        require(int(row["max_span"]) <= int(row["rho"]), f"A_{level} exceeds Hurwitz-Radon")
        require(row["units_are_complex_structures"] is True, f"A_{level} basis unit squares")
        require(row["chain_is_anticommuting"] is True and row["chain_residuals_zero"] is True, f"A_{level} chain")
        require(row["generic_residual_zero"] is (level <= 3), f"A_{level} generic residual")
        require(row["maximal_spans"] == (1 if level <= 3 else 2 ** (level - 3)), f"A_{level} span count")
    return rows


def sedenion_pair_coincidence() -> dict[str, int | bool]:
    """L(e_i + s e_j)^2 = -2 I + s {L_i, L_j}: a non-anticommuting pair gives a non-alternative two-term element. The
    computed fact is the set equality at A_4 with the index pairs of every signed two-term zero-divisor row."""
    pairs = list(itertools.combinations(range(1, 16), 2))
    failing = {pair for pair, ok in zip(pairs, [anticommute(16, i, j) for i, j in pairs], strict=True) if not ok}
    divisors: set[tuple[int, int]] = set()
    for i, j, _t, k, el, _s in sedenion_zero_divisor_corpus():
        divisors |= {(i, j), (k, el)}
    require(len(failing) == 42 and failing == divisors, "non-anticommuting pairs against zero-divisor pairs")
    return {"non_anticommuting": len(failing), "equal_to_zero_divisor_pairs": True}


def integer_left(dim: int, unit: int) -> np.ndarray:
    matrix = np.zeros((dim, dim), dtype=np.int64)
    for q in range(dim):
        matrix[unit ^ q, q] = cd_sign(dim, unit, q)
    return matrix


PRIMES = (2147483647, 2147483629)


def det_mod(matrix: np.ndarray, prime: int) -> int:
    """Determinant modulo a prime below 2^31 by Gaussian elimination in int64 (products stay below 2^62)."""
    work = matrix % prime
    size = work.shape[0]
    det = 1
    for col in range(size):
        rows = np.nonzero(work[col:, col])[0]
        if rows.size == 0:
            return 0
        pivot = col + int(rows[0])
        if pivot != col:
            work[[col, pivot]] = work[[pivot, col]]
            det = -det
        det = det * int(work[col, col]) % prime
        inverse = pow(int(work[col, col]), prime - 2, prime)
        factors = work[col + 1 :, col] * inverse % prime
        work[col + 1 :] = (work[col + 1 :] - factors[:, None] * work[col]) % prime
    return det % prime


def two_term_singularity(level: int) -> dict[str, int]:
    """Exact singularity of L(e_i + s e_j) for every imaginary basis pair and sign. Each column of that matrix has two
    entries +-1, so Hadamard bounds |det| by 2^(dim/2) < 2147483647 * 2147483629: a determinant zero modulo both
    primes is zero over the integers, and one nonzero residue proves it nonzero."""
    require(all(sp.isprime(prime) for prime in PRIMES), "moduli are prime")
    dim = 2**level
    lefts = [integer_left(dim, unit) for unit in range(dim)]
    counts = {"anticommuting_invertible": 0, "anticommuting_singular": 0, "other_invertible": 0, "other_singular": 0}
    for i, j in itertools.combinations(range(1, dim), 2):
        anticommuting = not (lefts[i] @ lefts[j] + lefts[j] @ lefts[i]).any()
        for sign in (1, -1):
            singular = all(det_mod(lefts[i] + sign * lefts[j], prime) == 0 for prime in PRIMES)
            key = ("anticommuting_" if anticommuting else "other_") + ("singular" if singular else "invertible")
            counts[key] += 1
    require(counts["anticommuting_singular"] == 0 and counts["other_invertible"] == 0, f"A_{level} criterion {counts}")
    return counts


def chain_volume_element() -> dict[str, int | bool]:
    """omega = L_1 ... L_11 over the A_7 chain e_1..e_7, e_8, e_16, e_32, e_64: omega^2 = I and omega commutes with
    each chain unit, so its +1 and -1 eigenspaces carry the eleven anticommuting complex structures; trace 0 makes
    both 64-dimensional."""
    dim = 128
    chain = [1, 2, 3, 4, 5, 6, 7, 8, 16, 32, 64]
    lefts = [integer_left(dim, unit) for unit in chain]
    identity = np.eye(dim, dtype=np.int64)
    for a, b in itertools.combinations(range(len(lefts)), 2):
        require(not (lefts[a] @ lefts[b] + lefts[b] @ lefts[a]).any(), "chain anticommutes")
    omega = identity
    for left in lefts:
        omega = omega @ left
    require(bool((omega @ omega == identity).all()), "omega squares to the identity")
    require(all(bool((omega @ left == left @ omega).all()) for left in lefts), "omega is central in the chain")
    trace = int(np.trace(omega))
    return {"trace": trace, "plus_eigenspace": (dim + trace) // 2, "minus_eigenspace": (dim - trace) // 2}


def craig_register(span_a6: int) -> dict[str, int]:
    flavors = 1 + 10 + 5  # SU(5) singlet, antisymmetric tensor and fundamental components of R'
    spin = 2  # a right-handed Weyl field, spinor indices contracted by i sigma_2
    majorana = 2 * flavors * spin
    generators = 10 + 1  # ten Clifford pairing matrices and the particle-hole sign tau_z
    require(majorana == 64 and hurwitz_radon(majorana) - 1 == generators, "register saturates rho(64) - 1")
    require(hurwitz_radon(32) - 1 == 9, "a 32-component register carries nine")
    require(span_a6 - 1 < generators, "A_6 left multiplication carries fewer than eleven")
    return {"majorana": majorana, "generators": generators, "rho_64": hurwitz_radon(64), "cd_span_a6": span_a6}


def dst_balances() -> dict[str, str]:
    rho, a, b, c = sp.symbols("rho A B C", positive=True)
    potential = a * rho**-18 - b * rho**-21 + c * rho**-24
    stationary = sp.factor(sp.diff(potential, rho) * rho**25)
    require(sp.expand(stationary + (18 * a * rho**6 - 21 * b * rho**3 + 24 * c)) == 0, "stationary condition")
    window_low = sp.Rational(1, 4)  # zero-energy minimum: discriminant of A - B x + C x^2
    window_high = sp.Rational(21**2, 4 * 18 * 24)  # radial minimum and maximum merge
    require(window_high == sp.Rational(49, 192), "upper window endpoint")
    require((window_high - window_low) / window_low == sp.Rational(1, 48), "relative window width")
    # Equally spaced exponents p < q < r = 2q - p: with x = rho^-(q - p) the stationary condition is the quadratic
    # p A - q B x + r C x^2 = 0 and V = rho^-p (A - B x + C x^2); real roots need A C / B^2 <= q^2 / (4 p r), and a
    # positive value needs A C / B^2 > 1/4. Unequal spacing gives no quadratic and no window in A C / B^2 alone.
    p, q, x = sp.symbols("p q x", positive=True)
    r = 2 * q - p
    general_potential = a * rho**-p - b * rho**-q + c * rho**-r
    general = p * a - q * b * x + r * c * x**2
    radial = rho * sp.diff(general_potential, rho) + rho**-p * general.subs(x, rho ** -(q - p))
    require(sp.simplify(sp.powsimp(sp.expand(radial), force=True)) == 0, "general stationary quadratic")
    upper = sp.solve(sp.Eq(sp.discriminant(general, x), 0), c)[0] * a / b**2
    require(sp.simplify(upper - q**2 / (4 * p * r)) == 0, "general upper endpoint")
    width = sp.factor((upper - sp.Rational(1, 4)) / sp.Rational(1, 4))
    require(sp.simplify(width - (q - p) ** 2 / (p * r)) == 0, "general width")
    require(width.subs({p: 18, q: 21}) == sp.Rational(1, 48), "width at 18, 21, 24")
    # Unequal spacing: rho -> lambda rho multiplies A C / B^2 by lambda^(2q - p - r), so a positive minimum at one
    # ratio occurs at every ratio. Witness: p, q, r = 1, 3, 4 and (A, B, C) = (10, 1000, 4500), A C / B^2 = 9/200.
    witness = 10 / rho - 1000 / rho**3 + 4500 / rho**4
    roots = sp.real_roots(sp.Poly(sp.numer(sp.together(sp.diff(witness, rho))), rho))
    minima = [root for root in roots if root > 0 and sp.diff(witness, rho, 2).subs(rho, root).evalf(30) > 0]
    require(len(minima) == 1 and witness.subs(rho, minima[0]).evalf(30) > 0, "unequal-spacing witness")
    require(sp.Rational(10 * 4500, 1000**2) < sp.Rational(1, 4), "witness ratio below the equal-spacing window")
    # Tier one: curvature, OM5 tension and OM5-sourced flux complete a square.
    length, first, second = sp.symbols("L A_1 B_1", positive=True)
    tier_one = first / length**9 - 2 * sp.sqrt(first * second) / length**12 + second / length**15
    square = (sp.sqrt(first) / length - sp.sqrt(second) / length**4) ** 2 / length**7
    require(sp.simplify(tier_one - square) == 0, "tier-one square")
    # Radial exponents from (X, Y) ~ rho^(5/2), (U, V, F, W, Z) ~ rho, exp(-sigma) ~ rho^-10.
    long_, short = sp.Rational(5, 2), 1
    weyl = -10
    exponents = {
        "flux_r3": weyl - 2 * (2 * long_ + 2 * short),
        "flux_r1": weyl - 2 * (long_ + 3 * short),
        "casimir": weyl - 11 * short,
        "wall_flux": weyl - (short + 2 * (long_ + short)),
    }
    require(exponents == {"flux_r3": -24, "flux_r1": -21, "casimir": -21, "wall_flux": -18}, f"exponents {exponents}")
    return {
        "window": f"{window_low} < AC/B^2 < {window_high}",
        "relative_width": "1/48",
        **{k: str(v) for k, v in exponents.items()},
    }


def winding_sum(u: float, v: float, f: float, w: float, z: float, cutoff: float) -> float:
    """Sum of |b_j|^-11 over j in (Z + 1/2)^5 with |b_j| <= cutoff at zero shear, b_j = (U j_u, V j_v,
    F (j_t - 5 j_s / 6), W j_s, Z j_z); the signs of j_u, j_v, j_z and of the pair (j_t, j_s) fold the sum by 16."""
    half = [np.arange(0.5, cutoff / length + 1, 1.0) * length for length in (u, v, z)]
    base = np.add.outer(np.add.outer(half[0] ** 2, half[1] ** 2), half[2] ** 2).ravel()
    total = 0.0
    for j_s in np.arange(0.5, cutoff / w + 1, 1.0):
        center, reach = 5 * j_s / 6, cutoff / f + 1
        for j_t in np.arange(np.floor(center - reach) + 0.5, center + reach, 1.0):
            r2 = base + (w * j_s) ** 2 + (f * (j_t - center)) ** 2
            total += float(np.sum(r2[r2 <= cutoff**2] ** -5.5))
    return 16 * total


def dst_ratio_at_printed_minimum(g_eff: float = 79966.0, cutoff: float = 2200.0) -> dict[str, str]:
    """A C / B^2 of arXiv 2612.30255 eq. (minimum-abccoefficients) at the lengths of eq. (minimum-numericalpoint), in
    11-dimensional Planck units with N = 4, n_1 = n_2 = 2/3, zero shears and b = 0. The powers rho^-18, rho^-21 and
    rho^-24 already hold the rho^-10 of the Weyl factor; its value at the base lengths multiplies A, B and C alike, so
    the ratio and the root below do not need it."""
    x, y, u, v, f, w, z = 1.68236e6, 8276.37, 185.307, 122.617, 1243.52, 93.2368, 196.492
    q, n_1, n_2 = (2 * np.pi) ** 3, 2 / 3, 2 / 3
    kappa_squared = (2 * np.pi) ** 8 / 2
    casimir = 256 * kappa_squared * float(sp.gamma(sp.Rational(11, 2))) / (2 * np.pi**5.5)
    casimir *= winding_sum(u, v, f, w, z, cutoff)
    square = (4 * f / (x * y) - 8 * q / (u * v * f * z)) ** 2 / 4
    a = square + 2 * q / (3 * z * (x * u) ** 2)
    b = casimir - ((q * n_1 / (x * v * w * z)) ** 2 + (q * n_2 / (y * u * w * z)) ** 2) / 4
    c = (q * g_eff / (x * y * f * z)) ** 2 / 4
    ratio = a * c / b**2
    require(1 / 4 < ratio < 49 / 192, f"A C / B^2 = {ratio} lies outside the window")
    # The larger root of 6 A - 7 B x + 8 C x^2, x = rho^-3, is the minimum; the printed lengths sit at rho = 1.
    rho = ((7 * b + (49 * b * b - 192 * a * c) ** 0.5) / (16 * c)) ** (-1 / 3)
    require(abs(rho - 1) < 0.01, f"radial minimum at rho = {rho}")
    return {
        "ratio": f"{ratio:.5f}",
        "window_fraction": f"{(ratio - 1 / 4) / (49 / 192 - 1 / 4):.3f}",
        "rho_min": f"{rho:.4f}",
    }


class OctonionAssociator(TypedDict):
    triple: list[int]
    associator: list[str]
    m2_associative: bool


def stasheff_octonion() -> OctonionAssociator:
    """With m_1 = 0 every m_3 term of the n = 3 Stasheff relation carries m_1, so the relation reads
    m_2(m_2 x 1) = m_2(1 x m_2) up to sign; the check computes the octonion associator that relation forbids."""
    dim = 8
    e = [[Fraction(int(i == k)) for k in range(dim)] for i in range(dim)]
    left = cd_multiply_exact(dim, cd_multiply_exact(dim, e[1], e[2]), e[4])
    right = cd_multiply_exact(dim, e[1], cd_multiply_exact(dim, e[2], e[4]))
    associator = [l_ - r_ for l_, r_ in zip(left, right, strict=True)]
    return {
        "triple": [1, 2, 4],
        "associator": [str(value) for value in associator],
        "m2_associative": not any(associator),
    }


def graded_derivations(dim: int, odd: bool) -> list[list[Fraction]]:
    """Basis of the linear maps D of A_n with D(ab) = D(a) b + s(a) a D(b), as row-major dim x dim matrices. With odd
    False, s = 1 and D is any linear map; with odd True, D exchanges the two halves of A_n and s(a) = -1 on the upper
    half, the superderivations of the grading that the last doubling defines."""
    degree = [int(odd and index >= dim // 2) for index in range(dim)]
    entries = [(r, c) for r in range(dim) for c in range(dim) if (degree[r] + degree[c] + odd) % 2 == 0]
    position = {entry: k for k, entry in enumerate(entries)}
    equations = []
    for a, b, out in itertools.product(range(dim), repeat=3):
        row = [0] * len(entries)
        sign = -1 if degree[a] else 1
        for entry, value in (
            ((out, a ^ b), cd_sign(dim, a, b)),
            ((out ^ b, a), -cd_sign(dim, out ^ b, b)),
            ((out ^ a, b), -sign * cd_sign(dim, a, out ^ a)),
        ):
            if entry in position:
                row[position[entry]] += value
        if any(row):
            equations.append(row)
    kernel = DomainMatrix(equations, (len(equations), len(entries)), sp.ZZ).convert_to(sp.QQ).nullspace()
    basis = []
    for vector in kernel.to_Matrix().tolist():
        matrix = [Fraction(0)] * (dim * dim)
        for (r, c), value in zip(entries, vector, strict=True):
            matrix[r * dim + c] = Fraction(int(value.p), int(value.q))
        basis.append(matrix)
    return basis


def octonion_differentials() -> dict[str, int | bool]:
    """The arity-two relation makes m_1 a derivation of m_2, and m_1^2 = 0. Every derivation of O is skew, so
    D^T D = -D^2 = 0 gives D = 0; the odd superderivations of O = H + H e_4 vanish. The quaternions are the control:
    they have odd superderivations."""
    derivations = graded_derivations(8, odd=False)
    skew = all(m[8 * r + c] == -m[8 * c + r] for m in derivations for r in range(8) for c in range(8))
    result = {
        "derivations": len(derivations),
        "derivations_are_skew": skew,
        "odd_superderivations": len(graded_derivations(8, odd=True)),
        "quaternion_derivations": len(graded_derivations(4, odd=False)),
        "quaternion_odd_superderivations": len(graded_derivations(4, odd=True)),
    }
    require(result["derivations"] == 14 and result["quaternion_derivations"] == 3, f"G_2 and so(3) {result}")
    require(skew and result["odd_superderivations"] == 0, f"octonion differentials {result}")
    require(result["quaternion_odd_superderivations"] == 2, f"quaternion control {result}")
    return result


def foldmerge_two_state() -> dict[str, str]:
    alpha, beta = Fraction(1, 3), Fraction(1, 5)
    u, v = Fraction(7), Fraction(-2)
    invariant = beta * u + alpha * v
    d0 = u - v
    for step in range(1, 9):
        u, v = (1 - alpha) * u + alpha * v, beta * u + (1 - beta) * v
        require(beta * u + alpha * v == invariant, "barycenter")
        require(u - v == (1 - alpha - beta) ** step * d0, "disagreement decay")
    # beta u + alpha v is the left Perron eigenvector of the stochastic matrix [[1 - alpha, alpha], [beta, 1 - beta]].
    matrix = sp.Matrix([[1 - sp.Rational(1, 3), sp.Rational(1, 3)], [sp.Rational(1, 5), 1 - sp.Rational(1, 5)]])
    left = sp.Matrix([[sp.Rational(1, 5), sp.Rational(1, 3)]])
    require(left * matrix == left, "left Perron vector")
    # Both coordinates tend to the normalized barycenter: u, v -> (beta u_0 + alpha v_0) / (alpha + beta).
    return {"invariant": str(invariant), "limit": str(invariant / (alpha + beta))}


def surreal_sedenion_zero_divisors() -> dict[str, bool]:
    """The structure constants of A_4 are integers, so an exact product over Q settles each identity over every field of
    characteristic 0, the surreal field No included; both pairs come from the uploaded surreal Cayley-Dickson audit."""
    dim = 16

    def two_term(i: int, j: int, sign: int) -> list[Fraction]:
        vector = [Fraction(0)] * dim
        vector[i], vector[j] = Fraction(1), Fraction(sign)
        return vector

    def name(i: int, j: int, sign: int) -> str:
        return f"(e_{i} {'+' if sign > 0 else '-'} e_{j})"

    pairs = (((1, 10, 1), (5, 14, 1)), ((3, 10, 1), (6, 15, -1)))
    result = {
        name(*left) + name(*right): not any(cd_multiply_exact(dim, two_term(*left), two_term(*right)))
        for left, right in pairs
    }
    require(all(result.values()), f"surreal sedenion zero divisors {result}")
    return result


def overlap_ginsparg_wilson_luscher() -> dict[str, int | bool]:
    """Exact matrix verification of arXiv:2610.09093v1 eqs. (1)-(7): Euclidean Dirac gamma_1..gamma_5, free Wilson
    operator D_W(p) at all 16 Brillouin corners (1 massless mode at p = 0, 15 doublers lifted to D = 2 I_4), and exact
    Ginsparg-Wilson / Luscher identities {gamma_5, D} = a D gamma_5 D, hat_gamma_5^2 = I, P_+ D = D hat_P_-, and
    Tr(gamma_5 + hat_gamma_5) = -a Tr(gamma_5 D) = -Tr(sign H) = 2 index(D) on both zero- and nonzero-index Hermitian
    Wilson operators H."""
    i_u = sp.I
    s1 = sp.Matrix([[0, 1], [1, 0]])
    s2 = sp.Matrix([[0, -i_u], [i_u, 0]])
    s3 = sp.Matrix([[1, 0], [0, -1]])
    i2 = sp.eye(2)
    z2 = sp.zeros(2)

    def block(a: sp.Matrix, b: sp.Matrix, c: sp.Matrix, d: sp.Matrix) -> sp.Matrix:
        return sp.Matrix.vstack(sp.Matrix.hstack(a, b), sp.Matrix.hstack(c, d))

    gammas = [
        block(z2, -i_u * s1, i_u * s1, z2),
        block(z2, -i_u * s2, i_u * s2, z2),
        block(z2, -i_u * s3, i_u * s3, z2),
        block(z2, i2, i2, z2),
    ]
    i4 = sp.eye(4)
    for mu in range(4):
        require(gammas[mu].H == gammas[mu], f"gamma_{mu + 1} Hermitian")
        for nu in range(4):
            ac = gammas[mu] * gammas[nu] + gammas[nu] * gammas[mu]
            require(ac == (2 * i4 if mu == nu else sp.zeros(4)), f"Clifford anticommutator ({mu}, {nu})")
    gamma5 = gammas[0] * gammas[1] * gammas[2] * gammas[3]
    require(gamma5.H == gamma5 and gamma5 * gamma5 == i4, "gamma_5 Hermitian involution")
    require(all(gamma5 * g + g * gamma5 == sp.zeros(4) for g in gammas), "gamma_5 anticommutes with gamma_mu")

    # Free Wilson and overlap operator at all 16 corners p_mu in {0, pi} with a = 1, r = 1:
    # sin(p_mu) = 0, sum (1 - cos p_mu) = 2 * (# of pi components) = 2 k, so H = gamma_5 (2 k - 1).
    massless_corners = 0
    lifted_corners = 0
    for bits in itertools.product((0, 1), repeat=4):
        k = sum(bits)
        dw = 2 * k * i4
        h_mat = gamma5 * (dw - i4)
        # Since gamma_5^2 = I, H^2 = (2 k - 1)^2 I, so sign(H) = sign(2 k - 1) * gamma_5.
        sign_h = (-gamma5) if k == 0 else gamma5
        require(sign_h * sign_h == i4 and sign_h * h_mat == abs(2 * k - 1) * i4, f"sign(H) at corner {bits}")
        d_ov = i4 + gamma5 * sign_h
        require(gamma5 * d_ov + d_ov * gamma5 == d_ov * gamma5 * d_ov, f"Ginsparg-Wilson at {bits}")
        if d_ov == sp.zeros(4):
            massless_corners += 1
        elif d_ov == 2 * i4:
            lifted_corners += 1
        else:
            raise AssertionError(f"unexpected overlap spectrum at corner {bits}")
    require(massless_corners == 1 and lifted_corners == 15, "1 massless mode and 15 doublers lifted to 2/a")

    # Generic momentum p = (pi/3, pi/2, pi/2, 0) in exact algebraic arithmetic (h2_scalar = 17/4, sqrt = sqrt(17)/2):
    # Avoiding generic sp.simplify keeps the whole overlap check under 50 ms (exact expand suffices over Q(sqrt(17))).
    dw_gen = i_u * (sp.sqrt(3) / 2 * gammas[0] + gammas[1] + gammas[2]) + sp.Rational(5, 2) * i4
    h_gen = gamma5 * (dw_gen - i4)
    h2_mat = (h_gen * h_gen).applyfunc(sp.expand)
    h2_scalar = h2_mat[0, 0]
    require(h2_mat == h2_scalar * i4, "free H^2 is scalar")
    sign_gen = (h_gen / sp.sqrt(h2_scalar)).applyfunc(sp.expand)
    d_gen = i4 + gamma5 * sign_gen
    hat_g5_gen = (gamma5 * (i4 - d_gen)).applyfunc(sp.expand)
    require(
        (gamma5 * d_gen + d_gen * gamma5 - d_gen * gamma5 * d_gen).applyfunc(sp.expand) == sp.zeros(4), "GW generic"
    )
    require((hat_g5_gen * hat_g5_gen - i4).applyfunc(sp.expand) == sp.zeros(4), "hat_gamma_5^2 = I generic p")
    require((gamma5 * d_gen + d_gen * hat_g5_gen).applyfunc(sp.expand) == sp.zeros(4), "Luscher axial generic p")

    # Nonzero-index Hermitian sign matrix sign(H) = diag(1, 1, 1, -1) in the diagonal gamma_5 basis:
    # gamma_5 = diag(1, 1, -1, -1) gives D = diag(2, 2, 0, 2), one gamma_5 = -1 zero mode -> index(D) = -1,
    # and Tr(gamma_5 + hat_gamma_5) = -Tr(gamma_5 D) = -Tr(sign H) = -2 = 2 index(D).
    g5_diag = sp.diag(1, 1, -1, -1)
    sign_top = sp.diag(1, 1, 1, -1)
    d_top = i4 + g5_diag * sign_top
    hat_g5_top = g5_diag * (i4 - d_top)
    p_plus = (i4 + g5_diag) / 2
    hat_p_minus = (i4 - hat_g5_top) / 2
    require(g5_diag * d_top + d_top * g5_diag == d_top * g5_diag * d_top, "GW nonzero index")
    require(hat_g5_top == -sign_top and hat_g5_top * hat_g5_top == i4, "hat_gamma_5 = -sign(H)")
    require(p_plus * p_plus == p_plus and hat_p_minus * hat_p_minus == hat_p_minus, "chiral projectors idempotent")
    require(p_plus * d_top == d_top * hat_p_minus, "P_+ D = D hat_P_-")
    jacobian_trace = int(sp.trace(g5_diag + hat_g5_top))
    gw_trace = int(-sp.trace(g5_diag * d_top))
    sign_trace = int(-sp.trace(sign_top))
    # Zero modes: D = diag(2, 2, 0, 2) -> 0 modes with gamma_5 = +1, 1 mode with gamma_5 = -1 -> index = -1.
    index_d = 0 - 1
    require(jacobian_trace == gw_trace == sign_trace == 2 * index_d == -2, "Luscher Jacobian anomaly index")
    return {
        "massless_corners": massless_corners,
        "lifted_corners": lifted_corners,
        "generic_gw_and_axial_hold": True,
        "nonzero_index": index_d,
        "jacobian_trace": jacobian_trace,
    }


def _bracket_2d(a: tuple[int, int], b: tuple[int, int]) -> int:
    """[a b] = omega_a omega_b (z_a - z_b) for 2-vectors (omega, omega * z) (arXiv:2602.12176v2 eq. 5)."""
    return a[1] * b[0] - a[0] * b[1]


def _sgn(value: int) -> int:
    return (value > 0) - (value < 0)


def _r1_product_formula(adj_signs: list[int], cumul_signs: list[int]) -> int:
    """Equation (39) of arXiv:2602.12176v2: 2^-(n-2) prod_{m=2}^{n-1} (sg_{m,m+1} + sg_{1,2..m})."""
    product = 1
    for s_adj, s_cum in zip(adj_signs, cumul_signs, strict=True):
        product *= (s_adj + s_cum) // 2
    return product


def _berends_giele_r1(momenta: list[tuple[int, int]]) -> int:
    """Exact integer stripped single-minus tree amplitude from the half-collinear recursion (arXiv:2602.12176v2
    eqs. 18-22, matching gororoba-open crates/gororoba_algebra/src/physics/amplitudes.rs)."""
    tail = momenta[1:]
    memo: dict[tuple[int, int], int] = {}

    def preamplitude(lo: int, hi: int) -> int:
        if hi - lo == 1:
            return 1
        key = (lo, hi)
        if key in memo:
            return memo[key]
        total = 0
        for parts in range(2, hi - lo + 1):
            for cuts in itertools.combinations(range(lo + 1, hi), parts - 1):
                bounds = (lo, *cuts, hi)
                blocks = [
                    (sum(tail[k][0] for k in range(a, b)), sum(tail[k][1] for k in range(a, b)))
                    for a, b in itertools.pairwise(bounds)
                ]
                # Vertex V(blocks): product of adjacent signs when every cut has adjacent == -partial.
                right = (sum(b[0] for b in blocks[1:]), sum(b[1] for b in blocks[1:]))
                left = blocks[0]
                vertex = 1
                for idx in range(len(blocks) - 1):
                    s_adj = _sgn(_bracket_2d(blocks[idx], blocks[idx + 1]))
                    s_part = _sgn(_bracket_2d(left, right))
                    require(s_adj != 0 and s_part != 0, "momentum lies on a chamber wall")
                    if s_adj == s_part:
                        vertex = 0
                        break
                    vertex *= s_adj
                    left = (left[0] + blocks[idx + 1][0], left[1] + blocks[idx + 1][1])
                    right = (right[0] - blocks[idx + 1][0], right[1] - blocks[idx + 1][1])
                if vertex != 0:
                    prod_sub = 1
                    for a, b in itertools.pairwise(bounds):
                        prod_sub *= preamplitude(a, b)
                    total += vertex * prod_sub
        memo[key] = total
        return total

    # Final contraction at gluon 1 (eq. 18): full partitions of 2..n into >= 2 parts with conjugate vertex.
    n_tail = len(tail)
    ans = 0
    for parts in range(2, n_tail + 1):
        for cuts in itertools.combinations(range(1, n_tail), parts - 1):
            bounds = (0, *cuts, n_tail)
            blocks = [
                (sum(tail[k][0] for k in range(a, b)), sum(tail[k][1] for k in range(a, b)))
                for a, b in itertools.pairwise(bounds)
            ]
            right = (sum(b[0] for b in blocks[1:]), sum(b[1] for b in blocks[1:]))
            left = blocks[0]
            conj_v = 1
            for idx in range(len(blocks) - 1):
                s_adj = _sgn(_bracket_2d(blocks[idx], blocks[idx + 1]))
                s_part = _sgn(_bracket_2d(left, right))
                require(s_adj != 0 and s_part != 0, "momentum lies on a chamber wall")
                if s_adj != s_part:
                    conj_v = 0
                    break
                conj_v *= s_adj
                left = (left[0] + blocks[idx + 1][0], left[1] + blocks[idx + 1][1])
                right = (right[0] - blocks[idx + 1][0], right[1] - blocks[idx + 1][1])
            if conj_v != 0:
                prod_sub = 1
                for a, b in itertools.pairwise(bounds):
                    prod_sub *= preamplitude(a, b)
                ans += conj_v * prod_sub
    return ans


def klein_spinor_r1_sign_imbalance() -> dict[str, object]:
    """Exact verification of (2,2) Klein-signature split quaternions M_2(R) ~= ParamTower(-1, +1) and the public R_1
    single-minus gluon sign-imbalance identity (arXiv:2602.12176v2 eq. 39; gororoba-open C-777)."""
    x0, x1, x2, x3 = sp.symbols("x0 x1 x2 x3")
    e0 = sp.eye(2)
    e1 = sp.Matrix([[0, -1], [1, 0]])  # e1^2 = -I
    e2 = sp.Matrix([[0, 1], [1, 0]])  # e2^2 = +I
    e3 = sp.Matrix([[1, 0], [0, -1]])  # e3^2 = +I, e1*e2 = -e3
    require(e1 * e1 == -e0 and e2 * e2 == e0 and e3 * e3 == e0, "split-quaternion squares")
    require(e1 * e2 == -e3 and e2 * e1 == e3, "split-quaternion anticommutation")
    mat = x0 * e0 + x1 * e1 + x2 * e2 + x3 * e3
    require(sp.expand(mat.det() - (x0**2 + x1**2 - x2**2 - x3**2)) == 0, "Klein (2,2) determinant norm")

    # Exhaustive free-sign chamber counts for n = 3..6: nonzero iff imbalance = 0 (2^(n-2) of 4^(n-2) assignments).
    free_counts: dict[str, list[int]] = {}
    for n in (3, 4, 5, 6):
        pairs = n - 2
        nonzero = 0
        for bits in itertools.product((1, -1), repeat=2 * pairs):
            adj = list(bits[:pairs])
            cum = list(bits[pairs:])
            amp = _r1_product_formula(adj, cum)
            imbalance_zero = all(a == c for a, c in zip(adj, cum, strict=True))
            require((amp != 0) == imbalance_zero, f"n={n} sign imbalance equivalence")
            if amp != 0:
                nonzero += 1
        require(nonzero == 2**pairs, f"n={n} nonzero chamber count")
        free_counts[str(n)] = [nonzero, 4**pairs]

    # Explicit R_1 kinematic momenta (omega_1 < 0 < omega_a, sum = (0, 0)) comparing eq. (39) against Berends-Giele:
    # Monotone slopes z_2 < z_3 < ... < z_n give all signs -1 (nonzero); non-monotone slopes hit vanishing chambers.
    def make_r1(omegas_tail: list[int], slopes_tail: list[int]) -> list[tuple[int, int]]:
        tail = [(w, w * z) for w, z in zip(omegas_tail, slopes_tail, strict=True)]
        first = (-sum(p[0] for p in tail), -sum(p[1] for p in tail))
        return [first, *tail]

    kinematic_cases = [
        make_r1([1, 1], [1, 3]),  # n = 3 monotone -> -1
        make_r1([1, 1, 1], [1, 2, 4]),  # n = 4 monotone -> +1
        make_r1([1, 2, 1], [1, 5, 2]),  # n = 4 non-monotone matching signs -> -1
        make_r1([1, 1, 1], [5, 1, 2]),  # n = 4 mismatched signs at m = 3 -> 0
        make_r1([1, 1, 1, 1], [1, 2, 4, 9]),  # n = 5 monotone -> -1
        make_r1([1, 1, 2, 1], [1, 6, 2, 7]),  # n = 5 mismatched -> 0
        make_r1([1, 1, 1, 1, 1], [1, 2, 4, 8, 17]),  # n = 6 monotone -> +1
    ]
    matched_amps: list[int] = []
    for moms in kinematic_cases:
        n = len(moms)
        adj = [_sgn(_bracket_2d(moms[m - 1], moms[m])) for m in range(2, n)]
        cum = []
        for m in range(2, n):
            psum = (sum(moms[k][0] for k in range(1, m)), sum(moms[k][1] for k in range(1, m)))
            cum.append(_sgn(_bracket_2d(moms[0], psum)))
        r1_val = _r1_product_formula(adj, cum)
        bg_val = _berends_giele_r1(moms)
        require(r1_val == bg_val, f"n={n} eq. (39) {r1_val} != Berends-Giele {bg_val}")
        matched_amps.append(r1_val)
    require(matched_amps == [-1, 1, -1, 0, -1, 0, 1], f"kinematic amplitudes {matched_amps}")
    return {
        "klein_signature_norm": "x0^2 + x1^2 - x2^2 - x3^2",
        "free_sign_nonzero_counts": free_counts,
        "kinematic_r1_matches_bg": matched_amps,
    }


def run(max_level: int) -> dict[str, object]:
    table = hurwitz_radon_table(max_level)
    levels = (4, 5, 6)
    singularity = ordered_map(two_term_singularity, list(levels), min_items=2)
    spans = {int(row["level"]): int(row["max_span"]) for row in table}
    return {
        "hurwitz_radon": table,
        "sedenion_pair_coincidence": sedenion_pair_coincidence(),
        "two_term_singularity": {f"A_{level}": counts for level, counts in zip(levels, singularity, strict=True)},
        "chain_volume_element": chain_volume_element(),
        "craig_register": craig_register(spans[6] if 6 in spans else int(level_report(6)["max_span"])),
        "dst_balances": dst_balances(),
        "dst_ratio_at_printed_minimum": dst_ratio_at_printed_minimum(),
        "stasheff_octonion": stasheff_octonion(),
        "octonion_differentials": octonion_differentials(),
        "foldmerge_two_state": foldmerge_two_state(),
        "surreal_sedenion_zero_divisors": surreal_sedenion_zero_divisors(),
        "overlap_ginsparg_wilson_luscher": overlap_ginsparg_wilson_luscher(),
        "klein_spinor_r1_sign_imbalance": klein_spinor_r1_sign_imbalance(),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--max-level",
        type=int,
        default=7,
        help="highest level of the basis-span table; every other check runs at its own fixed level",
    )
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    result = json.dumps(run(args.max_level), indent=1, sort_keys=True)
    if args.out:
        args.out.write_text(result + "\n", encoding="utf-8")
    print(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
