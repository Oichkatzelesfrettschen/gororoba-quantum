"""Planted line spectra and reflectance spectra: coverage of the stated errors and the planted defects.

record.json holds items C1 to C3, R1 to R3 and E1; pull.json holds W1 to W3, C4, R4 and R5 on its own seed.

"$PYTHON" docs/evidence/spectra-record-types/record_types.py --out docs/evidence/spectra-record-types/record.json
"$PYTHON" docs/evidence/spectra-record-types/record_types.py --check docs/evidence/spectra-record-types/record.json
"$PYTHON" docs/evidence/spectra-record-types/record_types.py --pull --out docs/evidence/spectra-record-types/pull.json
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
# Value 0 of docs/evidence/anu_qrng/draw-2026-12-28T194132Z.json.
PULL_SEED = 32391
TRIALS = 500
FACTORS = (1.25, 0.8)  # planted error factors of W3
BOUNDS_SHIFT = 0.1  # keV, C4
WAVE_SHIFT = 200.0  # Angstrom, R4
STRAY = 0.25  # object over analog, R5
NEGATIVE = "the fit predicts a negative count in a channel"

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


def record_from(pair: tuple[np.ndarray, np.ndarray], scale: float = SCALE, shift: float = 0.0) -> counts.CountSpectrum:
    """`shift` moves the declared channel bounds, in keV (planted defect)."""
    return counts.make_counts(
        counts=pair[0],
        emin=(EDGES[:-1] + shift) * u.keV,
        emax=(EDGES[1:] + shift) * u.keV,
        exposure=EXPOSURE * u.s,
        background=pair[1],
        background_scale=scale,
    )


def fit_w(pair: tuple[np.ndarray, np.ndarray], scale: float, shift: float = 0.0) -> counts.CountLine:
    return counts.measure_line(record_from(pair, scale, shift), guess=ENERGY, sigma=SIGMA)


def planted_source(seed: int, trials: int) -> list[np.ndarray]:
    """Source counts with no background region and no background in the source region."""
    flat = counts.CountSpectrum(np.zeros(60, dtype=int), EDGES[:-1], EDGES[1:], EXPOSURE, None, None)
    source = counts.model_counts(flat, np.array([ENERGY, FLUX, CONTINUUM, 0.0]), SIGMA, 6.5)
    return list(np.random.default_rng([seed, 3]).poisson(source, (trials, 60)))


def fit_cash(on: np.ndarray) -> counts.CountLine:
    record = counts.make_counts(
        counts=on,
        emin=EDGES[:-1] * u.keV,
        emax=EDGES[1:] * u.keV,
        exposure=EXPOSURE * u.s,
        background=None,
        background_scale=None,
    )
    return counts.measure_line(record, guess=ENERGY, sigma=SIGMA)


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


def pull_width(measured: list[float], stated: list[float], truth: float) -> float:
    """Standard deviation of (measured - truth) / stated error over the trials that do not refuse."""
    return float(np.nanstd((np.asarray(measured) - truth) / np.asarray(stated), ddof=1))


def counts_arm(lines: list[counts.CountLine]) -> dict[str, Any]:
    out: dict[str, Any] = {
        "refused": sum(bool(line.refusal) for line in lines),
        "refused_negative": sum(line.refusal == NEGATIVE for line in lines),
    }
    for name, truth in (("energy", ENERGY), ("flux", FLUX)):
        values = [getattr(line, name) for line in lines]
        errors = [getattr(line, f"{name}_error") for line in lines]
        out[f"{name}_coverage"] = coverage(values, errors, truth)
        out[f"{name}_bias"] = float(np.nanmean(values) - truth)
        out[f"{name}_median_error"] = float(np.nanmedian(errors))
        out[f"{name}_spread"] = float(np.nanstd(values, ddof=1))
        out[f"{name}_pull_width"] = pull_width(values, errors, truth)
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


def reflectance_of(
    row: np.ndarray, norm: float = NORM, divide: bool = True, shift: float = 0.0, stray: float = 0.0
) -> reflectance.Reflectance:
    """The observed flux is reflectance times analog flux, and the analog is exact.

    Planted defects: `divide=False` skips the division, `shift` moves the declared wavelengths (Angstrom) and `stray`
    adds a constant to object over analog.
    """
    solar = analog()
    return reflectance.from_fluxes(
        wavelength=(WAVE + shift) * u.AA,
        flux=(row + stray) * solar,
        flux_error=NOISE * solar,
        analog_flux=solar if divide else np.ones(len(WAVE)),
        analog_flux_error=np.zeros(len(WAVE)),
        norm_wavelength=norm * u.AA,
        solar_analog="planted Planck curve, 5772 K",
    )


def fit_slope(row: np.ndarray, norm: float, divide: bool) -> reflectance.Slope:
    return reflectance.measure_slope(reflectance_of(row, norm, divide), SLOPE_RANGES)


def fit_band(row: np.ndarray, shift: float = 0.0, stray: float = 0.0) -> reflectance.Band:
    record = reflectance_of(row, shift=shift, stray=stray)
    return reflectance.measure_band(record, window=(WAVE[0] + shift, WAVE[-1] + shift), guess=CENTER)


def slope_arm(slopes: list[reflectance.Slope]) -> dict[str, Any]:
    values = [s.slope for s in slopes]
    errors = [s.slope_error for s in slopes]
    return {
        "coverage": coverage(values, errors, SLOPE),
        "mean": float(np.nanmean(values)),
        "median_error": float(np.nanmedian(errors)),
        "spread": float(np.nanstd(values, ddof=1)),
        "pull_width": pull_width(values, errors, SLOPE),
        "refused": sum(bool(s.refusal) for s in slopes),
    }


def band_arm(bands: list[reflectance.Band]) -> dict[str, Any]:
    out: dict[str, Any] = {"refused": sum(bool(b.refusal) for b in bands)}
    for name, truth in (("depth", DEPTH), ("center", CENTER)):
        values = [getattr(b, name) for b in bands]
        errors = [getattr(b, f"{name}_error") for b in bands]
        out[f"{name}_coverage"] = coverage(values, errors, truth)
        out[f"{name}_bias"] = float(np.nanmean(values) - truth)
        out[f"{name}_median_error"] = float(np.nanmedian(errors))
        out[f"{name}_spread"] = float(np.nanstd(values, ddof=1))
        out[f"{name}_pull_width"] = pull_width(values, errors, truth)
    return out


def reflectance_record(seed: int, trials: int) -> dict[str, Any]:
    rows = planted_reflectance(seed, trials)
    band = band_arm(ordered_map(fit_band, rows))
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


def energy_ratios(lines: list[counts.CountLine]) -> dict[str, float]:
    """The ratio of E1 for line energy, and the same with the spread taken from the median absolute deviation."""
    values = np.array([line.energy for line in lines if not line.refusal])
    stated = float(np.median([line.energy_error for line in lines if not line.refusal]))
    deviation = 1.4826 * float(np.median(np.abs(values - np.median(values))))
    return {"standard_deviation": stated / float(np.std(values, ddof=1)), "median_deviation": stated / deviation}


def pull_of(seed: int = PULL_SEED, trials: int = TRIALS) -> dict[str, Any]:
    """Pull widths of the seven quantities, their planted error factors and the defects C4, R4 and R5."""
    pairs = planted_counts(seed, trials)
    lines = ordered_map(partial(fit_w, scale=SCALE), pairs)
    w = counts_arm(lines)
    cash = counts_arm(ordered_map(fit_cash, planted_source(seed, trials)))
    rows = planted_reflectance(seed, trials)
    band = band_arm(ordered_map(fit_band, rows))
    slope = slope_arm(ordered_map(partial(fit_slope, norm=NORM, divide=True), rows))
    widths = {
        "energy": w["energy_pull_width"],
        "flux": w["flux_pull_width"],
        "slope": slope["pull_width"],
        "depth": band["depth_pull_width"],
        "center": band["center_pull_width"],
        "cash_energy": cash["energy_pull_width"],
        "cash_flux": cash["flux_pull_width"],
    }
    return {
        "seed": seed,
        "trials": trials,
        "pull_widths": widths,
        # An error times a factor divides every pull, and so its width, by that factor.
        "planted_factor_widths": {str(f): {name: value / f for name, value in widths.items()} for f in FACTORS},
        "w": w,
        "cash": cash,
        "slope": slope,
        "band": band,
        "shifted_bounds": counts_arm(ordered_map(partial(fit_w, scale=SCALE, shift=BOUNDS_SHIFT), pairs)),
        "shifted_wavelengths": band_arm(ordered_map(partial(fit_band, shift=WAVE_SHIFT), rows)),
        "stray_light": band_arm(ordered_map(partial(fit_band, stray=STRAY), rows)),
        "energy_ratios": energy_ratios(lines),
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
    parser.add_argument("--pull", action="store_true", help="write or check pull.json")
    args = parser.parse_args()
    result = pull_of() if args.pull else record_of()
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
