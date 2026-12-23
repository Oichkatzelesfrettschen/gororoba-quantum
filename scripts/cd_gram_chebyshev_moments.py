"""Record of Gram moments of sparse Cayley-Dickson operands: spectra, defects, Chebyshev truncation, contraction.

Claim. docs/evidence/cd-gram-chebyshev-moments/predictions.md states G1 to G7 with their falsifiers, committed before
this producer and before the QRNG draw of its supports. For a support of m basis units with unit coefficients,
A = L^T L is an integer matrix. The record checks an anticommuting support on which A is scalar (G1), operands whose
largest eigenvalue is 2^(n-3) times the squared norm (G2), fourfold spectra and cut ranks of drawn supports (G3), the
defect operators L_i^T L_j + L_j^T L_i and their Walsh supports (G4), the order and span of the group of unit left
multiplications (G5), the least monomial degree that reproduces tr T_k(A / m^2) / 2^n to 1/1000 against k lambda / m^2
(G6), and a word-by-word transfer contraction of tr A^J built from the closed form of the sign (G7).

Arithmetic. Python integers and Fraction, python-flint fmpz_mat and fmpz_poly, and numpy integer arrays for sign
tables and Walsh transforms: every rank, characteristic polynomial, factorization, power sum, partial sum and
comparison is exact. The largest eigenvalue is bracketed to 1/16 by exact bisection: a real-rooted polynomial shifted
to t has no negative coefficient exactly when t bounds its roots. The supports come from one ANU draw consumed whole in
index order (SUPPORT_DRAW). Independent items map through parallel.ordered_map in input order.

    "$PYTHON" -B -W error scripts/cd_gram_chebyshev_moments.py --out PATH
    "$PYTHON" -B -W error scripts/cd_gram_chebyshev_moments.py --check PATH
    "$PYTHON" -B -W error scripts/cd_gram_chebyshev_moments.py --self-test
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import itertools
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np
from flint import fmpz_mat, fmpz_poly

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import cd_core  # noqa: E402
import parallel  # noqa: E402

SUPPORT_DRAW = "docs/evidence/anu_qrng/draw-2026-12-23T041556Z.json"
SOURCES = (
    "gororoba_quantum/cd_core.py",
    "gororoba_quantum/parallel.py",
    "scripts/cd_gram_chebyshev_moments.py",
    SUPPORT_DRAW,
)
Operand = tuple[tuple[int, int], ...]
"""An operand as (index, integer coefficient) pairs."""

SCALAR_LEVELS = tuple(range(3, 9))
WITNESSES: dict[int, Operand] = {
    4: ((1, 1), (10, 1)),
    5: ((3, 1), (20, 1), (12, -1), (27, 1)),
    6: ((3, 1), (20, 1), (12, -1), (27, 1), (36, 1), (43, 1), (51, -1), (60, 1)),
    7: (
        ((3, 1), (20, 1), (12, -1), (27, 1), (36, 1), (43, 1), (51, -1), (60, 1))
        + ((68, 1), (75, 1), (83, -1), (92, 1), (99, -1), (108, 1), (116, -1), (123, -1))
    ),
}
SPECTRUM_LEVELS = (5, 6, 7)
SPECTRUM_SUPPORTS = 6
DEFECT_RANK_LEVELS = (3, 4, 5, 6)
DEFECT_WALSH_LEVELS = (4, 5, 6, 7)
DEFECT_NONZERO = {3: 0, 4: 42, 5: 294, 6: 1518, 7: 6942}
DEFECT_RANK = {3: 1, 4: 22, 5: 127, 6: 592}
WALSH_MAX_SIZE = {4: 2, 5: 6, 6: 12, 7: 24}
GROUP_LEVELS = (3, 4)
TRUNCATION_LEVEL = 8
TRUNCATION_SIZES = (14, 28, 56, 112)
TRUNCATION_SUPPORTS = 2
TRUNCATION_DEGREES = (224, 896)
TOLERANCE = Fraction(1, 1000)
BRACKET = 16
"""The largest eigenvalue is bracketed between consecutive multiples of 1 / BRACKET."""
L1_IDENTITY_DEGREES = 60
DENSE_CASES = tuple((n, m, j) for n in (8, 10) for m, j in ((4, 2), (4, 3), (6, 2)))
LARGE_LEVELS = (16, 24, 32)
PAIRS_PER_LEVEL = 3


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def primes(count: int) -> list[int]:
    found: list[int] = []
    candidate = 2
    while len(found) < count:
        if all(candidate % p for p in found if p * p <= candidate):
            found.append(candidate)
        candidate += 1
    return found


class Cursor:
    """Reads the draw's values in index order; every read advances, so no value serves two items."""

    def __init__(self, values: list[int]) -> None:
        self.values = values
        self.position = 0
        self.skipped = 0

    def take(self) -> int:
        require(self.position < len(self.values), "the draw is exhausted")
        value = self.values[self.position]
        self.position += 1
        return value

    def index(self, n: int) -> int:
        """v mod 2^n for n <= 16; (65536 v + w) mod 2^n from two values above that."""
        if n <= 16:
            return self.take() % (1 << n)
        high = self.take()
        return (65536 * high + self.take()) % (1 << n)

    def support(self, n: int, size: int) -> tuple[int, ...]:
        found: list[int] = []
        while len(found) < size:
            index = self.index(n)
            if index in found:
                self.skipped += 1
            else:
                found.append(index)
        return tuple(found)


def draw_values() -> list[int]:
    record = json.loads((ROOT / SUPPORT_DRAW).read_text(encoding="utf-8"))
    return [int(value) for value in record["values"]]


def units(support: tuple[int, ...]) -> Operand:
    return tuple((p, 1) for p in support)


@functools.lru_cache(maxsize=8)
def sign_table(n: int) -> np.ndarray:
    """cd_sign(2^n, a, b) as an int8 array, row a, column b."""
    dim = 1 << n
    return np.array([[cd_core.cd_sign(dim, a, b) for b in range(dim)] for a in range(dim)], dtype=np.int8)


def left_matrix(n: int, operand: Operand) -> fmpz_mat:
    """The matrix of L_x: column u holds c * cd_sign(p, u) in row p xor u for each term c e_p."""
    dim = 1 << n
    rows = [[0] * dim for _ in range(dim)]
    for p, c in operand:
        for u in range(dim):
            rows[p ^ u][u] += c * cd_core.cd_sign(dim, p, u)
    return fmpz_mat(rows)


def gram(n: int, operand: Operand) -> fmpz_mat:
    left = left_matrix(n, operand)
    return left.transpose() * left


def trace(matrix: fmpz_mat) -> int:
    return sum(int(matrix[i, i]) for i in range(matrix.nrows()))


def scalar_item(n: int) -> bool:
    """G1: L^T L of the support {0, 1, 2, 4, ..., 2^(n-1)} with prime coefficients is the squared norm times I."""
    support = (0, *(1 << a for a in range(n)))
    operand = tuple(zip(support, primes(len(support)), strict=True))
    dim = 1 << n
    norm = sum(c * c for _, c in operand)
    return bool(gram(n, operand) == norm * fmpz_mat([[int(r == q) for q in range(dim)] for r in range(dim)]))


def is_scalar(matrix: fmpz_mat) -> bool:
    size = matrix.nrows()
    return all(matrix[r, q] == (matrix[0, 0] if r == q else 0) for r in range(size) for q in range(size))


def shifted_coefficients(poly: fmpz_poly, shift: Fraction) -> list[int]:
    """Coefficients of denominator^degree * poly(x + shift), integers with the signs of those of poly(x + shift)."""
    degree = int(poly.degree())
    den = shift.denominator
    scaled = fmpz_poly([int(c) * den ** (degree - i) for i, c in enumerate(poly.coeffs())])
    # scaled(y) = den^degree * poly(y / den); substituting y = den x + numerator gives den^degree * poly(x + shift).
    return [int(c) for c in scaled(fmpz_poly([shift.numerator, den])).coeffs()]


def bounds_roots(poly: fmpz_poly, value: Fraction) -> bool:
    """For a real-rooted polynomial with positive leading coefficient: every root is at most value."""
    return all(c >= 0 for c in shifted_coefficients(poly, value))


def witness_item(n: int) -> dict[str, Any]:
    """G2: 2^(n-3) |x|^2 is a root of the characteristic polynomial of L^T L and bounds every root."""
    operand = WITNESSES[n]
    norm = sum(c * c for _, c in operand)
    target = (1 << (n - 3)) * norm
    poly = gram(n, operand).charpoly()
    return {
        "terms": len(operand),
        "norm_squared": norm,
        "root": bool(poly(target) == 0),
        "bounds_roots": bounds_roots(poly, Fraction(target)),
        "smaller_fails": not bounds_roots(poly, Fraction(target) - Fraction(1, BRACKET)),
    }


def fourth_power_form(poly: fmpz_poly) -> dict[str, Any]:
    """Whether a monic polynomial is s^4, and then the degree of s and whether s is squarefree."""
    _, factors = poly.factor()
    fourth = all(e % 4 == 0 for _, e in factors)
    return {
        "fourth_power": fourth,
        "degree": sum(int(f.degree()) * e // 4 for f, e in factors) if fourth else None,
        "squarefree": fourth and all(e == 4 for _, e in factors),
    }


def cut_rank(matrix: fmpz_mat, n: int, t: int) -> int:
    """Rank of an operator across the cut between the low t bits of (row, column) and the rest."""
    low = 1 << t
    high = 1 << (n - t)
    rows = [[0] * (high * high) for _ in range(low * low)]
    for r in range(1 << n):
        for q in range(1 << n):
            value = int(matrix[r, q])
            if value:
                rows[(r % low) * low + q % low][(r // low) * high + q // low] = value
    return int(fmpz_mat(rows).rank())


def spectrum_item(item: tuple[int, tuple[int, ...]]) -> dict[str, Any]:
    """G3: the fourth-power form of the characteristic polynomial and the cut ranks of A^2."""
    n, support = item
    matrix = gram(n, units(support))
    square = matrix * matrix
    ranks = [cut_rank(square, n, t) for t in range(1, n)]
    rule = [min(4**t, 4 ** (n - t) // 2) for t in range(1, n)]
    return {
        "support": list(support),
        **fourth_power_form(matrix.charpoly()),
        "cut_ranks": ranks,
        "cut_rule": ranks == rule,
    }


def defect_vector(table: np.ndarray, i: int, j: int) -> np.ndarray:
    """w(u) with (L_i^T L_j + L_j^T L_i) e_u = w(u) e_(u xor i xor j), an int64 vector with entries in {-2, 0, 2}."""
    u = np.arange(table.shape[0])
    shifted = u ^ i ^ j
    return table[i, shifted].astype(np.int64) * table[j, u] + table[j, shifted].astype(np.int64) * table[i, u]


def walsh(vector: np.ndarray) -> np.ndarray:
    """The unnormalized Walsh-Hadamard transform of an integer vector of length 2^n."""
    out = vector.astype(np.int64)
    step = 1
    while step < len(out):
        pairs = out.reshape(-1, 2, step)
        out = np.stack([pairs[:, 0] + pairs[:, 1], pairs[:, 0] - pairs[:, 1]], axis=1).reshape(-1)
        step *= 2
    return out


@functools.cache
def cached_sign_table(n: int) -> Any:
    return sign_table(n)


def defect_rows(item: tuple[int, int]) -> list[tuple[int, list[int], int, int]]:
    """The nonzero defect vectors of the pairs (i, j), j > i: class i xor j, vector, Walsh size and least weight."""
    n, i = item
    table = cached_sign_table(n)
    rows = []
    for j in range(i + 1, 1 << n):
        vector = defect_vector(table, i, j)
        if not vector.any():
            continue
        nonzero = np.nonzero(walsh(vector))[0]
        rows.append((i ^ j, [int(v) for v in vector], len(nonzero), min(int(z).bit_count() for z in nonzero)))
    return rows


def defect_item(item: tuple[int, bool]) -> dict[str, Any]:
    """G4: count of nonzero defect operators, rank of their span with the identity, and Walsh supports."""
    n, with_rank = item
    dim = 1 << n
    classes: dict[int, list[list[int]]] = {}
    weights: list[int] = []
    sizes: list[int] = []
    for rows in parallel.ordered_map(defect_rows, [(n, i) for i in range(dim)], 1):
        for shift, vector, size, weight in rows:
            classes.setdefault(shift, []).append(vector)
            sizes.append(size)
            weights.append(weight)
    out: dict[str, Any] = {"nonzero": sum(len(v) for v in classes.values())}
    if with_rank:
        # Operators of different classes i xor j have disjoint supports, so the rank adds over classes;
        # 1 is the identity.
        out["span_rank"] = 1 + sum(int(fmpz_mat(rows).rank()) for rows in classes.values())
    if sizes:
        out["walsh"] = {"min_weight": min(weights), "min_size": min(sizes), "max_size": max(sizes)}
    return out


def group_item(n: int) -> dict[str, int]:
    """G5: order of the group the unit left multiplications generate, and the dimension of its span."""
    dim = 1 << n
    generators = [np.array(left_matrix(n, ((p, 1),)).tolist(), dtype=np.int64) for p in range(dim)]
    identity = np.eye(dim, dtype=np.int64)
    seen = {identity.tobytes(): identity}
    frontier = [identity]
    while frontier:
        grown = []
        for element in frontier:
            for generator in generators:
                product = generator @ element
                key = product.tobytes()
                if key not in seen:
                    seen[key] = product
                    grown.append(product)
        frontier = grown
    span = fmpz_mat([[int(v) for v in element.reshape(-1)] for element in seen.values()]).rank()
    return {"order": len(seen), "span": int(span)}


@functools.lru_cache(maxsize=4)
def chebyshev(k: int) -> tuple[int, ...]:
    """Monomial coefficients of T_k, lowest degree first."""
    previous, current = [1], [0, 1]
    if k == 0:
        return tuple(previous)
    for _ in range(k - 1):
        following = [0] + [2 * c for c in current]
        for i, c in enumerate(previous):
            following[i] -= c
        previous, current = current, following
    return tuple(current)


def power_sums(poly: fmpz_poly, count: int) -> list[int]:
    """Power sums p_0 to p_count of the roots of a monic integer polynomial, by Newton's identities."""
    degree = int(poly.degree())
    coefficients = [int(c) for c in poly.coeffs()]
    require(coefficients[degree] == 1, "the polynomial is monic")
    sums = [degree]
    for j in range(1, count + 1):
        total = -j * coefficients[degree - j] if j <= degree else 0
        for i in range(1, min(j - 1, degree) + 1):
            total -= coefficients[degree - i] * sums[j - i]
        sums.append(total)
    return sums


def largest_root_floor(poly: fmpz_poly, low: int, high: int) -> int:
    """The largest N with N / BRACKET below the largest root of a real-rooted poly whose roots lie in (low, high]."""
    lower = low * BRACKET
    upper = high * BRACKET
    require(bounds_roots(poly, Fraction(upper, BRACKET)), "the upper end bounds the roots")
    require(not bounds_roots(poly, Fraction(lower, BRACKET)), "the lower end lies below the largest root")
    while upper - lower > 1:
        middle = (lower + upper) // 2
        if bounds_roots(poly, Fraction(middle, BRACKET)):
            upper = middle
        else:
            lower = middle
    return lower


def truncation_degree(sums: list[int], k: int, scale: int, dim: int) -> dict[str, Any]:
    """E = sum_j t_j p_j / (scale^j dim) for T_k, and the least J whose later partial sums all stay near E.

    A partial sum counts as near when its distance from E is strictly below TOLERANCE. The moment is E in
    millionths, rounded down (toward minus infinity).
    """
    coefficients = chebyshev(k)
    common = scale**k
    terms = [coefficients[j] * sums[j] * scale ** (k - j) for j in range(k + 1)]
    exact = sum(terms)
    bound = TOLERANCE * common * dim
    partial = 0
    least = 0
    for j, term in enumerate(terms):
        partial += term
        if abs(partial - exact) >= bound:
            least = j + 1
    value = Fraction(exact, common * dim)
    return {"degree": least, "moment_millionths": int(value * 1_000_000 // 1)}


def truncation_item(item: tuple[int, tuple[int, ...]]) -> dict[str, Any]:
    """G6: the bracket of the largest eigenvalue of A and the truncation degree at each k."""
    n, support = item
    m = len(support)
    poly = gram(n, units(support)).charpoly()
    radical = poly // poly.gcd(poly.derivative())
    floor = largest_root_floor(radical, m, m * m)
    sums = power_sums(poly, max(TRUNCATION_DEGREES))
    out: dict[str, Any] = {"support": list(support), "m": m, "largest_root_floor_16ths": floor, "degrees": {}}
    for k in TRUNCATION_DEGREES:
        entry = truncation_degree(sums, k, m * m, 1 << n)
        entry["ratio_thousandths"] = ratio_bracket(entry["degree"], m, k, floor)
        out["degrees"][str(k)] = entry
    return out


def ratio_bracket(degree: int, m: int, k: int, floor: int) -> list[int]:
    """J m^2 / (k lambda) for lambda in (floor / 16, (floor + 1) / 16], in thousandths, rounded outward."""
    low = Fraction(degree * m * m * BRACKET, k * (floor + 1))
    high = Fraction(degree * m * m * BRACKET, k * floor)
    return [int(low * 1000 // 1), -int(-high * 1000 // 1)]


def word_sum(n: int, word_units: tuple[int, ...], offsets: tuple[int, ...], mutant: bool = False) -> tuple[int, int]:
    """The sum over u of the product over t of cd_sign(units[t], u xor offsets[t]), and the peak state count.

    The closed form f(a, b) = sum_i b_i d(a|i) d(b|i) d(a|i + b|i) + a_i d(b|i) + a_i b_i reads the bits from 0 up with
    the state (d(a|i), d(b|i), d(a|i + b|i)) per factor. The mutant drops the term a_i d(b|i). d(a|i) is fixed by the
    word, and the two other flags of a factor say whether u agrees below bit i with its offset or with its offset xor
    its unit. A word with zero XOR has at most 2J such targets, the indices along its cycle, and u agrees below bit i
    with one class of them or with none, so at most 2J + 1 states carry a value.
    """
    count = len(word_units)
    states: dict[tuple[int, ...], int] = {(0,) * (3 * count): 1}
    peak = 1
    for i in range(n):
        grown: dict[tuple[int, ...], int] = {}
        a_bits = [unit >> i & 1 for unit in word_units]
        c_bits = [offset >> i & 1 for offset in offsets]
        for state, value in states.items():
            for u_bit in (0, 1):
                parity = 0
                following = list(state)
                for t in range(count):
                    a = a_bits[t]
                    b = u_bit ^ c_bits[t]
                    da, db, dab = state[3 * t], state[3 * t + 1], state[3 * t + 2]
                    parity ^= (b & da & db & dab) ^ (0 if mutant else a & db) ^ (a & b)
                    following[3 * t] = da | a
                    following[3 * t + 1] = db | b
                    following[3 * t + 2] = dab | (a ^ b)
                key = tuple(following)
                grown[key] = grown.get(key, 0) + (-value if parity else value)
        states = {key: value for key, value in grown.items() if value}
        peak = max(peak, len(states))
    return sum(states.values()), peak


def contraction(n: int, support: tuple[int, ...], power: int, mutant: bool = False) -> tuple[int, int]:
    """tr (L^T L)^power for unit coefficients, word by word, and the largest peak state count of a word.

    A word r_1 q_1 ... r_J q_J stands for L_(r_1)^T L_(q_1) ... L_(r_J)^T L_(q_J). Applied to e_u from the right,
    L_q e_w = cd_sign(q, w) e_(q xor w) and L_r^T e_v = cd_sign(r, r xor v) e_(r xor v), so each factor reads the sign
    at u xor a fixed offset, and the word contributes only when its indices XOR to zero.
    """
    parts = parallel.ordered_map(contraction_part, [(n, support, power, mutant, first) for first in support], 1)
    return sum(total for total, _ in parts), max(peak for _, peak in parts)


def contraction_part(item: tuple[int, tuple[int, ...], int, bool, int]) -> tuple[int, int]:
    """The words of a contraction whose first index is given: their sum and their largest peak state count."""
    n, support, power, mutant, first = item
    total = 0
    peak = 0
    for rest in itertools.product(support, repeat=2 * power - 1):
        word = (first, *rest)
        if functools.reduce(lambda x, y: x ^ y, word):
            continue
        word_units: list[int] = []
        offsets: list[int] = []
        offset = 0
        for t in range(power - 1, -1, -1):
            r, q = word[2 * t], word[2 * t + 1]
            word_units.append(q)
            offsets.append(offset)
            offset ^= q ^ r
            word_units.append(r)
            offsets.append(offset)
        value, states = word_sum(n, tuple(word_units), tuple(offsets), mutant)
        total += value
        peak = max(peak, states)
    return total, peak


def dense_trace(n: int, support: tuple[int, ...], power: int) -> int:
    matrix = gram(n, units(support))
    product = matrix
    for _ in range(power - 1):
        product = product * matrix
    return trace(product)


def dense_item(item: tuple[int, tuple[int, ...], int]) -> dict[str, Any]:
    """G7: the contraction against the dense trace, and the mutant contraction as control."""
    n, support, power = item
    value, peak = contraction(n, support, power)
    reference = dense_trace(n, support, power)
    return {
        "n": n,
        "support": list(support),
        "power": power,
        "trace": str(value),
        "equals_dense": value == reference,
        "mutant_differs": contraction(n, support, power, True)[0] != reference,
        "peak_states": peak,
    }


def anticommuting_item(item: tuple[int, int]) -> dict[str, Any]:
    """G7: on {0, 1, 2^(n-2), 2^(n-1)} the trace is 4^J 2^n."""
    n, power = item
    value, peak = contraction(n, (0, 1, 1 << (n - 2), 1 << (n - 1)), power)
    return {"n": n, "power": power, "equals_closed_form": value == 4**power << n, "peak_states": peak}


def aligned_pair_closed_form(k: int, i: int, j: int) -> int:
    """closedForm of gororoba-math AlignedPairClosedForm.lean: 4 sum_{t=3}^{k-1} 2^(k-1-t) clearedXorParity(i, j, t)."""

    def degenerate(p: int) -> bool:
        low_i = i & ((1 << p) - 1)
        low_j = j & ((1 << p) - 1)
        return (i >> p & 1) != (j >> p & 1) and (low_i == 0 or low_j == 0 or low_i == low_j)

    splits = [p for p in range(k) if degenerate(p)]
    cleared = [((i ^ j) >> s & 1) & int(all(p < s for p in splits)) for s in range(k)]
    return 4 * sum((1 << (k - 1 - t)) * (sum(cleared[t:]) % 2) for t in range(3, k))


def pair_item(item: tuple[int, tuple[int, int]]) -> dict[str, Any]:
    """G7: tr A^2 = 4 2^n + 8 N for a pair, N the closed form of the aligned-pair count."""
    n, pair = item
    value, peak = contraction(n, pair, 2)
    count = aligned_pair_closed_form(n, *pair)
    return {
        "n": n,
        "pair": list(pair),
        "aligned_pairs": str(count),
        "equals_closed_form": value == (4 << n) + 8 * count,
        "peak_states": peak,
    }


def sources() -> dict[str, str]:
    return {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() for path in SOURCES}


def drawn_items() -> dict[str, Any]:
    """The supports of G3, G6 and G7 in the order predictions.md states, with the count of values read and skipped."""
    cursor = Cursor(draw_values())
    spectrum_items = [(n, cursor.support(n, 2 * n)) for n in SPECTRUM_LEVELS for _ in range(SPECTRUM_SUPPORTS)]
    truncation_items = [
        (TRUNCATION_LEVEL, cursor.support(TRUNCATION_LEVEL, m))
        for m in TRUNCATION_SIZES
        for _ in range(TRUNCATION_SUPPORTS)
    ]
    dense_items = [(n, cursor.support(n, m), power) for n, m, power in DENSE_CASES]
    pair_items = [(n, cursor.support(n, 2)) for n in LARGE_LEVELS for _ in range(PAIRS_PER_LEVEL)]
    return {
        "spectra": spectrum_items,
        "truncation": truncation_items,
        "dense": dense_items,
        "pairs": pair_items,
        "values_read": cursor.position,
        "repeats_skipped": cursor.skipped,
    }


def build_result() -> dict[str, Any]:
    drawn = drawn_items()
    spectrum_items, truncation_items = drawn["spectra"], drawn["truncation"]
    dense_items, pair_items = drawn["dense"], drawn["pairs"]
    used, skipped = drawn["values_read"], drawn["repeats_skipped"]
    scalar = parallel.ordered_map(scalar_item, list(SCALAR_LEVELS), 1)
    witnesses = parallel.ordered_map(witness_item, list(WITNESSES), 1)
    spectra = parallel.ordered_map(spectrum_item, spectrum_items, 1)
    defect_levels = sorted(set(DEFECT_RANK_LEVELS) | set(DEFECT_WALSH_LEVELS))
    defects = parallel.ordered_map(defect_item, [(n, n in DEFECT_RANK_LEVELS) for n in defect_levels], 1)
    groups = parallel.ordered_map(group_item, list(GROUP_LEVELS), 1)
    truncations = parallel.ordered_map(truncation_item, truncation_items, 1)
    dense = parallel.ordered_map(dense_item, dense_items, 1)
    anticommuting_items = [(n, power) for n in LARGE_LEVELS for power in (1, 2, 3)]
    anticommuting = parallel.ordered_map(anticommuting_item, anticommuting_items, 1)
    pairs = parallel.ordered_map(pair_item, pair_items, 1)
    l1 = [1, 1]
    while len(l1) < L1_IDENTITY_DEGREES:
        l1.append(2 * l1[-1] + l1[-2])
    result: dict[str, Any] = {
        "schema": "cd-gram-chebyshev-moments-v1",
        "sources": sources(),
        "draw": {"record": SUPPORT_DRAW, "values_read": used, "repeats_skipped": skipped},
        "scalar_support": {
            "levels": {str(n): ok for n, ok in zip(SCALAR_LEVELS, scalar, strict=True)},
            "control_e1_e10_scalar": is_scalar(gram(4, ((1, 1), (10, 1)))),
        },
        "norm_witnesses": {str(n): w for n, w in zip(WITNESSES, witnesses, strict=True)},
        "spectra": {
            str(n): [s for (level, _), s in zip(spectrum_items, spectra, strict=True) if level == n]
            for n in SPECTRUM_LEVELS
        },
        "defects": {str(n): d for n, d in zip(defect_levels, defects, strict=True)},
        "group": {str(n): g for n, g in zip(GROUP_LEVELS, groups, strict=True)},
        "truncation": {
            "level": TRUNCATION_LEVEL,
            "l1_identity": all(sum(abs(c) for c in chebyshev(k)) == l1[k] for k in range(L1_IDENTITY_DEGREES)),
            "cases": truncations,
        },
        "contraction": {"dense": dense, "anticommuting": anticommuting, "pairs": pairs},
    }
    result["verdicts"] = verdicts(result)
    return result


def verdicts(result: dict[str, Any]) -> dict[str, bool]:
    """Each prediction of predictions.md read against the computed entries."""
    spectra = result["spectra"]
    defects = result["defects"]
    cases = result["truncation"]["cases"]
    contraction_part = result["contraction"]
    peaks = {
        n: max(
            entry["peak_states"]
            for kind in ("anticommuting", "pairs")
            for entry in contraction_part[kind]
            if entry["n"] == n
        )
        for n in LARGE_LEVELS
    }
    return {
        "G1": all(result["scalar_support"]["levels"].values())
        and not result["scalar_support"]["control_e1_e10_scalar"],
        "G2": all(w["root"] and w["bounds_roots"] and w["smaller_fails"] for w in result["norm_witnesses"].values()),
        "G3": all(s["fourth_power"] for level in spectra.values() for s in level)
        and all(s["squarefree"] and s["cut_rule"] for n in (6, 7) for s in spectra[str(n)]),
        "G4": all(defects[str(n)]["nonzero"] == DEFECT_NONZERO[n] for n in DEFECT_RANK_LEVELS)
        and all(defects[str(n)]["span_rank"] == DEFECT_RANK[n] for n in DEFECT_RANK_LEVELS)
        and all(
            defects[str(n)]["walsh"] == {"min_weight": 2, "min_size": 2, "max_size": WALSH_MAX_SIZE[n]}
            for n in DEFECT_WALSH_LEVELS
        ),
        "G5": all(result["group"][str(n)] == {"order": 1 << ((1 << (n - 1)) + n), "span": 4**n} for n in GROUP_LEVELS),
        "G6": result["truncation"]["l1_identity"]
        and all(
            40 * c["m"] <= c["largest_root_floor_16ths"] and c["largest_root_floor_16ths"] + 1 <= 88 * c["m"]
            for c in cases
        )
        and all(
            entry["ratio_thousandths"][0] >= 2300 and entry["ratio_thousandths"][1] <= 2900
            for c in cases
            for entry in c["degrees"].values()
        ),
        "G7": all(d["equals_dense"] and d["mutant_differs"] for d in contraction_part["dense"])
        and all(a["equals_closed_form"] for a in contraction_part["anticommuting"])
        and all(p["equals_closed_form"] for p in contraction_part["pairs"])
        and peaks[32] <= peaks[16],
    }


def validate(result: dict[str, Any]) -> None:
    """Structure, the supports against the draw, derived fields, proved bounds, controls and verdicts.

    A flag or count that only the computation decides (a squarefree mark, a degree, a moment) is guarded by --check,
    which recomputes the record and compares bytes.
    """
    require(result["schema"] == "cd-gram-chebyshev-moments-v1", "schema")
    require(result["sources"] == sources(), "source digests")
    draw = result["draw"]
    require(
        draw["record"] == SUPPORT_DRAW and 0 < draw["values_read"] <= len(draw_values()), "the draw covers the reads"
    )
    for n in SPECTRUM_LEVELS:
        level = result["spectra"][str(n)]
        require(len(level) == SPECTRUM_SUPPORTS, "six supports per spectrum level")
        require(all(len(set(s["support"])) == 2 * n for s in level), "a spectrum support holds 2n distinct indices")
    cases = result["truncation"]["cases"]
    require(
        [c["m"] for c in cases] == [m for m in TRUNCATION_SIZES for _ in range(TRUNCATION_SUPPORTS)], "truncation sizes"
    )
    require(all(len(set(c["support"])) == c["m"] for c in cases), "a truncation support holds m distinct indices")
    require(all(set(c["degrees"]) == {str(k) for k in TRUNCATION_DEGREES} for c in cases), "truncation degrees")
    require(
        all(
            0 < e["degree"] <= int(k) and e["ratio_thousandths"][0] <= e["ratio_thousandths"][1]
            for c in cases
            for k, e in c["degrees"].items()
        ),
        "a truncation degree lies in (0, k] and its ratio bracket is ordered",
    )
    dense = result["contraction"]["dense"]
    require([(d["n"], len(d["support"]), d["power"]) for d in dense] == list(DENSE_CASES), "dense comparison cases")
    require(len(result["contraction"]["pairs"]) == len(LARGE_LEVELS) * PAIRS_PER_LEVEL, "three pairs per large level")
    require(not result["scalar_support"]["control_e1_e10_scalar"], "the control operand e_1 + e_10 is not scalar")
    require(all(d["mutant_differs"] for d in dense), "the mutant contraction differs from every dense trace")
    drawn = drawn_items()
    require(
        draw["values_read"] == drawn["values_read"] and draw["repeats_skipped"] == drawn["repeats_skipped"],
        "the counts of values read and repeats skipped follow from the draw",
    )
    recorded_spectra = [(n, tuple(s["support"])) for n in SPECTRUM_LEVELS for s in result["spectra"][str(n)]]
    require(recorded_spectra == drawn["spectra"], "the spectrum supports are the drawn ones")
    require(
        [(TRUNCATION_LEVEL, tuple(c["support"])) for c in cases] == drawn["truncation"],
        "the truncation supports are the drawn ones",
    )
    require(
        [(d["n"], tuple(d["support"]), d["power"]) for d in dense] == drawn["dense"],
        "the dense comparison supports are the drawn ones",
    )
    require(
        [(p["n"], tuple(p["pair"])) for p in result["contraction"]["pairs"]] == drawn["pairs"],
        "the pairs are the drawn ones",
    )
    for n in SPECTRUM_LEVELS:
        rule = [min(4**t, 4 ** (n - t) // 2) for t in range(1, n)]
        for s in result["spectra"][str(n)]:
            require(s["cut_rule"] == (s["cut_ranks"] == rule), "the cut-rule mark follows from the cut ranks")
            require(not s["fourth_power"] or s["degree"] == 1 << (n - 2), "a fourth root has degree 2^(n-2)")
    for c in cases:
        for k, e in c["degrees"].items():
            bracket = ratio_bracket(e["degree"], c["m"], int(k), c["largest_root_floor_16ths"])
            require(e["ratio_thousandths"] == bracket, "the ratio bracket follows from the degree and the root floor")
    require(result["defects"]["7"]["nonzero"] == DEFECT_NONZERO[7], "the count of nonzero defect operators at n = 7")
    contraction_part = result["contraction"]
    require(
        all(
            e["peak_states"] <= 2 * e["power"] + 1
            for kind in ("dense", "anticommuting")
            for e in contraction_part[kind]
        )
        and all(p["peak_states"] <= 5 for p in contraction_part["pairs"]),
        "a word of 2J factors has at most 2J + 1 joint states",
    )
    require(result["verdicts"] == verdicts(result), "the verdicts follow from the entries")


def serialize(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=1, sort_keys=True, allow_nan=False) + "\n"


def self_test() -> None:
    """Each detector reads a known input and rejects a changed one."""
    require(bounds_roots(fmpz_poly([6, -5, 1]), Fraction(3)), "3 bounds the roots 2 and 3")
    require(not bounds_roots(fmpz_poly([6, -5, 1]), Fraction(47, 16)), "47/16 lies below the root 3")
    require(largest_root_floor(fmpz_poly([6, -5, 1]), 2, 9) == 47, "the largest root 3 has floor 47/16")
    require(largest_root_floor(fmpz_poly([-2, 0, 1]), 1, 2) == 22, "sqrt 2 lies in (22/16, 23/16]")
    require(power_sums(fmpz_poly([6, -5, 1]), 4) == [2, 5, 13, 35, 97], "power sums of the roots 2 and 3")
    require(chebyshev(4) == (1, 0, -8, 0, 8) and chebyshev(1) == (0, 1), "T_4 and T_1")
    form = fourth_power_form(fmpz_poly([-2, 0, 1]) ** 4)
    require(form == {"fourth_power": True, "degree": 2, "squarefree": True}, "a fourth power of a squarefree s")
    require(not fourth_power_form(fmpz_poly([-2, 0, 1]) ** 2)["fourth_power"], "a square is no fourth power")
    require(not fourth_power_form(fmpz_poly([-1, 1]) ** 8)["squarefree"], "a repeated root of s is reported")
    identity = fmpz_mat([[int(r == q) for q in range(16)] for r in range(16)])
    require([cut_rank(identity, 4, t) for t in (1, 2, 3)] == [1, 1, 1], "the identity has cut rank 1")
    swap = fmpz_mat([[int(r == (q >> 2 | (q & 3) << 2)) for q in range(16)] for r in range(16)])
    require(cut_rank(swap, 4, 2) == 16, "a swap of the bit halves has full cut rank")
    require(list(walsh(np.array([1, 1, 1, 1]))) == [4, 0, 0, 0], "the Walsh transform of a constant")
    require(list(walsh(np.array([1, -1, -1, 1]))) == [0, 0, 0, 4], "the Walsh transform of the parity of two bits")
    require(not defect_vector(sign_table(3), 1, 2).any(), "octonion unit left multiplications anticommute")
    require(bool(defect_vector(sign_table(4), 1, 10).any()), "L_1 and L_10 of the sedenions do not anticommute")
    require(group_item(2) == {"order": 8, "span": 4}, "the quaternion units generate a group of order 8 spanning H")
    require(aligned_pair_closed_form(4, 1, 10) == 4 and aligned_pair_closed_form(5, 1, 18) == 12, "aligned-pair counts")
    require(aligned_pair_closed_form(4, 1, 2) == 0, "e_1 + e_2 has no aligned pair")
    for n, support, power in ((5, (1, 10), 2), (5, (3, 12, 20, 27), 3), (6, (1, 7, 22, 40, 61), 2)):
        reference = dense_trace(n, support, power)
        require(contraction(n, support, power)[0] == reference, "the contraction equals the dense trace")
        require(contraction(n, support, power, True)[0] != reference, "the mutant contraction differs")
    require(dense_trace(5, (1, 18), 2) == (4 << 5) + 8 * 12, "the two-term second moment of e_1 + e_18")
    require(scalar_item(4) and not is_scalar(gram(4, ((1, 1), (10, 1)))), "scalar support and its control")
    flat = {"degree": 0, "moment_millionths": 1_000_000}
    require(truncation_degree([4, 0, 0], 0, 9, 4) == flat, "T_0 has moment 1 and needs degree 0")
    cursor = Cursor([5, 5, 65535, 1, 2])
    require(cursor.support(2, 2) == (1, 3) and cursor.skipped == 1, "a repeated index is skipped and counted")
    require(cursor.index(24) == (65536 + 2) % (1 << 24), "two values make an index above 16 bits")
    print("self-test passed")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    arguments = parser.parse_args()
    if arguments.self_test:
        self_test()
        return
    result = build_result()
    validate(result)
    text = serialize(result)
    if arguments.out is not None:
        arguments.out.write_text(text, encoding="utf-8")
        return
    require(arguments.check.read_text(encoding="utf-8") == text, "the recomputed record differs from the file")
    print("record reproduced")


if __name__ == "__main__":
    main()
