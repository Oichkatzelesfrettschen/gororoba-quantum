"""The scan and the likelihood in the space of the noise waves against the dense algebra."""

from __future__ import annotations

from dataclasses import replace

import numpy as np
import pytest
from gororoba_quantum.spectra import band_noise, timing

# docs/evidence/anu_qrng/draw-2026-12-31T234233Z.json, index 8.
TEST_SEED = 59603
LAW = (-12.6, 2.5)


def require(holds: bool | np.bool_) -> None:
    if not holds:
        raise AssertionError


def made(rng: np.random.Generator, n: int = 260) -> timing.Arrivals:
    days = np.sort(rng.uniform(0, 1500, n))
    x = days / 1500
    design = np.stack([np.ones(n), x, x**2, *timing.quadratures(days, 1 / timing.YEAR).T], axis=1)
    sigma = rng.uniform(0.5e-6, 2e-6, n)
    names = ("Offset", "F0", "F1", "sin", "cos")
    return timing.Arrivals(days, np.zeros(n), sigma, design, names, np.zeros((n, 0)), np.zeros(0))


def with_law(data: timing.Arrivals, band: band_noise.BandNoise) -> timing.Arrivals:
    waves = np.hstack([timing.quadratures(data.days, f) for f in band.frequencies])
    return replace(data, basis=waves, variance=band_noise.deviations(band.frequencies, band.span, *LAW) ** 2)


def test_scan_equals_the_scan_over_the_arrivals() -> None:
    rng = np.random.default_rng([TEST_SEED, 0])
    data = made(rng)
    band = band_noise.BandNoise(data)
    residual = band.noise(rng, LAW, 3)
    whole = timing.Scan(timing.Marginal(with_law(data, band)), band.grid, floor=1e-6)(residual)[0]
    got = band.scan(band.read(residual), LAW)
    both = np.isfinite(whole) & np.isfinite(got)
    require(both.mean() > 0.95)
    require(np.abs(got[both] - whole[both]).max() < 1e-6 * whole[both].max())


def test_sizes_are_the_diagonal_of_the_gram_matrix() -> None:
    rng = np.random.default_rng([TEST_SEED, 6])
    band = band_noise.BandNoise(made(rng))
    columns = rng.standard_normal((len(band.marginal.data.days), 7))
    require(band.sizes(columns, LAW) == pytest.approx(np.diag(band.gram(columns, LAW)), rel=1e-9))


def test_likelihood_differences_equal_the_dense_ones() -> None:
    rng = np.random.default_rng([TEST_SEED, 1])
    data = made(rng, 90)
    band = band_noise.BandNoise(data)
    r = band.noise(rng, LAW, 1)[:, 0]

    def dense(law: tuple[float, float]) -> float:
        waves = np.hstack([timing.quadratures(data.days, f) for f in band.frequencies])
        size = band_noise.deviations(band.frequencies, band.span, *law)
        basis, _ = np.linalg.qr(data.design, mode="complete")
        free = basis[:, data.design.shape[1] :]  # a flat prior on the timing parameters leaves this space
        c = free.T @ (np.diag(data.sigma**2) + (waves * size**2) @ waves.T) @ free
        y = free.T @ r
        return float(-y @ np.linalg.solve(c, y) / 2 - np.linalg.slogdet(c)[1] / 2)

    laws = (LAW, (-13.5, 1.0))
    held = band.read(r[:, None]).waves[:, 0]
    want = dense(laws[0]) - dense(laws[1])
    require(band.log_likelihood(held, laws[0]) - band.log_likelihood(held, laws[1]) == pytest.approx(want, rel=1e-6))


def test_fit_returns_the_law_that_was_drawn() -> None:
    rng = np.random.default_rng([TEST_SEED, 2])
    data = made(rng)
    band = band_noise.BandNoise(data)
    readings = band.read(band.noise(rng, LAW, 30)).waves
    found = np.array([band.fit(w) for w in readings.T])
    amplitude, slope = np.median(found, axis=0)
    require(abs(amplitude - LAW[0]) < 0.15)
    require(abs(slope - LAW[1]) < 0.5)


def test_the_joint_statistic_is_the_best_sum_over_the_laws() -> None:
    rng = np.random.default_rng([TEST_SEED, 3])
    band = band_noise.BandNoise(made(rng))
    reading, laws = band.read(band.noise(rng, LAW, 2)), band.laws(slopes=3, step=0.9)
    got, best = band.joint(reading, laws)
    for j in range(2):
        one = band_noise.Reading(reading.waves[:, [j]], reading.sines[:, [j]])
        alone = np.array([2 * band.log_likelihood(one.waves[:, 0], law) for law in laws])
        both = np.array([a + band.scan(one, law)[:, 0] for a, law in zip(alone, laws, strict=True)])
        require(int(best[j]) == int(alone.argmax()))
        require(got[:, j] == pytest.approx(np.nanmax(both, axis=0) - alone.max(), abs=1e-6, nan_ok=True))


def test_the_card_gives_the_statistic_of_the_processor() -> None:
    cupy = pytest.importorskip("cupy")
    if not cupy.cuda.is_available():
        pytest.skip("no card")
    rng = np.random.default_rng([TEST_SEED, 5])
    band = band_noise.BandNoise(made(rng))
    reading, laws = band.read(band.noise(rng, LAW, 3)), band.laws(slopes=3, step=0.9)
    (want, best), (got, other) = band.joint(reading, laws), band.joint(reading, laws, cupy)
    require((best == other).all())
    require(got == pytest.approx(want, abs=1e-6, nan_ok=True))


def test_the_grid_of_laws_and_the_search_reach_the_same_height() -> None:
    """For a steep law, a strong shallow one, on whose narrow ridge a single search stopped 15 short, and a flat one."""
    rng = np.random.default_rng([TEST_SEED, 4])
    band = band_noise.BandNoise(made(rng))
    laws = band.laws()
    for drawn in ((-12.3, 5.0), (-11.6, 1.2), (-12.6, 0.0)):
        for w in band.read(band.noise(rng, drawn, 4)).waves.T:
            grid, found = max(band.log_likelihood(w, law) for law in laws), band.log_likelihood(w, band.fit(w))
            require(-0.02 < found - grid < 1)


def test_a_model_with_noise_of_its_own_gives_the_scan_over_the_arrivals() -> None:
    """Waves that the data already hold, as the chromatic noise of the release does, stay marginalized."""
    rng = np.random.default_rng([TEST_SEED, 7])
    data = made(rng, 150)
    data = replace(data, basis=rng.standard_normal((150, 12)), variance=np.full(12, 1e-12))
    band = band_noise.BandNoise(data)
    residual = band.noise(rng, LAW, 2)
    size = band_noise.deviations(band.frequencies, band.span, *LAW)
    waves = np.hstack([timing.quadratures(data.days, f) for f in band.frequencies])
    whole = replace(data, basis=np.hstack([data.basis, waves]), variance=np.concatenate([data.variance, size**2]))
    want = timing.Scan(timing.Marginal(whole), band.grid, floor=1e-6)(residual)[0]
    got = band.scan(band.read(residual), LAW)
    both = np.isfinite(want) & np.isfinite(got)
    require(both.mean() > 0.9)
    require(np.abs(got[both] - want[both]).max() < 1e-6 * want[both].max())
