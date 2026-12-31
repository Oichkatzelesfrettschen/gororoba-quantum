"""The noise fit of uneven series against its own dense likelihood, and the two file readers."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest
from gororoba_quantum.spectra import series, timing

SERIES_SEED = 44929
RNG = np.random.default_rng(SERIES_SEED)
DAYS = np.sort(RNG.choice(np.arange(300.0), 240, replace=False))
BASIS, F = series.fourier(DAYS)
TRUTH = np.array([np.log(0.02), -6.5, np.log(1 / 14), 4.0])
VALUES = (
    1361
    + 0.001 * DAYS
    + BASIS @ (np.sqrt(series.spectrum(F, *TRUTH[1:])) * RNG.standard_normal(len(F)))
    + 0.02 * RNG.standard_normal(len(DAYS))
)
DATA = series.Series(DAYS, VALUES)


def dense_cost(p: np.ndarray) -> float:
    """Minus the log likelihood with a flat trend, up to a constant, from the full covariance."""
    covariance = np.exp(2 * p[0]) * np.eye(len(DAYS)) + (BASIS * series.spectrum(F, *p[1:])) @ BASIS.T
    design, y = series.trend(DAYS), VALUES - VALUES.mean()
    held = np.linalg.solve(covariance, design)
    normal = design.T @ held
    left = np.linalg.solve(covariance, y) - held @ np.linalg.solve(normal, held.T @ y)
    return float((y @ left + np.linalg.slogdet(covariance)[1] + np.linalg.slogdet(normal)[1]) / 2)


def test_fit_beats_the_truth_and_its_neighbors_in_the_dense_likelihood() -> None:
    fitted, p = series.with_noise(DATA)
    best = dense_cost(p)
    if best > dense_cost(TRUTH):
        raise AssertionError("the fit is less likely than the values that made the data")
    for k in range(4):
        for step in (-0.2, 0.2):
            if dense_cost(p + step * np.eye(4)[k]) < best - 1e-3:
                raise AssertionError(f"a neighbor in parameter {k} is more likely")
    np.testing.assert_allclose(fitted.sigma, 0.02, rtol=0.3)


def test_white_model_has_no_basis_and_scans() -> None:
    fitted, _ = series.with_noise(DATA, white_only=True)
    if fitted.basis.shape != (len(DAYS), 0):
        raise AssertionError(fitted.basis.shape)
    statistic, _ = timing.Scan(timing.Marginal(fitted), np.array([1 / 20]))(fitted.residual[:, None])
    if not np.isfinite(statistic).all():
        raise AssertionError(statistic)


def test_readers_drop_days_without_a_measurement(tmp_path: Path) -> None:
    sorce = tmp_path / "s.txt"
    sorce.write_text(
        "; head\n20200224.5 2458904.0 2458903.9 0.2 1360.8 0.6\n20200225.5 2458905.0 2458904.8 0.1 0.0 0.0\n"
    )
    row = "{0},{1},0,0,0,0,0,0,0,0,0,{2},0,0\n"
    tsis = tmp_path / "t.csv"
    tsis.write_text("head\n" + row.format(2458129.0, 0.0, 2458129.0) + row.format(2458130.0, 1361.6, 2458129.7))
    for got, day, value in ((series.load_sorce(sorce), 2458903.9, 1360.8), (series.load_tsis(tsis), 2458129.7, 1361.6)):
        if got.days.tolist() != [day] or got.values.tolist() != [value]:
            raise AssertionError(got)


def test_days_that_do_not_increase_are_refused() -> None:
    with pytest.raises(ValueError):
        series.Series(np.array([1.0, 1.0]), np.zeros(2))


@pytest.mark.parametrize("data", [series.Series(DAYS[:10], VALUES[:10]), series.Series(DAYS, np.ones(len(DAYS)))])
def test_a_short_or_constant_series_is_refused(data: series.Series) -> None:
    with pytest.raises(ValueError):
        series.with_noise(data)
