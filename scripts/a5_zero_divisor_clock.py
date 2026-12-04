"""Record of the zero-divisor clock of A_5: survival laws of exp(theta (L_(e_1) + L_(e_b))) and their product formula.

Claim. In B_t = (R^32, x *_t y = (xy + yx)/2 + t (xy - yx)/2) let A = L^(t)_(e_1), B = L^(t)_(e_b) and G = A + B,
with b = 10 (e_1 + e_10 is a zero divisor of A_5) or b = 9 (an invertible control). The basis input e_4 survives
exp(theta G) with probability cos^4(t theta) at b = 10 and cos^2(sqrt 2 t theta) at b = 9, and e_0 with
cos^2(sqrt 2 theta) at both. The symmetric product formula built from A and B alone is exact where the two commute
and has the n-step survival cos^2(n arccos(cos^2(t theta / n))) where they anticommute, so its one-step contrast is
zero. docs/evidence/a5-zero-divisor-clock/predictions.md states Z1 to Z15 with their falsifiers, written before the
first run. Every statement concerns the encoded operators; t enters A and B, and no circuit is compiled.

Arithmetic. Python Fraction for the sign table, the operators, the identities and the product formula at a rational
rotation (half angle with cosine 4/5 and sine 3/5). python-flint arb and arb_mat at 256 bits for the values at
theta = 1/4: each number is an enclosure, each inequality is decided by enclosures, and a decimal in the record is
the midpoint of an enclosure of radius below 1e-30. No random draw enters. Independent items map through
parallel.ordered_map in input order.

    "$PYTHON" -B -W error scripts/a5_zero_divisor_clock.py --out PATH
    "$PYTHON" -B -W error scripts/a5_zero_divisor_clock.py --check PATH
    "$PYTHON" -B -W error scripts/a5_zero_divisor_clock.py --self-test
"""

from __future__ import annotations

import argparse
import copy
import functools
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

from flint import arb, arb_mat, ctx

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import cd_core  # noqa: E402
import parallel  # noqa: E402

DIMENSION = 32
Vector = list[Fraction]
Rows = list[list[Fraction]]
OPERANDS: dict[str, int] = {"e1+e10": 10, "e1+e9": 9}
"""The second unit b of the operand e_1 + e_b: 10 gives a zero divisor of A_5, 9 an invertible element."""
TABLES: dict[str, frozenset[tuple[int, int]]] = {
    "a5": frozenset(),
    "plane4": frozenset({(1, 4), (4, 1), (1, 5), (5, 1)}),
    "plane2": frozenset({(1, 2), (2, 1), (1, 3), (3, 1)}),
    "far": frozenset({(2, 4), (4, 2)}),
}
"""Sign tables: cd_core, and mutants that reverse the listed ordered products e_p e_q.

plane4 and plane2 reverse L_(e_1) on one plane in both orders, which keeps it skew.
"""
TS: tuple[Fraction, ...] = (Fraction(1), Fraction(2), Fraction(-1), Fraction(-2), Fraction(1, 2))
MUTANT_TS: tuple[Fraction, ...] = (Fraction(1), Fraction(2))
NUMERIC_TS: tuple[int, ...] = (1, 2)
PROBE = 4
REFERENCE = 0
HALF_ANGLE: tuple[Fraction, Fraction] = (Fraction(4, 5), Fraction(3, 5))
"""Cosine and sine of half the step angle alpha of the rational product-formula checks."""
THETA = Fraction(1, 4)
STEPS: tuple[int, ...] = tuple(range(1, 17))
OPERATING_STEPS = 8
BUDGET = Fraction(3, 10000)
"""Absolute error allowed on the contrast; predictions.md fixes it and the operating step count before the run."""
PRECISION = 256
PLACES = 12


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"a5_zero_divisor_clock: {message}")


def label(value: Fraction | int) -> str:
    return str(value)


def key(*parts: object) -> str:
    return " ".join(str(part) for part in parts)


@functools.cache
def sign_table(table: str) -> tuple[tuple[int, ...], ...]:
    flips = TABLES[table]
    return tuple(
        tuple(cd_core.cd_sign(DIMENSION, p, q) * (-1 if (p, q) in flips else 1) for q in range(DIMENSION))
        for p in range(DIMENSION)
    )


def left_unit(table: str, t: Fraction, p: int) -> Rows:
    """The matrix of y -> e_p *_t y on the sign table named."""
    signs = sign_table(table)
    rows = [[Fraction(0)] * DIMENSION for _ in range(DIMENSION)]
    for q in range(DIMENSION):
        xy, yx = signs[p][q], signs[q][p]
        rows[p ^ q][q] = Fraction(xy + yx, 2) + t * Fraction(xy - yx, 2)
    return rows


def identity(size: int) -> Rows:
    return [[Fraction(int(r == c)) for c in range(size)] for r in range(size)]


def times(a: Rows, b: Rows) -> Rows:
    columns = list(zip(*b, strict=True))
    return [[sum((x * y for x, y in zip(row, column, strict=True)), Fraction(0)) for column in columns] for row in a]


def plus(a: Rows, b: Rows) -> Rows:
    return [[x + y for x, y in zip(ra, rb, strict=True)] for ra, rb in zip(a, b, strict=True)]


def scaled(factor: Fraction, a: Rows) -> Rows:
    return [[factor * x for x in row] for row in a]


def transpose(a: Rows) -> Rows:
    return [list(column) for column in zip(*a, strict=True)]


def apply(a: Rows, v: Vector) -> Vector:
    return [sum((x * y for x, y in zip(row, v, strict=True)), Fraction(0)) for row in a]


def is_zero(a: Rows) -> bool:
    return all(not x for row in a for x in row)


def blocks(b: int) -> list[tuple[int, ...]]:
    """The eight sets {j, j xor 1, j xor b, j xor 1 xor b}."""
    return sorted({tuple(sorted({j, j ^ 1, j ^ b, j ^ 1 ^ b})) for j in range(DIMENSION)})


def block_of(b: int, j: int) -> tuple[int, ...]:
    return next(block for block in blocks(b) if j in block)


def restrict(rows: Rows, block: tuple[int, ...]) -> Rows:
    return [[rows[r][c] for c in block] for r in block]


def leaks(rows: Rows, block: tuple[int, ...]) -> bool:
    inside = set(block)
    return any(rows[r][c] for c in block for r in range(DIMENSION) if r not in inside)


def relation(a: Rows, b: Rows) -> str:
    ab, ba = times(a, b), times(b, a)
    if ab == ba:
        return "commute"
    if is_zero(plus(ab, ba)):
        return "anticommute"
    return "neither"


def operators(table: str, name: str, t: Fraction) -> tuple[Rows, Rows]:
    return left_unit(table, t, 1), left_unit(table, t, OPERANDS[name])


def is_skew(a: Rows) -> bool:
    return is_zero(plus(a, transpose(a)))


def ordered_block(b: int, j: int) -> tuple[int, ...]:
    return (j, j ^ 1, j ^ b, j ^ 1 ^ b)


def sign_conjugate(first: tuple[Rows, Rows], second: tuple[Rows, Rows]) -> bool:
    """Whether one diagonal sign matrix that fixes the first basis vector conjugates each first matrix to the second."""
    size = len(first[0])
    for mask in range(1 << (size - 1)):
        signs = [1] + [-1 if mask >> k & 1 else 1 for k in range(size - 1)]
        if all(
            x[r][c] == signs[r] * signs[c] * y[r][c]
            for x, y in zip(first, second, strict=True)
            for r in range(size)
            for c in range(size)
        ):
            return True
    return False


def reference_blocks_conjugate(job: tuple[str, Fraction]) -> bool:
    """Z11 for every angle and step count: the blocks of e_0 of the two operands differ by signs of basis vectors.

    The conjugating matrix fixes e_0, so every word in A and B has the same e_0 to e_0 entry for both operands.
    """
    table, t = job
    pairs = []
    for name, b in OPERANDS.items():
        a_rows, b_rows = operators(table, name, t)
        block = ordered_block(b, REFERENCE)
        pairs.append((restrict(a_rows, block), restrict(b_rows, block)))
    return sign_conjugate(pairs[0], pairs[1])


def probe_law(g: Rows, t: Fraction) -> dict[str, str]:
    """The identity that the probe input satisfies; for a skew G its minimal polynomial in G^2 gives the survival law.

    Skewness removes the odd moments of G at the probe; algebra_item records it for A and B.
    """
    e = [Fraction(int(k == PROBE)) for k in range(DIMENSION)]
    g2 = apply(g, apply(g, e))
    g4 = apply(g, apply(g, g2))
    first, second = -g2[PROBE], g4[PROBE]
    series = {"quadratic": label(first), "quartic": label(first * first / 4 + second / 12)}
    if all(not x + 2 * t * t * y for x, y in zip(g2, e, strict=True)):
        return {"law": "cos^2(sqrt 2 t theta)", **series}
    if all(not x + 4 * t * t * y for x, y in zip(g4, g2, strict=True)):
        return {"law": "cos^4(t theta)", "fast_weight": label(first / (4 * t * t)), **series}
    return {"law": "none", **series}


def algebra_item(job: tuple[str, str, Fraction]) -> dict[str, Any]:
    """Z1 to Z4 for one table, operand and t."""
    table, name, t = job
    b = OPERANDS[name]
    a_rows, b_rows = operators(table, name, t)
    g = plus(a_rows, b_rows)
    pattern: dict[str, str] = {}
    squares = True
    minus_t2 = scaled(-t * t, identity(4))
    for block in blocks(b):
        a_block, b_block = restrict(a_rows, block), restrict(b_rows, block)
        pattern[str(block[0])] = relation(a_block, b_block)
        if REFERENCE not in block:
            squares = squares and times(a_block, a_block) == minus_t2 and times(b_block, b_block) == minus_t2
    e_b = [Fraction(int(k == b)) for k in range(DIMENSION)]
    anticommutator = plus(times(a_rows, b_rows), times(b_rows, a_rows))
    e_0 = [Fraction(int(k == REFERENCE)) for k in range(DIMENSION)]
    g2_reference = apply(g, apply(g, e_0))
    base_a, base_b = operators("a5", name, t)

    def unchanged(j: int) -> bool:
        block = block_of(b, j)
        return restrict(a_rows, block) == restrict(base_a, block) and restrict(b_rows, block) == restrict(base_b, block)

    return {
        "skew": is_skew(a_rows) and is_skew(b_rows),
        "probe_block_equals_cd_core": unchanged(PROBE),
        "reference_block_equals_cd_core": unchanged(REFERENCE),
        "blocks_invariant": not any(leaks(rows, block) for rows in (a_rows, b_rows) for block in blocks(b)),
        "pattern": pattern,
        "squares_are_minus_t2_off_the_reference_block": squares,
        "anticommutator_at_e_b_along_e_1": label(apply(anticommutator, e_b)[1]),
        "probe": probe_law(g, t),
        "reference_satisfies_g2_plus_2": all(not x + 2 * y for x, y in zip(g2_reference, e_0, strict=True)),
    }


def sign_blind(name: str) -> bool:
    """Z5: G^2 is the same matrix at t and -t."""

    def g_squared(t: Fraction) -> Rows:
        a_rows, b_rows = operators("a5", name, t)
        g = plus(a_rows, b_rows)
        return times(g, g)

    return all(g_squared(t) == g_squared(-t) for t in (Fraction(1), Fraction(2), Fraction(1, 2)))


def turn(count: int) -> tuple[Fraction, Fraction]:
    """Cosine and sine of count times the step angle alpha."""
    c_half, s_half = HALF_ANGLE
    c, s = c_half * c_half - s_half * s_half, 2 * c_half * s_half
    x, y = Fraction(1), Fraction(0)
    for _ in range(count):
        x, y = x * c - y * s, x * s + y * c
    return x, y


def formula_item(job: tuple[str, str, Fraction]) -> dict[str, Any]:
    """Z6 to Z8: one symmetric step on the block of the probe, with t alpha the rational angle of HALF_ANGLE."""
    table, name, t = job
    block = block_of(OPERANDS[name], PROBE)
    a_rows, b_rows = operators(table, name, t)
    k_a, k_b = scaled(1 / t, restrict(a_rows, block)), scaled(1 / t, restrict(b_rows, block))
    one = identity(4)
    c_half, s_half = HALF_ANGLE
    c, s = turn(1)
    half = plus(scaled(c_half, one), scaled(s_half, k_a))
    step = times(times(half, plus(scaled(c, one), scaled(s, k_b))), half)

    def commuting(count: int) -> Rows:
        x, y = turn(count)
        return times(plus(scaled(x, one), scaled(y, k_a)), plus(scaled(x, one), scaled(y, k_b)))

    powers = [step, times(step, step), times(times(step, step), step)]
    quaternion = plus(scaled(c * c, one), plus(scaled(s * c, k_a), scaled(s, k_b)))
    axis = plus(step, scaled(-c * c, one))
    position = block.index(PROBE)
    return {
        "step_is_the_product_of_two_rotations": step == commuting(1),
        "powers_are_products_of_two_rotations": all(powers[n - 1] == commuting(n) for n in (1, 2, 3)),
        "step_is_the_quaternion_form": step == quaternion,
        "axis_part_squares_to_c4_minus_1": times(axis, axis) == scaled(c**4 - 1, one),
        "one_step_amplitude": label(step[position][position]),
    }


def ball(value: Fraction | int) -> arb:
    value = Fraction(value)
    return arb(value.numerator) / arb(value.denominator)


def ball_matrix(rows: Rows, factor: Fraction) -> arb_mat:
    return arb_mat(len(rows), len(rows), [ball(factor * x) for row in rows for x in row])


def decimal(value: arb) -> str:
    """The enclosure's midpoint rounded to PLACES decimals, refused within 1e-10 of a unit of a rounding boundary."""
    require(bool(value.rad() < ball(Fraction(1, 10**30))), "an enclosure is wider than 1e-30")
    mantissa, exponent = value.mid().man_exp()
    scaled = Fraction(int(mantissa)) * Fraction(2) ** int(exponent) * 10**PLACES
    units = round(scaled)
    require(abs(scaled - units) < Fraction(1, 2) - Fraction(1, 10**10), "a midpoint sits on a rounding boundary")
    digits = f"{abs(units):0{PLACES + 1}d}"
    return ("-" if units < 0 else "") + digits[:-PLACES] + "." + digits[-PLACES:]


def within(value: arb, target: arb) -> bool:
    """Agreement of two enclosures to 1e-60, a numerical statement; the exact ones are the Fraction identities."""
    return bool(abs(value - target) < ball(Fraction(1, 10**60)))


def survivals(table: str, name: str, t: Fraction, j: int) -> tuple[arb, dict[int, arb]]:
    """Survival of e_j under exp(theta G), and under the n-step symmetric product formula for each n of STEPS."""
    block = block_of(OPERANDS[name], j)
    a_rows, b_rows = operators(table, name, t)
    a_block, b_block = restrict(a_rows, block), restrict(b_rows, block)
    position = block.index(j)
    exact = ball_matrix(plus(a_block, b_block), THETA).exp()[position, position] ** 2
    stepped: dict[int, arb] = {}
    for n in STEPS:
        half = ball_matrix(a_block, THETA / (2 * n)).exp()
        step = half * ball_matrix(b_block, THETA / n).exp() * half
        power = step
        for _ in range(n - 1):
            power = power * step
        stepped[n] = power[position, position] ** 2
    return exact, stepped


def numeric_item(job: tuple[str, int]) -> dict[str, Any]:
    """Z9 to Z11 at theta = 1/4: enclosures of the survivals, the contrast, its error and the reference."""
    table, t_int = job
    ctx.prec = PRECISION
    t = Fraction(t_int)
    theta, budget = ball(THETA), ball(BUDGET)
    x = ball(t) * theta
    laws = {"cos^4(t theta)": x.cos() ** 4, "cos^2(sqrt 2 t theta)": (arb(2).sqrt() * x).cos() ** 2}
    probe = {name: survivals(table, name, t, PROBE) for name in OPERANDS}
    reference = {name: survivals(table, name, t, REFERENCE) for name in OPERANDS}
    arm_law = {
        name: next((text for text, value in laws.items() if within(probe[name][0], value)), "none") for name in OPERANDS
    }
    ideal = probe["e1+e10"][0] - probe["e1+e9"][0]
    reference_law = (arb(2).sqrt() * theta).cos() ** 2
    steps: dict[str, Any] = {}
    for n in STEPS:
        contrast = probe["e1+e10"][1][n] - probe["e1+e9"][1][n]
        error = abs(contrast - ideal)
        closed = ((x / n).cos() ** 2).acos() * n
        formula = {"cos^4(t theta)": laws["cos^4(t theta)"], "cos^2(sqrt 2 t theta)": closed.cos() ** 2}
        reference_error = abs(reference["e1+e10"][1][n] - reference["e1+e10"][0])
        estimate = ball(Fraction(3, 10000) * (1 + 3 * t * t) / (n * n))
        steps[str(n)] = {
            "contrast": decimal(contrast),
            "error": decimal(error),
            "below_budget": bool(error < budget),
            "above_budget": bool(error > budget),
            "arms_follow_the_step_laws": all(
                arm_law[name] in formula and within(probe[name][1][n], formula[arm_law[name]]) for name in OPERANDS
            ),
            "reference_agrees_for_both_operands": within(reference["e1+e10"][1][n], reference["e1+e9"][1][n]),
            "reference_error": decimal(reference_error),
            "reference_error_within_factor_two_of_estimate": bool(
                reference_error > estimate / 2 and reference_error < estimate * 2
            ),
        }
    return {
        "arm_law": arm_law,
        "ideal_contrast": decimal(ideal),
        "reference_follows_cos2_sqrt2_theta": all(within(reference[name][0], reference_law) for name in OPERANDS),
        "steps": steps,
    }


def block_item(job: tuple[str, int]) -> dict[str, Any]:
    """Z16 to Z19: the product formula against exp(theta G) on each of the eight blocks of one operand."""
    name, t_int = job
    ctx.prec = PRECISION
    t, b = Fraction(t_int), OPERANDS[name]
    a_rows, b_rows = operators("a5", name, t)
    x = ball(t) * ball(THETA)
    exact_law = (arb(2).sqrt() * x).cos() ** 2
    tiny = ball(Fraction(1, 10**60))
    kinds: dict[str, list[tuple[arb_mat, dict[int, arb_mat]]]] = {"commute": [], "anticommute": [], "reference": []}
    for block in blocks(b):
        ordered = ordered_block(b, block[0])
        a_block, b_block = restrict(a_rows, ordered), restrict(b_rows, ordered)
        exact = ball_matrix(plus(a_block, b_block), THETA).exp()
        stepped: dict[int, arb_mat] = {}
        for n in STEPS:
            half = ball_matrix(a_block, THETA / (2 * n)).exp()
            step = half * ball_matrix(b_block, THETA / n).exp() * half
            power = step
            for _ in range(n - 1):
                power = power * step
            stepped[n] = power
        kind = "reference" if REFERENCE in block else relation(a_block, b_block)
        kinds[kind].append((exact, stepped))

    def largest(difference: arb_mat) -> arb:
        entries = [abs(difference[r, c]) for r in range(4) for c in range(4)]
        top = entries[0]
        for entry in entries[1:]:
            top = top.max(entry)
        return top

    steps: dict[str, Any] = {}
    for n in STEPS:
        step_law = (((x / n).cos() ** 2).acos() * n).cos() ** 2
        anticommuting = kinds["anticommute"]
        entry_error = largest(anticommuting[0][1][n] - anticommuting[0][0])
        for exact, stepped in anticommuting[1:]:
            entry_error = entry_error.max(largest(stepped[n] - exact))
        ((reference_exact, reference_stepped),) = kinds["reference"]
        bound = x**3 / (2 * n * n)
        steps[str(n)] = {
            "commuting_entries_agree": all(
                bool(largest(stepped[n] - exact) < tiny) for exact, stepped in kinds["commute"]
            ),
            "anticommuting_inputs_follow_the_laws": all(
                within(stepped[n][k, k] ** 2, step_law) and within(exact[k, k] ** 2, exact_law)
                for exact, stepped in anticommuting
                for k in range(4)
            ),
            "anticommuting_survival_error": decimal(abs(step_law - exact_law)),
            "anticommuting_entry_error": decimal(entry_error),
            "anticommuting_entry_error_below_bound": bool(entry_error < abs(bound)),
            "anticommuting_entry_error_over_bound": decimal(entry_error / abs(bound)),
            "reference_survival_errors": [
                decimal(abs(reference_stepped[n][k, k] ** 2 - reference_exact[k, k] ** 2)) for k in range(4)
            ],
        }
    return {
        "commuting_blocks": len(kinds["commute"]),
        "anticommuting_blocks": len(kinds["anticommute"]),
        "steps": steps,
    }


def echo_item(job: tuple[str, str, Fraction]) -> dict[str, Any]:
    """Z13 and Z15: the word A B A^T B^T, an echo of four quarter turns at t = 1."""
    table, name, t = job
    b = OPERANDS[name]
    a_rows, b_rows = operators(table, name, t)
    word = times(times(a_rows, b_rows), times(transpose(a_rows), transpose(b_rows)))
    diagonal = all(not word[r][c] for r in range(DIMENSION) for c in range(DIMENSION) if r != c)
    scalar = all(
        restrict(word, block) in (scaled(t**4, identity(4)), scaled(-(t**4), identity(4)))
        for block in blocks(b)
        if REFERENCE not in block
    )
    return {
        "diagonal": diagonal,
        "orthogonal": times(word, transpose(word)) == identity(DIMENSION),
        "plus_one": [j for j in range(DIMENSION) if diagonal and word[j][j] == 1],
        "blocks_off_the_reference_are_plus_or_minus_t4": scalar,
    }


def far_changes_nothing() -> bool:
    return all(operators("far", name, t) == operators("a5", name, t) for name in OPERANDS for t in MUTANT_TS)


def reversed_products(table: str) -> list[list[int]]:
    """The ordered products e_p e_q whose sign differs from cd_core on the table named."""
    base, other = sign_table("a5"), sign_table(table)
    return [[p, q] for p in range(DIMENSION) for q in range(DIMENSION) if base[p][q] != other[p][q]]


def build_result() -> dict[str, Any]:
    require(
        all(
            sign_table("a5")[p][q] == cd_core.cd_sign(DIMENSION, p, q)
            for p in range(DIMENSION)
            for q in range(DIMENSION)
        ),
        "the unmutated table is cd_sign",
    )
    names = list(OPERANDS)
    algebra_jobs = [("a5", name, t) for name in names for t in TS]
    algebra_jobs += [(table, name, t) for table in ("plane4", "plane2") for name in names for t in MUTANT_TS]
    formula_jobs = [(table, name, t) for table in ("a5", "plane4") for name in names for t in MUTANT_TS]
    numeric_jobs = [(table, t) for table in ("a5", "plane4", "plane2") for t in NUMERIC_TS]
    echo_jobs = [(table, name, Fraction(1)) for table in ("a5", "plane2") for name in names]
    echo_jobs += [("a5", name, Fraction(2)) for name in names]
    algebra = parallel.ordered_map(algebra_item, algebra_jobs, min_items=2)
    formula = parallel.ordered_map(formula_item, formula_jobs, min_items=2)
    numeric = parallel.ordered_map(numeric_item, numeric_jobs, min_items=2)
    echo = parallel.ordered_map(echo_item, echo_jobs, min_items=2)
    blind = parallel.ordered_map(sign_blind, names, min_items=2)
    reference_jobs = [("a5", t) for t in TS] + [(table, t) for table in ("plane4", "plane2") for t in MUTANT_TS]
    conjugate = parallel.ordered_map(reference_blocks_conjugate, reference_jobs, min_items=2)
    block_jobs = [(name, t) for name in names for t in NUMERIC_TS]
    eight = parallel.ordered_map(block_item, block_jobs, min_items=2)
    return {
        "schema": "a5-zero-divisor-clock-v1",
        "parameters": {
            "theta": label(THETA),
            "budget": label(BUDGET),
            "operating_steps": OPERATING_STEPS,
            "precision_bits": PRECISION,
            "half_angle": [label(v) for v in HALF_ANGLE],
        },
        "blocks": {name: [list(block) for block in blocks(b)] for name, b in OPERANDS.items()},
        "algebra": {key(*job): row for job, row in zip(algebra_jobs, algebra, strict=True)},
        "sign_blind": dict(zip(names, blind, strict=True)),
        "product_formula": {key(*job): row for job, row in zip(formula_jobs, formula, strict=True)},
        "theta_quarter": {key(*job): row for job, row in zip(numeric_jobs, numeric, strict=True)},
        "eight_blocks": {key(*job): row for job, row in zip(block_jobs, eight, strict=True)},
        "echo": {key(*job): row for job, row in zip(echo_jobs, echo, strict=True)},
        "reference_blocks_conjugate_by_signs": {
            key(*job): row for job, row in zip(reference_jobs, conjugate, strict=True)
        },
        "reversed_products": {table: reversed_products(table) for table in TABLES},
        "far_mutant_changes_no_operator": far_changes_nothing(),
    }


BELOW_FROM: dict[int, int] = {1: 2, 2: 7}
"""Z10: the smallest step count of STEPS whose contrast error is below the budget, per t."""
EXPECTED: dict[str, dict[str, str]] = {
    "ideal": {"1": "0.001206770641", "2": "0.015160950983"},
    "first_below": {"1": "0.00029972102", "2": "0.0002972137"},
    "operating": {"1": "0.00001869408", "2": "0.00022750917"},
}
"""Z9 and Z10: values of predictions.md, compared as prefixes of the recorded decimals."""


def expected_pattern(name: str, t: Fraction) -> dict[str, str]:
    out: dict[str, str] = {}
    for block in blocks(OPERANDS[name]):
        if REFERENCE in block:
            out[str(block[0])] = "anticommute" if t * t == 1 else "neither"
        elif name == "e1+e10" and block[0] & 4:
            out[str(block[0])] = "commute"
        else:
            out[str(block[0])] = "anticommute"
    return out


def negated(text: str) -> str:
    if float(text) == 0:
        return text
    return text[1:] if text.startswith("-") else "-" + text


def validate(result: dict[str, Any]) -> None:
    """The record's checks of Z1 to Z15; a failed check ends the run.

    Z6 to Z8 are checked at one rational rotation and at theta = 1/4, Z10 on every step count of STEPS, Z11 to Z13
    through exact block statements (sign conjugacy of the reference blocks, the relation and squares on the probe
    block, equality of blocks with cd_core) and on the grid at theta = 1/4.
    """
    algebra, formula = result["algebra"], result["product_formula"]
    numeric, echo = result["theta_quarter"], result["echo"]
    names = list(OPERANDS)
    require(
        set(algebra)
        == {key("a5", n, t) for n in names for t in TS}
        | {key(m, n, t) for m in ("plane4", "plane2") for n in names for t in MUTANT_TS},
        "algebra keys",
    )
    require(all(row["blocks_invariant"] for row in algebra.values()), "Z1: every block is invariant")
    require(all(row["skew"] for row in algebra.values()), "A and B are skew on every table")
    require(
        all(row["squares_are_minus_t2_off_the_reference_block"] for row in algebra.values()),
        "A^2 = B^2 = -t^2 off the reference block on every table",
    )
    require(
        result["reversed_products"] == {name: sorted([p, q] for p, q in flips) for name, flips in TABLES.items()},
        "each mutant table reverses its listed products and no other",
    )
    require(all(result["reference_blocks_conjugate_by_signs"].values()), "Z11: the reference blocks are conjugate")
    require(
        set(result["reference_blocks_conjugate_by_signs"])
        == {key("a5", t) for t in TS} | {key(m, t) for m in ("plane4", "plane2") for t in MUTANT_TS},
        "reference keys",
    )
    for name in names:
        require(len(result["blocks"][name]) == 8, "Z1: eight blocks")
        for t in TS:
            row = algebra[key("a5", name, t)]
            require(row["pattern"] == expected_pattern(name, t), f"Z2: commutation pattern of {name} at t = {t}")
            require(row["squares_are_minus_t2_off_the_reference_block"], "Z2: A^2 = B^2 = -t^2 off the reference")
            require(row["anticommutator_at_e_b_along_e_1"] == label(t * t - 1), "Z2: {A, B} e_b = (t^2 - 1) e_1")
            require(row["reference_satisfies_g2_plus_2"], "Z3: (G^2 + 2) e_0 = 0")
            probe = row["probe"]
            require(probe["quadratic"] == label(2 * t * t), "Z4: quadratic coefficient 2 t^2")
            if name == "e1+e10":
                require(probe["law"] == "cos^4(t theta)" and probe["fast_weight"] == "1/2", "Z3: cos^4 at e_1 + e_10")
                require(probe["quartic"] == label(Fraction(5, 3) * t**4), "Z4: quartic 5 t^4 / 3")
            else:
                require(probe["law"] == "cos^2(sqrt 2 t theta)", "Z3: cos^2 at e_1 + e_9")
                require(probe["quartic"] == label(Fraction(4, 3) * t**4), "Z4: quartic 4 t^4 / 3")
        for t in (Fraction(1), Fraction(2)):
            require(
                algebra[key("a5", name, t)]["probe"] == algebra[key("a5", name, -t)]["probe"],
                "Z5: the probe law agrees at t and -t",
            )
    require(result["sign_blind"] == dict.fromkeys(names, True), "Z5: G^2 agrees at t and -t")
    c, _ = turn(1)
    for t in MUTANT_TS:
        commuting, anticommuting = formula[key("a5", "e1+e10", t)], formula[key("a5", "e1+e9", t)]
        require(
            commuting["step_is_the_product_of_two_rotations"] and commuting["powers_are_products_of_two_rotations"],
            "Z6: the product formula is exact on the commuting block",
        )
        require(not commuting["step_is_the_quaternion_form"], "Z6: the commuting step is no quaternion form")
        require(
            anticommuting["step_is_the_quaternion_form"] and anticommuting["axis_part_squares_to_c4_minus_1"],
            "Z7: one step on the anticommuting block",
        )
        require(not anticommuting["step_is_the_product_of_two_rotations"], "Z7: the anticommuting step differs")
        require(
            commuting["one_step_amplitude"] == anticommuting["one_step_amplitude"] == label(c * c),
            "Z8: both arms have one-step amplitude cos^2(alpha)",
        )
        swapped_a, swapped_b = formula[key("plane4", "e1+e10", t)], formula[key("plane4", "e1+e9", t)]
        require(
            swapped_a["step_is_the_quaternion_form"] and swapped_b["step_is_the_product_of_two_rotations"],
            "Z12: the plane of e_4 exchanges the two step forms",
        )
    require(set(numeric) == {key(m, t) for m in ("a5", "plane4", "plane2") for t in NUMERIC_TS}, "numeric keys")
    for scale in NUMERIC_TS:
        row = numeric[key("a5", scale)]
        require(
            row["arm_law"] == {"e1+e10": "cos^4(t theta)", "e1+e9": "cos^2(sqrt 2 t theta)"},
            "Z9: the survival laws at theta = 1/4",
        )
        require(row["reference_follows_cos2_sqrt2_theta"], "Z3: the reference law at theta = 1/4")
        require(row["ideal_contrast"] == EXPECTED["ideal"][str(scale)], f"Z9: ideal contrast at t = {scale}")
        require(set(row["steps"]) == {str(n) for n in STEPS}, "step keys")
        require(float(row["steps"]["1"]["contrast"]) == 0, "Z8: the one-step contrast is zero")
        for n in STEPS:
            step = row["steps"][str(n)]
            below = n >= BELOW_FROM[scale]
            require(step["below_budget"] is below and step["above_budget"] is not below, f"Z10: budget at n = {n}")
            require(step["arms_follow_the_step_laws"], f"Z6, Z7: step laws at n = {n}, t = {scale}")
            require(step["reference_agrees_for_both_operands"], f"Z11: equal references at n = {n}")
        require(
            row["steps"][str(BELOW_FROM[scale])]["error"].startswith(EXPECTED["first_below"][str(scale)]),
            f"Z10: error at the first step count below the budget, t = {scale}",
        )
        require(
            row["steps"][str(OPERATING_STEPS)]["error"].startswith(EXPECTED["operating"][str(scale)]),
            f"Z10: error at the operating step count, t = {scale}",
        )
        require(
            row["steps"][str(OPERATING_STEPS)]["reference_error_within_factor_two_of_estimate"],
            f"Z11: reference error estimate at t = {scale}",
        )
        errors = [Fraction(row["steps"][str(n)]["error"]) for n in STEPS]
        require(all(x > y for x, y in zip(errors, errors[1:], strict=False)), "the contrast error decreases in n")
        if scale == 1:
            require(
                all(row["steps"][str(n)]["reference_error"] == row["steps"][str(n)]["error"] for n in STEPS),
                "at t = 1 the reference error equals the contrast error",
            )
        zero_divisor, control = (result["eight_blocks"][key(name, scale)] for name in ("e1+e10", "e1+e9"))
        require(
            (zero_divisor["commuting_blocks"], zero_divisor["anticommuting_blocks"]) == (4, 3)
            and (control["commuting_blocks"], control["anticommuting_blocks"]) == (0, 7),
            "the eight blocks split into commuting, anticommuting and the block of e_0",
        )
        for n in STEPS:
            ours, theirs = zero_divisor["steps"][str(n)], control["steps"][str(n)]
            for arm in (ours, theirs):
                require(arm["commuting_entries_agree"], f"Z16: commuting blocks at n = {n}")
                require(arm["anticommuting_inputs_follow_the_laws"], f"Z17: anticommuting inputs at n = {n}")
                require(
                    arm["anticommuting_survival_error"] == row["steps"][str(n)]["error"],
                    f"Z17: the survival error is the contrast error at n = {n}",
                )
            require(
                ours["reference_survival_errors"] == theirs["reference_survival_errors"],
                f"Z19: the blocks of e_0 agree position by position at n = {n}",
            )
            if scale == 1:
                require(
                    ours["reference_survival_errors"] == [row["steps"][str(n)]["error"]] * 4,
                    f"Z19: at t = 1 the block of e_0 follows Z17 at n = {n}",
                )
        for arm in (zero_divisor, control):
            require(
                arm["steps"][str(OPERATING_STEPS)]["anticommuting_entry_error_below_bound"],
                f"Z18: the entry error is below the bound at t = {scale}",
            )
        swapped = numeric[key("plane4", scale)]
        require(
            swapped["arm_law"] == {"e1+e10": "cos^2(sqrt 2 t theta)", "e1+e9": "cos^4(t theta)"},
            "Z12: the plane of e_4 exchanges the laws",
        )
        require(swapped["ideal_contrast"] == negated(row["ideal_contrast"]), "Z12: the ideal contrast changes sign")
        for n in STEPS:
            ours, theirs = row["steps"][str(n)], swapped["steps"][str(n)]
            require(theirs["contrast"] == negated(ours["contrast"]), f"Z12: contrast sign at n = {n}")
            require(theirs["reference_error"] == ours["reference_error"], "Z12: the reference is unchanged")
        require(numeric[key("plane2", scale)] == row, "Z13: the plane of e_2 changes no value at theta = 1/4")
    for name in names:
        for t in MUTANT_TS:
            base = algebra[key("a5", name, t)]
            other = "cos^2(sqrt 2 t theta)" if name == "e1+e10" else "cos^4(t theta)"
            swapped_relation = "anticommute" if name == "e1+e10" else "commute"
            require(
                algebra[key("plane4", name, t)]["pattern"][str(PROBE)] == swapped_relation,
                "Z12: the relation on the probe block is exchanged",
            )
            require(
                algebra[key("plane4", name, t)]["reference_block_equals_cd_core"],
                "Z12: the reference block is the block of cd_core",
            )
            require(
                algebra[key("plane2", name, t)]["probe_block_equals_cd_core"]
                and algebra[key("plane2", name, t)]["reference_block_equals_cd_core"],
                "Z13: the probe and reference blocks are the blocks of cd_core",
            )
            require(algebra[key("plane4", name, t)]["probe"]["law"] == other, "Z12: the probe law is exchanged")
            require(algebra[key("plane4", name, t)]["reference_satisfies_g2_plus_2"], "Z12: the reference law")
            require(algebra[key("plane2", name, t)]["probe"] == base["probe"], "Z13: the probe law is unchanged")
            require(algebra[key("plane2", name, t)]["reference_satisfies_g2_plus_2"], "Z13: the reference law")
        base_echo, mutant_echo = echo[key("a5", name, 1)], echo[key("plane2", name, 1)]
        require(base_echo["diagonal"] and base_echo["orthogonal"], "Z13: the echo at t = 1 is a diagonal sign")
        require(mutant_echo["diagonal"] and mutant_echo["orthogonal"], "Z13: the mutant echo is a diagonal sign")
        expected_plus = [j for j in range(DIMENSION) if j & 4] if name == "e1+e10" else []
        require(base_echo["plus_one"] == expected_plus, f"echo of {name} at t = 1")
        require(
            sorted(set(base_echo["plus_one"]) ^ set(mutant_echo["plus_one"])) == list(block_of(OPERANDS[name], 2)),
            "Z13: the echo changes sign on the block of e_2 alone",
        )
        away = echo[key("a5", name, 2)]
        require(
            not away["orthogonal"] and away["blocks_off_the_reference_are_plus_or_minus_t4"],
            "Z15: at t = 2 the word is +-t^4 off the reference block and not orthogonal",
        )
    require(result["far_mutant_changes_no_operator"] is True, "Z14: the far mutant changes no operator")


def rejects(result: dict[str, Any]) -> bool:
    try:
        validate(result)
    except SystemExit:
        return True
    return False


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
        algebra_item(("a5", "e1+e10", two))["pattern"]["4"] == "commute",
        algebra_item(("plane4", "e1+e10", two))["pattern"]["4"] == "anticommute"
        and algebra_item(("a5", "e1+e9", two))["pattern"]["4"] == "anticommute",
        "Z2 commutation on the block of e_4 against the plane mutant and the invertible operand",
    )
    control(
        algebra_item(("a5", "e1+e10", two))["probe"]["quartic"] == "80/3",
        algebra_item(("a5", "e1+e9", two))["probe"]["quartic"] == "64/3",
        "Z4 quartic coefficients of the two operands",
    )
    control(
        algebra_item(("a5", "e1+e10", one))["pattern"]["0"] == "anticommute",
        algebra_item(("a5", "e1+e10", two))["pattern"]["0"] == "neither",
        "Z2 the reference block at t = 1 against t = 2",
    )
    control(
        formula_item(("a5", "e1+e9", two))["step_is_the_quaternion_form"],
        not formula_item(("a5", "e1+e10", two))["step_is_the_quaternion_form"],
        "Z7 quaternion form against the commuting block",
    )
    numeric = numeric_item(("a5", 2))
    control(
        numeric["steps"]["7"]["below_budget"] and not numeric["steps"]["7"]["above_budget"],
        numeric["steps"]["6"]["above_budget"] and not numeric["steps"]["6"]["below_budget"],
        "Z10 budget at seven steps against six",
    )
    control(
        float(numeric["steps"]["1"]["contrast"]) == 0,
        float(numeric["steps"]["2"]["contrast"]) != 0,
        "Z8 zero contrast at one step against two",
    )
    control(
        echo_item(("a5", "e1+e10", one))["orthogonal"],
        not echo_item(("a5", "e1+e10", two))["orthogonal"]
        and echo_item(("plane2", "e1+e10", one))["plus_one"] != echo_item(("a5", "e1+e10", one))["plus_one"],
        "Z13, Z15 the echo against t = 2 and the plane of e_2",
    )
    control(
        far_changes_nothing() and reversed_products("far") == [[2, 4], [4, 2]],
        reversed_products("a5") == [] and operators("plane2", "e1+e10", one) != operators("a5", "e1+e10", one),
        "Z14 the far mutant against the plane of e_2",
    )
    result = build_result()
    validate(result)
    for name, path, value in (
        ("a tampered quartic coefficient", ("algebra", "a5 e1+e10 1", "probe", "quartic"), "4/3"),
        ("a tampered budget flag", ("theta_quarter", "a5 2", "steps", "6", "below_budget"), True),
        ("a tampered echo", ("echo", "a5 e1+e9 1", "plus_one"), [4]),
        ("a tampered block comparison", ("eight_blocks", "e1+e10 2", "steps", "8", "commuting_entries_agree"), False),
    ):
        tampered = copy.deepcopy(result)
        target = tampered
        for part in path[:-1]:
            target = target[part]
        target[path[-1]] = value
        control(not rejects(result), rejects(tampered), f"validate against {name}")
    print(f"a5_zero_divisor_clock self-test: {controls} controls passed")


def serialize(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=1, sort_keys=True) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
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
