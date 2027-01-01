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
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import parallel  # noqa: E402
from spectra import timing  # noqa: E402

READ_SEED = 30877
FRESH_SEED = 52505
EXPECTED = 60.0
FLOOR = 1e-6  # numerical only: the older floor of 1e-3 hid the true period of J1745+1017
DRAWS = 10_000
BLOCK = 1000
LEVEL = 95.0
PERIOD = 300.0
CUTS = {"3.5": (3.5, False), "4.5": (4.5, False), "first 3.5": (3.5, True)}  # years kept, at the end or the start
CUT_FROM = 6.0
LOADED = ("J0931-1902", "J1453+1902", "J2033+1734")


def plant(marginal: timing.Marginal, frequencies: np.ndarray, phases: np.ndarray) -> np.ndarray:
    """Sinusoids (arrivals, count) whose expected statistic is EXPECTED, averaged over phase."""
    out = []
    for f, phase in zip(frequencies, phases, strict=True):
        wave = timing.quadratures(marginal.data.days, f)
        scale = np.sqrt(EXPECTED / (np.trace(marginal.inner(wave, wave)) / 2))
        out.append(scale * wave @ [np.cos(phase), np.sin(phase)])
    return np.array(out).T


def judge(
    scan: timing.Scan, residuals: np.ndarray, truth: np.ndarray, drop: float, least: float = 0.0
) -> dict[str, np.ndarray]:
    statistic = scan(residuals)[0]
    element = 1.0 / float(np.ptp(scan.marginal.data.days))
    peak = scan.grid[np.nanargmax(statistic, axis=0)]
    near = np.abs(scan.grid[:, None] - truth) <= element
    return {
        "covered": (timing.allowed(statistic, drop) & near).any(axis=0),
        "named": timing.named(statistic, drop, least=least),
        "statistic": np.nanmax(statistic, axis=0),
        "right": np.abs(peak - truth) <= element,
        "peak": peak,
        "open_share": timing.allowed(statistic, drop).mean(axis=0),
    }


def independent(columns: np.ndarray, sigma: np.ndarray) -> np.ndarray:
    """Places of a largest set of independent columns, after the errors are divided out."""
    from scipy.linalg import qr

    white = columns / sigma[:, None]
    size = np.linalg.norm(white, axis=0)
    live = np.flatnonzero(size > 0)  # the units of the columns differ by 20 orders, so no size is small by itself
    _, r, order = qr(white[:, live] / size[live], mode="economic", pivoting=True)
    return np.sort(live[order[: np.count_nonzero(np.abs(np.diag(r)) > 1e-9)]])


def cut(data: timing.Arrivals, years: float, first: bool = False) -> timing.Arrivals:
    """The last YEARS of the arrivals, or the first, with the model columns that they still determine."""
    length = years * timing.YEAR
    keep = data.days <= data.days.min() + length if first else data.days >= data.days.max() - length
    design, sigma = data.design[keep], data.sigma[keep]
    held = independent(design, sigma)
    live = np.abs(data.basis[keep]).max(axis=0) > 0
    return timing.Arrivals(
        data.days[keep],
        data.residual[keep],
        sigma,
        design[:, held],
        tuple(data.names[i] for i in held),
        data.basis[keep][:, live],
        data.variance[live],
    )


def pulsar(item: tuple[int, int, int, str, str, str]) -> dict[str, Any]:
    seed, index, trials, par, tim, folder = item
    warnings.simplefilter("ignore")
    import pint.logging

    pint.logging.setup("ERROR")
    data = timing.from_pint(*timing.load(Path(par), Path(tim)))
    rng = np.random.default_rng([seed, index])
    out: dict[str, Any] = {
        "pulsar": Path(par).name.split("_")[0],
        "sha256": {Path(p).name: hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in (par, tim)},
        **measure(data, rng, trials),
    }
    if out["span_years"] >= CUT_FROM:
        out["cuts"] = {name: measure(cut(data, *part), rng, trials) for name, part in CUTS.items()}
    (Path(folder) / f"{out['pulsar']}.json").write_text(json.dumps(out, indent=1, allow_nan=False) + "\n")
    return out


def calibrated_drop(scan: timing.Scan, rng: np.random.Generator, strength: timing.Marginal) -> float:
    """The 95th percentile of how far the true period falls below the peak, for signals of a statistic of EXPECTED under
    STRENGTH in the noise model of the scan."""
    grid, falls = scan.grid, []
    for _ in range(DRAWS // BLOCK):
        f, phase = rng.uniform(grid[0], grid[-1], BLOCK), rng.uniform(0, 2 * np.pi, BLOCK)
        statistic = scan(plant(strength, f, phase) + scan.marginal.noise(rng, BLOCK))[0]
        nearest = np.abs(grid[:, None] - f).argmin(axis=0)
        falls.append(np.nanmax(statistic, axis=0) - statistic[nearest, np.arange(BLOCK)])
    fall = np.concatenate(falls)
    # Where the model leaves nothing of over 5 percent of the signals, every period stays open and none is named.
    return min(1e9, float(np.nanpercentile(np.where(np.isfinite(fall), fall, np.inf), LEVEL)))


def measure(data: timing.Arrivals, rng: np.random.Generator, trials: int) -> dict[str, Any]:
    marginal = timing.Marginal(data)
    grid = timing.frequency_grid(data.days)
    scan = timing.Scan(marginal, grid, floor=FLOOR)

    def truths(count: int) -> tuple[np.ndarray, np.ndarray]:
        return rng.uniform(grid[0], grid[-1], count), rng.uniform(0, 2 * np.pi, count)

    drop = calibrated_drop(scan, rng, marginal)
    out: dict[str, Any] = {
        "arrivals": len(data.days),
        "span_years": float(np.ptp(data.days)) / timing.YEAR,
        "longest_gap_days": float(np.diff(np.unique(data.days)).max()),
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
    seed = READ_SEED if a.set == "read" else FRESH_SEED
    partial = a.out.with_suffix(".d")
    partial.mkdir(parents=True, exist_ok=True)
    items = [(seed, i, a.trials, str(par), str(tim), str(partial)) for i, (tim, par) in enumerate(held)]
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
