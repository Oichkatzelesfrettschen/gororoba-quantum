#!/usr/bin/env python3
"""Three refits of the billing model on the 28 active-reset Garnet jobs retained by 2026-12-29, scored on the last four.

usage: later_jobs.py OUT.json

The forms: the terms of v3 with the compiled schedule at coefficient 1 (schedule_fixed), the same terms with a free
coefficient on the schedule (schedule_free), and the shots times the summed circuit durations in place of the schedule
(durations). The record holds for each its coefficients, the largest leave-one-out residual of the first 24 jobs with
the job that sets it, and the errors on the last four; and for each job the execution less its schedule per
circuit-shot.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(Path(__file__).resolve().parent), str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
from billing_v4 import jobs, leave_one_out_residual, rounded  # noqa: E402

LAST_RUN = "2026-12-29T064203Z-garnet-idle-neighbor-level2-garnet-neighbor-b"
HELD_OUT = 4
BASE = ("fixed", "circuit_shots", "mid_records")
FORMS = {
    "schedule_fixed": BASE,
    "schedule_free": (*BASE, "schedule"),
    "durations": (*BASE, "per_shot_duration_sum"),
}


def system(rows: list[dict[str, Any]], form: str) -> tuple[np.ndarray, np.ndarray]:
    design = np.array([[1.0 if term == "fixed" else float(r[term]) for term in FORMS[form]] for r in rows])
    offset = [r["schedule"] if form == "schedule_fixed" else 0.0 for r in rows]
    return design, np.array([r["execution"] - o for r, o in zip(rows, offset, strict=True)])


def refit(train: list[dict[str, Any]], held: list[dict[str, Any]], form: str) -> dict[str, Any]:
    design, target = system(train, form)
    # Columns of unit size keep the least-squares cutoff from dropping a term.
    scale = np.abs(design).max(axis=0)
    coefficients = np.linalg.lstsq(design / scale, target, rcond=None)[0] / scale
    # In series: the three refits with their 72 left-out fits take 4 ms together (Ryzen 5 5600X3D).
    left_out = [abs(leave_one_out_residual((design / scale, target, i))) for i in range(len(train))]
    held_design, held_target = system(held, form)
    errors = held_target - held_design @ coefficients
    return {
        "coefficients": dict(zip(FORMS[form], coefficients.tolist(), strict=True)),
        "largest_leave_one_out": max(left_out),
        "largest_leave_one_out_job": train[int(np.argmax(left_out))]["job_id"],
        "held_out_errors": {r["job_id"]: float(e) for r, e in zip(held, errors, strict=True)},
        "largest_held_out": float(np.abs(errors).max()),
    }


def main(out: Path) -> None:
    rows = sorted((r for r in jobs(LAST_RUN) if r["qc"] == "garnet" and r["active_reset"]), key=lambda r: r["run"])
    if len(rows) != 28:
        raise SystemExit(f"{len(rows)} active-reset Garnet jobs, not 28")
    record = {
        "forms": {form: refit(rows[:-HELD_OUT], rows[-HELD_OUT:], form) for form in FORMS},
        "jobs": [
            {
                "run": r["run"],
                "job_id": r["job_id"],
                "circuit_shots": r["circuit_shots"],
                "mid_records": r["mid_records"],
                "excess_per_circuit_shot": (r["execution"] - r["schedule"]) / r["circuit_shots"],
            }
            for r in rows
        ],
    }
    out.write_text(json.dumps(rounded(record), indent=1, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(Path(sys.argv[1]))
