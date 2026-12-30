"""Counts and reflectance records: coverage of the stated errors, the planted defects and the required metadata."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from astropy import units as u
from scipy.optimize import minimize_scalar

from spectra import counts, reflectance

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "docs" / "evidence" / "spectra-record-types"))

import energy_scatter  # noqa: E402
import record_types  # noqa: E402

# docs/evidence/anu_qrng/draw-2026-12-28T183353Z.json, index 2.
TEST_SEED = 9082
# docs/evidence/anu_qrng/draw-2026-12-28T194132Z.json, index 1.
PULL_TEST_SEED = 58795
BAND = (0.55, 0.80)
RATIO = (0.85, 1.15)  # median stated error over the scatter of the estimates
PULL_RANGE = (0.85, 1.15)  # standard deviation of (estimate - truth) / stated error, 200 trials
PULL_FACTORS = (1.5, 1 / 1.5)  # planted error factors


def inside_band(value: float) -> bool:
    return BAND[0] <= value <= BAND[1]


@pytest.fixture(scope="module")
def counts_result() -> dict[str, Any]:
    return record_types.counts_record(TEST_SEED, 200)


@pytest.fixture(scope="module")
def reflectance_result() -> dict[str, Any]:
    return record_types.reflectance_record(TEST_SEED, 200)


def test_line_energy_and_flux_errors_cover(counts_result: dict[str, Any]) -> None:
    good = counts_result["w"]
    if not (inside_band(good["energy_coverage"]) and inside_band(good["flux_coverage"])):
        raise AssertionError(good)


def error_ratios(counts_out: dict[str, Any], reflectance_out: dict[str, Any]) -> dict[str, float]:
    """Median stated error over the scatter of the measured values, for each measured quantity."""
    line, band, slope = counts_out["w"], reflectance_out["band"], reflectance_out["slope"]
    out = {name: line[f"{name}_median_error"] / line[f"{name}_spread"] for name in ("energy", "flux")}
    out |= {name: band[f"{name}_median_error"] / band[f"{name}_spread"] for name in ("depth", "center")}
    out["slope"] = slope["median_error"] / slope["spread"]
    return out


@pytest.mark.parametrize("name", ("flux", "depth", "center", "slope"))
def test_stated_errors_match_the_scatter_of_the_estimates(
    name: str, counts_result: dict[str, Any], reflectance_result: dict[str, Any]
) -> None:
    ratio = error_ratios(counts_result, reflectance_result)[name]
    if not RATIO[0] <= ratio <= RATIO[1]:
        raise AssertionError((name, ratio))
    # The planted defects: errors stated a quarter too large or a fifth too small leave the range.
    for factor in (1.25, 0.8):
        if RATIO[0] <= factor * ratio <= RATIO[1]:
            raise AssertionError((name, factor, ratio))


@pytest.mark.xfail(
    strict=True, reason="prediction E1 fails: the line-energy ratio falls below the range on these draws"
)
def test_the_stated_energy_error_matches_the_scatter(
    counts_result: dict[str, Any], reflectance_result: dict[str, Any]
) -> None:
    ratio = error_ratios(counts_result, reflectance_result)["energy"]
    if not RATIO[0] <= ratio <= RATIO[1]:
        raise AssertionError(ratio)


def test_the_root_mean_square_energy_error_matches_the_scatter() -> None:
    """The like-for-like comparison: errors that differ from draw to draw enter by their mean square."""
    arm = energy_scatter.arm(TEST_SEED, 200, 1.0)
    if not RATIO[0] <= arm["stated"]["rms_over_spread"] <= RATIO[1]:
        raise AssertionError(arm["stated"])
    if any(RATIO[0] <= ratio <= RATIO[1] for ratio in arm["planted"].values()):
        raise AssertionError(arm["planted"])


def test_a_wrong_background_scale_is_caught(counts_result: dict[str, Any]) -> None:
    wrong = counts_result["w_wrong_scale"]
    if wrong["flux_coverage"] >= BAND[0] or wrong["flux_bias"] >= -0.5 * record_types.FLUX:
        raise AssertionError(wrong)


def test_a_gaussian_error_at_low_counts_is_caught(counts_result: dict[str, Any]) -> None:
    gaussian = counts_result["gaussian_continuum_relative_bias"]
    poisson = counts_result["w"]["continuum_relative_bias"]
    if not (gaussian < -0.10 and abs(poisson) <= 0.05):
        raise AssertionError((gaussian, poisson))


def test_slope_depth_and_center_errors_cover(reflectance_result: dict[str, Any]) -> None:
    slope, band = reflectance_result["slope"], reflectance_result["band"]
    for value in (slope["coverage"], band["depth_coverage"], band["center_coverage"]):
        if not inside_band(value):
            raise AssertionError((slope, band))


def test_a_wrong_normalization_and_a_missing_division_are_caught(reflectance_result: dict[str, Any]) -> None:
    norm = reflectance_result["slope_wrong_norm"]
    if norm["coverage"] >= 0.10 or norm["mean"] >= 13.0:
        raise AssertionError(norm)
    undivided = reflectance_result["slope_no_division"]
    if undivided["coverage"] != 0 or undivided["mean"] >= record_types.SLOPE - 10.0:
        raise AssertionError(undivided)


@pytest.mark.parametrize("scale", (0.2, 1.0, 3.0))
def test_the_profiled_background_is_the_minimum_found_numerically(scale: float) -> None:
    on = np.array([0, 0, 7, 7, 1, 20])
    off = np.array([0, 9, 0, 9, 1, 3])
    model = np.array([2.5, 0.4, 3.0, 11.0, 1e-3, 5.0])
    stated = counts.wstat(on, off, model, scale)
    for i in range(len(on)):

        def joint(b: float, i: int = i) -> float:
            source = counts.cash(on[i : i + 1], model[i : i + 1] + scale * b)
            return float((source + counts.cash(off[i : i + 1], np.array([b])))[0])

        found = minimize_scalar(joint, bounds=(0.0, 100.0), method="bounded", options={"xatol": 1e-10})
        if not np.isclose(stated[i], min(found.fun, joint(0.0)), rtol=1e-6, atol=1e-6):
            raise AssertionError((i, stated[i], found.fun, joint(0.0)))
        # The planted defect: the scale applied the other way up gives another statistic.
        if scale != 1.0 and i == 3 and np.isclose(counts.wstat(on, off, model, 1 / scale)[i], stated[i]):
            raise AssertionError((i, scale))


def test_narrow_integers_give_the_background_of_wide_ones() -> None:
    on, off, model = np.array([20000, 7]), np.array([20000, 9]), np.array([1000.0, 3.0])
    wide = counts.profiled_background(on.astype(float), off.astype(float), model, 1.0)
    narrow = counts.profiled_background(on.astype(np.int16), off.astype(np.int16), model, 1.0)
    if not (np.array_equal(narrow, wide) and np.isclose(wide[0], 19512.5, atol=1.0)):
        raise AssertionError((narrow, wide))


@pytest.mark.parametrize("points", (8, 9, 10, 11, 41))
def test_a_band_on_few_points_is_fitted(points: int) -> None:
    wave = np.linspace(5000.0, 9000.0, points)
    flux = 1.0 - 0.2 * np.exp(-0.5 * ((wave - 7000.0) / 950.0) ** 2)
    record = reflectance.make_reflectance(
        wavelength=wave * u.AA,
        reflectance=flux,
        error=np.full(points, 0.001),
        norm_wavelength=5000.0 * u.AA,
        solar_analog="planted",
    )
    band = reflectance.measure_band(record, window=(5000.0, 9000.0), guess=6900.0)
    if band.refusal or abs(band.center - 7000.0) > 1.0:
        raise AssertionError(band)


@pytest.fixture(scope="module")
def pull_result() -> dict[str, Any]:
    return record_types.pull_of(PULL_TEST_SEED, 200)


@pytest.mark.parametrize("name", ("energy", "flux", "slope", "depth", "center", "cash_energy", "cash_flux"))
def test_the_pull_width_is_one(name: str, pull_result: dict[str, Any]) -> None:
    width = pull_result["pull_widths"][name]
    if not PULL_RANGE[0] <= width <= PULL_RANGE[1]:
        raise AssertionError((name, width))
    for factor in PULL_FACTORS:
        if PULL_RANGE[0] <= width / factor <= PULL_RANGE[1]:
            raise AssertionError((name, factor, width))


def test_cash_line_errors_cover(pull_result: dict[str, Any]) -> None:
    cash = pull_result["cash"]
    if not (inside_band(cash["energy_coverage"]) and inside_band(cash["flux_coverage"])):
        raise AssertionError(cash)


def test_moved_channel_bounds_are_caught(pull_result: dict[str, Any]) -> None:
    moved = pull_result["shifted_bounds"]
    if moved["energy_coverage"] >= BAND[0] or moved["energy_bias"] <= 0.5 * record_types.BOUNDS_SHIFT:
        raise AssertionError(moved)


def test_moved_wavelengths_and_stray_light_move_the_band(pull_result: dict[str, Any]) -> None:
    moved, stray = pull_result["shifted_wavelengths"], pull_result["stray_light"]
    if moved["center_coverage"] >= BAND[0] or moved["center_bias"] <= 0.5 * record_types.WAVE_SHIFT:
        raise AssertionError(moved)
    if stray["depth_coverage"] >= BAND[0] or stray["depth_bias"] >= -0.1 * record_types.DEPTH:
        raise AssertionError(stray)


def test_a_fit_that_predicts_a_negative_count_is_refused() -> None:
    # A line with no continuum under a background that the declared scale subtracts from every channel.
    on, off = np.zeros(60, dtype=int), np.full(60, 10)
    on[25:31] = 20
    line = record_types.fit_w((on, off), record_types.WRONG_SCALE)
    if line.refusal != record_types.NEGATIVE or not np.isnan(line.flux):
        raise AssertionError(line)
    accepted = 0
    for pair in record_types.planted_counts(TEST_SEED, 40):
        line = record_types.fit_w(pair, record_types.WRONG_SCALE)
        if line.refusal:
            continue
        accepted += 1
        parameters = np.array([line.energy, line.flux, line.continuum0, line.continuum1])
        record = record_types.record_from(pair, record_types.WRONG_SCALE)
        if not np.all(counts.model_counts(record, parameters, record_types.SIGMA, line.reference) > 0):
            raise AssertionError(line)
    if not accepted:
        raise AssertionError("no accepted fit to check")


def test_the_analog_flux_error_adds_in_quadrature() -> None:
    wave = np.arange(5000.0, 6001.0, 100.0)
    built = reflectance.from_fluxes(
        wavelength=wave * u.AA,
        flux=np.full(len(wave), 6.0),
        flux_error=np.full(len(wave), 0.18),
        analog_flux=np.full(len(wave), 2.0),
        analog_flux_error=np.full(len(wave), 0.08),
        norm_wavelength=5500.0 * u.AA,
        solar_analog="planted",
    )
    with pytest.raises(ValueError, match="object flux error"):
        reflectance.from_fluxes(
            wavelength=wave * u.AA,
            flux=np.full(len(wave), 6.0),
            flux_error=np.full(len(wave), -0.18),
            analog_flux=np.full(len(wave), 2.0),
            analog_flux_error=np.full(len(wave), 0.08),
            norm_wavelength=5500.0 * u.AA,
            solar_analog="planted",
        )
    # Relative errors of 3 and 4 percent make 5 percent; leaving either out gives 3 or 4.
    if not np.allclose(built.error / built.reflectance, 0.05):
        raise AssertionError(built.error)


def test_a_band_under_a_negative_continuum_is_refused() -> None:
    wave = np.arange(5000.0, 9001.0, 50.0)
    values = np.where(wave < 6000.0, 1.0, -0.5 + 0.05 * np.exp(-0.5 * ((wave - 7000.0) / 200.0) ** 2))
    record = reflectance.make_reflectance(
        wavelength=wave * u.AA,
        reflectance=values,
        error=np.full(len(wave), 0.01),
        norm_wavelength=5500.0 * u.AA,
        solar_analog="planted",
    )
    band = reflectance.measure_band(record, window=(6000.0, 8000.0), guess=7000.0)
    if "continuum is not positive" not in band.refusal or not np.isnan(band.depth):
        raise AssertionError(band)


def test_the_cash_statistic_by_hand() -> None:
    value = counts.cash(np.array([0, 3]), np.array([2.0, 1.5]))
    if not np.allclose(value, [4.0, 2.0 * (1.5 - 3.0 + 3.0 * np.log(2.0))]):
        raise AssertionError(value)


def test_the_slope_unit_on_an_exact_line() -> None:
    wave = np.arange(5000.0, 7001.0, 100.0)
    values = 2.0 * (1.0 + 0.08 * (wave - 5500.0) / 1000.0)
    record = reflectance.make_reflectance(
        wavelength=wave * u.AA,
        reflectance=values,
        error=np.full(len(wave), 0.01),
        norm_wavelength=5500.0 * u.AA,
        solar_analog="planted",
    )
    stated = reflectance.measure_slope(record, ((5000.0, 7000.0),))
    if not np.isclose(stated.slope, 8.0) or stated.unit != "percent per 1000 Angstrom":
        raise AssertionError(stated)


def test_a_record_without_a_background_uses_the_cash_statistic() -> None:
    on, _ = record_types.planted_counts(TEST_SEED, 1)[0]
    record = counts.make_counts(
        counts=on,
        emin=record_types.EDGES[:-1] * u.keV,
        emax=record_types.EDGES[1:] * u.keV,
        exposure=record_types.EXPOSURE * u.s,
        background=None,
        background_scale=None,
    )
    line = counts.measure_line(record, guess=6.4, sigma=0.15)
    parameters = np.array([line.energy, line.flux, line.continuum0, line.continuum1])
    model = counts.model_counts(record, parameters, 0.15, line.reference)
    if line.refusal or line.energy_kind != "channel energies":
        raise AssertionError(line)
    if not np.isclose(line.statistic, counts.cash(on, model).sum()):
        raise AssertionError(line)


def counts_arguments() -> dict[str, Any]:
    return {
        "counts": np.arange(8),
        "emin": np.arange(8) * 0.1 * u.keV,
        "emax": (np.arange(8) + 1) * 0.1 * u.keV,
        "exposure": 10.0 * u.s,
        "background": np.arange(8),
        "background_scale": 0.2,
    }


def test_counts_metadata_is_required() -> None:
    arguments = counts_arguments()
    counts.make_counts(**arguments)
    for name in arguments:
        with pytest.raises(TypeError):
            counts.make_counts(**{key: value for key, value in arguments.items() if key != name})
        with pytest.raises(ValueError):
            counts.make_counts(**{**arguments, name: None})
    bad = {
        "counts": np.arange(8) + 0.5,
        "background": np.arange(8) - 1,
        "exposure": 0.0 * u.s,
        "background_scale": -1.0,
        "emax": np.arange(8) * 0.1 * u.keV,
    }
    for name, value in bad.items():
        with pytest.raises(ValueError):
            counts.make_counts(**{**arguments, name: value})


def test_reflectance_metadata_is_required() -> None:
    wave = np.arange(5000.0, 6001.0, 100.0)
    arguments = {
        "wavelength": wave * u.AA,
        "reflectance": np.ones(len(wave)),
        "error": np.full(len(wave), 0.01),
        "norm_wavelength": 5500.0 * u.AA,
        "solar_analog": "planted",
    }
    reflectance.make_reflectance(**arguments)
    for name in arguments:
        with pytest.raises(TypeError):
            reflectance.make_reflectance(**{key: value for key, value in arguments.items() if key != name})
    for name, value in (("solar_analog", " "), ("solar_analog", None), ("norm_wavelength", 9000.0 * u.AA)):
        with pytest.raises(ValueError):
            reflectance.make_reflectance(**{**arguments, name: value})
    no_wavelength: dict[str, Any] = {**arguments, "norm_wavelength": None}
    with pytest.raises(ValueError):
        reflectance.make_reflectance(**no_wavelength)


def test_points_left_out_are_counted() -> None:
    wave = np.arange(5000.0, 6001.0, 100.0)
    values, errors = np.ones(len(wave)), np.full(len(wave), 0.01)
    values[1], errors[2], errors[3] = np.nan, 0.0, np.inf
    record = reflectance.make_reflectance(
        wavelength=wave * u.AA,
        reflectance=values,
        error=errors,
        norm_wavelength=5500.0 * u.AA,
        solar_analog="planted",
    )
    if record.dropped != 3 or len(record.wavelength) != len(wave) - 3:
        raise AssertionError(record)


def test_inputs_that_hold_no_measurement_are_refused() -> None:
    zeros = {**counts_arguments(), "counts": np.zeros(8, dtype=int), "background": np.zeros(8, dtype=int)}
    few = {key: value[:4] if np.ndim(value) else value for key, value in counts_arguments().items()}
    for reason, arguments in (("do not constrain", zeros), ("fewer than 6 channels", few)):
        line = counts.measure_line(counts.make_counts(**arguments), guess=0.4, sigma=0.1)
        if reason not in line.refusal or not np.isnan(line.flux):
            raise AssertionError((reason, line))
    row = record_types.planted_reflectance(TEST_SEED, 1)[0]
    record = record_types.reflectance_of(row)
    # A rise where the band was is no absorption.
    truth = record_types.truth_reflectance()
    mirrored = record_types.reflectance_of(2 * truth.mean() - truth)
    cases = {
        "fewer than 3 points": reflectance.measure_slope(record, ((10000.0, 11000.0),)).refusal,
        "fewer than 8 points": reflectance.measure_band(record, window=(4400.0, 4600.0), guess=4500.0).refusal,
        "outside the window": reflectance.measure_band(record, window=(4400.0, 9200.0), guess=10000.0).refusal,
        "no absorption": reflectance.measure_band(mirrored, window=(6000.0, 8000.0), guess=7000.0).refusal,
    }
    for reason, refusal in cases.items():
        if reason not in refusal:
            raise AssertionError((reason, refusal))
