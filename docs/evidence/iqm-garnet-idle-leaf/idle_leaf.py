"""Whether the center of a star and a leaf that no gate touches read wrong together after gates with another leaf.

Usage: "$PYTHON" docs/evidence/iqm-garnet-idle-leaf/idle_leaf.py [--out FILE | --check FILE]
"""

from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_loss_setting_case as case  # noqa: E402

import iqm_records  # noqa: E402

RUN = ROOT / "results/iqm/runs/2026-12-28T045422Z-garnet-loss-by-setting-garnet-settings"
# Cells whose waiting leaves stand in 1 through the gates and get no pulse between them.
GATED = ("bare-1-1", "bare-1-2", "bare-1-4", "bare-1-8", "bare-1-16", "pulsed-1-1")
WITHOUT = ("zero-1-0", "rest-1-4", "rest-1-16")


def analyze() -> dict[str, Any]:
    run = iqm_records.read_run(RUN)
    stars = json.loads((RUN / "prediction.json").read_text(encoding="utf-8"))["stars"]
    found: dict[tuple[int, int, str, int], list[float]] = collections.defaultdict(list)
    for row, measured in zip(run.row["circuits"], run.completed_measurements(), strict=True):
        pulses, couplers, gates, last, where, _ = Path(row["file"]).stem.split("-")
        cell, end = f"{pulses}-{couplers}-{gates}", int(last[1])
        if where in ("first", "second") or cell not in GATED + WITHOUT:
            continue
        shots = np.asarray(measured["m"])
        for n in range(len(stars)):
            wrong = shots[:, 4 * n : 4 * n + 4].astype(float)
            wrong[:, case.CENTER] = wrong[:, case.CENTER] != end
            away = wrong - wrong.mean(0)
            for leaf in (1, 3):  # the gates of one coupler use the leaf at position 0
                found[n, leaf, cell, end].append(float((away[:, case.CENTER] * away[:, leaf]).mean()))
    out: dict[str, Any] = {"schema": "iqm-idle-leaf-v1", "run": RUN.name, "order": ["end 0", "end 1"], "leaves": {}}
    for n, patch in enumerate(stars):
        for leaf in (1, 3):
            rows = {
                cell: [round(float(np.mean(found[n, leaf, cell, end])), 5) for end in (0, 1)]
                for cell in GATED + WITHOUT
            }
            gaps = np.array([rows[cell][0] - rows[cell][1] for cell in GATED])
            others = np.array([rows[cell][0] - rows[cell][1] for cell in WITHOUT])
            out["leaves"][f"{patch[case.CENTER]} with {patch[leaf]}"] = {
                "covariance": rows,
                "mean_gap_after_gates": round(float(gaps.mean()), 5),
                "error_from_the_spread_of_the_cells": round(float(gaps.std(ddof=1) / np.sqrt(len(gaps))), 5),
                "cells_with_a_positive_gap": f"{int((gaps > 0).sum())} of {len(gaps)}",
                "mean_gap_without_gates": round(float(others.mean()), 5),
            }
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--out", type=Path)
    choice.add_argument("--check", type=Path)
    args = parser.parse_args()
    text = json.dumps(analyze(), indent=1) + "\n"
    if args.check:
        if args.check.read_text(encoding="utf-8") != text:
            print(f"{args.check.name}: differs", file=sys.stderr)
            return 1
        print(f"{args.check.name}: recomputed")
    elif args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
