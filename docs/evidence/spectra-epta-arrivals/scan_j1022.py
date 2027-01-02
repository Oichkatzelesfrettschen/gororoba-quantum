"""J1022+1001 in the EPTA release at the periods that NANOGrav leaves open, scored by PREDICTIONS-j1022.md.

scan_j1022.py RELEASE [--nanograv NANOGRAV] --out FILE
scan_j1022.py --score FILE
"""

from __future__ import annotations

import argparse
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
from spectra import epta, timing  # noqa: E402

# docs/evidence/anu_qrng/draw-2026-12-31T234233Z.json, index 7.
SCAN_SEED = 42828
PULSAR = "J1022+1001"
NANOGRAV_SPAN = 2027.4  # days; its resolution sets the windows
NANOGRAV_DAYS = (57028.3, 59055.8)
# Period (d) and amplitude (microseconds) in NANOGrav, which --nanograv reads again.
SEEN = {"196 d": (196.2, 1.991), "31 d": (30.875, 2.373)}
PLANTED_PERIOD, PLANTED_US = 300.0, 4.257
NULLS, TRIALS, BLOCK = 2000, 200, 250


def windows(marginal: timing.Marginal) -> dict[str, Any]:
    out: dict[str, Any] = {}
    days, residual = marginal.data.days, marginal.data.residual[:, None]
    for name, (period, size) in SEEN.items():
        fine = np.linspace(1 / period - 1 / NANOGRAV_SPAN, 1 / period + 1 / NANOGRAV_SPAN, 201)
        near, amplitudes = (x[:, 0] for x in timing.Scan(marginal, fine, floor=ps.FLOOR)(residual))
        i = int(np.nanargmax(near))
        wave = timing.quadratures(days, 1 / period)
        out[name] = {
            "statistic": float(near[i]),
            "period_days": float(1 / fine[i]),
            "amplitude_us": 1e6 * float(amplitudes[i]),
            "steady_signal_would_give": float(np.trace(marginal.inner(wave, wave)) / 2 * (1e-6 * size) ** 2),
        }
    return out


def in_nanograv(release: Path) -> dict[str, Any]:
    """The amplitude and the statistic of the two periods in the file that showed them."""
    folder = release / "narrowband"
    (tim,) = (folder / "tim").glob(f"{PULSAR}_*.nb.tim")
    data = timing.from_pint(*timing.load(folder / "par" / tim.name.replace(".nb.tim", ".nb.par"), tim))
    at = np.array([1 / period for period, _ in SEEN.values()])
    statistic, amplitude = timing.Scan(timing.Marginal(data), at, floor=ps.FLOOR)(data.residual[:, None])
    return {
        name: {"period_days": 1 / f, "statistic": float(s), "amplitude_us": 1e6 * float(a)}
        for name, f, s, a in zip(SEEN, at.tolist(), statistic[:, 0], amplitude[:, 0], strict=True)
    }


def during(data: timing.Arrivals, first: float, last: float) -> timing.Arrivals:
    """The arrivals of these days with the model columns that they still determine."""
    keep = (data.days >= first) & (data.days <= last)
    design, sigma = data.design[keep], data.sigma[keep]
    held = ps.independent(design, sigma)
    names = tuple(data.names[i] for i in held)
    basis = data.basis[keep]
    return timing.Arrivals(data.days[keep], data.residual[keep], sigma, design[:, held], names, basis, data.variance)


def measure(data: timing.Arrivals, rng: np.random.Generator) -> dict[str, Any]:
    marginal = timing.Marginal(data)
    scan = timing.Scan(marginal, timing.frequency_grid(data.days), floor=ps.FLOOR)
    drop = ps.calibrated_drop(scan, rng, marginal)
    draws = [np.nanmax(scan(marginal.noise(rng, BLOCK))[0], axis=0) for _ in range(NULLS // BLOCK)]
    peaks = np.concatenate(draws)
    least = float(np.quantile(peaks, 0.99))
    statistic, amplitude = (x[:, 0] for x in scan(data.residual[:, None]))
    best = int(np.nanargmax(statistic))
    out: dict[str, Any] = {
        "arrivals": len(data.days),
        "span_years": float(np.ptp(data.days)) / timing.YEAR,
        "drop": drop,
        "least": least,
        "published": {
            "statistic": float(statistic[best]),
            "period_days": float(1 / scan.grid[best]),
            "amplitude_us": 1e6 * float(amplitude[best]),
            "p": float((1 + (peaks >= statistic[best]).sum()) / (1 + NULLS)),
            "named": bool(timing.named(statistic[:, None], drop, least=least)[0]),
        },
    }
    out["windows"] = windows(marginal)
    phase = rng.uniform(0, 2 * np.pi, TRIALS)
    waves = timing.quadratures(data.days, 1 / PLANTED_PERIOD) @ np.stack([np.cos(phase), np.sin(phase)])
    planted = data.residual[:, None] + 1e-6 * PLANTED_US * waves
    got = ps.judge(scan, planted, np.full(TRIALS, 1 / PLANTED_PERIOD), drop, least)
    out["planted"] = {
        "trials": TRIALS,
        "named": int(got["named"].sum()),
        "named_right": int((got["named"] & got["right"]).sum()),
        "median_statistic": float(np.median(got["statistic"])),
    }
    return out


def score(record: dict[str, Any]) -> list[str]:
    new, full = record["DR2new"], record["DR2full"]
    lines = [
        f"NANOGrav, {name}: {w['amplitude_us']:.2f} us, statistic {w['statistic']:.1f}"
        for name, w in record.get("NANOGrav", {}).items()
    ]
    for version in (new, full):
        for name, w in version["windows"].items():
            lines.append(
                f"{version['span_years']:5.1f} years, {name}: {w['statistic']:.1f} at {w['period_days']:.2f} d, "
                f"{w['amplitude_us']:.2f} us; a steady signal would give {w['steady_signal_would_give']:.0f}; "
                f"least {version['least']:.1f}"
            )
        lines.append(f"  highest peak {version['published']}; planted {version['planted']}")
    for name, w in record["DR2new, NANOGrav years"]["windows"].items():
        lines.append(
            f"in the years of NANOGrav, {name}: {w['statistic']:.1f}; a steady signal would give "
            f"{w['steady_signal_would_give']:.0f}"
        )
    at = new["windows"]
    for name, holds in (
        ("G1", at["196 d"]["statistic"] < new["least"]),
        ("G2", at["31 d"]["statistic"] < new["least"]),
        ("G3", min(v["planted"]["named_right"] / TRIALS for v in (new, full)) >= 0.95),
        ("G4", not new["published"]["named"]),
    ):
        lines.append(f"{name} {'holds' if holds else 'FAILS'}")
    return lines


def part(item: tuple[str, int, str]) -> tuple[str, dict[str, Any]]:
    """One entry of the record: (name, seed index, folder of the release it reads)."""
    name, index, folder = item
    warnings.simplefilter("ignore")
    import pint.logging

    pint.logging.setup("ERROR")
    if name == "NANOGrav":
        return name, in_nanograv(Path(folder))
    data = epta.arrivals(Path(folder), PULSAR, name.partition(",")[0])
    if name.endswith("years"):
        data = during(data, *NANOGRAV_DAYS)
        return name, {"arrivals": len(data.days), "windows": windows(timing.Marginal(data))}
    return name, measure(data, np.random.default_rng([SCAN_SEED, index]))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("release", type=Path, nargs="?")
    parser.add_argument("--nanograv", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--score", type=Path)
    a = parser.parse_args()
    if a.score:
        print("\n".join(score(json.loads(a.score.read_text()))))
        return
    if a.release is None or a.out is None:
        parser.error("RELEASE and --out, or --score")
    release = str(a.release)
    items = [("DR2new", 0, release), ("DR2full", 1, release), ("DR2new, NANOGrav years", 0, release)]
    if a.nanograv:
        items.append(("NANOGrav", 0, str(a.nanograv)))
    record = dict(parallel.ordered_map(part, items, min_items=2))
    a.out.write_text(json.dumps(record, indent=1, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
