"""What the two stored tomographies of the Ascella CZ gate decide, and what a further job could add.

Exploratory: written on 2026-12-22 after both were read. The 144 settings ran on 2026-10-31 (HOM 87.56 %) and on
2026-11-09 (HOM 88.42 %) under different compilation seeds, so each setting has two meshes, nine days and 0.86 HOM
points apart.

  meshes: the seeds and returned circuits that the two tomographies share, and the chi-square homogeneity of each
    setting's four eligible outcomes, before and after one common change of the control and target rails is fitted.
  spread: of the correct fraction for one mesh, over the settings with one ideal outcome, counting variance removed.
  hom: the HOM of every retained qpu:ascella submission, and the largest change between submissions within a day.
  designs: iterations, seconds and the standard error of one truth-table score, from the spread of the four stored
    settings that the truth tables use and the forecast of eligible events.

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
from scipy.optimize import minimize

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
MONTH_SECONDS = 600
# The four settings of the truth tables that the tomographies hold; their inputs carry no |->.
SHARED = ("in-0+-ZX", "in-1+-ZX", "in-+0-XZ", "in-+1-XZ")
# name: (jobs, seeds for each of the eight settings, further iterations at 4,000 samples, new reference tomography)
DESIGNS = {
    "one job, stored reference inside": (1, 6, 12, False),
    "two jobs, present design": (2, 10, 40, False),
    "a new reference, then the present design": (4, 10, 40, True),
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


def one_mesh_spread(old: dict[str, Any], new: dict[str, Any], correct: dict[str, int]) -> dict[str, str]:
    """The mean change of the correct fraction and its spread for one mesh, from pairs of independent meshes."""
    change, counting = [], []
    for name, k in correct.items():
        a, b = old[name]["eligible"], new[name]["eligible"]
        p, q = a[k] / a.sum(), b[k] / b.sum()
        change.append(p - q)
        counting.append(p * (1 - p) / a.sum() + q * (1 - q) / b.sum())
    excess = max(0.0, float(np.var(change, ddof=1) - np.mean(counting))) / 2
    return {
        "settings": str(len(change)),
        "mean_change": f"{float(np.mean(change)):+.4f}",
        "one_mesh_sd": f"{math.sqrt(excess):.4f}",
    }


def homogeneity(old: dict[str, Any], new: dict[str, Any]) -> dict[str, Any]:
    """Pearson chi-square of the two tables of every setting, for equal outcome laws and for laws that differ by one
    common factor on the control rail and one on the target rail.

    The 144 settings are solved together as arrays; the whole fit takes about 60 ms in series (build host, one
    thread, 2026-12-22), below the 100 ms at which a loop goes to the worker pool."""
    first, second = (np.array([side[k]["eligible"] for k in old]) for side in (old, new))
    pooled = first + second
    used = pooled > 0
    control, target = np.array([0, 0, 1, 1]), np.array([0, 1, 0, 1])

    def statistic(tilt: np.ndarray) -> float:
        shift = tilt[0] * control + tilt[1] * target
        low, high = np.full((len(pooled), 1), -30.0), np.full((len(pooled), 1), 30.0)
        for _ in range(36):
            level = (low + high) / 2
            above = (pooled / (1 + np.exp(-(level + shift)))).sum(1, keepdims=True) > second.sum(1, keepdims=True)
            low, high = np.where(above, low, level), np.where(above, level, high)
        share = 1 / (1 + np.exp(-((low + high) / 2 + shift)))
        total = 0.0
        for seen, expected in ((first, pooled * (1 - share)), (second, pooled * share)):
            total += float(((seen - expected)[used] ** 2 / expected[used]).sum())
        return total

    freedom = int((used.sum(1) - 1).sum())
    best = minimize(statistic, np.zeros(2), method="Nelder-Mead", options={"xatol": 1e-4, "fatol": 1e-2})
    return {
        "equal_laws": {"chi_square": f"{statistic(np.zeros(2)):.0f}", "degrees_of_freedom": freedom},
        "common_rail_change_fitted": {"chi_square": f"{best.fun:.0f}", "degrees_of_freedom": freedom - 2},
    }


def hom_history() -> dict[str, Any]:
    """The HOM at the plan of every retained qpu:ascella submission, one for each job id, in order of submission."""
    found: dict[str, tuple[datetime.datetime, float]] = {}
    for path in sorted((ROOT / "results/quandela").rglob("submission.json")):
        receipt = json.loads(path.read_text(encoding="utf-8"))
        value = (receipt.get("perfs_at_plan") or {}).get("HOM (%)")
        if receipt.get("platform") == "qpu:ascella" and value is not None:
            found[receipt["job_id"]] = (datetime.datetime.fromisoformat(receipt["submitted_utc"]), float(value))
    reads = sorted(found.values())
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


def designs(sigma: float, seconds_small: float, reference_seconds: float) -> list[dict[str, Any]]:
    forecast = json.loads(FORECAST.read_text(encoding="utf-8"))["expected_by_setting"]
    eligible = [v["eligible_events_per_iteration"] for v in forecast.values()]
    rows = []
    for name, (jobs, seeds, further, reference) in DESIGNS.items():
        iterations = 8 * seeds + further
        p = 0.87
        variance = math.fsum(sigma**2 + p * (1 - p) / n for n in eligible) / len(eligible)
        seconds = iterations * seconds_small + (reference_seconds if reference else 0.0)
        rows.append(
            {
                "design": name,
                "jobs": jobs,
                "iterations": iterations + (144 if reference else 0),
                "seconds": round(seconds),
                "fits_one_month": seconds <= MONTH_SECONDS,
                "score_standard_error": f"{math.sqrt(variance / (4 * seeds)):.4f}",
            }
        )
    return rows


def record() -> dict[str, Any]:
    (old, old_runs), (new, new_runs) = (load(tag) for tag, _ in PAIRS.values())
    ideal = {row["name"]: tomo.ideal_outcomes(row) for row in tomo.schedule()}
    if set(old) != set(new) or set(old) != set(ideal):
        raise SystemExit("design_study: the tomographies hold different settings")
    correct = {k: int(np.argmax(v)) for k, v in ideal.items() if max(v) > 0.999}
    shared = one_mesh_spread(old, new, {k: correct[k] for k in SHARED})
    runs: dict[str, Any] = {}
    for run in (*old_runs, *new_runs):
        results = json.loads((run / "results.json").read_text(encoding="utf-8"))
        runs[run.name[-6:] + " " + run.name[:10]] = {
            "seconds": results["status"]["duration"],
            "samples_a_setting": json.loads((run / "cases.json").read_text(encoding="utf-8"))["max_samples"] // 72,
        }
    fidelity = {}
    for day, (_, path) in PAIRS.items():
        process = json.loads((ROOT / path).read_text(encoding="utf-8"))["process"]
        low, high = process["process_fidelity_interval"]
        fidelity[day] = {"score": f"{process['process_fidelity']:.3f}", "interval": [f"{low:.3f}", f"{high:.3f}"]}
    small, large = (sum(v["seconds"] for k, v in runs.items() if k.endswith(day)) for day in PAIRS)
    return {
        "schema": "ascella-cz-design-study-v1",
        "settings": len(ideal),
        "same_seed": sum(old[k]["seed"] == new[k]["seed"] for k in ideal),
        "same_mesh": sum(old[k]["mesh"] == new[k]["mesh"] for k in ideal),
        "runs": runs,
        "process_fidelity": fidelity,
        "homogeneity": homogeneity(old, new),
        "spread_of_the_correct_fraction": {
            "all settings with one ideal outcome": one_mesh_spread(old, new, correct),
            "the four of the truth tables": shared,
        },
        "hom": hom_history(),
        "designs": designs(float(shared["one_mesh_sd"]), small / 144, float(large)),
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
