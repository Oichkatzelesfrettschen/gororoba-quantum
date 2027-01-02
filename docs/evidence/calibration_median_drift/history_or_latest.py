"""Whether the history or the latest value of a qubit predicts its next calibration; PREDICTION-history-or-latest.md.

The snapshots are those that later-snapshots.json names. The control replaces the log values of each qubit by their
running sums about the mean, a walk, on which the latest value must win.

Usage: "$PYTHON" docs/evidence/calibration_median_drift/history_or_latest.py [--write | --check]
"""

from __future__ import annotations

import argparse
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
Series = dict[int, list[tuple[int, float]]]  # qubit -> (snapshot, log value), a repeated value counted once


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


def compare(series: Series, admitted: list[set[int]]) -> dict[str, Any]:
    """Median errors of the two predictors by snapshot, and pooled."""
    errors: dict[int, list[tuple[float, float]]] = defaultdict(list)
    for qubit, rows in series.items():
        for at in range(LEAST, len(rows)):
            n, value = rows[at]
            if qubit in admitted[n]:
                earlier = [v for _, v in rows[:at]]
                errors[n].append((abs(value - earlier[-1]), abs(value - float(np.median(earlier)))))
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
