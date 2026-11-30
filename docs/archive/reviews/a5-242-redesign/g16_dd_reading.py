"""Bit-4 character gap G16 = lambda_16 - lambda_0 of e1 + e26 in the three arms of the ibm_kingston coherent-phase case.

The case (results/live/2026-11-30T012150.797374Z/CASE-approval.md) ran the complex kernel map with no option, with
XX dynamical decoupling and with decoupling plus gate and measurement twirling. Its real twin ckmap_e1pe26 is the
nullity-4 operand of ledger row A5-242. For each replica the Walsh coefficients of the observed output contrast are
divided by those of the ideal sign vector (docs/evidence/pathion-kernel-map/nhat-bias/nhat_spectral.py) and G16 is
the character-16 contraction minus the character-0 contraction. The reading is post hoc and exploratory.

Usage: "$PYTHON" g16_dd_reading.py  (from the repository root; prints JSON)
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import pathion_complex_kernel_map as pck  # noqa: E402
import pathion_kernel_map as pkm  # noqa: E402

# The three DD-free six-qubit complex-map runs of PR 1077 (one per device) carry the same unit.
BASELINES = {
    "pr1077_ibm_fez": "results/live/2026-11-29T184307.452373Z",
    "pr1077_ibm_kingston": "results/live/2026-11-29T184443.771480Z",
    "pr1077_ibm_marrakesh": "results/live/2026-11-29T184621.210235Z",
}
RUNS = {
    "baseline": "results/live/2026-11-30T013833.990255Z",
    "dd_xx": "results/live/2026-11-30T014017.250890Z",
    "dd_xx_twirl": "results/live/2026-11-30T014308.566921Z",
}
UNIT = "ckmap_e1pe26"


def walsh(n: int) -> np.ndarray:
    idx = np.arange(n)
    return np.asarray(1.0 - 2.0 * np.array([[bin(a & y).count("1") & 1 for y in idx] for a in idx]))


def summary(values: np.ndarray) -> dict[str, float]:
    sd = float(values.std(ddof=1))
    return {"mean": round(float(values.mean()), 6), "sd": round(sd, 6), "se": round(sd / math.sqrt(len(values)), 6)}


def replica_gaps(run: str, h: np.ndarray, ideal_c: np.ndarray) -> tuple[np.ndarray, list[float]]:
    entry = json.loads((ROOT / run / "collect.json").read_text(encoding="utf-8"))[1]
    plus = np.asarray(entry["measured"][f"{UNIT}_plus"], dtype=float)
    minus = np.asarray(entry["measured"][f"{UNIT}_minus"], dtype=float)
    n = len(ideal_c)
    rows = []
    for p, m in zip(plus, minus, strict=True):
        obs = h @ pkm.output_contrast(p, m) / n
        rows.append(obs[16] / ideal_c[16] - obs[0] / ideal_c[0])
    visibility = [float(r[f"{UNIT}_visibility"]) for r in entry["measured_statistics"]["summary_per_replica"]]
    return np.asarray(rows), visibility


def with_replicas(values: np.ndarray, visibility: list[float]) -> dict[str, object]:
    loo = [float(np.delete(values, j).mean()) for j in range(len(values))]
    return {
        **summary(values),
        "replicas": [round(float(v), 6) for v in values],
        "visibility": [round(v, 4) for v in visibility],
        "leave_one_out_range": [round(min(loo), 6), round(max(loo), 6)],
    }


def main() -> int:
    ideal = {m.name: np.asarray(m.ideal, dtype=float) for m in pck.pathion_complex_kernel_map_group().members}
    sign = np.sign(pkm.output_contrast(ideal[f"{UNIT}_plus"], ideal[f"{UNIT}_minus"]))
    n = len(sign)
    h = walsh(n)
    ideal_c = h @ sign / n
    gaps: dict[str, np.ndarray] = {}
    report: dict[str, object] = {}
    for arm, run in {**BASELINES, **RUNS}.items():
        values, visibility = replica_gaps(run, h, ideal_c)
        report[arm] = with_replicas(values, visibility)
        if arm in RUNS:
            gaps[arm] = values
    paired = {}
    for arm in ("dd_xx", "dd_xx_twirl"):
        diff = gaps[arm] - gaps["baseline"]
        paired[arm] = {**summary(diff), "t": round(float(diff.mean() / (diff.std(ddof=1) / math.sqrt(len(diff)))), 3)}
    print(json.dumps({"unit": UNIT, "g16": report, "paired_minus_baseline": paired}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
