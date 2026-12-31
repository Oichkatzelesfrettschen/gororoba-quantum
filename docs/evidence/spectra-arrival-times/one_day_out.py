"""Exploratory: the highest peak of a pulsar with each observing day left out, and with the noise chain's red component.

    one_day_out.py RELEASE PULSAR... --out FILE

The chain is narrowband/noise/PULSAR*chain_1.txt of the release; its medians after the first quarter are used.
"""

from __future__ import annotations

import argparse
import json
import sys
import warnings
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "gororoba_quantum")]
from gororoba_quantum.spectra import timing  # noqa: E402

HARMONICS = 30


def highest(data: timing.Arrivals, grid: np.ndarray) -> list[float]:
    used = np.linalg.norm(data.design, axis=0) > 0
    held = np.linalg.norm(data.basis, axis=0) > 0
    data = replace(
        data,
        design=data.design[:, used],
        names=tuple(n for n, k in zip(data.names, used, strict=True) if k),
        basis=data.basis[:, held],
        variance=data.variance[held],
    )
    statistic = timing.Scan(timing.Marginal(data), grid)(data.residual[:, None])[0][:, 0]
    k = int(np.nanargmax(statistic))
    return [float(statistic[k]), float(1 / grid[k])]


def without(data: timing.Arrivals, drop: np.ndarray) -> timing.Arrivals:
    keep = ~drop
    rows = {k: getattr(data, k)[keep] for k in ("days", "residual", "sigma", "design", "basis")}
    return replace(data, **rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("release", type=Path)
    parser.add_argument("pulsars", nargs="+")
    parser.add_argument("--out", type=Path, required=True)
    a = parser.parse_args()
    warnings.simplefilter("ignore")
    import pint.logging

    pint.logging.setup("ERROR")
    folder = a.release / "narrowband"
    out: dict[str, Any] = {}
    for name in a.pulsars:
        par, tim = (next((folder / k).glob(f"{name}_*.nb.{k}")) for k in ("par", "tim"))
        data = timing.from_pint(*timing.load(par, tim))
        grid = timing.frequency_grid(data.days)
        day = np.round(data.days)
        row: dict[str, Any] = {"all_days": highest(data, grid), "days": len(np.unique(day))}
        left = {float(d): highest(without(data, day == d), grid) for d in np.unique(day)}
        row["lowest_without_one_day"] = sorted([v[0], v[1], d] for d, v in left.items())[:3]
        noise = folder / "noise"
        chain, names = next(noise.glob(f"{name}*chain_1.txt")), next(noise.glob(f"{name}*pars.txt"))
        labels = names.read_text().split()
        table = np.loadtxt(chain)[:, : len(labels)]
        middle = dict(zip(labels, np.median(table[len(table) // 4 :], axis=0), strict=True))
        amplitude = next(v for k, v in middle.items() if "red" in k and "log10_A" in k)
        slope = next(v for k, v in middle.items() if "red" in k and "gamma" in k)
        span = float(np.ptp(data.days)) * timing.DAY
        f = np.arange(1, HARMONICS + 1) / span
        year = 1 / (timing.YEAR * timing.DAY)
        power = 10 ** (2 * amplitude) / (12 * np.pi**2) * year**-3 * (f / year) ** -slope / span
        waves = np.hstack([timing.quadratures(data.days, x * timing.DAY) for x in f])
        red = replace(
            data,
            basis=np.hstack([data.basis, waves]),
            variance=np.concatenate([data.variance, np.repeat(power, 2)]),
        )
        row["chain_red_noise"] = {
            "log10_amplitude": float(amplitude),
            "slope": float(slope),
            "highest": highest(red, grid),
        }
        out[name] = row
    a.out.write_text(json.dumps(out, indent=1, allow_nan=False) + "\n")
    print(json.dumps(out))


if __name__ == "__main__":
    main()
