"""Both orders of fitting under one bar, and the bar under noise of other shapes, scored by PREDICTIONS-controls.md.

controls.py EPTA --version V --out FILE [--card] [--lock FILE]
controls.py --score FILE...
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
sys.path.insert(0, str(HERE))
import band_scan as bs  # noqa: E402
import joint_scan as js  # noqa: E402
import period_sets as ps  # noqa: E402

import parallel  # noqa: E402
from spectra import band_noise, epta, timing  # noqa: E402

# docs/evidence/anu_qrng/draw-2026-12-31T234233Z.json, index 11.
CONTROL_SEED = 51564
CALIBRATION, DRAWS, TRIALS = 1000, 400, 200
ORDERS = ("joint", "first")
CUT = 300.0  # days
Array = np.ndarray
Law = tuple[float, float]


def both_orders(band: band_noise.BandNoise, laws: js.Laws, vectors: Array, xp: Any) -> tuple[dict[str, Array], Array]:
    """The statistic of each order for the columns of VECTORS, and the best law of each."""
    reading = band.read(vectors)
    together, best = band.joint(reading, laws, xp)
    first = np.empty_like(together)
    for i in np.unique(best):
        at = best == i
        first[:, at] = band.scan(band_noise.Reading(reading.waves[:, at], reading.sines[:, at]), laws[i])
    return {"joint": together, "first": first}, best


def bars(
    band: band_noise.BandNoise, laws: js.Laws, law: Law, rng: np.random.Generator, xp: Any
) -> dict[str, tuple[float, float]]:
    """Drop and least statistic of each order, from the same draws."""
    f = rng.uniform(band.grid[0], band.grid[-1], CALIBRATION)
    waves = bs.planted(band, law, f, rng.uniform(0, 2 * np.pi, CALIBRATION), bs.STRENGTHS[0])
    signal, _ = both_orders(band, laws, waves + band.noise(rng, law, CALIBRATION), xp)
    null, _ = both_orders(band, laws, band.noise(rng, law, CALIBRATION), xp)
    nearest = np.abs(band.grid[:, None] - f).argmin(axis=0)
    out = {}
    for order in ORDERS:
        fall = np.nanmax(signal[order], axis=0) - signal[order][nearest, np.arange(CALIBRATION)]
        drop = float(np.percentile(np.where(np.isfinite(fall), fall, np.inf), ps.LEVEL))
        out[order] = min(1e9, drop), float(np.quantile(np.nanmax(null[order], axis=0), 0.99))
    return out


def shaped(band: band_noise.BandNoise, rng: np.random.Generator, shape: str) -> Array:
    """Noise whose red part is no power law, and a flat one that is."""
    steep, flat = (band_noise.deviations(band.frequencies, band.span, -13.5, s) for s in (5.0, 0.0))
    size = {
        "flat": band_noise.deviations(band.frequencies, band.span, -13.0, 0.0),
        "bent": np.hypot(steep, flat),
        "cut": band_noise.deviations(band.frequencies, band.span, -13.0, 1.0)
        * np.repeat(band.frequencies <= 1 / CUT, 2),
    }[shape]
    waves = np.hstack([timing.quadratures(band.marginal.data.days, f) for f in band.frequencies])
    return np.asarray(
        band.marginal.noise(rng, DRAWS) + waves @ (size[:, None] * rng.standard_normal((len(size), DRAWS)))
    )


def pulsar(item: tuple[int, str, str, str, bool]) -> dict[str, Any]:
    index, release, version, name, card = item
    warnings.simplefilter("ignore")
    import pint.logging

    pint.logging.setup("ERROR")
    data = epta.arrivals(Path(release), name, version, leave_out=("red",))
    rng = np.random.default_rng([CONTROL_SEED, ("DR2new", "DR2full").index(version), index])
    band = band_noise.BandNoise(data)
    laws, xp = band.laws(), js.arrays(card)
    law = laws[int(band.joint(band.read(data.residual[:, None]), laws, xp)[1][0])]
    limits = bars(band, laws, law, rng, xp)
    null, _ = both_orders(band, laws, band.noise(rng, law, DRAWS), xp)

    def named(statistic: dict[str, Array], limits: dict[str, tuple[float, float]], order: str) -> Array:
        drop, least = limits[order]
        return np.asarray(timing.named(statistic[order], drop, least=least))

    rows = []
    for strength in bs.STRENGTHS:
        for kind in ("random", "long"):
            if kind == "random":
                f = rng.uniform(band.grid[0], band.grid[-1], TRIALS)
            else:
                f = 1 / np.exp(rng.uniform(np.log(bs.LONG), np.log(1 / band.grid[0]), TRIALS))
            waves = bs.planted(band, law, f, rng.uniform(0, 2 * np.pi, TRIALS), strength)
            got, _ = both_orders(band, laws, data.residual[:, None] + waves, xp)
            for order in ORDERS:
                name_it = named(got, limits, order)
                near = np.abs(band.grid[np.nanargmax(got[order], axis=0)] - f) <= 1 / band.span
                rows.append(
                    {
                        "order": order,
                        "strength": strength,
                        "kind": kind,
                        "named": int(name_it.sum()),
                        "right": int((name_it & near).sum()),
                    }
                )
    others = []
    for shape in ("flat", "bent", "cut"):
        got, best = both_orders(band, laws, shaped(band, rng, shape), xp)
        usual = laws[int(np.bincount(best).argmax())]
        own = bars(band, laws, usual, rng, xp)
        for order in ORDERS:
            top = np.nanmax(got[order], axis=0)
            others.append(
                {
                    "order": order,
                    "shape": shape,
                    "best_law": list(usual),
                    "least": own[order][1],
                    "over_own": int((top > own[order][1]).sum()),
                    "named_own": int(named(got, own, order).sum()),
                    "over_published": int((top > limits[order][1]).sum()),
                }
            )
    return {
        "pulsar": name,
        "trials": TRIALS,
        "draws": DRAWS,
        "law": list(law),
        "bars": {k: list(v) for k, v in limits.items()},
        "null_named": {order: int(named(null, limits, order).sum()) for order in ORDERS},
        "rows": rows,
        "other_noise": others,
    }


def score(records: dict[str, list[dict[str, Any]]]) -> list[str]:
    lines, right, over = [], {}, {}
    for version, rows in records.items():
        draws = sum(p["draws"] for p in rows)
        false = {o: round(100 * sum(p["null_named"][o] for p in rows) / draws, 2) for o in ORDERS}
        lines.append(f"{version}: percent of noise draws named {false}")
        for strength in bs.STRENGTHS:
            for kind in ("random", "long"):
                cells = []
                for order in ORDERS:
                    one = [{**p, "rows": [r for r in p["rows"] if r["order"] == order]} for p in rows]
                    value, error = bs.rate(one, strength, kind, "right", "trials")
                    wrong, _ = bs.rate(one, strength, kind, "wrong", "named")
                    right[version, strength, kind, order] = value
                    cells.append(f"{order} {value:5.1f} +- {error:.1f} (wrong among names {wrong:.1f})")
                lines.append(f"  {strength:3.0f} {kind:6s} " + ", ".join(cells))
        for shape in ("flat", "bent", "cut"):
            for order in ORDERS:
                pairs = [(p, o) for p in rows for o in p["other_noise"] if (o["shape"], o["order"]) == (shape, order)]
                share = {
                    k: 100 * sum(o[k] for _, o in pairs) / draws for k in ("over_own", "named_own", "over_published")
                }
                over[version, shape, order] = share["over_own"]
                worst = sorted(((100 * o["over_own"] / p["draws"], p["pulsar"]) for p, o in pairs), reverse=True)[:3]
                lines.append(
                    f"  {shape} {order}: "
                    + ", ".join(f"{k} {v:.2f}" for k, v in share.items())
                    + f"; highest {[(n, round(s, 1)) for s, n in worst]}"
                )
    if "DR2full" in records:
        gain = {k: right["DR2full", 60.0, k, "joint"] - right["DR2full", 60.0, k, "first"] for k in ("random", "long")}
        flat = max(v for (_, shape, _), v in over.items() if shape == "flat")
        bent = over["DR2full", "bent", "joint"]
        for name, holds, seen in (
            ("C1", gain["random"] >= 2, gain["random"]),
            ("C2", gain["long"] >= 20, gain["long"]),
            ("C3", flat <= 2, flat),
            ("C4", bent > 2, bent),
        ):
            lines.append(f"{name} {'holds' if holds else 'FAILS'} {seen:.2f}")
    return lines


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("epta", type=Path, nargs="?")
    parser.add_argument("--version", choices=("DR2full", "DR2new"))
    parser.add_argument("--out", type=Path)
    parser.add_argument("--card", action="store_true", help="the matrix products on the one card, pulsar by pulsar")
    parser.add_argument("--lock", type=Path, help="lock file of a shared card, held for one pulsar at a time")
    parser.add_argument("--pilot", action="store_true", help="the one pulsar outside the test, printed alone")
    parser.add_argument("--score", type=Path, nargs="+")
    a = parser.parse_args()
    if a.score:
        read = [json.loads(path.read_text()) for path in a.score]
        print("\n".join(score({r["version"]: r["pulsars"] for r in read})))
        return
    if a.epta is None or a.version is None or (a.out is None and not a.pilot):
        parser.error("EPTA, --version and --out, or --score")
    if a.pilot:
        print(json.dumps(pulsar((999, str(a.epta), a.version, bs.READ, a.card))))
        return
    names = sorted(p.name for p in (a.epta / a.version).iterdir() if p.is_dir() and p.name != bs.READ)
    items = [(i, str(a.epta), a.version, name, a.card) for i, name in enumerate(names)]
    rows = []
    for got in (
        (js.locked(a.lock, pulsar, item) for item in items)
        if a.card
        else parallel.ordered_map(pulsar, items, min_items=2)
    ):
        rows.append(got)
        print(got["pulsar"], flush=True)
    body = ",\n".join(json.dumps(r, allow_nan=False) for r in rows)
    a.out.write_text(f'{{"version": "{a.version}", "pulsars": [\n{body}\n]}}\n')


if __name__ == "__main__":
    main()
