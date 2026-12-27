"""Estimate variance of a retained cyclic-donor mean under finite-range dependence."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
from statistics import mean, stdev
from typing import Any

import cd_gram_level_spacing as spacing
import cd_gram_spacing_controls as controls

from parallel import ordered_map
from replay_values import require_replay

ROOT = Path(__file__).resolve().parents[1]
PREDECESSOR = "docs/evidence/retained-contrast-controls/spacing-full.json"
PREDECESSOR_SHA256 = "b7c5186545102b08f052752e1c7fac8746e1210beeff1336d27fc97b62a26db4"

CONTRASTS = {
    "border": ("split", "border_shuffled", 1),
    "two_controls": ("border_shuffled", "folds_paired", 1),
    "fold_dependence": ("folds_paired", "folds_independent", 2),
}


def ring_uncertainty(changes: list[float], radius: int) -> dict[str, Any]:
    """Use disjoint-index products to estimate the squared marginal mean."""
    size = len(changes)
    window = 2 * radius + 1
    if radius < 0 or size <= window:
        raise ValueError("the donor ring must contain disjoint pairs")
    average = mean(changes)
    centered = [value - average for value in changes]
    lag_products = [
        math.fsum(value * centered[(index + lag) % size] for index, value in enumerate(centered)) / size
        for lag in range(radius + 1)
    ]
    near_sum = lag_products[0] + 2 * math.fsum(lag_products[1:])
    # Summing the centered product over every cyclic lag gives zero.
    far_product = -near_sum / (size - window)
    covariances = [value - far_product for value in lag_products]
    variance = (covariances[0] + 2 * math.fsum(covariances[1:])) / size
    return {
        "mean": round(average, 10),
        "overlap_radius": radius,
        "lag_covariances": [round(value, 10) for value in covariances],
        "mean_variance_estimate": round(variance, 12),
        "overlap_adjusted_standard_error": round(math.sqrt(variance), 10) if variance >= 0 else None,
        "iid_standard_error": round(stdev(changes) / math.sqrt(size), 10),
    }


def donor_item(item: tuple[int, int, int]) -> dict[str, float]:
    level, index, count = item
    own, first, second = (controls.split_matrix(level, (index + offset) % count) for offset in range(3))
    independent = controls.supply_border(first, own)
    center = len(first) // 2
    independent[center:-1, center:-1] = second[center:-1, center:-1]
    return {
        "split": controls.card(own),
        "border_shuffled": controls.card(controls.supply_border(own, first)),
        "folds_paired": controls.card(controls.supply_border(first, own)),
        "folds_independent": controls.card(independent),
    }


def report(limit: int) -> dict[str, Any]:
    summaries: dict[str, Any] = {}
    for level, count in spacing.SAMPLES.items():
        count = min(count, limit) if limit else count
        rows = ordered_map(donor_item, [(level, index, count) for index in range(count)], min_items=2)
        summaries[str(level)] = {
            "samples": count,
            "contrasts": {
                name: ring_uncertainty([row[after] - row[before] for row in rows], radius)
                for name, (before, after, radius) in CONTRASTS.items()
            },
        }
    evidence = {"schema": "cd-gram-border-uncertainty-v1", "levels": summaries}
    if not limit:
        raw = (ROOT / PREDECESSOR).read_bytes()
        if hashlib.sha256(raw).hexdigest() != PREDECESSOR_SHA256:
            raise ValueError("retained border predecessor digest differs")
        baseline = json.loads(raw)["border_controls"]
        for key, entry in summaries.items():
            for name, values in entry["contrasts"].items():
                expected = baseline[key]["contrasts"][name]
                if (values["mean"], values["iid_standard_error"]) != (expected["mean"], expected["standard_error"]):
                    raise ValueError(f"cyclic donor contrast differs from its predecessor at level {key}: {name}")
        evidence["predecessor_sha256"] = PREDECESSOR_SHA256
    return evidence


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=0)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    args = parser.parse_args()
    if args.limit != 0 and args.limit < 6:
        parser.error("the ring needs at least six indices")
    text = json.dumps(report(args.limit), indent=2, sort_keys=True, allow_nan=False) + "\n"
    if args.check:
        require_replay(json.loads(text), json.loads(args.check.read_bytes()), float_tolerance=1e-9)
    else:
        args.out.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
