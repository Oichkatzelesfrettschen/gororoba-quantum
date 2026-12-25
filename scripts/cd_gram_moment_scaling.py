"""Record of a second solver for lambda, the exact sampler cost at small levels, and the truncation law on new families.

Claim. docs/evidence/cd-gram-moment-scaling/predictions.md states P1 to P3 with their falsifiers, committed before this
producer and before the ANU draw of its new supports. P1 runs a Lanczos iteration written apart from ARPACK on the 60
supports at n = 16 to 20 of the moment-levels record and compares it with that record's brackets. P2 computes the exact
second moment of the path sampler at n = 5 to 7 by the moment-levels block route, with mu also by the fixed-space group
route, and the sample count it implies. P3 measures the truncation degree J of tr T_k(A / M^2) / 2^n on three
coefficient laws and on greedily grown supports, M the sum of the absolute coefficients.

Arithmetic. Exact: characteristic polynomials, power sums, truncation degrees, lambda brackets (python-flint and Python
integers), second moments (Fraction), fixed dimensions. Float, rounded before it is written: the Lanczos Ritz values
(units of 1e-3 grid steps) and residual classes (below 5e-7, near, above 2e-6),
logarithms (units of 1e-6), the greedy eigenvalue search.
Independent items map through parallel.ordered_map; results do not depend on the worker count.

    "$PYTHON" -B -W error scripts/cd_gram_moment_scaling.py --out PATH
    "$PYTHON" -B -W error scripts/cd_gram_moment_scaling.py --check PATH
    "$PYTHON" -B -W error scripts/cd_gram_moment_scaling.py --self-test
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import json
import math
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "scripts"))

import cd_gram_chebyshev_moments as gram_record  # noqa: E402
import cd_gram_fixed_space as fixed_space  # noqa: E402
import cd_gram_moment_levels as levels  # noqa: E402

import parallel  # noqa: E402

DRAWS = ("docs/evidence/anu_qrng/draw-2026-12-25T001114Z.json",)
LEVELS_RECORD = "docs/evidence/cd-gram-moment-levels/result.json"
SOURCES = (
    "gororoba_quantum/cd_core.py",
    "gororoba_quantum/parallel.py",
    "scripts/cd_gram_chebyshev_moments.py",
    "scripts/cd_gram_moment_levels.py",
    "scripts/cd_gram_fixed_space.py",
    "scripts/cd_gram_moment_scaling.py",
    LEVELS_RECORD,
    *DRAWS,
)
GRID = levels.GRID
SOLVER_LEVELS = (16, 17, 18, 19, 20)
LANCZOS_STEPS = 120
MOMENT_LEVELS = (5, 6, 7)
MOMENT_FACTORS = (2, 2, 4, 4)
MOMENT_DEGREES = levels.MOMENT_DEGREES
TRUNCATION_LEVELS = (7, 8)
LAWS = ("A", "B", "C")
FAMILY_SUPPORTS = 2
TRUNCATION_DEGREES = levels.TRUNCATION_DEGREES
EPSILON_LOG2 = math.log2(100)
MICRO = 10**6


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def micro(value: float) -> int:
    return round(value * MICRO)


def gram_operator(n: int, support: tuple[int, ...]) -> Any:
    """v -> A v for A = L_x^T L_x of a unit-coefficient support, by the closed-form sign rows."""
    dim = 1 << n
    u = np.arange(dim, dtype=np.int64)
    signs = [levels.sign_row(p, u, n).astype(np.float64) for p in support]

    def apply(vector: np.ndarray) -> np.ndarray:
        image = np.zeros(dim)
        for p, s in zip(support, signs, strict=True):
            image[p ^ u] += s * vector
        back = np.zeros(dim)
        for p, s in zip(support, signs, strict=True):
            back += s * image[p ^ u]
        return back

    return apply


def lanczos_top(apply: Any, dim: int, steps: int) -> tuple[float, float]:
    """Top Ritz value and its residual norm after steps of Lanczos with full reorthogonalization (no ARPACK)."""
    basis = np.zeros((steps + 1, dim))
    start = np.cos(np.arange(dim) * 0.618 + 0.3)
    basis[0] = start / np.linalg.norm(start)
    alpha = np.zeros(steps)
    beta = np.zeros(steps)
    for j in range(steps):
        w = apply(basis[j])
        alpha[j] = basis[j] @ w
        for _ in range(2):
            w -= basis[: j + 1].T @ (basis[: j + 1] @ w)
        beta[j] = np.linalg.norm(w)
        require(beta[j] > 0, "the Krylov space closed before the last step")
        basis[j + 1] = w / beta[j]
    tridiagonal = np.diag(alpha) + np.diag(beta[:-1], 1) + np.diag(beta[:-1], -1)
    values, vectors = np.linalg.eigh(tridiagonal)
    theta = float(values[-1])
    # Every eigenvalue of A has multiplicity divisible by 4, so roundoff can seed a second copy of the top eigenvalue
    # in the Krylov space; in that degenerate top cluster the combination with the smallest last component has the
    # least residual.
    cluster = vectors[:, values >= theta - 1e-9 * max(1.0, abs(theta))]
    if cluster.shape[1] == 1:
        y = cluster[:, 0]
    else:
        _, _, right = np.linalg.svd(cluster[-1:, :])
        y = cluster @ right[-1]
    ritz = basis[:steps].T @ y
    return theta, float(np.linalg.norm(apply(ritz) - theta * ritz) / np.linalg.norm(ritz))


def solver_item(item: tuple[int, tuple[int, ...]]) -> dict[str, Any]:
    n, support = item
    theta, residual = lanczos_top(gram_operator(n, support), 1 << n, LANCZOS_STEPS)
    scaled = theta * GRID * 1000
    require(abs(scaled - round(scaled)) < 0.499, "theta sits within 1e-3 of a rounding boundary of the milli-grid")
    return {
        "n": n,
        "support": list(support),
        "theta_grid_milli": round(scaled),
        "residual_class": "below" if residual <= 5e-7 else ("above" if residual >= 2e-6 else "near"),
    }


@functools.cache
def draw_values() -> list[int]:
    values: list[int] = []
    for path in DRAWS:
        record = json.loads((ROOT / path).read_text(encoding="utf-8"))
        values.extend(int(value) for value in record["values"])
    return values


def coefficient(law: str, cursor: Any) -> tuple[int, int]:
    """One coefficient of a law from the cursor's bytes and the bytes skipped; law C skips bytes of 252 and above."""
    skipped = 0
    while True:
        byte = cursor.index(8)
        if law == "A":
            return 1 + (byte & 1), skipped
        if law == "B":
            return 1 + (byte & 3), skipped
        require(law == "C", f"unknown coefficient law {law!r}")
        if byte < 252:
            return (-3, -2, -1, 1, 2, 3)[byte % 6], skipped
        skipped += 1


def drawn_items() -> dict[str, Any]:
    cursor = levels.Cursor(draw_values())
    moment = [(n, cursor.support(n, f * n)) for n in MOMENT_LEVELS for f in MOMENT_FACTORS]
    laws: list[tuple[str, int, tuple[tuple[int, int], ...]]] = []
    starts: list[tuple[int, int]] = []
    law_skips = 0
    for n in TRUNCATION_LEVELS:
        for law in LAWS:
            for _ in range(FAMILY_SUPPORTS):
                support = cursor.support(n, 2 * n)
                terms = []
                for p in support:
                    value, skipped = coefficient(law, cursor)
                    law_skips += skipped
                    terms.append((p, value))
                laws.append((law, n, tuple(terms)))
        starts += [(n, cursor.index(n)) for _ in range(FAMILY_SUPPORTS)]
    return {
        "moment": moment,
        "laws": laws,
        "greedy_starts": starts,
        "values_read": cursor.position,
        "repeats_skipped": cursor.skipped,
        "bytes_dropped": cursor.dropped_bytes,
        "law_bytes_skipped": law_skips,
    }


def dense_gram(n: int, operand: tuple[tuple[int, int], ...]) -> np.ndarray:
    table = gram_record.cached_sign_table(n).astype(np.float64)
    dim = 1 << n
    u = np.arange(dim)
    left = np.zeros((dim, dim))
    for p, c in operand:
        left[p ^ u, u] += c * table[p, u]
    return left.T @ left


def greedy_support(item: tuple[int, int]) -> tuple[int, ...]:
    """Grow a support of size 2n from start, adding the index of largest top eigenvalue (ties: smallest), batched."""
    n, start = item
    dim = 1 << n
    table = gram_record.cached_sign_table(n).astype(np.float64)
    u = np.arange(dim)
    units = np.zeros((dim, dim, dim))
    for p in range(dim):
        units[p, p ^ u, u] = table[p, u]
    support = [start]
    while len(support) < 2 * n:
        left = units[support].sum(axis=0)
        candidates = [c for c in range(dim) if c not in support]
        stacked = left[None, :, :] + units[candidates]
        tops = np.linalg.eigvalsh(np.transpose(stacked, (0, 2, 1)) @ stacked)[:, -1]
        best = int(np.flatnonzero(tops >= tops.max() - 1e-7 * (len(support) + 1) ** 2)[0])
        support.append(candidates[best])
    return tuple(support)


def truncation_family_item(item: tuple[str, int, tuple[tuple[int, int], ...]]) -> dict[str, Any]:
    """J M^2 / (k lambda) at each k, with s0 = lambda / M^2 and rho*(s0) / s0 where the root exists."""
    family, n, operand = item
    dim = 1 << n
    scale = sum(abs(c) for _, c in operand) ** 2
    poly = gram_record.gram(n, operand).charpoly()
    floor = levels.largest_root_floor(levels.radical(poly), sum(c * c for _, c in operand) - 1, scale)
    sums = gram_record.power_sums(poly, max(TRUNCATION_DEGREES))
    s0 = (floor + Fraction(1, 2)) / (GRID * scale)
    try:
        rho: int | None = micro(levels.rho_star(float(s0)) / float(s0))
    except RuntimeError:
        rho = None
    degrees = {}
    for k in TRUNCATION_DEGREES:
        degree = levels.truncation(sums, levels.chebyshev(k)[: k + 1], scale, dim)
        degrees[str(k)] = {
            "degree": degree,
            "ratio_bracket_micro": [
                int(Fraction(degree * scale * GRID * MICRO, k * (floor + 1)) // 1),
                -int(-Fraction(degree * scale * GRID * MICRO, k * floor) // 1),
            ],
            "degree_over_k_micro": int(Fraction(degree * MICRO, k) // 1),
        }
    return {
        "family": family,
        "n": n,
        "operand": [list(term) for term in operand],
        "scale": scale,
        "exact_floor": floor,
        "s0_micro": int(s0 * MICRO // 1),
        "rho_ratio_micro": rho,
        "degrees": degrees,
    }


def moment_summary(
    prep: dict[str, Any], blocks: list[tuple[list[int], int]], floor: int, group_mu: int
) -> dict[str, Any]:
    n, m = prep["n"], prep["m"]
    count = len(prep["letters"])
    combined = levels.moment_combine(prep, blocks)
    s0 = (floor + 0.5) / (GRID * m * m)
    cells = {}
    for k_text, degree in prep["degrees"].items():
        coefficients = levels.chebyshev(int(k_text))
        norm = sum(abs(coefficients[j]) * count**j * m ** (2 * (degree - j)) for j in range(degree + 1))
        log_norm = math.log(norm) - 2 * degree * math.log(m)
        x = int(k_text) * s0
        ratio = combined["degrees"][k_text]
        log2_s = (
            math.log2(ratio["ceiling_ratio_nano"] / 10**9 * combined["fixed_dimension"])
            + 2 * log_norm / math.log(2)
            - 2 * n
            + 2 * EPSILON_LOG2
        )
        cells[k_text] = {
            **ratio,
            "log_norm_micro": micro(log_norm),
            "x_micro": micro(x),
            "rate_micro": micro(log_norm / x),
            "log2_samples_micro": micro(log2_s),
        }
    return {
        "n": n,
        "support": prep["support"],
        "m": m,
        "letters": count,
        "difference_rank": prep["difference_rank"],
        "exact_floor": floor,
        "fixed_dimension": combined["fixed_dimension"],
        "group_route_mu": group_mu,
        "cells": cells,
    }


def moment_floor(item: tuple[int, tuple[int, ...]]) -> tuple[int, int]:
    n, support = item
    m = len(support)
    poly = gram_record.gram(n, gram_record.units(support)).charpoly()
    return levels.largest_root_floor(levels.radical(poly), m - 1, m * m), sum(
        fixed_space.group_route(n, support)["blocks"]
    )


def run_item(item: tuple[str, Any]) -> Any:
    kind, payload = item
    functions: dict[str, Any] = {
        "solver": solver_item,
        "prep": levels.moment_prep,
        "floor": moment_floor,
        "greedy": greedy_support,
        "trunc": truncation_family_item,
        "block": levels.block_item,
    }
    return functions[kind](payload)


def solver_supports() -> list[tuple[int, tuple[int, ...]]]:
    return [(n, s) for n, s in levels.drawn_items()["lambda"] if n in SOLVER_LEVELS]


def levels_record() -> dict[str, Any]:
    return json.loads((ROOT / LEVELS_RECORD).read_text(encoding="utf-8"))


def sources() -> dict[str, str]:
    return {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() for path in SOURCES}


def build_result() -> dict[str, Any]:
    drawn = drawn_items()
    solver = solver_supports()
    first = (
        [("solver", x) for x in solver]
        + [("greedy", x) for x in drawn["greedy_starts"]]
        + [("prep", x) for x in drawn["moment"]]
        + [("floor", x) for x in drawn["moment"]]
    )
    mapped = parallel.ordered_map(run_item, first, 1)
    a, b, c = len(solver), len(drawn["greedy_starts"]), len(drawn["moment"])
    solved, grown, preps, floors = mapped[:a], mapped[a : a + b], mapped[a + b : a + b + c], mapped[a + b + c :]
    greedy = [
        ("G", n, tuple((p, 1) for p in support)) for (n, _), support in zip(drawn["greedy_starts"], grown, strict=True)
    ]
    jobs: list[tuple[str, Any]] = [("trunc", x) for x in drawn["laws"] + greedy]
    for prep in preps:
        jmax = max(prep["degrees"].values())
        letters = tuple(tuple(pair) for pair in prep["letters"])
        jobs += [("block", (prep["n"], letters, d, jmax)) for d in range(1 << prep["n"])]
    second = parallel.ordered_map(run_item, jobs, 1)
    families = second[: len(drawn["laws"]) + len(greedy)]
    blocks = second[len(families) :]
    moments, start = [], 0
    for prep, (floor, group_mu) in zip(preps, floors, strict=True):
        per = 1 << prep["n"]
        moments.append(moment_summary(prep, blocks[start : start + per], floor, group_mu))
        start += per
    brackets = {(e["n"], tuple(e["support"])): e for e in levels_record()["lambda"]["supports"]}
    for entry in solved:
        bracket = brackets[(entry["n"], tuple(entry["support"]))]
        entry["rayleigh_floor"], entry["lanczos_ceiling"] = bracket["rayleigh_floor"], bracket["lanczos_ceiling"]
    return {
        "schema": "cd-gram-moment-scaling-v1",
        "sources": sources(),
        "draws": {k: drawn[k] for k in ("values_read", "repeats_skipped", "bytes_dropped", "law_bytes_skipped")}
        | {"records": list(DRAWS)},
        "solver": solved,
        "moment": moments,
        "truncation": families,
    }


def level_means(solved: list[dict[str, Any]]) -> dict[str, int]:
    out = {}
    for n in SOLVER_LEVELS:
        rows = [e for e in solved if e["n"] == n]
        out[str(n)] = micro(sum(e["theta_grid_milli"] / (GRID * 1000) / len(e["support"]) for e in rows) / len(rows))
    return out


def verdicts(result: dict[str, Any]) -> dict[str, bool]:
    solved, moments, trunc = result["solver"], result["moment"], result["truncation"]
    a, b = levels_record()["lambda"]["summary"]["saturating_fit_micro"]
    means = level_means(solved)
    cells = [cell | {"k": k} for m in moments for k, cell in m["cells"].items()]
    laws = [t for t in trunc if t["family"] in LAWS]
    greedy = [t for t in trunc if t["family"] == "G"]
    top = str(max(TRUNCATION_DEGREES))
    e_micro = micro(math.e)

    def near_rho(t: dict[str, Any]) -> bool:
        low, high = t["degrees"][top]["ratio_bracket_micro"]
        rho = t["rho_ratio_micro"]
        return rho is not None and high <= min(rho, e_micro) and low >= rho - 50_000

    return {
        "P1a": all(e["rayleigh_floor"] * 1000 <= e["theta_grid_milli"] <= e["lanczos_ceiling"] * 1000 for e in solved),
        "P1b": all(e["residual_class"] == "below" for e in solved),
        "P1c": all(means[str(n)] > a - b / n for n in SOLVER_LEVELS),
        "P2a": all(c["above_floor"] for c in cells),
        "P2b": all(c["ceiling_ratio_nano"] <= 1_500_000_000 for c in cells if c["k"] == "224")
        and all(c["ceiling_ratio_nano"] <= 1_001_000_000 for c in cells if c["k"] == "896"),
        "P2c": all(m["fixed_dimension"] == m["group_route_mu"] for m in moments),
        "P2d": all(c["rate_micro"] >= 2 * MICRO for c in cells),
        "P3a": all(near_rho(t) for t in laws),
        "P3b": all(
            t["degrees"][top]["ratio_bracket_micro"][0] >= 2_400_000
            and t["degrees"][top]["ratio_bracket_micro"][1] <= 2_720_000
            for t in laws
        ),
        "P3c": all(
            t["s0_micro"] >= MICRO // 2 and all(d["degree_over_k_micro"] >= 900_000 for d in t["degrees"].values())
            for t in greedy
        ),
    }


def summary(result: dict[str, Any]) -> dict[str, Any]:
    """Level means of theta / m, the range of ln N_J / x, and x*(n) where 2 ln N_J = 2 n ln 2."""
    rates = [c["rate_micro"] for m in result["moment"] for c in m["cells"].values()]
    low, high = min(rates), max(rates)
    return {
        "solver_level_means_micro": level_means(result["solver"]),
        "rate_range_micro": [low, high],
        "x_star_micro": {
            str(n): [micro(n * math.log(2) / (high / MICRO)), micro(n * math.log(2) / (low / MICRO))]
            for n in (5, 6, 7, 8, 16, 20)
        },
    }


def validate(result: dict[str, Any]) -> None:
    require(result["schema"] == "cd-gram-moment-scaling-v1", "schema")
    require(result["sources"] == sources(), "source digests")
    drawn = drawn_items()
    for key in ("values_read", "repeats_skipped", "bytes_dropped", "law_bytes_skipped"):
        require(result["draws"][key] == drawn[key], f"draw count {key}")
    require([(e["n"], tuple(e["support"])) for e in result["solver"]] == solver_supports(), "solver supports")
    require([(m["n"], tuple(m["support"])) for m in result["moment"]] == drawn["moment"], "moment supports")
    laws = [t for t in result["truncation"] if t["family"] in LAWS]
    require(
        [(t["family"], t["n"], tuple(tuple(x) for x in t["operand"])) for t in laws] == drawn["laws"], "law supports"
    )
    brackets = {(e["n"], tuple(e["support"])): e for e in levels_record()["lambda"]["supports"]}
    for e in result["solver"]:
        source = brackets[(e["n"], tuple(e["support"]))]
        require(
            (e["rayleigh_floor"], e["lanczos_ceiling"]) == (source["rayleigh_floor"], source["lanczos_ceiling"]),
            "brackets",
        )
        require(e["residual_class"] in ("below", "near", "above"), "residual class")
    for m in result["moment"]:
        require(sorted(m["cells"]) == sorted(str(k) for k in MOMENT_DEGREES), "moment degrees")
        for k_text, c in m["cells"].items():
            x = int(k_text) * (m["exact_floor"] + 0.5) / (GRID * m["m"] * m["m"])
            require(abs(c["x_micro"] - x * MICRO) <= 2, "x from the exact floor")
    for t in result["truncation"]:
        require(sorted(t["degrees"]) == sorted(str(k) for k in TRUNCATION_DEGREES), "truncation degrees")
        require(t["scale"] == sum(abs(c) for _, c in t["operand"]) ** 2, "scale")
        s0 = (t["exact_floor"] + Fraction(1, 2)) / (GRID * t["scale"])
        try:
            rho: int | None = micro(levels.rho_star(float(s0)) / float(s0))
        except RuntimeError:
            rho = None
        require(t["rho_ratio_micro"] == rho, "rho*(s0) / s0")
    greedy = [t for t in result["truncation"] if t["family"] == "G"]
    require(len(greedy) == len(drawn["greedy_starts"]), "one greedy row per drawn start")
    for t, (n_start, start) in zip(greedy, drawn["greedy_starts"], strict=True):
        require(t["n"] == n_start and t["operand"][0] == [start, 1], "each greedy row grows from its drawn start")
        indices = [p for p, _ in t["operand"]]
        require(len(set(indices)) == 2 * n_start and all(c == 1 for _, c in t["operand"]), "greedy rows: 2n unit terms")
    for t in result["truncation"]:
        scale, floor = t["scale"], t["exact_floor"]
        require(t["s0_micro"] == int((floor + Fraction(1, 2)) / (GRID * scale) * MICRO // 1), "s0")
        for k_text, d in t["degrees"].items():
            k, j = int(k_text), d["degree"]
            low = int(Fraction(j * scale * GRID * MICRO, k * (floor + 1)) // 1)
            high = -int(-Fraction(j * scale * GRID * MICRO, k * floor) // 1)
            require(d["ratio_bracket_micro"] == [low, high], "J ratio bracket")
            require(d["degree_over_k_micro"] == int(Fraction(j * MICRO, k) // 1), "J / k")
    for m in result["moment"]:
        for c in m["cells"].values():
            require(abs(c["rate_micro"] - c["log_norm_micro"] / c["x_micro"] * MICRO) <= 2, "rate")
            log2_s = (
                math.log2(c["ceiling_ratio_nano"] / 10**9 * m["fixed_dimension"])
                + 2 * c["log_norm_micro"] / MICRO / math.log(2)
                - 2 * m["n"]
                + 2 * EPSILON_LOG2
            )
            require(abs(c["log2_samples_micro"] - log2_s * MICRO) <= 4, "log2 S")
    require(result["summary"] == summary(result), "summary")
    require(result["verdicts"] == verdicts(result), "verdicts")


def serialize(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=1, sort_keys=True, allow_nan=False) + "\n"


def self_test() -> None:
    """Each detector reads a known input and rejects a changed one."""
    n, support = 10, (1, 6, 11, 12, 13, 40, 33, 50, 27, 58)
    dense = dense_gram(n, tuple((p, 1) for p in support))
    theta, residual = lanczos_top(gram_operator(n, support), 1 << n, LANCZOS_STEPS)
    require(abs(theta - float(np.linalg.eigvalsh(dense)[-1])) < 1e-8 and residual < 1e-6, "Lanczos against eigvalsh")
    broken = gram_operator(n, support[:-1])
    require(abs(lanczos_top(broken, 1 << n, LANCZOS_STEPS)[0] - theta) > 1e-3, "a dropped unit moves theta")
    require(
        np.allclose(dense, np.array(gram_record.gram(n, gram_record.units(support)).tolist(), dtype=float)),
        "dense gram",
    )
    unit = levels.truncation_item((7, (3, 17, 20, 33, 41, 58, 64, 70, 77, 90, 99, 101, 115, 126)))
    mine = truncation_family_item(("G", 7, tuple((p, 1) for p in unit["support"])))
    require(
        all(mine["degrees"][k]["degree"] == unit["degrees"][k]["degree"] for k in unit["degrees"]), "J on unit supports"
    )
    require(mine["exact_floor"] == unit["exact_floor"], "lambda floor on unit supports")
    require(coefficient("C", levels.Cursor([0xFC04])) == (2, 1), "law C skips bytes of 252 and above")
    require(coefficient("A", levels.Cursor([0x0100]))[0] == 2, "law A")
    require(coefficient("B", levels.Cursor([0x0300]))[0] == 4, "law B")
    grown = greedy_support((4, 0))
    for step in range(1, len(grown)):
        tops = {
            c: float(np.linalg.eigvalsh(dense_gram(4, tuple((p, 1) for p in [*grown[:step], c])))[-1])
            for c in range(16)
            if c not in grown[:step]
        }
        require(tops[grown[step]] >= max(tops.values()) - 1e-6, "greedy picks a largest top eigenvalue")
    require(lanczos_top(gram_operator(10, support), 1 << 10, 5)[1] > 1e-6, "a short Lanczos run fails the threshold")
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
    result["summary"] = summary(result)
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
