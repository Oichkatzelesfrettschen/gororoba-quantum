"""Contrast of the A_5 selector circuits on the first Garnet star, measured and as the calibration predicts it.

The contrast is the sum of the two selector differences under the ratio, 1 without noise. The calibrated model takes the
gate, coherence and readout figures that each run retains, with no fitted number. frame_counts tests the raw selector
counts over the frames. The s808 circuits of 2026-11-28 are another compiled form than the modeled one. Exploratory:
written after the runs.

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
from scipy.stats import chi2

RUNS = case.ROOT / "results/iqm/runs"
RECORD = case.ROOT / "results/iqm/proposals/a5-kernel-frames-garnet/contrast.json"
NAMES = {
    "2026-11-28": plan.RETAINED["first star, 2026-11-28"],
    "2026-11-30": plan.RETAINED["first star, 2026-11-30"],
    "2026-12-25 first-a": "2026-12-25T041802Z-garnet-a5-kernel-frames-garnet-first-a",
    "2026-12-25 first-b": "2026-12-25T041816Z-garnet-a5-kernel-frames-garnet-first-b",
}
DAY_BEFORE = "2026-12-25T005319Z-garnet_mock-a5-kernel-frames-garnet-first-a"  # holds the set of 2026-12-24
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


def calibrated_device(run: str) -> model.Device:
    device = model.Device(plan.SENT)
    device.count_pulses = True
    cal = iqm_sim.Calibration.from_directory(RUNS / run / "calibration")
    center = device.patch[model.CENTER]
    device.prx = [cal.prx_p(q) for q in device.patch]
    device.cz = {n: 4 * (1 - cal.cz[frozenset((center, device.patch[n]))]) / 3 for n in model.LEAVES}
    device.t1 = [cal.values[f"characterization.model.{q}.t1_time"] for q in device.patch]
    device.t2 = [cal.values[f"characterization.model.{q}.t2_time"] for q in device.patch]
    device.readout = [cal.readout(q, True) for q in device.patch]
    return device


def selector(device: model.Device, key: Any) -> float:
    law = device.law(key, np.zeros(model.PARAMETERS), "compiler")
    return float(law[: len(law) // 2].sum())


def calibrated(run: str) -> dict[str, float]:
    device = calibrated_device(run)
    return contrasts({key: selector(device, key) for key in KEYS})


def listed_frame_spread() -> dict[str, float]:
    """Spread of a selector probability over the ten sent frames of a circuit under the published errors alone."""
    out: dict[str, list[float]] = {o: [] for o in plan.EXACT}
    for run in list(NAMES.values())[2:]:
        device, job = calibrated_device(run), run[-7:]
        for key in KEYS:
            values = []
            for n in range(10):
                path = RUNS / run / "circuits" / job / f"{'-'.join(key)}-f{n:02d}.json"
                device.circuits[key] = json.loads(path.read_text(encoding="utf-8"))["instructions"]
                values.append(selector(device, key))
            out[key[0]].append(float(np.var(values, ddof=1)))
    return {o: round(math.sqrt(float(np.mean(v))), 4) for o, v in out.items()}


def frame_counts() -> dict[str, dict[str, float]]:
    """Chi-square of the selector zeros over the ten frames of each circuit and job, and over equal circuits, at shot
    noise alone. The excess is the spread of a selector probability over frames beyond that noise."""
    tables = [case.zeros_of(model.iqm_records.read_run(RUNS / run)) for run in list(NAMES.values())[2:]]
    out = {}
    for operand in plan.EXACT:

        def rows(table: case.Table, letter: str, name: str = operand) -> Any:
            labels = sorted({k[3] for k in table if k[0] == name and k[3][0] == letter})
            keys = [key for key in KEYS if key[0] == name]
            return np.array([[table[(*key, n)] for key in keys] for n in labels], dtype=float)

        framed = [rows(t, "f") for t in tables]
        equal = np.concatenate([rows(t, "c") for t in tables])
        tested = [case.disagreement(f) for f in framed]
        value, freedom = sum(v for v, _ in tested), sum(n for _, n in tested)
        same, low = case.disagreement(equal)
        p, kept = np.concatenate([f[..., 0] / f[..., 1] for f in framed]), float(np.mean([f[..., 1] for f in framed]))
        excess = math.sqrt(max(0.0, value / freedom - 1) * float((p * (1 - p)).mean()) / kept)
        out[operand] = {
            "frames_chi_square": round(value, 1),
            "frames_freedom": freedom,
            "log10_p": round(float(chi2.logsf(value, freedom)) / math.log(10), 1),
            "log10_p_at_1.54": round(float(chi2.logsf(value / case.decision.PHI, freedom)) / math.log(10), 1),
            "copies_chi_square": round(same, 1),
            "copies_freedom": low,
            "excess_probability": round(excess, 4),
            "pooled_error": round(plan.pooled_error(p, 1 / float((1 / np.concatenate(framed)[..., 1]).mean())), 4),
        }
    return out


def build() -> dict[str, Any]:
    out: dict[str, Any] = {}
    for name, run in NAMES.items():
        (seen, kept), expected = measured(run), calibrated(run)
        loss = {o: round(math.log(expected[o] / seen[o]), 2) for o in plan.EXACT}
        out[name] = {"measured": seen, "calibrated": expected, "excess_loss": loss, "kept": round(kept, 3)}
    return {"schema": "iqm-kernel-contrast-v1", "runs": out} | {
        "frame_counts": frame_counts(),
        "listed_frame_spread": listed_frame_spread(),
        "calibrated_day_before": calibrated(DAY_BEFORE),
        "retained_readings": plan.retained(),
    }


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
