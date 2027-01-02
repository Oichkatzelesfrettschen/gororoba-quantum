"""Drift between consecutive calibration snapshots, scored against PREDICTION-later-snapshots.md.

The paired comparison and the policy thresholds are those of result.json. A pair counts when at least one of its two
snapshots is not in result.json, and for a quantity when that quantity changed on some common qubit or coupler. The
record medians are not extended: later records name their policy thresholds differently, so their populations differ.

Usage: "$PYTHON" docs/evidence/calibration_median_drift/later_snapshots.py [--write | --check]
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import calibration_median_drift as drift  # noqa: E402

RESULT = HERE / "later-snapshots.json"
QUANTITIES = ("t1", "t2", "assignment_error", "cz_error")


def score(rows: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    """Pairs that meet each claim, of the pairs that count, and the verdicts."""
    t1 = [row["t1"] for row in rows["t1"]]
    small = sum(abs(r["median"]) <= 0.10 for r in t1)
    typical = sum(0.10 <= r["median_abs"] <= 0.30 for r in t1)
    apart = {key: sum(r[key]["median_abs"] >= 2 * abs(r[key]["median"]) for r in rows[key]) for key in QUANTITIES}
    return {
        "D1": {"pairs": [small, len(t1)], "holds": small >= 0.9 * len(t1)},
        "D2": {"pairs": [typical, len(t1)], "holds": typical >= 0.8 * len(t1)},
        "D3": {
            "pairs": {key: [n, len(rows[key])] for key, n in apart.items()},
            "holds": all(n >= 0.8 * len(rows[key]) for key, n in apart.items()),
        },
    }


def changed_values(first: dict[str, Any], second: dict[str, Any], thresholds: dict[str, float]) -> dict[str, int]:
    """How many values of a quantity differ between two snapshots, over the qubits and couplers that both admit."""
    (qubits, edges), (others, other_edges) = (drift.policy_admits(s, thresholds) for s in (first, second))
    both = sorted(qubits & others)
    counts = {
        key: sum(
            a != b
            for a, b in zip(drift.qubit_values(first, key, both), drift.qubit_values(second, key, both), strict=True)
        )
        for key in QUANTITIES
        if key != "cz_error"
    }
    cz = [{tuple(r["qargs"]): r["error"] for r in s["instructions"]["cz"]} for s in (first, second)]
    return {**counts, "cz_error": sum(cz[0][edge] != cz[1][edge] for edge in edges & other_edges)}


def record(names: list[str] | None) -> dict[str, Any]:
    first = json.loads((HERE / "result.json").read_text(encoding="utf-8"))
    paths = [ROOT / n for n in names] if names else sorted(drift.ghost_calibrations.HISTORY.glob("*/*.json"))
    of: dict[str, dict[str, Any]] = defaultdict(dict)
    known = set()
    for path in paths:
        data = json.loads(path.read_text(encoding="utf-8"))
        of[data["backend"]][data["calibration"]] = data
        if path.relative_to(ROOT).as_posix() in first["snapshots"]:
            known.add((data["backend"], data["calibration"]))
    pairs = []
    for backend, snapshots in sorted(of.items()):
        for row in drift.paired_drift(backend, snapshots, first["policy_thresholds"]):
            if not {(backend, row["before"]), (backend, row["after"])} <= known:
                changed = changed_values(snapshots[row["before"]], snapshots[row["after"]], first["policy_thresholds"])
                pairs.append({"backend": backend, **row, "changed_values": changed})
    rows = {key: [row["relative_change"] for row in pairs if row["changed_values"][key] > 0] for key in QUANTITIES}
    ranges = {
        key: {
            name: [min(values), max(values)]
            for name, values in {
                "abs(signed median)": [abs(r[key]["median"]) for r in rows[key]],
                "median abs(rel)": [r[key]["median_abs"] for r in rows[key]],
                "p90 abs(rel)": [r[key]["p90_abs"] for r in rows[key]],
            }.items()
        }
        for key in QUANTITIES
    }
    return {
        "schema": "calibration-later-snapshots-v1",
        "snapshots": {path.relative_to(ROOT).as_posix(): drift.sha256(path) for path in paths},
        "scores": score(rows),
        "ranges": ranges,
        "pairs": pairs,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument("--write", action="store_true")
    choice.add_argument("--check", action="store_true")
    args = parser.parse_args()
    retained = RESULT.read_text(encoding="utf-8") if args.check else ""
    text = drift.encode(record(list(json.loads(retained)["snapshots"]) if args.check else None))
    if args.write:
        RESULT.write_text(text, encoding="utf-8")
    elif text != retained:
        print(f"{RESULT.name}: differs from the snapshots", file=sys.stderr)
        return 1
    else:
        print(f"{RESULT.name}: recomputed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
