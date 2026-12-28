"""Layered spectrum analyzer on synthetic spectra: recovery, noise, the three mutants and the line layer."""

from __future__ import annotations

from collections.abc import Callable, Sequence

import numpy as np
import pytest

pytest.importorskip("specutils", reason="specutils is not installed; the analyzer's record layer needs it")

from spectra.classify import UNDECIDED, classify  # noqa: E402
from spectra.continuum import continuum  # noqa: E402
from spectra.lines import measure_lines  # noqa: E402
from spectra.record import C_KMS, Record, convert_medium, doppler, make_record, relabel  # noqa: E402
from spectra.redshift import Template, fit_template  # noqa: E402

# Fixed development seed: docs/evidence/anu_qrng/draw-2026-11-06T113431Z.json, index 2.
TEST_SEED = 21750
LOGLAM = 3.58 + 1e-4 * np.arange(3800)
NOISE = 0.5
STAR_LINES = [(4102.9, -6, 6), (4341.7, -7, 6), (4862.7, -8, 7), (5176.7, -3, 4), (6564.6, -9, 7), (8544.4, -4, 5)]
GALAXY_LINES = [(3728.5, 8, 4), (3934.8, -5, 8), (4305.6, -4, 9), (4862.7, 4, 4), (5008.2, 12, 4), (6564.6, 15, 4)]
QSO_LINES = [(1549.5, 20, 15), (1908.7, 12, 14), (2800.3, 10, 18), (4862.7, 7, 25), (5008.2, 6, 5)]


def profile(wave: np.ndarray, lines: Sequence[tuple[float, float, float]]) -> np.ndarray:
    total = np.full_like(wave, 10.0)
    for center, height, sigma in lines:
        total += height * np.exp(-0.5 * ((wave - center) / sigma) ** 2)
    return total


def templates() -> list[Template]:
    out = []
    kinds = (("STAR", STAR_LINES, 3.55, 3.99), ("GALAXY", GALAXY_LINES, 3.45, 3.99), ("QSO", QSO_LINES, 3.0, 3.99))
    for kind, lines, low, high in kinds:
        loglam = low + 1e-4 * np.arange(int((high - low) / 1e-4))
        out.append(Template(kind.lower(), kind, loglam, profile(10.0**loglam, lines)))
    return out


def observed(lines: Sequence[tuple[float, float, float]], z: float, draw: int = 0) -> Record:
    wave = 10.0**LOGLAM
    noise = NOISE * np.random.default_rng([TEST_SEED, draw]).standard_normal(len(wave))
    return make_record(LOGLAM, profile(wave / (1 + z), lines) + noise, np.full(len(wave), NOISE**-2))


def noiseless(lines: Sequence[tuple[float, float, float]], z: float) -> Record:
    wave = 10.0**LOGLAM
    return make_record(LOGLAM, profile(wave / (1 + z), lines), np.full(len(wave), NOISE**-2))


@pytest.mark.parametrize(
    ("kind", "lines", "z"), [("STAR", STAR_LINES, 0.0006), ("GALAXY", GALAXY_LINES, 0.21), ("QSO", QSO_LINES, 1.3)]
)
def test_class_and_redshift_are_recovered(kind: str, lines: Sequence[tuple[float, float, float]], z: float) -> None:
    verdict = classify(observed(lines, z), templates())
    if verdict.label != kind or verdict.best is None:
        raise AssertionError(verdict)
    if abs(verdict.best.z - z) > 3e-4 * (1 + z):
        raise AssertionError((verdict.best.z, z))


def test_noise_alone_is_undecided() -> None:
    labels = [classify(observed([], 0.0, draw=draw), [templates()[0]]).label for draw in range(3)]
    if labels != [UNDECIDED] * 3:
        raise AssertionError(labels)


def test_a_dead_fiber_is_undecided() -> None:
    record = observed(STAR_LINES, 0.0)
    dead = make_record(np.log10(record.wavelength), record.flux, np.zeros(len(LOGLAM)))
    if classify(dead, templates()).label != UNDECIDED:
        raise AssertionError("a spectrum without one good pixel got a class")


def test_a_short_stretch_of_good_pixels_is_undecided() -> None:
    record = observed(STAR_LINES, 0.0)
    weight = np.zeros(len(LOGLAM))
    weight[-8:] = NOISE**-2
    if classify(make_record(LOGLAM, record.flux, weight), templates()).label != UNDECIDED:
        raise AssertionError("eight good pixels got a class")


def test_a_masked_pixel_does_not_leak_into_its_neighbors() -> None:
    record = observed([], 0.0)
    flux, weight = record.flux.copy(), record.weight.copy()
    flux[1000], weight[1000] = 1e6, 0.0
    air = convert_medium(make_record(LOGLAM, flux, weight), "air")
    if np.max(air.flux[air.weight > 0]) > 20 or not np.any(air.weight[990:1010] == 0):
        raise AssertionError("a masked pixel reached a good one")


def test_continuum_error_follows_the_scatter_beside_noisy_sky_pixels() -> None:
    sigma = np.where(np.arange(len(LOGLAM)) % 50 == 0, 50.0, 1.0)
    noise = np.random.default_rng([TEST_SEED, 9]).standard_normal((40, len(LOGLAM))) * sigma
    pairs = [continuum(make_record(LOGLAM, 10 + row, sigma**-2.0)) for row in noise]
    ratio = np.std([level[1900] for level, _ in pairs]) / pairs[0][1][1900]
    if not 0.6 < ratio < 1.6:
        raise AssertionError(ratio)


def velocity(record: Record) -> float:
    return fit_template(record, templates()[0]).velocity


def check_reversed(prepare: Callable[[Record], Record]) -> None:
    z = 0.0006
    fit = fit_template(prepare(observed(STAR_LINES, z)), templates()[0])
    if fit.delta < 1000 or abs(fit.z - z) > 1e-4:
        raise AssertionError((fit.delta, fit.z))


def test_reversed_flux_array_is_caught() -> None:
    check_reversed(lambda record: record)

    def reverse(record: Record) -> Record:
        return make_record(np.log10(record.wavelength), record.flux[::-1], record.weight)

    with pytest.raises(AssertionError):
        check_reversed(reverse)


def test_air_read_as_vacuum_is_caught_with_its_sign() -> None:
    record = observed(STAR_LINES, 0.0)
    air = convert_medium(record, "air")
    if abs(velocity(convert_medium(air, "vacuum")) - velocity(record)) > 5:
        raise AssertionError("the round trip through air moves the velocity")
    # Air wavelengths are the shorter numbers, so reading them as vacuum blueshifts; the reverse swap redshifts.
    for mutant, sign in ((relabel(air, "vacuum"), -1), (convert_medium(relabel(record, "air"), "vacuum"), 1)):
        shift = velocity(mutant) - velocity(record)
        if not 70 < sign * shift < 95:
            raise AssertionError((sign, shift))


def check_shift(measure: Callable[[Record], float]) -> None:
    record = observed(STAR_LINES, 0.0)
    for injected in (-500.0, -100.0, 100.0, 500.0):
        recovered = measure(doppler(record, injected)) - measure(record)
        if abs(recovered - injected) > 30:
            raise AssertionError((injected, recovered))


def test_sign_flipped_shift_is_caught() -> None:
    check_shift(velocity)
    with pytest.raises(AssertionError):
        check_shift(lambda record: -velocity(record))


def test_line_flux_refusal_and_continuum() -> None:
    record = observed(GALAXY_LINES, 0.21)
    lines = {line.name: line for line in measure_lines(record, 0.21, "GALAXY")}
    oxygen = lines["[O_III] 5007"]
    truth = 12 * 4 * np.sqrt(2 * np.pi) * 1.21
    if abs(oxygen.flux - truth) > 5 * oxygen.error + 0.03 * truth or oxygen.null_rate > 0.05:
        raise AssertionError((oxygen, truth))
    # A weak line beside a strong one: a control window that holds the strong line's edge outranks the weak line.
    pair = [(4862.7, 1, 4), (5008.2, 12, 4)]
    weak = next(row for row in measure_lines(noiseless(pair, 0.21), 0.21, "GALAXY") if row.name == "H_beta")
    if not weak.null_rate < 0.005:
        raise AssertionError(("a control window holds a listed line", weak))
    if not lines["Ly_alpha"].refusal:
        raise AssertionError(lines["Ly_alpha"])
    level, error = continuum(observed([], 0.0))
    if not np.all(np.abs(level - 10.0) < 6 * error + 0.02):
        raise AssertionError(np.max(np.abs(level - 10.0) / error))


def test_velocity_is_c_z() -> None:
    fit = fit_template(observed(STAR_LINES, 0.001), templates()[0])
    if not np.isclose(fit.velocity, C_KMS * fit.z):
        raise AssertionError(fit)


def test_a_shifted_pixel_carries_the_variance_of_its_interpolation() -> None:
    weight = np.where(np.arange(len(LOGLAM)) % 2, 100.0, 1.0)
    half_pixel = C_KMS * (10.0**0.5e-4 - 1)
    moved = doppler(make_record(LOGLAM, np.full(len(LOGLAM), 10.0), weight), half_pixel).weight[5:-5]
    if not np.allclose(moved, 1 / 0.2525, rtol=0.01):
        raise AssertionError((moved.min(), moved.max()))


def test_a_grid_whose_small_errors_add_up_is_refused() -> None:
    drifting = LOGLAM[0] + 1.04e-4 * np.arange(len(LOGLAM))
    apart = LOGLAM.copy()
    apart[20] += 4e-6
    apart[50] -= 4e-6
    for grid in (drifting, apart, LOGLAM[:1]):
        with pytest.raises(ValueError, match="not uniform"):
            make_record(grid, np.full(len(grid), 10.0), np.ones(len(grid)))


def test_the_continuum_past_the_last_good_pixel_is_the_median_of_real_ones() -> None:
    noise = np.random.default_rng([TEST_SEED, 11]).standard_normal((400, 1000))
    weight = np.where(np.arange(1000) < 500, 1.0, 0.0)
    pairs = [continuum(make_record(LOGLAM[:1000], 10 + row, weight)) for row in noise]
    level, error = (np.array([pair[k] for pair in pairs]) for k in (0, 1))
    ratio = level[:, 619].std() / error[0, 619]
    if not 0.8 < ratio < 1.2 or np.isfinite(level[:, 640:]).any():
        raise AssertionError(ratio)
