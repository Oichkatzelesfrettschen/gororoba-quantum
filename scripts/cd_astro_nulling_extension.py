"""Exhaustive six- and eight-term kernel-nuller operands of A_5 at N = 32, against two baselines.

Successor to scripts/cd_astro_nulling.py, whose four-term record keeps its bytes: the counts (dark rows, kernels,
live kernels) and the exact throughput enclosure come from that script's functions unchanged. The six-term family is
every set of six distinct indices in 0..31 with XOR 0; the eight-term family is every coset of a three-dimensional
subspace of F_2^5. The first coefficient is 1 and every other one lies in {1, -1, i, -i}. Each work item is one index
set and one block of its phase patterns, one pattern per conjugation class (conjugation leaves every count and
eigenvalue); a class weighs 1 when the pattern is real and 2 otherwise, so each histogram totals the family's operand
count. Throughput enclosures of different operands can overlap, so the record keeps the largest lower and the largest
upper endpoint separately and reads a threshold prediction as inconclusive when the two straddle it.

Baselines at 32 inputs: eight textbook four-input kernel-nullers (Martinache and Ireland 2018; 56 outputs, 24 live
kernels, throughput 3/4) and a 32-output unitary built from the Sylvester-Hadamard rows, h_0 and h_31 with phase
1 + i and the pairs h_(2k-1) +- i h_(2k) for k = 1..15 (31 dark rows, 15 live kernels, throughput 31/32).

Usage: "$PYTHON" scripts/cd_astro_nulling_extension.py (--out PATH | --check PATH | --self-test)
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import itertools
import sys
from collections import Counter
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import cd_astro_nulling as base  # noqa: E402

import parallel  # noqa: E402

SCHEMA = "cd-astro-nulling-extension-v2"
SOURCES = (
    "gororoba_quantum/cd_core.py",
    "gororoba_quantum/parallel.py",
    "scripts/cd_astro_nulling.py",
    "scripts/cd_astro_nulling_extension.py",
)
INPUTS = 32
BLOCK = 256
TEXTBOOK_UNITS = INPUTS // 4
FOUR_TERM_THROUGHPUT = Fraction(1, 4)
EXAMPLES = 3

Pattern = tuple[str, ...]
WorkItem = tuple[tuple[int, ...], int]
Partial = dict[str, Any]


def six_term_sets() -> list[tuple[int, ...]]:
    return [c for c in itertools.combinations(range(INPUTS), 6) if c[0] ^ c[1] ^ c[2] ^ c[3] ^ c[4] ^ c[5] == 0]


def span(generators: tuple[int, ...]) -> frozenset[int]:
    points = {0}
    for g in generators:
        points |= {x ^ g for x in points}
    return frozenset(points)


def coset_sets() -> list[tuple[int, ...]]:
    subspaces = {s for s in (span(g) for g in itertools.combinations(range(1, INPUTS), 3)) if len(s) == 8}
    return sorted({tuple(sorted(x ^ t for x in s)) for s in subspaces for t in range(INPUTS)})


def affine(indices: tuple[int, ...]) -> bool:
    """A set is a coset of a subspace exactly when it holds x ^ y ^ z for every three of its members."""
    members = set(indices)
    return all(x ^ y ^ z in members for x, y, z in itertools.combinations(indices, 3))


@functools.cache
def classes(length: int) -> tuple[tuple[Pattern, int], ...]:
    """Phase patterns of the non-leading terms, one per conjugation class, with the class size."""
    rows = []
    for phases in itertools.product(base.PHASE_NAMES, repeat=length - 1):
        conjugate = tuple(base.CONJUGATE[t] for t in phases)
        if phases <= conjugate:
            rows.append((phases, 1 if phases == conjugate else 2))
    return tuple(rows)


def work_items(sets: list[tuple[int, ...]]) -> list[WorkItem]:
    return [(c, start) for c in sets for start in range(0, len(classes(len(c))), BLOCK)]


def block_item(item: WorkItem) -> Partial:
    """Weighted histograms and throughput extremes of one block of one index set's phase classes."""
    indices, start = item
    live_hist: Counter[int] = Counter()
    dark_hist: Counter[int] = Counter()
    top = -1
    top_patterns: list[Pattern] = []
    upper: tuple[Fraction, Pattern, base.Bounds, int] | None = None
    lower: Fraction | None = None
    rational: Fraction | None = None
    rational_weight = 0
    rational_live = 0
    live_operands = 0
    for phases, weight in classes(len(indices))[start : start + BLOCK]:
        dark, _, live, thr = base.xor_item((indices, phases))
        live_hist[live] += weight
        dark_hist[dark] += weight
        if live > top:
            top, top_patterns = live, [phases]
        elif live == top and len(top_patterns) < EXAMPLES:
            top_patterns.append(phases)
        if thr is None:
            continue
        live_operands += weight
        if upper is None or thr[1] > upper[0]:
            upper = (thr[1], phases, thr, live)
        lower = thr[0] if lower is None else max(lower, thr[0])
        if thr[0] == thr[1]:
            if rational is None or thr[0] > rational:
                rational, rational_weight, rational_live = thr[0], weight, live
            elif thr[0] == rational:
                rational_weight += weight
                rational_live = max(rational_live, live)
    return {
        "indices": indices,
        "live": live_hist,
        "dark": dark_hist,
        "top": top,
        "top_patterns": top_patterns,
        "live_operands": live_operands,
        "upper": upper,
        "lower": lower,
        "rational": rational,
        "rational_weight": rational_weight,
        "rational_live": rational_live,
    }


def verdict(lower: Fraction, upper: Fraction, threshold: Fraction) -> str:
    """'holds' when every value is at most the threshold, 'misses' when one exceeds it, else 'inconclusive'."""
    if upper <= threshold:
        return "holds"
    if lower > threshold:
        return "misses"
    return "inconclusive"


def family(sets: list[tuple[int, ...]]) -> dict[str, Any]:
    parts = parallel.ordered_map(block_item, work_items(sets), min_items=1)
    live: Counter[int] = Counter()
    dark: Counter[int] = Counter()
    for part in parts:
        live.update(part["live"])
        dark.update(part["dark"])
    top = max(part["top"] for part in parts)
    examples = [
        {"indices": list(part["indices"]), "phases": list(p), "live": top}
        for part in parts
        if part["top"] == top
        for p in part["top_patterns"]
    ][:EXAMPLES]
    record: dict[str, Any] = {
        "index_sets": len(sets),
        "operands": sum(live.values()),
        "live_histogram": hist(live),
        "dark_histogram": hist(dark),
        "max_live": top,
        "max_live_operands": live[top],
        "max_live_examples": examples,
        "operands_with_live_kernel": sum(part["live_operands"] for part in parts),
    }
    uppers = [part for part in parts if part["upper"] is not None]
    if not uppers:
        record["throughput"] = None
        return record
    best = max(uppers, key=lambda part: part["upper"][0])
    value, phases, bounds, best_live = best["upper"]
    max_lower = max(part["lower"] for part in uppers)
    rationals = [part for part in uppers if part["rational"] is not None]
    max_rational = max((part["rational"] for part in rationals), default=None)
    at_rational = [part for part in rationals if part["rational"] == max_rational]
    record["throughput"] = {
        "max_lower_bound": base.decimal_bound(max_lower, False),
        "max_upper_bound": base.decimal_bound(value, True),
        "maximum_is_rational": bool(max_rational is not None and max_rational == value),
        "max_rational": str(max_rational) if max_rational is not None else None,
        "max_rational_operands": sum(part["rational_weight"] for part in at_rational),
        "max_live_at_max_rational": max((part["rational_live"] for part in at_rational), default=None),
        "upper_bound_witness": {
            "indices": list(best["indices"]),
            "phases": list(phases),
            "live": best_live,
            "throughput": base.bounds_text(*bounds),
        },
    }
    record["_bounds"] = (max_lower, value)
    return record


def hist(counter: Counter[int]) -> dict[str, int]:
    return {str(k): v for k, v in sorted(counter.items())}


def hadamard_rows() -> tuple[base.Rows, base.Rows]:
    """The 32-output unitary of the module docstring, as Gaussian-integer real and imaginary parts."""
    h = [[1]]
    for _ in range(5):
        h = [r + r for r in h] + [r + [-x for x in r] for r in h]
    real, imag = [list(h[0])], [list(h[0])]
    for k in range(1, 16):
        real += [list(h[2 * k - 1]), list(h[2 * k - 1])]
        imag += [list(h[2 * k]), [-x for x in h[2 * k]]]
    real.append(list(h[31]))
    imag.append(list(h[31]))
    return real, imag


def baselines() -> dict[str, Any]:
    real, imag = base.textbook_rows()
    unit = base.analyze(real, imag)
    unit_throughput = base.throughput(real, imag)
    h_real, h_imag = hadamard_rows()
    unitary = base.analyze(h_real, h_imag)
    unitary_throughput = base.throughput(h_real, h_imag)
    base.require(unit_throughput[0] == unit_throughput[1], "textbook throughput is rational")
    base.require(unitary_throughput[0] == unitary_throughput[1], "unitary throughput is rational")
    return {
        "textbook_bank": {
            "units": TEXTBOOK_UNITS,
            "outputs": TEXTBOOK_UNITS * len(real),
            "live": TEXTBOOK_UNITS * unit["live"],
            "throughput": str(unit_throughput[0]),
        },
        "hadamard_unitary": {
            "outputs": len(h_real),
            "dark": unitary["dark"],
            "live": unitary["live"],
            "throughput": str(unitary_throughput[0]),
        },
    }


def build_result() -> dict[str, Any]:
    six = family(six_term_sets())
    eight = family(coset_sets())
    lines = baselines()
    textbook_live = lines["textbook_bank"]["live"]
    textbook_throughput = Fraction(lines["textbook_bank"]["throughput"])
    bounds = [f.pop("_bounds") for f in (six, eight) if "_bounds" in f]
    lower = max((b[0] for b in bounds), default=Fraction(0))
    upper = max((b[1] for b in bounds), default=Fraction(0))
    return {
        "schema": SCHEMA,
        "six_term_xor_zero": six,
        "eight_term_cosets": eight,
        "baselines": lines,
        "prediction_checks": {
            "E1_six_max_live_at_most_6": six["max_live"] <= 6,
            "E1_six_live_share_under_one_percent": 100 * six["operands_with_live_kernel"] < six["operands"],
            "E2_eight_max_live_at_most_12": eight["max_live"] <= 12,
            "E3_below_textbook_live": max(six["max_live"], eight["max_live"]) < textbook_live,
            "E3_throughput_at_most_textbook": verdict(lower, upper, textbook_throughput),
            "E4_throughput_at_most_four_term": verdict(lower, upper, FOUR_TERM_THROUGHPUT),
        },
        "sources_sha256": {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() for path in SOURCES},
    }


def check(path: Path, build: Callable[[], dict[str, Any]] = build_result) -> None:
    if path.read_bytes() != base.canonical(build()).encode("utf-8"):
        raise SystemExit(f"cd_astro_nulling_extension: {path} differs from the recomputed record")
    print(f"cd_astro_nulling_extension: {path} matches the recomputed record")


def expect(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"cd_astro_nulling_extension self-test failed: {message}")


def self_test() -> int:
    expect(len(six_term_sets()) == 27776, "six-term set count")
    cosets = coset_sets()
    expect(len(cosets) == 620 and all(affine(c) for c in cosets), "620 affine eight-term cosets")
    expect(not affine((0, 1, 2, 3, 4, 5, 6, 8)), "mutation: a non-affine set passes the coset test")
    for length in (4, 6):
        listed = [p for p, _ in classes(length)]
        orbit = set(listed) | {tuple(base.CONJUGATE[t] for t in p) for p in listed}
        expect(len(set(listed)) == len(listed) and len(orbit) == 4 ** (length - 1), f"classes({length}) orbits")
    # The four-term record's maximizing set: 6 live kernels and throughput 1/4.
    four = block_item(((1, 2, 17, 18), 0))
    expect(four["top"] == 6 and sum(four["live"].values()) == 64, "four-term maximum 6 over 64 operands")
    expect(four["rational"] == Fraction(1, 4), "four-term best throughput 1/4")
    # The eight-term witness of throughput 3/8, sparse against dense.
    witness = ((1, 2, 9, 10, 17, 18, 25, 26), ("-i", "i", "-1", "-1", "i", "-i", "1"))
    sparse = base.xor_item(witness)
    expect(sparse[:3] == base.dense_xor_item(witness)[:3] == (24, 12, 6), "eight-term witness counts 24/12/6")
    expect(sparse[3] == (Fraction(3, 8), Fraction(3, 8)), "eight-term witness throughput 3/8")
    expect(verdict(Fraction(1, 5), Fraction(1, 3), FOUR_TERM_THROUGHPUT) == "inconclusive", "straddling bounds")
    lines = baselines()
    expect(lines["textbook_bank"] == {"units": 8, "outputs": 56, "live": 24, "throughput": "3/4"}, "textbook bank")
    expect(lines["hadamard_unitary"] == {"outputs": 32, "dark": 31, "live": 15, "throughput": "31/32"}, "unitary")
    print("cd_astro_nulling_extension self-test passed")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--out", type=Path)
    group.add_argument("--check", type=Path)
    group.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    if args.out:
        args.out.write_bytes(base.canonical(build_result()).encode("utf-8"))
        return 0
    check(args.check)
    return 0


if __name__ == "__main__":
    sys.exit(main())
