"""Planted line spectra and reflectance spectra: coverage of the stated errors and the planted defects.

"$PYTHON" docs/evidence/spectra-record-types/record_types.py --out docs/evidence/spectra-record-types/record.json
"$PYTHON" docs/evidence/spectra-record-types/record_types.py --check docs/evidence/spectra-record-types/record.json
"""

from __future__ import annotations

import argparse
import json
import sys
from functools import partial
from pathlib import Path
from typing import Any

import numpy as np
from astropy import units as u
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

from parallel import ordered_map  # noqa: E402
from spectra import counts, reflectance  # noqa: E402

# Value 1 of docs/evidence/anu_qrng/draw-2026-12-28T183353Z.json.
ACCEPTANCE_SEED = 47025
TRIALS = 500

EXPOSURE = 10000.0  # s
EDGES = np.linspace(5.0, 8.0, 61)  # keV
ENERGY, SIGMA = 6.4, 0.15  # keV
CONTINUUM = 8e-3  # counts/s/keV
FLUX = 6e-3  # counts/s
SCALE, WRONG_SCALE = 0.2, 0.4
BACKGROUND_FLAT, BACKGROUND_BUMP = 2.0, 60.0  # source-region counts: per channel, and in the Gaussian bump

WAVE = np.arange(4400.0, 9201.0, 50.0)  # Angstrom
NORM, WRONG_NORM = 5500.0, 7000.0
SLOPE = 15.0  # percent per 1000 Angstrom
DEPTH, CENTER, WIDTH = 0.05, 7000.0, 500.0
NOISE = 0.01
SLOPE_RANGES = ((4400.0, 5500.0), (8500.0, 9200.0))
ANALOG_TEMPERATURE = 5772.0  # K


def planted_counts(seed: int, trials: int) -> list[tuple[np.ndarray, np.ndarray]]:
    """Source-region and background-region counts of each trial."""
    low, high = EDGES[:-1], EDGES[1:]
    flat = counts.CountSpectrum(np.zeros(60, dtype=int), low, high, EXPOSURE, None, None)
    source = counts.model_counts(flat, np.array([ENERGY, FLUX, CONTINUUM, 0.0]), SIGMA, 6.5)
    bump = counts.model_counts(flat, np.array([ENERGY, BACKGROUND_BUMP / EXPOSURE, 0.0, 0.0]), SIGMA, 6.5)
    in_source = BACKGROUND_FLAT + bump
    rng = np.random.default_rng([seed, 1])
    on = rng.poisson(source + in_source, (trials, 60))
    off = rng.poisson(in_source / SCALE, (trials, 60))
    return list(zip(on, off, strict=True))


def record_from(pair: tuple[np.ndarray, np.ndarray], scale: float = SCALE) -> counts.CountSpectrum:
    return counts.make_counts(
        counts=pair[0],
        emin=EDGES[:-1] * u.keV,
        emax=EDGES[1:] * u.keV,
        exposure=EXPOSURE * u.s,
        background=pair[1],
        background_scale=scale,
    )


def fit_w(pair: tuple[np.ndarray, np.ndarray], scale: float) -> counts.CountLine:
    return counts.measure_line(record_from(pair, scale), guess=ENERGY, sigma=SIGMA)


def fit_gaussian(pair: tuple[np.ndarray, np.ndarray]) -> float:
    """The planted defect: chi-square with data variance on net counts. Returns its continuum at the line."""
    record = record_from(pair)
    net = pair[0] - SCALE * pair[1]
    error = np.sqrt(np.maximum(pair[0] + SCALE**2 * pair[1], 1.0))
    start, bounds = counts.start_and_bounds(record, ENERGY, SIGMA)

    def residuals(p: np.ndarray) -> np.ndarray:
        return np.asarray((counts.model_counts(record, p, SIGMA, 6.5) - net) / error)

    fit = least_squares(residuals, start, bounds=bounds, x_scale=[SIGMA, 1e-3, 1e-3, 1e-3])
    return float(fit.x[2] + fit.x[3] * (ENERGY - 6.5))


def coverage(measured: list[float], stated: list[float], truth: float) -> float:
    """Share of all trials within one stated error; a refused trial is NaN and counts as not covered."""
    return float(np.mean(np.abs(np.asarray(measured) - truth) <= np.asarray(stated)))


def counts_arm(lines: list[counts.CountLine]) -> dict[str, Any]:
    out: dict[str, Any] = {"refused": sum(bool(line.refusal) for line in lines)}
    for name, truth in (("energy", ENERGY), ("flux", FLUX)):
        values = [getattr(line, name) for line in lines]
        errors = [getattr(line, f"{name}_error") for line in lines]
        out[f"{name}_coverage"] = coverage(values, errors, truth)
        out[f"{name}_bias"] = float(np.nanmean(values) - truth)
        out[f"{name}_median_error"] = float(np.nanmedian(errors))
        out[f"{name}_spread"] = float(np.nanstd(values, ddof=1))
    out["continuum_relative_bias"] = float(np.nanmean([line.continuum(ENERGY) for line in lines]) / CONTINUUM - 1.0)
    return out


def counts_record(seed: int, trials: int) -> dict[str, Any]:
    pairs = planted_counts(seed, trials)
    gaussian = ordered_map(fit_gaussian, pairs)
    return {
        "w": counts_arm(ordered_map(partial(fit_w, scale=SCALE), pairs)),
        "w_wrong_scale": counts_arm(ordered_map(partial(fit_w, scale=WRONG_SCALE), pairs)),
        "gaussian_continuum_relative_bias": float(np.mean(gaussian) / CONTINUUM - 1.0),
        "energy_kind": counts.ENERGY_KIND,
    }


def analog() -> np.ndarray:
    """A Planck curve as a stand-in for a solar-analog flux, in arbitrary units."""
    exponent = 1.4387769e8 / (WAVE * ANALOG_TEMPERATURE)
    flux = WAVE**-5 / np.expm1(exponent)
    return np.asarray(flux / flux.mean())


def truth_reflectance() -> np.ndarray:
    continuum = 1.0 + SLOPE * 1e-5 * (WAVE - NORM)
    return np.asarray(continuum * (1.0 - DEPTH * np.exp(-0.5 * ((WAVE - CENTER) / WIDTH) ** 2)))


def planted_reflectance(seed: int, trials: int) -> list[np.ndarray]:
    noise = np.random.default_rng([seed, 2]).standard_normal((trials, len(WAVE)))
    return list(truth_reflectance() + NOISE * noise)


def reflectance_of(row: np.ndarray, norm: float = NORM, divide: bool = True) -> reflectance.Reflectance:
    """The observed flux is reflectance times analog flux; `divide=False` skips the division (planted defect)."""
    solar = analog()
    return reflectance.from_fluxes(
        wavelength=WAVE * u.AA,
        flux=row * solar,
        flux_error=NOISE * solar,
        analog_flux=solar if divide else np.ones(len(WAVE)),
        norm_wavelength=norm * u.AA,
        solar_analog="planted Planck curve, 5772 K",
    )


def fit_slope(row: np.ndarray, norm: float, divide: bool) -> reflectance.Slope:
    return reflectance.measure_slope(reflectance_of(row, norm, divide), SLOPE_RANGES)


def fit_band(row: np.ndarray) -> reflectance.Band:
    return reflectance.measure_band(reflectance_of(row), window=(WAVE[0], WAVE[-1]), guess=CENTER)


def slope_arm(slopes: list[reflectance.Slope]) -> dict[str, Any]:
    values = [s.slope for s in slopes]
    errors = [s.slope_error for s in slopes]
    return {
        "coverage": coverage(values, errors, SLOPE),
        "mean": float(np.nanmean(values)),
        "median_error": float(np.nanmedian(errors)),
        "spread": float(np.nanstd(values, ddof=1)),
        "refused": sum(bool(s.refusal) for s in slopes),
    }


def reflectance_record(seed: int, trials: int) -> dict[str, Any]:
    rows = planted_reflectance(seed, trials)
    bands = ordered_map(fit_band, rows)
    band: dict[str, Any] = {"refused": sum(bool(b.refusal) for b in bands)}
    for name, truth in (("depth", DEPTH), ("center", CENTER)):
        values = [getattr(b, name) for b in bands]
        errors = [getattr(b, f"{name}_error") for b in bands]
        band[f"{name}_coverage"] = coverage(values, errors, truth)
        band[f"{name}_bias"] = float(np.nanmean(values) - truth)
        band[f"{name}_median_error"] = float(np.nanmedian(errors))
        band[f"{name}_spread"] = float(np.nanstd(values, ddof=1))
    return {
        "slope": slope_arm(ordered_map(partial(fit_slope, norm=NORM, divide=True), rows)),
        "slope_wrong_norm": slope_arm(ordered_map(partial(fit_slope, norm=WRONG_NORM, divide=True), rows)),
        "slope_no_division": slope_arm(ordered_map(partial(fit_slope, norm=NORM, divide=False), rows)),
        "band": band,
        "slope_unit": reflectance.SLOPE_UNIT,
        "true_slope": SLOPE,
    }


def record_of(seed: int = ACCEPTANCE_SEED, trials: int = TRIALS) -> dict[str, Any]:
    return {
        "seed": seed,
        "trials": trials,
        "counts": counts_record(seed, trials),
        "reflectance": reflectance_record(seed, trials),
    }


def same(left: Any, right: Any) -> bool:
    """Equal structure with floats within 1e-4 relative: fits follow the platform's BLAS."""
    if isinstance(left, dict):
        return isinstance(right, dict) and left.keys() == right.keys() and all(same(left[k], right[k]) for k in left)
    if isinstance(left, float):
        return bool(np.isclose(left, right, rtol=1e-4, atol=1e-7))
    return bool(left == right)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--out", type=Path)
    group.add_argument("--check", type=Path)
    args = parser.parse_args()
    result = record_of()
    text = json.dumps(result, indent=1, sort_keys=True)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
        print(text)
        return 0
    if not same(json.loads(args.check.read_text(encoding="utf-8")), result):
        print("the record differs from a fresh run", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
