"""Radio-line record: coverage of the stated errors, the two swapped declarations and each refusal."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest
from astropy import units as u

from spectra.radio import HI_REST, RadioSpectrum, frequency_of, make_radio, measure_line

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "docs" / "evidence" / "spectra-radio"))

import observed  # noqa: E402
import planted  # noqa: E402

# docs/evidence/anu_qrng/draw-2026-12-28T174219Z.json, index 2.
TEST_SEED = 58277
BAND = (0.55, 0.80)
KMS = u.km / u.s


def inside_band(value: float) -> bool:
    return BAND[0] <= value <= BAND[1]


@pytest.mark.parametrize("profile", planted.PROFILES)
def test_estimated_factor_covers_and_forced_factor_does_not(profile: str) -> None:
    rows = planted.noise(TEST_SEED, 200, True)
    good, forced = planted.arm(profile, rows, True), planted.arm(profile, rows, False)
    for name in ("flux", "centroid"):
        if not inside_band(good[f"{name}_coverage"]):
            raise AssertionError((name, good))
        # The planted defect: a factor of 1 on correlated channels understates the errors.
        if forced[f"{name}_coverage"] >= BAND[0]:
            raise AssertionError((name, forced))
    if not inside_band(good["midpoint_coverage"]) or not 1.7 <= good["median_noise_factor"] <= 2.2:
        raise AssertionError(good)


def line(values: np.ndarray, frame: str = "barycentric", convention: str = "radio") -> RadioSpectrum:
    record = planted.template(frame, convention)
    return RadioSpectrum(record.spectral, values * u.Jy, frame)


def noisy(profile: str = "gaussian") -> np.ndarray:
    return np.asarray(planted.signal(profile, planted.axis()) + planted.noise(TEST_SEED, 1, True)[0])


def test_a_swapped_convention_moves_the_velocity_by_the_closed_form() -> None:
    values = noisy()
    right = measure_line(line(values), planted.WINDOW)
    # The planted defect: the same frequencies declared optical; the window moves with the velocity.
    wrong_record = line(values, convention="optical")
    shift = planted.CENTER**2 / (299792.458 - planted.CENTER)
    wrong = measure_line(wrong_record, (planted.WINDOW[0] + shift, planted.WINDOW[1] + shift))
    difference = wrong.midpoint - right.midpoint
    if abs(difference - shift) > 0.1 or difference < 0.5 * right.midpoint_error:
        raise AssertionError((difference, shift, right))
    swaps = planted.swaps()["convention"]
    if abs(swaps["difference_kms"] - swaps["closed_form_kms"]) > 0.1:
        raise AssertionError(swaps)
    if swaps["difference_kms"] < 3 * swaps["midpoint_error_kms"]:
        raise AssertionError(swaps)


def test_a_swapped_frame_moves_the_velocity_by_the_solar_motion() -> None:
    swaps = planted.swaps()["frame"]
    if abs(swaps["difference_kms"] - swaps["closed_form_kms"]) > 0.2:
        raise AssertionError(swaps)
    if abs(swaps["difference_kms"]) < 3 * swaps["midpoint_error_kms"]:
        raise AssertionError(swaps)
    record = line(noisy())
    back = record.in_frame("lsrk").in_frame("barycentric")
    if not np.allclose(back.velocity, record.velocity, atol=1e-6):
        raise AssertionError("a frame change and its inverse differ")


def test_convention_frame_and_direction_are_required() -> None:
    record = planted.template()
    arguments = {
        "frequency": record.spectral.quantity,
        "flux": record.flux,
        "rest_frequency": HI_REST,
        "convention": "radio",
        "frame": "barycentric",
        "ra": 10.0 * u.deg,
        "dec": 0.0 * u.deg,
    }
    make_radio(**arguments)
    for name in arguments:
        with pytest.raises(TypeError):
            make_radio(**{key: value for key, value in arguments.items() if key != name})
    for name, bad in (("convention", "redshift"), ("frame", "topocentric")):
        with pytest.raises(ValueError, match=name):
            make_radio(**{**arguments, name: bad})
    uneven = record.spectral.quantity.copy()
    uneven[5] += 0.01 * u.MHz
    with pytest.raises(ValueError, match="uniform"):
        make_radio(**{**arguments, "frequency": uneven})


def test_each_refusal_is_reached() -> None:
    values = noisy()
    velocity = planted.axis()
    record = line(values)
    cases = {
        "empty": measure_line(record, (1500.0, 1500.0)),
        "outside": measure_line(record, (velocity[0] - 10.0, 1800.0)),
        "too few good": measure_line(line(np.where(np.abs(velocity - 1500.0) < 100.0, np.nan, values)), planted.WINDOW),
        "line-free": measure_line(record, (velocity[20], velocity[-20])),
        "no noise": measure_line(line(np.zeros(len(velocity))), planted.WINDOW),
        "not detected": measure_line(line(values - planted.signal("gaussian", velocity)), planted.WINDOW),
    }
    for reason, result in cases.items():
        if reason not in result.refusal or not np.isnan(result.flux):
            raise AssertionError((reason, result))
    weak = 0.25 * planted.signal("gaussian", velocity) + planted.noise(TEST_SEED, 1, False)[0]
    cut = measure_line(record, (1500.0, 1800.0))
    for reason, result in (("noise units", measure_line(line(weak), planted.WINDOW)), ("window edge", cut)):
        if reason not in result.width_refusal or not np.isnan(result.midpoint) or np.isnan(result.flux):
            raise AssertionError((reason, result))


def test_a_masked_channel_in_the_window_is_interpolated() -> None:
    values = noisy()
    full = measure_line(line(values), planted.WINDOW)
    values[np.argmin(np.abs(planted.axis() - 1500.0))] = np.nan
    masked = measure_line(line(values), planted.WINDOW)
    if masked.refusal or abs(masked.flux - full.flux) > 0.5 * full.flux_error:
        raise AssertionError((masked, full))
    # The planted defect: the same channel left in as a spike moves the flux past the bound.
    values[np.argmin(np.abs(planted.axis() - 1500.0))] = 1000.0
    spiked = measure_line(line(values), planted.WINDOW)
    if abs(spiked.flux - full.flux) <= 0.5 * full.flux_error:
        raise AssertionError((spiked, full))


def test_the_catalog_comparison_rejects_a_shifted_line() -> None:
    def at(center: float) -> RadioSpectrum:
        ends = frequency_of([center - 1280.0, center + 1280.0] * KMS, HI_REST, "optical")
        frequency = np.linspace(ends[0].value, ends[1].value, planted.CHANNELS) * u.MHz
        velocity = frequency.to(KMS, equivalencies=u.doppler_optical(HI_REST))
        noise = planted.noise(TEST_SEED, 1, True)[0]
        flux = 10.0 * np.exp(-0.5 * ((velocity.value - center) / 25.0) ** 2) + noise
        return make_radio(
            frequency=frequency,
            flux=flux * u.Jy,
            rest_frequency=HI_REST,
            convention="optical",
            frame="barycentric",
            ra=42.0 * u.deg,
            dec=2.0 * u.deg,
        )

    good = observed.compare(at(1104.0))
    if not good["catalogs"]["northern_hipass"]["holds"]:
        raise AssertionError(good)
    # The planted defect: a line 40 km/s from the catalog velocity.
    bad = observed.compare(at(1144.0))
    if bad["catalogs"]["northern_hipass"]["holds"] or bad["catalogs"]["alfalfa"]["holds"]:
        raise AssertionError(bad)


def test_a_descending_axis_gives_the_same_line() -> None:
    record = line(np.roll(noisy(), 12))  # the line sits 60 km/s off the middle of the window
    flipped = RadioSpectrum(record.spectral[::-1], record.flux[::-1], record.frame)
    one, two = measure_line(record, planted.WINDOW), measure_line(flipped, planted.WINDOW)
    if not np.allclose([one.flux, one.midpoint, one.width], [two.flux, two.midpoint, two.width]):
        raise AssertionError((one, two))
    # The planted defect: the flux reversed without its axis mirrors the line.
    wrong = measure_line(RadioSpectrum(record.spectral, record.flux[::-1], record.frame), planted.WINDOW)
    if abs(wrong.midpoint - one.midpoint) < 60.0:
        raise AssertionError((wrong, one))
