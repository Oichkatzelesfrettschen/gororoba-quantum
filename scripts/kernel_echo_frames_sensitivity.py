"""Test placement covariance assumptions on the retained Kingston echo observations."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import kernel_echo_frames_crossed as crossed
import numpy as np

from parallel import ordered_map
from replay_values import require_replay

ROOT = Path(__file__).resolve().parents[1]
PREDECESSOR = "docs/evidence/retained-contrast-controls/kingston-crossed.json"
FIT_TOLERANCE = 5e-5
OPTIMIZER_SPREAD_LIMIT = 1e-4
SPREAD_KEY = "largest_component_spread_across_starts"
PREDECESSOR_SHA256 = "8d1f4b657526d57c6247798a28e1f8d21d3edb4c07e4b0e7f968c37bdca0252a"


def fit_item(item: tuple[np.ndarray, np.ndarray, np.ndarray, bool, bool]) -> dict[str, Any]:
    indices, values, known, shared, slope = item
    return crossed.fit(indices, values, known, correlated_placement=shared, placement_echo=slope, diagnostics=True)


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
    predecessor = (ROOT / PREDECESSOR).read_bytes()
    if hashlib.sha256(predecessor).hexdigest() != PREDECESSOR_SHA256:
        raise ValueError("the crossed Kingston predecessor digest differs")
    prior_fit = json.loads(predecessor)["fit"]
    for key in ("variance", "fixed_effects", "conditional_intervals"):
        require_replay(models["restricted"][key], prior_fit[key], float_tolerance=FIT_TOLERANCE, path=f"fit.{key}")
    objective = "negative_restricted_log_likelihood"
    baseline = models["restricted"][objective]
    statistics = {}
    for reduced in ("shared", "slope"):
        if models["both"][objective] > models[reduced][objective] + 1e-6:
            raise ValueError(f"joint model fit is worse than its {reduced} submodel")
    for name, model in models.items():
        delta = 2 * (baseline - model[objective])
        if delta < -1e-6:
            raise ValueError(f"nested covariance fit {name} has a worse objective than its restriction")
        statistics[name] = {
            "twice_restricted_likelihood_gain": round(max(0.0, delta), 8),
            "fixed_placement_variance_exceeds_random": model["variance"]["placement_fixed"]
            > model["variance"]["placement_random"],
        }
    windows = {(item["start"], item["stop"]) for item in group["executed"].values()}
    return {
        "schema": "kingston-placement-sensitivity-v2",
        "predecessor_sha256": PREDECESSOR_SHA256,
        "source_sha256": {
            name: hashlib.sha256((run / name).read_bytes()).hexdigest()
            for name in ("collect.json", "placements.json", f"raw/{group['job_id']}/acquisition-index.json")
        },
        "observations": len(values),
        "placements": int(np.unique(indices[:, 0]).size),
        "published_windows": sum(all(window) for window in windows),
        "models": models,
        "comparisons": statistics,
    }


def replay_values(record: dict[str, Any]) -> dict[str, Any]:
    models = {}
    for name, model in record["models"].items():
        spread = model[SPREAD_KEY]
        if type(spread) is not float or not 0 <= spread <= OPTIMIZER_SPREAD_LIMIT:
            raise ValueError(f"optimizer spread exceeds its replay bound in {name}")
        models[name] = {key: value for key, value in model.items() if key != SPREAD_KEY}
    return record | {"models": models}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", nargs="?", type=Path, default=crossed.RUN)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    args = parser.parse_args()
    text = json.dumps(report(args.run), indent=2, sort_keys=True, allow_nan=False) + "\n"
    if args.check:
        require_replay(
            replay_values(json.loads(text)),
            replay_values(json.loads(args.check.read_bytes())),
            float_tolerance=FIT_TOLERANCE,
        )
    else:
        args.out.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
