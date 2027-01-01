"""The cut of a pulsar's record keeps every model column that the remaining arrivals determine."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "docs/evidence/spectra-arrival-times"))

import period_sets  # noqa: E402
from gororoba_quantum.spectra import timing  # noqa: E402

DAYS = np.linspace(0.0, 3000.0, 600)


def record() -> timing.Arrivals:
    x = DAYS / 1000
    year = 2 * np.pi * DAYS / timing.YEAR
    early, late = (DAYS < 1000).astype(float), (DAYS >= 1000).astype(float)
    design = np.stack(
        [np.ones(600), 1e8 * x, 1e16 * x**2, 1e-6 * np.sin(year), 500 * np.cos(year), early, late], axis=1
    )
    return timing.Arrivals(
        days=DAYS,
        residual=design @ [1e-6, 1e-14, 1e-22, 3.0, 4e-9, 0.0, 2e-6],
        sigma=np.full(600, 1e-7),
        design=design,
        names=("Offset", "F0", "F1", "ELONG", "ELAT", "early", "late"),
        basis=np.stack([early, late], axis=1),
        variance=np.full(2, 1e-14),
    )


def test_a_cut_drops_only_what_is_undetermined() -> None:
    got = period_sets.cut(record(), 4.0)
    if "ELONG" not in got.names or "ELAT" not in got.names or "F0" not in got.names or "F1" not in got.names:
        raise AssertionError(got.names)
    if "early" in got.names or len({"Offset", "late"} & set(got.names)) != 1 or got.basis.shape[1] != 1:
        raise AssertionError(got.names)


def test_a_cut_leaves_nothing_of_the_model_in_the_residuals() -> None:
    got = period_sets.cut(record(), 4.0)
    left = timing.Marginal(got).inner(got.residual, got.residual)
    if abs(float(left)) > 1e-3:
        raise AssertionError(left)
