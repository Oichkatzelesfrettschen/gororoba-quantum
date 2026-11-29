"""Scalar mutation of A_5: the real annihilators stay fixed, the compressions scale, one trace separates the algebras.

Claim. Write x *_t y = (xy + yx)/2 + t (xy - yx)/2 for the 32-dimensional cd_core algebra A_5, B_t for the algebra
(R^32, *_t), L^(t)_x y = x *_t y and R^(t)_x y = y *_t x. (1) For t in {1/2, 2, -3}, ker L^(t)_x = ker L_x and
ker R^(t)_x = ker R_x as subspaces for every operand of OPERANDS; at t = 0 every imaginary unit has a left kernel of
dimension 30. (2) In a kernel frame K of a W8 point, K^T L^(t)_w K = t K^T L_w K for the 31 imaginary units w, and the
commutant of the compressed pencil keeps its dimension (4, 2, 1 at the H, C and R points); with e_0 adjoined to the
frame the scaling fails. (3) The Gram operator of an imaginary unit has spectrum 1 (twice) and t^2 (30 times), so its
trace is 2 + 30 t^2; trace((L^(t)_u)^2) = -(2 + 30 t^2) |u|^2 for each pure operand; |e_i *_t e_j|^2 = t^2 for distinct
imaginary units. (4) conj(x *_t y) = conj(x) *_(-t) conj(y) on all basis pairs. (5) Over Q(i), at the pure square-zero
element e_1 + i e_2, ker L^(t) = D_t ker L^(1) with D_t the scaling of the real coordinate by t, and the non-pure zero
divisor 1 + i e_1 is recorded at each t, t = -1 included; the positivity argument behind (1) reaches neither. (6) For a
symmetric positive Q on the pure subspace, x <>_Q y = (xy + yx)/2 + Q((xy - yx)/2) keeps every kernel of OPERANDS; the
compression pencil at e_1 + e_10 is the A_5 pencil when Q acts as the identity on its kernel and changes otherwise,
and the unit Gram traces 2 + sum d_k^2 - d_i^2 differ from unit to unit. (7) The maps T with T A_(e_i) skew for every i
are the scalars (rank modulo SPAN_PRIME). (8)
The zero tensors x (x) y of a sample of real zero pairs have rank 868 modulo SPAN_PRIME, the bound 961 - 93 that B, the
cross product and the e_16 forms (both halves of a zero divisor are pure) leave. (9) L^(t)_x = t D_t^-1 L_x D_t^-1 for
pure x, and the second-order forms of ledger row A5-681 at VB scale by t. (11) Der(B_(1/2)) = Der(A_5), of dimension
14. (10) The principal isotope (x e_1)(e_2 y) has
the two-sided unit e_2 e_1 and is not quadratic.

Arithmetic. Python Fraction for the products (cd_core.cd_multiply_exact), python-flint fmpz_mat for ranks and kernel
frames, fmpq_mat for the commutant systems and characteristic polynomials. No random draw enters. The derivation that
carries (1) to (4) from these instances to every element and every t != 0 is in
docs/evidence/a5-scalar-mutation/README.md.
"""

from __future__ import annotations

import argparse
import json
import sys
from fractions import Fraction
from math import lcm
from pathlib import Path
from typing import Any

from flint import fmpq, fmpq_mat, fmpq_poly, fmpz_mat, nmod_mat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "docs" / "evidence" / "a5-exceptional-fibers" / "hardware-orbits"))

import a5_nullity_transitions as transitions  # noqa: E402
import a5_type_rule_normal_form as normal_form  # noqa: E402

import cd_core  # noqa: E402
import parallel  # noqa: E402

DIMENSION = 32
Vector = list[Fraction]
Rows = list[list[Fraction]]
TS: tuple[Fraction, ...] = (Fraction(1, 2), Fraction(2), Fraction(-3))
"""The nonzero mutation parameters of the record; t = 1 is A_5 itself."""
OPERANDS: dict[str, tuple[dict[int, int], int]] = {
    "e1+e17": ({1: 1, 17: 1}, 0),
    "e1+e26": ({1: 1, 26: 1}, 4),
    "e2+e27": ({2: 1, 27: 1}, 4),
    "e1+e10": ({1: 1, 10: 1}, 8),
    "e1+e18": ({1: 1, 18: 1}, 12),
    "e1+e24": ({1: 1, 24: 1}, 12),
    "e1-e10+e18+e25": ({1: 1, 10: -1, 18: 1, 25: 1}, 16),
    **{f"W8 {name}": (terms, 8) for name, (terms, _) in transitions.W8_POINTS.items() if terms != {1: 1, 10: 1}},
    **{name: (terms, 16 if name.startswith("N") else 12) for name, terms in transitions.STRATA_POINTS.items()},
    "1+e1": ({0: 1, 1: 1}, 0),
    "2+e1+e10": ({0: 2, 1: 1, 10: 1}, 0),
    "3+e3+e20": ({0: 3, 3: 1, 20: 1}, 0),
}
"""Operand, expected nullity: the six two-term operands of the Fez kernel map (e_1 + e_10 among them, also a W8 point),
the four-term nullity-16 witness, the nine further W8 points of the nullity-transition record, its VB and N+- points,
and three operands with a nonzero real part: 22 distinct vectors."""
PENCIL_POINTS: dict[str, tuple[dict[int, int], int]] = {
    "e1+e10": ({1: 1, 10: 1}, 4),
    "e1+e10+2(e20+e31)": ({1: 1, 10: 1, 20: 2, 31: 2}, 2),
    "e1+e10+e3+e20": ({1: 1, 10: 1, 3: 1, 20: 1}, 1),
}
"""W8 points of types H, C and R with the commutant dimension of their compression pencil."""
COMPLEX_POINTS: dict[str, tuple[dict[int, int], dict[int, int]]] = {
    "e1+ie2": ({1: 1}, {2: 1}),
    "1+ie1": ({0: 1}, {1: 1}),
}
"""Complex zero divisors of A_5 over Q(i), as (real part, imaginary part): the pure square-zero element e_1 + i e_2 and
the non-pure 1 + i e_1, whose product with 1 - i e_1 is 1 + e_1^2 = 0."""
PRIMES: tuple[int, ...] = (32009, 32029)
"""The retained primes of the exceptional-fiber computations, both 1 modulo 4."""
FINITE_PARAMETERS: tuple[Fraction, ...] = (Fraction(1), Fraction(1, 2), Fraction(2), Fraction(-3))
"""Values of q (the point x_q = 1 + (c/q) e_1) and of the mutation parameter s modulo p."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"requirement failed: {message}")


def unit(index: int) -> Vector:
    return [Fraction(int(i == index)) for i in range(DIMENSION)]


def vector(terms: dict[int, int]) -> Vector:
    out = [Fraction(0)] * DIMENSION
    for index, coefficient in terms.items():
        out[index] = Fraction(coefficient)
    return out


def conj(x: Vector) -> Vector:
    return [x[0], *(-value for value in x[1:])]


def product(x: Vector, y: Vector, t: Fraction) -> Vector:
    """x *_t y = (1 + t)/2 xy + (1 - t)/2 yx."""
    xy = cd_core.cd_multiply_exact(DIMENSION, x, y)
    yx = cd_core.cd_multiply_exact(DIMENSION, y, x)
    return [(1 + t) / 2 * a + (1 - t) / 2 * b for a, b in zip(xy, yx, strict=True)]


def left(x: Vector, t: Fraction) -> Rows:
    columns = [product(x, unit(j), t) for j in range(DIMENSION)]
    return [[columns[j][i] for j in range(DIMENSION)] for i in range(DIMENSION)]


def right(x: Vector, t: Fraction) -> Rows:
    columns = [product(unit(j), x, t) for j in range(DIMENSION)]
    return [[columns[j][i] for j in range(DIMENSION)] for i in range(DIMENSION)]


def integer(rows: Rows) -> fmpz_mat:
    scale = lcm(*(value.denominator for row in rows for value in row))
    return fmpz_mat([[int(value * scale) for value in row] for row in rows])


def rank(rows: Rows) -> int:
    return int(integer(rows).rank())


def same_kernel(a: Rows, b: Rows) -> bool:
    """ker a = ker b exactly when the two row spaces agree: equal ranks, and stacking adds none."""
    return rank(a) == rank(b) == rank([*a, *b])


def kernel_frame(rows: Rows) -> list[Vector]:
    """Integer columns spanning ker rows."""
    basis, nullity = integer(rows).nullspace()
    return [[Fraction(int(basis[i, j])) for i in range(DIMENSION)] for j in range(int(nullity))]


def dot(x: Vector, y: Vector) -> Fraction:
    return sum((a * b for a, b in zip(x, y, strict=True)), Fraction(0))


def apply(rows: Rows, x: Vector) -> Vector:
    return [dot(row, x) for row in rows]


def compression(frame: list[Vector], rows: Rows) -> Rows:
    images = [apply(rows, column) for column in frame]
    return [[dot(a, image) for image in images] for a in frame]


def to_fmpq(rows: Rows) -> fmpq_mat:
    size = len(rows)
    return fmpq_mat(size, len(rows[0]), [fmpq(v.numerator, v.denominator) for row in rows for v in row])


def commutant_dimension(matrices: list[fmpq_mat], size: int) -> int:
    """Dimension of {X : X M = M X for every M}, solved as a linear system in the size^2 entries of X."""
    equations: list[list[fmpq]] = []
    for m in matrices:
        for i in range(size):
            for j in range(size):
                row = [fmpq(0)] * (size * size)
                for k in range(size):
                    row[i * size + k] += m[k, j]
                    row[k * size + j] -= m[i, k]
                equations.append(row)
    system = fmpq_mat(len(equations), size * size, [value for row in equations for value in row])
    return size * size - int(system.rank())


def kernel_item(name: str) -> dict[str, Any]:
    terms, _ = OPERANDS[name]
    x = vector(terms)
    l1, r1 = left(x, Fraction(1)), right(x, Fraction(1))
    return {
        "nullity": DIMENSION - rank(l1),
        "right_nullity": DIMENSION - rank(r1),
        "left_same": {str(t): same_kernel(l1, left(x, t)) for t in TS},
        "right_same": {str(t): same_kernel(r1, right(x, t)) for t in TS},
    }


def degenerate_item(index: int) -> int:
    return DIMENSION - rank(left(unit(index), Fraction(0)))


def compression_item(job: tuple[str, Fraction, bool]) -> dict[str, Any]:
    name, t, adjoin_unit = job
    terms, _ = PENCIL_POINTS[name]
    frame = kernel_frame(left(vector(terms), Fraction(1)))
    if adjoin_unit:
        frame = [*frame, unit(0)]
    size = len(frame)
    scaled = True
    forms: list[Rows] = []
    for w in range(1, DIMENSION):
        mutated = compression(frame, left(unit(w), t))
        original = compression(frame, left(unit(w), Fraction(1)))
        scaled = scaled and all(
            a == t * b
            for row_a, row_b in zip(mutated, original, strict=True)
            for a, b in zip(row_a, row_b, strict=True)
        )
        forms.append(mutated)
    gram_inverse = to_fmpq(
        compression(frame, [[Fraction(int(i == j)) for j in range(DIMENSION)] for i in range(DIMENSION)])
    ).inv()
    matrices = [gram_inverse * to_fmpq(form) for form in forms]
    return {"frame": size, "scaled": scaled, "commutant": commutant_dimension(matrices, size)}


def trace(rows: Rows) -> Fraction:
    return sum((rows[i][i] for i in range(len(rows))), Fraction(0))


def matmul(a: Rows, b: Rows) -> Rows:
    return [
        [sum((a[i][k] * b[k][j] for k in range(len(b))), Fraction(0)) for j in range(len(b[0]))] for i in range(len(a))
    ]


def transpose(a: Rows) -> Rows:
    return [list(column) for column in zip(*a, strict=True)]


def gram_item(job: tuple[int, Fraction]) -> dict[str, Any]:
    """Gram spectrum of the imaginary unit e_i in B_t and the norms of its products with the other units."""
    index, t = job
    lt = left(unit(index), t)
    gram = matmul(transpose(lt), lt)
    x = fmpq_poly([0, 1])
    expected = (x - 1) ** 2 * (x - fmpq(t.numerator**2, t.denominator**2)) ** 30
    norms = {dot(column, column) for j, column in enumerate(transpose(lt)) if j not in (0, index)}
    return {
        "trace": str(trace(gram)),
        "spectrum_one_twice_t2_thirty": to_fmpq(gram).charpoly() == expected,
        "unit_norm": str(dot(transpose(lt)[0], transpose(lt)[0])),
        "other_norms": sorted(str(value) for value in norms),
    }


def square_trace_item(job: tuple[str, Fraction]) -> dict[str, str]:
    name, t = job
    terms, _ = OPERANDS[name]
    u = vector(terms)
    lt = left(u, t)
    return {
        "trace_square": str(trace(matmul(lt, lt))),
        "gram_trace": str(trace(matmul(transpose(lt), lt))),
        "norm": str(dot(u, u)),
    }


def conjugation_item(job: tuple[Fraction, int]) -> int:
    """Basis pairs where conj(x *_t y) differs from conj(x) *_(sign t) conj(y)."""
    t, sign = job
    failures = 0
    for p in range(DIMENSION):
        for q in range(DIMENSION):
            x, y = unit(p), unit(q)
            failures += conj(product(x, y, t)) != product(conj(x), conj(y), sign * t)
    return failures


def realify(a: Rows, b: Rows) -> Rows:
    """The real form [[A, -B], [B, A]] of the complex matrix A + i B."""
    top = [[*row_a, *(-v for v in row_b)] for row_a, row_b in zip(a, b, strict=True)]
    return top + [[*row_b, *row_a] for row_a, row_b in zip(a, b, strict=True)]


def scale_real_coordinate(rows: Rows, s: Fraction) -> Rows:
    """rows times the map that multiplies the real coordinate (columns 0 and 32 of the real form) by s."""
    return [[value * s if j in (0, DIMENSION) else value for j, value in enumerate(row)] for row in rows]


def complex_item(job: tuple[str, Fraction]) -> dict[str, Any]:
    """Complex kernel of L^(t) at a complex zero divisor, through the real 64 x 64 form."""
    name, t = job
    re_terms, im_terms = COMPLEX_POINTS[name]
    xr, xi = vector(re_terms), vector(im_terms)
    mutated = realify(left(xr, t), left(xi, t))
    original = realify(left(xr, Fraction(1)), left(xi, Fraction(1)))
    real_square = [p - q for p, q in zip(product(xr, xr, t), product(xi, xi, t), strict=True)]
    imaginary_square = [p + q for p, q in zip(product(xr, xi, t), product(xi, xr, t), strict=True)]
    return {
        "complex_nullity": (2 * DIMENSION - rank(mutated)) // 2,
        "square_zero": not any(real_square) and not any(imaginary_square),
        "same_kernel_as_t1": same_kernel(mutated, original),
        "kernel_is_d_t_image": same_kernel(mutated, scale_real_coordinate(original, 1 / t)),
    }


def sqrt_minus_one(p: int) -> int:
    """The least c in [2, p) with c^2 = -1 modulo p, for p = 1 modulo 4."""
    for g in range(2, p):
        c = pow(g, (p - 1) // 4, p)
        if c * c % p == p - 1:
            return min(c, p - c)
    raise SystemExit(f"requirement failed: {p} has a square root of -1")


def modular(value: Fraction, p: int) -> int:
    return value.numerator * pow(value.denominator, -1, p) % p


def finite_field_item(job: tuple[int, Fraction, Fraction]) -> int:
    """Nullity modulo p of L^(s) at x_q = 1 + (c/q) e_1, with c^2 = -1 modulo p."""
    p, q, s = job
    coefficient = sqrt_minus_one(p) * pow(modular(q, p), -1, p) % p
    unit_part, e1_part = left(unit(0), s), left(unit(1), s)
    entries = [
        (modular(unit_part[i][j], p) + coefficient * modular(e1_part[i][j], p)) % p
        for i in range(DIMENSION)
        for j in range(DIMENSION)
    ]
    return DIMENSION - int(nmod_mat(DIMENSION, DIMENSION, entries, p).rank())


def finite_field_expected(q: Fraction, s: Fraction) -> int:
    return int(q * q == 1) + 15 * int(q * q == s * s)


Q_DIAGONAL: dict[int, Fraction] = {2: Fraction(7, 5), 3: Fraction(1, 5)}
"""The diagonal entries of Q on the pure subspace that differ from 1; Q is symmetric and positive definite."""
Q_MOVING: dict[int, Fraction] = {4: Fraction(7, 5), 5: Fraction(1, 5)}
"""A second Q, with its nonscalar entries on coordinates that the kernel of e_1 + e_10 uses."""
SPAN_PRIME = 32009
"""The prime of the zero-pair span and twist-system ranks; a rank modulo p bounds the rational rank from below."""
CONGRUENCE_POINT = "VB e3+e20"
"""The base point of the second-order forms of ledger row A5-681."""
ISOTOPE_UNITS = (1, 2)
"""The principal isotope x o y = (x e_a)(e_b y) for (a, b)."""
COMPLEX_TS: tuple[Fraction, ...] = (Fraction(1), *TS, Fraction(-1))
"""Parameters of the complex rows; t = -1 is the conjugate image of A_5."""


def q_product(x: Vector, y: Vector, diagonal: dict[int, Fraction]) -> Vector:
    """x <>_Q y = (xy + yx)/2 + Q((xy - yx)/2), Q diagonal on the pure subspace."""
    xy = cd_core.cd_multiply_exact(DIMENSION, x, y)
    yx = cd_core.cd_multiply_exact(DIMENSION, y, x)
    return [
        (a + b) / 2 + diagonal.get(i, Fraction(1)) * (a - b) / 2 for i, (a, b) in enumerate(zip(xy, yx, strict=True))
    ]


def q_left(x: Vector, diagonal: dict[int, Fraction]) -> Rows:
    columns = [q_product(x, unit(j), diagonal) for j in range(DIMENSION)]
    return [[columns[j][i] for j in range(DIMENSION)] for i in range(DIMENSION)]


def q_right(x: Vector, diagonal: dict[int, Fraction]) -> Rows:
    columns = [q_product(unit(j), x, diagonal) for j in range(DIMENSION)]
    return [[columns[j][i] for j in range(DIMENSION)] for i in range(DIMENSION)]


def q_kernel_item(job: tuple[str, tuple[tuple[int, Fraction], ...]]) -> dict[str, bool]:
    name, entries = job
    diagonal = dict(entries)
    x = vector(OPERANDS[name][0])
    return {
        "left_same": same_kernel(left(x, Fraction(1)), q_left(x, diagonal)),
        "right_same": same_kernel(right(x, Fraction(1)), q_right(x, diagonal)),
    }


def proportional(a: Rows, b: Rows) -> bool:
    """a = c b for one scalar c (any c when b = 0 and a = 0)."""
    pairs = [(p, q) for row_a, row_b in zip(a, b, strict=True) for p, q in zip(row_a, row_b, strict=True)]
    ratio = next((p / q for p, q in pairs if q != 0), None)
    if ratio is None:
        return not any(p for p, _ in pairs)
    return all(p == ratio * q for p, q in pairs)


def q_pencil_forms(job: tuple[int, tuple[tuple[int, Fraction], ...]]) -> tuple[Rows, Rows]:
    """The compressions of L^Q_(e_w) and L_(e_w) in the kernel frame of e_1 + e_10."""
    w, entries = job
    frame = kernel_frame(left(vector({1: 1, 10: 1}), Fraction(1)))
    return compression(frame, q_left(unit(w), dict(entries))), compression(frame, left(unit(w), Fraction(1)))


def q_pencil_item(diagonal: dict[int, Fraction]) -> dict[str, Any]:
    """Pencil of <>_Q in the kernel frame of e_1 + e_10: units where it is no multiple of A_5's, and its commutant."""
    frame = kernel_frame(left(vector({1: 1, 10: 1}), Fraction(1)))
    entries = tuple(sorted(diagonal.items()))
    pairs = parallel.ordered_map(q_pencil_forms, [(w, entries) for w in range(1, DIMENSION)], 1)
    forms = [form for form, _ in pairs]
    originals = [original for _, original in pairs]
    gram_inverse = to_fmpq(
        compression(frame, [[Fraction(int(i == j)) for j in range(DIMENSION)] for i in range(DIMENSION)])
    ).inv()
    return {
        "non_proportional_units": [
            w
            for w, (form, original) in enumerate(zip(forms, originals, strict=True), 1)
            if not proportional(form, original)
        ],
        "commutant": commutant_dimension([gram_inverse * to_fmpq(form) for form in forms], len(frame)),
    }


def q_gram_trace_item(job: tuple[int, tuple[tuple[int, Fraction], ...]]) -> str:
    index, entries = job
    lq = q_left(unit(index), dict(entries))
    return str(trace(matmul(transpose(lq), lq)))


def cross_matrix(index: int) -> list[list[int]]:
    """A_(e_i) on the pure subspace: column j - 1 is the pure part of e_i e_j, integer entries."""
    columns = [cd_core.cd_multiply_exact(DIMENSION, unit(index), unit(j)) for j in range(1, DIMENSION)]
    return [[int(columns[j][i]) for j in range(DIMENSION - 1)] for i in range(1, DIMENSION)]


def twist_rows(index: int) -> list[list[int]]:
    """Equations (T A)_(ab) + (T A)_(ba) = 0, a <= b, in the 31^2 entries T_(ac) at position a * 31 + c."""
    a_matrix, size = cross_matrix(index), DIMENSION - 1
    rows = []
    for a in range(size):
        for b in range(a, size):
            row = [0] * (size * size)
            for c in range(size):
                row[a * size + c] += a_matrix[c][b]
                row[b * size + c] += a_matrix[c][a]
            rows.append(row)
    return rows


def twist_nullity() -> int:
    """Nullity modulo SPAN_PRIME of the twist system over the 31 imaginary units, an upper bound of the rational one."""
    blocks = parallel.ordered_map(twist_rows, list(range(1, DIMENSION)), 1)
    rows = [row for block in blocks for row in block]
    size = (DIMENSION - 1) ** 2
    matrix = nmod_mat(len(rows), size, [value % SPAN_PRIME for row in rows for value in row], SPAN_PRIME)
    return size - int(matrix.rank())


def zero_divisor_candidates() -> list[dict[int, int]]:
    """The record's operands and every two-term element e_i +- e_j of the pure units."""
    candidates = [terms for terms, _ in OPERANDS.values()]
    candidates += [{i: 1, j: sign} for i in range(1, DIMENSION) for j in range(i + 1, DIMENSION) for sign in (1, -1)]
    return candidates


def kernel_neighbors(terms: dict[int, int]) -> list[dict[int, int]]:
    """Each integer kernel basis vector y of L_x and their sum: zero divisors, since yx = conj(xy) = 0 for pure x, y."""
    basis, nullity = integer(left(vector(terms), Fraction(1))).nullspace()
    columns = [[int(basis[i, c]) for i in range(DIMENSION)] for c in range(int(nullity))]
    if columns:
        columns.append([sum(values) for values in zip(*columns, strict=True)])
    return [{i: v for i, v in enumerate(column) if v} for column in columns if any(column)]


def zero_tensor_rows(terms: dict[int, int]) -> list[list[int]]:
    """x (x) y for y in an integer basis of ker L_x, flattened at position 32 i + j."""
    x = [int(v) for v in vector(terms)]
    basis, nullity = integer(left(vector(terms), Fraction(1))).nullspace()
    rows = []
    for column in range(int(nullity)):
        y = [int(basis[i, column]) for i in range(DIMENSION)]
        rows.append([a * b for a in x for b in y])
    return rows


def pair_map_rank() -> int:
    """Rank of x (x) y -> (xy, yx) on R^32 (x) R^32: the basis tensor e_i (x) e_j maps to (e_i e_j, e_j e_i)."""
    columns = []
    for i in range(DIMENSION):
        for j in range(DIMENSION):
            xy = cd_core.cd_multiply_exact(DIMENSION, unit(i), unit(j))
            yx = cd_core.cd_multiply_exact(DIMENSION, unit(j), unit(i))
            columns.append([int(v) for v in (*xy, *yx)])
    return int(fmpz_mat([[columns[c][r] for c in range(DIMENSION**2)] for r in range(2 * DIMENSION)]).rank())


def normal_form_point(alpha: tuple[int, int, int, int]) -> dict[int, int]:
    """The W8 point y(alpha) = (t, kt, alpha t, (alpha k) t), t = e_4 and k = e_3, of the type-rule record."""
    return {i: int(v) for i, v in enumerate(normal_form.point_y([*alpha, 0, 0, 0, 0])) if v}


def normal_form_alphas(values: tuple[int, ...] = (-1, 0, 1, 2)) -> list[tuple[int, int, int, int]]:
    """Integer quaternions with coordinates in values and alpha^2 != -1 (alpha is no pure unit)."""
    return [
        (a, b, c, d)
        for a in values
        for b in values
        for c in values
        for d in values
        if not (a == 0 and b * b + c * c + d * d == 1)
    ]


def known_annihilator_rank() -> int:
    """Rank of the forms on pure tensors that vanish on every real zero pair by proof: B, the 31 cross-product
    coordinates, and x_16 y_i + x_i y_16 and x_16 y_i - x_i y_16, which vanish since both halves of a zero divisor are
    pure."""
    units = range(1, DIMENSION)
    forms = [[int(i == j) for i in units for j in units]]
    for k in units:
        forms.append([int(cd_core.cd_multiply_exact(DIMENSION, unit(i), unit(j))[k]) for i in units for j in units])
    for k in units:
        for sign in (1, -1):
            forms.append([int(i == 16 and j == k) + sign * int(j == 16 and i == k) for i in units for j in units])
    return int(fmpz_mat(forms).rank())


def tensor_rank(rows: list[list[int]]) -> int:
    return int(
        nmod_mat(len(rows), DIMENSION**2, [value % SPAN_PRIME for row in rows for value in row], SPAN_PRIME).rank()
    )


def bilinear_span_item() -> dict[str, int]:
    """Zero tensors of the first sample (M12) and of the sample widened by one round of kernel neighbors (M17)."""
    candidates = zero_divisor_candidates()
    blocks = parallel.ordered_map(zero_tensor_rows, candidates, 1)
    rows = [row for block in blocks for row in block]
    seen = {tuple(sorted(terms.items())) for terms in candidates}
    widened = []
    for neighbors in parallel.ordered_map(kernel_neighbors, candidates, 1):
        for terms in neighbors:
            key = tuple(sorted(terms.items()))
            if key not in seen:
                seen.add(key)
                widened.append(terms)
    extra = [row for block in parallel.ordered_map(zero_tensor_rows, widened, 1) for row in block]
    points = parallel.ordered_map(normal_form_point, normal_form_alphas(), 1)
    points += [terms for block in parallel.ordered_map(kernel_neighbors, points, 1) for terms in block]
    normal_rows = [row for block in parallel.ordered_map(zero_tensor_rows, points, 1) for row in block]
    fresh = parallel.ordered_map(normal_form_point, normal_form_alphas((-2, 3)), 1)
    fresh += [terms for block in parallel.ordered_map(kernel_neighbors, fresh, 1) for terms in block]
    fresh_rows = [row for block in parallel.ordered_map(zero_tensor_rows, fresh, 1) for row in block]
    every = rows + extra + normal_rows + fresh_rows
    e16 = DIMENSION * 16
    return {
        "known_annihilator_rank": known_annihilator_rank(),
        "tensors_with_e16": sum(1 for row in every if any(row[e16 : e16 + DIMENSION]) or any(row[16::DIMENSION])),
        "fresh_zero_divisors": len(fresh),
        "fresh_rank_mod_p": tensor_rank(every),
        "normal_form_zero_divisors": len(points),
        "normal_form_rank_mod_p": tensor_rank(rows + extra + normal_rows),
        "pair_map_rank": pair_map_rank(),
        "zero_tensors": len(rows),
        "zero_divisors": sum(1 for block in blocks if block),
        "zero_tensor_rank_mod_p": tensor_rank(rows),
        "widened_zero_divisors": len(widened),
        "widened_zero_tensors": len(rows) + len(extra),
        "widened_rank_mod_p": tensor_rank(rows + extra),
    }


def scale_real(rows: Rows, left_factor: Fraction, right_factor: Fraction) -> Rows:
    """diag(left_factor, 1, ..., 1) rows diag(right_factor, 1, ..., 1)."""
    return [
        [value * (left_factor if i == 0 else 1) * (right_factor if j == 0 else 1) for j, value in enumerate(row)]
        for i, row in enumerate(rows)
    ]


def congruence_item(job: tuple[str, Fraction]) -> bool:
    """L^(t)_x = t D_t^-1 L_x D_t^-1 for a pure operand x."""
    name, t = job
    x = vector(OPERANDS[name][0])
    target = [[t * value for value in row] for row in scale_real(left(x, Fraction(1)), 1 / t, 1 / t)]
    return left(x, t) == target


def from_fmpq(matrix: fmpq_mat) -> Rows:
    return [
        [Fraction(int(matrix[i, j].p), int(matrix[i, j].q)) for j in range(matrix.ncols())]
        for i in range(matrix.nrows())
    ]


def pseudo_inverse(rows: Rows) -> Rows:
    """Moore-Penrose inverse (L^T L + K (K^T K)^-1 K^T)^-1 L^T, K a kernel frame of L."""
    frame = kernel_frame(rows)
    k = to_fmpq(transpose(frame))
    projector = k * (k.transpose() * k).inv() * k.transpose()
    l_matrix = to_fmpq(rows)
    return from_fmpq((l_matrix.transpose() * l_matrix + projector).inv() * l_matrix.transpose())


def second_order_item(t: Fraction) -> dict[str, Any]:
    """At the VB point: (L^(t))^+ = t^-1 D_t L^+ D_t, and each form K^T L^(t)_w (L^(t))^+ L^(t)_w K is t times A_5's."""
    base = vector(transitions.STRATA_POINTS[CONGRUENCE_POINT])
    frame = kernel_frame(left(base, Fraction(1)))
    plus_t, plus_1 = pseudo_inverse(left(base, t)), pseudo_inverse(left(base, Fraction(1)))
    target = [[value / t for value in row] for row in scale_real(plus_1, t, t)]
    scaled = []
    for w in range(1, DIMENSION):
        lw_t, lw_1 = left(unit(w), t), left(unit(w), Fraction(1))
        form_t = compression(frame, matmul(lw_t, matmul(plus_t, lw_t)))
        form_1 = compression(frame, matmul(lw_1, matmul(plus_1, lw_1)))
        scaled.append(form_t == [[t * value for value in row] for row in form_1])
    return {"pseudo_inverse_congruent": plus_t == target, "forms_scaled": sum(scaled), "forms": len(scaled)}


def q_expected_trace(index: int, diagonal: dict[int, Fraction]) -> Fraction:
    """2 + sum_k d_k^2 - d_i^2: columns 1 and e_i have norm 1, column e_j has norm d_(i xor j)^2."""
    total = sum((diagonal.get(k, Fraction(1)) ** 2 for k in range(1, DIMENSION)), Fraction(0))
    return 2 + total - diagonal.get(index, Fraction(1)) ** 2


def annihilated(row: list[int]) -> bool:
    """Every form of known_annihilator_rank vanishes on the tensor row (flattened at 32 i + j)."""
    pure = [[row[DIMENSION * i + j] for j in range(1, DIMENSION)] for i in range(1, DIMENSION)]
    if any(row[j] for j in range(DIMENSION)) or any(row[DIMENSION * i] for i in range(DIMENSION)):
        return False
    if sum(pure[i][i] for i in range(DIMENSION - 1)) != 0:
        return False
    for k in range(1, DIMENSION):
        total = 0
        for i in range(1, DIMENSION):
            for j in range(1, DIMENSION):
                if pure[i - 1][j - 1]:
                    total += int(cd_core.cd_multiply_exact(DIMENSION, unit(i), unit(j))[k]) * pure[i - 1][j - 1]
        if total:
            return False
    return not any(pure[15]) and not any(pure[i][15] for i in range(DIMENSION - 1))


def twist_residual(diagonal: dict[int, int]) -> int:
    """Nonzero entries of (T A_(e_i))^T + T A_(e_i) over all i for the diagonal T on the pure subspace."""
    size = DIMENSION - 1
    entries = [diagonal.get(a + 1, 1) for a in range(size)]
    count = 0
    for index in range(1, DIMENSION):
        a_matrix = cross_matrix(index)
        ta = [[entries[a] * a_matrix[a][b] for b in range(size)] for a in range(size)]
        count += sum(1 for a in range(size) for b in range(size) if ta[a][b] + ta[b][a])
    return count


def isotope_product(x: Vector, y: Vector) -> Vector:
    a, b = ISOTOPE_UNITS
    return list(
        cd_core.cd_multiply_exact(
            DIMENSION,
            cd_core.cd_multiply_exact(DIMENSION, x, unit(a)),
            cd_core.cd_multiply_exact(DIMENSION, unit(b), y),
        )
    )


def isotope_outside(terms: dict[int, int]) -> bool:
    """x o x leaves the span of the isotope unit e_b e_a and x."""
    a, b = ISOTOPE_UNITS
    identity = list(cd_core.cd_multiply_exact(DIMENSION, unit(b), unit(a)))
    x = vector(terms)
    return rank([identity, x, list(isotope_product(x, x))]) == 3


def derivation_rows(job: tuple[int, Fraction]) -> list[list[int]]:
    """Rows modulo SPAN_PRIME of D(e_i *_t e_j) - D(e_i) *_t e_j - e_i *_t D(e_j) = 0 for one i and every j, in the
    entries D[a][b] at position 32 a + b."""
    index, t = job
    table = [[product(unit(a), unit(b), t) for b in range(DIMENSION)] for a in range(DIMENSION)]
    rows = []
    for j in range(DIMENSION):
        for k in range(DIMENSION):
            row = [0] * (DIMENSION * DIMENSION)
            for c in range(DIMENSION):
                if table[index][j][c]:
                    row[k * DIMENSION + c] += modular(table[index][j][c], SPAN_PRIME)
            for a in range(DIMENSION):
                if table[a][j][k]:
                    row[a * DIMENSION + index] -= modular(table[a][j][k], SPAN_PRIME)
                if table[index][a][k]:
                    row[a * DIMENSION + j] -= modular(table[index][a][k], SPAN_PRIME)
            rows.append([value % SPAN_PRIME for value in row])
    return rows


def derivation_item() -> dict[str, int]:
    """Nullity modulo SPAN_PRIME of the derivation system of B_1 = A_5, of B_(1/2), and of both stacked."""
    size = DIMENSION * DIMENSION
    systems = {}
    for t in (Fraction(1), Fraction(1, 2)):
        blocks = parallel.ordered_map(derivation_rows, [(i, t) for i in range(DIMENSION)], 1)
        systems[t] = [row for block in blocks for row in block]

    def echelon(rows: list[list[int]]) -> list[list[int]]:
        """Nonzero rows of the reduced echelon form, reduced one block of 1,024 rows at a time to bound memory."""
        basis: list[list[int]] = []
        for start in range(0, len(rows), size):
            stack = basis + rows[start : start + size]
            reduced, rank_value = nmod_mat(len(stack), size, [v for row in stack for v in row], SPAN_PRIME).rref()
            basis = [[int(reduced[i, j]) for j in range(size)] for i in range(int(rank_value))]
        return basis

    one, half = echelon(systems[Fraction(1)]), echelon(systems[Fraction(1, 2)])
    return {"t=1": size - len(one), "t=1/2": size - len(half), "stacked": size - len(echelon(one + half))}


def isotope_item() -> dict[str, Any]:
    """Two-sided unit e_b e_a of the principal isotope, and the test elements whose square leaves <unit, x>."""
    a, b = ISOTOPE_UNITS
    identity = list(cd_core.cd_multiply_exact(DIMENSION, unit(b), unit(a)))
    two_sided = all(
        list(isotope_product(identity, unit(j))) == unit(j) == list(isotope_product(unit(j), identity))
        for j in range(DIMENSION)
    )
    tests = [{i: 1, j: 1} for i in range(DIMENSION) for j in range(i + 1, DIMENSION)]
    tests += [{1: 1, 4: 1, 8: 1}, {3: 1, 5: 1, 16: 1}]
    flags = parallel.ordered_map(isotope_outside, tests, 1)
    outside = ["+".join(f"e{i}" for i in sorted(terms)) for terms, flag in zip(tests, flags, strict=True) if flag]
    return {
        "unit": "".join(f"{'-' if v < 0 else ''}e{i}" for i, v in enumerate(identity) if v),
        "two_sided": two_sided,
        "tested": len(tests),
        "not_quadratic": len(outside),
        "first_not_quadratic": outside[:3],
    }


def build_result() -> dict[str, Any]:
    names = list(OPERANDS)
    kernels = dict(zip(names, parallel.ordered_map(kernel_item, names, 1), strict=True))
    degenerate = parallel.ordered_map(degenerate_item, list(range(1, DIMENSION)), 1)
    jobs = [(name, t, False) for name in PENCIL_POINTS for t in (Fraction(1), *TS)]
    jobs += [(name, Fraction(1, 2), True) for name in PENCIL_POINTS]
    compressions = parallel.ordered_map(compression_item, jobs, 1)
    gram_jobs = [(index, t) for t in (Fraction(1), *TS) for index in range(1, DIMENSION)]
    grams = parallel.ordered_map(gram_item, gram_jobs, 1)
    pure = [name for name in names if OPERANDS[name][0].get(0, 0) == 0]
    square_jobs = [(name, t) for name in pure for t in (Fraction(1), *TS)]
    squares = parallel.ordered_map(square_trace_item, square_jobs, 1)
    conjugation_jobs = [(t, sign) for t in TS for sign in (-1, 1)]
    conjugation = parallel.ordered_map(conjugation_item, conjugation_jobs, 1)
    complex_jobs = [(name, t) for name in COMPLEX_POINTS for t in COMPLEX_TS]
    complex_rows = parallel.ordered_map(complex_item, complex_jobs, 1)
    finite_jobs = [(p, q, s) for p in PRIMES for q in FINITE_PARAMETERS for s in FINITE_PARAMETERS]
    finite_rows = parallel.ordered_map(finite_field_item, finite_jobs, 1)
    e110 = [square_trace_item(("e1+e10", t)) for t in (Fraction(1, 2), Fraction(1), Fraction(2))]
    q_sections = {}
    for label, diagonal in (("q_family", Q_DIAGONAL), ("q_moving_family", Q_MOVING)):
        entries = tuple(sorted(diagonal.items()))
        q_kernels = parallel.ordered_map(q_kernel_item, [(name, entries) for name in names], 1)
        q_traces = parallel.ordered_map(q_gram_trace_item, [(index, entries) for index in range(1, DIMENSION)], 1)
        q_sections[label] = {
            "kernels": dict(zip(names, q_kernels, strict=True)),
            "pencil": q_pencil_item(diagonal),
            "gram_traces": {f"e{index}": value for index, value in zip(range(1, DIMENSION), q_traces, strict=True)},
        }
    congruence_jobs = [(name, t) for name in pure for t in TS]
    congruence = parallel.ordered_map(congruence_item, congruence_jobs, 1)
    second_order = parallel.ordered_map(second_order_item, list(TS), 1)
    result: dict[str, Any] = {
        "kernels": kernels,
        "degenerate_t0_left_nullity": sorted(set(degenerate)),
        "compressions": {
            f"{name} t={t}{' with e0' if adjoin else ''}": row
            for (name, t, adjoin), row in zip(jobs, compressions, strict=True)
        },
        "gram": {f"e{index} t={t}": row for (index, t), row in zip(gram_jobs, grams, strict=True)},
        "trace_square": {f"{name} t={t}": row for (name, t), row in zip(square_jobs, squares, strict=True)},
        "e1+e10_gram_traces": [row["gram_trace"] for row in e110],
        "conjugation_failures": {
            f"t={t} sign={sign:+d}": count for (t, sign), count in zip(conjugation_jobs, conjugation, strict=True)
        },
        "complex": {f"{name} t={t}": row for (name, t), row in zip(complex_jobs, complex_rows, strict=True)},
        "finite_field": {f"p={p} q={q} s={s}": n for (p, q, s), n in zip(finite_jobs, finite_rows, strict=True)},
        **q_sections,
        "twist_nullity_mod_p": twist_nullity(),
        "bilinear_span": bilinear_span_item(),
        "congruence": {f"{name} t={t}": ok for (name, t), ok in zip(congruence_jobs, congruence, strict=True)},
        "second_order": {f"t={t}": row for t, row in zip(TS, second_order, strict=True)},
        "isotope": isotope_item(),
        "derivations": derivation_item(),
    }
    result["prediction_held"] = predictions(result)
    return result


def predictions(result: dict[str, Any]) -> dict[str, bool]:
    kernels = result["kernels"]
    m1 = all(
        row["nullity"] == OPERANDS[name][1] and all(row["left_same"].values()) and all(row["right_same"].values())
        for name, row in kernels.items()
    )
    m3 = all(
        row["scaled"] and row["commutant"] == PENCIL_POINTS[key.split(" t=")[0]][1]
        for key, row in result["compressions"].items()
        if "with e0" not in key
    ) and not any(row["scaled"] for key, row in result["compressions"].items() if "with e0" in key)
    m4 = (
        all(
            Fraction(row["trace"]) == 2 + 30 * Fraction(key.split("t=")[1]) ** 2 and row["spectrum_one_twice_t2_thirty"]
            for key, row in result["gram"].items()
        )
        and all(
            Fraction(row["trace_square"]) == -(2 + 30 * Fraction(key.split("t=")[1]) ** 2) * Fraction(row["norm"])
            for key, row in result["trace_square"].items()
        )
        and result["e1+e10_gram_traces"] == ["19", "64", "244"]
    )
    m5 = all(count == 0 for key, count in result["conjugation_failures"].items() if "sign=-1" in key)
    complex_rows = result["complex"]
    m6 = complex_rows["e1+ie2 t=1/2"]["complex_nullity"] != complex_rows["e1+ie2 t=1"]["complex_nullity"]
    m7 = all(
        complex_rows[f"e1+ie2 t={t}"]["kernel_is_d_t_image"] and not complex_rows[f"e1+ie2 t={t}"]["same_kernel_as_t1"]
        for t in TS
    )
    m8 = complex_rows["1+ie1 t=1"]["complex_nullity"] == 16 and all(
        complex_rows[f"1+ie1 t={t}"]["complex_nullity"] == 1 for t in TS
    )
    m9 = all(
        n == finite_field_expected(Fraction(key.split(" q=")[1].split(" ")[0]), Fraction(key.split(" s=")[1]))
        for key, n in result["finite_field"].items()
    )
    q_rows, q_moving = result["q_family"], result["q_moving_family"]
    span = result["bilinear_span"]
    isotope = result["isotope"]

    def kernels_kept(section: dict[str, Any]) -> bool:
        return all(row["left_same"] and row["right_same"] for row in section["kernels"].values())

    def traces_match(section: dict[str, Any], diagonal: dict[int, Fraction]) -> bool:
        return all(
            Fraction(value) == q_expected_trace(int(key[1:]), diagonal) for key, value in section["gram_traces"].items()
        )

    def pencil_moves(section: dict[str, Any]) -> bool:
        return bool(section["pencil"]["non_proportional_units"]) and section["pencil"]["commutant"] != 4

    return {
        "M1": m1,
        "M2": result["degenerate_t0_left_nullity"] == [30],
        "M3": m3,
        "M4": m4,
        "M5": m5,
        "M6": m6,
        "M7": m7,
        "M8": m8,
        "M9": m9,
        "M10a": kernels_kept(q_rows),
        "M10b": pencil_moves(q_rows),
        "M10c": traces_match(q_rows, Q_DIAGONAL),
        "M11": result["twist_nullity_mod_p"] == 1,
        "M12a": span["pair_map_rank"] == 63,
        "M12b": span["zero_tensor_rank_mod_p"] == 961,
        "M13": complex_rows["1+ie1 t=-1"]["complex_nullity"] == 16,
        "M14": all(result["congruence"].values())
        and all(
            row["pseudo_inverse_congruent"] and row["forms_scaled"] == row["forms"]
            for row in result["second_order"].values()
        ),
        "M15": isotope["two_sided"] and isotope["not_quadratic"] > 0,
        "M16": kernels_kept(q_moving) and pencil_moves(q_moving) and traces_match(q_moving, Q_MOVING),
        "M17": span["widened_rank_mod_p"] == 961,
        "M18": span["normal_form_rank_mod_p"] == 961,
        "M19": span["tensors_with_e16"] == 0 and span["fresh_rank_mod_p"] == 868,
        "M20": result["derivations"] == {"t=1": 14, "t=1/2": 14, "stacked": 14},
    }


def expected_keys() -> dict[str, set[str]]:
    """The exact entries of every section of the record, so a truncated record fails validation."""
    ts = (Fraction(1), *TS)
    compressions = {f"{name} t={t}" for name in PENCIL_POINTS for t in ts}
    compressions |= {f"{name} t=1/2 with e0" for name in PENCIL_POINTS}
    pure = [name for name in OPERANDS if OPERANDS[name][0].get(0, 0) == 0]
    return {
        "kernels": set(OPERANDS),
        "compressions": compressions,
        "gram": {f"e{index} t={t}" for t in ts for index in range(1, DIMENSION)},
        "trace_square": {f"{name} t={t}" for name in pure for t in ts},
        "conjugation_failures": {f"t={t} sign={sign:+d}" for t in TS for sign in (-1, 1)},
        "complex": {f"{name} t={t}" for name in COMPLEX_POINTS for t in COMPLEX_TS},
        "congruence": {f"{name} t={t}" for name in pure for t in TS},
        "second_order": {f"t={t}" for t in TS},
        "finite_field": {f"p={p} q={q} s={s}" for p in PRIMES for q in FINITE_PARAMETERS for s in FINITE_PARAMETERS},
    }


TOP_KEYS = {
    "kernels",
    "degenerate_t0_left_nullity",
    "compressions",
    "gram",
    "trace_square",
    "e1+e10_gram_traces",
    "conjugation_failures",
    "complex",
    "finite_field",
    "q_family",
    "q_moving_family",
    "twist_nullity_mod_p",
    "bilinear_span",
    "congruence",
    "second_order",
    "isotope",
    "derivations",
    "prediction_held",
}
MOVING_UNITS = [1, 2, 3, 8, 9, 10, 11, 16, 17, 18, 19, 24, 25, 26, 27]
"""Imaginary units whose compression at e_1 + e_10 under Q_MOVING is no multiple of the A_5 compression."""
SPAN_COUNTS = {
    "pair_map_rank": 63,
    "known_annihilator_rank": 93,
    "tensors_with_e16": 0,
    "zero_divisors": 606,
    "zero_tensors": 5212,
    "zero_tensor_rank_mod_p": 824,
    "widened_zero_divisors": 595,
    "widened_zero_tensors": 9904,
    "widened_rank_mod_p": 868,
    "normal_form_zero_divisors": 2500,
    "normal_form_rank_mod_p": 868,
    "fresh_zero_divisors": 160,
    "fresh_rank_mod_p": 868,
}
"""The retained zero-pair sample: 868 = 961 - 93 is the span the known annihilator allows, reached at every stage after
the first."""
HELD = {
    "M1": True,
    "M2": True,
    "M3": True,
    "M4": True,
    "M5": True,
    "M6": False,
    "M7": True,
    "M8": True,
    "M9": True,
    "M10a": True,
    "M10b": False,
    "M10c": True,
    "M11": True,
    "M12a": True,
    "M12b": False,
    "M13": True,
    "M14": True,
    "M15": True,
    "M16": True,
    "M17": False,
    "M18": False,
    "M19": True,
    "M20": True,
}
"""The outcome of every prediction of predictions.md; M6, M10 (b), M12 (b), M17 and M18 failed."""


def validate(result: dict[str, Any]) -> None:
    require(set(result) == TOP_KEYS, "the record has exactly its top-level sections")
    for section, keys in expected_keys().items():
        require(set(result[section]) == keys, f"{section}: exactly the expected rows")
    for key, n in result["finite_field"].items():
        q, s = Fraction(key.split(" q=")[1].split(" ")[0]), Fraction(key.split(" s=")[1])
        require(n == finite_field_expected(q, s), f"{key}: nullity [q^2 = 1] + 15 [q^2 = s^2] modulo p")
    for name, row in result["kernels"].items():
        expected = OPERANDS[name][1]
        require(row["nullity"] == expected == row["right_nullity"], f"{name}: left and right nullity {expected}")
        require(all(row["left_same"].values()), f"{name}: ker L^(t) = ker L at every t of the record")
        require(all(row["right_same"].values()), f"{name}: ker R^(t) = ker R at every t of the record")
    require(result["degenerate_t0_left_nullity"] == [30], "t = 0: every imaginary unit has left nullity 30")
    for key, row in result["compressions"].items():
        name = key.split(" t=")[0]
        if "with e0" in key:
            require(not row["scaled"], f"{key}: with e_0 in the frame the compression is not t times the original")
            continue
        require(row["frame"] == 8 and row["scaled"], f"{key}: the compression is t times the original on the kernel")
        require(row["commutant"] == PENCIL_POINTS[name][1], f"{key}: commutant dimension {PENCIL_POINTS[name][1]}")
    for key, row in result["gram"].items():
        t = Fraction(key.split("t=")[1])
        require(Fraction(row["trace"]) == 2 + 30 * t**2, f"{key}: Gram trace 2 + 30 t^2")
        require(row["spectrum_one_twice_t2_thirty"], f"{key}: Gram spectrum 1 twice and t^2 thirty times")
        require(row["unit_norm"] == "1" and row["other_norms"] == [str(t**2)], f"{key}: |e_i *_t e_j|^2 = t^2")
    for key, row in result["trace_square"].items():
        t = Fraction(key.split("t=")[1])
        require(
            Fraction(row["trace_square"]) == -(2 + 30 * t**2) * Fraction(row["norm"]), f"{key}: trace of the square"
        )
    require(result["e1+e10_gram_traces"] == ["19", "64", "244"], "e_1 + e_10: Gram traces 19, 64, 244 at t = 1/2, 1, 2")
    for key, count in result["conjugation_failures"].items():
        if "sign=-1" in key:
            require(count == 0, f"{key}: conjugation maps B_t onto B_(-t)")
        else:
            require(count > 0, f"{key}: conjugation is no automorphism of B_t")
    for t in COMPLEX_TS:
        pure_row, unit_row = result["complex"][f"e1+ie2 t={t}"], result["complex"][f"1+ie1 t={t}"]
        require(pure_row["square_zero"], f"t = {t}: e_1 + i e_2 squares to zero in B_t")
        require(pure_row["complex_nullity"] == 16, f"t = {t}: e_1 + i e_2 has complex nullity 16")
        require(pure_row["kernel_is_d_t_image"], f"t = {t}: the complex kernel is D_t times the kernel at t = 1")
        require(pure_row["same_kernel_as_t1"] == (t == 1), f"t = {t}: the complex kernel at e_1 + i e_2 moves")
        expected = 1 + 15 * int(t * t == 1)
        require(unit_row["complex_nullity"] == expected, f"t = {t}: 1 + i e_1 has complex nullity {expected}")
    for label, diagonal, pencil in (
        ("q_family", Q_DIAGONAL, {"commutant": 4, "non_proportional_units": []}),
        ("q_moving_family", Q_MOVING, {"commutant": 1, "non_proportional_units": MOVING_UNITS}),
    ):
        section = result[label]
        require(set(section) == {"kernels", "pencil", "gram_traces"}, f"{label}: exactly its sections")
        require(set(section["kernels"]) == set(OPERANDS), f"{label}: one kernel row per operand")
        for name, row in section["kernels"].items():
            require(row["left_same"] and row["right_same"], f"{label} {name}: ker L^Q = ker L and ker R^Q = ker R")
        require(section["pencil"] == pencil, f"{label}: the compression pencil at e_1 + e_10 is {pencil}")
        require(set(section["gram_traces"]) == {f"e{i}" for i in range(1, DIMENSION)}, f"{label}: one trace per unit")
        for key, value in section["gram_traces"].items():
            require(Fraction(value) == q_expected_trace(int(key[1:]), diagonal), f"{label} {key}: Gram trace")
    require(result["twist_nullity_mod_p"] == 1, "the twist system has only the scalars")
    require(result["bilinear_span"] == SPAN_COUNTS, "the zero-pair sample has the retained counts and ranks")
    require(all(result["congruence"].values()), "L^(t)_x = t D_t^-1 L_x D_t^-1 for every pure operand")
    for key, row in result["second_order"].items():
        require(
            row == {"pseudo_inverse_congruent": True, "forms_scaled": 31, "forms": 31}, f"{key}: A5-681 forms scale"
        )
    require(
        result["isotope"]
        == {
            "unit": "-e3",
            "two_sided": True,
            "tested": 498,
            "not_quadratic": 250,
            "first_not_quadratic": ["e1+e12", "e1+e13", "e1+e14"],
        },
        "the principal isotope has the unit -e_3 and is not quadratic",
    )
    require(
        result["derivations"] == {"t=1": 14, "t=1/2": 14, "stacked": 14},
        "Der(B_(1/2)) = Der(A_5), of dimension 14 modulo SPAN_PRIME",
    )
    require(result["prediction_held"] == predictions(result) == HELD, "the outcomes of M1 to M20")


def self_test() -> None:
    """Each control holds on the record's input and fails on a mutant input."""
    x = vector({1: 1, 10: 1})
    require(same_kernel(left(x, Fraction(1)), left(x, Fraction(1, 2))), "kernel control: t = 1/2 keeps ker L")
    require(not same_kernel(left(x, Fraction(1)), left(x, Fraction(0))), "kernel control: t = 0 moves ker L")
    good = compression_item(("e1+e10", Fraction(1, 2), False))
    bad = compression_item(("e1+e10", Fraction(1, 2), True))
    require(good["scaled"] and not bad["scaled"], "compression control: e_0 in the frame breaks the scaling")
    require(conjugation_item((Fraction(1, 2), -1)) == 0 < conjugation_item((Fraction(1, 2), 1)), "conjugation control")
    half = left(unit(1), Fraction(1, 2))
    charpoly = to_fmpq(matmul(transpose(half), half)).charpoly()
    lam = fmpq_poly([0, 1])
    require(
        charpoly == (lam - 1) ** 2 * (lam - fmpq(1, 4)) ** 30 and charpoly != (lam - 1) ** 32,
        "Gram control: the t = 1/2 spectrum holds and the t = 1 spectrum fails",
    )
    OPERANDS["mutant e1+2e10"] = ({1: 1, 10: 2}, 8)
    try:
        mutant = kernel_item("mutant e1+2e10")["nullity"]
    finally:
        del OPERANDS["mutant e1+2e10"]
    require(kernel_item("e1+e10")["nullity"] == 8 and mutant == 0, "nullity control: e1 + 2 e10 has no kernel")
    require(
        finite_field_item((PRIMES[0], Fraction(1, 2), Fraction(1, 2))) == 15
        and finite_field_item((PRIMES[0], Fraction(1, 2), Fraction(2))) == 0,
        "finite-field control: x_(1/2) has nullity 15 in B_(1/2) and 0 in B_2",
    )
    y = vector({1: 1, 10: 1})
    unit_operand = vector({0: 1, 1: 1})
    indefinite = {10: Fraction(-1)}
    require(
        same_kernel(left(y, Fraction(1)), q_left(y, Q_MOVING))
        and same_kernel(left(unit_operand, Fraction(1)), q_left(unit_operand, Q_MOVING))
        and not same_kernel(left(y, Fraction(1)), q_left(y, indefinite))
        and not same_kernel(left(unit_operand, Fraction(1)), q_left(unit_operand, indefinite)),
        "Q control: a positive Q keeps the kernels of e_1 + e_10 and 1 + e_1, an indefinite Q moves both",
    )
    require(
        twist_residual({}) == 0 < twist_residual({1: 2}), "twist control: T = I solves the system, diag(2, 1, ...) not"
    )
    zero_rows = zero_tensor_rows({1: 1, 10: 1})
    mutant_row = [int(i == 1 and j == 2) for i in range(DIMENSION) for j in range(DIMENSION)]
    require(
        bool(zero_rows) and all(annihilated(row) for row in zero_rows) and not annihilated(mutant_row),
        "span control: the zero tensors of e_1 + e_10 satisfy every known form, e_1 (x) e_2 does not",
    )
    require(
        congruence_item(("e1+e10", Fraction(2)))
        and left(unit_operand, Fraction(2))
        != [
            [2 * v for v in row] for row in scale_real(left(unit_operand, Fraction(1)), Fraction(1, 2), Fraction(1, 2))
        ],
        "congruence control: it holds for the pure e_1 + e_10 and fails for 1 + e_1",
    )
    wrong_unit = unit(3)
    require(
        isotope_item()["two_sided"] and list(isotope_product(wrong_unit, unit(5))) != unit(5),
        "isotope control: e_2 e_1 is a two-sided unit, e_3 is none",
    )
    print("self-test: 11 controls pass")


def serialize(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=1, sort_keys=True) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--out", type=Path)
    group.add_argument("--check", type=Path)
    group.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    result = build_result()
    validate(result)
    text_out = serialize(result)
    if args.out:
        args.out.write_text(text_out)
        print(f"wrote {args.out}")
    else:
        require(args.check.read_text() == text_out, f"{args.check} matches its recomputation")
        print(f"{args.check} matches its recomputation")


if __name__ == "__main__":
    main()
