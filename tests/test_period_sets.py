"""The cut of a pulsar's record keeps every model column that the remaining arrivals determine."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "docs/evidence/spectra-arrival-times"))

import period_sets  # noqa: E402
import period_sets_score as scorer  # noqa: E402

from spectra import timing  # noqa: E402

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


def row(span: float, named: int, right: int, last: int = 0, first: int = 180) -> dict:
    def part(n: int, r: int, gap: float) -> dict:
        kind = {"covered": 200, "named": n, "named_right": r, "trials": 200}
        return {"random": kind, "300_d": kind, "longest_gap_days": gap}

    cuts = {"cuts": {"3.5": part(last, last, 490.0), "first 3.5": part(first, first, 120.0)}} if span >= 6 else {}
    return {"pulsar": "x", "span_years": span, **part(named, right, 490.0), **cuts}


def test_the_scorer_counts_trials_without_a_name_as_failures() -> None:
    silent = scorer.score([row(8, 200, 200)] * 8 + [row(4, 20, 20)] * 4)
    if (silent["P2"][0], silent["P3"][0], silent["P3a"][0], silent["P3b"][0]) != ("pass", "fail", "pass", "fail"):
        raise AssertionError(silent)
    wrong = scorer.score([row(8, 200, 150)] * 8 + [row(4, 200, 200)] * 4)
    if (wrong["P2"][0], wrong["P5"][0]) != ("fail", "fail"):
        raise AssertionError(wrong)


def test_the_scorer_separates_the_gap_from_the_span() -> None:
    for first, want in ((180, ("pass", "pass")), (20, ("fail", "fail"))):
        got = scorer.score_gaps([row(8, 200, 200, last=0, first=first)] * 6)
        if (got["P8"][0], got["P9"][0]) != want:
            raise AssertionError(got)


def test_the_error_of_the_wrong_names_follows_the_spread_between_pulsars() -> None:
    share, error = scorer.wrong([row(8, 100, 90), row(8, 100, 100)], "300_d")
    if abs(share - 0.05) > 1e-12 or abs(error - 0.05) > 1e-12:
        raise AssertionError((share, error))
    if scorer.wrong([row(8, 0, 0)], "300_d")[0] != 0.0:
        raise AssertionError("no name, and still a wrong one")
