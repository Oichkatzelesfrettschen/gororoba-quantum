"""Bit-4 character gap G16 = lambda_16 - lambda_0 of e1 + e26 in the three arms of the ibm_kingston coherent-phase case.

The case (results/live/2026-11-30T012150.797374Z/CASE-approval.md) ran the complex kernel map with no option, with
XX dynamical decoupling and with decoupling plus gate and measurement twirling. Its real twin ckmap_e1pe26 is the
nullity-4 operand of ledger row A5-242. For each replica the Walsh coefficients of the observed output contrast are
divided by those of the ideal sign vector (docs/evidence/pathion-kernel-map/nhat-bias/nhat_spectral.py) and G16 is
the character-16 contraction minus the character-0 contraction. The reading is post hoc and exploratory.

The arms of PR 1088 compiled under separate transpiler seeds (266, 268, 270), so a replica of one arm has no identity
in another; the arms are compared as independent samples (Welch).
A signed visibility floor of +0.05 shows how much a near-dead
or phase-inverted replica moves each mean.

Usage: "$PYTHON" -B docs/archive/reviews/a5-242-redesign/g16_dd_reading.py (--out FILE | --check FILE)
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import pathion_complex_kernel_map as pck  # noqa: E402
import pathion_kernel_map as pkm  # noqa: E402
from parallel import ordered_map  # noqa: E402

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
VISIBILITY_FLOOR = 0.05


def walsh(n: int) -> np.ndarray:
    idx = np.arange(n)
    return np.asarray(1.0 - 2.0 * np.array([[bin(a & y).count("1") & 1 for y in idx] for a in idx]))


def dec(value: float, places: int = 6) -> str:
    """A fixed-decimal string, so the record holds no JSON float and replays byte for byte across platforms."""
    return f"{value:.{places}f}"


def summary(values: np.ndarray) -> dict[str, str]:
    sd = float(values.std(ddof=1))
    return {"mean": dec(float(values.mean())), "sd": dec(sd), "se": dec(sd / math.sqrt(len(values)))}


def replica_gap(item: tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]) -> float:
    """lambda_16 - lambda_0 of one replica: Walsh coefficients of its contrast over those of the ideal sign."""
    plus, minus, h, ideal_c = item
    obs = h @ pkm.output_contrast(plus, minus) / len(ideal_c)
    return float(obs[16] / ideal_c[16] - obs[0] / ideal_c[0])


def replica_gaps(run: str, h: np.ndarray, ideal_c: np.ndarray) -> tuple[np.ndarray, list[float]]:
    entry = json.loads((ROOT / run / "collect.json").read_text(encoding="utf-8"))[1]
    plus = np.asarray(entry["measured"][f"{UNIT}_plus"], dtype=float)
    minus = np.asarray(entry["measured"][f"{UNIT}_minus"], dtype=float)
    rows = ordered_map(replica_gap, [(p, m, h, ideal_c) for p, m in zip(plus, minus, strict=True)])
    visibility = [float(r[f"{UNIT}_visibility"]) for r in entry["measured_statistics"]["summary_per_replica"]]
    return np.asarray(rows), visibility


def with_replicas(values: np.ndarray, visibility: list[float]) -> dict[str, object]:
    loo = [float(np.delete(values, j).mean()) for j in range(len(values))]
    kept = values[np.asarray(visibility) >= VISIBILITY_FLOOR]
    return {
        **summary(values),
        "t_against_zero": dec(float(stats.ttest_1samp(values, 0.0).statistic), 4),
        "mean_above_visibility_floor": dec(float(kept.mean())),
        "replicas_above_visibility_floor": len(kept),
        "replicas": [dec(float(v)) for v in values],
        "visibility": [dec(v, 4) for v in visibility],
        "leave_one_out_range": [dec(min(loo)), dec(max(loo))],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--out", type=Path)
    group.add_argument("--check", type=Path)
    args = parser.parse_args()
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
    welch = {}
    for arm in ("dd_xx", "dd_xx_twirl"):
        test = stats.ttest_ind(gaps[arm], gaps["baseline"], equal_var=False)
        welch[arm] = {
            "difference": dec(float(gaps[arm].mean() - gaps["baseline"].mean())),
            "t": dec(float(test.statistic), 4),
            "p": dec(float(test.pvalue), 4),
        }
    text = json.dumps({"unit": UNIT, "g16": report, "welch_against_baseline": welch}, indent=2, sort_keys=True) + "\n"
    if args.out:
        args.out.write_text(text, encoding="utf-8")
        return 0
    if args.check.read_text(encoding="utf-8") != text:
        print("g16_dd_reading: the record differs from a fresh computation", file=sys.stderr)
        return 1
    print("g16_dd_reading: the record matches")
    return 0


if __name__ == "__main__":
    sys.exit(main())
