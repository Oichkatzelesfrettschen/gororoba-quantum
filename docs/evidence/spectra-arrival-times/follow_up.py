"""Exploratory readings after the controls: the amplitude at the planted frequency, and the pulsar above its threshold.

    follow_up.py RELEASE CONTROLS --out FILE

CONTROLS is the record of arrival_controls.py. No prediction covers these readings.
"""

from __future__ import annotations

import argparse
import json
import sys
import warnings
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "gororoba_quantum")]
from gororoba_quantum.spectra import timing  # noqa: E402

import parallel  # noqa: E402

SHORTEST = 10.0
DRAWS = 4000
FOLLOW_SEED = 34083


def quiet() -> None:
    warnings.simplefilter("ignore")
    import pint.logging

    pint.logging.setup("ERROR")


def pulsar(item: tuple[Path, dict[str, Any]]) -> tuple[str, dict[str, Any], dict[str, Any] | None]:
    folder, row = item
    quiet()
    name = row["pulsar"]
    ((par, tim),) = [[next((folder / k).glob(f"{name}_*.nb.{k}")) for k in ("par", "tim")]]
    data = timing.from_pint(*timing.load(par, tim))
    marginal = timing.Marginal(data)
    planted, period = row["other_model"]["planted_s"], row["other_model"]["period_d"]
    wave = timing.quadratures(data.days, 1 / period)
    one = timing.Scan(marginal, np.array([1 / period]), floor=1e-9)
    rng = np.random.default_rng([FOLLOW_SEED, *name.encode()])
    phases = rng.uniform(0, 2 * np.pi, 200)
    noisy = marginal.noise(rng, 200) + planted * wave @ np.stack([np.cos(phases), np.sin(phases)])
    ratio = one(noisy)[1][0] / planted
    planted_row = {
        "ratio_16_50_84": [float(x) for x in np.percentile(ratio, (16, 50, 84))],
        "share_of_signal_left": float(one.kept[0]),
    }
    if row["published"]["statistic"] <= row["threshold"]:
        return name, planted_row, None
    scan = timing.Scan(marginal, timing.frequency_grid(data.days, SHORTEST))
    statistic, amplitude = (x[:, 0] for x in scan(data.residual[:, None]))
    order = np.argsort(-np.nan_to_num(statistic))[:12]
    top = np.concatenate([np.nanmax(scan(marginal.noise(rng, 500))[0], axis=0) for _ in range(DRAWS // 500)])
    k = int(order[0])
    best = timing.quadratures(data.days, scan.grid[k])
    halves = {}
    for label, keep in (("first", data.days < np.median(data.days)), ("second", data.days >= np.median(data.days))):
        masked = np.where(keep[:, None], best, 0.0)
        gram = marginal.inner(masked, masked)
        x = marginal.inner(masked, data.residual[:, None])[:, 0]
        halves[label] = [float(x @ np.linalg.solve(gram, x)), *map(float, np.linalg.solve(gram, x))]
    passing = {
        "periods_d": [float(1 / scan.grid[i]) for i in order],
        "statistics": [float(statistic[i]) for i in order],
        "amplitude_us": float(amplitude[k] * 1e6),
        "draws_at_or_above": int((top >= statistic[k]).sum()),
        "draws": len(top),
        "largest_draw": float(top.max()),
        "statistic_sine_cosine_by_half": halves,
        "epochs": len(np.unique(np.round(data.days))),
    }
    return name, planted_row, passing


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("release", type=Path)
    parser.add_argument("controls", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    a = parser.parse_args()
    folder = a.release / "narrowband"
    out: dict[str, Any] = {"at_planted_frequency": {}, "passing": {}}
    items = [(folder, row) for row in json.loads(a.controls.read_text())["pulsars"]]
    for name, planted, passing in parallel.ordered_map(pulsar, items, min_items=2):
        out["at_planted_frequency"][name] = planted
        if passing:
            out["passing"][name] = passing
    a.out.write_text(json.dumps(out, indent=1, allow_nan=False) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
