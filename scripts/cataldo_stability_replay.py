"""Rebuild a Cataldo stability record and compare every byte under the runner arithmetic.

The plan pins the original records. The Wronskian stores its interpreter version.
The Riccati defect depends on the convolution kernel. The historical comparison
checks the same partition and intersecting disks separately from the byte replay.
"""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parents[1] / "docs/evidence/cataldo-stability-continuation"
WRONSKIAN = "threshold-wronskian"
RICCATI = "outer-tail-riccati"
SWEEP = "tangential-sweep"
RECORDS = {name + "-replay.json": name for name in (WRONSKIAN, RICCATI, SWEEP)}


def directory(name: str) -> Path:
    return HERE.parent / "cataldo-tangential-response" if name == SWEEP else HERE


def require(condition: bool, reason: str) -> None:
    if not condition:
        raise ValueError(reason)


def compare_disk(old: dict[str, Any], new: dict[str, Any]) -> None:
    for key in ("rho_end", "steps", "L_abs_lower", "L_box_mid", "L_box_rad"):
        require(old[key] == new[key], f"Riccati {key} changed")
    radius = Fraction(0)
    for row in (old, new):
        for key in ("error_bound", "L_box_rad", "relative_error_bound"):
            require(math.isfinite(row[key]) and row[key] >= 0, f"invalid {key}")
        require(row["relative_error_bound"] <= 1e-4, "Riccati error above target")
        low = Fraction(row["L_abs_lower"])
        require(
            low > 0 and Fraction(row["error_bound"]) <= low * Fraction(row["relative_error_bound"]),
            "inconsistent relative error",
        )
        radius += Fraction(row["error_bound"]) + Fraction(row["L_box_rad"])
    require(len(old["L_center"]) == len(new["L_center"]) == 2, "invalid complex center")
    square = sum((Fraction(a) - Fraction(b)) ** 2 for a, b in zip(old["L_center"], new["L_center"], strict=True))
    require(square <= radius**2, "disjoint Riccati enclosures")
    require(old["L_center"] == new["L_center"], "Riccati center changed")


def compare_history(name: str, original: bytes, replay: bytes) -> None:
    old, new = json.loads(original), json.loads(replay)
    if name == SWEEP:
        for key in ("grid_n", "grid_scales", "solver"):
            require(old[key] == new[key], f"sweep {key} changed")
        for sweep in (old, new):
            require(len(sweep["rows"]) == 21 and sweep["below_nine_sixteenths"] == [], "sweep coverage")
        for left, right in zip(old["rows"], new["rows"], strict=True):
            for key in ("profile", "beta_t", "verdict", "omega"):
                require(left[key] == right[key], f"sweep {key} changed")
            for value in (left["growing_s2"], right["growing_s2"]):
                require(math.isfinite(value) and value > 9 / 16, "sweep growth floor")
        return
    if name == WRONSKIAN:
        for record in (old, new):
            record["method"].pop("python")
        require(old == new, "Wronskian data changed")
        bracket = new["bracket"]
        require(
            Fraction("3.27702239954320")
            <= Fraction(bracket["lo"])
            < Fraction(bracket["hi"])
            <= Fraction("3.27702239954408"),
            "Wronskian bracket",
        )
        require(bracket["sign_lo"] == -1 and new["disk"]["zeros"] == 1, "Wronskian orientation")
        return
    require(name == RICCATI, "unknown enclosure")
    for key in ("method", "C_range", "lg_above_split"):
        require(old[key] == new[key], f"Riccati {key} changed")
    for edge in (old["left_edge"], new["left_edge"]):
        require(edge["failed"] == edge["over_target"] == [], "failed Riccati boxes")
        require(edge["initial_boxes"] == 138 and edge["final_boxes"] == len(edge["boxes"]) == 144, "partition size")
    for a, b in zip(old["left_edge"]["boxes"], new["left_edge"]["boxes"], strict=True):
        require(a["box"] == b["box"], "partition changed")
        require(len(a["ends"]) == len(b["ends"]) == 2, "missing endpoint")
        for first, second in zip(a["ends"], b["ends"], strict=True):
            compare_disk(first, second)
    for record in (old, new):
        edge = record["left_edge"]
        require(len(edge["per_end"]) == 2, "endpoint summary count")
        for index, summary in enumerate(edge["per_end"]):
            require(summary["l_out"] == (2000, 400)[index], "endpoint label")
            worst = max(edge["boxes"], key=lambda box: box["ends"][index]["relative_error_bound"])
            endpoint = worst["ends"][index]
            require(
                summary["argmax_box"] == worst["box"]
                and summary["relative_error_bound_max"] == endpoint["relative_error_bound"]
                and summary["rho_l"] == endpoint["rho_end"],
                "endpoint summary",
            )
    require(len(new["tracked"]["rows"]) == 14, "missing tracked point")
    for a, b in zip(old["tracked"]["rows"], new["tracked"]["rows"], strict=True):
        for key in ("C", "s", "comparison", "box"):
            require(a[key] == b[key], f"tracked {key} changed")
        compare_disk(a, b)


def check(name: str, original: bytes, retained: bytes, fresh: bytes) -> None:
    require(retained == fresh, f"{name} runner-image bytes differ")
    compare_history(name, original, fresh)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", required=True, choices=RECORDS)
    args = parser.parse_args()
    name = RECORDS[args.check]
    folder = directory(name)
    retained = (folder / args.check).read_bytes()
    original = (folder / f"{name}.json").read_bytes()
    producer = folder / (name.replace("-", "_") + ".py")
    with tempfile.TemporaryDirectory() as scratch:
        fresh = Path(scratch) / "result.json"
        subprocess.run([sys.executable, "-B", "-W", "error", producer, "--out", fresh], check=True)
        check(name, original, retained, fresh.read_bytes())


if __name__ == "__main__":
    main()
