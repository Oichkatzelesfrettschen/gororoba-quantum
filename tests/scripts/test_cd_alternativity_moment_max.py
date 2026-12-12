"""Tests of scripts/cd_alternativity_moment_max.py on constructed fixtures: the gradient, exact values, witnesses, the
certificate recheck and the verdicts. The retained record replays in gate core-cd-alternativity-max."""

from __future__ import annotations

import copy
import math
import sys
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Any

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import cd_alternativity_moment_max as amax  # noqa: E402
from cd_left_gram_spectrum import left_matrix, table_for  # noqa: E402

WITNESS_32 = {1: 1, 10: 1, 18: 1, 25: -1}


def vector(entries: dict[int, int], dim: int) -> list[int]:
    out = [0] * dim
    for i, s in entries.items():
        out[i] = s
    return out


@cache
def lift_64() -> tuple[int, ...]:
    """(a, e_16 a) in A_6 for the A_5 witness a: the Theorem 8.2 doubling, in integers."""
    a = np.array(vector(WITNESS_32, 32), dtype=np.int64)
    e16 = left_matrix(table_for(32).astype(np.int64), np.eye(32, dtype=np.int64)[16])
    return tuple(int(x) for x in np.concatenate([a, e16 @ a]))


def certificate(numerators: list[int], dim: int) -> dict[str, Any]:
    value = amax.exact_value(numerators, dim)
    return {
        "numerators": [str(x) for x in numerators],
        "value": f"{value.numerator}/{value.denominator}",
        "value_float": float(value),
        "above_bound": value > amax.bound(dim),
        "deficit_float": float(amax.bound(dim) - value),
    }


@cache
def fixture_base() -> dict[str, Any]:
    """A record whose every prediction holds, built from exact witnesses at d = 4 to 64."""
    points = {
        4: vector({0: 1}, 4),
        8: vector({0: 1}, 8),
        16: vector({1: 1, 10: 1}, 16),
        32: vector(WITNESS_32, 32),
        64: list(lift_64()),
    }
    rows = []
    for dim, numerators in points.items():
        kind = {"starts": 1, "max_excess": 0.0, "max_deficit": 0.0, "reach_bound": 1, "above_bound": 0}
        if dim >= 16:
            kind["max_spectrum_distance_at_bound"] = 0.0
        row: dict[str, Any] = {
            "dim": dim,
            "bound": str(amax.bound(dim)),
            "starts": {name: dict(kind) for name in ("gaussian", "mixed", "two_blade")},
            "best_gap": 0.0,
            "best_spectrum": amax.zero_divisor_spectrum(dim) if dim >= 16 else [1.0] * dim,
            "certificate": certificate(numerators, dim),
        }
        if dim >= 16:
            row.update(
                spectrum_distance=0.0, hessian_top=0.0, hessian_null=11, hessian_bottom=-1.0, hessian_top_nonnull=-1.0
            )
        rows.append(row)
    witnesses = [
        {"dim": 16, "reaches_bound": True},
        {"dim": 32, "reaches_bound": True, "supports_are_assessor_lifts": True},
    ]
    record: dict[str, Any] = {"search": rows, "witnesses": witnesses}
    record["verdicts"] = amax.verdicts(record)
    return record


def fixture() -> dict[str, Any]:
    return copy.deepcopy(fixture_base())


def mutated(path: tuple[Any, ...], value: Any) -> dict[str, Any]:
    record = fixture()
    node: Any = record
    for key in path[:-1]:
        node = node[key]
    node[path[-1]] = value
    return record


def test_self_test() -> None:
    amax.self_test()


def test_bounds_and_spectra() -> None:
    if [amax.bound(d) for d in (4, 8, 16, 32, 64)] != [4, 8, 24, 88, 344]:
        raise AssertionError("bounds")
    for dim in (16, 32, 64):
        spectrum = amax.zero_divisor_spectrum(dim)
        if Fraction(sum(x * x for x in spectrum)).limit_denominator() != amax.bound(dim):
            raise AssertionError(dim)


def test_witnesses_reach_the_bound() -> None:
    if amax.exact_value(vector(WITNESS_32, 32), 32) != 88:
        raise AssertionError("the A_5 witness")
    if tuple(sorted(WITNESS_32)) not in amax.lift_supports(32) or len(amax.lift_supports(32)) != 42:
        raise AssertionError("the witness support is not an assessor lift")
    if amax.exact_value(list(lift_64()), 64) != 344:
        raise AssertionError("the A_6 lift of the witness")


def test_float_value_matches_exact() -> None:
    rng = np.random.default_rng(amax.SEED)
    integers = [int(x) for x in rng.integers(-3, 4, size=32)]
    table = table_for(32).astype(np.float64)
    value = amax.value_and_gradient(np.array(integers, dtype=np.float64), table)[0]
    if abs(value - float(amax.exact_value(integers, 32))) > 1e-9:
        raise AssertionError(value)


def test_fixture_passes_every_prediction() -> None:
    verdicts = fixture()["verdicts"]
    if not all(verdicts[k] for k in ("C1", "C2", "P1", "P2", "P3_bound", "P3_reach", "P4")):
        raise AssertionError(verdicts)
    amax.recheck_certificates(fixture())


@pytest.mark.parametrize(
    ("field", "value"),
    [("value", "89/1"), ("above_bound", True), ("numerators", ["1", "1"] + ["0"] * 30)],
)
def test_certificate_recheck_rejects_a_changed_certificate(field: str, value: Any) -> None:
    with pytest.raises((RuntimeError, ValueError)):
        amax.recheck_certificates(mutated(("search", 3, "certificate", field), value))


@pytest.mark.parametrize(
    ("verdict", "path", "value"),
    [
        ("C1", ("search", 1, "starts", "gaussian", "max_deficit"), 4e-5),
        ("C1", ("search", 0, "starts", "mixed", "max_excess"), 2e-9),
        ("C1", ("search", 1, "starts"), {}),
        ("C2", ("search", 2, "certificate", "above_bound"), True),
        ("C2", ("search", 2, "best_gap"), 0.1),
        ("P1", ("search", 3, "starts", "gaussian", "max_excess"), 1e-8),
        ("P1", ("search", 3, "starts", "two_blade", "above_bound"), 1),
        ("P1", ("search", 3, "starts", "mixed", "max_excess"), math.nan),
        ("P1", ("search", 3, "certificate", "above_bound"), True),
        ("P1", ("search", 3, "bound"), "89"),
        ("P2", ("search", 3, "best_gap"), 0.1),
        ("P2", ("search", 3, "spectrum_distance"), 1e-3),
        ("P2", ("search", 3, "best_spectrum"), [88.0] + [0.0] * 31),
        ("P3_bound", ("search", 4, "starts", "gaussian", "max_excess"), 1.0),
        ("P3_reach", ("search", 4, "best_gap"), math.nan),
        (
            "P3_reach",
            ("search", 4, "starts"),
            {k: {"starts": 1, "max_excess": 0.0, "above_bound": 0, "reach_bound": 0} for k in ("gaussian", "mixed")},
        ),
        ("P4", ("search", 4, "hessian_top"), 1.0),
        ("P4", ("search", 3, "hessian_bottom"), 1.0),
        ("P4", ("search", 3, "hessian_top"), True),
    ],
)
def test_verdicts_reject_a_failing_record(verdict: str, path: tuple[Any, ...], value: Any) -> None:
    if amax.verdicts(mutated(path, value))[verdict]:
        raise AssertionError(f"{verdict} stood after {path} = {value!r}")


def test_compare_skips_only_platform_certificate_fields() -> None:
    record = fixture()
    other = copy.deepcopy(record)
    other["search"][1]["certificate"]["numerators"] = ["1"] * 8
    amax.compare(other, record)
    other["search"][1]["certificate"]["above_bound"] = True
    with pytest.raises(RuntimeError):
        amax.compare(other, record)


def test_reflected_gram_overlap() -> None:
    from flint import fmpz_mat

    def gram(a: np.ndarray) -> np.ndarray:
        left = left_matrix(table_for(len(a)), a)
        return left.T @ left

    # At d <= 64 and |a_i| <= 3 a Gram entry is at most 576 in magnitude.
    for d in (16, 32, 64):
        h = d // 2
        x = (np.arange(d, dtype=np.int64) * 5) % 7 - 3
        g = gram(x)
        units = np.eye(d, dtype=np.int64)
        j_matrix = left_matrix(table_for(d), units[h])
        right = np.column_stack([left_matrix(table_for(d), row) @ x for row in units])
        if not np.array_equal(right.T @ right, g) or not np.array_equal(g @ j_matrix, j_matrix @ g):
            raise AssertionError("right Gram or complex structure")
        rho = np.ones(d, dtype=np.int64)
        rho[h:] = -1
        reflected = rho[:, None] * g * rho
        lower = gram(x[:h]) + gram(x[h:])
        if not np.array_equal(g + reflected, 2 * np.kron(np.eye(2, dtype=np.int64), lower)):
            raise AssertionError("pinching")
        if int(np.sum(g * reflected)) < 2 * int(x @ x) ** 2 or np.array_equal(g, reflected):
            raise AssertionError("overlap or trivial reflection")
        axes = np.eye(d, dtype=np.int64)[:, [0, h]]
        if not np.array_equal(g[:, [0, h]], int(x @ x) * axes):
            raise AssertionError("scalar axes")
    for point in (vector({1: 1, 10: 1}, 16), vector(WITNESS_32, 32), list(lift_64())):
        x = np.array(point, dtype=np.int64)
        d = len(x)
        g = gram(x)
        cap = g - (d // 8) * int(x @ x) * np.eye(d, dtype=np.int64)
        basis, count = fmpz_mat(cap.tolist()).nullspace()
        if count != 4:
            raise AssertionError("cap dimension")
        for j in range(count):
            v = np.array([int(basis[i, j]) for i in range(d)], dtype=object)
            if not np.any(g @ v):
                raise AssertionError("unreflected control")
            v[d // 2 :] *= -1
            if np.any(g @ v):
                raise AssertionError("reflection misses kernel")


def test_reflected_coefficients() -> None:
    from cd_core import sedenion_zero_divisor_corpus

    def left(x: np.ndarray) -> np.ndarray:
        return left_matrix(table_for(len(x)), x)

    def square(x: np.ndarray) -> int:
        return int(np.sum(x * x))

    def check(u: np.ndarray, v: np.ndarray) -> int:
        n = int(u @ u)
        if n == 0 or n != v @ v or u @ v or u[0] or v[0]:
            raise AssertionError("orthogonal pure inputs")
        p, q = left(u), left(v)
        t = square(p @ v)
        first, second = p.T @ p, q.T @ q
        z = p @ q + q @ p
        if min(square(first - second), square(z)) * n**2 < 4 * (n**2 - t) ** 2:
            raise AssertionError("paired extrema")

        def predicted(coefficient: int, scale: int) -> int:
            mixed = 6 * int(np.sum(first * second)) - square(z) - coefficient * t
            return 2 * (square(first) + scale**4 * square(second) + scale**2 * mixed)

        for b in (1, 2):
            x = np.concatenate([u, b * v])
            g = left(x).T @ left(x)

            if square(g) != predicted(16, b) or (t > 0 and square(g) == predicted(15, b)):
                raise AssertionError("mixed coefficient")
            rotated = np.concatenate([3 * u + 4 * b * v, 3 * b * v - 4 * u])
            if not np.array_equal(left(rotated).T @ left(rotated), 25 * g):
                raise AssertionError("rotation")
        return t

    i, j, s, k, ell, r = sedenion_zero_divisor_corpus()[0]
    if check(np.array(vector({i: 1, j: s}, 16)), np.array(vector({k: 1, ell: r}, 16))) != 0:
        raise AssertionError("expected zero product")
    if check(np.array(vector({1: 1, 10: 1}, 16)), np.array(vector({4: 1, 15: 1}, 16))) != 8:
        raise AssertionError("normalized t = 2")
    middle_u = np.array(vector({1: 1, 2: 1, 3: 1, 10: 1}, 16))
    middle_v = np.array(vector({4: 1, 5: 1, 6: 1, 15: -1}, 16))
    if check(middle_u, middle_v) != 8:
        raise AssertionError("normalized t = 1/2")
    halves = np.array(lift_64()).reshape(2, 32)
    if check(halves[0], halves[1]) != 16:
        raise AssertionError("maximizer")
    for d in (8, 16, 32):
        u = np.arange(d, dtype=np.int64) % 5 - 2
        u[:2] = 0
        v = u.reshape(-1, 2)[:, ::-1] * np.array([1, -1])
        check(u, v.ravel())
