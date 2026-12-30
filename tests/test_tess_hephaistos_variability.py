"""Aperture variability reads a planted dip, flare and moving source."""

from __future__ import annotations

from typing import Any

import numpy as np

from tess.aperture_variability import bin_series, measure_cube, time_median

YY, XX = np.indices((11, 11))


def _require(holds: bool, row: dict[str, Any]) -> None:
    if not holds:
        raise AssertionError(row)


def _source(x: float, y: float, flux: float) -> np.ndarray:
    profile = np.exp(-((XX - x) ** 2 + (YY - y) ** 2) / (2 * 0.6**2))
    return np.asarray(flux * profile / profile.sum())


def _cutout(days: float, minutes: float) -> tuple[np.ndarray, np.ndarray]:
    """A 100 e/s star at (5, 5) on a sloping, drifting sky, with a gap after day 8."""
    t = np.arange(0.0, days, minutes / 1440)
    t[t > 8] += 1.3
    # Seedless noise of unit variance, so the cutout needs no random seed.
    phase = np.arange(len(t) * 121, dtype=float).reshape(len(t), 11, 11)
    noise = np.sqrt(12) * (np.mod(np.sin(12.9898 * phase) * 43758.5453, 1) - 0.5)
    drift = 1 + 0.5 * np.sin(t)
    sky = 200 + drift[:, None, None] * (3.0 * XX + 2.0 * YY)
    return t, sky + _source(5, 5, 100.0) + noise


def test_dip_reads_below_every_control_at_30_minutes() -> None:
    t, flux = _cutout(16.0, 30.0)
    flux[(t >= 4.0) & (t < 4.25)] -= _source(5, 5, 40.0)
    # A missing pixel on a faint star of a control aperture must not read as a dip of that control.
    flux += _source(1, 1, 60.0)
    flux[200:212, 1, 1] = np.nan
    row = measure_cube(t, flux, 5.0, 5.0)
    _require(row["eligible_controls"] == row["controls"] == 8, row)
    _require(row["dip_sigma"] < -20, row)
    _require(row["dip_sigma"] < row["control_dip_min"], row)
    _require(row["control_dip_min"] > -10, row)
    _require(row["flare_pairs"] == 0, row)


def test_bright_sky_star_leaves_the_plane_fit() -> None:
    t, flux = _cutout(16.0, 30.0)
    row = measure_cube(t, flux + _source(3, 0, 500.0), 5.0, 5.0)
    _require(95 < row["flux_e_s"] < 105, row)


def test_bright_control_leaves_the_dip_and_periodogram_maxima() -> None:
    t, flux = _cutout(16.0, 30.0)
    wave = np.sin(2 * np.pi * t / 8)[:, None, None]
    flux[(t >= 4.0) & (t < 4.25)] -= _source(5, 5, 40.0)
    # A control brighter than the star, with a deeper dip and a stronger signal.
    flux += _source(9, 9, 300.0) + wave * _source(9, 9, 10.0)
    flux[(t >= 12.0) & (t < 12.25)] -= _source(9, 9, 100.0)
    # A weak signal on a faint control, which stays in the periodogram maximum.
    flux += wave * _source(1, 9, 2.0)
    row = measure_cube(t, flux, 5.0, 5.0)
    _require(row["eligible_controls"] == 7, row)
    _require(row["dip_sigma"] < row["control_dip_min"], row)
    _require(row["control_dip_min"] > -10, row)
    # The faint control reads 0.215. The bright one reads 0.286 and would set the maximum if it stayed in.
    _require(0.2 < row["control_ls_power_max"] < 0.25, row)


def test_periodogram_keeps_a_5_day_signal_that_the_running_median_follows() -> None:
    t, flux = _cutout(16.0, 30.0)
    wave = np.sin(2 * np.pi * t / 5)
    flux += wave[:, None, None] * _source(5, 5, 10.0)
    # The 26 h running median of the 2 h bins follows the sinusoid; the periodogram reads the bins ahead of it.
    tb, vb = bin_series(t, wave)
    survives = np.std(vb - time_median(tb, vb, 13 / 24)) / np.std(vb)
    _require(0.08 < survives < 0.12, {"rms ratio": survives})
    row = measure_cube(t, flux, 5.0, 5.0)
    _require(abs(row["ls_period_d"] - 5) < 0.1, row)
    _require(row["ls_power"] > 0.92, row)
    _require(row["control_ls_power_max"] < 0.1, row)
    # The running median leaves a tenth of the wave, which still reads as a dip below every control.
    _require(row["dip_sigma"] < row["control_dip_min"], row)


def test_the_running_median_equals_the_median_of_each_window() -> None:
    t, flux = _cutout(16.0, 30.0)
    v = flux[:, 5, 5]
    each = [np.median(v[np.abs(t - center) <= 0.25 + 1e-6]) for center in t]
    np.testing.assert_array_equal(time_median(t, v, 0.25), each)


def test_flare_on_a_control_cadence_reads_as_shared() -> None:
    t, flux = _cutout(4.0, 200 / 60)
    flare = int(np.searchsorted(t, 1.0))
    flux[flare : flare + 6] += _source(5, 5, 60.0) + _source(1, 1, 60.0)
    row = measure_cube(t, flux, 5.0, 5.0)
    _require(row["flare_pairs_shared"] == 5, row)
    _require(row["flare_pairs_unexplained"] == 0, row)


def test_flare_and_moving_source_are_told_apart_at_200_seconds() -> None:
    t, flux = _cutout(4.0, 200 / 60)
    flare = int(np.searchsorted(t, 1.0))
    flux[flare : flare + 6] += _source(5, 5, 60.0)
    flare_row = measure_cube(t, flux, 5.0, 5.0)
    _require(flare_row["flare_pairs_unexplained"] == 5, flare_row)
    _require(flare_row["flare_pairs_moving"] == 0, flare_row)

    # One pixel per hour along the row of the star, on the target for part of the crossing.
    crossing = np.flatnonzero((t >= 2.5) & (t < 2.5 + 8 / 24))
    for n in crossing:
        flux[n] += _source(1.0 + (t[n] - 2.5) * 24, 5, 60.0)
    row = measure_cube(t, flux, 5.0, 5.0)
    _require(row["flare_pairs_moving"] > 10, row)
    _require(row["flare_pairs_unexplained"] == 5, row)


def test_a_dip_below_every_control_gives_no_depth_limit() -> None:
    t, flux = _cutout(16.0, 30.0)
    flux += _source(1, 1, 60.0)
    flux[(t >= 4.0) & (t < 4.25)] -= _source(5, 5, 10.0)
    below = measure_cube(t, flux, 5.0, 5.0)
    _require(below["dip_sigma"] < below["control_dip_min"], below)
    _require(below["dip6h_depth_limit"] == "no limit", below)

    # A deeper dip on a faint control puts the target inside its controls.
    flux[(t >= 12.0) & (t < 12.25)] -= _source(1, 1, 40.0)
    inside = measure_cube(t, flux, 5.0, 5.0)
    _require(inside["dip_sigma"] > inside["control_dip_min"], inside)
    _require(isinstance(inside["dip6h_depth_limit"], float) and 0 < inside["dip6h_depth_limit"] < 1, inside)
