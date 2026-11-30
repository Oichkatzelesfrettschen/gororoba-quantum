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


def main() -> int:
    ideal = {m.name: np.asarray(m.ideal, dtype=float) for m in pck.pathion_complex_kernel_map_group().members}
    sign = np.sign(pkm.output_contrast(ideal[f"{UNIT}_plus"], ideal[f"{UNIT}_minus"]))
    n = len(sign)
    h = walsh(n)
    ideal_c = h @ sign / n
    gaps: dict[str, np.ndarray] = {}
    for arm, run in RUNS.items():
        measured = json.loads((ROOT / run / "collect.json").read_text(encoding="utf-8"))[1]["measured"]
        plus = np.asarray(measured[f"{UNIT}_plus"], dtype=float)
        minus = np.asarray(measured[f"{UNIT}_minus"], dtype=float)
        rows = []
        for p, m in zip(plus, minus, strict=True):
            obs = h @ pkm.output_contrast(p, m) / n
            rows.append(obs[16] / ideal_c[16] - obs[0] / ideal_c[0])
        gaps[arm] = np.asarray(rows)
    paired = {}
    for arm in ("dd_xx", "dd_xx_twirl"):
        diff = gaps[arm] - gaps["baseline"]
        paired[arm] = {**summary(diff), "t": round(float(diff.mean() / (diff.std(ddof=1) / math.sqrt(len(diff)))), 3)}
    print(
        json.dumps(
            {"unit": UNIT, "g16": {k: summary(v) for k, v in gaps.items()}, "paired_minus_baseline": paired}, indent=2
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
