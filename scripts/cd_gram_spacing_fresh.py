"""Compare a fresh QRNG-seeded Gram cohort with the original retained moment cohort."""

from __future__ import annotations

import argparse
import hashlib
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
from qrng_seeds import add_seed_argument, resolve, seed_record
from replay_values import require_replay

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
    if len(now) < 2 or len(before) < 2:
        raise ValueError("each Gram cohort needs two defined ratios")
    current_mean, original_mean = mean(now), mean(before)
    a, b = stdev(now) ** 2 / len(now), stdev(before) ** 2 / len(before)
    difference = current_mean - original_mean
    if a + b == 0:
        raise ValueError("the Welch comparison requires positive variance in at least one cohort")
    degrees = (a + b) ** 2 / (a * a / (len(now) - 1) + b * b / (len(before) - 1))
    error = 0.05 / len(LEVELS)
    half = math.sqrt(a + b) * float(t.ppf(1 - error / 2, degrees))
    lower, upper = difference - half, difference + half
    return {
        "fresh_mean": round(current_mean, 10),
        "fresh_standard_error": round(math.sqrt(a), 10),
        "original_mean": round(original_mean, 10),
        "original_standard_error": round(math.sqrt(b), 10),
        "difference": round(difference, 10),
        "welch_interval": [round(lower, 10), round(upper, 10)],
        "welch_nominal_level": round(1 - error, 10),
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
        if ratio is not None and (type(ratio) is not int or not 0 <= ratio <= moments.NANO):
            raise ValueError("a Gram ratio must be an integer in nanounits between zero and one")
        if support in supports and supports[support] != ratio:
            raise ValueError("the same support has different all-root ratios")
        supports[support] = ratio
        if ratio is None:
            skipped += 1
        else:
            values.append(ratio)
    return supports, values, skipped


def checked_ratio(item: tuple[int, tuple[int, ...], int | None]) -> None:
    level, support, expected = item
    if moments.gap_item((level, support))["r_nano"] != expected:
        raise ValueError("the fresh producer differs on a pinned predecessor support")


def pack_report(samples: list[dict[str, Any]], sources: list[str], count: int) -> dict[str, Any]:
    predecessor = pinned(ROOT, MOMENT)
    receipt_paths = sorted({resolve(source, ROOT)[1] for source in sources})
    prediction = ROOT / "docs/evidence/cd-gram-spacing-fresh/predictions.md"
    summary = {}
    controls: list[tuple[int, tuple[int, ...], int | None]] = []
    for level, reference in zip(LEVELS, EXPLORATORY, strict=True):
        fresh, current, fresh_skipped = view(samples, level)
        original, before, original_skipped = view(predecessor["value"], level)
        keys = tuple(original)
        control_keys = (keys[0], keys[-1])
        controls.extend((level, support, original[support]) for support in control_keys)
        shared = fresh.keys() & original.keys()
        if any(fresh[support] != original[support] for support in shared):
            raise ValueError("the original and fresh producers disagree on a shared support")
        summary[str(level)] = compare(current, before, reference) | {
            "fresh_defined": len(current),
            "original_defined": len(before),
            "fresh_undefined": fresh_skipped,
            "original_undefined": original_skipped,
            "shared_supports": len(shared),
            "predecessor_parity_controls": len(control_keys),
        }
    ordered_map(checked_ratio, controls, min_items=2)
    return {
        "schema": "cd-gram-spacing-fresh-v1",
        "original_sha256": predecessor["file_sha256"],
        "prediction_sha256": hashlib.sha256(prediction.read_bytes()).hexdigest(),
        "draw_sha256": {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in receipt_paths},
        "joint_prediction_holds": all(row["prediction_holds"] for row in summary.values()),
        "seed_source": seed_record("scripts/cd_gram_spacing_fresh.py", "--seed", "cd-gram-spacing-fresh", sources),
        "samples_per_level": count,
        "summary": summary,
        "samples": samples,
    }


def report(words: list[int], sources: list[str], count: int) -> dict[str, Any]:
    samples = ordered_map(moments.gap_item, support_items(words, count), min_items=2)
    return pack_report(samples, sources, count)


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
        require_replay(json.loads(text), json.loads(args.check.read_bytes()), float_tolerance=1e-9)
    else:
        args.out.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
