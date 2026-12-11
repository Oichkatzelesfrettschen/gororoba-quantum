"""Exact small-support tests of the Gram moment and the compressed twist traces. No draws."""

import argparse
import itertools
import json
import math
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path
from typing import Any

import a5_twist_invariants as twist
import cd_alternativity_moment_max as moment
import numpy as np
from flint import fmpq_mat

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gororoba_quantum"))
import parallel  # noqa: E402


def require(condition: bool, reason: str) -> None:
    if not condition:
        raise ValueError(reason)


def critical(dim: int, x: list[int]) -> dict[str, Any]:
    """For F=tr((L^t L)^2), evaluate D=|x|^2 grad F/4-Fx and two-sided coordinate curvature."""
    table = moment.table_for(dim).astype(np.int64)
    require(len(x) == dim and dim <= 64 and max(map(abs, x)) == 1, "small coordinates")
    # At d <= 64 and entries bounded by 1, Gram entries are at most 64,
    # and even the scaled contractions below are bounded by 16 * 64^6.
    point = np.array(x, dtype=np.int64)
    left = moment.left_matrix(table, point)
    gram = left.T @ left
    f = int(np.sum(gram * gram))
    norm = int(point @ point)
    grad = norm * moment.gather(left @ gram, table) - f * point
    curvatures = {}
    for j in range(dim):
        if x[j]:
            continue
        unit = moment.left_matrix(table, np.eye(dim, dtype=np.int64)[j])
        if x[0] == 1 and norm == 1:
            require(np.array_equal(unit, -unit.T), "pure generator is skew")
        cross = left.T @ unit + unit.T @ left
        # Coefficient of t^2 in R(x+t e_j), multiplied by norm^3.
        curvatures[j] = norm * (int(np.sum(cross * cross)) + 2 * int(np.trace(gram))) - 2 * f
    low = min(curvatures, key=lambda j: curvatures[j])
    high = max(curvatures, key=lambda j: curvatures[j])
    value = Fraction(f, norm**2)
    require(value == moment.exact_value(x, dim), "independent integer value")
    return {
        "point": x,
        "R": str(value),
        "gradient_max": int(np.max(np.abs(grad))),
        "low": [low, curvatures[low]],
        "high": [high, curvatures[high]],
    }


def lift(i: int) -> dict[str, Any]:
    x = [int(j in (1, 10)) for j in range(32)]
    y = [x[i ^ j] * twist.cd_core.cd_sign(32, i, i ^ j) for j in range(32)]
    row = critical(64, x + y)
    if i == 16:
        z = x + y
        v = [int(k == 18) - int(k == 25) for k in range(64)]

        def quartic(t: int) -> Fraction:
            point = [a + t * b for a, b in zip(z, v, strict=True)]
            return moment.exact_value(point, 64) * sum(a * a for a in point) ** 2

        f = quartic(0)
        quadratic = (quartic(1) + quartic(-1)) / 2 - f - moment.exact_value(v, 64) * 4
        row["mixed"] = str(4 * quadratic - 4 * f)
    return row


def signs(support: tuple[int, ...]) -> list[int]:
    products = []
    for rest in itertools.product((-1, 1), repeat=3):
        x = [0] * 32
        for j, s in zip(support, (1, *rest), strict=True):
            x[j] = s
        if moment.exact_value(x, 32) == 88:
            products.append(math.prod(rest))
    return products


def compressed(name: str) -> dict[str, Any]:
    q = twist.twist("scalar:1" if name == "cross" else name, 32)
    if name == "cross":
        q[1][9] = q[9][1] = Fraction(1, 5)
    row: dict[str, Any] = {"name": name, "full": twist.invariant(32, q)}
    for label, bit, start in (("low", 16, 0), ("high", 16, 16), ("P0", 8, 0), ("P1", 8, 8)):
        block = [
            [entry if ((j + 1) ^ (k + 1)) & bit == 0 else Fraction(0) for k, entry in enumerate(line)]
            for j, line in enumerate(q)
        ]
        terms = []
        for i in (1, 2):
            left = twist.left_operator(32, i, q)
            indices = [idx for idx in range(32) if idx & bit == start]
            m = fmpq_mat([[left[j, k] for k in indices] for j in indices])
            stripped = twist.left_operator(32, i, block)
            require(all(left[j, k] == stripped[j, k] for j in indices for k in indices), "cross-block leakage")
            gram = m.transpose() * m
            tr = twist.trace(gram)
            fixed = 0 if start else 2
            s = tr + twist.trace(m * m)
            v = (twist.trace(gram * gram) - fixed) / (16 - fixed) - ((tr - fixed) / (16 - fixed)) ** 2
            terms.append((s, v))
        j_value = sum(s + v * v for s, v in terms)
        row[label] = {"J": str(j_value), "SV": [[str(s), str(v)] for s, v in terms]}
    leading = twist.invariant(16, [line[:15] for line in q[:15]])
    require(row["low"]["J"] == leading["J"], "lower J")
    return row


def build() -> dict[str, Any]:
    blades = [(16, s) for s in itertools.combinations(range(16), 4)]
    histogram = Counter(str(row["counts"].get("24", 0)) for row in parallel.ordered_map(moment.witness_item, blades))
    supports = sorted(moment.lift_supports(32))
    return {
        "counts": dict(histogram),
        "lift_products": parallel.ordered_map(signs, supports, min_items=2),
        "identity": critical(16, [1] + [0] * 15),
        "source": critical(32, [int(j in (1, 10)) for j in range(32)]),
        "e16": lift(16),
        "e1": lift(1),
        "slices": parallel.ordered_map(compressed, [*twist.GENERIC_TWISTS, *twist.LEVEL5_TWISTS, "cross"], min_items=2),
    }


def validate(data: dict[str, Any]) -> None:
    require(data["counts"] == {"0": 1589, "4": 21, "8": 210}, "support census")
    require(data["lift_products"] == [[-1] * 4] * 42, "sign characterization")
    for key, value in (("identity", "16"), ("source", "48"), ("e16", "184")):
        point = data[key]
        require(point["gradient_max"] == 0 and point["R"] == value, "critical value")
    require(data["identity"]["low"][1] == data["identity"]["high"][1] == 0, "identity axes")
    require(data["source"]["low"][1] < 0 < data["source"]["high"][1], "source saddle")
    require(data["e16"]["low"][1] < 0 and data["e16"]["mixed"] == "5120", "image saddle")
    require(data["e1"]["R"] == "92" and data["e1"]["gradient_max"] == 448, "alternative lift")
    cases = {row["name"]: row for row in data["slices"]}
    half = cases["two_value_half"]
    require(half["full"]["J"] == "6272/625" and half["low"]["J"] == half["high"]["J"] == "0", "half twist")
    cross = cases["cross"]
    require(
        cross["full"]["J"] != "0" and cross["low"]["J"] != "0" and cross["P0"]["J"] == cross["P1"]["J"] == "0",
        "cross twist",
    )
    for name in ("scalar:2", "scalar:1/2"):
        require(all(cases[name][block]["J"] == "0" for block in ("low", "high", "P0", "P1")), "scalar")


def main() -> None:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    data = build()
    validate(data)
    text = json.dumps(data, sort_keys=True, indent=1, allow_nan=False) + "\n"
    if args.out:
        args.out.write_text(text)
    elif args.check:
        require(args.check.read_bytes() == text.encode(), "changed record")
    else:
        for key in ("counts", "lift_products", "e16", "slices", "mixed"):
            bad = {**data, key: []}
            if key in ("e16", "mixed"):
                bad = {**data, "e16": {**data["e16"], ("mixed" if key == "mixed" else "R"): "0"}}
            if key == "slices":
                bad = {**data, "slices": [{**row, "low": {"J": "1"}} for row in data["slices"]]}
            try:
                validate(bad)
            except ValueError:
                continue
            raise ValueError("accepted empty control")


if __name__ == "__main__":
    main()
