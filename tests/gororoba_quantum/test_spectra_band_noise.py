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


def dense(data: timing.Arrivals, band: band_noise.BandNoise, law: band_noise.Law) -> tuple[np.ndarray, np.ndarray]:
    """The covariance of the arrivals in the space that the timing parameters leave free, and a basis of that space."""
    waves = np.hstack([timing.quadratures(data.days, f) for f in band.frequencies])
    size = band_noise.deviations(band.frequencies, band.span, *law)
    basis, _ = np.linalg.qr(data.design, mode="complete")
    free = basis[:, data.design.shape[1] :]
    return free.T @ (np.diag(data.sigma**2) + (waves * size**2) @ waves.T) @ free, free


def height(data: timing.Arrivals, band: band_noise.BandNoise, law: band_noise.Law, r: np.ndarray) -> float:
    c, free = dense(data, band, law)
    y = free.T @ r
    return float(-y @ np.linalg.solve(c, y) / 2 - np.linalg.slogdet(c)[1] / 2)


def test_sizes_and_inner_products_equal_the_dense_ones() -> None:
    rng = np.random.default_rng([TEST_SEED, 6])
    data = made(rng, 90)
    band = band_noise.BandNoise(data)
    columns = rng.standard_normal((90, 7))
    c, free = dense(data, band, LAW)
    y = free.T @ columns
    want = y.T @ np.linalg.solve(c, y)
    require(band.sizes(columns, LAW) == pytest.approx(np.diag(want), rel=1e-8))
    require(band.gram(columns, LAW) == pytest.approx(want, rel=1e-8, abs=1e-8 * np.abs(want).max()))


def test_likelihood_differences_equal_the_dense_ones() -> None:
    rng = np.random.default_rng([TEST_SEED, 1])
    data = made(rng, 90)
    band = band_noise.BandNoise(data)
    r = band.noise(rng, LAW, 1)[:, 0]
    laws = (LAW, (-13.5, 1.0))
    held = band.read(r[:, None]).waves[:, 0]
    want = height(data, band, laws[0], r) - height(data, band, laws[1], r)
    require(band.log_likelihood(held, laws[0]) - band.log_likelihood(held, laws[1]) == pytest.approx(want, rel=1e-6))


def test_the_joint_statistic_equals_the_dense_one() -> None:
    """Twice the gain of the best sinusoid and law over the best law, each sinusoid solved for over the arrivals."""
    rng = np.random.default_rng([TEST_SEED, 8])
    data = made(rng, 90)
    band = band_noise.BandNoise(data)
    r, laws = band.noise(rng, LAW, 1), band.laws(slopes=3, step=0.9)
    got = band.joint(band.read(r), laws)[0][:, 0]
    at = np.flatnonzero(np.isfinite(got))[::10]
    alone, both = -np.inf, np.full(len(at), -np.inf)
    for law in laws:
        c, free = dense(data, band, law)
        under = 2 * height(data, band, law, r[:, 0])
        alone = max(alone, under)
        for k, i in enumerate(at):
            s = free.T @ timing.quadratures(data.days, float(band.grid[i]))
            b = s.T @ np.linalg.solve(c, free.T @ r[:, 0])
            both[k] = max(both[k], under + b @ np.linalg.solve(s.T @ np.linalg.solve(c, s), b))
    require(len(at) > 10)
    require(got[at] == pytest.approx(both - alone, abs=1e-5))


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
            law = band.fit(w)
            grid, found = max(band.log_likelihood(w, one) for one in laws), band.log_likelihood(w, law)
            require(-1e-6 < found - grid < 0.9)  # `laws` states up to 0.81 here
            near = [(law[0] + a, law[1] + s) for a in np.linspace(-0.3, 0.3, 31) for s in np.linspace(-0.5, 0.5, 21)]
            inside = [one for one in near if band_noise.SLOPES[0] <= one[1] <= band_noise.SLOPES[1]]
            require(max(band.log_likelihood(w, one) for one in inside) - found < 0.01)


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


def test_a_flat_part_adds_to_the_steep_one() -> None:
    """Against the dense computation, for the sizes, the likelihood and the joint statistic, and the flat part overtakes
    the steep one where the grid says."""
    rng = np.random.default_rng([TEST_SEED, 9])
    data = made(rng, 90)
    band = band_noise.BandNoise(data)
    law = (-13.0, 5.0, 0.4)
    waves = np.hstack([timing.quadratures(data.days, f) for f in band.frequencies])
    parts = [band_noise.deviations(band.frequencies, band.span, *one) ** 2 for one in ((-13.0, 5.0), (-12.6, 0.0))]
    basis, _ = np.linalg.qr(data.design, mode="complete")
    free = basis[:, data.design.shape[1] :]
    c = free.T @ (np.diag(data.sigma**2) + (waves * (parts[0] + parts[1])) @ waves.T) @ free
    r = band.noise(rng, law, 1)
    y = free.T @ r[:, 0]
    dense_height = -y @ np.linalg.solve(c, y) / 2 - np.linalg.slogdet(c)[1] / 2
    reading = band.read(r)
    want = dense_height - height(data, band, LAW, r[:, 0])
    got = band.log_likelihood(reading.waves[:, 0], law) - band.log_likelihood(reading.waves[:, 0], LAW)
    require(got == pytest.approx(want, rel=1e-6))
    columns = rng.standard_normal((90, 4))
    z = free.T @ columns
    require(band.sizes(columns, law) == pytest.approx(np.diag(z.T @ np.linalg.solve(c, z)), rel=1e-8))

    laws = [*band.laws(slopes=3, step=0.9), *band.laws_with_a_flat_part((2.0, 6.0), 2, 0.9)]
    together, best = band.joint(reading, laws)
    alone = np.array([2 * band.log_likelihood(reading.waves[:, 0], one) for one in laws])
    both = np.array([a + band.scan(reading, one)[:, 0] for a, one in zip(alone, laws, strict=True)])
    require(int(best[0]) == int(alone.argmax()))
    require(together[:, 0] == pytest.approx(np.nanmax(both, axis=0) - alone.max(), abs=1e-6, nan_ok=True))

    places = np.geomspace(band.frequencies[0], band.frequencies[-1], 4)[1:-1]
    for one, place in zip(band.laws_with_a_flat_part((3.0,), 2, 5.0), places, strict=True):
        at = np.array([place])
        steep = band_noise.deviations(at, band.span, one[0], one[1])
        flat = band_noise.deviations(at, band.span, one[0] + one[2], 0.0)
        require(steep == pytest.approx(flat))


def test_single_precision_gives_the_statistic_of_double() -> None:
    """For steep noise of 1e-13, which cancels by a large factor, and a signal; without one law in double it fails."""
    rng = np.random.default_rng([TEST_SEED, 10])
    data = made(rng)
    double, single = band_noise.BandNoise(data), band_noise.BandNoise(data, single=True)
    noise = double.noise(rng, (-12.0, 5.0), 3)
    reading = double.read(noise)
    laws = [*double.laws(slopes=8), *double.laws_with_a_flat_part((3.0, 5.0), 3, 0.3)]
    (want, best), (got, other) = double.joint(reading, laws), single.joint(reading, laws)
    require((best == other).all())
    require(got == pytest.approx(want, abs=0.01, nan_ok=True))


def test_the_law_of_all_vectors_together_has_the_largest_sum() -> None:
    rng = np.random.default_rng([TEST_SEED, 11])
    band = band_noise.BandNoise(made(rng))
    waves = band.read(band.noise(rng, (-12.5, 4.0, 0.2), 20))
    laws = [*band.laws(slopes=4, step=0.9), *band.laws_with_a_flat_part((2.0, 4.0), 3, 0.3)]
    sums = [sum(band.log_likelihood(w, law) for w in waves.waves.T) for law in laws]
    require(band.together(waves, laws) == int(np.argmax(sums)))


def test_groups_of_laws_cover_all_and_stay_narrow() -> None:
    amplitudes = np.arange(-15, -10.2, 0.15)
    for most in (1, 5, 100):
        parts = band_noise.groups(amplitudes, most)
        require(np.concatenate([amplitudes[p] for p in parts]).tolist() == amplitudes.tolist())
        require(max(np.ptp(amplitudes[p]) for p in parts) <= band_noise.GROUP_DEX)
        require(max(p.stop - p.start for p in parts) <= most)
    with pytest.raises(ValueError, match="ascend"):
        band_noise.groups(amplitudes[::-1], 5)
