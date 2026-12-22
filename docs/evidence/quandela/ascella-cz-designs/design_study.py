"""What the two stored tomographies of the Ascella CZ gate decide, and what a further job could add.

Exploratory: written on 2026-12-22 after both were read. The 144 settings ran on 2026-10-31 (HOM 87.56 %) and on
2026-11-09 (HOM 88.42 %) under different compilation seeds, so each setting has two meshes, nine days and 0.86 HOM
points apart.

  meshes: seeds and returned circuits that the two tomographies share; the chi-square homogeneity of each setting's
    four eligible outcomes; the spread of an outcome fraction for one mesh, by ideal value, with the counting variance
    removed.
  hom: the HOM of every retained qpu:ascella submission, and the largest change between submissions within a day.
  seconds: the measured time of one iteration.
  designs: for each design the iterations, the seconds, the standard error of one truth-table score and the power of the
    mesh test, from the spread of settings with one ideal outcome and the forecast of eligible events.

Usage: python3 docs/evidence/quandela/ascella-cz-designs/design_study.py (--out PATH | --check)
"""

from __future__ import annotations

import argparse
import datetime
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import chi2

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import ascella_cz_tomography_case as tomo  # noqa: E402

RECORD = Path(__file__).with_name("result.json")
RUNS = ROOT / "results/quandela/runs"
PAIRS = {
    "2026-10-31": ("ascella_cz_tomography-job-0", "results/quandela/ascella-cz-tomography-analysis.json"),
    "2026-11-09": (
        "ascella_cz_tomography_reference-job-0",
        "results/quandela/ascella-cz-tomography-reference-analysis.json",
    ),
}
FORECAST = ROOT / "results/quandela/cases/ascella_cz_ensemble/forecast.json"
CLASSES = (0.0, 0.25, 0.5, 1.0)
MONTH_SECONDS = 600
TESTS, LEVEL = 8, 0.01
# name: (jobs, seeds for each of the eight settings, anchor iterations, replays of stored reference settings)
DESIGNS = {
    "two jobs, present design": (2, 10, 40, 0),
    "one job, stored reference seeds inside": (1, 5, 12, 8),
    "present design after a new reference": (4, 10, 40, 144),
}


def load(tag: str) -> tuple[dict[str, dict[str, Any]], list[Path]]:
    found: dict[str, dict[str, Any]] = {}
    runs = sorted(RUNS.glob(f"*-qpu_ascella-{tag}*"))
    for run in runs:
        settings = json.loads((run / "cases.json").read_text(encoding="utf-8"))["settings"]
        entries = json.loads((run / "results.json").read_text(encoding="utf-8"))["iterations"]
        for setting, entry in zip(settings, entries, strict=True):
            eligible = np.zeros(4)
            for outcome, count in entry["counts"].items():
                clicks = tuple(i for i, n in enumerate(outcome.split(",")) if n != "0")
                for control, c in enumerate((tomo.C0, tomo.C1)):
                    for target, t in enumerate((tomo.T0, tomo.T1)):
                        eligible[2 * control + target] += count if clicks == tuple(sorted((c, t))) else 0
            found[setting["name"]] = {
                "eligible": eligible,
                "seed": setting["compilation_seed"],
                "mesh": entry["result_fields"]["computed_circuit"],
            }
    return found, runs


def spread(old: dict[str, Any], new: dict[str, Any], ideal: dict[str, list[float]]) -> list[dict[str, Any]]:
    """Per ideal outcome probability: the mean change and the spread of one mesh, from pairs of independent meshes."""
    rows = []
    for value in CLASSES:
        change, counting = [], []
        for name, target in ideal.items():
            a, b = old[name]["eligible"], new[name]["eligible"]
            for k in range(4):
                if abs(target[k] - value) < 1e-6:
                    p, q = a[k] / a.sum(), b[k] / b.sum()
                    change.append(p - q)
                    counting.append(p * (1 - p) / a.sum() + q * (1 - q) / b.sum())
        excess = max(0.0, float(np.var(change, ddof=1) - np.mean(counting))) / 2
        rows.append(
            {
                "ideal": f"{value:.2f}",
                "outcomes": len(change),
                "mean_change": f"{float(np.mean(change)):+.4f}",
                "one_mesh_sd": f"{math.sqrt(excess):.4f}",
            }
        )
    return rows


def homogeneity(old: dict[str, Any], new: dict[str, Any]) -> dict[str, Any]:
    statistic, freedom = 0.0, 0
    for name in old:
        table = np.array([old[name]["eligible"], new[name]["eligible"]])
        table = table[:, table.sum(0) > 0]
        expected = table.sum(1, keepdims=True) * table.sum(0) / table.sum()
        statistic += float(((table - expected) ** 2 / expected).sum())
        freedom += table.shape[1] - 1
    return {"chi_square": f"{statistic:.0f}", "degrees_of_freedom": freedom}


def hom_history() -> dict[str, Any]:
    reads = []
    for path in sorted(RUNS.glob("*-qpu_ascella-*/submission.json")):
        receipt = json.loads(path.read_text(encoding="utf-8"))
        value = (receipt.get("perfs_at_plan") or {}).get("HOM (%)")
        if value is not None:
            reads.append((datetime.datetime.strptime(path.parent.name[:18], "%Y-%m-%dT%H%M%SZ"), float(value)))
    day = datetime.timedelta(days=1)
    moves = [abs(b - a) for i, (s, a) in enumerate(reads) for t, b in reads[i + 1 :] if t - s <= day]
    values = [v for _, v in reads]
    return {
        "submissions": len(values),
        "least": f"{min(values):.2f}",
        "most": f"{max(values):.2f}",
        "above_90": sum(v > 90 for v in values),
        "largest_change_within_a_day": f"{max(moves):.2f}",
    }


def designs(sigma: float, iteration: float) -> list[dict[str, Any]]:
    eligible = [
        v["eligible_events_per_iteration"]
        for v in json.loads(FORECAST.read_text(encoding="utf-8"))["expected_by_setting"].values()
    ]
    rows = []
    for name, (jobs, seeds, anchors, replays) in DESIGNS.items():
        iterations = 8 * seeds + anchors + replays
        p = 0.87
        error = math.sqrt(sum(sigma**2 + p * (1 - p) / n for n in eligible) / len(eligible) / (4 * seeds))
        missed = 1.0
        for n in eligible:
            scale = 1 + sigma**2 * n / (p * (1 - p))
            missed *= float(chi2.cdf(chi2.isf(LEVEL / TESTS, seeds - 1) / scale, seeds - 1))
        seconds = iterations * iteration
        rows.append(
            {
                "design": name,
                "jobs": jobs,
                "iterations": iterations,
                "seconds": round(seconds),
                "fits_one_month": seconds <= MONTH_SECONDS,
                "score_standard_error": f"{error:.4f}",
                "power_of_a_mesh_effect_on_any_setting": f"{1 - missed:.2f}",
            }
        )
    return rows


def record() -> dict[str, Any]:
    (old, old_runs), (new, new_runs) = (load(tag) for tag, _ in PAIRS.values())
    ideal = {row["name"]: tomo.ideal_outcomes(row) for row in tomo.schedule()}
    if set(old) != set(new) or set(old) != set(ideal):
        raise SystemExit("design_study: the tomographies hold different settings")
    durations = {
        str(run.name)[:10]: json.loads((run / "results.json").read_text(encoding="utf-8"))["status"]["duration"]
        for run in (*old_runs, *new_runs)
    }
    by_class = spread(old, new, ideal)
    slowest = max(durations.values()) / 72
    fidelity = {}
    for day, (_, path) in PAIRS.items():
        process = json.loads((ROOT / path).read_text(encoding="utf-8"))["process"]
        low, high = process["process_fidelity_interval"]
        fidelity[day] = {"score": f"{process['process_fidelity']:.3f}", "interval": [f"{low:.3f}", f"{high:.3f}"]}
    return {
        "schema": "ascella-cz-design-study-v1",
        "settings": len(ideal),
        "same_seed": sum(old[k]["seed"] == new[k]["seed"] for k in ideal),
        "same_mesh": sum(old[k]["mesh"] == new[k]["mesh"] for k in ideal),
        "process_fidelity": fidelity,
        "homogeneity_of_the_two_meshes": homogeneity(old, new),
        "spread_by_ideal_probability": by_class,
        "hom": hom_history(),
        "seconds_of_72_iterations": durations,
        "designs": designs(float(by_class[-1]["one_mesh_sd"]), slowest),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    text = json.dumps(record(), indent=1) + "\n"
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    elif text != RECORD.read_text(encoding="utf-8"):
        raise SystemExit("design_study: the record differs from the recomputation")


if __name__ == "__main__":
    main()
