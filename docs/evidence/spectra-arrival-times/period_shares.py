"""How often the period scan names a wrong period, against the share of a sinusoid that the timing fit leaves.

    period_shares.py RELEASE --out FILE [--trials N]
    period_shares.py --score FILE

PREDICTIONS-period-shares.md beside this file states the rules. The share is the least part of a sinusoid's weight, over
its phases, that stays after the timing parameters are fitted with white errors, divided by its median over the band:
a fit that takes the dispersion of every epoch anew takes most of any sinusoid. For twelve pulsars, sinusoids at
periods of each range of shares go into fresh draws of the pulsar's noise model, at two strengths: "left" gives a
statistic of 60 after the fit, "emitted" gives 60 before it, so the fit takes its part. Three answers are judged: the
highest peak, the highest peak over the least statistic that 1 percent of pure noise reaches, and the name of
period_sets.py.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import warnings
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np
from scipy.linalg import cho_solve

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "gororoba_quantum")]
import period_sets as ps  # noqa: E402

import parallel  # noqa: E402
from spectra import timing  # noqa: E402

SHARE_SEED = 32735
EDGES = (0.0, 0.05, 0.1, 0.2, 0.4, 0.6, 0.8, 0.9, 1.0)
PULSARS = 12
NULLS = 2000
CANDIDATES = 4000
BLOCK = 250
ANSWERS = ("peak", "detected", "named")
STRENGTHS = ("left", "emitted")
Array = np.ndarray


def fitted(data: timing.Arrivals) -> timing.Marginal:
    """The timing parameters alone, with white errors."""
    return timing.Marginal(replace(data, basis=data.basis[:, :0], variance=data.variance[:0]))


def shares(marginal: timing.Marginal, frequencies: Array) -> Array:
    return np.concatenate([timing.Scan(marginal, part).kept for part in np.array_split(frequencies, 20)])


def candidates(data: timing.Arrivals, rng: np.random.Generator) -> Array:
    """Frequencies even over the scanned band, and as many close to what a timing fit absorbs: the year, its half, and
    the long periods."""
    span = float(np.ptp(data.days))
    low, high, year = 1 / span, 1 / 30.0, 1 / timing.YEAR
    lines = np.array([low + 0.5 / span, year, 2 * year])
    near = rng.choice(lines, CANDIDATES) + rng.uniform(-1, 1, CANDIDATES) * 1.5 / span
    both = np.concatenate([rng.uniform(low, high, CANDIDATES), near])
    return both[(both >= low) & (both <= high)]


def small_shares(fit: timing.Marginal, common: float) -> list[list[float]]:
    """[shortest period (d), longest, count] of each run of neighbors with a share under the first edge, on an even grid
    of 2,000 frequencies."""
    days = fit.data.days
    f = np.linspace(1 / float(np.ptp(days)), 1 / 30.0, 2000)
    low = np.flatnonzero(shares(fit, f) / common < EDGES[1])
    runs = np.split(low, np.flatnonzero(np.diff(low) > 1) + 1) if len(low) else []
    return [[round(float(1 / f[r[-1]]), 2), round(float(1 / f[r[0]]), 2), len(r)] for r in runs]


def planted(marginal: timing.Marginal, offset: timing.Marginal, f: Array, phase: Array) -> dict[str, Array]:
    """Sinusoids (arrivals, count) with a mean statistic of 60 after the fit, and with 60 where the same noise and only
    an offset are fitted."""
    days = marginal.data.days
    angle = 2 * np.pi * np.outer(days - days.mean(), f)
    sines, cosines = np.sin(angle), np.cos(angle)
    unit = sines * np.cos(phase) + cosines * np.sin(phase)
    out = {}
    for name, model in (("left", marginal), ("emitted", offset)):
        kept = np.zeros(len(f))
        for wave in (sines, cosines):
            white, held = model.residue(wave)
            kept += (white**2).sum(axis=0) - (held * cho_solve(model.factor, held)).sum(axis=0)
        out[name] = unit * np.sqrt(ps.EXPECTED / (kept / 2))
    return out


def pulsar(item: tuple[int, int, float, str, str]) -> dict[str, Any]:
    index, trials, drop, par, tim = item
    warnings.simplefilter("ignore")
    import pint.logging

    pint.logging.setup("ERROR")
    model, toas = timing.load(Path(par), Path(tim))
    data = timing.from_pint(model, toas)
    orbit = float(model.pb()[0].to_value("d")) if model.is_binary else None
    rng = np.random.default_rng([SHARE_SEED, index])
    marginal, fit = timing.Marginal(data), fitted(data)
    offset = timing.Marginal(replace(data, design=np.ones((len(data.days), 1)), names=("offset",)))
    scan = timing.Scan(marginal, timing.frequency_grid(data.days), floor=ps.FLOOR)
    element = 1.0 / float(np.ptp(data.days))
    highest = np.concatenate([np.nanmax(scan(marginal.noise(rng, BLOCK))[0], axis=0) for _ in range(NULLS // BLOCK)])
    least = float(np.quantile(highest, 0.99))
    f = candidates(data, rng)
    common = float(np.median(shares(fit, rng.uniform(scan.grid[0], scan.grid[-1], CANDIDATES // 4))))
    share = shares(fit, f) / common
    bins = np.digitize(share, EDGES[1:-1])
    rows = []
    for b in range(len(EDGES) - 1):
        places = np.flatnonzero(bins == b)
        if len(places) == 0:
            continue
        chosen = rng.choice(places, trials)
        waves = planted(marginal, offset, f[chosen], rng.uniform(0, 2 * np.pi, trials))
        noise = marginal.noise(rng, trials)
        for strength, wave in waves.items():
            statistic = scan(wave + noise)[0]
            top = np.nanmax(statistic, axis=0)
            right = np.abs(scan.grid[np.nanargmax(statistic, axis=0)] - f[chosen]) <= element
            given = {
                "peak": np.ones(trials, dtype=bool),
                "detected": top > least,
                "named": timing.named(statistic, drop, least=least),
            }
            rows.append(
                {
                    "share_from": EDGES[b],
                    "strength": strength,
                    "periods": len(places),
                    "median_share": float(np.median(share[chosen])),
                    "median_period": float(np.median(1 / f[chosen])),
                    "median_statistic": float(np.median(top)),
                    "median_amplitude_us": float(np.median(1e6 * np.sqrt(2 * (wave**2).mean(axis=0)))),
                    **{name: [int(yes.sum()), int((yes & ~right).sum())] for name, yes in given.items()},
                }
            )
    return {
        "pulsar": Path(par).name.split("_")[0],
        "arrivals": len(data.days),
        "span_years": float(np.ptp(data.days)) / timing.YEAR,
        "drop": drop,
        "least": least,
        "common_share": common,
        "orbit_days": orbit,
        "small_shares": small_shares(fit, common),
        "trials": trials,
        "rows": rows,
    }


def rate(
    record: dict[str, Any], strength: str, answer: str, low: float, of: str = "trials"
) -> tuple[float, float, int]:
    """Percent of wrong periods of one range of shares, its leave-one-pulsar-out error, and the pulsars counted.

    OF is "trials" or "given", the trials with an answer. The mean weighs pulsars by what it divides by.
    """
    pairs = []
    for p in record["pulsars"]:
        for r in p["rows"]:
            if (r["strength"], r["share_from"]) == (strength, low):
                given, wrong = r[answer]
                pairs.append((wrong, p["trials"] if of == "trials" else given))
    wrong, base = np.array(pairs, dtype=float).T
    n, total = len(pairs), base.sum()
    if n < 2 or not (total - base > 0).all():
        return float("nan"), float("nan"), n
    without = (wrong.sum() - wrong) / (total - base)
    spread = np.sqrt((n - 1) / n * ((without - without.mean()) ** 2).sum())
    return 100 * wrong.sum() / total, 100 * float(spread), n


def score(record: dict[str, Any]) -> list[str]:
    """The table, and one line for each prediction."""
    lines = []
    for strength in STRENGTHS:
        for answer, of in (("peak", "trials"), ("detected", "given"), ("named", "given"), ("named", "trials")):
            cells = [rate(record, strength, answer, low, of) for low in EDGES[:-1]]
            lines.append(f"{strength:8}{answer:9}wrong of {of:7}" + "".join(f"{m:7.1f}+-{e:4.1f}" for m, e, _ in cells))
        given, wrong = (
            [
                sum(
                    r["named"][i]
                    for p in record["pulsars"]
                    for r in p["rows"]
                    if r["strength"] == strength and r["share_from"] == low
                )
                for low in EDGES[:-1]
            ]
            for i in (0, 1)
        )
        lines.append(f"{strength:8}{'named':9}{'given':16}" + "".join(f"{n:13}" for n in given))
        lines.append(f"{strength:8}{'named':9}{'wrong':16}" + "".join(f"{n:13}" for n in wrong))
    year = timing.YEAR
    for p in record["pulsars"]:
        orbit = p["orbit_days"] or float("nan")
        lines.append(
            f"{p['pulsar']:11} span {p['span_years'] * year:6.0f} d, orbit {orbit:7.2f} d, small shares (d): "
            + ", ".join(f"{a:g} to {b:g}" for a, b, _ in p["small_shares"])
        )
    upper = [low for low in EDGES[:-1] if low >= 0.1]
    left = [rate(record, "left", "named", low, "given")[0] for low in upper]
    silent = [rate(record, "emitted", "named", low)[0] for low in EDGES[:-1]]
    bare = rate(record, "emitted", "peak", EDGES[0])[0]
    low_left, high_left = (rate(record, "left", "named", low, "given")[0] for low in (EDGES[0], EDGES[-2]))
    if not np.isfinite([*left, *silent, bare, low_left, high_left]).all():
        raise ValueError("a range has too few names to be scored")
    for name, holds, seen in (
        ("T1", max(left) <= 5, f"{max(left):.1f}"),
        ("T2", max(silent) <= 5, f"{max(silent):.1f}"),
        ("T3", bare >= 50, f"{bare:.1f}"),
        ("T4", low_left > high_left, f"{low_left:.1f} against {high_left:.1f}"),
    ):
        lines.append(f"{name} {'holds' if holds else 'FAILS'} {seen}")
    return lines


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("release", type=Path, nargs="?")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--trials", type=int, default=500)
    parser.add_argument("--score", type=Path)
    a = parser.parse_args()
    if a.score:
        print("\n".join(score(json.loads(a.score.read_text()))))
        return
    if a.release is None or a.out is None:
        parser.error("RELEASE and --out, or --score")
    held = json.loads((HERE / "period-sets-fresh.json").read_text())["pulsars"]
    held = [r for r in held if re.fullmatch(r"[BJ]\d+[+-]\d+", r["pulsar"])][: 3 * PULSARS : 3]
    folder = a.release / "narrowband"
    items = []
    for i, r in enumerate(held):
        (tim,) = (folder / "tim").glob(f"{r['pulsar']}_*.nb.tim")
        items.append((i, a.trials, r["drop"], str(folder / "par" / tim.name.replace(".nb.tim", ".nb.par")), str(tim)))
    rows = []
    for row in parallel.ordered_map(pulsar, items, min_items=2):
        rows.append(row)
        print(row["pulsar"], f"least {row['least']:.1f}", len(row["rows"]), flush=True)
    lines = ",\n".join(json.dumps(r, allow_nan=False) for r in rows)
    a.out.write_text(f'{{"expected": {ps.EXPECTED}, "edges": {json.dumps(EDGES)}, "pulsars": [\n{lines}\n]}}\n')


if __name__ == "__main__":
    main()
