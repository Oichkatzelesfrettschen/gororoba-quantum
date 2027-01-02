"""Whether the history or the latest value of a qubit predicts its next calibration; PREDICTION-history-or-latest.md.

The snapshots are those that later-snapshots.json names. The control replaces the log values of each qubit by their
running sums about the mean, a walk, on which the latest value must win.

The loops over qubits run serially: the longest takes 19 ms on the 58 snapshots (2027-01-02, build host), and a pool
needs longer to start.

Usage: "$PYTHON" docs/evidence/calibration_median_drift/history_or_latest.py [--write | --check]
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import calibration_median_drift as drift  # noqa: E402

RESULT = HERE / "history-or-latest.json"
LEAST = 4  # earlier values before a snapshot is predicted
SPANS = {"under 1 day": 1.0, "1 to 7 days": 7.0, "7 to 45 days": 45.0, "over 45 days": float("inf")}
WINDOWS = (1, 4, 8)
CUTS = ((7, 45), (7, 30), (3, 45))  # days; all that were tried
Series = dict[int, list[tuple[int, float]]]  # qubit -> (snapshot, log value), a repeated value counted once


def middle(values: list[float]) -> float:
    """The median of a short list, at a tenth of the time of numpy.median and with the same bits."""
    ordered, half = sorted(values), len(values) // 2
    return ordered[half] if len(values) % 2 else (ordered[half - 1] + ordered[half]) / 2


def series_of(snapshots: list[dict[str, Any]], key: str) -> Series:
    out: Series = defaultdict(list)
    for n, snapshot in enumerate(snapshots):
        for qubit, entry in enumerate(snapshot["qubits"]):
            value = entry[key]
            if value and (not out[qubit] or out[qubit][-1][1] != float(np.log(value))):
                out[qubit].append((n, float(np.log(value))))
    return out


def walk(series: Series) -> Series:
    """Running sums of the log values about their mean."""
    out: Series = {}
    for qubit, rows in series.items():
        values = np.array([v for _, v in rows])
        out[qubit] = [(n, float(v)) for (n, _), v in zip(rows, np.cumsum(values - values.mean()), strict=True)]
    return out


def walk_from_the_start(series: Series) -> Series:
    """The same sums about the mean of the first values alone, so that no later value enters."""
    out: Series = {}
    for qubit, rows in series.items():
        values = np.array([v for _, v in rows])
        sums = np.cumsum(values - values[:LEAST].mean())
        out[qubit] = [(n, float(v)) for (n, _), v in zip(rows, sums, strict=True)]
    return out


def by_days(series: Series, admitted: list[set[int]], days: list[float]) -> dict[str, list[float]]:
    """Median size of the change of a log value between any two snapshots, by the days between them."""
    found: dict[str, list[float]] = defaultdict(list)
    for qubit, rows in series.items():
        for (m, old), (n, new) in itertools.combinations(rows, 2):
            if qubit in admitted[m] and qubit in admitted[n]:
                found[next(name for name, end in SPANS.items() if days[n] - days[m] < end)].append(abs(new - old))
    return {name: [len(found[name]), round(float(np.median(found[name])), 4)] for name in SPANS if found[name]}


def qubits_that_drift(
    series: Series, admitted: list[set[int]], days: list[float], within: float, past: float
) -> dict[str, int]:
    """Qubits whose mean squared change is larger past the one span than within the other; a fixed level gives half."""
    counts = {"larger past": 0, "qubits": 0}
    for qubit, rows in series.items():
        near, far = [], []
        for (m, old), (n, new) in itertools.combinations(rows, 2):
            if qubit in admitted[m] and qubit in admitted[n]:
                if days[n] - days[m] < within:
                    near.append((new - old) ** 2)
                elif days[n] - days[m] >= past:
                    far.append((new - old) ** 2)
        if min(len(near), len(far)) >= 3:
            counts["qubits"] += 1
            counts["larger past"] += float(np.mean(far)) > float(np.mean(near))
    return counts


def by_window(series: Series, admitted: list[set[int]]) -> dict[str, float]:
    """Median error of the median of the last values, by how many of them enter, where each window is full."""
    errors: dict[str, list[float]] = defaultdict(list)
    for qubit, rows in series.items():
        for at in range(max(WINDOWS), len(rows)):
            if qubit in admitted[rows[at][0]]:
                earlier = [v for _, v in rows[:at]]
                for size in WINDOWS:
                    errors[f"last {size}"].append(abs(rows[at][1] - middle(earlier[-size:])))
                errors["all"].append(abs(rows[at][1] - middle(earlier)))
    return {name: round(float(np.median(rows)), 4) for name, rows in errors.items()}


def compare(series: Series, admitted: list[set[int]]) -> dict[str, Any]:
    """Median errors of the two predictors by snapshot, and pooled."""
    errors: dict[int, list[tuple[float, float]]] = defaultdict(list)
    for qubit, rows in series.items():
        for at in range(LEAST, len(rows)):
            n, value = rows[at]
            if qubit in admitted[n]:
                earlier = [v for _, v in rows[:at]]
                errors[n].append((abs(value - earlier[-1]), abs(value - middle(earlier))))
    table = {n: np.median(np.array(rows), axis=0) for n, rows in sorted(errors.items())}
    pooled = np.median(np.array([row for rows in errors.values() for row in rows]), axis=0)
    return {
        "snapshots": len(table),
        "history_better": sum(bool(h < latest) for latest, h in table.values()),
        "predictions": sum(len(rows) for rows in errors.values()),
        "latest": round(float(pooled[0]), 4),
        "history": round(float(pooled[1]), 4),
        "ratio": round(float(pooled[1] / pooled[0]), 3),
    }


def record() -> dict[str, Any]:
    later = json.loads((HERE / "later-snapshots.json").read_text(encoding="utf-8"))
    thresholds = json.loads((HERE / "result.json").read_text(encoding="utf-8"))["policy_thresholds"]
    of: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for name, digest in later["snapshots"].items():
        drift.require(drift.sha256(ROOT / name) == digest, f"{name}: sha256 differs")
        data = json.loads((ROOT / name).read_text(encoding="utf-8"))
        of[data["backend"]].append(data)
    out: dict[str, Any] = {"schema": "calibration-history-or-latest-v1", "least_earlier_values": LEAST, "backends": {}}
    for backend in ("ibm_kingston", "ibm_fez"):
        snapshots = sorted(of[backend], key=lambda s: datetime.fromisoformat(s["calibration"]))
        admitted = [drift.policy_admits(s, thresholds)[0] for s in snapshots]
        out["backends"][backend] = {
            key: {
                "values": compare(series_of(snapshots, key), admitted),
                "control, a walk": compare(walk(series_of(snapshots, key)), admitted),
            }
            for key in ("t1", "t2")
        }
    kingston = sorted(of["ibm_kingston"], key=lambda s: datetime.fromisoformat(s["calibration"]))
    admitted = [drift.policy_admits(s, thresholds)[0] for s in kingston]
    days = [datetime.fromisoformat(s["calibration"]).timestamp() / 86400 for s in kingston]
    out["after_the_verdicts"] = {
        key: {
            "change_by_days_between": by_days(series_of(kingston, key), admitted, days),
            "qubits_that_drift": {
                f"past {past} days against within {within}": qubits_that_drift(
                    series_of(kingston, key), admitted, days, within, past
                )
                for within, past in CUTS
            },
            "every_qubit_scored": compare(series_of(kingston, key), [set(range(len(s["qubits"]))) for s in kingston]),
            "error_by_window": by_window(series_of(kingston, key), admitted),
            "control, a walk from the first values": compare(walk_from_the_start(series_of(kingston, key)), admitted),
        }
        for key in ("t1", "t2")
    }
    t1, t2 = (out["backends"]["ibm_kingston"][key] for key in ("t1", "t2"))
    out["verdicts"] = {
        "H1": t1["values"]["history_better"] >= 0.8 * t1["values"]["snapshots"],
        "H2": 0.65 <= t1["values"]["ratio"] <= 0.90,
        "H3": t2["values"]["ratio"] < 1,
        "control above 1": t1["control, a walk"]["ratio"] > 1 and t2["control, a walk"]["ratio"] > 1,
    }
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument("--write", action="store_true")
    choice.add_argument("--check", action="store_true")
    args = parser.parse_args()
    text = drift.encode(record())
    if args.write:
        RESULT.write_text(text, encoding="utf-8")
    elif text != RESULT.read_text(encoding="utf-8"):
        print(f"{RESULT.name}: differs from the snapshots", file=sys.stderr)
        return 1
    else:
        print(f"{RESULT.name}: recomputed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
