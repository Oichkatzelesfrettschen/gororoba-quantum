"""Test placement covariance assumptions on the retained Kingston echo observations."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import kernel_echo_frames_crossed as crossed
import numpy as np
from scipy.stats import chi2

from parallel import ordered_map


def fit_item(item: tuple[np.ndarray, np.ndarray, np.ndarray, bool, bool]) -> dict[str, Any]:
    indices, values, known, shared, slope = item
    return crossed.fit(indices, values, known, shared_placement=shared, placement_echo=slope, diagnostics=True)


def report(run: Path) -> dict[str, Any]:
    retained = crossed.baseline.report(run)
    if json.loads((run / "placements.json").read_bytes()) != retained:
        raise ValueError("retained placements report differs from replay")
    head, group = json.loads((run / "collect.json").read_bytes())
    indices, values, known = crossed.observations(run, head, group)
    policies = {"restricted": (False, False), "shared": (True, False), "slope": (False, True), "both": (True, True)}
    models = dict(
        zip(
            policies,
            ordered_map(fit_item, [(indices, values, known, *policy) for policy in policies.values()], min_items=2),
            strict=True,
        )
    )
    objective = "negative_restricted_log_likelihood"
    baseline = models["restricted"][objective]
    statistics = {}
    mixture = float(chi2.ppf(0.9, 1))
    interior = float(chi2.ppf(0.95, 1))
    for name, model in models.items():
        delta = 2 * (baseline - model[objective])
        if delta < -1e-6:
            raise ValueError(f"nested covariance fit {name} has a worse objective than its restriction")
        statistics[name] = {
            "twice_restricted_likelihood_gain": round(max(0.0, delta), 8),
            "fixed_specific_exceeds_random_specific": model["variance"]["placement_fixed"]
            > model["variance"]["placement_random"],
        }
        if name in ("shared", "slope"):
            statistics[name].update(
                exceeds_one_parameter_boundary_cutoff=delta > mixture,
                exceeds_one_parameter_interior_cutoff=delta > interior,
            )
    windows = {(item["start"], item["stop"]) for item in group["executed"].values()}
    return {
        "schema": "kingston-placement-sensitivity-v1",
        "source_sha256": {
            name: hashlib.sha256((run / name).read_bytes()).hexdigest()
            for name in ("collect.json", "placements.json", f"raw/{group['job_id']}/acquisition-index.json")
        },
        "observations": len(values),
        "placements": int(np.unique(indices[:, 0]).size),
        "published_windows": sum(all(window) for window in windows),
        "one_parameter_asymptotic_cutoffs": {"boundary": mixture, "interior": interior},
        "models": models,
        "comparisons": statistics,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", nargs="?", type=Path, default=crossed.RUN)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    args = parser.parse_args()
    text = json.dumps(report(args.run), indent=2, sort_keys=True, allow_nan=False) + "\n"
    if args.check:
        if args.check.read_text(encoding="utf-8") != text:
            raise SystemExit("Kingston sensitivity replay differs")
    else:
        args.out.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
