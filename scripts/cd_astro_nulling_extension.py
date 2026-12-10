"""Exhaustive six- and eight-term kernel-nuller operands of A_5 at N = 32, against the textbook design.

Successor to scripts/cd_astro_nulling.py, whose four-term record keeps its bytes: the counts (dark rows, kernels,
live kernels) and the exact throughput enclosure come from that script's functions unchanged. The six-term family is
every set of six distinct indices in 0..31 with XOR 0; the eight-term family is every coset of a three-dimensional
subspace of F_2^5. The first coefficient is 1 and every other one lies in {1, -1, i, -i}. One index set is one work
item: it evaluates each phase pattern once per conjugation class (conjugation leaves every count and eigenvalue) and
weights a class by its size, so each histogram totals the family's operand count. Throughput enclosures of different
operands may overlap, so the record keeps the largest upper bound and the largest exact rational value separately.

Usage: "$PYTHON" scripts/cd_astro_nulling_extension.py (--out PATH | --check PATH | --self-test)
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import cd_astro_nulling as base  # noqa: E402

import parallel  # noqa: E402

SCHEMA = "cd-astro-nulling-extension-v1"
SOURCES = (
    "gororoba_quantum/cd_core.py",
    "gororoba_quantum/parallel.py",
    "scripts/cd_astro_nulling.py",
    "scripts/cd_astro_nulling_extension.py",
)
INPUTS = 32
# Eight textbook four-input kernel-nullers (Martinache and Ireland 2018) give 3 live kernels per 4 inputs at
# throughput 3/4; the four-term record's self-test checks both values on the textbook rows.
TEXTBOOK_LIVE = 3 * INPUTS // 4
TEXTBOOK_THROUGHPUT = Fraction(3, 4)
FOUR_TERM_THROUGHPUT = Fraction(1, 4)
EXAMPLES = 3

SetRow = dict[str, Any]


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


def classes(length: int) -> list[tuple[tuple[str, ...], int]]:
    """Phase patterns of the non-leading terms, one per conjugation class, with the class size."""
    rows = []
    for phases in itertools.product(base.PHASE_NAMES, repeat=length - 1):
        conjugate = tuple(base.CONJUGATE[t] for t in phases)
        if phases <= conjugate:
            rows.append((phases, 1 if phases == conjugate else 2))
    return rows


def set_item(indices: tuple[int, ...]) -> SetRow:
    """Weighted live and dark histograms of one index set, its maxima and their first patterns."""
    live_hist: Counter[int] = Counter()
    dark_hist: Counter[int] = Counter()
    top = -1
    top_patterns: list[tuple[str, ...]] = []
    upper: Fraction | None = None
    upper_pattern: tuple[str, ...] | None = None
    upper_bounds: base.Bounds | None = None
    upper_live = 0
    rational: Fraction | None = None
    live_operands = 0
    for phases, weight in classes(len(indices)):
        dark, _, live, thr = base.xor_item((indices, phases))
        live_hist[live] += weight
        dark_hist[dark] += weight
        if live > top:
            top, top_patterns = live, [phases]
        elif live == top and len(top_patterns) < EXAMPLES:
            top_patterns.append(phases)
        if thr is not None:
            live_operands += weight
            if upper is None or thr[1] > upper:
                upper, upper_pattern, upper_bounds, upper_live = thr[1], phases, thr, live
            if thr[0] == thr[1] and (rational is None or thr[0] > rational):
                rational = thr[0]
    return {
        "indices": indices,
        "live": dict(live_hist),
        "dark": dict(dark_hist),
        "top": top,
        "top_patterns": top_patterns,
        "live_operands": live_operands,
        "upper": upper,
        "upper_pattern": upper_pattern,
        "upper_bounds": upper_bounds,
        "upper_live": upper_live,
        "rational": rational,
    }


def family(sets: list[tuple[int, ...]]) -> dict[str, Any]:
    rows = parallel.ordered_map(set_item, sets, min_items=1)
    live: Counter[int] = Counter()
    dark: Counter[int] = Counter()
    for row in rows:
        live.update(row["live"])
        dark.update(row["dark"])
    top = max(row["top"] for row in rows)
    examples = [
        {"indices": list(row["indices"]), "phases": list(p), "live": top}
        for row in rows
        if row["top"] == top
        for p in row["top_patterns"]
    ][:EXAMPLES]
    with_upper = [row for row in rows if row["upper"] is not None]
    record: dict[str, Any] = {
        "index_sets": len(sets),
        "operands": sum(live.values()),
        "live_histogram": hist(live),
        "dark_histogram": hist(dark),
        "max_live": top,
        "max_live_operands": live[top],
        "max_live_examples": examples,
        "operands_with_live_kernel": sum(row["live_operands"] for row in rows),
    }
    if with_upper:
        best = max(with_upper, key=lambda row: row["upper"])
        rationals = [row["rational"] for row in with_upper if row["rational"] is not None]
        record["max_throughput_upper_bound"] = base.decimal_bound(best["upper"], True)
        record["max_throughput_example"] = {
            "indices": list(best["indices"]),
            "phases": list(best["upper_pattern"]),
            "live": best["upper_live"],
            "throughput": base.bounds_text(*best["upper_bounds"]),
        }
        record["max_rational_throughput"] = str(max(rationals)) if rationals else None
        record["max_upper"] = best["upper"]
    return record


def hist(counter: Counter[int]) -> dict[str, int]:
    return {str(k): v for k, v in sorted(counter.items())}


def build_result() -> dict[str, Any]:
    six = family(six_term_sets())
    eight = family(coset_sets())
    uppers = [f.pop("max_upper") for f in (six, eight) if "max_upper" in f]
    best = max(uppers) if uppers else Fraction(0)
    return {
        "schema": SCHEMA,
        "six_term_xor_zero": six,
        "eight_term_cosets": eight,
        "textbook": {"live_at_32_inputs": TEXTBOOK_LIVE, "throughput": str(TEXTBOOK_THROUGHPUT)},
        "prediction_checks": {
            "E1_six_max_live_at_most_6": six["max_live"] <= 6,
            "E1_six_live_share_under_one_percent": 100 * six["operands_with_live_kernel"] < six["operands"],
            "E2_eight_max_live_at_most_12": eight["max_live"] <= 12,
            "E3_below_textbook_live": max(six["max_live"], eight["max_live"]) < TEXTBOOK_LIVE,
            "E3_throughput_at_most_textbook": best <= TEXTBOOK_THROUGHPUT,
            "E4_throughput_at_most_four_term": best <= FOUR_TERM_THROUGHPUT,
        },
        "sources_sha256": {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() for path in SOURCES},
    }


def check(path: Path) -> None:
    if path.read_bytes() != base.canonical(build_result()).encode("utf-8"):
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
    expect(sum(w for _, w in classes(4)) == 64 and sum(w for _, w in classes(6)) == 1024, "class weights")
    # The four-term record's maximizing set: 6 live kernels and throughput 1/4 at phases (i, i, 1).
    row = set_item((1, 2, 17, 18))
    expect(row["top"] == 6, "four-term maximum 6")
    expect(sum(row["live"].values()) == 64, "four-term weights total 64")
    expect(row["rational"] == Fraction(1, 4), "four-term best throughput 1/4")
    record = base.xor_item(((1, 2, 17, 18), ("i", "i", "1")))
    expect(record[2] == 6 and record[3] == (Fraction(1, 4), Fraction(1, 4)), "four-term operand (i, i, 1)")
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
        args.out.write_text(base.canonical(build_result()), encoding="utf-8")
        return 0
    check(args.check)
    return 0


if __name__ == "__main__":
    sys.exit(main())
