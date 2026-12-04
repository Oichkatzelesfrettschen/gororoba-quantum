"""Exact record of a clock readout of the spectrum of J_t = L^(t)_(e_1) in the scalar mutations B_t of A_5.

Claim. In B_t = (R^32, x *_t y = (xy + yx)/2 + t (xy - yx)/2) the left multiplication J_t by e_1 is skew, rotates the
plane <1, e_1> at rate 1 and the fifteen planes <e_(2m), e_(2m+1)> at rate t s_m, so the evolution exp(theta J_t)
moves a basis vector to its partner with probability sin^2(theta) on the first plane and sin^2(t theta) on the others.
docs/evidence/a5-spectral-clock/predictions.md states K1 to K13 with their falsifiers, written before the first run:
the rates, the transfer law, the reference phase pi/4 and its aliases, the two compiled forms (one multiplexed
rotation that takes t as an angle, and two evolutions of the t-free operators L_(e_1) and R_(e_1)), the sign and
twist controls, conjugation, and the zero divisor e_1 + e_10 as a generator. Every statement concerns the encoded
operator; no circuit is compiled.

Arithmetic. Python Fraction for the products, python-flint fmpq_mat for ranks, reduced echelon forms, products and
characteristic polynomials. A rotation enters as a rational point of the circle: exp(i theta) = w^4 with
w = (3 + 4i)/5, so a rotation by a quarter-integer multiple of theta is a power of w. The reference phase pi/4 enters
as exp(2 i theta) = i, and a delay ladder as integer phase units of pi/16. No random draw and no float enters.
Independent items map through parallel.ordered_map in input order.

    "$PYTHON" -B -W error scripts/a5_spectral_clock.py --out PATH
    "$PYTHON" -B -W error scripts/a5_spectral_clock.py --check PATH
    "$PYTHON" -B -W error scripts/a5_spectral_clock.py --self-test
"""

from __future__ import annotations

import argparse
import functools
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

from flint import fmpq, fmpq_mat, fmpq_poly

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import cd_core  # noqa: E402
import parallel  # noqa: E402

DIMENSION = 32
PLANES = DIMENSION // 2
Vector = list[Fraction]
Rows = list[list[Fraction]]
RATE_TS: tuple[Fraction, ...] = (Fraction(1, 2), Fraction(1), Fraction(2), Fraction(-3), Fraction(-1), Fraction(0))
"""The mutation parameters of K1, K2, K6 and K7; t = 1 is A_5 and t = 0 the commutative degeneration."""
NONZERO_TS: tuple[Fraction, ...] = (Fraction(1, 2), Fraction(1), Fraction(2), Fraction(-3))
SIGNED_TS: tuple[Fraction, ...] = (Fraction(1, 2), Fraction(2), Fraction(-3))
INTEGER_TS: tuple[int, ...] = (0, 1, 2, 3, -3, -1, 4, 5)
"""The integer parameters of K3, at which the reference phase pi/4 gives rational probabilities."""
W: tuple[Fraction, Fraction] = (Fraction(3, 5), Fraction(4, 5))
"""w = (3 + 4i)/5; exp(i theta) = w^4 defines the evolution angle of the exact checks."""
SIGN_FLIPS: dict[str, frozenset[tuple[int, int]]] = {
    "a5": frozenset(),
    "far": frozenset({(2, 4), (4, 2)}),
    "orient": frozenset({(1, 2), (2, 1), (1, 3), (3, 1)}),
    "single": frozenset({(1, 2)}),
}
"""Sign tables: cd_core, and three mutants that reverse the listed ordered products e_p e_q."""
TWISTS: dict[str, dict[int, Fraction]] = {
    "q1": {2: Fraction(7, 5), 3: Fraction(1, 5)},
    "qind": {10: Fraction(-1)},
}
"""Diagonal twists of the antisymmetric part, as in the twist-moment record: q1 definite, qind indefinite."""
ZERO_DIVISORS: dict[str, dict[int, int]] = {
    "e1+e26": {1: 1, 26: 1},
    "e1+e10": {1: 1, 10: 1},
    "e3+e20": {3: 1, 20: 1},
    "e1-e10+e18+e25": {1: 1, 10: -1, 18: 1, 25: 1},
}
ZERO_DIVISOR_NULLITY: dict[str, int] = {"e1+e26": 4, "e1+e10": 8, "e3+e20": 12, "e1-e10+e18+e25": 16}
GENERATORS: dict[str, dict[int, int]] = {"e1+e10": {1: 1, 10: 1}, "e1+e9": {1: 1, 9: 1}}
"""The two operands of the photonic record with herald probability 1/2 on every basis input: nullity 8 and 0."""
ALIAS_GRID: tuple[Fraction, ...] = tuple(Fraction(n, 2) for n in range(-16, 16))
"""The half-integer grid -8 <= t < 8 of K4."""
LADDERS: dict[str, tuple[int, ...]] = {"pi/4": (4,), "pi/8,pi/4": (2, 4), "pi/16,pi/8,pi/4": (1, 2, 4)}
"""Delay ladders of K4; a delay theta = k pi/16 gives the phase 2 t theta = (2t) k pi/16, read modulo 32 units."""
PHASE_PERIOD = 32
GAIN_JOBS: tuple[tuple[Fraction, Fraction, Fraction], ...] = tuple(
    (t, eps_l, eps_r)
    for t in RATE_TS
    for eps_l in (Fraction(0), Fraction(1, 10), Fraction(-1, 7))
    for eps_r in (Fraction(0), Fraction(1, 20), Fraction(1, 3))
)
"""The grid of the gain-law identity: every t of RATE_TS with nine pairs of relative gains."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"a5_spectral_clock: {message}")


def label(value: Fraction | int) -> str:
    return str(value)


def unit(index: int) -> Vector:
    return [Fraction(int(k == index)) for k in range(DIMENSION)]


def vector(terms: dict[int, int]) -> Vector:
    out = [Fraction(0)] * DIMENSION
    for index, value in terms.items():
        out[index] = Fraction(value)
    return out


@functools.cache
def sign_table(table: str) -> tuple[tuple[int, ...], ...]:
    flips = SIGN_FLIPS[table]
    return tuple(
        tuple(cd_core.cd_sign(DIMENSION, p, q) * (-1 if (p, q) in flips else 1) for q in range(DIMENSION))
        for p in range(DIMENSION)
    )


def base_product(table: str, x: Vector, y: Vector) -> Vector:
    signs = sign_table(table)
    out = [Fraction(0)] * DIMENSION
    for p, xp in enumerate(x):
        if xp:
            for q, yq in enumerate(y):
                if yq:
                    out[p ^ q] += signs[p][q] * xp * yq
    return out


def product(kind: str, t: Fraction, x: Vector, y: Vector) -> Vector:
    """x *_t y on the sign table of kind, or the twisted product of kind (a key of TWISTS) on cd_core, where t = 1."""
    table = "a5" if kind in TWISTS else kind
    xy, yx = base_product(table, x, y), base_product(table, y, x)
    symmetric = [(a + b) / 2 for a, b in zip(xy, yx, strict=True)]
    anti = [(a - b) / 2 for a, b in zip(xy, yx, strict=True)]
    if kind in TWISTS:
        require(t == 1, "a twist takes t = 1")
        diagonal = TWISTS[kind]
        anti = [anti[0], *(diagonal.get(k, Fraction(1)) * anti[k] for k in range(1, DIMENSION))]
    else:
        anti = [t * value for value in anti]
    return [s + a for s, a in zip(symmetric, anti, strict=True)]


def left(kind: str, t: Fraction, x: Vector) -> Rows:
    columns = [product(kind, t, x, unit(q)) for q in range(DIMENSION)]
    return [[columns[q][row] for q in range(DIMENSION)] for row in range(DIMENSION)]


def right(kind: str, t: Fraction, x: Vector) -> Rows:
    columns = [product(kind, t, unit(q), x) for q in range(DIMENSION)]
    return [[columns[q][row] for q in range(DIMENSION)] for row in range(DIMENSION)]


def mat(rows: Rows) -> fmpq_mat:
    return fmpq_mat(len(rows), len(rows[0]), [fmpq(v.numerator, v.denominator) for row in rows for v in row])


def fraction(value: Any) -> Fraction:
    return Fraction(int(value.p), int(value.q))


def rows_of(matrix: fmpq_mat) -> Rows:
    return [[fraction(matrix[r, c]) for c in range(matrix.ncols())] for r in range(matrix.nrows())]


def identity() -> Rows:
    return [[Fraction(int(r == c)) for c in range(DIMENSION)] for r in range(DIMENSION)]


def is_skew(rows: Rows) -> bool:
    return all(rows[r][c] == -rows[c][r] for r in range(DIMENSION) for c in range(DIMENSION))


def off_plane(rows: Rows) -> int:
    """Nonzero entries outside the antidiagonals of the 2 x 2 blocks of the planes <e_(2m), e_(2m+1)>."""
    return sum(1 for r in range(DIMENSION) for c in range(DIMENSION) if rows[r][c] and (r >> 1 != c >> 1 or r == c))


def forward(rows: Rows) -> list[Fraction]:
    """The coefficient of e_(2m+1) in the image of e_(2m), per plane."""
    return [rows[2 * m + 1][2 * m] for m in range(PLANES)]


def backward(rows: Rows) -> list[Fraction]:
    """The coefficient of e_(2m) in the image of e_(2m+1), per plane."""
    return [rows[2 * m][2 * m + 1] for m in range(PLANES)]


def plane_signs() -> list[int]:
    """s_m = cd_sign(1, 2m): e_1 e_(2m) = s_m e_(2m+1)."""
    return [cd_core.cd_sign(DIMENSION, 1, 2 * m) for m in range(PLANES)]


def charpoly(rows: Rows) -> fmpq_poly:
    return mat(rows).charpoly()


def quadratic(constant: Fraction) -> fmpq_poly:
    """x^2 + constant."""
    return fmpq_poly([fmpq(constant.numerator, constant.denominator), 0, 1])


def monomial(power: int) -> fmpq_poly:
    return fmpq_poly([0] * power + [1])


def reduced(rows: Rows) -> list[Any]:
    """The entries of the reduced row echelon form, which determines the kernel as a subspace."""
    return list(mat(rows).rref()[0].entries())


def nullity(rows: Rows) -> int:
    return len(rows[0]) - int(mat(rows).rank())


def w_power(exponent: int) -> tuple[Fraction, Fraction]:
    """(cos, sin) of exponent times the argument of w."""
    c, s = Fraction(1), Fraction(0)
    for _ in range(abs(exponent)):
        c, s = c * W[0] - s * W[1], c * W[1] + s * W[0]
    return (c, s) if exponent >= 0 else (c, -s)


def exponent(value: Fraction) -> int:
    require(value.denominator == 1, f"the rotation exponent {value} is an integer")
    return value.numerator


def rotation(exponents: list[int]) -> Rows:
    """The block rotation that turns the plane m by exponents[m] times the argument of w."""
    rows = [[Fraction(0)] * DIMENSION for _ in range(DIMENSION)]
    for m, k in enumerate(exponents):
        c, s = w_power(k)
        rows[2 * m][2 * m], rows[2 * m + 1][2 * m] = c, s
        rows[2 * m][2 * m + 1], rows[2 * m + 1][2 * m + 1] = -s, c
    return rows


def times(a: Rows, b: Rows) -> Rows:
    return rows_of(mat(a) * mat(b))


def transpose(a: Rows) -> Rows:
    return [[a[c][r] for c in range(DIMENSION)] for r in range(DIMENSION)]


def rate_item(job: tuple[str, Fraction]) -> dict[str, Any]:
    """K1 and K5 for one product and one t: skewness, support and plane coefficients of the left table of e_1."""
    kind, t = job
    rows = left(kind, t, unit(1))
    return {
        "skew": is_skew(rows),
        "off_plane": off_plane(rows),
        "forward": [label(v) for v in forward(rows)],
        "backward": [label(v) for v in backward(rows)],
    }


def evolution(t: Fraction) -> Rows:
    """U_t(theta) at exp(i theta) = w^4, from the plane rates of J_t."""
    return rotation([exponent(4 * rate) for rate in forward(left("a5", t, unit(1)))])


def evolution_item(t: Fraction) -> dict[str, Any]:
    """K2 at one t: the squares of J_t per plane, the exact evolution and its transfer, contrast and quadrature."""
    j = left("a5", t, unit(1))
    rates = forward(j)
    square = times(j, j)
    u = evolution(t)
    signs = plane_signs()
    transfer = [u[2 * m + 1][2 * m] ** 2 for m in range(PLANES)]
    contrast = [u[2 * m][2 * m] ** 2 - u[2 * m + 1][2 * m] ** 2 for m in range(PLANES)]
    quadrature = [2 * u[2 * m][2 * m] * u[2 * m + 1][2 * m] for m in range(PLANES)]
    signed = [signs[m] * quadrature[m] for m in range(PLANES)]
    return {
        "square_is_block_scalar": square
        == [[-(rates[r >> 1] ** 2) * int(r == c) for c in range(DIMENSION)] for r in range(DIMENSION)],
        "squares": [label(square[2 * m][2 * m]) for m in range(PLANES)],
        "orthogonal": times(transpose(u), u) == identity(),
        "commutes_with_generator": times(u, j) == times(j, u),
        "group_law": times(u, u) == rotation([exponent(8 * rate) for rate in rates]),
        "reference_transfer": label(transfer[0]),
        "ordinary_transfer": label(transfer[1]),
        "ordinary_contrast": label(contrast[1]),
        "ordinary_quadrature_times_sign": label(signed[1]),
        "ordinary_uniform": len(set(transfer[1:])) == 1 and len(set(contrast[1:])) == 1 and len(set(signed[1:])) == 1,
    }


def reference_phase(t: int) -> dict[str, str]:
    """K3 and K4 at theta = pi/4 and an integer t, from the plane rates of J_t.

    A plane of rate r turns by r pi/4, so exp(2 i r theta) = i^r gives its contrast and quadrature.
    """
    quarter_turns = ((1, 0), (0, 1), (-1, 0), (0, -1))
    rates = forward(left("a5", Fraction(t), unit(1)))
    reference, _ = quarter_turns[exponent(rates[0]) % 4]
    contrast, quadrature = quarter_turns[exponent(plane_signs()[1] * rates[1]) % 4]
    return {
        "reference_transfer": label(Fraction(1 - reference, 2)),
        "ordinary_transfer": label(Fraction(1 - contrast, 2)),
        "ordinary_contrast": label(contrast),
        "ordinary_quadrature_times_sign": label(quadrature),
    }


def alias_set(delays: tuple[int, ...], target: Fraction = Fraction(1)) -> list[str]:
    """K4: the t of ALIAS_GRID whose phase 2 t theta equals that of target, modulo 2 pi, at every delay."""
    return [
        label(t)
        for t in ALIAS_GRID
        if all((exponent(2 * t) * k - exponent(2 * target) * k) % PHASE_PERIOD == 0 for k in delays)
    ]


def angle_tables(t: Fraction) -> dict[str, list[str]]:
    """K5 and K6: rotation angles of register qubit 0 per selector value m, in units of theta.

    direct is the one multiplexed rotation exp(theta J_t); left and right are the two evolutions
    exp(theta (1 + t)/2 L_(e_1)) and exp(theta (1 - t)/2 R_(e_1)).
    """
    l_rates = forward(left("a5", Fraction(1), unit(1)))
    r_rates = forward(right("a5", Fraction(1), unit(1)))
    return {
        "direct": [label(2 * rate) for rate in forward(left("a5", t, unit(1)))],
        "left": [label((1 + t) * rate) for rate in l_rates],
        "right": [label((1 - t) * rate) for rate in r_rates],
    }


def left_right_item(job: tuple[str, Fraction]) -> dict[str, Any]:
    """K6 at one t: J_t of the product of kind against the combination of the A_5 operators, and the two evolutions."""
    kind, t = job
    l_rows, r_rows = left("a5", Fraction(1), unit(1)), right("a5", Fraction(1), unit(1))
    combination = [
        [(1 + t) / 2 * a + (1 - t) / 2 * b for a, b in zip(row_l, row_r, strict=True)]
        for row_l, row_r in zip(l_rows, r_rows, strict=True)
    ]
    l_rates, r_rates = forward(l_rows), forward(r_rows)
    u_left = rotation([exponent(2 * (1 + t) * rate) for rate in l_rates])
    u_right = rotation([exponent(2 * (1 - t) * rate) for rate in r_rates])
    mutated = [-rate if m == 1 else rate for m, rate in enumerate(r_rates)]
    u_mutated = rotation([exponent(2 * (1 - t) * rate) for rate in mutated])
    target = evolution(t)
    return {
        "generator_is_combination": left(kind, t, unit(1)) == combination,
        "product_equals_evolution": times(u_left, u_right) == target,
        "mutated_right_differs": times(u_left, u_mutated) != target,
    }


def gain_law_holds(job: tuple[Fraction, Fraction, Fraction]) -> bool:
    """The phase ratio of the left and right evolutions under relative gains 1 + eps_l and 1 + eps_r.

    The reference and ordinary rates are (1 + t)(1 + eps_l)/2 +- (1 - t)(1 + eps_r)/2, and their ratio differs from t
    by (1 - t^2)(eps_l - eps_r) / (2 + (1 + t) eps_l + (1 - t) eps_r).
    """
    t, eps_l, eps_r = job
    shift = (1 - t * t) * (eps_l - eps_r) / (2 + (1 + t) * eps_l + (1 - t) * eps_r)
    return phase_ratio(job) - t == shift


def phase_ratio(job: tuple[Fraction, Fraction, Fraction]) -> Fraction:
    """The ordinary rate over the reference rate of the two evolutions at one t and one pair of relative gains."""
    t, eps_l, eps_r = job
    reference = ((1 + t) * (1 + eps_l) + (1 - t) * (1 + eps_r)) / 2
    ordinary = ((1 + t) * (1 + eps_l) - (1 - t) * (1 + eps_r)) / 2
    return ordinary / reference


def quarter_turn_echo(name: str) -> dict[str, Any]:
    """C = L_a L_b L_a^T L_b^T in A_5 (t = 1) for a = e_1 and the second unit b of the operand named.

    L_a and L_b are skew with square -1, so exp((pi/2) L) = L, C is the echo of four quarter turns and
    C = (L_a L_b)^2: +1 on a vector where the two commute and -1 where they anticommute.
    """
    second = max(GENERATORS[name])
    l_a, l_b = left("a5", Fraction(1), unit(1)), left("a5", Fraction(1), unit(second))
    product = times(l_a, l_b)
    echo = times(product, times(transpose(l_a), transpose(l_b)))
    diagonal = all(not echo[r][c] for r in range(DIMENSION) for c in range(DIMENSION) if r != c)
    return {
        "diagonal": diagonal,
        "equals_square_of_product": echo == times(product, product),
        "plus_one": [j for j in range(DIMENSION) if echo[j][j] == 1],
    }


def left_right_structure() -> dict[str, Any]:
    """K6: the t-free operators L_(e_1) and R_(e_1) of A_5."""
    l_rows, r_rows = left("a5", Fraction(1), unit(1)), right("a5", Fraction(1), unit(1))
    l_rates, r_rates = forward(l_rows), forward(r_rows)
    unit_spectrum = quadratic(Fraction(1)) ** PLANES
    return {
        "commute": times(l_rows, r_rows) == times(r_rows, l_rows),
        "both_skew_on_planes": is_skew(l_rows) and is_skew(r_rows) and off_plane(l_rows) == 0 == off_plane(r_rows),
        "right_equals_left_on_reference": r_rates[0] == l_rates[0] == 1,
        "right_equals_minus_left_elsewhere": all(r_rates[m] == -l_rates[m] for m in range(1, PLANES)),
        "both_spectra_unit": charpoly(l_rows) == unit_spectrum and charpoly(r_rows) == unit_spectrum,
    }


def single_flip_item(t: Fraction) -> dict[str, Any]:
    """K8 (b): the left table of e_1 with e_1 e_2 alone reversed."""
    rows = left("single", t, unit(1))
    expected = quadratic(Fraction(1)) * quadratic(t * t) ** (PLANES - 2) * quadratic(-t)
    return {"skew": is_skew(rows), "charpoly_matches": charpoly(rows) == expected}


def kernel_item(job: tuple[str, Fraction]) -> dict[str, Any]:
    """K9: the left and right kernels of one zero divisor in B_t against those in A_5, as subspaces."""
    name, t = job
    x = vector(ZERO_DIVISORS[name])
    one = Fraction(1)
    return {
        "nullity": nullity(left("a5", one, x)),
        "left_equal": reduced(left("a5", t, x)) == reduced(left("a5", one, x)),
        "right_equal": reduced(right("a5", t, x)) == reduced(right("a5", one, x)),
    }


def twist_item(name: str) -> dict[str, Any]:
    """K10: the left table of e_1 in one twist, on the plane of its twisted unit."""
    rows = left(name, Fraction(1), unit(1))
    plane = min(TWISTS[name]) >> 1
    block_square = rows[2 * plane][2 * plane + 1] * rows[2 * plane + 1][2 * plane]
    expected = quadratic(Fraction(1)) ** (PLANES - 1) * quadratic(-block_square)
    return {
        "skew": is_skew(rows),
        "off_plane": off_plane(rows),
        "plane": plane,
        "forward": label(rows[2 * plane + 1][2 * plane]),
        "backward": label(rows[2 * plane][2 * plane + 1]),
        "square": label(block_square),
        "charpoly_matches": charpoly(rows) == expected,
        "gram_trace": label(sum((v * v for row in rows for v in row), Fraction(0))),
    }


def conjugation_holds(job: tuple[Fraction, int]) -> bool:
    """K11: J_(-t) = sign C J_t C entrywise, C the conjugation; the prediction is sign = -1."""
    t, sign = job
    j, mirrored = left("a5", t, unit(1)), left("a5", -t, unit(1))
    flip = [1, *([-1] * (DIMENSION - 1))]
    return all(mirrored[r][c] == sign * flip[r] * flip[c] * j[r][c] for r in range(DIMENSION) for c in range(DIMENSION))


def generator_polynomial(name: str, t: Fraction) -> fmpq_poly:
    """K12: the predicted characteristic polynomial of L^(t)_u."""
    if name == "e1+e10":
        return monomial(8) * quadratic(Fraction(2)) * quadratic(2 * t * t) ** 7 * quadratic(4 * t * t) ** 4
    return quadratic(Fraction(2)) * quadratic(2 * t * t) ** 15


def generator_item(job: tuple[str, Fraction, str]) -> dict[str, Any]:
    """K12: L^(t)_u for a two-term u against the polynomial predicted for the operand named last."""
    name, t, predicted = job
    x = vector(GENERATORS[name])
    rows = left("a5", t, x)
    return {
        "skew": is_skew(rows),
        "charpoly_matches": charpoly(rows) == generator_polynomial(predicted, t),
        "kernel_equals_unit": reduced(rows) == reduced(left("a5", Fraction(1), x)),
    }


def basis_weights(name: str) -> dict[str, Any]:
    """K13: spectral weights of the basis inputs under G = L_u^T L_u in A_5, and the survival series through theta^4."""
    rows = mat(left("a5", Fraction(1), vector(GENERATORS[name])))
    gram = rows.transpose() * rows
    one = mat(identity())
    annihilated = (gram * (gram - 2 * one) * (gram - 4 * one)).rank() == 0
    projectors = {
        0: (gram - 2 * one) * (gram - 4 * one) / 8,
        2: gram * (gram - 4 * one) / -4,
        4: gram * (gram - 2 * one) / 8,
    }
    classes: dict[str, list[int]] = {}
    moments: set[Fraction] = set()
    quartic: dict[str, str] = {}
    for j in range(DIMENSION):
        weights = {g: fraction(p[j, j]) for g, p in projectors.items()}
        key = ",".join(label(weights[g]) for g in (0, 2, 4))
        classes.setdefault(key, []).append(j)
        first = sum((g * w for g, w in weights.items()), Fraction(0))
        second = sum((g * g * w for g, w in weights.items()), Fraction(0))
        moments.add(first)
        # |sum_g w_g cos(sqrt(g) theta)|^2 = 1 - first theta^2 + (first^2 / 4 + second / 12) theta^4 + ...
        quartic[key] = label(first * first / 4 + second / 12)
    return {
        "gram_annihilated_by_x(x-2)(x-4)": annihilated,
        "projectors_resolve_identity": (projectors[0] + projectors[2] + projectors[4] - one).rank() == 0,
        "weight_classes": classes,
        "first_moments": sorted(label(m) for m in moments),
        "theta4_coefficient": quartic,
    }


def keys_of(*axes: tuple[Any, ...]) -> set[str]:
    out = {""}
    for axis in axes:
        out = {f"{prefix} {label(v)}".strip() for prefix in out for v in axis}
    return out


def build_result() -> dict[str, Any]:
    require(
        all(
            base_product("a5", unit(p), unit(q)) == list(cd_core.cd_multiply_exact(DIMENSION, unit(p), unit(q)))
            for p in range(DIMENSION)
            for q in range(DIMENSION)
        ),
        "the sign table reproduces cd_multiply_exact on every basis pair",
    )
    rate_jobs = [(kind, t) for kind in ("a5", "far", "orient") for t in RATE_TS]
    rates = parallel.ordered_map(rate_item, rate_jobs, min_items=2)
    by_rate = {f"{kind} {label(t)}": row for (kind, t), row in zip(rate_jobs, rates, strict=True)}
    evolutions = parallel.ordered_map(evolution_item, list(RATE_TS), min_items=2)
    lr_jobs = [("a5", t) for t in RATE_TS]
    left_right = parallel.ordered_map(left_right_item, lr_jobs, min_items=2)
    kernel_jobs = [(name, Fraction(2)) for name in ZERO_DIVISORS]
    kernels = parallel.ordered_map(kernel_item, kernel_jobs, min_items=2)
    generator_jobs = [(name, t, name) for name in GENERATORS for t in NONZERO_TS]
    generators = parallel.ordered_map(generator_item, generator_jobs, min_items=2)
    far_differs = product("far", Fraction(1), unit(2), unit(4)) != product("a5", Fraction(1), unit(2), unit(4))
    names = list(GENERATORS)
    single_flips = parallel.ordered_map(single_flip_item, list(NONZERO_TS), min_items=2)
    twists = parallel.ordered_map(twist_item, list(TWISTS), min_items=2)
    conjugations = parallel.ordered_map(conjugation_holds, [(t, -1) for t in SIGNED_TS], min_items=2)
    weights = parallel.ordered_map(basis_weights, names, min_items=2)
    echoes = parallel.ordered_map(quarter_turn_echo, names, min_items=2)
    return {
        "schema": "a5-spectral-clock-v1",
        "plane_signs": plane_signs(),
        "k1_rates": {label(t): by_rate[f"a5 {label(t)}"] for t in RATE_TS},
        "k2_evolution": {label(t): row for t, row in zip(RATE_TS, evolutions, strict=True)},
        "k3_reference_phase": {label(t): reference_phase(t) for t in INTEGER_TS},
        "k4_alias_sets": {name: alias_set(delays) for name, delays in LADDERS.items()},
        "k5_angle_tables": {label(t): angle_tables(t) for t in RATE_TS},
        "k6_left_right_structure": left_right_structure(),
        "k6_left_right": {label(t): row for t, row in zip(RATE_TS, left_right, strict=True)},
        "k7_far_mutant": {
            "product_differs_at_e2_e4": far_differs,
            "same_generator": {label(t): by_rate[f"far {label(t)}"] == by_rate[f"a5 {label(t)}"] for t in RATE_TS},
        },
        "k8_orientation_mutant": {label(t): by_rate[f"orient {label(t)}"] for t in RATE_TS},
        "k8_single_flip": {label(t): row for t, row in zip(NONZERO_TS, single_flips, strict=True)},
        "k9_kernels_b2_against_a5": {name: row for (name, _), row in zip(kernel_jobs, kernels, strict=True)},
        "k10_twists": dict(zip(TWISTS, twists, strict=True)),
        "k11_conjugation": {label(t): holds for t, holds in zip(SIGNED_TS, conjugations, strict=True)},
        "k12_generators": {
            f"{name} {label(t)}": row for (name, t, _), row in zip(generator_jobs, generators, strict=True)
        },
        "k13_basis_inputs": dict(zip(names, weights, strict=True)),
        "two_evolution_gain_law": {
            "cases": len(GAIN_JOBS),
            "holds": all(gain_law_holds(job) for job in GAIN_JOBS),
            "null_arm_ratio_at_t0": label(phase_ratio((Fraction(0), Fraction(1, 10), Fraction(1, 20)))),
        },
        "quarter_turn_echo": dict(zip(names, echoes, strict=True)),
    }


def validate(result: dict[str, Any]) -> None:
    """Every prediction K1 to K13 against the record; a failed prediction ends the run."""
    signs = result["plane_signs"]
    require(signs == plane_signs() and signs[0] == 1 and set(signs) <= {1, -1}, "K1: the plane signs s_m")
    require(set(result["k1_rates"]) == keys_of(RATE_TS), "K1: every t")
    for t in RATE_TS:
        row = result["k1_rates"][label(t)]
        expected = [Fraction(1), *(t * s for s in signs[1:])]
        require(row["skew"] and row["off_plane"] == 0, f"K1: J_t skew on the planes at t={t}")
        require([Fraction(v) for v in row["forward"]] == expected, f"K1: rates 1 and t s_m at t={t}")
        require([Fraction(v) for v in row["backward"]] == [-v for v in expected], f"K1: the reverse entries at t={t}")
        require(result["k5_angle_tables"][label(t)]["direct"] == [label(2 * v) for v in expected], f"K5: direct, t={t}")
        tables = result["k5_angle_tables"][label(t)]
        require(tables["left"] == [label((1 + t) * s) for s in signs], f"K6: the left angle table at t={t}")
        require(
            tables["right"] == [label((1 - t) * (s if m == 0 else -s)) for m, s in enumerate(signs)],
            f"K6: the right angle table at t={t}",
        )
    require(set(result["k2_evolution"]) == keys_of(RATE_TS), "K2: every t")
    for t in RATE_TS:
        row = result["k2_evolution"][label(t)]
        require(row["square_is_block_scalar"], f"K2: J_t^2 scalar on each plane at t={t}")
        require(row["squares"] == [label(-1), *([label(-t * t)] * (PLANES - 1))], f"K2: squares -1 and -t^2 at t={t}")
        require(row["orthogonal"] and row["commutes_with_generator"] and row["group_law"], f"K2: evolution at t={t}")
        require(Fraction(row["reference_transfer"]) == w_power(4)[1] ** 2, f"K2: sin^2(theta) at t={t}")
        require(Fraction(row["ordinary_transfer"]) == w_power(exponent(4 * t))[1] ** 2, f"K2: sin^2(t theta), t={t}")
        require(Fraction(row["ordinary_contrast"]) == w_power(exponent(8 * t))[0], f"K2: cos(2 t theta) at t={t}")
        require(
            Fraction(row["ordinary_quadrature_times_sign"]) == w_power(exponent(8 * t))[1],
            f"K2: s_m Q_m = sin(2 t theta) at t={t}",
        )
        require(row["ordinary_uniform"], f"K2: the fifteen ordinary planes agree at t={t}")
    phase = result["k3_reference_phase"]
    require(set(phase) == {label(t) for t in INTEGER_TS}, "K3: every integer t")
    pairs = {t: (phase[label(t)]["reference_transfer"], phase[label(t)]["ordinary_transfer"]) for t in INTEGER_TS}
    require(pairs[1] == ("1/2", "1/2") and pairs[2] == ("1/2", "1") and pairs[0] == ("1/2", "0"), "K3: the pairs")
    readout = {
        t: (phase[label(t)]["ordinary_contrast"], phase[label(t)]["ordinary_quadrature_times_sign"]) for t in INTEGER_TS
    }
    require(readout[1] == ("0", "1") == readout[-3] == readout[5], "K4: t = -3 and t = 5 read as t = 1 at pi/4")
    require(readout[-1] == ("0", "-1") == readout[3], "K4: t = 3 reads as t = -1 at pi/4")
    require(
        result["k4_alias_sets"] == {"pi/4": ["-7", "-3", "1", "5"], "pi/8,pi/4": ["-7", "1"], "pi/16,pi/8,pi/4": ["1"]},
        "K4: the alias sets of t = 1",
    )
    require(all(result["k6_left_right_structure"].values()), "K6: L_(e_1) and R_(e_1)")
    require(len(result["k6_left_right_structure"]) == 5, "K6: the five structure checks")
    require(set(result["k6_left_right"]) == keys_of(RATE_TS), "K6: every t")
    for t in RATE_TS:
        row = result["k6_left_right"][label(t)]
        require(row["generator_is_combination"] and row["product_equals_evolution"], f"K6: the two evolutions, t={t}")
        require(row["mutated_right_differs"] == (t != 1), f"K6: a reversed right rate changes the product, t={t}")
    far = result["k7_far_mutant"]
    require(far["product_differs_at_e2_e4"], "K7: the far mutant is another product")
    require(set(far["same_generator"]) == keys_of(RATE_TS) and all(far["same_generator"].values()), "K7: J_t unchanged")
    require(set(result["k8_orientation_mutant"]) == keys_of(RATE_TS), "K8: every t")
    for t in RATE_TS:
        base, mutant = result["k1_rates"][label(t)], result["k8_orientation_mutant"][label(t)]
        flipped = [label(-Fraction(v)) if m == 1 else v for m, v in enumerate(base["forward"])]
        require(mutant["skew"] and mutant["off_plane"] == 0, f"K8 (a): skew at t={t}")
        require(mutant["forward"] == flipped, f"K8 (a): the rate of P_1 alone changes sign at t={t}")
    require(set(result["k8_single_flip"]) == keys_of(NONZERO_TS), "K8 (b): every t")
    for row in result["k8_single_flip"].values():
        require(not row["skew"] and row["charpoly_matches"], "K8 (b): (x^2 + 1)(x^2 + t^2)^14 (x^2 - t), not skew")
    kernels = result["k9_kernels_b2_against_a5"]
    require(set(kernels) == set(ZERO_DIVISORS), "K9: the four zero divisors")
    for name, row in kernels.items():
        require(row["nullity"] == ZERO_DIVISOR_NULLITY[name], f"K9: the nullity of {name}")
        require(row["left_equal"] and row["right_equal"], f"K9: the kernels of {name} in B_2 and A_5")
    twists = result["k10_twists"]
    require(set(twists) == set(TWISTS), "K10: both twists")
    q1, qind = twists["q1"], twists["qind"]
    require(not q1["skew"] and not qind["skew"], "K10: neither twist gives a skew J")
    require(q1["off_plane"] == 0 == qind["off_plane"] and q1["plane"] == 1 and qind["plane"] == 5, "K10: the planes")
    require(
        Fraction(q1["forward"]) == Fraction(signs[1], 5) and Fraction(q1["backward"]) == Fraction(-7 * signs[1], 5),
        "K10: q1 on P_1",
    )
    require(q1["square"] == "-7/25" and q1["charpoly_matches"], "K10: q1 has (x^2 + 1)^15 (x^2 + 7/25)")
    require(qind["forward"] == qind["backward"] and qind["square"] == "1", "K10: qind symmetric on P_5, square +1")
    require(qind["charpoly_matches"] and qind["gram_trace"] == "32", "K10: qind has (x^2 + 1)^15 (x^2 - 1), trace 32")
    require(result["k11_conjugation"] == {label(t): True for t in SIGNED_TS}, "K11: J_(-t) = -C J_t C")
    generators = result["k12_generators"]
    require(set(generators) == {f"{name} {label(t)}" for name in GENERATORS for t in NONZERO_TS}, "K12: every case")
    for key, row in generators.items():
        require(row["skew"] and row["charpoly_matches"] and row["kernel_equals_unit"], f"K12: {key}")
    weights = result["k13_basis_inputs"]
    require(set(weights) == set(GENERATORS), "K13: both operands")
    for name, row in weights.items():
        require(row["gram_annihilated_by_x(x-2)(x-4)"] and row["projectors_resolve_identity"], f"K13: G of {name}")
        require(row["first_moments"] == ["2"], f"K13: sum_g g w_g = 2 on every basis input of {name}")
    active = weights["e1+e10"]["weight_classes"]
    require(set(active) == {"0,1,0", "1/2,0,1/2"}, "K13: two weight classes at e1+e10")
    require(len(active["0,1,0"]) == 16 == len(active["1/2,0,1/2"]), "K13: sixteen basis inputs of each class")
    require(weights["e1+e10"]["theta4_coefficient"] == {"0,1,0": "4/3", "1/2,0,1/2": "5/3"}, "K13: 4/3 against 5/3")
    require(weights["e1+e9"]["weight_classes"] == {"0,1,0": list(range(DIMENSION))}, "K13: one class at e1+e9")
    require(weights["e1+e9"]["theta4_coefficient"] == {"0,1,0": "4/3"}, "K13: 4/3 at e1+e9")
    gain = result["two_evolution_gain_law"]
    require(gain["cases"] == len(GAIN_JOBS) and gain["holds"], "gain law: the exact identity on the grid")
    require(gain["null_arm_ratio_at_t0"] == "1/43", "gain law: (eps_l - eps_r)/(2 + eps_l + eps_r) at 1/10, 1/20")
    echo = result["quarter_turn_echo"]
    require(
        set(echo) == set(GENERATORS)
        and all(row["diagonal"] and row["equals_square_of_product"] for row in echo.values()),
        "echo: diagonal and equal to (L_a L_b)^2",
    )
    require(echo["e1+e9"]["plus_one"] == [], "echo: -1 throughout at e_1 and e_9")
    require(
        echo["e1+e10"]["plus_one"] == active["1/2,0,1/2"],
        "echo: at e_1 and e_10, +1 on the inputs with kernel weight and -1 on the others",
    )


def self_test() -> None:
    """Each control pairs a property that holds on the record's input with a mutant on which it fails."""
    controls = 0

    def control(baseline: bool, mutant_fails: bool, name: str) -> None:
        nonlocal controls
        require(baseline, f"self-test {name}: baseline")
        require(mutant_fails, f"self-test {name}: mutant")
        controls += 1

    one, two = Fraction(1), Fraction(2)
    control(
        rate_item(("a5", two))["skew"],
        not rate_item(("single", two))["skew"] and not rate_item(("q1", one))["skew"],
        "K1 skewness against the single flip and the twist",
    )
    control(
        evolution_item(two)["squares"][1] == "-4",
        twist_item("q1")["square"] != "-1" and twist_item("qind")["square"] != "-1",
        "K2 plane squares against both twists",
    )
    control(
        left_right_item(("a5", two))["generator_is_combination"],
        not left_right_item(("orient", two))["generator_is_combination"]
        and left_right_item(("a5", two))["mutated_right_differs"],
        "K6 left and right evolutions against the orientation mutant and a reversed right rate",
    )
    control(
        rate_item(("far", two)) == rate_item(("a5", two)),
        rate_item(("orient", two)) != rate_item(("a5", two)),
        "K7 a mutant away from e_1 against a mutant at e_1",
    )
    control(
        single_flip_item(two)["charpoly_matches"],
        charpoly(left("a5", two, unit(1))) != quadratic(one) * quadratic(two * two) ** 14 * quadratic(-two),
        "K8 the single-flip polynomial against A_5",
    )
    control(
        kernel_item(("e1+e10", two))["left_equal"],
        not kernel_item(("e1+e10", Fraction(0)))["left_equal"],
        "K9 kernels against the commutative degeneration",
    )
    control(conjugation_holds((two, -1)), not conjugation_holds((two, 1)), "K11 conjugation without the sign")
    control(
        generator_item(("e1+e10", two, "e1+e10"))["charpoly_matches"],
        not generator_item(("e1+e9", two, "e1+e10"))["charpoly_matches"],
        "K12 the zero-divisor spectrum against the invertible operand",
    )
    control(
        alias_set(LADDERS["pi/16,pi/8,pi/4"]) == ["1"],
        len(alias_set(LADDERS["pi/4"])) > 1,
        "K4 the ladder against the reference phase alone",
    )
    control(
        gain_law_holds((two, Fraction(1, 10), Fraction(1, 20))),
        phase_ratio((two, Fraction(1, 10), Fraction(1, 20))) != two
        and phase_ratio((two, Fraction(1, 10), Fraction(1, 10))) == two,
        "gain law: a differential gain moves the ratio and a common gain does not",
    )
    result = build_result()
    validate(result)
    for path, value in (
        (("k1_rates", "2", "forward"), ["1"] * PLANES),
        (("k3_reference_phase", "2", "ordinary_transfer"), "1/2"),
        (("k13_basis_inputs", "e1+e10", "theta4_coefficient"), {"0,1,0": "4/3", "1/2,0,1/2": "4/3"}),
    ):
        tampered = json.loads(serialize(result))
        node = tampered
        for key in path[:-1]:
            node = node[key]
        node[path[-1]] = value
        try:
            validate(tampered)
        except SystemExit:
            controls += 1
        else:
            require(False, f"self-test: validate accepts a tampered {'/'.join(path)}")
    print(f"a5_spectral_clock self-test: {controls} controls passed")


def serialize(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=1, sort_keys=True) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    result = build_result()
    validate(result)
    text = serialize(result)
    if args.out:
        args.out.write_text(text)
        print(f"wrote {args.out}")
    else:
        require(args.check.read_text() == text, f"{args.check} differs from the recomputed record")
        print(f"{args.check} matches")


if __name__ == "__main__":
    main()
