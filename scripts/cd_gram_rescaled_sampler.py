"""Record of the Chebyshev-rescaled path sampler beside the monomial one: exact second moments and sample counts.

Claim. docs/evidence/cd-gram-rescaled-sampler/predictions.md states R0 to R4, committed before this producer.
With h = exact_floor / 2048 and B = (A - h I) / h, tr T_k(A / m^2) / 2^n = sum_l gamma_l tr T_l(B) / 2^n exactly;
the sampler draws l, a degree of T_l and that many letters of B (the identity with weight (m - h) / h, each
defect letter with weight 1 / h) by absolute weight. The producer computes, on the cells of the sampler-frontier
and moment-scaling records, the truncation L, the normalization N, the exact E[X^2] / N^2 by a weighted block
route, and the sample count, beside the monomial sampler's values read from those records.

Arithmetic. Exact: characteristic polynomials, power sums, the Chebyshev coefficients gamma_l, traces of T_l(B), the
truncation, N and the second moment (Fraction). Float, rounded before it is written: logarithms and x (units of 1e-6).
Independent items map through parallel.ordered_map; results do not depend on the worker count.

    "$PYTHON" -B -W error scripts/cd_gram_rescaled_sampler.py --out PATH
    "$PYTHON" -B -W error scripts/cd_gram_rescaled_sampler.py --check PATH
    "$PYTHON" -B -W error scripts/cd_gram_rescaled_sampler.py --self-test
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np
from flint import fmpz_mat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "scripts"))

import cd_gram_chebyshev_moments as gram_record  # noqa: E402
import cd_gram_moment_levels as levels  # noqa: E402
import cd_gram_sampler_frontier as frontier  # noqa: E402

import parallel  # noqa: E402

FRONTIER_RECORD = "docs/evidence/cd-gram-sampler-frontier/result.json"
SCALING_RECORD = "docs/evidence/cd-gram-moment-scaling/result.json"
SOURCES = (
    "gororoba_quantum/cd_core.py",
    "gororoba_quantum/parallel.py",
    "scripts/cd_gram_chebyshev_moments.py",
    "scripts/cd_gram_moment_levels.py",
    "scripts/cd_gram_sampler_frontier.py",
    "scripts/cd_gram_rescaled_sampler.py",
    FRONTIER_RECORD,
    SCALING_RECORD,
)
GRID = levels.GRID
ABOVE = (112, 224)
TOLERANCE = Fraction(1, 1000)
MICRO = 10**6
NANO = 10**9
EPSILON_LOG2 = math.log2(100)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def micro(value: float) -> int:
    return round(value * MICRO)


def log_fraction(value: Fraction) -> float:
    """ln of a positive Fraction whose parts may exceed the float range."""
    return math.log(value.numerator) - math.log(value.denominator)


def degrees_for(n: int, m: int) -> tuple[int, ...]:
    return frontier.degrees_for(n, m) + (ABOVE if n <= 7 else ())


def supports() -> list[tuple[int, tuple[int, ...]]]:
    return frontier.supports()


def chebyshev_basis(coefficients: list[Fraction]) -> list[Fraction]:
    """The coefficients in the Chebyshev basis T_l of a polynomial given in powers of t (Horner with t T_l)."""
    out: list[Fraction] = []
    for a in reversed(coefficients):
        shifted = [Fraction(0)] * (len(out) + 1)
        for index, c in enumerate(out):
            if index == 0:
                shifted[1] += c
            else:
                shifted[index + 1] += c / 2
                shifted[index - 1] += c / 2
        if not shifted:
            shifted = [Fraction(0)]
        shifted[0] += a
        out = shifted
    return out


def rescaled_coefficients(k: int, a: Fraction) -> list[Fraction]:
    """gamma_l with T_k(a (t + 1)) = sum_l gamma_l T_l(t)."""
    t_k = levels.chebyshev(k)
    powers = [Fraction(0)] * (k + 1)
    for j, c in enumerate(t_k):
        if c == 0:
            continue
        weight = c * a**j
        for i in range(j + 1):
            powers[i] += weight * math.comb(j, i)
    return chebyshev_basis(powers)


def prep_item(item: tuple[int, tuple[int, ...]]) -> dict[str, Any]:
    n, support = item
    m = len(support)
    poly = gram_record.gram(n, gram_record.units(support)).charpoly()
    ks = degrees_for(n, m)
    defect = [[p, q] for p, q in levels.letters(n, support) if p != q]
    return {
        "n": n,
        "support": list(support),
        "m": m,
        "exact_floor": levels.largest_root_floor(levels.radical(poly), m - 1, m * m),
        "power_sums": [int(s) for s in gram_record.power_sums(poly, max(ks))],
        "defect": defect,
        "degrees": list(ks),
    }


def traces_of_b(sums: list[int], h: Fraction, dim: int, top: int) -> list[Fraction]:
    """tr B^i / 2^n for i <= top, B = (A - h I) / h, from the power sums tr A^j."""
    return [
        sum((math.comb(i, j) * (-h) ** (i - j) * sums[j] for j in range(i + 1)), Fraction(0)) / (h**i * dim)
        for i in range(top + 1)
    ]


def truncation(prep: dict[str, Any], k: int) -> dict[str, Any]:
    """gamma_l, tr T_l(B) / 2^n, the exact moment and the least L whose partial sums stay within 1/1000 of it."""
    n, m, sums = prep["n"], prep["m"], prep["power_sums"]
    dim = 1 << n
    h = Fraction(prep["exact_floor"], 2 * GRID)
    gamma = rescaled_coefficients(k, h / (m * m))
    tb = traces_of_b(sums, h, dim, k)
    tau = [sum((Fraction(c) * tb[i] for i, c in enumerate(levels.chebyshev(ell))), Fraction(0)) for ell in range(k + 1)]
    exact = sum((Fraction(c * sums[j] * m ** (2 * (k - j))) for j, c in enumerate(levels.chebyshev(k))), Fraction(0))
    exact /= m ** (2 * k) * dim
    partial, least = Fraction(0), 0
    for ell in range(k + 1):
        partial += gamma[ell] * tau[ell]
        if abs(partial - exact) >= TOLERANCE:
            least = ell + 1
    return {"gamma": gamma, "tau": tau, "exact": exact, "L": least, "h": h}


def block_sums(item: tuple[int, tuple[tuple[int, int], ...], int, int, int, int]) -> list[int]:
    """Power sums to top of the integer block c_id I + c_letter sum_defect (ell (x) ell) on the sector v = u xor d."""
    n, defect, d, top, c_id, c_letter = item
    dim = 1 << n
    u = np.arange(dim)
    block = np.zeros((dim, dim), dtype=np.int64)
    for p, q in defect:
        w, s = levels.letter_map(n, p, q)
        np.add.at(block, (w, u), s * s[u ^ d])
    matrix = fmpz_mat((c_letter * block + c_id * np.eye(dim, dtype=np.int64)).tolist())
    return [int(x) for x in gram_record.power_sums(matrix.charpoly(), top)]


def weights(prep: dict[str, Any]) -> tuple[int, int, int]:
    """Integer identity weight, letter weight and their total Z = alpha F for h = F / 2048."""
    floor = prep["exact_floor"]
    c_id, c_letter = abs(2 * GRID * prep["m"] - floor), 2 * GRID
    return c_id, c_letter, c_id + c_letter * len(prep["defect"])


def monomial_cells() -> dict[tuple[int, tuple[int, ...], str], dict[str, int]]:
    out: dict[tuple[int, tuple[int, ...], str], dict[str, int]] = {}
    for row in json.loads((ROOT / FRONTIER_RECORD).read_text(encoding="utf-8"))["rows"]:
        for k, c in row["cells"].items():
            out[(row["n"], tuple(row["support"]), k)] = {
                "rate_micro": c["rate_micro"],
                "log2_samples_micro": c["log2_samples_micro"],
            }
    for row in json.loads((ROOT / SCALING_RECORD).read_text(encoding="utf-8"))["moment"]:
        for k in (str(x) for x in ABOVE):
            c = row["cells"][k]
            out[(row["n"], tuple(row["support"]), k)] = {
                "rate_micro": c["rate_micro"],
                "log2_samples_micro": c["log2_samples_micro"],
            }
    return out


def summary_item(prep: dict[str, Any], sums_by_block: list[list[int]]) -> dict[str, Any]:
    n, m = prep["n"], prep["m"]
    dim = 1 << n
    c_id, c_letter, total = weights(prep)
    top = len(sums_by_block[0]) - 1
    q = [Fraction(sum(s[i] for s in sums_by_block), total**i * dim * dim) for i in range(top + 1)]
    require(q[0] == 1, "q_0 = 1")
    h = Fraction(prep["exact_floor"], 2 * GRID)
    alpha = Fraction(total, prep["exact_floor"])
    monomial = monomial_cells()
    cells = {}
    for k in prep["degrees"]:
        trunc = truncation(prep, k)
        least = trunc["L"]
        require(least <= top, "the block route reaches the truncation")
        norm_l = [
            sum((abs(c) * alpha**i for i, c in enumerate(levels.chebyshev(ell))), Fraction(0))
            for ell in range(least + 1)
        ]
        norm = sum((abs(trunc["gamma"][ell]) * norm_l[ell] for ell in range(least + 1)), Fraction(0))
        second = (
            sum(
                (
                    abs(trunc["gamma"][ell]) * abs(c) * alpha**i * q[i]
                    for ell in range(least + 1)
                    for i, c in enumerate(levels.chebyshev(ell))
                    if c
                ),
                Fraction(0),
            )
            / norm
        )
        approx = sum((trunc["gamma"][ell] * trunc["tau"][ell] for ell in range(least + 1)), Fraction(0))
        x = k * (prep["exact_floor"] + 0.5) / (GRID * m * m)
        log_norm = log_fraction(norm)
        mono = monomial[(n, tuple(prep["support"]), str(k))]
        cells[str(k)] = {
            "L": least,
            "x_micro": micro(x),
            "log_norm_micro": micro(log_norm),
            "rate_micro": micro(log_norm / x),
            "moment_bracket_nano": [int(second * NANO // 1), -int(-second * NANO // 1)],
            "log2_samples_micro": micro(
                log_fraction(second) / math.log(2) + 2 * log_norm / math.log(2) + 2 * EPSILON_LOG2
            ),
            "truncation_within_tolerance": abs(approx - trunc["exact"]) < TOLERANCE,
            "monomial_rate_micro": mono["rate_micro"],
            "monomial_log2_samples_micro": mono["log2_samples_micro"],
        }
    return {
        "n": n,
        "support": prep["support"],
        "m": m,
        "exact_floor": prep["exact_floor"],
        "h_over_m": str(h / m),
        "cells": cells,
    }


def sources() -> dict[str, str]:
    return {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() for path in SOURCES}


def build_result() -> dict[str, Any]:
    items = supports()
    preps = parallel.ordered_map(prep_item, items, 1)
    tops = parallel.ordered_map(top_item, preps, 1)
    jobs = []
    for prep, top in zip(preps, tops, strict=True):
        c_id, c_letter, _ = weights(prep)
        defect = tuple(tuple(pair) for pair in prep["defect"])
        jobs += [(prep["n"], defect, d, top, c_id, c_letter) for d in range(1 << prep["n"])]
    sums = parallel.ordered_map(block_sums, jobs, 1)
    rows, start = [], 0
    for prep in preps:
        per = 1 << prep["n"]
        rows.append(summary_item(prep, sums[start : start + per]))
        start += per
    return {"schema": "cd-gram-rescaled-sampler-v1", "sources": sources(), "rows": rows}


def top_item(prep: dict[str, Any]) -> int:
    """The largest truncation L over the degrees of one support."""
    return max(truncation(prep, k)["L"] for k in prep["degrees"])


def x_reaches_one(row: dict[str, Any], k_text: str) -> bool:
    return Fraction(int(k_text) * (row["exact_floor"] + 1), GRID * row["m"] * row["m"]) >= 1


def verdicts(result: dict[str, Any]) -> dict[str, bool]:
    cells = [(r, k, c) for r in result["rows"] for k, c in r["cells"].items()]
    wide = [c for r, k, c in cells if x_reaches_one(r, k)]
    return {
        "R1": bool(cells) and all(c["moment_bracket_nano"][1] <= NANO for _, _, c in cells),
        "R2": bool(wide) and all(c["rate_micro"] < c["monomial_rate_micro"] for c in wide),
        "R3": bool(wide) and all(c["log2_samples_micro"] < c["monomial_log2_samples_micro"] for c in wide),
        "R4": bool(cells) and all(c["truncation_within_tolerance"] for _, _, c in cells),
    }


def validate(result: dict[str, Any]) -> None:
    require(result["schema"] == "cd-gram-rescaled-sampler-v1", "schema")
    require(result["sources"] == sources(), "source digests")
    require([(r["n"], tuple(r["support"])) for r in result["rows"]] == supports(), "supports")
    monomial = monomial_cells()
    for r in result["rows"]:
        require(r["m"] == len(r["support"]) and r["exact_floor"] > 0, "row fields")
        require(sorted(r["cells"]) == sorted(str(k) for k in degrees_for(r["n"], r["m"])), "degrees")
        for k_text, c in r["cells"].items():
            require(0 <= c["L"] <= int(k_text), "truncation")
            low, high = c["moment_bracket_nano"]
            require(0 <= low <= high <= low + 1, "moment bracket")
            require(c["x_micro"] > 0, "positive x")
            x = int(k_text) * (r["exact_floor"] + 0.5) / (GRID * r["m"] * r["m"])
            require(abs(c["x_micro"] - x * MICRO) <= 2, "x")
            mono = monomial[(r["n"], tuple(r["support"]), k_text)]
            require(c["monomial_rate_micro"] == mono["rate_micro"], "monomial rate")
            require(c["monomial_log2_samples_micro"] == mono["log2_samples_micro"], "monomial sample count")
            log2_s = math.log2(max(high, 1) / NANO) + 2 * c["log_norm_micro"] / MICRO / math.log(2) + 2 * EPSILON_LOG2
            require(abs(c["log2_samples_micro"] - log2_s * MICRO) <= 4 * MICRO // 1000, "log2 S")
    require(result["verdicts"] == verdicts(result), "verdicts")


def serialize(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=1, sort_keys=True, allow_nan=False) + "\n"


def enumerated_q(n: int, prep: dict[str, Any], length: int) -> Fraction:
    """E[(tr W / 2^n)^2] over weighted words of the given length, by enumeration: the control of the block route."""
    dim = 1 << n
    u = np.arange(dim)
    c_id, c_letter, total = weights(prep)
    maps = [(u.copy(), np.ones(dim, dtype=np.int64), c_id)]
    maps += [(*levels.letter_map(n, p, q), c_letter) for p, q in prep["defect"]]
    acc = Fraction(0)
    for word in itertools.product(range(len(maps)), repeat=length):
        position, sign, weight = u.copy(), np.ones(dim, dtype=np.int64), 1
        for index in word:
            w, s, c = maps[index]
            sign = sign * s[position]
            position = w[position]
            weight *= c
        trace = int(sign[position == u].sum())
        acc += Fraction(weight * trace * trace, total**length * dim * dim)
    return acc


def self_test() -> None:
    """The full rescaled sum equals the moment; the weighted block route matches enumeration; mutants fail."""
    prep = prep_item((4, (1, 2, 10)))
    for k in prep["degrees"]:
        trunc = truncation(prep, k)
        full = sum((trunc["gamma"][ell] * trunc["tau"][ell] for ell in range(k + 1)), Fraction(0))
        require(full == trunc["exact"], "the full rescaled sum equals the exact moment")
    c_id, c_letter, _ = weights(prep)
    defect = tuple(tuple(pair) for pair in prep["defect"])
    sums = [block_sums((4, defect, d, 3, c_id, c_letter)) for d in range(16)]
    _, _, total = weights(prep)
    for i in (1, 2, 3):
        block_q = Fraction(sum(s[i] for s in sums), total**i * 256)
        require(block_q == enumerated_q(4, prep, i), "weighted block route against enumeration")
    shifted = [block_sums((4, defect, d, 2, c_id + 1, c_letter)) for d in range(16)]
    require(sum(s[2] for s in shifted) != sum(s[2] for s in sums), "a changed identity weight changes q_2")
    require(chebyshev_basis([Fraction(0), Fraction(0), Fraction(1)]) == [Fraction(1, 2), 0, Fraction(1, 2)], "t^2")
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
