"""The period scan that fits red noise and a sinusoid together, on DR2full, scored by PREDICTIONS-joint.md.

joint_scan.py EPTA NANOGRAV --out FILE [--version V] [--trials N] [--card] [--pilot]
joint_scan.py --score FILE
"""

from __future__ import annotations

import argparse
import fcntl
import json
import sys
import warnings
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import band_scan as bs  # noqa: E402
import period_sets as ps  # noqa: E402

import parallel  # noqa: E402
from spectra import band_noise, epta, timing  # noqa: E402

# docs/evidence/anu_qrng/draw-2026-12-31T234233Z.json, index 10.
JOINT_SEED = 61300
CALIBRATION, NULLS = 1000, 1000
Array = np.ndarray
Laws = list[tuple[float, float]]


def arrays(card: bool) -> Any:
    """NumPy, or CuPy on the card. A shared card needs --lock."""
    if not card:
        return np
    import cupy

    return cupy


def drop_and_least(
    band: band_noise.BandNoise, laws: Laws, law: tuple[float, float], rng: np.random.Generator, xp: Any
) -> tuple[float, float]:
    """As in band_scan.py, with law and sinusoid fitted in every draw."""
    f = rng.uniform(band.grid[0], band.grid[-1], CALIBRATION)
    waves = bs.planted(band, law, f, rng.uniform(0, 2 * np.pi, CALIBRATION), bs.STRENGTHS[0])
    statistic, _ = band.joint(band.read(waves + band.noise(rng, law, CALIBRATION)), laws, xp)
    nearest = np.abs(band.grid[:, None] - f).argmin(axis=0)
    fall = np.nanmax(statistic, axis=0) - statistic[nearest, np.arange(CALIBRATION)]
    null, _ = band.joint(band.read(band.noise(rng, law, CALIBRATION)), laws, xp)
    fall = np.where(np.isfinite(fall), fall, np.inf)
    return min(1e9, float(np.percentile(fall, ps.LEVEL))), float(np.quantile(np.nanmax(null, axis=0), 0.99))


def judge(
    band: band_noise.BandNoise, laws: Laws, residuals: Array, drop: float, least: float, xp: Any
) -> dict[str, Array]:
    statistic, _ = band.joint(band.read(residuals), laws, xp)
    return {
        "peak": band.grid[np.nanargmax(statistic, axis=0)],
        "top": np.nanmax(statistic, axis=0),
        "named": timing.named(statistic, drop, least=least),
    }


def published(
    band: band_noise.BandNoise, laws: Laws, rng: np.random.Generator, xp: Any
) -> tuple[dict[str, Any], tuple[float, float]]:
    residual = band.marginal.data.residual[:, None]
    law = laws[int(band.joint(band.read(residual), laws, xp)[1][0])]
    drop, least = drop_and_least(band, laws, law, rng, xp)
    got = judge(band, laws, residual, drop, least, xp)
    null = judge(band, laws, band.noise(rng, law, NULLS), drop, least, xp)
    top = float(got["top"][0])
    record = {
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
    }
    return record, law


def pulsar(item: tuple[int, int, str, str, str, bool]) -> dict[str, Any]:
    index, trials, release, version, name, card = item
    warnings.simplefilter("ignore")
    import pint.logging

    pint.logging.setup("ERROR")
    data = epta.arrivals(Path(release), name, version, leave_out=("red",))
    rng = np.random.default_rng([JOINT_SEED, index])
    band = band_noise.BandNoise(data)
    laws, xp = band.laws(), arrays(card)
    as_published, law = published(band, laws, rng, xp)
    drop, least = as_published["drop"], as_published["least"]
    rows = []
    for strength in bs.STRENGTHS:
        for kind in ("random", "long"):
            if kind == "random":
                f = rng.uniform(band.grid[0], band.grid[-1], trials)
            else:
                f = 1 / np.exp(rng.uniform(np.log(bs.LONG), np.log(1 / band.grid[0]), trials))
            waves = bs.planted(band, law, f, rng.uniform(0, 2 * np.pi, trials), strength)
            got = judge(band, laws, data.residual[:, None] + waves, drop, least, xp)
            near = np.abs(got["peak"] - f) <= 1 / band.span
            rows.append(
                {
                    "strength": strength,
                    "kind": kind,
                    "named": int(got["named"].sum()),
                    "right": int((got["named"] & near).sum()),
                    "over_least": int((got["top"] >= least).sum()),
                    "median_statistic": float(np.median(got["top"])),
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


def locked(lock: Path | None, work: Callable[[Any], dict[str, Any]], item: Any) -> dict[str, Any]:
    """WORK on one pulsar, with a card that other programs share through LOCK."""
    if lock is None:
        return work(item)
    with lock.open("a") as held:
        fcntl.flock(held, fcntl.LOCK_EX)
        return work(item)


def nanograv(item: tuple[int, str, str, bool]) -> dict[str, Any]:
    index, release, name, card = item
    warnings.simplefilter("ignore")
    import pint.logging

    pint.logging.setup("ERROR")
    band = bs.nanograv_band(Path(release), name)
    got, _ = published(band, band.laws(), np.random.default_rng([JOINT_SEED, 1000 + index]), arrays(card))
    return {"pulsar": name, "peak_before_days": bs.OPEN[name], "published": got}


def score(record: dict[str, Any]) -> list[str]:
    rows = record["epta"]
    lines, found = [], {}
    for strength in bs.STRENGTHS:
        for kind in ("random", "long"):
            pairs = {
                "named": bs.rate(rows, strength, kind, "named", "trials"),
                "rightly": bs.rate(rows, strength, kind, "right", "trials"),
                "wrong among names": bs.rate(rows, strength, kind, "wrong", "named"),
                "over the least": bs.rate(rows, strength, kind, "over_least", "trials"),
            }
            found[strength, kind] = {k: v[0] for k, v in pairs.items()}
            lines.append(
                f"{strength:3.0f} {kind:6s} " + ", ".join(f"{k} {v:5.1f} +- {e:.1f}" for k, (v, e) in pairs.items())
            )
    nulls = sum(p["published"]["nulls"] for p in rows)
    over = 100 * sum(p["published"]["null_over_least"] for p in rows) / nulls
    passing = [p["pulsar"] for p in rows if p["published"]["p"] <= 0.01]
    lines.append(f"noise over the least statistic {over:.2f} percent; published at 1 percent: {passing}")
    for p in record["nanograv"]:
        g = p["published"]
        lines.append(f"{p['pulsar']} {g['statistic']:.1f} at {g['period_days']:.1f} d, p {g['p']:.4f}")
    checks = {
        "K1": (found[60.0, "random"]["rightly"] >= 90, found[60.0, "random"]["rightly"]),
        "K2": (found[25.0, "random"]["wrong among names"] <= 5, found[25.0, "random"]["wrong among names"]),
        "K3": (found[60.0, "long"]["rightly"] >= 25, found[60.0, "long"]["rightly"]),
        "K4": (found[60.0, "long"]["wrong among names"] <= 10, found[60.0, "long"]["wrong among names"]),
        "K5": (len(passing) <= 2, len(passing)),
    }
    return [*lines, *(f"{k} {'holds' if ok else 'FAILS'} {value:.3g}" for k, (ok, value) in checks.items())]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("epta", type=Path, nargs="?")
    parser.add_argument("nanograv", type=Path, nargs="?")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--version", choices=("DR2full", "DR2new"), default="DR2full")
    parser.add_argument("--trials", type=int, default=200)
    parser.add_argument("--card", action="store_true", help="the matrix products on the one card, pulsar by pulsar")
    parser.add_argument("--lock", type=Path, help="lock file of a shared card, held for one pulsar at a time")
    parser.add_argument("--pilot", action="store_true", help="the one pulsar outside the test, printed alone")
    parser.add_argument("--score", type=Path)
    a = parser.parse_args()
    if a.score:
        print("\n".join(score(json.loads(a.score.read_text()))))
        return
    if a.epta is None or (not a.pilot and (a.nanograv is None or a.out is None)):
        parser.error("EPTA, NANOGRAV and --out, or --score")
    if a.pilot:
        print(json.dumps(pulsar((999, a.trials, str(a.epta), a.version, bs.READ, a.card)), indent=1))
        return
    names = sorted(p.name for p in (a.epta / a.version).iterdir() if p.is_dir() and p.name != bs.READ)
    items = [(i, a.trials, str(a.epta), a.version, name, a.card) for i, name in enumerate(names)]
    record: dict[str, Any] = {"epta": []}
    for got in (locked(a.lock, pulsar, item) for item in items) if a.card else parallel.ordered_map(pulsar, items):
        record["epta"].append(got)
        print(got["pulsar"], flush=True)
    record["nanograv"] = [
        locked(a.lock, nanograv, (i, str(a.nanograv), name, a.card)) for i, name in enumerate(bs.OPEN)
    ]
    a.out.write_text(json.dumps(record, indent=1, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
