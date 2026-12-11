"""Replay the dimension-32 stationary search and compare its two endpoint populations."""

from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path
from typing import Any

RECORD = Path(__file__).resolve().parents[1] / "docs/evidence/a5-quartic-maximum"


def check_endpoints(report: dict[str, Any]) -> None:
    """Check both populations against the stationary search's declared residuals."""
    for family in ("sphere", "mixed"):
        row = report[family]
        if row["count"] != 256 or row["basins_rounded_to_six_digits"] != {"88.0": 256}:
            raise ValueError(f"{family}: expected 256 endpoints in the rounded 88 basin")
        lower, upper = row["minimum"], row["maximum"]
        if not 88 - 1e-7 <= lower <= upper <= 88 + 1e-7:
            raise ValueError(f"{family}: endpoint range [{lower}, {upper}] exceeds the value tolerance")
        if not 0 <= row["gradient_max"] < 1e-5 or row["nonstationary_gradient_above_1e-5"] or row["above_threshold"]:
            raise ValueError(f"{family}: an endpoint exceeds the value or gradient tolerance")


def main() -> None:
    retained = json.loads((RECORD / "search.json").read_text(encoding="utf-8"))
    fresh = json.loads(
        subprocess.check_output([sys.executable, "-B", "-W", "error", str(RECORD / "quartic_maximum.py")], text=True)
    )
    check_endpoints(retained)
    check_endpoints(fresh)
    for key in ("unit_tangent_hessian", "exact_frame_tangent_dimension"):
        if fresh[key] != retained[key]:
            raise ValueError(f"{key}: fresh {fresh[key]} differs from the retained {retained[key]}")
    for key in ("exact_basis_sedenion_witness", "untwisted_uniform"):
        if fresh["controls"][key] != retained["controls"][key]:
            raise ValueError(f"controls.{key}: fresh and retained exact values differ")
    for report in (fresh, retained):
        if not 0 <= report["controls"]["gradient_relative_error"] < 1e-6:
            raise ValueError("the analytic gradient disagrees with its finite-difference control")
    if not math.isclose(fresh["sphere_initial_mean_m2"], retained["sphere_initial_mean_m2"], rel_tol=0, abs_tol=1e-8):
        raise ValueError("sphere starts differ from the retained stream's mean second moment")
    print("a5 quartic search: both 256-start populations meet the recorded value and stationarity tolerances")


if __name__ == "__main__":
    main()
