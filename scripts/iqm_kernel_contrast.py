"""Contrast of the A_5 selector circuits on the first Garnet star, measured and as the calibration predicts it.

The contrast is the sum of the two selector differences under the ratio, 1 without noise. The calibrated model takes the
gate, coherence and readout figures that each run retains, with no fitted number. Exploratory: written after the runs.

Usage: "$PYTHON" scripts/iqm_kernel_contrast.py (--write | --check)
"""

import argparse
import json
import math
from pathlib import Path
from typing import Any

import iqm_a5_pulse_model as model
import iqm_kernel_frames as case
import iqm_sim
import numpy as np
import pauli_frame_plan as plan

RUNS = case.ROOT / "results/iqm/runs"
RECORD = case.ROOT / "results/iqm/proposals/a5-kernel-frames-garnet/contrast.json"
NAMES = {
    "2026-11-28": plan.RETAINED["first star, 2026-11-28"],
    "2026-11-30": plan.RETAINED["first star, 2026-11-30"],
    "2026-12-25 first-a": "2026-12-25T041802Z-garnet-a5-kernel-frames-garnet-first-a",
    "2026-12-25 first-b": "2026-12-25T041816Z-garnet-a5-kernel-frames-garnet-first-b",
}
KEYS = [(o, k, s) for o in plan.EXACT for k in case.KINDS for s in case.SIGNS]


def contrasts(zeros: dict[Any, float]) -> dict[str, float]:
    p = {o: np.array([zeros[key] for key in KEYS if key[0] == o]) for o in plan.EXACT}
    return {o: round(float(plan.contrast(v)), 3) for o, v in p.items()}


def measured(run: str) -> tuple[dict[str, float], float]:
    record = model.iqm_records.read_run(RUNS / run)
    shots: dict[Any, list[Any]] = {}
    for entry, circuit in zip(record.row["circuits"], record.completed_measurements(), strict=True):
        parts = Path(entry["file"]).stem.split("-")
        if tuple(parts[:3]) in KEYS and parts[-1][0] not in "fr":
            shots.setdefault(tuple(parts[:3]), []).append(np.array(circuit["m"]))
    zeros = {k: float((np.concatenate(v)[:, -1] == 0).mean()) for k, v in shots.items()}
    return contrasts(zeros), float(np.mean([len(m) for v in shots.values() for m in v])) / record.row["shots"]


def calibrated(run: str) -> dict[str, float]:
    device = model.Device(plan.SENT)
    device.count_pulses = True
    cal = iqm_sim.Calibration.from_directory(RUNS / run / "calibration")
    center = device.patch[model.CENTER]
    device.prx = [cal.prx_p(q) for q in device.patch]
    device.cz = {n: 4 * (1 - cal.cz[frozenset((center, device.patch[n]))]) / 3 for n in model.LEAVES}
    device.t1 = [cal.values[f"characterization.model.{q}.t1_time"] for q in device.patch]
    device.t2 = [cal.values[f"characterization.model.{q}.t2_time"] for q in device.patch]
    device.readout = [cal.readout(q, True) for q in device.patch]
    laws = {key: device.law(key, np.zeros(model.PARAMETERS), "compiler") for key in KEYS}
    return contrasts({k: float(v[: len(v) // 2].sum()) for k, v in laws.items()})


def build() -> dict[str, Any]:
    out: dict[str, Any] = {}
    for name, run in NAMES.items():
        (seen, kept), expected = measured(run), calibrated(run)
        loss = {o: round(math.log(expected[o] / seen[o]), 2) for o in plan.EXACT}
        out[name] = {"measured": seen, "calibrated": expected, "excess_loss": loss, "kept": round(kept, 3)}
    return {"schema": "iqm-kernel-contrast-v1", "runs": out}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--write", action="store_true")
    group.add_argument("--check", action="store_true")
    args = parser.parse_args()
    text = json.dumps(build(), indent=1, sort_keys=True) + "\n"
    if args.write:
        RECORD.write_text(text, encoding="utf-8")
    elif RECORD.read_text(encoding="utf-8") != text:
        raise SystemExit(f"{RECORD.name} differs from the recomputation")
    print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
