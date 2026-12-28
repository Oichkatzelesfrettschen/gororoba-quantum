"""Record of six path samplers for tr T_k(A / m^2) / 2^n: exact second moments and sample counts.

Claim. docs/evidence/cd-gram-rescaled-sampler/predictions.md states R0 to R4, predictions-addendum.md R5 and R6, and
predictions-addendum-2.md R7 and R8, each committed before the values it predicts. With h = exact_floor / 2048 and
B = (A - h I) / h, tr T_k(A / m^2) / 2^n = sum_l gamma_l tr T_l(B) / 2^n exactly. Two Chebyshev samplers draw l, a
degree of T_l and that many letters of B by absolute weight: the rescaled one over the identity and the defect letters,
the Pauli-grouped one over the identity and the Pauli strings X^z Z^chi of the Walsh expansion of each shift's summed
defect vector. Four series samplers draw a degree of a truncated power series and that many letters: the monomial one in
powers of A over the identity and the defect letters (a control against the sampler-frontier and moment-scaling
records), the centered one in powers of A - m I over the defect letters, and the Pauli-grouped monomial and centered
ones over the Pauli strings. Every letter is a signed permutation matrix, so X^2 <= N^2.

Route. With S_d the defect-letter block on the sector v = u xor d and T_j = sum_d tr S_d^j, a block of identity weight
c and letter weight w has sum_d tr (c I + w S_d)^i = sum_j C(i, j) c^(i - j) w^j T_j; a Pauli block has eigenvalues
c + w V, V a two-dimensional Walsh transform of the absolute Walsh table.

Arithmetic. Exact: characteristic polynomials, power sums, coefficients, traces, truncations, N and second moments
(Fraction). Float, rounded before it is written: logarithms and x (units of 1e-6). Independent items map through
parallel.ordered_map; results do not depend on the worker count.

    "$PYTHON" -B -W error scripts/cd_gram_rescaled_sampler.py --out PATH
    "$PYTHON" -B -W error scripts/cd_gram_rescaled_sampler.py --check PATH
    "$PYTHON" -B -W error scripts/cd_gram_rescaled_sampler.py --self-test
"""

from __future__ import annotations

import argparse
import functools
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
    "docs/evidence/cd-gram-moment-levels/result.json",
)
SCHEMA = "cd-gram-rescaled-sampler-v3"
SERIES = ("monomial", "centered", "pauli_monomial", "pauli_centered")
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


def series(prep: dict[str, Any], k: int, centered: bool) -> dict[str, Any]:
    """Coefficients a_i with T_k(A / m^2) = sum_i a_i A^i (or sum_i a_i (A - m I)^i) and the least truncation degree
    from which every partial sum of a_i tr(.)^i / 2^n stays within 1/1000 of the exact moment."""
    n, m, sums = prep["n"], prep["m"], prep["power_sums"]
    dim = 1 << n
    t_k = levels.chebyshev(k)
    a = [Fraction(c, m ** (2 * j)) for j, c in enumerate(t_k)]
    traces = [Fraction(s, dim) for s in sums[: k + 1]]
    if centered:
        a = [sum((a[j] * math.comb(j, i) * m ** (j - i) for j in range(i, k + 1)), Fraction(0)) for i in range(k + 1)]
        traces = [
            sum((math.comb(i, j) * (-m) ** (i - j) * sums[j] for j in range(i + 1)), Fraction(0)) / dim
            for i in range(k + 1)
        ]
    exact = sum((Fraction(c * sums[j] * m ** (2 * (k - j))) for j, c in enumerate(t_k)), Fraction(0))
    exact /= m ** (2 * k) * dim
    partial, least = Fraction(0), 0
    for i in range(k + 1):
        partial += a[i] * traces[i]
        if abs(partial - exact) >= TOLERANCE:
            least = i + 1
    return {"a": a, "traces": traces, "exact": exact, "J": least}


def block_sums(item: tuple[int, tuple[tuple[int, int], ...], int, int]) -> list[int]:
    """Power sums tr S_d^j, j <= top, of the defect-letter block S_d = sum_defect (ell (x) ell) on v = u xor d."""
    n, defect, d, top = item
    dim = 1 << n
    u = np.arange(dim)
    block = np.zeros((dim, dim), dtype=np.int64)
    for p, q in defect:
        w, s = levels.letter_map(n, p, q)
        np.add.at(block, (w, u), s * s[u ^ d])
    return [int(x) for x in gram_record.power_sums(fmpz_mat(block.tolist()).charpoly(), top)]


def shifted_q(totals: list[int], c: int, w: int, total: int, dim: int, top: int) -> list[Fraction]:
    """q_i = sum_d tr (c I + w S_d)^i / (total^i 4^n) from T_j = sum_d tr S_d^j by the binomial shift."""
    return [
        Fraction(sum(math.comb(i, j) * c ** (i - j) * w**j * totals[j] for j in range(i + 1)), total**i * dim * dim)
        for i in range(top + 1)
    ]


def weights(prep: dict[str, Any]) -> tuple[int, int, int]:
    """Integer identity weight, letter weight and their total Z = alpha F for h = F / 2048."""
    floor = prep["exact_floor"]
    c_id, c_letter = abs(2 * GRID * prep["m"] - floor), 2 * GRID
    return c_id, c_letter, c_id + c_letter * len(prep["defect"])


@functools.cache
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


def shift_walsh(prep: dict[str, Any]) -> dict[int, np.ndarray]:
    """For each shift z, the unnormalized Walsh transform of d_z, the summed defect vector of pairs with p xor q = z."""
    n, support = prep["n"], prep["support"]
    table = gram_record.cached_sign_table(n)
    grouped: dict[int, np.ndarray] = {}
    for i, j in itertools.combinations(support, 2):
        w = gram_record.defect_vector(table, i, j)
        if w.any():
            grouped[i ^ j] = grouped.get(i ^ j, np.zeros(1 << n, dtype=np.int64)) + w
    return {z: gram_record.walsh(v) for z, v in grouped.items()}


def pauli_table(prep: dict[str, Any]) -> np.ndarray:
    """The absolute Walsh table |Walsh(d_z)(chi)|, indexed [z, chi]; A = m I + sum (Walsh / 2^n) X^z Z^chi."""
    dim = 1 << prep["n"]
    table = np.zeros((dim, dim), dtype=np.int64)
    for z, spectrum in shift_walsh(prep).items():
        table[z] = np.abs(spectrum)
    return table


def walsh_2d(table: np.ndarray) -> np.ndarray:
    """sum over (z, chi) of table[z, chi] (-1)^(psi.z + chi.d), indexed [psi, d], exact in int64."""
    out = table.copy()
    for axis in (0, 1):
        step = 1
        while step < out.shape[axis]:
            shape = list(out.shape)
            moved = np.moveaxis(out, axis, 0).reshape(-1, 2, step, *[s for i, s in enumerate(shape) if i != axis])
            first, second = moved[:, 0], moved[:, 1]
            stacked = np.stack([first + second, first - second], axis=1)
            out = np.moveaxis(stacked.reshape(np.moveaxis(out, axis, 0).shape), 0, axis)
            step *= 2
    return out


def pauli_spectrum(prep: dict[str, Any]) -> tuple[list[tuple[int, int]], int]:
    """Distinct values of walsh_2d(table) with their counts, and the table total. On block d, P (x) P with
    P = X^z Z^chi acts as (-1)^(chi.d) times the translation by z, so a block of identity weight c and string
    weight w is
    a group-algebra element with eigenvalues c + w V."""
    table = pauli_table(prep)
    counts: dict[int, int] = {}
    for v in walsh_2d(table).ravel().tolist():
        counts[int(v)] = counts.get(int(v), 0) + 1
    return sorted(counts.items()), int(table.sum())


def pauli_q(counts: list[tuple[int, int]], c: int, w: int, total: int, dim: int, top: int) -> list[Fraction]:
    return [Fraction(sum(n * (c + w * v) ** i for v, n in counts), total**i * dim * dim) for i in range(top + 1)]


def cell_values(trunc: dict[str, Any], alpha: Fraction, q: list[Fraction]) -> tuple[Fraction, Fraction]:
    """N and E[X^2] / N^2 of a Chebyshev sampler over the truncated rescaled expansion, from its alpha and its q_i."""
    least = trunc["L"]
    require(least < len(q), "the second-moment route reaches the truncation")
    terms = [
        (abs(trunc["gamma"][ell]) * abs(c) * alpha**i, i)
        for ell in range(least + 1)
        for i, c in enumerate(levels.chebyshev(ell))
        if c
    ]
    norm = sum((t for t, _ in terms), Fraction(0))
    return norm, sum((t * q[i] for t, i in terms), Fraction(0)) / norm


def series_values(ser: dict[str, Any], alpha: Fraction, q: list[Fraction]) -> tuple[Fraction, Fraction]:
    """N and E[X^2] / N^2 of a series sampler truncated at J."""
    require(ser["J"] < len(q), "the second-moment route reaches the truncation")
    terms = [abs(ser["a"][i]) * alpha**i for i in range(ser["J"] + 1)]
    norm = sum(terms, Fraction(0))
    return norm, sum((t * q[i] for i, t in enumerate(terms)), Fraction(0)) / norm


def log2_samples(second: Fraction, norm: Fraction) -> float:
    return log_fraction(second) / math.log(2) + 2 * log_fraction(norm) / math.log(2) + 2 * EPSILON_LOG2


def bracket(value: Fraction) -> list[int]:
    return [int(value * NANO // 1), -int(-value * NANO // 1)]


SAMPLERS = ("rescaled", "pauli", *SERIES)


def sampler_values(
    prep: dict[str, Any], totals: list[int], spectrum: tuple[list[tuple[int, int]], int], k: int
) -> dict[str, Any]:
    """N, E[X^2] / N^2 and the truncation degree of each of the six samplers at degree k, exact."""
    counts, raw_total = spectrum
    dim, m, letters = 1 << prep["n"], prep["m"], len(prep["defect"])
    top = len(totals) - 1
    c_id, c_letter, total = weights(prep)
    q = {
        "rescaled": shifted_q(totals, c_id, c_letter, total, dim, top),
        "monomial": shifted_q(totals, m, 1, m + letters, dim, top),
        "centered": shifted_q(totals, 0, 1, letters, dim, top),
        "pauli": pauli_q(counts, c_id * dim, c_letter, c_id * dim + c_letter * raw_total, dim, top),
        "pauli_monomial": pauli_q(counts, m * dim, 1, m * dim + raw_total, dim, top),
        "pauli_centered": pauli_q(counts, 0, 1, raw_total, dim, top),
    }
    require(all(v[0] == 1 for v in q.values()), "q_0 = 1")
    alphas = {
        "rescaled": Fraction(total, prep["exact_floor"]),
        "pauli": Fraction(c_id * dim + c_letter * raw_total, prep["exact_floor"] * dim),
        "monomial": Fraction(m + letters),
        "centered": Fraction(letters),
        "pauli_monomial": Fraction(m * dim + raw_total, dim),
        "pauli_centered": Fraction(raw_total, dim),
    }
    trunc = truncation(prep, k)
    expansions = {centered: series(prep, k, centered) for centered in (False, True)}
    values: dict[str, tuple[Fraction, Fraction, int]] = {}
    for name in SAMPLERS:
        if name in ("rescaled", "pauli"):
            values[name] = (*cell_values(trunc, alphas[name], q[name]), trunc["L"])
        else:
            ser = expansions[name.endswith("centered")]
            values[name] = (*series_values(ser, alphas[name], q[name]), ser["J"])
    return {"trunc": trunc, "values": values, "alphas": alphas}


def summary_item(item: tuple[dict[str, Any], list[int], tuple[list[tuple[int, int]], int]]) -> dict[str, Any]:
    prep, totals, spectrum = item
    n, m = prep["n"], prep["m"]
    monomial = monomial_cells()
    cells, alphas = {}, {}
    for k in prep["degrees"]:
        out = sampler_values(prep, totals, spectrum, k)
        trunc, values, alphas = out["trunc"], out["values"], out["alphas"]
        cost = {name: second * norm**2 for name, (norm, second, _) in values.items()}
        norm, second, _ = values["rescaled"]
        norm_p, second_p, _ = values["pauli"]
        approx = sum((trunc["gamma"][ell] * trunc["tau"][ell] for ell in range(trunc["L"] + 1)), Fraction(0))
        x = k * (prep["exact_floor"] + 0.5) / (GRID * m * m)
        log_norm, log_norm_p = log_fraction(norm), log_fraction(norm_p)
        mono = monomial[(n, tuple(prep["support"]), str(k))]
        cheb_best = min(cost["rescaled"], cost["pauli"])
        cells[str(k)] = {
            "L": trunc["L"],
            "x_micro": micro(x),
            "log_norm_micro": micro(log_norm),
            "rate_micro": micro(log_norm / x),
            "moment_bracket_nano": bracket(second),
            "log2_samples_micro": micro(log2_samples(second, norm)),
            "pauli_log_norm_micro": micro(log_norm_p),
            "pauli_rate_micro": micro(log_norm_p / x),
            "pauli_moment_bracket_nano": bracket(second_p),
            "pauli_log2_samples_micro": micro(log2_samples(second_p, norm_p)),
            "best": "pauli" if cost["pauli"] < cost["rescaled"] else "rescaled",
            "lowest": min(SAMPLERS, key=lambda name: cost[name]),
            "chebyshev_lowest": all(cheb_best < cost[name] for name in SERIES if name != "monomial"),
            "series": {
                name: {
                    "J": values[name][2],
                    "log_norm_micro": micro(log_fraction(values[name][0])),
                    "moment_bracket_nano": bracket(values[name][1]),
                    "log2_samples_micro": micro(log2_samples(values[name][1], values[name][0])),
                }
                for name in SERIES
            },
            "truncation_within_tolerance": abs(approx - trunc["exact"]) < TOLERANCE,
            "monomial_rate_micro": mono["rate_micro"],
            "monomial_log2_samples_micro": mono["log2_samples_micro"],
        }
    return {
        "n": n,
        "support": prep["support"],
        "m": m,
        "exact_floor": prep["exact_floor"],
        "h_over_m": str(Fraction(prep["exact_floor"], 2 * GRID * m)),
        "alpha": str(alphas["rescaled"]),
        "alpha_pauli": str(alphas["pauli"]),
        "defect_letters": len(prep["defect"]),
        "pauli_weight_total": spectrum[1],
        "cells": cells,
    }


def sources() -> dict[str, str]:
    return {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() for path in SOURCES}


def top_item(prep: dict[str, Any]) -> int:
    """The largest truncation over the degrees and samplers of one support."""
    return max(
        max(truncation(prep, k)["L"], series(prep, k, False)["J"], series(prep, k, True)["J"]) for k in prep["degrees"]
    )


def build_result() -> dict[str, Any]:
    items = supports()
    preps = parallel.ordered_map(prep_item, items, 1)
    tops = parallel.ordered_map(top_item, preps, 1)
    jobs = []
    for prep, top in zip(preps, tops, strict=True):
        defect = tuple(tuple(pair) for pair in prep["defect"])
        jobs += [(prep["n"], defect, d, max(top, 1)) for d in range(1 << prep["n"])]
    sums = parallel.ordered_map(block_sums, jobs, 1)
    spectra = parallel.ordered_map(pauli_spectrum, preps, 1)
    summaries, start = [], 0
    for prep, spectrum in zip(preps, spectra, strict=True):
        per = 1 << prep["n"]
        block = sums[start : start + per]
        summaries.append((prep, [sum(s[j] for s in block) for j in range(len(block[0]))], spectrum))
        start += per
    rows = parallel.ordered_map(summary_item, summaries, 1)
    return {"schema": SCHEMA, "sources": sources(), "rows": rows}


def x_reaches_one(row: dict[str, Any], k_text: str) -> bool:
    return Fraction(int(k_text) * (row["exact_floor"] + 1), GRID * row["m"] * row["m"]) >= 1


def verdicts(result: dict[str, Any]) -> dict[str, bool]:
    rows = result["rows"]
    cells = [(r, k, c) for r in rows for k, c in r["cells"].items()]
    wide = [c for r, k, c in cells if x_reaches_one(r, k)]

    def expected(r: dict[str, Any]) -> str:
        return "pauli" if Fraction(r["alpha_pauli"]) < Fraction(r["alpha"]) else "rescaled"

    return {
        "R1": bool(cells) and all(c["moment_bracket_nano"][1] <= NANO for _, _, c in cells),
        "R2": bool(wide) and all(c["rate_micro"] < c["monomial_rate_micro"] for c in wide),
        "R3": bool(wide) and all(c["log2_samples_micro"] < c["monomial_log2_samples_micro"] for c in wide),
        "R4": bool(cells) and all(c["truncation_within_tolerance"] for _, _, c in cells),
        "R5": bool(cells) and all(c["pauli_moment_bracket_nano"][1] <= NANO for _, _, c in cells),
        "R6": bool(cells) and all(c["best"] == expected(r) for r, _, c in cells),
        "R7": bool(cells)
        and all(
            abs(c["series"]["monomial"]["log2_samples_micro"] - c["monomial_log2_samples_micro"]) <= 2
            for _, _, c in cells
        ),
        "R8": bool(cells) and all(c["chebyshev_lowest"] for _, _, c in cells),
    }


def check_samples(entry: dict[str, Any], prefix: str, name: str) -> None:
    high = entry[prefix + "moment_bracket_nano"][1]
    log2_s = math.log2(max(high, 1) / NANO) + 2 * entry[prefix + "log_norm_micro"] / MICRO / math.log(2)
    require(abs(entry[prefix + "log2_samples_micro"] - (log2_s + 2 * EPSILON_LOG2) * MICRO) <= 40, name + " log2 S")
    low, high = entry[prefix + "moment_bracket_nano"]
    require(0 <= low <= high <= low + 1, name + " bracket")


def validate(result: dict[str, Any]) -> None:
    """Structure, supports, each derived field against its sources and the verdicts; computed fields rest on --check."""
    require(result["schema"] == SCHEMA, "schema")
    require(result["sources"] == sources(), "source digests")
    require([(r["n"], tuple(r["support"])) for r in result["rows"]] == supports(), "supports")
    monomial = monomial_cells()
    for r in result["rows"]:
        require(r["m"] == len(r["support"]) and r["exact_floor"] > 0, "row fields")
        require(Fraction(r["h_over_m"]) == Fraction(r["exact_floor"], 2 * GRID * r["m"]), "h / m")
        require(r["defect_letters"] % 2 == 0, "both orders of each defect pair")
        dim = 1 << r["n"]
        identity_weight = abs(2 * GRID * r["m"] - r["exact_floor"])
        alpha_value = Fraction(identity_weight + 2 * GRID * r["defect_letters"], r["exact_floor"])
        pauli_value = Fraction(identity_weight * dim + 2 * GRID * r["pauli_weight_total"], r["exact_floor"] * dim)
        require(Fraction(r["alpha"]) == alpha_value and Fraction(r["alpha_pauli"]) == pauli_value, "alpha")
        require(sorted(r["cells"]) == sorted(str(k) for k in degrees_for(r["n"], r["m"])), "degrees")
        for k_text, c in r["cells"].items():
            require(0 <= c["L"] <= int(k_text), "truncation")
            require(c["x_micro"] > 0, "positive x")
            x = int(k_text) * (r["exact_floor"] + 0.5) / (GRID * r["m"] * r["m"])
            require(abs(c["x_micro"] - x * MICRO) <= 2, "x")
            x_value = c["x_micro"] / MICRO
            for prefix in ("", "pauli_"):
                log_value = abs(c[prefix + "log_norm_micro"]) / MICRO
                slack = 3 + 0.5 * (1 / x_value + log_value / x_value**2)
                rate = c[prefix + "log_norm_micro"] / c["x_micro"] * MICRO
                require(abs(c[prefix + "rate_micro"] - rate) <= slack, prefix + "rate")
                check_samples(c, prefix, prefix + "chebyshev")
            gap = c["log2_samples_micro"] - c["pauli_log2_samples_micro"]
            require(c["best"] in ("pauli", "rescaled"), "best estimator")
            if abs(gap) > 80:
                require(c["best"] == ("pauli" if gap > 0 else "rescaled"), "best estimator")
            require(sorted(c["series"]) == sorted(SERIES), "series samplers")
            best = min(c["log2_samples_micro"], c["pauli_log2_samples_micro"])
            others = [c["series"][name]["log2_samples_micro"] for name in SERIES if name != "monomial"]
            for name in SERIES:
                require(0 <= c["series"][name]["J"] <= int(k_text), name + " truncation")
                check_samples(c["series"][name], "", name)
            if all(o - best > 80 for o in others):
                require(c["chebyshev_lowest"], "chebyshev lowest")
            if any(best - o > 80 for o in others):
                require(not c["chebyshev_lowest"], "chebyshev lowest")
            logs = {"rescaled": c["log2_samples_micro"], "pauli": c["pauli_log2_samples_micro"]}
            logs.update({name: c["series"][name]["log2_samples_micro"] for name in SERIES})
            require(c["lowest"] in logs, "lowest sampler")
            require(all(logs[c["lowest"]] - value <= 80 for value in logs.values()), "lowest sampler")
            mono = monomial[(r["n"], tuple(r["support"]), k_text)]
            require(c["monomial_rate_micro"] == mono["rate_micro"], "monomial rate")
            require(c["monomial_log2_samples_micro"] == mono["log2_samples_micro"], "monomial sample count")
    require(result["verdicts"] == verdicts(result), "verdicts")


def serialize(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=1, sort_keys=True, allow_nan=False) + "\n"


def letter_matrices(n: int, prep: dict[str, Any]) -> list[np.ndarray]:
    """The defect letters as dense signed permutation matrices."""
    dim = 1 << n
    u = np.arange(dim)
    out = []
    for p, q in prep["defect"]:
        w, s = levels.letter_map(n, p, q)
        mat = np.zeros((dim, dim), dtype=np.int64)
        mat[w, u] = s
        out.append(mat)
    return out


def enumerate_q(maps: list[tuple[np.ndarray, int]], total: int, dim: int, length: int) -> Fraction:
    """E[(tr W / 2^n)^2] over words of the given length, each letter drawn by its integer weight: by enumeration."""
    acc = Fraction(0)
    for word in itertools.product(range(len(maps)), repeat=length):
        mat, weight = np.eye(dim, dtype=np.int64), 1
        for index in word:
            mat = maps[index][0] @ mat
            weight *= maps[index][1]
        trace = int(np.trace(mat))
        acc += Fraction(weight * trace * trace, total**length * dim * dim)
    return acc


def pauli_maps(prep: dict[str, Any]) -> list[tuple[np.ndarray, int]]:
    dim = 1 << prep["n"]
    u = np.arange(dim)
    table = pauli_table(prep)
    out = []
    for z, chi in zip(*np.nonzero(table), strict=True):
        mat = np.zeros((dim, dim), dtype=np.int64)
        mat[u ^ int(z), u] = 1 - 2 * (np.array([bin(int(chi) & int(x)).count("1") for x in u]) % 2)
        out.append((mat, int(table[z, chi])))
    return out


def self_test_item(item: tuple[int, tuple[int, ...]]) -> str:
    """Exact identities and enumeration controls on one support."""
    n, support = item
    prep = prep_item(item)
    dim, m = 1 << n, prep["m"]
    gram_int = np.array(gram_record.gram(n, gram_record.units(support)).tolist(), dtype=np.int64)
    mats = letter_matrices(n, prep)
    require(
        bool((m * np.eye(dim, dtype=np.int64) + sum(mats) == gram_int).all()), "m I plus the defect letters rebuild A"
    )
    floor = levels.largest_root_floor(
        levels.radical(gram_record.gram(n, gram_record.units(support)).charpoly()), m - 1, m * m
    )
    h = Fraction(floor, 2 * GRID)
    c_id, c_letter, total = weights(prep)
    require(c_id == (floor - 2 * GRID * m if h > m else 2 * GRID * m - floor), "identity weight |2048 m - F|")
    for k in prep["degrees"]:
        trunc = truncation(prep, k)
        require(trunc["h"] == h, "the truncation uses h = exact_floor / 2048")
        require(trunc["tau"][1] == (m - h) / h, "tr B / 2^n = (m - h) / h")
        partials = list(itertools.accumulate(g * t for g, t in zip(trunc["gamma"], trunc["tau"], strict=True)))
        require(partials[-1] == trunc["exact"], "the full rescaled sum equals the exact moment")
        least = trunc["L"]
        require(all(abs(p - trunc["exact"]) < TOLERANCE for p in partials[least:]), "partial sums from L stay inside")
        require(least == 0 or abs(partials[least - 1] - trunc["exact"]) >= TOLERANCE, "L is least")
        for centered in (False, True):
            ser = series(prep, k, centered)
            terms = list(itertools.accumulate(a * t for a, t in zip(ser["a"], ser["traces"], strict=True)))
            require(terms[-1] == ser["exact"] == trunc["exact"], "the full series equals the exact moment")
            require(ser["J"] == 0 or abs(terms[ser["J"] - 1] - ser["exact"]) >= TOLERANCE, "J is least")
        require(
            series(prep, k, False)["J"] == levels.truncation(prep["power_sums"], levels.chebyshev(k), m * m, dim), "J"
        )
    defect = tuple(tuple(pair) for pair in prep["defect"])
    totals = [sum(col) for col in zip(*[block_sums((n, defect, d, 2)) for d in range(dim)], strict=True)]
    identity = np.eye(dim, dtype=np.int64)
    for c, w in ((c_id, c_letter), (m, 1), (0, 1)):
        maps = ([(identity, c)] if c else []) + [(mat, w) for mat in mats]
        total_cw = c + w * len(mats)
        shifted = shifted_q(totals, c, w, total_cw, dim, 2)
        for i in (1, 2):
            require(shifted[i] == enumerate_q(maps, total_cw, dim, i), "the shift identity against enumeration")
    counts, raw_total = pauli_spectrum(prep)
    strings = pauli_maps(prep)
    rebuilt = m * dim * identity + 0
    for (mat, _), (z, chi) in zip(strings, zip(*np.nonzero(pauli_table(prep)), strict=True), strict=True):
        spectrum = shift_walsh(prep)[int(z)][int(chi)]
        rebuilt = rebuilt + int(spectrum) * mat
    require(bool((rebuilt == gram_int * dim).all()), "the Pauli strings rebuild A")
    for c, w in ((c_id * dim, c_letter), (m * dim, 1), (0, 1)):
        maps = ([(identity, c)] if c else []) + [(mat, w * a) for mat, a in strings]
        total_cw = c + w * raw_total
        values = pauli_q(counts, c, w, total_cw, dim, 2)
        for i in (1, 2):
            require(values[i] == enumerate_q(maps, total_cw, dim, i), "the Pauli route against enumeration")
    alpha = Fraction(total, floor)
    trunc = truncation(prep, prep["degrees"][0])
    q = shifted_q(
        [sum(col) for col in zip(*[block_sums((n, defect, d, trunc["L"])) for d in range(dim)], strict=True)],
        c_id,
        c_letter,
        total,
        dim,
        trunc["L"],
    )
    norm, second = cell_values(trunc, alpha, q)
    real, imaginary, previous, current = [Fraction(1)], [Fraction(0)], (Fraction(1), Fraction(0)), (Fraction(0), alpha)
    for _ in range(trunc["L"]):
        real.append(current[0])
        imaginary.append(current[1])
        previous, current = current, (-2 * alpha * current[1] - previous[0], 2 * alpha * current[0] - previous[1])
    magnitude = [abs(a) + abs(b) for a, b in zip(real, imaginary, strict=True)]
    require(
        norm == sum((abs(trunc["gamma"][e]) * magnitude[e] for e in range(trunc["L"] + 1)), Fraction(0)), "N recurrence"
    )
    if n == 4:
        letters_b = [(identity, Fraction(m) - h)] + [(mat, Fraction(1)) for mat in mats]
        mean, square = Fraction(0), Fraction(0)
        for ell in range(trunc["L"] + 1):
            for i, t in enumerate(levels.chebyshev(ell)):
                if not t:
                    continue
                coefficient = trunc["gamma"][ell] * t
                for word in itertools.product(range(len(letters_b)), repeat=i):
                    mat, value = np.eye(dim, dtype=np.int64), coefficient / h**i
                    for index in word:
                        mat = letters_b[index][0] @ mat
                        value *= letters_b[index][1]
                    trace = Fraction(int(np.trace(mat)), dim)
                    mean += value * trace
                    square += abs(value) * norm * trace * trace
        approx = sum((trunc["gamma"][e] * trunc["tau"][e] for e in range(trunc["L"] + 1)), Fraction(0))
        require(mean == approx, "E[X] by word enumeration equals the truncated sum")
        require(square / norm**2 == second, "E[X^2] / N^2 by word enumeration")
    return f"n = {n}"


def frontier_control() -> str:
    """The monomial series on the first sampler-frontier support reproduces that record's N and second moment."""
    row = json.loads((ROOT / FRONTIER_RECORD).read_text(encoding="utf-8"))["rows"][0]
    n, support = row["n"], tuple(row["support"])
    prep = prep_item((n, support))
    dim, m, letters = 1 << n, prep["m"], len(prep["defect"])
    expansions = {k_text: series(prep, int(k_text), False) for k_text in row["cells"]}
    top = max(ser["J"] for ser in expansions.values())
    defect = tuple(tuple(pair) for pair in prep["defect"])
    totals = [sum(col) for col in zip(*[block_sums((n, defect, d, top)) for d in range(dim)], strict=True)]
    q = shifted_q(totals, m, 1, m + letters, dim, top)
    for k_text, ser in expansions.items():
        cell = row["cells"][k_text]
        require(ser["J"] == cell["degree"], "J against the frontier record")
        norm, second = series_values(ser, Fraction(m + letters), q)
        require(abs(micro(log_fraction(norm)) - cell["log_norm_micro"]) <= 1, "N against the frontier record")
        require(bracket(second) == cell["moment_bracket_nano"], "E[X^2] / N^2 against the frontier record")
    return "frontier"


def wiring_control() -> str:
    """At n = 4, every sampler's N and second moment from sampler_values equal those of its explicit letter list: alpha
    as the sum of absolute coefficients and q_i as traces of powers of sum |coefficient| (M (x) M)."""
    n, support = 4, (1, 2, 10)
    prep = prep_item((n, support))
    dim, m = 1 << n, prep["m"]
    k = prep["degrees"][0]
    top = top_item(prep)
    defect = tuple(tuple(pair) for pair in prep["defect"])
    totals = [sum(col) for col in zip(*[block_sums((n, defect, d, top)) for d in range(dim)], strict=True)]
    spectrum = pauli_spectrum(prep)
    out = sampler_values(prep, totals, spectrum, k)
    h = Fraction(prep["exact_floor"], 2 * GRID)
    identity = np.eye(dim, dtype=np.int64)
    defects = [(mat, Fraction(1)) for mat in letter_matrices(n, prep)]
    walsh = shift_walsh(prep)
    strings = [
        (mat, Fraction(int(walsh[int(z)][int(chi)]), dim))
        for (mat, _), (z, chi) in zip(pauli_maps(prep), zip(*np.nonzero(pauli_table(prep)), strict=True), strict=True)
    ]
    gram_int = np.array(gram_record.gram(n, gram_record.units(support)).tolist(), dtype=np.int64)
    shifted_b = (gram_int.astype(object) - identity.astype(object) * h) / h
    lists = {
        "rescaled": ([(identity, (m - h) / h)] + [(a, c / h) for a, c in defects], shifted_b),
        "pauli": ([(identity, (m - h) / h)] + [(a, c / h) for a, c in strings], shifted_b),
        "monomial": ([(identity, Fraction(m))] + defects, gram_int),
        "centered": (defects, gram_int - m * identity),
        "pauli_monomial": ([(identity, Fraction(m))] + strings, gram_int),
        "pauli_centered": (strings, gram_int - m * identity),
    }
    for name, (letters_list, operator) in lists.items():
        rebuilt = sum((c * a.astype(object) for a, c in letters_list), np.zeros((dim, dim), dtype=object))
        require(
            bool((rebuilt == np.asarray(operator, dtype=object)).all()), name + ": the letters rebuild the operator"
        )
        alpha = sum((abs(c) for _, c in letters_list), Fraction(0))
        scale = math.lcm(*(abs(c).denominator for _, c in letters_list))
        ints = [(a, int(abs(c) * scale)) for a, c in letters_list]
        total_int = sum(w for _, w in ints)
        kron = sum((w * np.kron(a, a) for a, w in ints), np.zeros((dim * dim, dim * dim), dtype=np.int64))
        degree = out["values"][name][2]
        power, matrix, q = fmpz_mat(np.eye(dim * dim, dtype=np.int64).tolist()), fmpz_mat(kron.tolist()), [Fraction(1)]
        for i in range(1, degree + 1):
            power = power * matrix
            q.append(Fraction(int(sum(power[j, j] for j in range(dim * dim))), total_int**i * dim * dim))
        if name in ("rescaled", "pauli"):
            norm, second = cell_values(out["trunc"], alpha, q)
        else:
            norm, second = series_values(series(prep, k, name.endswith("centered")), alpha, q)
        require(out["alphas"][name] == alpha, name + ": alpha")
        if name in SERIES:
            # Horner over the absolute series at the Kronecker matrix: N = sum |a_i| alpha^i and
            # N E[X^2] / N^2 = tr(sum |a_i| K^i / scale^i) / 4^n, both without series_values.
            ser = series(prep, k, name.endswith("centered"))
            absolute = [abs(ser["a"][i]) for i in range(degree + 1)]
            horner = Fraction(0)
            for c in reversed(absolute):
                horner = horner * alpha + c
            scaled = [c / Fraction(scale) ** i for i, c in enumerate(absolute)]
            common = math.lcm(*(c.denominator for c in scaled))
            ints_c = [int(c * common) for c in scaled]
            acc = fmpz_mat((ints_c[-1] * np.eye(dim * dim, dtype=object)).tolist())
            for c_int in reversed(ints_c[:-1]):
                acc = acc * matrix + fmpz_mat((c_int * np.eye(dim * dim, dtype=object)).tolist())
            trace = int(sum(acc[j, j] for j in range(dim * dim)))
            oracle_second = Fraction(trace, common * dim * dim) / horner
            require((horner, oracle_second) == out["values"][name][:2], name + ": N and E[X^2] / N^2 by Horner")
        require(out["values"][name][:2] == (norm, second), name + ": N and E[X^2] / N^2 against explicit letters")
    return "wiring"


def self_test_job(item: tuple[int, tuple[int, ...]] | str) -> str:
    if item == "frontier":
        return frontier_control()
    if item == "wiring":
        return wiring_control()
    require(not isinstance(item, str), "self-test job")
    return self_test_item(item)  # type: ignore[arg-type]


def self_test() -> None:
    """Controls on a support with m - h > 0 (n = 4) and one with m - h < 0 (n = 5); mutants fail."""
    prep = prep_item((5, (3, 12, 20, 27, 5)))
    require(Fraction(prep["exact_floor"], 2 * GRID) > prep["m"], "the n = 5 fixture has m - h < 0")
    jobs: list[tuple[int, tuple[int, ...]] | str] = [(4, (1, 2, 10)), (5, (3, 12, 20, 27, 5)), "frontier", "wiring"]
    done = parallel.ordered_map(self_test_job, jobs, 1)
    require(done == ["n = 4", "n = 5", "frontier", "wiring"], "every control ran")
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
