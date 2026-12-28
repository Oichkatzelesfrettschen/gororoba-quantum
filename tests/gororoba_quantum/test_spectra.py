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
    if not lines["Ly_alpha"].refusal:
        raise AssertionError(lines["Ly_alpha"])
    level, error = continuum(observed([], 0.0))
    if not np.all(np.abs(level - 10.0) < 6 * error + 0.02):
        raise AssertionError(np.max(np.abs(level - 10.0) / error))


def test_velocity_is_c_z() -> None:
    fit = fit_template(observed(STAR_LINES, 0.001), templates()[0])
    if not np.isclose(fit.velocity, C_KMS * fit.z):
        raise AssertionError(fit)
