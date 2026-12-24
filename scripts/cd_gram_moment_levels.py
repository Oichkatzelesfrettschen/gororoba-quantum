"""Record of Gram-moment levels: lambda / m across levels, gap ratios, truncation degree, sampler second moment.

Claim. docs/evidence/cd-gram-moment-levels/predictions.md states L1 to L4 with their falsifiers, committed before this
producer and before the QRNG draws of its supports. For a support of m basis units with unit coefficients, A = L^T L.
L1 brackets lambda / m at m = 2n for n = 5 to 20 and applies a boundedness rule fixed in advance; L2 measures the
adjacent-gap ratio of the distinct eigenvalues at n = 5 to 8; L3 measures the least monomial degree J that reproduces
tr T_k(A / m^2) / 2^n to 1/1000 for k up to 3584 at n = 7 to 9, against the saddle-point constant rho*(s0) / s0, and the
sampling normalization N_J; L4 computes the second moment of the path sampler at n = 8 exactly.

Arithmetic. Exact: characteristic polynomials, factorizations, ranks and null spaces (python-flint), power sums,
partial sums, N_J and the second moment (Python integers and Fraction), the bisection brackets of lambda at n <= 9, the
Rayleigh lower bound at n >= 10. Float, rounded to the stated grid before it is written: the Lanczos upper end of
lambda at n >= 10 (scipy eigsh, tolerance 1e-12, start vector fixed by index), the gap ratios (midpoints of arb root
enclosures), logarithms, rho* by bisection, and the fits of L1c. The supports come from seventeen ANU draws read in
stamp order (DRAWS). Independent items map through parallel.ordered_map; results do not depend on the worker count.

    "$PYTHON" -B -W error scripts/cd_gram_moment_levels.py --out PATH
    "$PYTHON" -B -W error scripts/cd_gram_moment_levels.py --check PATH
    "$PYTHON" -B -W error scripts/cd_gram_moment_levels.py --self-test
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import itertools
import json
import math
import statistics
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any, cast

import numpy as np
from flint import fmpz_mat, fmpz_poly
from scipy.sparse.linalg import LinearOperator, eigsh

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "scripts"))

import cd_gram_chebyshev_moments as gram_record  # noqa: E402

import cd_core  # noqa: E402
import parallel  # noqa: E402

DRAWS = (
    "docs/evidence/anu_qrng/draw-2026-12-23T183803Z.json",
    "docs/evidence/anu_qrng/draw-2026-12-23T183805Z.json",
    "docs/evidence/anu_qrng/draw-2026-12-23T183807Z.json",
    "docs/evidence/anu_qrng/draw-2026-12-23T183809Z.json",
    "docs/evidence/anu_qrng/draw-2026-12-23T183811Z.json",
    "docs/evidence/anu_qrng/draw-2026-12-23T183813Z.json",
    "docs/evidence/anu_qrng/draw-2026-12-23T183815Z.json",
    "docs/evidence/anu_qrng/draw-2026-12-23T183817Z.json",
    "docs/evidence/anu_qrng/draw-2026-12-23T183819Z.json",
    "docs/evidence/anu_qrng/draw-2026-12-23T183821Z.json",
    "docs/evidence/anu_qrng/draw-2026-12-23T183823Z.json",
    "docs/evidence/anu_qrng/draw-2026-12-23T183825Z.json",
    "docs/evidence/anu_qrng/draw-2026-12-23T183827Z.json",
    "docs/evidence/anu_qrng/draw-2026-12-23T183829Z.json",
    "docs/evidence/anu_qrng/draw-2026-12-23T183831Z.json",
    "docs/evidence/anu_qrng/draw-2026-12-23T183833Z.json",
    "docs/evidence/anu_qrng/draw-2026-12-23T183835Z.json",
)
SOURCES = (
    "gororoba_quantum/cd_core.py",
    "gororoba_quantum/parallel.py",
    "scripts/cd_gram_chebyshev_moments.py",
    "scripts/cd_gram_moment_levels.py",
    *DRAWS,
)
GRID = 1024
"""lambda is bracketed between consecutive multiples of 1 / GRID."""
LAMBDA_LEVELS = tuple(range(5, 21))
LAMBDA_SUPPORTS = 12
EXACT_LAMBDA_TOP = 9
FIT_LEVELS = tuple(range(5, 15))
HOLDOUT_LEVELS = tuple(range(16, 21))
GAP_LEVELS = (5, 6, 7, 8)
GAP_SUPPORTS = 300
TRUNCATION_LEVELS = (7, 8, 9)
TRUNCATION_SUPPORTS = 2
TRUNCATION_DEGREES = (112, 224, 448, 896, 1792, 3584)
# L3c bands of the normalization ratio, at the degrees the predictions name.
NORM_BANDS = {"112": (0.95, 1.20), "448": (0.98, 1.05), "896": (0.98, 1.05), "1792": (0.98, 1.05), "3584": (0.99, 1.01)}
TOLERANCE = Fraction(1, 1000)
MOMENT_LEVEL = 8
MOMENT_SIZES = (14, 14, 28, 28)
MOMENT_DEGREES = (112, 224, 896)
REFERENCE = {"goe": "0.5307", "gue": "0.5996", "gse": "0.6744"}
"""Large-N fits of the mean ratio, Atas, Bogomolny, Giraud and Roux, PRL 110, 084101 (2013), Table I."""
RAYLEIGH_SCALE = 1 << 24
GRID_OFFSET = 1e-4
"""Grid units by which a float bracket end moves outward before rounding, so an end on the grid rounds stably."""
GRID_MARGIN = 1e-6
"""A shifted end within this many grid units of a grid point would round differently on another platform."""
NANO = 10**9


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def truncation_sizes(n: int) -> tuple[int, ...]:
    return tuple(sorted({14, 56, 112, 1 << (n - 2)}))


class Cursor:
    """Reads the draws' values in order; n <= 8 takes one byte per index, high byte first."""

    def __init__(self, values: list[int]) -> None:
        self.values = values
        self.position = 0
        self.skipped = 0
        self.dropped_bytes = 0
        self.pending: int | None = None

    def take(self) -> int:
        require(self.position < len(self.values), "the draws are exhausted")
        value = self.values[self.position]
        self.position += 1
        return value

    def index(self, n: int) -> int:
        if n <= 8:
            if self.pending is not None:
                byte, self.pending = self.pending, None
                return byte % (1 << n)
            value = self.take()
            self.pending = value & 255
            return (value >> 8) % (1 << n)
        if self.pending is not None:
            self.pending = None
            self.dropped_bytes += 1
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


@functools.cache
def draw_values() -> list[int]:
    values: list[int] = []
    for path in DRAWS:
        record = json.loads((ROOT / path).read_text(encoding="utf-8"))
        values.extend(int(value) for value in record["values"])
    return values


def drawn_items() -> dict[str, Any]:
    """The supports of L1, L3, L4 and L2 in the order predictions.md states, with the cursor's counts."""
    cursor = Cursor(draw_values())
    lam = [(n, cursor.support(n, 2 * n)) for n in LAMBDA_LEVELS for _ in range(LAMBDA_SUPPORTS)]
    trunc = [
        (n, cursor.support(n, m))
        for n in TRUNCATION_LEVELS
        for m in truncation_sizes(n)
        for _ in range(TRUNCATION_SUPPORTS)
    ]
    moment = [(MOMENT_LEVEL, cursor.support(MOMENT_LEVEL, m)) for m in MOMENT_SIZES]
    gap = [(n, cursor.support(n, 2 * n)) for n in GAP_LEVELS for _ in range(GAP_SUPPORTS)]
    return {
        "lambda": lam,
        "truncation": trunc,
        "moment": moment,
        "gap": gap,
        "values_read": cursor.position,
        "repeats_skipped": cursor.skipped,
        "bytes_dropped": cursor.dropped_bytes,
    }


def sign_row(a: int, b: np.ndarray, n: int) -> np.ndarray:
    """cd_sign(2^n, a, b) over an array b, by the closed form f(a, b) of the sign parity, read from bit 0 up."""
    parity = np.zeros(b.shape, dtype=np.int64)
    below_a = 0
    below_b = np.zeros(b.shape, dtype=np.int64)
    below_ab = np.zeros(b.shape, dtype=np.int64)
    for i in range(n):
        ai = (a >> i) & 1
        bi = (b >> i) & 1
        parity ^= (bi & below_a & below_b & below_ab) ^ (ai & below_b) ^ (ai & bi)
        below_a |= ai
        below_b |= bi
        below_ab |= ai ^ bi
    return 1 - 2 * parity


def doubled(table: np.ndarray) -> np.ndarray:
    """The sign table one level up, by (a, b)(c, d) = (ac - conj(d) b, da + b conj(c)) on basis units."""
    conj = np.where(np.arange(len(table)) == 0, 1, -1)
    return np.block([[table, table.T], [conj * table, -conj * table.T]])


def letter_counts(item: tuple[int, tuple[int, ...]]) -> tuple[int, int]:
    """M_1 and the number of letters that mix {0, 2^(n-1)} with the other indices."""
    n, support = item
    word_letters = letters(n, support)
    return len(word_letters), mixing_letters(n, word_letters)


def largest_root_floor(poly: fmpz_poly, low: int, high: int) -> int:
    """The largest N with N / GRID below the largest root of a real-rooted poly whose roots lie in (low, high]."""
    lower, upper = low * GRID, high * GRID
    require(gram_record.bounds_roots(poly, Fraction(upper, GRID)), "the upper end bounds the roots")
    require(not gram_record.bounds_roots(poly, Fraction(lower, GRID)), "the lower end lies below the largest root")
    while upper - lower > 1:
        middle = (lower + upper) // 2
        if gram_record.bounds_roots(poly, Fraction(middle, GRID)):
            upper = middle
        else:
            lower = middle
    return lower


def radical(poly: fmpz_poly) -> fmpz_poly:
    return poly // poly.gcd(poly.derivative())


def start_vector(dim: int) -> np.ndarray:
    """A start vector fixed by the index: 1 + frac(u * 2654435761 / 2^32)."""
    u = np.arange(dim, dtype=np.uint64)
    return 1.0 + ((u * np.uint64(2654435761)) % np.uint64(1 << 32)).astype(np.float64) / float(1 << 32)


def lanczos_bracket(n: int, support: tuple[int, ...]) -> dict[str, Any]:
    """Exact Rayleigh lower end and float Lanczos upper end of lambda, on the grid 1 / GRID, each moved outward."""
    dim = 1 << n
    u = np.arange(dim, dtype=np.int64)
    signs = [sign_row(p, u, n) for p in support]
    signs_float = [s.astype(np.float64) for s in signs]

    def gram_apply(vector: np.ndarray) -> np.ndarray:
        image = np.zeros(dim)
        for p, s in zip(support, signs_float, strict=True):
            image[p ^ u] += s * vector
        back = np.zeros(dim)
        for p, s in zip(support, signs_float, strict=True):
            back += s * image[p ^ u]
        return back

    operator = LinearOperator((dim, dim), matvec=gram_apply, dtype=np.float64)
    values, vectors = eigsh(operator, k=1, which="LA", tol=1e-12, v0=start_vector(dim))
    value = float(values[0])
    ritz = vectors[:, 0]
    w = np.rint(ritz / np.abs(ritz).max() * RAYLEIGH_SCALE).astype(np.int64)
    image = np.zeros(dim, dtype=np.int64)
    for p, s in zip(support, signs, strict=True):
        image[p ^ u] += s * w
    rayleigh = Fraction(sum(int(x) * int(x) for x in image.tolist()), sum(int(x) * int(x) for x in w.tolist()))
    shifted_low = float(rayleigh * GRID) - GRID_OFFSET
    shifted_high = value * GRID + GRID_OFFSET
    for scaled in (shifted_low, shifted_high):
        require(abs(scaled - round(scaled)) > GRID_MARGIN, "a bracket end sits on the grid within the float margin")
    low = math.floor(shifted_low)
    high = math.ceil(shifted_high)
    require(low < high, "the Rayleigh end lies below the Lanczos end")
    return {"rayleigh_floor": low, "lanczos_ceiling": high}


def lambda_item(item: tuple[int, tuple[int, ...]]) -> dict[str, Any]:
    """L1: the bracket of lambda; exact bisection at n <= EXACT_LAMBDA_TOP with the float route beside it."""
    n, support = item
    m = len(support)
    out: dict[str, Any] = {"n": n, "support": list(support), **lanczos_bracket(n, support)}
    if n <= EXACT_LAMBDA_TOP:
        poly = gram_record.gram(n, gram_record.units(support)).charpoly()
        out["exact_floor"] = largest_root_floor(radical(poly), m - 1, m * m)
    return out


def ratio_mean(levels: list[float]) -> float | None:
    """The mean adjacent-gap ratio, or None for fewer than three levels, which define no ratio."""
    gaps = [b - a for a, b in itertools.pairwise(levels)]
    if len(gaps) < 2:
        return None
    require(min(gaps) > 0, "distinct levels have positive gaps")
    return sum(min(x, y) / max(x, y) for x, y in itertools.pairwise(gaps)) / (len(gaps) - 1)


def nano(value: float | None) -> int | None:
    return None if value is None else round(value * NANO)


def gap_item(item: tuple[int, tuple[int, ...]]) -> dict[str, Any]:
    """L2: fourth-power form, the distinct levels, their gap ratio with and without the integer levels."""
    n, support = item
    poly = gram_record.gram(n, gram_record.units(support)).charpoly()
    form = gram_record.fourth_power_form(poly)
    _, factors = poly.factor()
    rad = fmpz_poly([1])
    for factor, _ in factors:
        rad *= factor
    integers = sorted(-int(f.coeffs()[0]) for f, _ in factors if f.degree() == 1)
    # python-flint returns (root enclosure, multiplicity) pairs; its stub declares bare acb values.
    roots = cast(list[tuple[Any, int]], rad.complex_roots())
    require(all(abs(float(r.imag.mid())) < 1e-9 for r, _ in roots), "the levels are real")
    levels = sorted(float(r.real.mid()) for r, _ in roots)
    rest = [x for x in levels if all(abs(x - a) > 1e-9 for a in integers)]
    return {
        "n": n,
        "support": list(support),
        "fourth_power": form["fourth_power"],
        "squarefree": form["squarefree"],
        "levels": len(levels),
        "integer_levels": integers,
        "r_nano": nano(ratio_mean(levels)),
        "r_without_integers_nano": nano(ratio_mean(rest)),
    }


@functools.cache
def chebyshev(k: int) -> tuple[int, ...]:
    return gram_record.chebyshev(k)


def truncation(sums: list[int], coefficients: tuple[int, ...], scale: int, dim: int) -> int:
    """The least J from which every monomial partial sum stays strictly within TOLERANCE of the moment."""
    k = len(coefficients) - 1
    terms = [coefficients[j] * sums[j] * scale ** (k - j) for j in range(k + 1)]
    exact = sum(terms)
    bound = TOLERANCE * scale**k * dim
    partial, least = 0, 0
    for j, term in enumerate(terms):
        partial += term
        if abs(partial - exact) >= bound:
            least = j + 1
    return least


def rho_star(s0: float) -> float:
    """The root in (0, 1) of Phi(rho) = artanh(rho) + rho ln(s0 sqrt(1 - rho^2) / rho), by bisection."""

    def phi(rho: float) -> float:
        return math.atanh(rho) + rho * math.log(s0 * math.sqrt(1 - rho * rho) / rho)

    low, high = s0 * 1e-6, 1 - 1e-12
    require(phi(low) > 0 > phi(high), "Phi changes sign on (0, 1)")
    for _ in range(200):
        middle = (low + high) / 2
        if phi(middle) > 0:
            low = middle
        else:
            high = middle
    return (low + high) / 2


def letters(n: int, support: tuple[int, ...]) -> list[tuple[int, int]]:
    """The signed-permutation letters L_p^T L_q of A: p = q, and both orders of each pair with a nonzero defect."""
    table = gram_record.sign_table(n)
    out = [(p, p) for p in support]
    for i, j in itertools.combinations(support, 2):
        if gram_record.defect_vector(table, i, j).any():
            out += [(i, j), (j, i)]
    return out


def micro(value: float) -> int:
    return round(value * 10**6)


def truncation_item(item: tuple[int, tuple[int, ...]]) -> dict[str, Any]:
    """L3: the bracket of lambda, J at each k with its ratio bracket, rho*(s0) / s0 and the normalization N_J."""
    n, support = item
    m = len(support)
    dim = 1 << n
    poly = gram_record.gram(n, gram_record.units(support)).charpoly()
    floor = largest_root_floor(radical(poly), m - 1, m * m)
    sums = gram_record.power_sums(poly, max(TRUNCATION_DEGREES))
    count = len(letters(n, support))
    s0 = (floor + Fraction(1, 2)) / (GRID * m * m)
    rho = rho_star(float(s0))
    log_letters = math.log(count) - math.log((floor + 0.5) / GRID)
    degrees = {}
    for k in TRUNCATION_DEGREES:
        coefficients = chebyshev(k)
        degree = truncation(sums, coefficients[: k + 1], m * m, dim)
        norm = sum(abs(coefficients[j]) * count**j * m ** (2 * (degree - j)) for j in range(degree + 1))
        log_norm = math.log(norm) - 2 * degree * math.log(m)
        degrees[str(k)] = {
            "degree": degree,
            "ratio_bracket_micro": [
                int(Fraction(degree * m * m * GRID * 10**6, k * (floor + 1)) // 1),
                -int(-Fraction(degree * m * m * GRID * 10**6, k * floor) // 1),
            ],
            "log_norm_micro": micro(log_norm),
            "norm_ratio_micro": micro(degree * log_letters / log_norm),
            "x_micro": micro(k * float(s0)),
        }
    return {
        "n": n,
        "support": list(support),
        "m": m,
        "letters": count,
        "exact_floor": floor,
        "rho_ratio_micro": micro(rho / float(s0)),
        "degrees": degrees,
    }


def letter_map(n: int, p: int, q: int) -> tuple[np.ndarray, np.ndarray]:
    """l = L_p^T L_q as l e_u = sign[u] e_target[u], target = p xor q xor u."""
    table = gram_record.sign_table(n).astype(np.int64)
    u = np.arange(1 << n)
    v = q ^ u
    w = p ^ v
    return w, table[q, u] * table[p, w]


def block_item(item: tuple[int, tuple[tuple[int, int], ...], int, int]) -> tuple[list[int], int]:
    """Power sums to jmax of the integer block M_1 T_d on the sector v = u xor d, and its fixed-space dimension."""
    n, word_letters, d, jmax = item
    dim = 1 << n
    u = np.arange(dim)
    block = np.zeros((dim, dim), dtype=np.int64)
    for p, q in word_letters:
        w, s = letter_map(n, p, q)
        np.add.at(block, (w, u), s * s[u ^ d])
    matrix = fmpz_mat(block.tolist())
    sums = gram_record.power_sums(matrix.charpoly(), jmax)
    shifted = matrix - len(word_letters) * fmpz_mat([[int(r == c) for c in range(dim)] for r in range(dim)])
    return sums, dim - int(shifted.rank())


def difference_rank(support: tuple[int, ...]) -> int:
    """The GF(2) rank of the differences p xor p_0 over the support."""
    basis: list[int] = []
    for value in (p ^ support[0] for p in support[1:]):
        for b in basis:
            value = min(value, value ^ b)
        if value:
            basis.append(value)
    return len(basis)


def moment_prep(item: tuple[int, tuple[int, ...]]) -> dict[str, Any]:
    n, support = item
    m = len(support)
    poly = gram_record.gram(n, gram_record.units(support)).charpoly()
    sums = gram_record.power_sums(poly, max(MOMENT_DEGREES))
    return {
        "n": n,
        "support": list(support),
        "m": m,
        "letters": [list(pair) for pair in letters(n, support)],
        "difference_rank": difference_rank(support),
        "degrees": {str(k): truncation(sums, chebyshev(k), m * m, 1 << n) for k in MOMENT_DEGREES},
    }


def moment_combine(prep: dict[str, Any], blocks: list[tuple[list[int], int]]) -> dict[str, Any]:
    """E[X^2] / N_J^2 = sum_j pi_j q_j, q_j = sum_d tr (M_1 T_d)^j / (M_1^j 4^n), exact."""
    n, m = prep["n"], prep["m"]
    count = len(prep["letters"])
    fixed = sum(dim for _, dim in blocks)
    scale = 4**n
    out: dict[str, Any] = {"fixed_dimension": fixed, "degrees": {}}
    for k_text, degree in prep["degrees"].items():
        coefficients = chebyshev(int(k_text))
        weights = [abs(coefficients[j]) * m ** (2 * (degree - j)) for j in range(degree + 1)]
        total = sum(w * count**j for j, w in enumerate(weights))
        moment = sum(
            Fraction(weights[j] * sum(sums[j] for sums, _ in blocks), total * scale) for j in range(degree + 1)
        )
        ratio = moment / Fraction(fixed, scale)
        out["degrees"][k_text] = {
            "degree": degree,
            "floor_ratio_nano": int(ratio * NANO // 1),
            "ceiling_ratio_nano": -int(-ratio * NANO // 1),
            "above_floor": ratio >= 1,
        }
    return out


def run_item(item: tuple[str, Any]) -> Any:
    kind, payload = item
    return {"lambda": lambda_item, "gap": gap_item, "truncation": truncation_item, "moment": moment_prep}[kind](payload)


def interleaved(items: list[Any], stride: int) -> list[int]:
    """An order that deals consecutive items into stride piles, so a pool chunk mixes cheap and costly items."""
    return [i for start in range(stride) for i in range(start, len(items), stride)]


def fit(levels: tuple[int, ...], means: dict[int, float], basis: Any) -> tuple[float, float]:
    rows = np.array([[1.0, basis(n)] for n in levels])
    values = np.array([means[n] for n in levels])
    coefficients = np.linalg.lstsq(rows, values, rcond=None)[0]
    return float(coefficients[0]), float(coefficients[1])


def lambda_summary(entries: list[dict[str, Any]]) -> dict[str, Any]:
    """Level means at the bracket midpoints, L1a and L1b, and the decision rule L1c."""
    by_level: dict[int, list[Fraction]] = {}
    lower: dict[int, list[Fraction]] = {}
    upper: dict[int, list[Fraction]] = {}
    for e in entries:
        n, m = e["n"], 2 * e["n"]
        low = e["exact_floor"] if "exact_floor" in e else e["rayleigh_floor"]
        high = e["exact_floor"] + 1 if "exact_floor" in e else e["lanczos_ceiling"]
        by_level.setdefault(n, []).append(Fraction(low + high, 2 * GRID * m))
        lower.setdefault(n, []).append(Fraction(low, GRID * m))
        upper.setdefault(n, []).append(Fraction(high, GRID * m))
    means = {n: float(sum(v) / len(v)) for n, v in by_level.items()}
    errors = {n: statistics.stdev(float(x) for x in v) / math.sqrt(len(v)) for n, v in by_level.items()}
    saturating = fit(FIT_LEVELS, means, lambda n: -1.0 / n)
    logarithmic = fit(FIT_LEVELS, means, math.log)

    def predicted_saturating(n: int) -> float:
        return saturating[0] - saturating[1] / n

    def predicted_logarithmic(n: int) -> float:
        return logarithmic[0] + logarithmic[1] * math.log(n)

    sum_saturating = sum(((means[n] - predicted_saturating(n)) / errors[n]) ** 2 for n in HOLDOUT_LEVELS)
    sum_logarithmic = sum(((means[n] - predicted_logarithmic(n)) / errors[n]) ** 2 for n in HOLDOUT_LEVELS)
    below = sum(predicted_saturating(n) < means[n] for n in HOLDOUT_LEVELS)
    if sum_saturating > 4 * sum_logarithmic and below >= 4:
        branch = "saturation rejected"
    elif sum_logarithmic > 4 * sum_saturating:
        branch = "saturation supported"
    else:
        branch = "undecided"
    top_low = [x for n in (18, 19, 20) for x in lower[n]]
    mid_high = [x for n in (8, 9) for x in upper[n]]
    return {
        "mean_micro": {str(n): micro(v) for n, v in sorted(means.items())},
        "standard_error_micro": {str(n): micro(v) for n, v in sorted(errors.items())},
        "saturating_fit_micro": [micro(c) for c in saturating],
        "logarithmic_fit_micro": [micro(c) for c in logarithmic],
        "holdout_predictions_micro": {
            str(n): [micro(predicted_saturating(n)), micro(predicted_logarithmic(n))] for n in HOLDOUT_LEVELS
        },
        "holdout_sum_saturating_milli": round(sum_saturating * 1000),
        "holdout_sum_logarithmic_milli": round(sum_logarithmic * 1000),
        "saturating_below": below,
        "branch": branch,
        "calibration_supports": sum("exact_floor" in e for e in entries),
        "calibration_exact": sum(
            (e["rayleigh_floor"], e["lanczos_ceiling"]) == (e["exact_floor"], e["exact_floor"] + 1)
            for e in entries
            if "exact_floor" in e
        ),
        "lower_mean_18_20_micro": micro(float(sum(top_low) / len(top_low))),
        "upper_mean_8_9_micro": micro(float(sum(mid_high) / len(mid_high))),
    }


def gap_summary(entries: list[dict[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for n in GAP_LEVELS:
        level = [e for e in entries if e["n"] == n]
        for key, field in (("all", "r_nano"), ("without_integers", "r_without_integers_nano")):
            values = [e[field] for e in level if e[field] is not None]
            out.setdefault(key, {})[str(n)] = {
                "mean_nano": round(Fraction(sum(values), len(values))),
                "standard_error_nano": round(statistics.stdev(values) / math.sqrt(len(values))),
                "supports": len(values),
                "skipped_fewer_than_three_levels": len(level) - len(values),
            }
        out.setdefault("not_squarefree", {})[str(n)] = sum(not e["squarefree"] for e in level)
    out["integer_levels"] = {
        "supports_with_m": sum(2 * e["n"] in e["integer_levels"] for e in entries),
        "supports_with_zero": sum(0 in e["integer_levels"] for e in entries),
        "supports_with_another": sum(any(a not in (0, 2 * e["n"]) for a in e["integer_levels"]) for e in entries),
        "other_occurrences": sum(a not in (0, 2 * e["n"]) for e in entries for a in e["integer_levels"]),
    }
    return out


def surmises() -> dict[str, int]:
    """Closed forms of Table I of Atas et al.: Poisson 2 ln 2 - 1 and the 3 x 3 surmises, in nano-units."""
    root3 = math.sqrt(3)
    return {
        "poisson": round((2 * math.log(2) - 1) * NANO),
        "goe": round((4 - 2 * root3) * NANO),
        "gue": round((2 * root3 / math.pi - 0.5) * NANO),
        "gse": round((32 * root3 / (15 * math.pi) - 0.5) * NANO),
    }


def sources() -> dict[str, str]:
    return {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() for path in SOURCES}


def fixed_by_block(dims: list[int]) -> dict[str, int]:
    """The fixed-space dimension in the block d = 0, in the block of the top unit d = 2^(n-1), and in all others."""
    top = len(dims) // 2
    return {"0": dims[0], str(top): dims[top], "other": sum(dims) - dims[0] - dims[top]}


def mixing_letters(n: int, word_letters: list[list[int]] | list[tuple[int, int]]) -> int:
    """Letters L_p^T L_q with exactly one of p, q in {0, 2^(n-1)}; L_(2^(n-1)) commutes with each of the others."""
    pair = {0, 1 << (n - 1)}
    return sum((p in pair) != (q in pair) for p, q in word_letters)


def lambda_estimate(c: dict[str, Any]) -> float:
    return (c["exact_floor"] + 0.5) / GRID


def truncation_summary(trunc: list[dict[str, Any]]) -> dict[str, Any]:
    """The ranges the README states for L3, over the 24 supports."""
    top = str(max(TRUNCATION_DEGREES))
    norm = {k: [c["degrees"][k]["norm_ratio_micro"] for c in trunc] for k in map(str, TRUNCATION_DEGREES)}
    gaps = [c["degrees"][top]["ratio_bracket_micro"][0] - c["rho_ratio_micro"] for c in trunc]
    log_factor = {
        k: [
            (
                c["degrees"][k]["log_norm_micro"] / 10**6
                - c["degrees"][k]["degree"] * math.log(c["letters"] / lambda_estimate(c)),
                c["degrees"][k]["degree"],
            )
            for c in trunc
        ]
        for k in map(str, TRUNCATION_DEGREES)
    }
    return {
        "largest_abs_log_factor_micro": micro(max(abs(f) for v in log_factor.values() for f, _ in v)),
        "largest_abs_log_factor_over_degree_micro": {
            k: micro(max(abs(f) / degree for f, degree in v)) for k, v in log_factor.items()
        },
        "norm_ratio_range_micro": {k: [min(v), max(v)] for k, v in norm.items()},
        "ratio_range_micro": [
            min(c["degrees"][top]["ratio_bracket_micro"][0] for c in trunc),
            max(c["degrees"][top]["ratio_bracket_micro"][1] for c in trunc),
        ],
        "ratio_minus_rho_range_micro": [min(gaps), max(gaps)],
        "rho_ratio_range_micro": [min(c["rho_ratio_micro"] for c in trunc), max(c["rho_ratio_micro"] for c in trunc)],
        "least_log_norm_over_x_micro": micro(
            min(e["log_norm_micro"] / e["x_micro"] for c in trunc for e in c["degrees"].values())
        ),
        "letters_over_lambda_m_range_micro": [
            micro(min(c["letters"] / (lambda_estimate(c) * c["m"]) for c in trunc)),
            micro(max(c["letters"] / (lambda_estimate(c) * c["m"]) for c in trunc)),
        ],
        "largest_degree": max(c["degrees"][top]["degree"] for c in trunc),
    }


def build_result() -> dict[str, Any]:
    drawn = drawn_items()
    tagged = (
        [("lambda", x) for x in drawn["lambda"]]
        + [("truncation", x) for x in drawn["truncation"]]
        + [("moment", x) for x in drawn["moment"]]
        + [("gap", x) for x in drawn["gap"]]
    )
    order = interleaved(tagged, 24)
    mapped = parallel.ordered_map(run_item, [tagged[i] for i in order], 1)
    results: list[Any] = [None] * len(tagged)
    for i, value in zip(order, mapped, strict=True):
        results[i] = value
    split = [len(drawn["lambda"]), len(drawn["truncation"]), len(drawn["moment"])]
    lam = results[: split[0]]
    trunc = results[split[0] : split[0] + split[1]]
    preps = results[split[0] + split[1] : sum(split)]
    gaps = results[sum(split) :]
    jobs = [
        (MOMENT_LEVEL, tuple(tuple(pair) for pair in prep["letters"]), d, max(prep["degrees"].values()))
        for prep in preps
        for d in range(1 << MOMENT_LEVEL)
    ]
    blocks = parallel.ordered_map(block_item, jobs, 1)
    per = 1 << MOMENT_LEVEL
    moments = []
    for i, prep in enumerate(preps):
        combined = moment_combine(prep, blocks[i * per : (i + 1) * per])
        moments.append(
            {
                "support": prep["support"],
                "m": prep["m"],
                "letters": len(prep["letters"]),
                "difference_rank": prep["difference_rank"],
                "fixed_by_block": fixed_by_block([dim for _, dim in blocks[i * per : (i + 1) * per]]),
                "letters_mixing_identity_and_top": mixing_letters(MOMENT_LEVEL, prep["letters"]),
                **combined,
            }
        )
    return {
        "schema": "cd-gram-moment-levels-v1",
        "sources": sources(),
        "draws": {
            "records": list(DRAWS),
            "values_read": drawn["values_read"],
            "repeats_skipped": drawn["repeats_skipped"],
            "bytes_dropped": drawn["bytes_dropped"],
        },
        "grid": GRID,
        "lambda": {"supports": lam, "summary": lambda_summary(lam)},
        "gap": {"supports": gaps, "summary": gap_summary(gaps), "reference": REFERENCE, "surmise_nano": surmises()},
        "truncation": trunc,
        "truncation_summary": truncation_summary(trunc),
        "moment": moments,
    }


def verdicts(result: dict[str, Any]) -> dict[str, bool]:
    lam = result["lambda"]
    s = lam["summary"]
    mean = {int(n): v for n, v in s["mean_micro"].items()}
    # A float value inside the exact bracket [F, F + 1] / GRID rounds, after the outward offset, to a lower end F or
    # F - 1 and an upper end F + 1 or F + 2; F + 2 is reached when lambda sits on the grid (the self-test witness).
    calibration = all(
        e["rayleigh_floor"] in (e["exact_floor"] - 1, e["exact_floor"])
        and e["lanczos_ceiling"] in (e["exact_floor"] + 1, e["exact_floor"] + 2)
        for e in lam["supports"]
        if "exact_floor" in e
    )
    gap = result["gap"]["summary"]
    allr = {int(n): v["mean_nano"] / NANO for n, v in gap["all"].items()}
    rest = [v["mean_nano"] / NANO for v in gap["without_integers"].values()]
    trunc = result["truncation"]

    l3a = all(
        (c["rho_ratio_micro"] - 70_000) <= c["degrees"]["3584"]["ratio_bracket_micro"][0]
        and c["degrees"]["3584"]["ratio_bracket_micro"][1]
        <= c["rho_ratio_micro"] + 2 * 10**6 * 10**6 // c["degrees"]["3584"]["x_micro"]
        for c in trunc
    )
    return {
        "L1": calibration
        and mean[14] - mean[8] >= 500_000
        and mean[20] - mean[14] >= 300_000
        and s["lower_mean_18_20_micro"] - s["upper_mean_8_9_micro"] > 1_000_000
        and s["branch"] == "saturation rejected",
        "L2": all(e["fourth_power"] for e in result["gap"]["supports"])
        and all(0.565 <= allr[n] <= 0.595 for n in (7, 8))
        and allr[8] - 0.5307 >= 0.03
        and 0.5996 - allr[8] >= 0.008
        and allr[7] - allr[5] >= 0.04
        and abs(allr[8] - allr[7]) <= 0.012
        and all(0.575 <= v <= 0.600 for v in rest)
        and max(rest) - min(rest) <= 0.015,
        "L3": l3a
        and all(c["degrees"]["3584"]["ratio_bracket_micro"][1] <= math.e * 10**6 for c in trunc)
        and all(
            low * 10**6 <= c["degrees"][k]["norm_ratio_micro"] <= high * 10**6
            for c in trunc
            for k, (low, high) in NORM_BANDS.items()
        )
        and all(
            e["log_norm_micro"] >= -int(-Fraction(int(k) * (c["exact_floor"] + 1) * 10**6, GRID * c["m"] ** 2) // 1)
            for c in trunc
            for k, e in c["degrees"].items()
        ),
        "L4": all(c["fixed_dimension"] == 2 for c in result["moment"])
        and all(
            c["degrees"]["224"]["above_floor"] and c["degrees"]["224"]["ceiling_ratio_nano"] <= 1_150_000_000
            for c in result["moment"]
        )
        and all(c["degrees"]["896"]["ceiling_ratio_nano"] <= NANO + 1000 for c in result["moment"]),
    }


def validate(result: dict[str, Any]) -> None:
    """Structure, the supports against the draws, derived fields and the verdicts.

    Every value derived from stored fields is recomputed here; a value that only the computation decides (a degree, a
    bracket end, ln N_J, a second moment, a fixed dimension) is guarded by --check, which recomputes the record and
    compares bytes.
    """
    require(result["schema"] == "cd-gram-moment-levels-v1", "schema")
    require(result["sources"] == sources(), "source digests")
    drawn = drawn_items()
    draws = result["draws"]
    require(draws["records"] == list(DRAWS), "the draw records")
    require(
        (draws["values_read"], draws["repeats_skipped"], draws["bytes_dropped"])
        == (drawn["values_read"], drawn["repeats_skipped"], drawn["bytes_dropped"]),
        "the cursor counts follow from the draws",
    )
    require(
        [(e["n"], tuple(e["support"])) for e in result["lambda"]["supports"]] == drawn["lambda"], "L1 supports drawn"
    )
    require([(e["n"], tuple(e["support"])) for e in result["truncation"]] == drawn["truncation"], "L3 supports drawn")
    require([(MOMENT_LEVEL, tuple(e["support"])) for e in result["moment"]] == drawn["moment"], "L4 supports drawn")
    require([(e["n"], tuple(e["support"])) for e in result["gap"]["supports"]] == drawn["gap"], "L2 supports drawn")
    for e in result["lambda"]["supports"]:
        require(("exact_floor" in e) == (e["n"] <= EXACT_LAMBDA_TOP), "exact brackets at n <= 9 only")
        require(e["rayleigh_floor"] < e["lanczos_ceiling"], "an ordered float bracket")
    require(result["lambda"]["summary"] == lambda_summary(result["lambda"]["supports"]), "L1 summary follows")
    require(result["gap"]["summary"] == gap_summary(result["gap"]["supports"]), "L2 summary follows")
    require(result["gap"]["surmise_nano"] == surmises(), "the surmises")
    for c in result["truncation"]:
        require(c["m"] in truncation_sizes(c["n"]) and len(set(c["support"])) == c["m"], "L3 sizes")
        require(set(c["degrees"]) == {str(k) for k in TRUNCATION_DEGREES}, "L3 degrees")
        s0 = Fraction(2 * c["exact_floor"] + 1, 2 * GRID * c["m"] ** 2)
        require(c["rho_ratio_micro"] == micro(rho_star(float(s0)) / float(s0)), "rho*(s0) / s0 at the midpoint")
        log_letters = math.log(c["letters"]) - math.log(lambda_estimate(c))
        for k, e in c["degrees"].items():
            require(0 < e["degree"] <= int(k) and e["degree"] % 2 == 0, "J is even and in (0, k]")
            scaled = e["degree"] * c["m"] ** 2 * GRID * 10**6
            low = int(Fraction(scaled, int(k) * (c["exact_floor"] + 1)) // 1)
            high = -int(-Fraction(scaled, int(k) * c["exact_floor"]) // 1)
            require(e["ratio_bracket_micro"] == [low, high], "the ratio bracket follows from J and the floor")
            require(e["x_micro"] == micro(int(k) * float(s0)), "x = k s0")
            recomputed = e["degree"] * log_letters / (e["log_norm_micro"] / 10**6)
            require(abs(e["norm_ratio_micro"] - micro(recomputed)) <= 1, "the normalization ratio follows from ln N_J")
    require(result["truncation_summary"] == truncation_summary(result["truncation"]), "L3 summary follows")
    for e in result["gap"]["supports"]:
        require(2 * e["n"] in e["integer_levels"], "m is a level of every support")
    require([c["m"] for c in result["moment"]] == list(MOMENT_SIZES), "L4 sizes")
    counts = parallel.ordered_map(letter_counts, drawn["truncation"] + drawn["moment"], 1)
    require([c["letters"] for c in result["truncation"] + result["moment"]] == [m1 for m1, _ in counts], "M_1")
    mixing = [mixed for _, mixed in counts[len(drawn["truncation"]) :]]
    require([c["letters_mixing_identity_and_top"] for c in result["moment"]] == mixing, "the mixing letters")
    for c in result["moment"]:
        require(sum(c["fixed_by_block"].values()) == c["fixed_dimension"], "the blocks add up to mu")
        for e in c["degrees"].values():
            require(e["floor_ratio_nano"] <= e["ceiling_ratio_nano"] <= e["floor_ratio_nano"] + 1, "a nano bracket")
            require(e["above_floor"] == (e["floor_ratio_nano"] >= NANO), "above the floor follows from the bracket")
    require(
        all(c["difference_rank"] == difference_rank(tuple(c["support"])) for c in result["moment"]),
        "the difference rank follows from the support",
    )
    require(result["verdicts"] == verdicts(result), "the verdicts follow from the entries")


def serialize(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=1, sort_keys=True, allow_nan=False) + "\n"


def enumerated_q(n: int, word_letters: list[tuple[int, int]], length: int) -> Fraction:
    """E[(tr W / 2^n)^2] over all words of the given length, by enumeration: the control of the block route."""
    dim = 1 << n
    u = np.arange(dim)
    maps = [letter_map(n, p, q) for p, q in word_letters]
    total = 0
    for word in itertools.product(range(len(maps)), repeat=length):
        position, sign = u.copy(), np.ones(dim, dtype=np.int64)
        for index in word:
            w, s = maps[index]
            sign = sign * s[position]
            position = w[position]
        trace = int(sign[position == u].sum())
        total += trace * trace
    return Fraction(total, len(maps) ** length * dim * dim)


def block_q(n: int, word_letters: list[tuple[int, int]], jmax: int) -> tuple[list[Fraction], int]:
    parts = [block_item((n, tuple(word_letters), d, jmax)) for d in range(1 << n)]
    count = len(word_letters)
    return [Fraction(sum(p[0][j] for p in parts), count**j * 4**n) for j in range(jmax + 1)], sum(p[1] for p in parts)


def self_test() -> None:
    """Each detector reads a known input and rejects a changed one."""
    cursor = Cursor([0x1203, 0x0405, 7])
    require(cursor.support(3, 2) == (2, 3), "high byte first, then the pending low byte")
    require(cursor.index(3) == 4 and cursor.index(9) == 7 and cursor.dropped_bytes == 1, "a pending byte is dropped")
    table = np.ones((1, 1), dtype=np.int64)
    for n in range(1, 8):
        table = doubled(table)
        u = np.arange(1 << n)
        require(bool((table == gram_record.sign_table(n)).all()), "the doubling rule gives cd_sign")
        require(all((sign_row(a, u, n) == table[a]).all() for a in range(1 << n)), "the closed-form sign row")
    for n in range(8, LAMBDA_LEVELS[-1] + 1):
        b = np.array([(2654435769 * i) % (1 << n) for i in range(64)])
        for a in ((2654435761 * i) % (1 << n) for i in range(1, 9)):
            direct = [cd_core.cd_sign(1 << n, a, int(v)) for v in b]
            require(sign_row(a, b, n).tolist() == direct, "the closed-form sign row above the full tables")
    require(largest_root_floor(fmpz_poly([6, -5, 1]), 2, 9) == 3 * GRID - 1, "the largest root 3")
    moved = fmpz_poly([-2, 1]) * fmpz_poly([-6145, 2048])
    require(largest_root_floor(moved, 2, 9) == 3 * GRID, "a root half a grid step above 3 moves the floor")
    for chosen in ((1, 6, 11, 12, 13, 40), (0, 32, 7, 9)):
        gram = gram_record.gram(6, gram_record.units(chosen))
        require([int(gram[i, 0]) for i in range(64)] == [len(chosen)] + [0] * 63, "A e_0 = m e_0")
    witness = ((1, 10), 4)
    bracket = lanczos_bracket(witness[1], witness[0])
    require(bracket["rayleigh_floor"] == 4 * GRID - 1 and bracket["lanczos_ceiling"] == 4 * GRID + 1, "lambda = 4")
    require(lambda_item((5, (3, 12, 20, 27)))["exact_floor"] == 2 * 4 * GRID - 1, "the n = 5 witness, lambda = 8")
    require(ratio_mean([0.0, 1.0, 3.0]) == 0.5 and ratio_mean([0.0, 1.0, 2.0, 4.0]) == 0.75, "gap ratios")
    require(ratio_mean([0.0, 1.0]) is None, "two levels define no ratio")
    require(abs(rho_star(1e-7) / 1e-7 - math.e) < 1e-3, "rho*(s0) / s0 tends to e")
    sums = gram_record.power_sums(fmpz_poly([-2, 9, -9, 1]) * fmpz_poly([0, 1]), 40)
    for k in (8, 30):
        reference = gram_record.truncation_degree(sums, k, 9, 4)["degree"]
        require(truncation(sums, chebyshev(k), 9, 4) == reference, "J equals the Gram-moment record's rule")
    support = (14, 19, 20, 23, 25, 26, 29, 30)
    word_letters = letters(5, support)
    q, fixed = block_q(5, word_letters, 2)
    require(q[1] == enumerated_q(5, word_letters, 1) and q[2] == enumerated_q(5, word_letters, 2), "block q_j")
    require(fixed == 4, "the fixed space at this support has dimension 4")
    parts = [block_item((5, tuple(word_letters), d, 1))[1] for d in range(32)]
    require(fixed_by_block(parts) == {"0": 2, "16": 2, "other": 0}, "mu splits between the blocks 0 and 2^(n-1)")
    require(mixing_letters(5, word_letters) == 0 and mixing_letters(5, [(0, 3), (16, 16)]) == 1, "mixing letters")
    flipped = [(p, q2) for p, q2 in word_letters if (p, q2) != word_letters[-1]]
    require(block_q(5, flipped, 2)[0][2] != enumerated_q(5, word_letters, 2), "a dropped letter changes q_2")
    require(surmises()["poisson"] == 386294361, "2 ln 2 - 1")
    require(difference_rank((0, 1, 2, 3)) == 2 and difference_rank((5, 6, 9, 17)) == 3, "difference ranks")
    require(difference_rank((5, 6, 9, 10)) == 2, "a dependent difference lowers the rank")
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
    result["verdicts"] = verdicts(result)
    validate(result)
    text = serialize(result)
    if arguments.out is not None:
        arguments.out.write_text(text, encoding="utf-8")
        return
    require(arguments.check.read_text(encoding="utf-8") == text, "the recomputed record differs from the file")
    print("record reproduced")


if __name__ == "__main__":
    main()
