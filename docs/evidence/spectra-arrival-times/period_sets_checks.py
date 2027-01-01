"""What the period sets leave open on the 46 pulsars of period-sets-fresh.json. Exploratory: no prediction precedes it.

    period_sets_checks.py RELEASE [--out FILE] [--only PULSAR ...]
    period_sets_checks.py [RELEASE] --table [--out FILE]

Three noise models: "par", the timing file of the release, whose red noise, where it has any, stops at 30 cycles in
the span; "chain", the median red noise of the release's noise chain at the same 30 frequencies; "full", that power law
carried on to the shortest period scanned, 30 days. For each pulsar and model:

- published: the highest statistic of the published residuals, its period, the share of 1,000 noise draws whose
  highest statistic reaches it, and whether the scan gives a name;
- null_named: how many of the 1,000 noise draws get a name though nothing is planted, and how many of those also pass
  the least statistic that 1 percent of the draws reach.

For "par" and "full" also 300 sinusoids planted in the published residuals at the strength of period_sets.py, with
periods spread evenly in the logarithm, by band of period: named, right as period_sets.py counts it (one resolution
element), right within 10 percent of the period, and the same with the least statistic.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import warnings
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "gororoba_quantum")]
import period_sets as ps  # noqa: E402
import period_sets_score as score  # noqa: E402

import parallel  # noqa: E402
from spectra import timing  # noqa: E402

SEED = 22262
NULLS, FALLS, TRIALS, BLOCK = 1000, 2000, 300, 250
SHORTEST, HARMONICS = 30.0, 30
BANDS = (30.0, 100.0, 365.25, 1000.0, np.inf)
Array = np.ndarray


def chain_red_noise(folder: Path, name: str) -> tuple[float, float]:
    """(log10 amplitude, slope): medians of the red noise over the later three quarters of the release's chain."""
    labels = next(folder.glob(f"{name}.nb.pars.txt")).read_text().split()
    table = np.loadtxt(next(folder.glob(f"{name}.nb.chain_1.txt")))[:, : len(labels)]
    middle = dict(zip(labels, np.median(table[len(table) // 4 :], axis=0), strict=True))
    (amplitude,) = (v for k, v in middle.items() if "red" in k and "log10_A" in k)
    (slope,) = (v for k, v in middle.items() if "red" in k and "gamma" in k)
    return float(amplitude), float(slope)


def with_red_noise(data: timing.Arrivals, amplitude: float, slope: float, harmonics: int) -> timing.Arrivals:
    span = float(np.ptp(data.days)) * timing.DAY
    f, year = np.arange(1, harmonics + 1) / span, 1 / (timing.YEAR * timing.DAY)
    power = 10 ** (2 * amplitude) / (12 * np.pi**2) * year**-3 * (f / year) ** -slope / span
    waves = np.hstack([timing.quadratures(data.days, x * timing.DAY) for x in f])
    return replace(
        data, basis=np.hstack([data.basis, waves]), variance=np.concatenate([data.variance, np.repeat(power, 2)])
    )


def in_blocks(scan: timing.Scan, rng: np.random.Generator, count: int) -> Any:
    for _ in range(count // BLOCK):
        yield scan(scan.marginal.noise(rng, BLOCK))[0]


def measure(data: timing.Arrivals, rng: np.random.Generator, drop: float | None, planted: bool) -> dict[str, Any]:
    marginal, grid = timing.Marginal(data), timing.frequency_grid(data.days, SHORTEST)
    scan = timing.Scan(marginal, grid, floor=ps.FLOOR)
    if drop is None:
        falls = []
        for _ in range(FALLS // BLOCK):
            f, phase = rng.uniform(grid[0], grid[-1], BLOCK), rng.uniform(0, 2 * np.pi, BLOCK)
            statistic = scan(ps.plant(marginal, f, phase) + marginal.noise(rng, BLOCK))[0]
            nearest = np.abs(grid[:, None] - f).argmin(axis=0)
            falls.append(np.nanmax(statistic, axis=0) - statistic[nearest, np.arange(BLOCK)])
        fall = np.concatenate(falls)
        drop = min(1e9, float(np.nanpercentile(np.where(np.isfinite(fall), fall, np.inf), ps.LEVEL)))
    peaks, names = [], []
    for statistic in in_blocks(scan, rng, NULLS):
        peaks.append(np.nanmax(statistic, axis=0))
        names.append(timing.named(statistic, drop))
    peak, name = np.concatenate(peaks), np.concatenate(names)
    least = float(np.quantile(peak, 0.99))
    found = scan(data.residual[:, None])[0]
    best = int(np.nanargmax(found[:, 0]))
    out: dict[str, Any] = {
        "drop": drop,
        "least": least,
        "refused": int((~scan.usable).sum()),
        "published": {
            "peak": float(found[best, 0]),
            "period_days": float(1 / grid[best]),
            "p": float((1 + (peak >= found[best, 0]).sum()) / (1 + NULLS)),
            "named": bool(timing.named(found, drop)[0]),
        },
        "null_named": int(name.sum()),
        "null_named_and_passes": int((name & (peak > least)).sum()),
    }
    if planted:
        period = np.exp(rng.uniform(np.log(SHORTEST), np.log(1 / grid[0]), TRIALS))
        residuals = data.residual[:, None] + ps.plant(marginal, 1 / period, rng.uniform(0, 2 * np.pi, TRIALS))
        got = ps.judge(scan, residuals, 1 / period, drop)
        passes = np.nanmax(scan(residuals)[0], axis=0) > least
        close = np.abs(1 / got["peak"] - period) <= 0.1 * period
        band = np.digitize(period, BANDS) - 1
        out["planted"] = [
            {
                "from_days": low,
                "trials": int((band == i).sum()),
                "covered": int(got["covered"][band == i].sum()),
                "named": int(got["named"][band == i].sum()),
                "right": int((got["named"] & got["right"])[band == i].sum()),
                "right_within_10_percent": int((got["named"] & close)[band == i].sum()),
                "named_and_passes": int((got["named"] & passes)[band == i].sum()),
                "right_and_passes": int((got["named"] & got["right"] & passes)[band == i].sum()),
            }
            for i, low in enumerate(BANDS[:-1])
        ]
    return out


def pulsar(item: tuple[int, float, str, str, str]) -> dict[str, Any]:
    index, drop, par, tim, noise = item
    warnings.simplefilter("ignore")
    import pint.logging

    pint.logging.setup("ERROR")
    name = Path(par).name.split("_")[0]
    model, toas = timing.load(Path(par), Path(tim))
    rng = np.random.default_rng([SEED, index])
    red = "PLRedNoise" in model.components
    out: dict[str, Any] = {
        "pulsar": name,
        "sha256": {Path(p).name: hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in (par, tim)},
        "red_noise_in_par": red,
        "par": measure(timing.from_pint(model, toas), rng, drop, True),
    }
    if red:
        model.remove_component("PLRedNoise")
    bare, (amplitude, slope) = timing.from_pint(model, toas), chain_red_noise(Path(noise), name)
    cycles = int(np.ceil(np.ptp(bare.days) / SHORTEST))
    out["chain_red_noise"] = {"log10_amplitude": amplitude, "slope": slope, "harmonics_full": cycles}
    out["chain"] = measure(with_red_noise(bare, amplitude, slope, HARMONICS), rng, drop, False)
    out["full"] = measure(with_red_noise(bare, amplitude, slope, max(cycles, HARMONICS)), rng, None, True)
    print(name, *(round(out[k]["published"]["p"], 4) for k in ("par", "chain", "full")), flush=True)
    return out


def table(rows: list[dict[str, Any]]) -> None:
    """The counts and shares of README.md from a record."""
    for m in ("par", "chain", "full"):
        p = np.array([r[m]["published"]["p"] for r in rows])
        names, passing = (sum(r[m][k] for r in rows) for k in ("null_named", "null_named_and_passes"))
        # p is (1 + count) / (1 + NULLS), so a count of 9 stands for 1 percent.
        print(m, "high peaks", int((p <= 0.01).sum()), int((p <= 0.05).sum()), "noise named", names, passing)
    for m in ("par", "full"):
        for i in range(len(BANDS) - 1):
            band = [r[m]["planted"][i] for r in rows]
            n, covered, named, right, close = (
                sum(b[k] for b in band) for k in ("trials", "covered", "named", "right", "right_within_10_percent")
            )
            shares = (right / n, 1 - right / named, close / n)
            print(m, band[0]["from_days"], n, covered, *(f"{100 * x:.1f}" for x in shares))
        whole = [{"all": {k: sum(b[k] for b in r[m]["planted"]) for k in ("named", "right")}} for r in rows]
        for w in whole:
            w["all"]["named_right"] = w["all"].pop("right")
        share, error = score.wrong(whole, "all")
        print(m, "all", sum(w["all"]["named_right"] for w in whole), f"wrong {100 * share:.2f} +- {100 * error:.2f}")


def compare(folder: Path, rows: list[dict[str, Any]]) -> None:
    """The red noise of the timing files that hold it, less the median of the chain."""
    from pint.models import get_model

    found = []
    for r in rows:
        if r["red_noise_in_par"]:
            par = str(next((folder / "par").glob(f"{r['pulsar']}_*.nb.par")))
            noise = get_model(par, allow_name_mixing=True).components["PLRedNoise"].get_plc_vals()
            chain = r["chain_red_noise"]
            found.append(
                (np.log10(float(noise[0])) - chain["log10_amplitude"], float(noise[1]) - chain["slope"], noise[2])
            )
    x = np.array(found, dtype=float)
    print(
        len(x),
        "timing files; log10 amplitude less the chain: median",
        np.median(x[:, 0]),
        "largest",
        abs(x[:, 0]).max(),
    )
    print("correlation with the change of slope", np.corrcoef(x[:, 0], x[:, 1])[0, 1], "frequencies", set(x[:, 2]))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("release", type=Path, nargs="?")
    parser.add_argument("--table", action="store_true")
    parser.add_argument("--out", type=Path, default=HERE / "period-sets-checks.json")
    parser.add_argument("--only", nargs="+")
    a = parser.parse_args()
    if a.table:
        rows = json.loads(a.out.read_text())["pulsars"]
        table(rows)
        if a.release:
            compare(a.release / "narrowband", rows)
        return
    if a.release is None:
        parser.error("name the folder of the release, or --table")
    folder, items = a.release / "narrowband", []
    for i, r in enumerate(json.loads((HERE / "period-sets-fresh.json").read_text())["pulsars"]):
        par, tim = (str(next((folder / k).glob(f"{r['pulsar']}_*.nb.{k}"))) for k in ("par", "tim"))
        if not a.only or r["pulsar"] in a.only:
            items.append((i, float(r["drop"]), par, tim, str(folder / "noise")))
    rows = parallel.ordered_map(pulsar, items, min_items=2)
    head = {"seed": SEED, "nulls": NULLS, "falls": FALLS, "trials": TRIALS}
    a.out.write_text(json.dumps({**head, "pulsars": rows}, indent=1, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
