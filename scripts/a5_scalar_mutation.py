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
divisor 1 + i e_1 is recorded at each t; the positivity argument behind (1) reaches neither.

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
    **{f"W8 {name}": (terms, 8) for name, (terms, _) in transitions.W8_POINTS.items()},
    **{name: (terms, 16 if name.startswith("N") else 12) for name, terms in transitions.STRATA_POINTS.items()},
    "1+e1": ({0: 1, 1: 1}, 0),
    "2+e1+e10": ({0: 2, 1: 1, 10: 1}, 0),
    "3+e3+e20": ({0: 3, 3: 1, 20: 1}, 0),
}
"""Operand, expected nullity: the six two-term operands of the Fez kernel map, the four-term nullity-16 witness, the W8
points of the nullity-transition record, its VB and N+- points, and three operands with a nonzero real part."""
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
    complex_jobs = [(name, t) for name in COMPLEX_POINTS for t in (Fraction(1), *TS)]
    complex_rows = parallel.ordered_map(complex_item, complex_jobs, 1)
    finite_jobs = [(p, q, s) for p in PRIMES for q in FINITE_PARAMETERS for s in FINITE_PARAMETERS]
    finite_rows = parallel.ordered_map(finite_field_item, finite_jobs, 1)
    e110 = [square_trace_item(("e1+e10", t)) for t in (Fraction(1, 2), Fraction(1), Fraction(2))]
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
        "complex": {f"{name} t={t}" for name in COMPLEX_POINTS for t in ts},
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
    "prediction_held",
}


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
    for key, row in result["complex"].items():
        if key.startswith("e1+ie2"):
            require(row["square_zero"], f"{key}: e_1 + i e_2 squares to zero in B_t")
            require(row["kernel_is_d_t_image"], f"{key}: the complex kernel is D_t times the kernel at t = 1")
        require(0 <= row["complex_nullity"] <= DIMENSION, f"{key}: a complex nullity within the dimension")
    for t in TS:
        require(
            not result["complex"][f"e1+ie2 t={t}"]["same_kernel_as_t1"],
            f"t = {t}: the complex kernel at e_1 + i e_2 moves",
        )
        require(result["complex"][f"1+ie1 t={t}"]["complex_nullity"] == 1, f"t = {t}: 1 + i e_1 has complex nullity 1")
    require(result["complex"]["1+ie1 t=1"]["complex_nullity"] == 16, "t = 1: 1 + i e_1 has complex nullity 16")
    held = {"M1": True, "M2": True, "M3": True, "M4": True, "M5": True, "M6": False, "M7": True, "M8": True}
    held["M9"] = True
    require(result["prediction_held"] == predictions(result) == held, "M1 to M5 and M7 to M9 held; M6 failed")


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
    print("self-test: 6 controls pass")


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
