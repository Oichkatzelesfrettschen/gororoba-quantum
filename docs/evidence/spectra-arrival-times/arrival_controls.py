"""Plant signals in the arrival times of ten NANOGrav pulsars and read them back with the layered analyzer.

    arrival_controls.py RELEASE --out FILE [--count N] [--second]

RELEASE is the folder NANOGrav15yr_PulsarTiming_v2.1.0. PREDICTIONS.md beside this file states the thresholds.
--second takes the ten pulsars after the first ten.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import sys
import warnings
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "gororoba_quantum")]
from gororoba_quantum.spectra import timing  # noqa: E402

import parallel  # noqa: E402

DRAWS = 500
CONTROL_SEED = 25937
LEVEL = 99.0
EXPECTED = 60.0
PERIODS = {"other_model": 300.0, "one_year": timing.YEAR}
SHIFT = 10.0
LOADED = ("J0931-1902", "J1453+1902", "J2033+1734")  # read while the module was written
MOTION = ("PMRA", "PMDEC", "PMELONG", "PMELAT")


def pulsar(item: tuple[int, str, str]) -> dict[str, Any]:
    index, par, tim = item
    warnings.simplefilter("ignore")
    import pint.logging

    pint.logging.setup("ERROR")
    import astropy.units as u
    from astropy.time import TimeDelta
    from pint.fitter import GLSFitter

    model, toas = timing.load(Path(par), Path(tim))
    data = timing.from_pint(model, toas)
    marginal = timing.Marginal(data)
    shift, error = marginal.parameters()

    fitter = GLSFitter(toas, copy.deepcopy(model))
    fitter.fit_toas(maxiter=1)
    gaps = {}
    for name, per, s, e in zip(data.names, model.designmatrix(toas)[2], shift, error, strict=True):
        if name == "Offset":
            continue
        unit = u.s / per
        change = (getattr(fitter.model, name).quantity - getattr(model, name).quantity).to_value(unit)
        deviation = getattr(fitter.model, name).uncertainty.to_value(unit)
        gaps[name] = [float(s), float(change), float(e), float(deviation)]
    grid = timing.frequency_grid(data.days)
    scan = timing.Scan(marginal, grid)
    rng = np.random.default_rng([CONTROL_SEED, index])
    peaks = np.nanmax(scan(marginal.noise(rng, 2 * DRAWS))[0], axis=0)
    limit = float(np.percentile(peaks[:DRAWS], LEVEL))

    def read(residual: np.ndarray) -> dict[str, float]:
        statistic, amplitude = (x[:, 0] for x in scan(residual[:, None]))
        k = int(np.nanargmax(statistic))
        return {"statistic": float(statistic[k]), "frequency": float(grid[k]), "amplitude_s": float(amplitude[k])}

    out: dict[str, Any] = {
        "pulsar": Path(par).name.split("_")[0],
        "sha256": {Path(p).name: hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in (par, tim)},
        "arrivals": len(data.days),
        "span_d": float(np.ptp(data.days)),
        "frequencies": len(grid),
        "periods_refused_d": [float(1 / f) for f in grid[~scan.usable]],
        "fit": gaps,
        "threshold": limit,
        "false_alarm": float((peaks[DRAWS:] > limit).mean()),
        "published": read(data.residual),
    }
    moved = copy.deepcopy(model)
    names = [n for n in ("F1", *MOTION) if n in data.names]
    step = {}
    for name in names:
        parameter = getattr(moved, name)
        step[name] = SHIFT * getattr(fitter.model, name).uncertainty_value
        parameter.value = parameter.value + step[name]
    other = timing.from_pint(moved, toas)
    back, _ = marginal.parameters(other.residual)
    where = [data.names.index(n) for n in names]
    out["own_model"] = {
        "bias_in_errors": {
            n: float((back[i] - shift[i] + step[n]) / error[i]) for n, i in zip(names, where, strict=True)
        },
        **read(other.residual),
    }
    strength = marginal.inner(*(2 * [timing.quadratures(data.days, 1 / PERIODS["other_model"])]))
    planted = float(np.sqrt(EXPECTED / (np.trace(strength) / 2)))
    for label, period in PERIODS.items():
        phase = rng.uniform(0, 2 * np.pi)
        delay = planted * (timing.quadratures(data.days, 1 / period) @ [np.cos(phase), np.sin(phase)])
        late = copy.deepcopy(toas)
        late.adjust_TOAs(TimeDelta(delay * u.s))
        residual = timing.from_pint(model, late).residual
        found = read(residual)
        element = 1 / out["span_d"]
        known = timing.Scan(marginal, np.array([1 / period]), floor=1e-9)
        found.update(period_d=period, planted_s=planted, ratio=found["amplitude_s"] / planted)
        found["share_left"] = float(known.kept[0])
        found["ratio_at_period"] = float(known(residual[:, None])[1][0, 0]) / planted if known.usable[0] else None
        found["recovered"] = bool(found["statistic"] > limit and abs(found["frequency"] - 1 / period) <= element)
        out[label] = found
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("release", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--count", type=int, default=10)
    parser.add_argument("--second", action="store_true")
    a = parser.parse_args()
    folder = a.release / "narrowband"
    tims = sorted((folder / "tim").glob("*.nb.tim"), key=lambda p: (p.stat().st_size, p.name))
    pairs = [(tim, folder / "par" / tim.name.replace(".nb.tim", ".nb.par")) for tim in tims]
    held = [(tim, par) for tim, par in pairs if par.exists()]
    start = 0
    if a.second:
        held, start = [(t, p) for t, p in held[10:] if not t.name.startswith(LOADED)], 10
    items = [(start + i, str(par), str(tim)) for i, (tim, par) in enumerate(held[: a.count])]
    rows = list(parallel.ordered_map(pulsar, items, min_items=2))
    record = {"level_percent": LEVEL, "draws": DRAWS, "pulsars": rows}
    a.out.write_text(json.dumps(record, indent=1, allow_nan=False) + "\n")
    for r in rows:
        fits = r["fit"].values()
        worst = max(abs(s - c) / e for s, c, e, _ in fits), max(abs(p / e - 1) for *_, e, p in fits)
        passed = r["published"]["statistic"] > r["threshold"]
        flags = [passed, r["other_model"]["recovered"], r["one_year"]["recovered"]]
        bias = max(abs(b) for b in r["own_model"]["bias_in_errors"].values())
        head = [r["pulsar"], r["arrivals"], *(f"{w:.4f}" for w in worst)]
        print(*head, "false alarms", r["false_alarm"], "own", f"{bias:.3f}", flags)


if __name__ == "__main__":
    main()
