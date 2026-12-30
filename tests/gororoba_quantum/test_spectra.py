"""Layered spectrum analyzer on synthetic spectra: recovery, noise, the three mutants and the line layer."""

from __future__ import annotations

import dataclasses
import importlib.util
import json
import sys
from collections.abc import Callable, Sequence
from functools import partial
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from astropy.io import fits
from scipy.signal import correlate, correlation_lags

pytest.importorskip("specutils", reason="specutils is not installed; the analyzer's record layer needs it")

import parallel  # noqa: E402
from spectra import calibration, redshift  # noqa: E402
from spectra.classify import UNDECIDED, classify, decide  # noqa: E402
from spectra.continuum import continuum  # noqa: E402
from spectra.lines import measure_lines  # noqa: E402
from spectra.record import (  # noqa: E402
    C_KMS,
    LOG_STEP,
    Record,
    convert_medium,
    doppler,
    fatal_pixels,
    make_record,
    read_sdss,
    relabel,
)
from spectra.redshift import Fit, Template, fit_template  # noqa: E402

EVIDENCE = Path(__file__).resolve().parents[2] / "docs" / "evidence" / "spectra-layers"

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


def scan_by_correlate(record: Record, template: Template) -> np.ndarray:
    """The gains of `scan` with one scipy.signal.correlate call for each product, as the retained records had them."""
    weight, flux = record.weight, np.where(record.weight > 0, record.flux, 0.0)
    start = np.log10(record.wavelength)[0]
    first = int(np.ceil((template.loglam[0] - start) / LOG_STEP))
    last = int(np.floor((template.loglam[-1] - start) / LOG_STEP))
    model = np.interp(start + LOG_STEP * np.arange(first, last + 1), template.loglam, np.nan_to_num(template.flux))
    covered = (model != 0.0).astype(float)
    model = model / (np.sqrt(np.mean(model**2)) or 1.0)
    lags = correlation_lags(len(flux), len(model)) - first
    keep = np.isin(lags, redshift.scan(record, template)[0])
    basis = np.polynomial.legendre.legvander(np.linspace(-1.0, 1.0, len(flux)), redshift.DEGREE).T

    def cross(data: np.ndarray, shape: np.ndarray) -> np.ndarray:
        return np.asarray(correlate(data, shape, mode="full", method="fft"))[keep]

    gram = np.stack([np.stack([cross(weight * a * b, covered) for b in basis], 1) for a in basis], 1)
    for row, column in zip(*np.tril_indices(len(basis), -1), strict=True):
        gram[:, row, column] = gram[:, column, row]
    right = np.stack([cross(weight * b * flux, covered) for b in basis], 1)
    mixed = np.stack([cross(weight * b, model * covered) for b in basis], 1)
    pixels = cross((weight > 0).astype(float), covered)
    enough = (pixels > redshift.MIN_PIXELS - 0.5) & (pixels >= redshift.MIN_COVERAGE * (weight > 0).sum())
    solved = np.linalg.solve(gram[enough], np.stack([right[enough], mixed[enough]], axis=2))
    top = cross(weight * flux, model * covered)[enough] - np.einsum("ij,ij->i", mixed[enough], solved[:, :, 0])
    norm = cross(weight, model**2 * covered)[enough]
    below = norm - np.einsum("ij,ij->i", mixed[enough], solved[:, :, 1])
    usable = (top > 0) & (below > 1e-9 * np.abs(norm))
    gains = np.zeros(int(keep.sum()))
    gains[enough] = np.where(usable, top**2 / np.where(usable, below, 1.0), 0.0)
    return gains


def test_reused_transforms_keep_every_bit_of_the_scan() -> None:
    record = observed(QSO_LINES, 1.3)
    for template in templates():
        if redshift.scan(record, template)[1].tobytes() != scan_by_correlate(record, template).tobytes():
            raise AssertionError(template.name)


def test_a_template_between_two_grid_points_is_refused() -> None:
    record = observed(QSO_LINES, 1.3)
    at = LOGLAM[0] + LOG_STEP * np.array([0.3, 0.6])
    with pytest.raises(ValueError, match="covers no grid point"):
        redshift.scan(record, Template("short", "QSO", at, np.ones(2)))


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


def study(name: str = "sky_and_repeats") -> Any:
    spec = importlib.util.spec_from_file_location(name, EVIDENCE / f"{name}.py")
    if spec is None or spec.loader is None:
        raise AssertionError(f"{name}.py is missing")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


BAD_SKY, WARNED, FATAL, RESIDUAL = 500, 1000, 2000, 3000


def lite_file(path: Path, flux: np.ndarray | None = None) -> Path:
    """An SDSS `lite` file with one MANYBADCOLUMNS, one NOSKY and one BADSKYCHI pixel, each with a good variance, and
    three BADSKYFIBER pixels, one of them flagged in every exposure."""
    size = len(LOGLAM)
    every, one = np.zeros(size, dtype=np.int32), np.zeros(size, dtype=np.int32)
    every[WARNED], every[FATAL], one[RESIDUAL] = 0x10 | 0x800000, 0x400000, 0x8000000
    every[BAD_SKY], one[BAD_SKY : BAD_SKY + 3] = 0x80, 0x80
    names = {
        "flux": np.ones(size) if flux is None else flux,
        "loglam": LOGLAM,
        "ivar": np.ones(size),
        "wdisp": np.ones(size),
    }
    columns = [fits.Column(name=n, format="E" if n != "loglam" else "D", array=names[n]) for n in names]
    # The survey's own order: flux, loglam, ivar.
    columns[3:3] = [fits.Column(name=n, format="J", array=v) for n, v in (("and_mask", every), ("or_mask", one))]
    primary = fits.PrimaryHDU()
    cards = {"TELESCOP": "SDSS 2.5-M", "VERS2D": "v5", "FIBERID": 1, "BUNIT": "1E-17 erg/cm^2/s/Ang"}
    primary.header.update(cards)
    place = {"PLUG_RA": ("D", 120.5), "PLUG_DEC": ("D", 44.25), "BESTOBJID": ("19A", "1237651192427249785")}
    line = [fits.Column(name=n, format=f, array=np.array([v])) for n, (f, v) in place.items()]
    tables = [fits.BinTableHDU.from_columns(c) for c in (columns, line)]
    fits.HDUList([primary, *tables]).writeto(path)
    return path


def test_a_warning_keeps_its_pixel_and_a_fatal_bit_drops_it(tmp_path: Path) -> None:
    path = lite_file(tmp_path / "spec-0001-50000-0001.fits")
    dropped = np.flatnonzero(read_sdss(path).weight == 0)
    if dropped.tolist() != [FATAL, *range(RESIDUAL - 2, RESIDUAL + 3)]:
        raise AssertionError(dropped)
    # The rule of the first study drops the warned pixel and never reads the or_mask.
    if np.flatnonzero(read_sdss(path, "any").weight == 0).tolist() != [BAD_SKY, WARNED, FATAL]:
        raise AssertionError("the any-bit rule changed")
    with pytest.raises(ValueError, match="mask rule"):
        read_sdss(path, "none")


def test_each_mask_bit_keeps_or_drops_its_pixel() -> None:
    # Binary digits of the SPPIXMASK table, https://www.sdss4.org/dr17/algorithms/bitmasks/; digit d sits at pixel 10 d.
    # Digits 13 to 15 and 29 to 31 have no name there, and digit 31 is the sign of the file's 32-bit integer.
    flags = np.zeros(320, dtype=np.int32)
    flags[::10] = (1 << np.arange(32, dtype=np.uint32)).astype(np.uint32).view(np.int32)
    clear = np.zeros_like(flags)
    # NOPLUG, FULLREJECT, NOSKY, NODATA and COMBINEREJ count in every exposure, BADSKYCHI and REDMONSTER in any one.
    if np.flatnonzero(fatal_pixels(flags, clear)).tolist() != [0, 180, 220, 240, 250]:
        raise AssertionError(np.flatnonzero(fatal_pixels(flags, clear)))
    if np.flatnonzero(fatal_pixels(clear, flags)).tolist() != [*range(268, 273), *range(278, 283)]:
        raise AssertionError(np.flatnonzero(fatal_pixels(clear, flags)))


def fits_of(star: float, galaxy: float, qso: float) -> dict[str, Fit]:
    return {k: Fit(k.lower(), k, d, 0.0, 1e-5) for k, d in (("STAR", star), ("GALAXY", galaxy), ("QSO", qso))}


def test_a_threshold_holds_for_its_own_class() -> None:
    limits = {"STAR": 60.0, "GALAXY": 30.0, "QSO": 90.0}
    cases = [((50, 0, 0), UNDECIDED), ((0, 50, 0), "GALAXY"), ((0, 0, 80), UNDECIDED), ((60, 0, 0), "STAR")]
    # The second class passes its own threshold here, and the best one does not.
    cases.append(((58, 40, 0), UNDECIDED))
    for deltas, label in cases:
        if decide(fits_of(*deltas), detect=limits).label != label:
            raise AssertionError((deltas, label))
    if decide(fits_of(50, 0, 0), detect={**limits, "STAR": 30.0}).label != "STAR":
        raise AssertionError("the threshold of the class is not read")


def test_sky_thresholds_leave_the_stated_count_of_each_class() -> None:
    sky = [fits_of(30 + k, 0, 0) for k in range(10)] + [fits_of(0, 0, 100 + 10 * k) for k in range(10)]
    limits = study().thresholds(sky, above=2)
    labels = [decide(best, detect=limits).label for best in sky]
    if (labels.count("STAR"), labels.count("QSO")) != (2, 2) or limits["GALAXY"] != 24.0:
        raise AssertionError((limits, labels))


def model_of(
    offsets: dict[str, tuple[float, float]], scale: float = 1.0, floor: float = 0.0
) -> calibration.Calibration:
    return calibration.Calibration({}, offsets, {"STAR": 50.0}, {"STAR": scale}, {"STAR": floor})


def test_an_offset_of_the_wrong_sign_is_caught() -> None:
    star = templates()[0]
    zero_point, truth = 60.0, 150.0
    # A template whose lines sit too blue reads every velocity too high by its zero point.
    shifted = dataclasses.replace(star, loglam=star.loglam - np.log10(1 + zero_point / C_KMS))
    fit = fit_template(observed(STAR_LINES, truth / C_KMS), shifted)

    def miss(offset: float) -> float:
        answer = calibration.stated(fit, model_of({"star": (offset, 1.0)}))
        return abs(C_KMS * answer.z - truth) / answer.velocity_error

    if miss(zero_point) > 4 or miss(-zero_point) < 20:
        raise AssertionError((miss(zero_point), miss(-zero_point)))
    unknown = calibration.stated(fit, model_of({}))
    if unknown.z != fit.z or unknown.velocity_error < 50:
        raise AssertionError("a template without an offset states no added error")


def test_an_offset_is_a_factor_on_one_plus_z() -> None:
    offset, truth = 60.0, 1.0
    measured = Fit("q", "QSO", 500.0, (1 + truth) * (1 + offset / C_KMS) - 1, 1e-4)
    model = calibration.Calibration({}, {"q": (offset, 1.0)}, {"QSO": 0.0}, {"QSO": 1.0}, {"QSO": 0.0})
    # Taking the offset off as a plain difference of redshifts would leave half of it, 30 km/s, at redshift 1.
    left = [
        C_KMS * (z - truth) / (1 + truth) for z in (calibration.stated(measured, model).z, measured.z - offset / C_KMS)
    ]
    if abs(left[0]) > 1e-6 or abs(left[1]) < 25:
        raise AssertionError(left)


def test_the_stated_error_adds_scale_floor_and_offset_error_in_quadrature() -> None:
    # Scan error 1.5 km/s, scale 2 and floor 4 give 5; an offset error of 12 gives 13.
    model = model_of({"a": (0.0, 12.0), "b": (0.0, 12.0)}, scale=2.0, floor=4.0)
    a, b = (Fit(name, "STAR", 100.0, 0.0, 1.5 / C_KMS) for name in "ab")
    errors = [calibration.stated(a, model).velocity_error]
    errors += [calibration.pair_difference(a, other, 0.0, model)[1] for other in (a, b)]
    if not np.allclose(errors, [13.0, 5.0 * np.sqrt(2), 13.0 * np.sqrt(2)]):
        raise AssertionError(errors)


def test_the_error_of_two_noise_draws_covers_their_difference() -> None:
    drawn = [observed(STAR_LINES, 0.0003, draw=100 + k) for k in range(200)]
    fitted = parallel.ordered_map(partial(fit_template, template=templates()[0]), drawn, min_items=2)
    module, exact = study(), model_of({"star": (0.0, 30.0)})

    def pairs_of(stretch: float) -> list[dict[str, Any]]:
        moved = [dataclasses.replace(f, z=0.0003 + stretch * (f.z - 0.0003)) for f in fitted]
        return [{"fits": list(two), "z": 0.0003} for two in zip(moved[::2], moved[1::2], strict=True)]

    share = module.coverage(pairs_of(1.0), exact)["share_within_1"]
    if not 0.55 <= share <= 0.80:
        raise AssertionError(share)
    # Differences three times as wide leave the window, and the fitted scale brings them back.
    wide = pairs_of(3.0)
    if module.coverage(wide, exact)["share_within_1"] > 0.45:
        raise AssertionError("an error a third of the scatter passes")
    scale, floor = module.fit_errors(wide, "STAR", exact)
    share = module.coverage(wide, model_of({"star": (0.0, 30.0)}, scale, floor))["share_within_1"]
    if not 0.55 <= share <= 0.80:
        raise AssertionError((scale, floor, share))
    # The offset error is common to one template and enters the difference of two.
    other = [{**p, "fits": [p["fits"][0], dataclasses.replace(p["fits"][1], template="b")]} for p in pairs_of(1.0)]
    if module.coverage(other, model_of({"star": (0.0, 30.0), "b": (0.0, 30.0)}))["median_error_kms"] < 40:
        raise AssertionError("two templates share no offset, and its error is missing")


@pytest.mark.parametrize(("draw", "kind"), [(21, "STAR"), (22, "GALAXY"), (23, "QSO")])
def test_the_scale_and_the_floor_are_recovered_in_each_class(draw: int, kind: str) -> None:
    scale, floor = 2.0, 20.0
    generator = np.random.default_rng([TEST_SEED, draw])
    error = np.repeat([[2.0], [60.0]], 1000, axis=0) * np.ones(2)  # half of the pairs show the floor, half the scale
    velocity = generator.standard_normal(error.shape) * np.hypot(scale * error, floor)
    used = [
        {
            "fits": [Fit("t", kind, 500.0, float(v) / C_KMS, float(e) / C_KMS) for v, e in zip(*two, strict=True)],
            "z": 0.0,
        }
        for two in zip(velocity, error, strict=True)
    ]
    found = study().fit_errors(used, kind, calibration.Calibration({}, {"t": (0.0, 1.0)}, {kind: 0.0}, {}, {}))
    # The likelihood gives a tenth of the pairs a wider law, so normal pairs read a few percent low.
    if not (0.85 * scale <= found[0] <= 1.1 * scale and 0.8 * floor <= found[1] <= 1.15 * floor):
        raise AssertionError(found)


def test_a_file_is_read_scanned_and_classified(tmp_path: Path) -> None:
    row = {"plate": 1, "mjd": 50000, "fiber": 1}
    (tmp_path / "lite").mkdir()
    module = study("unflagged_sky")
    star = observed(STAR_LINES, 0.0006).flux

    def scanned(flux: np.ndarray) -> tuple[Any, dict[str, Fit]]:
        path = tmp_path / "lite" / "spec-0001-50000-0001.fits"
        path.unlink(missing_ok=True)
        lite_file(path, flux)
        line = module.scan_one(tmp_path, templates(), row)
        return line, module.study.best_of(line)

    line, best = scanned(star)
    if decide(best).label != "STAR" or abs(best["STAR"].z - 0.0006) > 1e-4:
        raise AssertionError(best)
    if (line["bad_every"], line["bad_any"], line["good"]) != (1, 3, len(LOGLAM) - 6):
        raise AssertionError(line)
    if scanned(star[::-1])[1]["STAR"].delta > 0.5 * best["STAR"].delta:
        raise AssertionError("a reversed file fits as well")


def test_a_flagged_fiber_and_a_shared_position_leave_the_calibration() -> None:
    module = study("unflagged_sky")
    place = {"dec": "10.0", "sky": 1, "bad_every": 0, "bad_any": 0}
    rows = [
        {"set": "sky_calibration", "plate": 1, "mjd": 1, "fiber": k, "best": fits_of(30 + k, 0, 0)} for k in range(20)
    ]
    known = {(1, 1, k): place | {"set": "sky_calibration", "ra": f"{k}.0"} for k in range(20)}
    known[2, 1, 1] = place | {"set": "sky_test", "ra": "19.0001"}  # 0.35 arcsec from fiber 19
    known[2, 1, 2] = place | {"set": "sky_test", "ra": "17.001"}  # 3.5 arcsec from fiber 17
    known[1, 1, 18] |= {"bad_any": 5}
    before = {"detect": {"STAR": 99.0}, "sky_fibers": 20, "scale": {"STAR": 1.7}}
    record = module.calibrate(rows, known, before)
    # Gains 48 and 49 leave, so 45 is the third largest; with them it would be 47.
    if record["detect"]["STAR"] != 45.1 or record["sky_fibers"] != 18 or record["scale"] != {"STAR": 1.7}:
        raise AssertionError(record)


def test_the_false_rate_counts_flagged_fibers_apart() -> None:
    module = study("unflagged_sky")
    sky = [{"plate": 1, "mjd": 1, "fiber": k, "best": fits_of(30, 0, 0), "bad_any": 0} for k in range(1000)]
    for k in range(5):
        sky[k]["best"] = fits_of(60, 0, 0)
    limits = {"STAR": 50.0, "GALAXY": 50.0, "QSO": 50.0}
    if not all(module.false_rate(sky, limits)[k]["passes"] for k in ("unflagged", "all")):
        raise AssertionError("5 of 1000 is refused")
    extra = [{**sky[0], "fiber": 1000, "bad_any": 9}]
    found = module.false_rate(sky + extra, limits)
    if (found["unflagged"]["classified"], found["all"]["classified"]) != (5, 6) or found["all"]["passes"]:
        raise AssertionError(found)


def test_a_verdict_admits_only_the_thresholds_it_judged() -> None:
    module = study("unflagged_sky")
    judged = {"ship": True, "fresh_sky": {"candidate": 0}}
    if not module.admitted(judged, {**judged}):
        raise AssertionError("the judged thresholds are refused")
    for again in ({**judged, "fresh_sky": {"candidate": 9}}, {**judged, "ship": False}):
        if module.admitted(again, judged):
            raise AssertionError(("a stored verdict admits other thresholds", again))
    if module.admitted({**judged, "ship": False}, {**judged, "ship": False}):
        raise AssertionError("a verdict against the thresholds admits them")


@pytest.mark.audit
def test_the_retained_fresh_test_replays_and_admits_the_thresholds_in_use() -> None:
    module = study("unflagged_sky")
    known, earlier = module.facts(), module.study.fitted("calibration")
    before, candidate, result = (
        json.loads(p.read_text(encoding="utf-8")) for p in (module.study.CALIBRATION, module.CANDIDATE, module.RESULT)
    )
    if module.calibrate(earlier, known, before) != candidate:
        raise AssertionError("the retained tables do not give the candidate thresholds")
    fresh = module.fitted()
    if module.evaluate(fresh, earlier + module.study.fitted("test"), known, before, candidate) != result:
        raise AssertionError("fits-unflagged.tsv does not give unflagged-sky.json")
    in_use = json.loads(calibration.PATH.read_text(encoding="utf-8"))
    errors = study("quasar_pairs")
    pairs = json.loads(errors.RESULT.read_text(encoding="utf-8"))
    if in_use != errors.adopted(candidate if result["ship"] else before, pairs["models"]):
        raise AssertionError("the analyzer uses thresholds that the fresh test did not admit")
    # With the flagged fibers left in, the thresholds of the first calibration come back.
    unmarked = {k: {**r, "bad_any": 0} for k, r in known.items()}
    if module.calibrate(earlier, unmarked, before)["detect"] != before["detect"]:
        raise AssertionError("the flag does not carry the change")


@pytest.mark.audit
def test_no_object_or_position_serves_two_sets() -> None:
    module = study("unflagged_sky")
    known, fresh = module.facts(), module.fresh_rows()
    sky = {name: [r for r in known.values() if r["set"] == name] for name in ("sky_calibration", "sky_test")}
    science: dict[str, list[Any]] = {}
    for row in known.values():
        if not row["sky"]:
            science.setdefault(row["set"], []).append(row)

    def shared(sets: dict[str, list[Any]]) -> int:
        names = list(sets)
        return sum(sum(module.near_any(sets[a], sets[b])) for i, a in enumerate(names) for b in names[i + 1 :])

    if shared(science):
        raise AssertionError("two science sets share a position")
    moved = {**science, "planted": [{**science["offsets"][0]}]}
    if shared(moved) != 1 or shared(sky) != 1:  # the one pair of sky fibers that the new calibration drops
        raise AssertionError((shared(moved), shared(sky)))
    plates = {k[0] for k in known}
    objects = {r["object"] for r in known.values() if not r["sky"]}
    if any(r["plate"] in plates for r in fresh if r["class"] == "SKY"):
        raise AssertionError("a fresh sky fiber lies on a plate read before")
    if any(module.study.key(r) in known or r["object"] in objects for r in fresh if r["class"] != "SKY"):
        raise AssertionError("a fresh spectrum or object was read before")
    # 13 earlier science files name no object, so positions decide for them.
    placed = module.facts(module.FRESH_FACTS)
    if set(placed) != {module.study.key(r) for r in fresh}:
        raise AssertionError("fresh-facts.tsv lists other files")
    for is_sky in (0, 1):
        sides = [[r for r in table.values() if r["sky"] == is_sky] for table in (placed, known)]
        if any(module.near_any(*sides)) or not all(module.near_any(sides[0], sides[1] + sides[0][:1])[:1]):
            raise AssertionError("a fresh file shares a position with an earlier one")
    fresh_sky, fresh_science = ([r for r in placed.values() if r["sky"] == side] for side in (1, 0))
    earlier_sky, earlier_science = ([r for r in known.values() if r["sky"] == side] for side in (1, 0))
    crossed = module.near_any(fresh_science, earlier_sky + fresh_sky) + module.near_any(fresh_sky, earlier_science)
    alone = all(
        not module.near_any([r], [s for s in rows if s is not r])[0]
        for rows in (fresh_sky, fresh_science)
        for r in rows
    )
    if any(crossed) or not alone:
        raise AssertionError("two fresh files, or a fresh file and one of the other kind, share a position")


@pytest.mark.audit
def test_the_retained_fits_replay_the_calibration_and_the_verdicts() -> None:
    module = study()
    record = json.loads(module.CALIBRATION.read_text(encoding="utf-8"))
    if module.calibrate(module.fitted("calibration")) != record:
        raise AssertionError("fits-calibration.tsv does not give the first calibration")
    rows = module.fitted("test")
    result = json.loads((EVIDENCE / "sky-and-repeats.json").read_text(encoding="utf-8"))
    if module.evaluate(rows, record) != result:
        raise AssertionError("fits-test.tsv does not give sky-and-repeats.json")
    # Offsets of the opposite sign move the stars of the test away from the survey's velocities.
    flipped = {name: {**row, "kms": -row["kms"]} for name, row in record["offsets"].items()}
    share = "share_within_1_error_of_the_reference"
    cell = module.judge_science(rows, calibration.parse({**record, "offsets": flipped}))["STAR ordinary"]
    if cell[share] > 0.3 or result["science"]["STAR ordinary"][share] < 0.55:
        raise AssertionError((cell[share], "the sign of the offsets does not matter"))
