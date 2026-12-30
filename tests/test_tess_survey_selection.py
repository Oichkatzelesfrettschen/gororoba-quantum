"""Bounded controls for the sector 19 retained injection replay and the prospective paired design."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model/survey-response"
sys.path.insert(0, str(HERE))
import selection as survey  # noqa: E402


def test_likelihood_equations_and_batched_bits() -> None:
    samples = np.array([[3, 4, 5, 6, 7], [6, 6, 6, 6, 15]], dtype=float)
    loc, scales = survey.fit(samples)
    for i, x in enumerate(samples):
        single = survey.fit(x)
        np.testing.assert_array_equal([loc[i], scales[i]], single)
        w = [math.exp((loc[i] - v) / scales[i]) for v in x]
        np.testing.assert_allclose(sum(w), len(x), atol=1e-12, rtol=0)
        np.testing.assert_allclose(
            scales[i], sum(v * (1 - wi) for v, wi in zip(x, w, strict=True)) / len(x), atol=1e-12, rtol=0
        )
        t = survey.threshold(*single, 64)
        np.testing.assert_allclose(math.exp(-64 * math.exp((loc[i] - t) / scales[i])), 0.5, atol=1e-12, rtol=0)


def test_invalid_null_and_empty_interval() -> None:
    for x in ([3, 3], [1, np.inf], [2, np.nan], [3]):
        with pytest.raises(ValueError, match="maxima"):
            survey.fit(np.array(x))
    with pytest.raises(ValueError, match="count"):
        survey.wilson(0, 0)
    np.testing.assert_allclose(survey.wilson(0, 16), [0, 0.193608], atol=1e-6)
    np.testing.assert_allclose(survey.wilson(16, 16), [0.806392, 1], atol=1e-6)


def test_missing_peak_stays_in_denominator_and_duplicate_site_fails() -> None:
    sites = survey.lattice()
    rows = [
        {"column": str(x), "row": str(y), survey.FACTOR: str(f), "delta_au": str(d), "peak_score": "9.000"}
        for x, y, f, d in sites
    ]
    rows[0]["peak_score"] = "nan"
    scores = survey.peaks(rows, sites)
    cell = survey.cells(sites, scores > 7, scores > 8, np.isnan(scores))[0]
    np.testing.assert_equal([cell[k] for k in ("planted", "listed", "forced", "unlisted")], [16, 15, 15, 1])
    with pytest.raises(ValueError, match="grid7 site"):
        survey.peaks(rows[1:] + [rows[1]], sites)
    rows[0]["delta_au"] = "45"
    with pytest.raises(ValueError, match="grid7 site"):
        survey.peaks(rows, sites)


def test_reversed_core_identity() -> None:
    maxima = [
        {"core": c, "column": str(45 + j % 8 * 256), "row": str(1 + j // 8 * 256), "value": str(j)}
        for j, c in enumerate(survey.CORES)
    ]
    np.testing.assert_equal(survey.reversed_maxima(maxima[::-1]), np.arange(64))
    maxima[0]["column"] = "301"
    with pytest.raises(ValueError, match="outside its core"):
        survey.reversed_maxima(maxima)


def test_omit_one_core_uses_its_own_four_sites_in_each_arm() -> None:
    x = np.tile(np.linspace(4, 6, 64), (3, 1))
    scores = np.zeros((3, 256))
    scores[1, 4:8] = 20
    for r in survey.omitted(x, scores).values():
        np.testing.assert_equal(r[9]["gain_over_15_range"], [0, 4])
        np.testing.assert_equal(r[9]["nonpositive_gain_omissions"], ["1,0"])


def test_reference_compares_cells_even_when_the_margins_agree() -> None:
    counts = {"planted": 16, "listed": 11, "forced": 9}
    expected = {15: {"T": 7.2, "cells": [dict(counts, factor=0.75, au=33)]}}
    row = {
        "box_px": "15",
        survey.FACTOR: "0.75",
        "delta_au": "33",
        "threshold": "7.200",
        "injections": "16",
        "listed": "11",
        "forced": "9",
    }
    survey.check_reference([row], None, expected)
    with pytest.raises(ValueError, match="record 25"):
        survey.check_reference([dict(row, forced="10")], None, expected)


def test_design_preserves_distinct_sites_and_rejects_density() -> None:
    design = survey.pilot()
    sites = {(pair[k], pair["row"]) for pair in design["sites"] for k in ("edge_column", "interior_column")}
    np.testing.assert_equal(len(sites), 16)
    for distance in (33, 60):
        rates = [t["east_au_per_day"] for t in design["tracks"] if t["au"] == distance]
        np.testing.assert_equal(rates, [-rates[2], 0, rates[2]])
        np.testing.assert_array_less(0, rates[2])
    record = {"camera_ccd": {}, "matched_pilot": design, "selection": {"density": 1, "unmeasured": ["follow-up"]}}
    with pytest.raises(ValueError, match="density"):
        survey.validate(record)


def test_detector_transfer_excludes_held_ccd_and_preserves_shared_cores():
    import tail_transfer

    maxima = np.tile(np.arange(64, dtype=float), (3, 3, 1))
    before = tail_transfer.diagnose(maxima)["held_out"]["1/3"]
    maxima[0, :, 0] = 10000
    after = tail_transfer.diagnose(maxima)["held_out"]["1/3"]
    np.testing.assert_equal(before["median_maximum_cut"], after["median_maximum_cut"])
    np.testing.assert_equal(after["above_cut"], [1] * 3)
    np.testing.assert_equal(after["different_cores_above_any_cut"], 1)
    with pytest.raises(ValueError, match="grid"):
        tail_transfer.diagnose(maxima[:2])
