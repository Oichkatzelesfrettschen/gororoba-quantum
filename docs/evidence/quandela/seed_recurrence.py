"""Recurrence of each seeded mesh's share error over the retained BDSC jobs on qpu:belenos.

Exploratory: written on 2026-12-22 after the jobs were read. The first diagnostic job (2026-10-22T16:00Z) holds 16
settings with an ideal share of 1/2 on modes 0 and 12, four prepared states under four compilation seeds. For each
later job that returns the same 16 computed circuits, the record gives the regression slope through the origin and the
correlation of the 16 shares, centered over all settings (which removes the efficiency ratio of the two detectors) and
centered within each prepared state (which removes a state effect and leaves the seed and the preparation direction).

Usage: python3 docs/evidence/quandela/seed_recurrence.py (--out PATH | --check)
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
RUNS = ROOT / "results/quandela/runs"
RECORD = Path(__file__).with_name("seed_recurrence.json")
FIRST = "2026-10-22T160023Z-qpu_belenos-bdsc_diagnostic-b1-j1"
MODES = (0, 12)
Cells = dict[str, tuple[str, float, int]]


def cells(run: Path) -> Cells:
    """Per returned circuit: the prepared state, the share of mode 0 on MODES and the one-click count there."""
    settings = json.loads((run / "cases.json").read_text(encoding="utf-8"))["settings"]
    entries = json.loads((run / "results.json").read_text(encoding="utf-8")).get("iterations") or []
    found: Cells = {}
    for setting, entry in zip(settings, entries, strict=False):
        circuit = (entry.get("result_fields") or {}).get("computed_circuit")
        if "counts" not in entry or not circuit or setting["ideal_selected_E0"] != 0.5:
            continue
        hits = [0, 0]
        for outcome, count in entry["counts"].items():
            clicks = [int(v) for v in outcome.split(",")]
            for k, mode in enumerate(MODES):
                hits[k] += count if sum(clicks) == 1 and clicks[mode] == 1 else 0
        digest = hashlib.sha256(json.dumps(circuit).encode()).hexdigest()
        found[digest] = (setting["name"].rsplit("-", 1)[1], hits[0] / sum(hits), sum(hits))
    return found


def centered(shares: np.ndarray, groups: list[str]) -> np.ndarray:
    out = shares.copy()
    for group in set(groups):
        rows = [i for i, g in enumerate(groups) if g == group]
        out[rows] -= out[rows].mean()
    return out


def fit(old: np.ndarray, new: np.ndarray) -> dict[str, float]:
    return {
        "slope": round(float(old @ new / (old @ old)), 3),
        "correlation": round(float(old @ new / np.sqrt((old @ old) * (new @ new))), 3),
    }


def record() -> dict[str, Any]:
    first = cells(RUNS / FIRST)
    keys = sorted(first)
    states = [first[k][0] for k in keys]
    old = np.array([first[k][1] for k in keys])
    later: dict[str, Any] = {}
    for run in sorted(RUNS.glob("2026-10-2*-qpu_belenos-bdsc_*")):
        if run.name <= FIRST or not (run / "results.json").exists():
            continue
        now = cells(run)
        if not set(keys) <= set(now):
            continue
        new = np.array([now[k][1] for k in keys])
        perfs = json.loads((run / "submission.json").read_text(encoding="utf-8"))["perfs_at_plan"]
        later[run.name] = {
            "hom_percent": perfs["HOM (%)"],
            "transmittance_percent": perfs["Transmittance (%)"],
            "over_all_settings": fit(centered(old, ["all"] * len(keys)), centered(new, ["all"] * len(keys))),
            "within_state": fit(centered(old, states), centered(new, states)),
        }
    groups: dict[str, int] = defaultdict(int)
    for state in states:
        groups[state] += 1
    return {
        "schema": "belenos-seed-recurrence-v1",
        "first": FIRST,
        "meshes": len(keys),
        "meshes_per_state": dict(sorted(groups.items())),
        "share_sd_within_state": round(float(centered(old, states).std()), 4),
        "largest_binomial_error": round(0.5 / float(np.sqrt(min(first[k][2] for k in keys))), 4),
        "later": later,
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
        raise SystemExit("seed_recurrence: the record differs from the recomputation")


if __name__ == "__main__":
    main()
