"""Exploratory: the highest peak of a pulsar with each observing session left out, and with the chain's red component.

    one_day_out.py RELEASE PULSAR... --out FILE

Leaving out the worst of many sessions lowers any peak. The control repeats it on steady sinusoids of the same period,
planted in drawn noise, whose peak comes out near the observed one. The chain is narrowband/noise/PULSAR*chain_1.txt of
the release; its medians after the first quarter are used.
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

import parallel  # noqa: E402

HARMONICS = 30
SESSION_GAP = 0.5  # d
TRIALS = 400
TRIAL_SEED = 16980
NEAR = 3.0  # the control keeps peaks this close to the observed one


def scanner(data: timing.Arrivals, grid: np.ndarray) -> timing.Scan:
    used = np.linalg.norm(data.design, axis=0) > 0
    held = np.linalg.norm(data.basis, axis=0) > 0
    names = tuple(n for n, k in zip(data.names, used, strict=True) if k)
    kept = replace(
        data, design=data.design[:, used], names=names, basis=data.basis[:, held], variance=data.variance[held]
    )
    return timing.Scan(timing.Marginal(kept), grid)


def highest(data: timing.Arrivals, grid: np.ndarray) -> list[float]:
    statistic = scanner(data, grid)(data.residual[:, None])[0][:, 0]
    k = int(np.nanargmax(statistic))
    return [float(statistic[k]), float(1 / grid[k])]


def left_out(data: timing.Arrivals, session: np.ndarray, grid: np.ndarray, residuals: np.ndarray) -> np.ndarray:
    """Highest peak (sessions, columns) of each residual column with each session removed."""
    items = [(data, session == s, grid, residuals) for s in np.unique(session)]
    return np.array(parallel.ordered_map(peak_without, items, min_items=2))


def peak_without(item: tuple[timing.Arrivals, np.ndarray, np.ndarray, np.ndarray]) -> np.ndarray:
    data, drop, grid, residuals = item
    peak: np.ndarray = np.nanmax(scanner(without(data, drop), grid)(residuals[~drop])[0], axis=0)
    return peak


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
        order = np.argsort(data.days)
        session = np.empty(len(order), dtype=int)
        session[order] = np.concatenate([[0], np.cumsum(np.diff(data.days[order]) > SESSION_GAP)])
        full = highest(data, grid)
        row: dict[str, Any] = {"all_sessions": full, "sessions": int(session.max()) + 1}
        lows = left_out(data, session, grid, data.residual[:, None])[:, 0]
        worst = np.argsort(lows)
        row["lowest_without_one"] = [[float(lows[s]), float(data.days[session == s].mean())] for s in worst[:3]]
        rng = np.random.default_rng([TRIAL_SEED, *name.encode()])
        marginal = timing.Marginal(data)
        wave = timing.quadratures(data.days, 1 / full[1])
        size = np.sqrt(full[0] / (np.trace(marginal.inner(wave, wave)) / 2))
        phases = rng.uniform(0, 2 * np.pi, TRIALS)
        steady = marginal.noise(rng, TRIALS) + size * wave @ np.stack([np.cos(phases), np.sin(phases)])
        peaks = np.nanmax(scanner(data, grid)(steady)[0], axis=0)
        near = np.abs(peaks - full[0]) <= NEAR
        trial = np.sort(left_out(data, session, grid, steady[:, near]), axis=0)
        row["steady_sinusoids"] = {
            "count": int(near.sum()),
            "share_falling_as_low": float((trial[0] <= lows[worst[0]]).mean()),
            "share_with_as_large_a_gap": float((trial[1] - trial[0] >= lows[worst[1]] - lows[worst[0]]).mean()),
        }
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
