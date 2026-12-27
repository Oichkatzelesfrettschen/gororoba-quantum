"""Compare a fresh QRNG-seeded Gram cohort with the original retained moment cohort."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from statistics import mean, stdev
from typing import Any

import cd_gram_moment_levels as moments
import numpy as np
from retained_contrasts import MOMENT, pinned
from scipy.stats import t

from parallel import ordered_map
from qrng_seeds import add_seed_argument, seed_record

LEVELS = (7, 8)
WORDS_PER_LEVEL = 8
TRIALS = 1_000
EXPLORATORY = (0.577, 0.580)
ROOT = Path(__file__).resolve().parents[1]


def support_items(words: list[int], count: int) -> list[tuple[int, tuple[int, ...]]]:
    streams = [tuple(words[i : i + WORDS_PER_LEVEL]) for i in range(0, len(words), WORDS_PER_LEVEL)]
    if len(words) != WORDS_PER_LEVEL * len(LEVELS) or len(set(streams)) != len(LEVELS):
        raise ValueError("each level requires a distinct sequence of eight QRNG words")
    rows: list[tuple[int, tuple[int, ...]]] = []
    for level, stream in zip(LEVELS, streams, strict=True):
        rng = np.random.default_rng(np.random.SeedSequence(stream))
        rows.extend(
            (level, tuple(sorted(map(int, rng.choice(1 << level, 2 * level, replace=False))))) for _ in range(count)
        )
    return rows


def compare(current: list[int], original: list[int], exploratory: float) -> dict[str, Any]:
    now, before = ([value / moments.NANO for value in group] for group in (current, original))
    current_mean, original_mean = mean(now), mean(before)
    a, b = stdev(now) ** 2 / len(now), stdev(before) ** 2 / len(before)
    difference = current_mean - original_mean
    degrees = (a + b) ** 2 / (a * a / (len(now) - 1) + b * b / (len(before) - 1))
    half = math.sqrt(a + b) * float(t.ppf(0.9875, degrees))
    lower, upper = difference - half, difference + half
    return {
        "fresh_mean": current_mean,
        "fresh_standard_error": math.sqrt(a),
        "original_mean": original_mean,
        "original_standard_error": math.sqrt(b),
        "difference": difference,
        "welch_interval_97_5_percent": [lower, upper],
        "interval_direction": "positive" if lower > 0 else "negative" if upper < 0 else "inconclusive",
        "exploratory_rounded_mean": exploratory,
        "prediction_holds": difference > 0 and abs(current_mean - exploratory) <= 0.005,
    }


def view(rows: list[dict[str, Any]], level: int) -> tuple[dict[tuple[int, ...], int | None], list[int], int]:
    supports: dict[tuple[int, ...], int | None] = {}
    values = []
    skipped = 0
    for row in rows:
        if row["n"] != level:
            continue
        support = tuple(sorted(row["support"]))
        ratio = row["r_nano"]
        if (
            len(support) != 2 * level
            or len(set(support)) != len(support)
            or not 0 <= support[0] <= support[-1] < 1 << level
        ):
            raise ValueError("invalid Gram support")
        if support in supports and supports[support] != ratio:
            raise ValueError("the same support has different all-root ratios")
        supports[support] = ratio
        if ratio is None:
            skipped += 1
        else:
            values.append(ratio)
    return supports, values, skipped


def report(words: list[int], sources: list[str], count: int) -> dict[str, Any]:
    predecessor = pinned(ROOT, MOMENT)
    samples = ordered_map(moments.gap_item, support_items(words, count), min_items=2)
    summary = {}
    for level, reference in zip(LEVELS, EXPLORATORY, strict=True):
        fresh, current, fresh_skipped = view(samples, level)
        original, before, original_skipped = view(predecessor["value"], level)
        shared = fresh.keys() & original.keys()
        if any(fresh[support] != original[support] for support in shared):
            raise ValueError("the original and fresh producers disagree on a shared support")
        summary[str(level)] = compare(current, before, reference) | {
            "fresh_defined": len(current),
            "original_defined": len(before),
            "fresh_undefined": fresh_skipped,
            "original_undefined": original_skipped,
            "shared_supports": len(shared),
        }
    return {
        "schema": "cd-gram-spacing-fresh-v1",
        "original_sha256": predecessor["file_sha256"],
        "seed_source": seed_record("scripts/cd_gram_spacing_fresh.py", "--seed", "cd-gram-spacing-fresh", sources),
        "samples_per_level": count,
        "summary": summary,
        "samples": samples,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    add_seed_argument(parser, "--seed", nargs="+", required=True)
    parser.add_argument("--count", type=int, default=TRIALS)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    args = parser.parse_args()
    if not 3 <= args.count <= TRIALS:
        parser.error(f"count must be between 3 and {TRIALS}")
    text = json.dumps(report(args.seed, args.seed_source, args.count), indent=2, sort_keys=True, allow_nan=False) + "\n"
    if args.check:
        if text != args.check.read_text(encoding="utf-8"):
            raise SystemExit("fresh spacing replay differs")
    else:
        args.out.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
