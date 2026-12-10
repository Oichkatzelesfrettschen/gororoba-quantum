"""Exact zero-divisor, kernel-nuller and throughput limits of Cayley-Dickson combiners.

A combiner is the matrix M = L_a of left multiplication by an operand a of A_n (dimension 16 or 32), read as a passive
network with one input per column and one output per row, a Gaussian-integer operand giving M = Re + i Im. The on-axis
star is the all-ones input. A dark row r has sum_k M_rk = 0. Near the star a dark intensity is a quadratic form in
the input phases with matrix Re(conj(m_r) m_r^T); a kernel is a combination of dark intensities that cancels every such
term, and a live kernel is one whose response sum_r w_r conj(m_rk) m_rl has a nonzero imaginary (odd) part. The live
count is the rank of the kernels' responses. Throughput is the planet-light share reaching dark rows for
phase-incoherent inputs, (sum over dark rows of ||m_r||^2) / (N sigma_max(M)^2), with sigma_max^2 the largest
eigenvalue of M^H M, read exactly from the characteristic polynomial.

The record holds: the sedenion zero-divisor criterion against exact nullities; the octonion identity L^T L = |a|^2 I;
the dark, kernel and live counts of named combiners; the exhaustive four-term A_5 search over XOR-closed index sets and
two retained general samples (a fixed Mersenne Twister seed and a retained ANU QRNG draw); the
live-kernel count of a fixed integer generic combiner against (N-1)(N-2)/2; and exact
throughput. Arithmetic is Python int, Fraction and python-flint integer matrices; products come from
cd_core.left_mult_matrix_exact. Independent operands map through parallel.ordered_map.

Usage: "$PYTHON" scripts/cd_astro_nulling.py (--out PATH | --check PATH | --self-test | --draw-sample PATH)
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import itertools
import json
import random
import sys
import tempfile
from collections import Counter
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np
import sympy as sp
from flint import fmpz_mat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import cd_core  # noqa: E402
import parallel  # noqa: E402

SCHEMA = "cd-astro-nulling-v1"
HERE = ROOT / "docs/evidence/cd-astro-nulling"
SAMPLE = HERE / "general_sample.json"
QRNG_SAMPLE = HERE / "general_sample_qrng.json"
QRNG_DRAW = "docs/evidence/anu_qrng/draw-2026-12-10T023335Z.json"
SOURCES = ("gororoba_quantum/cd_core.py", "gororoba_quantum/parallel.py", "scripts/cd_astro_nulling.py")
PHASE_NAMES = ("1", "-1", "i", "-i")
PHASE = {"1": (1, 0), "-1": (-1, 0), "i": (0, 1), "-i": (0, -1)}
PHASE_PATTERNS = tuple(itertools.product(PHASE_NAMES, repeat=3))
LIVE_PATTERNS = (
    ("i", "i", "1"),
    ("-i", "-i", "1"),
    ("i", "1", "i"),
    ("-i", "1", "-i"),
    ("1", "-1", "i"),
    ("1", "1", "1"),
)
# Gaussian-integer unit phases of the response samples that test the odd symmetry of a kernel exactly.
SAMPLE_PHASES = ((1, 0), (0, 1), (-1, 0), (0, -1))
SAMPLE_COUNT = 40
BRACEWELL_INPUTS = 8
TEXTBOOK_RAW = ((1, 1, -1, -1), (1, -1, 1, -1), (1, -1, -1, 1))
GENERIC_INPUTS = (4, 5, 6, 8, 12, 32)
Terms = tuple[tuple[int, int, int], ...]
Rows = list[list[int]]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def canonical(record: dict[str, Any]) -> str:
    return json.dumps(record, indent=2, sort_keys=True) + "\n"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ---- products from cd_core -------------------------------------------------------------------------------------


@functools.cache
def basis_action(dim: int) -> tuple[tuple[tuple[int, int], ...], ...]:
    """Per basis index i and column j, the (row, sign) of cd_core's left action of e_i on e_j."""
    actions = []
    for index in range(dim):
        unit = [0] * dim
        unit[index] = 1
        matrix = cd_core.left_mult_matrix_exact(dim, unit)
        columns = []
        for column in range(dim):
            hits = [(row, int(matrix[row][column])) for row in range(dim) if matrix[row][column] != 0]
            require(len(hits) == 1 and abs(hits[0][1]) == 1, f"left action of e_{index} is not a signed permutation")
            columns.append(hits[0])
        actions.append(tuple(columns))
    return tuple(actions)


def left_parts(dim: int, terms: Terms, flip: tuple[int, int] | None = None) -> tuple[Rows, Rows]:
    """Re and Im of L_a for a = sum of (index, re, im) terms; flip negates one entry (a mutation control)."""
    action = basis_action(dim)
    real = [[0] * dim for _ in range(dim)]
    imag = [[0] * dim for _ in range(dim)]
    for index, c_re, c_im in terms:
        for column, (row, sign) in enumerate(action[index]):
            if flip == (index, column):
                sign = -sign
            real[row][column] += c_re * sign
            imag[row][column] += c_im * sign
    return real, imag


def real_terms(vector: list[int]) -> Terms:
    return tuple((index, value, 0) for index, value in enumerate(vector) if value != 0)


def nullity(vector: list[int]) -> int:
    """Nullity of left multiplication by an integer vector of A_n, n = bit length of len(vector) - 1."""
    dim = len(vector)
    real, _ = left_parts(dim, real_terms(vector))
    return dim - int(fmpz_mat(real).rank())


# ---- sedenion zero-divisor criterion ---------------------------------------------------------------------------


def zero_divisor_criterion(vector: list[int], orthogonality: bool = True) -> bool:
    """a = (p, q): Re p = Re q = 0, |p|^2 = |q|^2 and <p, q> = 0, for a nonzero a of A_4."""
    half = len(vector) // 2
    p, q = vector[:half], vector[half:]
    return (
        any(vector)
        and p[0] == 0
        and q[0] == 0
        and sum(x * x for x in p) == sum(x * x for x in q)
        and (not orthogonality or sum(x * y for x, y in zip(p, q, strict=True)) == 0)
    )


def two_term_row(item: tuple[int, int, int]) -> tuple[int, bool]:
    first, second, sign = item
    vector = [0] * 16
    vector[first], vector[second] = 1, sign
    return nullity(vector), zero_divisor_criterion(vector)


def two_term_row_no_orthogonality(item: tuple[int, int, int]) -> tuple[int, bool]:
    first, second, sign = item
    vector = [0] * 16
    vector[first], vector[second] = 1, sign
    return nullity(vector), zero_divisor_criterion(vector, orthogonality=False)


def a5_pair_nullity(item: tuple[int, int]) -> int:
    vector = [0] * 32
    vector[item[0]] = vector[item[1]] = 1
    return nullity(vector)


def integer_points(count: int = 200) -> list[tuple[tuple[int, ...], tuple[int, ...]]]:
    """Pairs of pure integer 7-vectors in -2..2 with equal norm and zero inner product, spread over the whole cube.

    Candidates sit at evenly spaced positions of the lexicographic list of nonzero vectors; each takes the first
    orthogonal equal-norm partner of its norm class in a cyclic scan from a position the candidate fixes.
    """
    vectors = [v for v in itertools.product(range(-2, 3), repeat=7) if any(v)]
    by_norm: dict[int, list[tuple[int, ...]]] = {}
    for vector in vectors:
        by_norm.setdefault(sum(t * t for t in vector), []).append(vector)
    points: list[tuple[tuple[int, ...], tuple[int, ...]]] = []
    for position in range(0, len(vectors), len(vectors) // (4 * count)):
        vector = vectors[position]
        group = by_norm[sum(t * t for t in vector)]
        start = position * 7919 % len(group)
        for offset in range(len(group)):
            partner = group[(start + offset) % len(group)]
            if partner != vector and sum(x * y for x, y in zip(vector, partner, strict=True)) == 0:
                points.append((vector, partner))
                break
    require(len(points) >= count, "too few orthogonal equal-norm pairs")
    return [points[(k * len(points)) // count] for k in range(count)]


POINT_VARIANTS = ("all_four", "re_p_shifted", "re_q_shifted", "q_scaled", "q_equal_p", "q_plus_p")


def point_row(item: tuple[tuple[int, ...], tuple[int, ...]]) -> dict[str, tuple[int, bool]]:
    p = [0, *item[0]]
    q = [0, *item[1]]
    variants = {
        "all_four": p + q,
        "re_p_shifted": [1, *item[0]] + q,
        "re_q_shifted": p + [1, *item[1]],
        "q_scaled": p + [2 * t for t in q],
        "q_equal_p": p + p,
        "q_plus_p": p + [x + y for x, y in zip(q, p, strict=True)],
    }
    return {name: (nullity(vector), zero_divisor_criterion(vector)) for name, vector in variants.items()}


def positive_vector(index: int) -> list[int]:
    """A strictly positive 16-vector whose first three entries are the base-9 digits of index plus one."""
    head = [index % 9 + 1, index // 9 % 9 + 1, index // 81 + 1]
    return head + [1 + (17 * column + 5 * column * column + index) % 9 for column in range(3, 16)]


def positive_row(index: int) -> int:
    return nullity(positive_vector(index))


def factored_polynomial(matrix: fmpz_mat) -> dict[str, int]:
    """Characteristic polynomial of an integer matrix as its integer roots with multiplicities."""
    _, factors = matrix.charpoly().factor()
    roots: dict[str, int] = {}
    for factor, exponent in factors:
        coefficients = [int(c) for c in factor.coeffs()]
        require(len(coefficients) == 2 and coefficients[1] == 1, "an irreducible factor is not linear and monic")
        roots[str(-coefficients[0])] = int(exponent)
    return roots


def root_form(roots: dict[str, int]) -> str:
    parts = []
    for root in sorted(roots, key=int):
        value, power = int(root), roots[root]
        base = "x" if value == 0 else f"(x - {value})" if value > 0 else f"(x + {-value})"
        parts.append(base if power == 1 else f"{base}^{power}")
    return " ".join(parts)


def sedenion_section() -> dict[str, Any]:
    elements = [(i, j, s) for i in range(1, 16) for j in range(i + 1, 16) for s in (1, -1)]
    rows = parallel.ordered_map(two_term_row, elements)
    two_term = {
        "elements": len(elements),
        "nullity_histogram": dict(sorted(Counter(str(n) for n, _ in rows).items())),
        "nullity4_elements": sum(1 for n, _ in rows if n == 4),
        "criterion_disagreements": sum(1 for n, c in rows if (n == 4) != c),
    }
    points = integer_points()
    point_rows = parallel.ordered_map(point_row, points, min_items=1)
    variants = {
        name: {
            "nullity_histogram": dict(sorted(Counter(str(row[name][0]) for row in point_rows).items())),
            "criterion_true": sum(1 for row in point_rows if row[name][1]),
        }
        for name in POINT_VARIANTS
    }
    require(len({tuple(positive_vector(k)) for k in range(300)}) == 300, "positive vectors repeat")
    positive = parallel.ordered_map(positive_row, list(range(300)), min_items=1)
    unit_pair = [0] * 16
    unit_pair[1] = unit_pair[10] = 1
    real, _ = left_parts(16, real_terms(unit_pair))
    gram = fmpz_mat(real).transpose() * fmpz_mat(real)
    roots = factored_polynomial(gram)
    a5 = parallel.ordered_map(a5_pair_nullity, [(i, j) for i in range(1, 32) for j in range(i + 1, 32)])
    return {
        "two_term": two_term,
        "integer_points": {
            "count": len(points),
            "first_coordinate_histogram": histogram([p[0][0] for p in points]),
            "variants": variants,
        },
        "positive_vectors": {
            "count": 300,
            "nullity_histogram": dict(sorted(Counter(str(n) for n in positive).items())),
        },
        "gram_characteristic_polynomial": {
            "operand": "e1 + e10",
            "polynomial": root_form(roots),
            "root_multiplicities": dict(sorted(roots.items(), key=lambda item: int(item[0]))),
        },
        "a5_two_term_control": {
            "pairs": len(a5),
            "nullity_histogram": dict(sorted(Counter(str(n) for n in a5).items(), key=lambda item: int(item[0]))),
        },
    }


# ---- octonion identity -----------------------------------------------------------------------------------------


def octonion_residual(sign: Any = cd_core.cd_sign) -> tuple[int, str]:
    """Nonzero entries of L^T L - (a.a) I over Z[a0..a7] for the left action built from sign(8, r^c, c)."""
    a = sp.symbols("a0:8")
    left = sp.Matrix(8, 8, lambda row, column: a[row ^ column] * sign(8, row ^ column, column))
    residual = (left.T * left - sum(t * t for t in a) * sp.eye(8)).applyfunc(sp.expand)
    return sum(1 for entry in residual if entry != 0), str(sp.expand(sum(t * t for t in a)))


OCTONION_POINTS = tuple(tuple((7 * k + 3 * j * j + k * j) % 11 - 5 for j in range(8)) for k in range(12))


def octonion_point(point: tuple[int, ...]) -> tuple[bool, bool]:
    """At one point: the symbolic left action equals cd_core, and the norm multiplies against the first four."""
    a = sp.symbols("a0:8")
    left = sp.Matrix(8, 8, lambda row, column: a[row ^ column] * cd_core.cd_sign(8, row ^ column, column))
    vector = list(point)
    tie = left.subs(dict(zip(a, vector, strict=True))) == sp.Matrix(
        [[int(v) for v in row] for row in cd_core.left_mult_matrix_exact(8, vector)]
    )
    multiplicative = all(
        sum(t * t for t in cd_core.cd_multiply_exact(8, vector, list(other)))
        == sum(t * t for t in vector) * sum(t * t for t in other)
        for other in OCTONION_POINTS[:4]
    )
    return tie, multiplicative


def octonion_section() -> dict[str, Any]:
    nonzero, norm = octonion_residual()
    points = list(OCTONION_POINTS)
    checks = parallel.ordered_map(octonion_point, points, min_items=1)
    ties = all(tie for tie, _ in checks)
    multiplicative = all(product for _, product in checks)
    return {
        "nonzero_residual_entries": nonzero,
        "norm_form": norm,
        "symbolic_matrix_equals_cd_core_at_points": ties,
        "norm_multiplicative_at_points": multiplicative,
        "points": len(points),
    }


# ---- kernel counts ---------------------------------------------------------------------------------------------


def analyze(real: Rows, imag: Rows, samples: bool = False) -> dict[str, Any]:
    """Dark, kernel and live counts of the combiner M = real + i imag against the all-ones star."""
    inputs = len(real[0])
    dark = [r for r in range(len(real)) if sum(real[r]) == 0 and sum(imag[r]) == 0 and (any(real[r]) or any(imag[r]))]
    out: dict[str, Any] = {"dark": len(dark), "kernels": 0, "live": 0, "even_part_zero": True}
    if len(dark) < 2:
        return out
    a = np.array([real[r] for r in dark], dtype=np.int64)
    b = np.array([imag[r] for r in dark], dtype=np.int64)
    even = (a[:, :, None] * a[:, None, :] + b[:, :, None] * b[:, None, :]).reshape(len(dark), -1)
    odd = (a[:, :, None] * b[:, None, :] - b[:, :, None] * a[:, None, :]).reshape(len(dark), -1)
    basis, kernels = fmpz_mat(even.T.tolist()).nullspace()
    out["kernels"] = int(kernels)
    if kernels == 0:
        return out
    weights = [[int(basis[i, j]) for i in range(len(dark))] for j in range(kernels)]
    combos = fmpz_mat(weights)
    out["even_part_zero"] = bool((combos * fmpz_mat(even.tolist())).rank() == 0)
    out["live"] = int((combos * fmpz_mat(odd.tolist())).rank())
    if samples:
        rows = [(real[r], imag[r]) for r in dark]
        verdicts = []
        nonzero = False
        for sample in range(SAMPLE_COUNT):
            phases = [SAMPLE_PHASES[hashlib.sha256(f"{sample},{k}".encode()).digest()[0] % 4] for k in range(inputs)]
            conjugate = [(x, -y) for x, y in phases]
            for w in weights:
                forward = response(rows, w, phases)
                verdicts.append(forward + response(rows, w, conjugate) == 0)
                nonzero = nonzero or forward != 0
        out["response_odd_at_samples"] = all(verdicts)
        out["response_nonzero_at_samples"] = nonzero
    return out


def response(rows: list[tuple[list[int], list[int]]], weights: list[int], phases: list[tuple[int, int]]) -> int:
    """sum_r w_r |sum_k m_rk E_k|^2 for unit Gaussian phases E_k."""
    total = 0
    for (a, b), w in zip(rows, weights, strict=True):
        re = sum(ak * x - bk * y for ak, bk, (x, y) in zip(a, b, phases, strict=True))
        im = sum(ak * y + bk * x for ak, bk, (x, y) in zip(a, b, phases, strict=True))
        total += w * (re * re + im * im)
    return total


EIGENVALUE_RESOLUTION = Fraction(1, 10**12)


def decimal_bound(value: Fraction, upward: bool) -> str:
    """value rounded outward to nine decimal digits."""
    scaled = value * 10**9
    whole = -((-scaled.numerator) // scaled.denominator) if upward else scaled.numerator // scaled.denominator
    return f"{whole // 10**9}.{whole % 10**9:09d}"


def bounds_text(lower: Fraction, upper: Fraction) -> str:
    """An exact rational as itself, an irrational as its certified enclosure in decimals."""
    if lower == upper:
        return str(lower)
    return f"[{decimal_bound(lower, False)}, {decimal_bound(upper, True)}]"


Bounds = tuple[Fraction, Fraction]


def embedded_bounds(gram_re: list[list[int]], gram_im: list[list[int]]) -> Bounds:
    """Certified enclosure of the largest eigenvalue of the Hermitian matrix gram_re + i gram_im, a point when rational.

    The eigenvalues are the roots of the characteristic polynomial of the real symmetric embedding. A linear factor
    gives a rational root; an irreducible factor of higher degree has its largest root isolated by sympy's real-root
    intervals refined to EIGENVALUE_RESOLUTION.
    """
    size = len(gram_re)
    embedded = [[*gram_re[r], *(-v for v in gram_im[r])] for r in range(size)] + [
        [*gram_im[r], *gram_re[r]] for r in range(size)
    ]
    _, factors = fmpz_mat(embedded).charpoly().factor()
    best: Bounds | None = None
    x = sp.Symbol("x")
    for factor, _ in factors:
        coefficients = [int(c) for c in factor.coeffs()]
        if len(coefficients) == 2:
            root = Fraction(-coefficients[0], coefficients[1])
            candidate = (root, root)
        else:
            polynomial = sp.Poly(coefficients[::-1], x)
            intervals = polynomial.intervals(
                eps=sp.Rational(EIGENVALUE_RESOLUTION.numerator, EIGENVALUE_RESOLUTION.denominator)
            )
            (lower, upper), _multiplicity = max(intervals, key=lambda entry: entry[0][0])
            candidate = (Fraction(int(lower.p), int(lower.q)), Fraction(int(upper.p), int(upper.q)))
        best = larger_bounds(best, candidate)
    if best is None or best[0] <= 0:
        raise ValueError("M^H M has no positive eigenvalue")
    return best


def larger_bounds(best: Bounds | None, candidate: Bounds) -> Bounds:
    if best is None:
        return candidate
    require(candidate == best or candidate[0] > best[1] or best[0] > candidate[1], "eigenvalue enclosures overlap")
    return candidate if candidate[0] > best[0] else best


def largest_eigenvalue(real: Rows, imag: Rows) -> Bounds:
    """Certified enclosure of the largest eigenvalue of M^H M for dense Re and Im."""
    a = np.array(real, dtype=np.int64)
    b = np.array(imag, dtype=np.int64)
    return embedded_bounds((a.T @ a + b.T @ b).tolist(), (a.T @ b - b.T @ a).tolist())


def throughput(real: Rows, imag: Rows) -> tuple[Fraction, Fraction]:
    """Enclosure of (sum over dark rows of ||m_r||^2) / (N sigma_max^2) for a nonzero combiner; a point when exact."""
    dark = [r for r in range(len(real)) if sum(real[r]) == 0 and sum(imag[r]) == 0]
    power = sum(sum(x * x for x in real[r]) + sum(y * y for y in imag[r]) for r in dark)
    lower, upper = largest_eigenvalue(real, imag)
    inputs = len(real[0])
    return Fraction(power) / (inputs * upper), Fraction(power) / (inputs * lower)


SparseRows = list[list[tuple[int, int, int]]]


def operand_rows(dim: int, terms: Terms) -> SparseRows:
    """Rows of M = L_a as sorted (column, re, im) triples; each term adds one entry to every row."""
    action = basis_action(dim)
    rows: SparseRows = [[] for _ in range(dim)]
    for index, c_re, c_im in terms:
        for column, (target, sign) in enumerate(action[index]):
            rows[target].append((column, c_re * sign, c_im * sign))
    for row in rows:
        row.sort()
    return rows


def dark_sparse_rows(rows: SparseRows) -> SparseRows:
    return [row for row in rows if row and sum(a for _, a, _ in row) == 0 and sum(b for _, _, b in row) == 0]


def sparse_counts(rows: SparseRows) -> tuple[int, int, int]:
    """Dark, kernel and live counts from the sparse rows.

    With A the even and B the odd response coefficients of the dark rows (one row each), the kernels are the left
    nullspace of A and their live count is rank [A | B] - rank A, because the odd part of a row combination w^T B
    ranges over rank [A | B] - rank A dimensions once w^T A = 0.
    """
    dark = dark_sparse_rows(rows)
    if len(dark) < 2:
        return len(dark), 0, 0
    even_columns: dict[tuple[int, int], int] = {}
    odd_columns: dict[tuple[int, int], int] = {}
    even_entries: list[dict[int, int]] = []
    odd_entries: list[dict[int, int]] = []
    for row in dark:
        even: dict[int, int] = {}
        odd: dict[int, int] = {}
        for first, (k, a, b) in enumerate(row):
            for m, c, d in row[first:]:
                even[even_columns.setdefault((k, m), len(even_columns))] = a * c + b * d
                if k != m:
                    odd[odd_columns.setdefault((k, m), len(odd_columns))] = a * d - b * c
        even_entries.append(even)
        odd_entries.append(odd)
    even_matrix = [[entry.get(c, 0) for c in range(len(even_columns))] for entry in even_entries]
    rank_even = int(fmpz_mat(even_matrix).rank())
    kernels = len(dark) - rank_even
    if kernels == 0:
        return len(dark), 0, 0
    joint = [
        [*even_row, *(entry.get(c, 0) for c in range(len(odd_columns)))]
        for even_row, entry in zip(even_matrix, odd_entries, strict=True)
    ]
    return len(dark), kernels, int(fmpz_mat(joint).rank()) - rank_even


def sparse_throughput(rows: SparseRows, inputs: int) -> Bounds:
    """Enclosure of the throughput from the sparse rows, with M^H M split over the column classes the rows join."""
    power = sum(a * a + b * b for row in dark_sparse_rows(rows) for _, a, b in row)
    parent = list(range(inputs))

    def find(node: int) -> int:
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    for row in rows:
        for column, _, _ in row[1:]:
            parent[find(column)] = find(row[0][0])
    classes: dict[int, list[int]] = {}
    for column in range(inputs):
        classes.setdefault(find(column), []).append(column)
    best: Bounds | None = None
    for columns in classes.values():
        position = {column: k for k, column in enumerate(columns)}
        size = len(columns)
        gram_re = [[0] * size for _ in range(size)]
        gram_im = [[0] * size for _ in range(size)]
        for row in rows:
            if row and row[0][0] in position:
                for k, a, b in row:
                    for m, c, d in row:
                        gram_re[position[k]][position[m]] += a * c + b * d
                        gram_im[position[k]][position[m]] += a * d - b * c
        if any(any(r) for r in gram_re):
            best = larger_bounds(best, embedded_bounds(gram_re, gram_im))
    if best is None:
        raise ValueError("M^H M is zero")
    return Fraction(power) / (inputs * best[1]), Fraction(power) / (inputs * best[0])


def textbook_rows() -> tuple[Rows, Rows]:
    """Bright output plus the six dark outputs of the two-stage four-input nuller, scaled to Gaussian integers."""
    real: Rows = [[2, 2, 2, 2]]
    imag: Rows = [[0, 0, 0, 0]]
    for p, q in ((0, 1), (0, 2), (1, 2)):
        for sign in (1, -1):
            real.append(list(TEXTBOOK_RAW[p]))
            imag.append([sign * v for v in TEXTBOOK_RAW[q]])
    return real, imag


def bracewell_rows() -> tuple[Rows, Rows]:
    real = [[0] * BRACEWELL_INPUTS for _ in range(BRACEWELL_INPUTS // 2)]
    for k in range(BRACEWELL_INPUTS // 2):
        real[k][2 * k], real[k][2 * k + 1] = 1, -1
    return real, [[0] * BRACEWELL_INPUTS for _ in range(BRACEWELL_INPUTS // 2)]


NAMED_OPERANDS: dict[str, tuple[int, Terms]] = {
    "real_L_e1_e10": (16, ((1, 1, 0), (10, 1, 0))),
    "complex_L_e1_ie3": (32, ((1, 1, 0), (3, 0, 1))),
    "real_L_e1_e10_e18_e25_signed": (32, ((1, 1, 0), (10, -1, 0), (18, 1, 0), (25, 1, 0))),
    "complex_L_e1_ie10_e18_ie25": (32, ((1, 1, 0), (10, 0, 1), (18, 1, 0), (25, 0, 1))),
    "complex_L_e2_ie10_ie18_e26": (32, ((2, 1, 0), (10, 0, 1), (18, 0, 1), (26, 1, 0))),
}
NAMED_COMBINERS = ("textbook_two_stage_4_input", "pairwise_bracewell_8_input", *NAMED_OPERANDS)
THROUGHPUT_CASES = ("textbook_two_stage_4_input", "complex_L_e1_ie10_e18_ie25", "complex_L_e2_ie10_ie18_e26")


def named_combiner(name: str) -> tuple[Rows, Rows]:
    if name == "textbook_two_stage_4_input":
        return textbook_rows()
    if name == "pairwise_bracewell_8_input":
        return bracewell_rows()
    dim, terms = NAMED_OPERANDS[name]
    return left_parts(dim, terms)


def named_row(name: str) -> dict[str, Any]:
    real, imag = named_combiner(name)
    result = analyze(real, imag, samples=True)
    result["inputs"] = len(real[0])
    result["outputs"] = len(real)
    return result


def named_section() -> dict[str, Any]:
    rows = parallel.ordered_map(named_row, list(NAMED_COMBINERS), min_items=1)
    return dict(zip(NAMED_COMBINERS, rows, strict=True))


def generic_combiner(inputs: int) -> tuple[Rows, Rows]:
    """Rows b_a +- i b_b over a < b for b_a = e_a - e_(N-1): dark rows that span the complement of the star."""
    real: Rows = []
    imag: Rows = []
    for a in range(inputs - 1):
        for b in range(a + 1, inputs - 1):
            first = [0] * inputs
            first[a], first[inputs - 1] = 1, -1
            second = [0] * inputs
            second[b], second[inputs - 1] = 1, -1
            for sign in (1, -1):
                real.append(first)
                imag.append([sign * v for v in second])
    return real, imag


def generic_row(inputs: int) -> dict[str, Any]:
    real, imag = generic_combiner(inputs)
    rows: SparseRows = [
        [(column, a, b) for column, (a, b) in enumerate(zip(r, i, strict=True)) if a or b]
        for r, i in zip(real, imag, strict=True)
    ]
    dark, kernels, live = sparse_counts(rows)
    return {
        "dark": dark,
        "kernels": kernels,
        "live": live,
        "ceiling": (inputs - 1) * (inputs - 2) // 2,
        "rows": len(real),
        "throughput": bounds_text(*sparse_throughput(rows, inputs)),
        "throughput_formula": str(Fraction(2 * (inputs - 1), inputs * inputs)),
    }


def generic_section() -> dict[str, Any]:
    rows = parallel.ordered_map(generic_row, list(GENERIC_INPUTS), min_items=1)
    return {
        "construction": "rows b_a + i b_b and b_a - i b_b for a < b, b_a = e_a - e_(N-1)",
        "by_inputs": {str(n): row for n, row in zip(GENERIC_INPUTS, rows, strict=True)},
    }


# ---- four-term search ------------------------------------------------------------------------------------------


def operand_terms(indices: tuple[int, ...], phases: tuple[str, ...]) -> Terms:
    return ((indices[0], 1, 0), *((i, *PHASE[t]) for i, t in zip(indices[1:], phases, strict=True)))


Item = tuple[tuple[int, ...], tuple[str, ...]]
CONJUGATE = {"1": "1", "-1": "-1", "i": "-i", "-i": "i"}


def live_item(item: Item) -> tuple[int, int, int]:
    return sparse_counts(operand_rows(32, operand_terms(*item)))


def xor_item(item: Item) -> tuple[int, int, int, Bounds | None]:
    rows = operand_rows(32, operand_terms(*item))
    dark, kernels, live = sparse_counts(rows)
    return dark, kernels, live, sparse_throughput(rows, 32) if live >= 1 else None


def dense_live_item(item: Item) -> tuple[int, int, int]:
    real, imag = left_parts(32, operand_terms(*item))
    result = analyze(real, imag)
    return result["dark"], result["kernels"], result["live"]


def dense_xor_item(item: Item) -> tuple[int, int, int, Bounds | None]:
    real, imag = left_parts(32, operand_terms(*item))
    result = analyze(real, imag)
    return result["dark"], result["kernels"], result["live"], throughput(real, imag) if result["live"] >= 1 else None


def canonical_item(item: Item) -> Item:
    """The operand or its complex conjugate, whichever sorts first: conjugation leaves every count and eigenvalue."""
    conjugate = tuple(CONJUGATE[t] for t in item[1])
    return item[0], min(item[1], conjugate)


def evaluate_items(function: Callable[[Item], Any], items: list[Item]) -> list[Any]:
    """function over items, computed once per conjugation class through the process pool."""
    classes = [canonical_item(item) for item in items]
    unique = list(dict.fromkeys(classes))
    rows = dict(zip(unique, parallel.ordered_map(function, unique, min_items=1), strict=True))
    return [rows[c] for c in classes]


def xor_closed_sets() -> list[tuple[int, ...]]:
    return [c for c in itertools.combinations(range(32), 4) if c[0] ^ c[1] ^ c[2] ^ c[3] == 0]


def general_sets(path: Path = SAMPLE) -> list[tuple[int, ...]]:
    document = json.loads(path.read_text(encoding="utf-8"))
    sets = [tuple(row) for row in document["sets"]]
    require(len(sets) == document["kept"] and document["schema"] == "cd-astro-nulling-sample-v1", "sample header")
    for c in sets:
        require(len(c) == 4 and list(c) == sorted(set(c)) and 0 <= c[0] and c[3] < 32, f"sample set {c}")
        require(c[0] ^ c[1] ^ c[2] ^ c[3] != 0, f"sample set {c} is XOR-closed")
    return sets


def draw_qrng_sample() -> list[tuple[int, ...]]:
    """800 four-subsets of 0..31 drawn with the generator the retained ANU draw seeds, the nonzero-XOR ones kept."""
    rng = random.Random(55329)
    drawn = rng.sample(list(itertools.combinations(range(32), 4)), 800)
    return [c for c in drawn if c[0] ^ c[1] ^ c[2] ^ c[3] != 0]


def sample_text(sets: list[tuple[int, ...]], seed_source: str | None) -> str:
    lines = ",\n".join("  [" + ", ".join(str(v) for v in c) + "]" for c in sets)
    source = f' "seed_source": "{seed_source}",\n' if seed_source else ""
    return (
        f'{{\n "drawn": 800,\n "kept": {len(sets)},\n "schema": "cd-astro-nulling-sample-v1",\n'
        f'{source} "sets": [\n{lines}\n ]\n}}\n'
    )


def items_of(sets: list[tuple[int, ...]]) -> list[tuple[tuple[int, ...], tuple[str, ...]]]:
    return [(c, ts) for c in sets for ts in PHASE_PATTERNS]


def histogram(values: list[int]) -> dict[str, int]:
    return {str(k): v for k, v in sorted(Counter(values).items())}


def example(
    item: tuple[tuple[int, ...], tuple[str, ...]], live: int, thr: tuple[Fraction, Fraction] | None = None
) -> dict[str, Any]:
    row: dict[str, Any] = {"indices": list(item[0]), "phases": list(item[1]), "live": live}
    if thr is not None:
        row["throughput"] = bounds_text(*thr)
    return row


def search_sections() -> tuple[dict[str, Any], dict[str, Any], dict[str, Any], dict[str, Any]]:
    sets = xor_closed_sets()
    items = items_of(sets)
    rows = evaluate_items(xor_item, items)
    lives = [row[2] for row in rows]
    top = max(lives)
    xor_record = {
        "index_sets": len(sets),
        "operands": len(items),
        "live_histogram": histogram(lives),
        "max_live": top,
        "max_live_operands": sum(1 for v in lives if v == top),
        "max_live_examples": [example(item, row[2]) for item, row in zip(items, rows, strict=True) if row[2] == top][
            :3
        ],
        "dark_histogram": histogram([row[0] for row in rows]),
    }
    live_rows = [(item, row) for item, row in zip(items, rows, strict=True) if row[3] is not None]
    bounds = [row[3] for _, row in live_rows if row[3] is not None]
    exact = [b for b in bounds if b[0] == b[1]]
    inexact = [b for b in bounds if b[0] != b[1]]
    best_exact = max(b[0] for b in exact)
    best_upper = max(b[1] for b in bounds)
    ranked = sorted(range(len(bounds)), key=lambda k: (-bounds[k][1], -live_rows[k][1][2], k))
    by_live: dict[str, dict[str, Any]] = {}
    for live in sorted({row[2] for _, row in live_rows}):
        group = [bounds[k] for k, (_, row) in enumerate(live_rows) if row[2] == live]
        by_live[str(live)] = {
            "min": bounds_text(*min(group, key=lambda b: b[0])),
            "max": bounds_text(*max(group, key=lambda b: b[1])),
            "operands": len(group),
            "irrational": sum(1 for b in group if b[0] != b[1]),
        }
    throughput_record = {
        "operands_with_live_kernel": len(live_rows),
        "operands_with_rational_throughput": len(exact),
        "operands_with_irrational_throughput": len(inexact),
        "max_rational_throughput": str(best_exact),
        "max_rational_throughput_operands": sum(1 for b in exact if b[0] == best_exact),
        "max_irrational_throughput_upper_bound": decimal_bound(max(b[1] for b in inexact), True) if inexact else None,
        "maximum_is_rational": bool(best_upper == best_exact),
        "max_throughput_examples": [example(live_rows[k][0], live_rows[k][1][2], bounds[k]) for k in ranked[:3]],
        "by_live_count": by_live,
        "max_live_per_input": str(Fraction(top, 32)),
    }
    return xor_record, sample_record(general_sets()), throughput_record, sample_record(general_sets(QRNG_SAMPLE))


def sample_record(sets: list[tuple[int, ...]]) -> dict[str, Any]:
    items = items_of(sets)[:50000]
    rows = evaluate_items(live_item, items)
    lives = [row[2] for row in rows]
    top = max(lives)
    return {
        "sample_sets": len(sets),
        "operands": len(items),
        "live_histogram": histogram(lives),
        "live_operands": sum(1 for v in lives if v > 0),
        "max_live": top,
        "max_live_examples": [example(item, row[2]) for item, row in zip(items, rows, strict=True) if row[2] == top][
            :3
        ],
    }


def throughput_row(name: str) -> dict[str, Any]:
    real, imag = named_combiner(name)
    analysis = analyze(real, imag)
    return {
        "throughput": bounds_text(*throughput(real, imag)),
        "sigma_max_squared": bounds_text(*largest_eigenvalue(real, imag)),
        "live": analysis["live"],
        "dark": analysis["dark"],
    }


def named_throughput_section() -> dict[str, Any]:
    rows = parallel.ordered_map(throughput_row, list(THROUGHPUT_CASES), min_items=1)
    out: dict[str, Any] = dict(zip(THROUGHPUT_CASES, rows, strict=True))
    out["external_review_ratio"] = {
        "reported_percent": ["22", "4.3"],
        "ratio_of_reported": "5.1",
        "ratio_here": str(
            Fraction(out["textbook_two_stage_4_input"]["throughput"])
            / Fraction(out["complex_L_e1_ie10_e18_ie25"]["throughput"])
        ),
    }
    return out


# ---- record ----------------------------------------------------------------------------------------------------


def qrng_seed_source() -> str:
    """The draw record and index of the sample's seed; the retained sample must be the draw of that value."""
    draw = json.loads((ROOT / QRNG_DRAW).read_text(encoding="utf-8"))
    require(draw["values"][0] == 55329, "the retained ANU draw holds another value at index 0")
    require(general_sets(QRNG_SAMPLE) == draw_qrng_sample(), "the retained QRNG sample differs from its draw")
    require(
        json.loads(QRNG_SAMPLE.read_text(encoding="utf-8"))["seed_source"] == f"{QRNG_DRAW}#0", "sample seed source"
    )
    return f"{QRNG_DRAW}#0"


def build_result() -> dict[str, Any]:
    xor_record, general_record, throughput_record, qrng_record = search_sections()
    return {
        "schema": SCHEMA,
        "sedenion": sedenion_section(),
        "octonion": octonion_section(),
        "named_combiners": named_section(),
        "named_throughput": named_throughput_section(),
        "generic_combiner": generic_section(),
        "search_xor_closed": xor_record,
        "search_general_sample": general_record,
        "search_general_sample_qrng": {**qrng_record, "seed_source": qrng_seed_source()},
        "throughput_among_live_operands": throughput_record,
        "sample_sha256": sha256_file(SAMPLE),
        "qrng_sample_sha256": sha256_file(QRNG_SAMPLE),
        "sources_sha256": {path: sha256_file(ROOT / path) for path in SOURCES},
    }


def check(path: Path, build: Callable[[], dict[str, Any]] = build_result) -> None:
    expected = canonical(build()).encode("utf-8")
    actual = path.read_bytes()
    if actual != expected:
        raise SystemExit(f"cd_astro_nulling: {path} differs from the recomputed record")
    print(f"cd_astro_nulling: {path} matches the recomputed record")


# ---- self-test -------------------------------------------------------------------------------------------------


def expect(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"cd_astro_nulling: self-test failed: {message}")


def self_test() -> int:
    real, imag = textbook_rows()
    book = analyze(real, imag, samples=True)
    expect((book["dark"], book["kernels"], book["live"]) == (6, 3, 3), f"textbook counts {book}")
    expect(book["response_odd_at_samples"] and book["response_nonzero_at_samples"], "textbook response symmetry")
    expect(throughput(real, imag) == (Fraction(3, 4), Fraction(3, 4)), "textbook throughput 3/4")
    bw_real, bw_imag = bracewell_rows()
    bank = analyze(bw_real, bw_imag)
    expect((bank["dark"], bank["kernels"], bank["live"]) == (4, 0, 0), f"pairwise bank counts {bank}")
    expect(generic_row(4)["live"] == 3, "generic 4-input live count")
    broken = [row[:] for row in real]
    broken[1][0] += 1
    expect(analyze(broken, imag)["dark"] == 5, "mutation: a perturbed row stays dark")
    scaled = [row[:] for row in real]
    scaled[0] = [4, 4, 4, 4]
    expect(
        throughput(scaled, imag) != (Fraction(3, 4), Fraction(3, 4)),
        "mutation: a rescaled bright row keeps the throughput",
    )
    expect(octonion_residual()[0] == 0, "octonion identity")
    mutated, _ = octonion_residual(
        lambda dim, p, q: -cd_core.cd_sign(dim, p, q) if (p, q) == (5, 3) else cd_core.cd_sign(dim, p, q)
    )
    expect(mutated > 0, "mutation: a flipped product sign keeps the octonion identity")
    flipped_real, _ = left_parts(16, ((1, 1, 0), (10, 1, 0)), flip=(1, 3))
    expect(16 - int(fmpz_mat(flipped_real).rank()) != 4, "mutation: a flipped basis sign keeps nullity 4")
    items = [(1, 10, 1), (1, 9, 1), (2, 12, -1), (3, 5, 1), (4, 8, -1), (7, 15, 1), (6, 9, -1), (5, 14, 1)]
    plain = [two_term_row(x) for x in items]
    expect(all((n == 4) == c for n, c in plain), "criterion against nullity")
    loose = [two_term_row_no_orthogonality(x) for x in items]
    expect(any((n == 4) != c for n, c in loose), "mutation: the criterion without orthogonality keeps agreeing")
    sample = [(c, ts) for c in ((2, 10, 18, 26), (1, 10, 18, 25), (1, 2, 24, 27)) for ts in LIVE_PATTERNS]
    expect(parallel.ordered_map(live_item, sample, min_items=1) == [live_item(x) for x in sample], "parallel order")
    expect(max(live_item(x)[2] for x in sample) > 0, "the sample holds no live operand")
    expect(all(xor_item(x) == dense_xor_item(x) for x in sample), "sparse counts differ from the dense counts")
    for item in sample:
        conjugate = (item[0], tuple(CONJUGATE[t] for t in item[1]))
        expect(canonical_item(conjugate) == canonical_item(item), "conjugation class representative")
        expect(xor_item(conjugate) == xor_item(item), "conjugate operands differ")
    with tempfile.TemporaryDirectory() as directory:
        retained = Path(directory) / "record.json"
        retained.write_text(canonical(octonion_section()), encoding="utf-8")
        check(retained, octonion_section)
        good = retained.read_bytes()
        mutants = {"value": good.replace(b"true", b"false", 1), "line ending": good.replace(b"\n", b"\r\n")}
        for name, mutant in mutants.items():
            retained.write_bytes(mutant)
            try:
                check(retained, octonion_section)
            except SystemExit:
                pass
            else:
                expect(False, f"mutation: a {name} change passes the byte comparison")
    print("cd_astro_nulling: self-test passed: calibration, seven mutation controls, parallel order")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--out", type=Path)
    group.add_argument("--check", type=Path)
    group.add_argument("--self-test", action="store_true")
    group.add_argument("--draw-sample", type=Path)
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    if args.draw_sample:
        args.draw_sample.write_text(sample_text(draw_qrng_sample(), f"{QRNG_DRAW}#0"), encoding="utf-8")
        return 0
    if args.out:
        args.out.write_text(canonical(build_result()), encoding="utf-8")
        return 0
    check(args.check)
    return 0


if __name__ == "__main__":
    sys.exit(main())
