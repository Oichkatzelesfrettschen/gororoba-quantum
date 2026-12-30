"""Record of the path sampler below the frontier x = n: its exact second moment between the floor and the proved bound.

Claim. docs/evidence/cd-gram-sampler-frontier/predictions.md states Q0 to Q4, committed before this producer and before
any cell below the frontier was computed. The supports are identifiers of two retained records: the twelve
supports at n = 5 to 7 of the moment-scaling record and the four at n = 8 of the moment-levels record. For each
support and degree k of degrees_for the producer computes the truncation degree J, the normalization N_J, the exact
E[X^2] / N_J^2 of the monomial path sampler by the block route of the moment-levels producer, its ratio to the floor
mu 4^(-n), and the sample count for additive error 1/100 together with its floor and proved bounds.

Arithmetic. Exact: characteristic polynomials, power sums, truncation degrees, lambda brackets, block power sums, second
moments (Fraction), fixed dimensions. Float, rounded before it is written: logarithms and x (units of 1e-6). Independent
items map through parallel.ordered_map; results do not depend on the worker count.

    "$PYTHON" -B -W error scripts/cd_gram_sampler_frontier.py --out PATH
    "$PYTHON" -B -W error scripts/cd_gram_sampler_frontier.py --check PATH
    "$PYTHON" -B -W error scripts/cd_gram_sampler_frontier.py --self-test
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "scripts"))

import cd_gram_chebyshev_moments as gram_record  # noqa: E402
import cd_gram_moment_levels as levels  # noqa: E402

import parallel  # noqa: E402

SCALING_RECORD = "docs/evidence/cd-gram-moment-scaling/result.json"
LEVELS_RECORD = "docs/evidence/cd-gram-moment-levels/result.json"
SOURCES = (
    "gororoba_quantum/cd_core.py",
    "gororoba_quantum/parallel.py",
    "scripts/cd_gram_chebyshev_moments.py",
    "scripts/cd_gram_moment_levels.py",
    "scripts/cd_gram_sampler_frontier.py",
    SCALING_RECORD,
    LEVELS_RECORD,
)
GRID = levels.GRID
MICRO = 10**6
NANO = 10**9
EPSILON_LOG2 = math.log2(100)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def micro(value: float) -> int:
    return round(value * MICRO)


def degrees_for(n: int, m: int) -> tuple[int, ...]:
    """k = 8 and 16 on every support, and 32 on the supports of size 4n, as the predictions state."""
    return (8, 16, 32) if m == 4 * n else (8, 16)


def supports() -> list[tuple[int, tuple[int, ...]]]:
    scaling = json.loads((ROOT / SCALING_RECORD).read_text(encoding="utf-8"))
    level = json.loads((ROOT / LEVELS_RECORD).read_text(encoding="utf-8"))
    out = [(m["n"], tuple(m["support"])) for m in scaling["moment"]]
    out += [(8, tuple(m["support"])) for m in level["moment"]]
    return out


def prep_item(item: tuple[int, tuple[int, ...]]) -> dict[str, Any]:
    n, support = item
    m = len(support)
    poly = gram_record.gram(n, gram_record.units(support)).charpoly()
    ks = degrees_for(n, m)
    sums = gram_record.power_sums(poly, max(ks))
    return {
        "n": n,
        "support": list(support),
        "m": m,
        "letters": [list(pair) for pair in levels.letters(n, support)],
        "exact_floor": levels.largest_root_floor(levels.radical(poly), m - 1, m * m),
        "degrees": {str(k): levels.truncation(sums, levels.chebyshev(k), m * m, 1 << n) for k in ks},
    }


def moment(prep: dict[str, Any], blocks: list[tuple[list[int], int]], k_text: str) -> Fraction:
    """E[X^2] / N_J^2 = sum_j pi_j q_j with q_j = sum_d tr (M_1 T_d)^j / (M_1^j 4^n), exact."""
    m, count, n = prep["m"], len(prep["letters"]), prep["n"]
    degree = prep["degrees"][k_text]
    coefficients = levels.chebyshev(int(k_text))
    weights = [abs(coefficients[j]) * m ** (2 * (degree - j)) for j in range(degree + 1)]
    total = sum(w * count**j for j, w in enumerate(weights))
    return sum(
        (Fraction(weights[j] * sum(s[j] for s, _ in blocks), total * 4**n) for j in range(degree + 1)), Fraction(0)
    )


def enumerated_moment(prep: dict[str, Any], k_text: str) -> Fraction:
    """E[X^2] / N_J^2 = sum_j pi_j q_j with every q_j by enumerating the words of length j: the control of moment."""
    m, count = prep["m"], len(prep["letters"])
    degree = prep["degrees"][k_text]
    coefficients = levels.chebyshev(int(k_text))
    weights = [abs(coefficients[j]) * m ** (2 * (degree - j)) * count**j for j in range(degree + 1)]
    letters = [tuple(pair) for pair in prep["letters"]]
    q = [Fraction(1)] + [levels.enumerated_q(prep["n"], letters, j) for j in range(1, degree + 1)]
    return sum((Fraction(w) * qj for w, qj in zip(weights, q, strict=True)), Fraction(0)) / sum(weights)


def summary_item(prep: dict[str, Any], blocks: list[tuple[list[int], int]]) -> dict[str, Any]:
    n, m, count = prep["n"], prep["m"], len(prep["letters"])
    mu = sum(dim for _, dim in blocks)
    s0 = (prep["exact_floor"] + 0.5) / (GRID * m * m)
    combined = levels.moment_combine(prep, blocks)
    cells = {}
    for k_text, degree in prep["degrees"].items():
        second = moment(prep, blocks, k_text)
        ratio = second * 4**n / mu
        expected = combined["degrees"][k_text]
        require(
            (expected["floor_ratio_nano"], expected["ceiling_ratio_nano"])
            == (int(ratio * NANO // 1), -int(-ratio * NANO // 1)),
            "moment agrees with moment_combine at both bracket ends",
        )
        coefficients = levels.chebyshev(int(k_text))
        norm = sum(abs(coefficients[j]) * count**j * m ** (2 * (degree - j)) for j in range(degree + 1))
        log_norm = math.log(norm) - 2 * degree * math.log(m)
        x = int(k_text) * s0
        cells[k_text] = {
            "degree": degree,
            "x_micro": micro(x),
            "log_norm_micro": micro(log_norm),
            "rate_micro": micro(log_norm / x),
            "moment_bracket_nano": [int(second * NANO // 1), -int(-second * NANO // 1)],
            "ratio_bracket_nano": [int(ratio * NANO // 1), -int(-ratio * NANO // 1)],
            "log2_samples_micro": micro(math.log2(second) + 2 * log_norm / math.log(2) + 2 * EPSILON_LOG2),
            "log2_floor_bound_micro": micro(math.log2(mu) - 2 * n + 2 * log_norm / math.log(2) + 2 * EPSILON_LOG2),
            "log2_proved_bound_micro": micro(2 * log_norm / math.log(2) + 2 * EPSILON_LOG2),
        }
    return {"n": n, "support": prep["support"], "m": m, "exact_floor": prep["exact_floor"], "mu": mu, "cells": cells}


def sources() -> dict[str, str]:
    return {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() for path in SOURCES}


def build_result() -> dict[str, Any]:
    items = supports()
    preps = parallel.ordered_map(prep_item, items, 1)
    jobs = []
    for prep in preps:
        jmax = max(prep["degrees"].values())
        letters = tuple(tuple(pair) for pair in prep["letters"])
        jobs += [(prep["n"], letters, d, jmax) for d in range(1 << prep["n"])]
    blocks = parallel.ordered_map(levels.block_item, jobs, 1)
    rows, start = [], 0
    for prep in preps:
        per = 1 << prep["n"]
        rows.append(summary_item(prep, blocks[start : start + per]))
        start += per
    return {"schema": "cd-gram-sampler-frontier-v1", "sources": sources(), "rows": rows}


def x_bracket(row: dict[str, Any], k_text: str) -> tuple[Fraction, Fraction]:
    """The exact bracket of x = k lambda / m^2 from the lambda bracket (exact_floor, exact_floor + 1] / GRID."""
    scale = GRID * row["m"] * row["m"]
    return Fraction(int(k_text) * row["exact_floor"], scale), Fraction(int(k_text) * (row["exact_floor"] + 1), scale)


def verdicts(result: dict[str, Any]) -> dict[str, bool]:
    """Q1 to Q3 compare exact brackets; the frontier and Q4 read the conservative ends of the x bracket."""
    rows = result["rows"]
    cells = [(r, k, c) for r in rows for k, c in r["cells"].items()]
    at8 = [c for _, k, c in cells if k == "8"]
    # A cell enters Q4 when its x bracket reaches 1 anywhere, so a bracket straddling 1 is checked, not dropped.
    wide = [(r, k, c) for r, k, c in cells if x_bracket(r, k)[1] >= 1]

    def rate_inside(r: dict[str, Any], k: str, c: dict[str, Any]) -> bool:
        low, high = x_bracket(r, k)
        log_norm = Fraction(c["log_norm_micro"], MICRO)
        return 2 <= log_norm / high and log_norm / low <= 6

    return {
        "below_frontier": bool(cells) and all(x_bracket(r, k)[1] < r["n"] for r, k, _ in cells),
        "Q1": bool(cells) and all(c["moment_bracket_nano"][1] <= NANO for _, _, c in cells),
        "Q2": bool(cells) and all(c["ratio_bracket_nano"][0] >= NANO for _, _, c in cells),
        "Q3": bool(at8) and all(c["ratio_bracket_nano"][0] >= 10 * NANO for c in at8),
        "Q4": bool(wide) and all(rate_inside(r, k, c) for r, k, c in wide),
    }


def validate(result: dict[str, Any]) -> None:
    """Structure, the supports, every derived field against the fields it comes from, and the verdicts."""
    require(result["schema"] == "cd-gram-sampler-frontier-v1", "schema")
    require(result["sources"] == sources(), "source digests")
    require([(r["n"], tuple(r["support"])) for r in result["rows"]] == supports(), "supports")
    for r in result["rows"]:
        require(r["m"] == len(r["support"]) and r["mu"] >= 1 and r["exact_floor"] > 0, "row fields")
        require(sorted(r["cells"]) == sorted(str(k) for k in degrees_for(r["n"], r["m"])), "degrees")
        for k_text, c in r["cells"].items():
            require(0 <= c["degree"] <= int(k_text), "truncation degree")
            for name in ("moment_bracket_nano", "ratio_bracket_nano"):
                low, high = c[name]
                require(0 <= low <= high <= low + 1, f"{name} order and width")
            ratio_from_moment = Fraction(c["moment_bracket_nano"][0], NANO) * 4 ** r["n"] / r["mu"]
            require(abs(ratio_from_moment * NANO - c["ratio_bracket_nano"][0]) <= 4 ** r["n"], "moment and ratio")
            require(c["x_micro"] > 0, "positive x")
            x = int(k_text) * (r["exact_floor"] + 0.5) / (GRID * r["m"] * r["m"])
            require(abs(c["x_micro"] - x * MICRO) <= 2, "x")
            x_value, log_value = c["x_micro"] / MICRO, abs(c["log_norm_micro"]) / MICRO
            # Each stored field rounds to 1e-6, so the recomputed rate carries 0.5 (1 / x + |ln N_J| / x^2) micro-units.
            slack = 2 + 0.5 * (1 / x_value + log_value / x_value**2) + 1
            require(abs(c["rate_micro"] - c["log_norm_micro"] / c["x_micro"] * MICRO) <= slack, "rate")
            log2_norm = 2 * c["log_norm_micro"] / MICRO / math.log(2)
            second = c["moment_bracket_nano"][1] / NANO
            fields = {
                "log2_proved_bound_micro": log2_norm + 2 * EPSILON_LOG2,
                "log2_floor_bound_micro": math.log2(r["mu"]) - 2 * r["n"] + log2_norm + 2 * EPSILON_LOG2,
                "log2_samples_micro": math.log2(second) + log2_norm + 2 * EPSILON_LOG2,
            }
            for name, value in fields.items():
                require(abs(c[name] - value * MICRO) <= 8, name)
    require(result["verdicts"] == verdicts(result), "verdicts")


def serialize(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=1, sort_keys=True, allow_nan=False) + "\n"


def self_test() -> None:
    """Each detector reads a known input and rejects a changed one."""
    n, support = 4, (1, 2, 5, 10, 12, 15)
    prep = prep_item((n, support))
    jmax = max(prep["degrees"].values())
    letters = tuple(tuple(pair) for pair in prep["letters"])
    blocks = [levels.block_item((n, letters, d, jmax)) for d in range(1 << n)]
    q, _ = levels.block_q(n, [tuple(pair) for pair in letters], jmax)
    for j in (1, 2):
        require(q[j] == levels.enumerated_q(n, [tuple(pair) for pair in letters], j), "block q_j against enumeration")
    small = prep_item((4, (1, 2, 10)))
    small_letters = tuple(tuple(pair) for pair in small["letters"])
    small_blocks = [levels.block_item((4, small_letters, d, small["degrees"]["8"])) for d in range(16)]
    require(moment(small, small_blocks, "8") == enumerated_moment(small, "8"), "moment against word enumeration")
    row = summary_item(prep, blocks)
    for c in row["cells"].values():
        require(c["moment_bracket_nano"][1] <= NANO, "E[X^2] / N_J^2 <= 1")
    dropped = dict(prep, letters=prep["letters"][:-1])
    short = [levels.block_item((n, tuple(tuple(p) for p in dropped["letters"]), d, jmax)) for d in range(1 << n)]
    require(moment(dropped, short, "8") != moment(prep, blocks, "8"), "a dropped letter changes the moment")
    require(degrees_for(5, 20) == (8, 16, 32) and degrees_for(5, 10) == (8, 16), "degrees")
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
