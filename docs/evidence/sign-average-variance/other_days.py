"""The bdsc jobs of Belenos that sent an empty mitigation list, each share before and after a division by t_out."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from output_efficiency import RUNS, slope  # noqa: E402

PAIR = (0, 12)


def rms(values):
    return (sum(v * v for v in values) / len(values)) ** 0.5


def job(run):
    """Mean error of the share of mode 0 over the superposition meshes of a job, raw and divided."""
    manifest, plan, results = (
        json.loads((run / f"{name}.json").read_text()) for name in ("cases", "submission", "results")
    )
    if manifest["mitigations"] != []:
        raise ValueError(f"{run.name}: the server corrected these counts")
    t_out = next(v for k, v in plan["perfs_at_plan"].items() if k.startswith("Transmission per mode"))["t_out"]
    first, second = (t_out[mode] for mode in PAIR)
    if "iterations" not in results:  # a job that failed at the provider
        return None
    raw, divided = [], []
    for setting, entry in zip(manifest["settings"], results["iterations"], strict=True):
        if not entry.get("counts") or setting["ideal_selected_E0"] != 0.5:
            continue
        a = b = 0
        for outcome, count in entry["counts"].items():
            clicks = [int(v) for v in outcome.strip("|>").split(",")]
            if sum(clicks) == 1:
                a += count * clicks[PAIR[0]]
                b += count * clicks[PAIR[1]]
        raw.append(a / (a + b) - 0.5)
        divided.append(a / first / (a / first + b / second) - 0.5)
    if not raw:
        return None
    return {
        "job": run.name[:18],
        "meshes": len(raw),
        "predicted_shift": round(first / (first + second) - 0.5, 4),
        "raw": round(sum(raw) / len(raw), 4),
        "divided": round(sum(divided) / len(divided), 4),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    runs = sorted(p for p in RUNS.glob("*-qpu_belenos-bdsc_*") if "qualification" not in p.name)
    rows = [r for r in map(job, runs) if r]
    fit, r = slope([(row["predicted_shift"], row["raw"]) for row in rows])
    record = {
        "jobs": rows,
        "slope": round(fit, 2),
        "correlation": round(r, 2),
        "rms_raw": round(rms([row["raw"] for row in rows]), 4),
        "rms_divided": round(rms([row["divided"] for row in rows]), 4),
    }
    text = json.dumps(record, indent=1) + "\n"
    path = HERE / "other-days.json"
    if args.check:
        if path.read_text() != text:
            sys.exit("other-days.json differs from the replay")
        print("other-days.json reproduced")
    else:
        path.write_text(text)
        print(text)


if __name__ == "__main__":
    main()
