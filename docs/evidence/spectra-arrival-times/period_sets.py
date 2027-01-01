"""Which periods the arrival times of a pulsar leave open, and when one period may be named.

    period_sets.py RELEASE --set read|fresh --out FILE [--trials N]

PREDICTIONS-period-sets.md beside this file states the rules. "read" takes the 20 pulsars of the first records, on which
the method was chosen, and "fresh" every other pulsar of the release except the three that were loaded while the module
was written.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import warnings
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT), str(ROOT / "gororoba_quantum")]
from gororoba_quantum.spectra import timing  # noqa: E402

import parallel  # noqa: E402
import qrng_seeds  # noqa: E402

SEEDS = {
    "read": "qrng:docs/evidence/anu_qrng/draw-2026-12-31T234233Z.json#0",
    "fresh": "qrng:docs/evidence/anu_qrng/draw-2026-12-31T234233Z.json#1",
}
EXPECTED = 60.0
FLOOR = 1e-6  # numerical only: the older floor of 1e-3 hid the true period of J1745+1017
DRAWS = 1000
LEVEL = 95.0
PERIOD = 300.0
LOADED = ("J0931-1902", "J1453+1902", "J2033+1734")


def plant(marginal: timing.Marginal, frequencies: np.ndarray, phases: np.ndarray) -> np.ndarray:
    """Sinusoids (arrivals, count) whose expected statistic is EXPECTED, averaged over phase."""
    out = []
    for f, phase in zip(frequencies, phases, strict=True):
        wave = timing.quadratures(marginal.data.days, f)
        scale = np.sqrt(EXPECTED / (np.trace(marginal.inner(wave, wave)) / 2))
        out.append(scale * wave @ [np.cos(phase), np.sin(phase)])
    return np.array(out).T


def judge(scan: timing.Scan, residuals: np.ndarray, truth: np.ndarray, drop: float) -> dict[str, np.ndarray]:
    statistic = scan(residuals)[0]
    element = 1.0 / float(np.ptp(scan.marginal.data.days))
    peak = scan.grid[np.nanargmax(statistic, axis=0)]
    near = np.abs(scan.grid[:, None] - truth) <= element
    return {
        "covered": (timing.allowed(statistic, drop) & near).any(axis=0),
        "named": timing.named(statistic, drop),
        "right": np.abs(peak - truth) <= element,
        "peak": peak,
        "open_share": timing.allowed(statistic, drop).mean(axis=0),
    }


def pulsar(item: tuple[int, int, int, str, str]) -> dict[str, Any]:
    seed, index, trials, par, tim = item
    warnings.simplefilter("ignore")
    import pint.logging

    pint.logging.setup("ERROR")
    data = timing.from_pint(*timing.load(Path(par), Path(tim)))
    marginal = timing.Marginal(data)
    grid = timing.frequency_grid(data.days)
    scan = timing.Scan(marginal, grid, floor=FLOOR)
    rng = np.random.default_rng([seed, index])

    def truths(count: int) -> tuple[np.ndarray, np.ndarray]:
        return rng.uniform(grid[0], grid[-1], count), rng.uniform(0, 2 * np.pi, count)

    # The drop is the 95th percentile of how far the true period falls below the peak in the noise model of the pulsar.
    f, phase = truths(DRAWS)
    statistic = scan(plant(marginal, f, phase) + marginal.noise(rng, DRAWS))[0]
    nearest = np.abs(grid[:, None] - f).argmin(axis=0)
    fall = np.nanmax(statistic, axis=0) - statistic[nearest, np.arange(DRAWS)]
    drop = float(np.nanpercentile(np.where(np.isfinite(fall), fall, np.inf), LEVEL))
    out: dict[str, Any] = {
        "pulsar": Path(par).name.split("_")[0],
        "sha256": {Path(p).name: hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in (par, tim)},
        "arrivals": len(data.days),
        "span_years": float(np.ptp(data.days)) / timing.YEAR,
        "drop": drop,
        "refused": int((~scan.usable).sum()),
    }
    # Trials: sinusoids in the published residuals, at random periods and at 300 days.
    for label, (f, phase) in {
        "random": truths(trials),
        "300_d": (np.full(trials, 1 / PERIOD), rng.uniform(0, 2 * np.pi, trials)),
    }.items():
        got = judge(scan, data.residual[:, None] + plant(marginal, f, phase), f, drop)
        out[label] = {
            "covered": int(got["covered"].sum()),
            "named": int(got["named"].sum()),
            "named_right": int((got["named"] & got["right"]).sum()),
            "peak_right": int(got["right"].sum()),
            "open_share_median": float(np.median(got["open_share"])),
            "trials": trials,
        }
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("release", type=Path)
    parser.add_argument("--set", choices=("read", "fresh"), required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--trials", type=int, default=50)
    a = parser.parse_args()
    seen = [
        r["pulsar"]
        for name in ("controls-corrected", "controls-second")
        for r in json.loads((HERE / f"{name}.json").read_text())["pulsars"]
    ]
    folder = a.release / "narrowband"
    tims = sorted((folder / "tim").glob("*.nb.tim"), key=lambda p: (p.stat().st_size, p.name))
    pairs = [(tim, folder / "par" / tim.name.replace(".nb.tim", ".nb.par")) for tim in tims]
    # A name with a telescope suffix (J1713+0747gbt) is part of the data of the same pulsar.
    held = [(t, p) for t, p in pairs if p.exists() and re.fullmatch(r"[BJ]\d+[+-]\d+", t.name.split("_")[0])]
    if a.set == "read":
        held = [(t, p) for t, p in held if t.name.split("_")[0] in seen]
    else:
        held = [(t, p) for t, p in held if t.name.split("_")[0] not in (*seen, *LOADED)]
    seed = qrng_seeds.resolve(SEEDS[a.set])[0]
    items = [(seed, i, a.trials, str(par), str(tim)) for i, (tim, par) in enumerate(held)]
    rows = []
    for row in parallel.ordered_map(pulsar, items, min_items=2):
        rows.append(row)
        cells = [
            f"{k} {row[k]['covered']}/{row[k]['named']}/{row[k]['named_right']}/{row[k]['peak_right']}"
            for k in ("random", "300_d")
        ]
        print(row["pulsar"], f"{row['span_years']:.2f}", f"drop {row['drop']:.1f}", *cells, flush=True)
    a.out.write_text(json.dumps({"set": a.set, "expected": EXPECTED, "pulsars": rows}, indent=1) + "\n")


if __name__ == "__main__":
    main()
