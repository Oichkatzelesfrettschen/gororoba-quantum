"""The marginalized fit and the sinusoid scan of arrival times, against a dense covariance written out here."""

from __future__ import annotations

from dataclasses import replace
from typing import Any

import numpy as np
import pytest

from spectra import timing

DATA_SEED = 5885
NOISE_SEED = 18213
RNG = np.random.default_rng(DATA_SEED)
N = 80
DAYS = np.sort(RNG.uniform(0, 900, N))
T = (DAYS - DAYS.mean()) / 900
DESIGN = np.stack([np.ones(N), T, T**2, np.sin(2 * np.pi * DAYS / 365.25), np.cos(2 * np.pi * DAYS / 365.25)], axis=1)
BASIS = np.repeat(np.eye(N // 4), 4, axis=0)
DATA = timing.Arrivals(
    days=DAYS,
    residual=1e-6 * RNG.standard_normal(N),
    sigma=1e-6 * RNG.uniform(0.5, 2, N),
    design=DESIGN * [1, 1e3, 1e-3, 1, 1],
    names=("Offset", "F0", "F1", "s", "c"),
    basis=BASIS,
    variance=np.full(N // 4, 4e-13),
)


def dense_inner(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    covariance = np.diag(DATA.sigma**2) + (DATA.basis * DATA.variance) @ DATA.basis.T
    inverse = np.linalg.inv(covariance * 1e12) * 1e12
    held = inverse @ DESIGN
    return np.asarray(x.T @ (inverse - held @ np.linalg.solve(DESIGN.T @ held, held.T)) @ y)


def test_inner_product_equals_the_dense_projection() -> None:
    x = RNG.standard_normal((N, 3)) * 1e-6
    np.testing.assert_allclose(timing.Marginal(DATA).inner(x, x), dense_inner(x, x), rtol=1e-7, atol=1e-7)


def test_scan_equals_the_dense_statistic_and_returns_a_planted_wave() -> None:
    marginal = timing.Marginal(DATA)
    wave = timing.quadratures(DAYS, 1 / 60)
    residual = DATA.residual + wave @ [3e-6, 4e-6]
    statistic, amplitude = timing.Scan(marginal, np.array([1 / 60]))(residual[:, None])
    x = dense_inner(wave, residual[:, None])
    best = np.linalg.solve(dense_inner(wave, wave), x)
    np.testing.assert_allclose(statistic[0, 0], (x.T @ best)[0, 0], rtol=1e-7)
    np.testing.assert_allclose(amplitude[0, 0], np.linalg.norm(best), rtol=1e-7)
    if abs(amplitude[0, 0] - 5e-6) > 1.5e-6:
        raise AssertionError(f"amplitude {amplitude[0, 0]}")


def test_a_wave_inside_the_model_is_refused_and_leaves_no_trace() -> None:
    marginal = timing.Marginal(DATA)
    scan = timing.Scan(marginal, np.array([1 / 365.25, 1 / 60]))
    if scan.usable.tolist() != [False, True]:
        raise AssertionError(scan.kept)
    year = timing.quadratures(DAYS, 1 / 365.25) @ [1e-3, 1e-3]
    before, after = scan(DATA.residual[:, None])[0], scan((DATA.residual + year)[:, None])[0]
    if not np.isnan(after[0, 0]):
        raise AssertionError("a statistic at an absorbed frequency")
    np.testing.assert_allclose(after[1], before[1], rtol=1e-5)


def test_kept_is_the_least_share_over_the_phases() -> None:
    marginal = timing.Marginal(DATA)
    grid = np.array([1 / 800, 1 / 420, 1 / 60])
    phases = np.linspace(0, np.pi, 20001)
    for f, kept in zip(grid, timing.Scan(marginal, grid).kept, strict=True):
        wave = timing.quadratures(DAYS, f)
        left, weight = dense_inner(wave, wave), (wave.T / DATA.sigma**2) @ wave
        a = np.stack([np.cos(phases), np.sin(phases)])
        share = np.einsum("ip,ij,jp->p", a, left, a) / np.einsum("ip,ij,jp->p", a, weight, a)
        np.testing.assert_allclose(kept, share.min(), rtol=1e-4)


def test_noise_draws_have_the_stated_covariance() -> None:
    draws = timing.Marginal(DATA).noise(np.random.default_rng(NOISE_SEED), 40000)
    np.testing.assert_allclose(draws.var(axis=1), DATA.sigma**2 + 4e-13, rtol=0.05)
    np.testing.assert_allclose((draws[0] * draws[1]).mean(), 4e-13, rtol=0.1)


@pytest.mark.parametrize("change", [{"sigma": np.zeros(N)}, {"days": DAYS[1:]}, {"residual": np.full(N, np.nan)}])
def test_bad_arrivals_are_refused(change: dict[str, Any]) -> None:
    with pytest.raises(ValueError):
        replace(DATA, **change)


def test_one_period_is_named_only_when_the_open_set_is_one_peak() -> None:
    grid = np.arange(40.0)
    one = 50 * np.exp(-(((grid - 12) / 1.5) ** 2))
    two = one + 47 * np.exp(-(((grid - 30) / 1.5) ** 2))
    statistic = np.stack([one, two], axis=1)
    statistic[3] = np.nan
    if timing.named(statistic, 6.0).tolist() != [True, False]:
        raise AssertionError(timing.allowed(statistic, 6.0).nonzero())
    if not timing.allowed(statistic, 6.0)[30, 1] or timing.allowed(statistic, 6.0)[3].any():
        raise AssertionError("the rival is missing from the set, or a period without a statistic is in it")
    if timing.named(statistic, 6.0, least=51.0).any() or not timing.named(statistic, 6.0, least=49.0)[0]:
        raise AssertionError("a peak under the least statistic gets a name, or one over it gets none")


def test_the_order_of_the_noise_columns_does_not_depend_on_the_order_received() -> None:
    rng = np.random.default_rng(29899)
    basis, variance = (rng.random((40, 12)) > 0.7).astype(float), rng.random(12)
    shuffled = rng.permutation(12)
    first, second = timing.ordered(basis, variance), timing.ordered(basis[:, shuffled], variance[shuffled])
    for a, b in zip(first, second, strict=True):
        np.testing.assert_array_equal(a, b)
