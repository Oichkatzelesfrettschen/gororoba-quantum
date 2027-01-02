"""The period scan with red noise fitted over its whole band, on the EPTA pulsars, scored by PREDICTIONS.md.

    band_scan.py EPTA NANOGRAV --out FILE [--trials N]
    band_scan.py --score FILE

EPTA is the unpacked folder that holds DR2new and noisefiles, NANOGRAV the unpacked 15-year release. Each trial plants a
sinusoid in the published residuals of a pulsar of DR2new, fits the red noise again with the sinusoid in place, as a
search of real data would, and scans. The two NANOGrav pulsars with an open peak are fitted and scanned as published.
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import sys
import warnings
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "spectra-arrival-times"), str(HERE.parents[2] / "gororoba_quantum")]
import period_sets as ps  # noqa: E402

import parallel  # noqa: E402
from spectra import band_noise, epta, timing  # noqa: E402

# docs/evidence/anu_qrng/draw-2026-12-31T234233Z.json, index 9.
BAND_SEED = 34232
READ = "J1022+1001"  # scanned before, so not in the test
STRENGTHS = (60.0, 40.0, 25.0)
OPEN = {"J0023+0923": 53.0, "J1125+7819": 43.0}
CALIBRATION, NULLS, LONG = 2000, 400, 1000.0
Array = np.ndarray


def planted(band: band_noise.BandNoise, law: tuple[float, float], f: Array, phase: Array, strength: float) -> Array:
    """Sinusoids (arrivals, count) whose expected statistic under LAW is STRENGTH, averaged over phase."""
    days = band.marginal.data.days
    angle = 2 * np.pi * np.outer(days - days.mean(), f)
    sines, cosines = np.sin(angle), np.cos(angle)
    each = (band.sizes(sines, law) + band.sizes(cosines, law)) / 2
    return np.asarray((sines * np.cos(phase) + cosines * np.sin(phase)) * np.sqrt(strength / each))


def drop_and_least(
    band: band_noise.BandNoise, law: tuple[float, float], rng: np.random.Generator
) -> tuple[float, float]:
    """The fall of the true period below the peak in 95 percent of signals of 60, and the statistic that 1 percent of
    the noise reaches, both under one law."""
    f = rng.uniform(band.grid[0], band.grid[-1], CALIBRATION)
    waves = planted(band, law, f, rng.uniform(0, 2 * np.pi, CALIBRATION), STRENGTHS[0])
    noise = band.noise(rng, law, CALIBRATION)
    statistic = band.scan(band.read(waves + noise), law)
    nearest = np.abs(band.grid[:, None] - f).argmin(axis=0)
    fall = np.nanmax(statistic, axis=0) - statistic[nearest, np.arange(CALIBRATION)]
    peaks = np.nanmax(band.scan(band.read(band.noise(rng, law, CALIBRATION)), law), axis=0)
    fall = np.where(np.isfinite(fall), fall, np.inf)
    return min(1e9, float(np.percentile(fall, ps.LEVEL))), float(np.quantile(peaks, 0.99))


@dataclasses.dataclass(frozen=True)
class Column:
    """The fit and the scan of one vector, sent to a worker with its noise model."""

    band: band_noise.BandNoise
    drop: float
    least: float

    def __call__(self, one: band_noise.Reading) -> tuple[float, bool, float, tuple[float, float]]:
        law = self.band.fit(one.waves[:, 0])
        statistic = self.band.scan(one, law)
        best = int(np.nanargmax(statistic[:, 0]))
        named = bool(timing.named(statistic, self.drop, least=self.least)[0])
        return float(self.band.grid[best]), named, float(statistic[best, 0]), law


def judge(band: band_noise.BandNoise, residuals: Array, drop: float, least: float) -> dict[str, Array]:
    """Each column with a fit of its own. Inside the pool of pulsars the map runs in the worker that calls it."""
    reading = band.read(residuals)
    columns = [
        band_noise.Reading(reading.waves[:, i : i + 1], reading.sines[:, i : i + 1]) for i in range(residuals.shape[1])
    ]
    got = parallel.ordered_map(Column(band, drop, least), columns)
    return {
        key: np.array(value)
        for key, value in zip(("peak", "named", "top", "laws"), zip(*got, strict=True), strict=True)
    }


def published(band: band_noise.BandNoise, rng: np.random.Generator) -> tuple[dict[str, Any], float, float]:
    residual = band.marginal.data.residual[:, None]
    law = band.fit(band.read(residual).waves[:, 0])
    drop, least = drop_and_least(band, law, rng)
    got = judge(band, residual, drop, least)
    null = judge(band, band.noise(rng, law, NULLS), drop, least)
    top = float(got["top"][0])
    return (
        {
            "law": list(law),
            "drop": drop,
            "least": least,
            "statistic": top,
            "period_days": float(1 / got["peak"][0]),
            "p": float((1 + (null["top"] >= top).sum()) / (1 + NULLS)),
            "named": bool(got["named"][0]),
            "null_over_least": int((null["top"] > least).sum()),
            "null_named": int(null["named"].sum()),
            "nulls": NULLS,
        },
        drop,
        least,
    )


def pulsar(item: tuple[int, int, str, str]) -> dict[str, Any]:
    index, trials, release, name = item
    warnings.simplefilter("ignore")
    import pint.logging

    pint.logging.setup("ERROR")
    data = epta.arrivals(Path(release), name, "DR2new", leave_out=("red",))
    rng = np.random.default_rng([BAND_SEED, index])
    band = band_noise.BandNoise(data)
    as_published, drop, least = published(band, rng)
    law = (as_published["law"][0], as_published["law"][1])
    element, longest = 1 / band.span, 1 / band.grid[0]
    rows = []
    for strength in STRENGTHS:
        for kind in ("random", "long"):
            if kind == "random":
                f = rng.uniform(band.grid[0], band.grid[-1], trials)
            else:
                f = 1 / np.exp(rng.uniform(np.log(LONG), np.log(longest), trials))
            waves = planted(band, law, f, rng.uniform(0, 2 * np.pi, trials), strength)
            got = judge(band, data.residual[:, None] + waves, drop, least)
            near = np.abs(got["peak"] - f) <= element
            close = np.abs(f / got["peak"] - 1) <= 0.1
            rows.append(
                {
                    "strength": strength,
                    "kind": kind,
                    "named": int(got["named"].sum()),
                    "right": int((got["named"] & near).sum()),
                    "right_within_10_percent": int((got["named"] & close).sum()),
                    "median_statistic": float(np.median(got["top"])),
                    "median_law": [float(x) for x in np.median(got["laws"], axis=0)],
                }
            )
    return {
        "pulsar": name,
        "arrivals": len(data.days),
        "span_years": band.span / timing.YEAR,
        "trials": trials,
        "published": as_published,
        "rows": rows,
    }


def nanograv_band(release: Path, name: str) -> band_noise.BandNoise:
    """One pulsar of NANOGrav with its noise but for the red part."""
    folder = release / "narrowband"
    (tim,) = (folder / "tim").glob(f"{name}_*.nb.tim")
    model, toas = timing.load(folder / "par" / tim.name.replace(".nb.tim", ".nb.par"), tim)
    if "PLRedNoise" in model.components:
        model.remove_component("PLRedNoise")
    return band_noise.BandNoise(timing.from_pint(model, toas))


def nanograv(item: tuple[int, str, str]) -> dict[str, Any]:
    index, release, name = item
    warnings.simplefilter("ignore")
    import pint.logging

    pint.logging.setup("ERROR")
    band = nanograv_band(Path(release), name)
    got, _, _ = published(band, np.random.default_rng([BAND_SEED, 1000 + index]))
    return {"pulsar": name, "span_years": band.span / timing.YEAR, "peak_before_days": OPEN[name], "published": got}


def rate(rows: list[dict[str, Any]], strength: float, kind: str, top: str, base: str) -> tuple[float, float]:
    """Percent, and its leave-one-pulsar-out error. TOP and BASE are keys, "wrong" and "trials"."""

    def value(p: dict[str, Any], key: str) -> float:
        (r,) = [r for r in p["rows"] if (r["strength"], r["kind"]) == (strength, kind)]
        return float(p["trials"] if key == "trials" else r["named"] - r["right"] if key == "wrong" else r[key])

    a, b = (np.array([value(p, key) for p in rows]) for key in (top, base))
    if (b.sum() - b).min() <= 0:
        return float("nan"), float("nan")
    without = (a.sum() - a) / (b.sum() - b)
    n = len(rows)
    return 100 * a.sum() / b.sum(), 100 * float(np.sqrt((n - 1) / n * ((without - without.mean()) ** 2).sum()))


def score(record: dict[str, Any]) -> list[str]:
    rows = record["epta"]
    lines = []
    for strength in STRENGTHS:
        for kind in ("random", "long"):
            cells = [
                f"{name} {m:5.1f} +- {e:3.1f}"
                for name, top, base in (
                    ("named", "named", "trials"),
                    ("rightly", "right", "trials"),
                    ("wrong among names", "wrong", "named"),
                    ("within 10 percent", "right_within_10_percent", "trials"),
                )
                for m, e in [rate(rows, strength, kind, top, base)]
            ]
            lines.append(f"{strength:3.0f} {kind:7}" + ", ".join(cells))
    shown = [p["published"] for p in rows]
    false = 100 * sum(s["null_named"] for s in shown) / sum(s["nulls"] for s in shown)
    over = 100 * sum(s["null_over_least"] for s in shown) / sum(s["nulls"] for s in shown)
    passing = [(p["pulsar"], round(p["published"]["period_days"], 1)) for p in rows if p["published"]["p"] <= 0.01]
    lines.append(
        f"noise over the least statistic {over:.2f} percent, named {false:.2f}; published at 1 percent: {passing}"
    )
    for p in record["nanograv"]:
        s = p["published"]
        lines.append(f"{p['pulsar']} {s['statistic']:.1f} at {s['period_days']:.1f} d, p {s['p']:.4f}, law {s['law']}")
    strong, weak = (rate(rows, x, "random", "wrong", "named")[0] for x in (STRENGTHS[0], STRENGTHS[-1]))
    right = rate(rows, STRENGTHS[0], "random", "right", "trials")[0]
    long = rate(rows, STRENGTHS[0], "long", "right_within_10_percent", "trials")[0]
    for name, holds, seen in (
        ("B1", right >= 90, f"{right:.1f}"),
        ("B2", strong <= 5, f"{strong:.1f}"),
        ("B3", weak <= 10, f"{weak:.1f}"),
        ("B4", false <= 2, f"{false:.2f}"),
        ("B5", len(passing) <= 2, str(len(passing))),
        ("B6", long < 75, f"{long:.1f}"),
        ("B7", all(p["published"]["p"] <= 0.01 for p in record["nanograv"]), ""),
    ):
        lines.append(f"{name} {'holds' if holds else 'FAILS'} {seen}")
    return lines


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("epta", type=Path, nargs="?")
    parser.add_argument("nanograv", type=Path, nargs="?")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--trials", type=int, default=200)
    parser.add_argument("--score", type=Path)
    a = parser.parse_args()
    if a.score:
        print("\n".join(score(json.loads(a.score.read_text()))))
        return
    if a.epta is None or a.nanograv is None or a.out is None:
        parser.error("EPTA, NANOGRAV and --out, or --score")
    names = sorted(p.name for p in (a.epta / "DR2new").iterdir() if p.is_dir() and p.name != READ)
    both: dict[str, list[dict[str, Any]]] = {"epta": [], "nanograv": []}
    for two in parallel.ordered_map(nanograv, [(i, str(a.nanograv), n) for i, n in enumerate(OPEN)], min_items=2):
        both["nanograv"].append(two)
    items = [(i, a.trials, str(a.epta), n) for i, n in enumerate(names)]
    for row in parallel.ordered_map(pulsar, items, min_items=2):
        both["epta"].append(row)
        print(row["pulsar"], flush=True)
    lines = {k: ",\n".join(json.dumps(r, allow_nan=False) for r in v) for k, v in both.items()}
    a.out.write_text("{" + ",\n".join(f'"{k}": [\n{v}\n]' for k, v in lines.items()) + "}\n")


if __name__ == "__main__":
    main()
