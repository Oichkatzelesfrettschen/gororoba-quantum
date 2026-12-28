"""Synthetic population controls. No fixture stands for a measurement of either model."""

from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model/survey-response"
sys.path.insert(0, str(HERE))
import population as pop  # noqa: E402

CELL = ("1/4", Fraction("0.65"), Fraction(33))


def example() -> pop.Record:
    return {
        "model": "CFEPS L7",
        "sector": 19,
        "source_sha256": "a" * 64,
        "projection_sha256": "b" * 64,
        "expected_bodies": "10",
        "unknown_bodies": "2",
        "cells": [
            {
                "camera_ccd": "1/4",
                "factor": "0.65",
                "au": 33,
                "east_au_day": 0,
                "north_au_day": 0,
                "phase_x": 0,
                "phase_y": 0,
                "spatial_law": "uniform_cell_sites",
                "psf": "matched",
                "stage": "post_subtraction",
                "bodies": "8",
            }
        ],
    }


@pytest.mark.parametrize("name", pop.MODELS)
def test_projected_misses_and_unknown_mass_balance(name: str) -> None:
    model = dict(example(), model=name)
    total, weights = pop.projected(model)
    result = pop.bounds({CELL: Fraction(1, 4)}, total, weights)
    expected = {
        "expected_bodies": "10",
        "unsupported_bodies": "2",
        "expected_listed": ["2", "4"],
        "expected_missed": ["6", "8"],
        "missed_fraction": ["3/5", "4/5"],
    }
    if result != expected:
        pytest.fail(f"partial identification failed: {result}")


@pytest.mark.parametrize(
    ("parameter", "value"),
    [
        ("factor", "0.650001"),
        ("au", "33.1"),
        ("camera_ccd", "1/3"),
        ("east_au_day", "0.00000001"),
        ("north_au_day", "-0.00000001"),
        ("phase_x", "0.5"),
        ("phase_y", "0.5"),
        ("psf", "stellar"),
        ("stage", "pre_subtraction"),
        ("spatial_law", "uniform_sky"),
    ],
)
def test_unsupported_projection_keeps_full_mass(parameter: str, value: str) -> None:
    model = example()
    model["cells"][0][parameter] = value
    total, weights = pop.projected(model)
    result = pop.bounds({CELL: Fraction(1, 4)}, total, weights)
    if result["missed_fraction"] != ["0", "1"] or result["unsupported_bodies"] != "10":
        pytest.fail("unsupported mass was discarded or mapped onto a supported site")


def test_invalid_denominators_and_mixed_policies_fail() -> None:
    model = example()
    for bad in (
        dict(model, unknown_bodies="0"),
        dict(model, unknown_bodies="-1"),
        dict(model, expected_bodies="8", unknown_bodies="1"),
        dict(model, expected_bodies=10.0),
        dict(model, sector=73),
        dict(model, cells=model["cells"] * 2, expected_bodies=18),
        dict(model, historical_detections=2),
        dict(model, source_sha256="unknown"),
    ):
        with pytest.raises(ValueError):
            pop.projected(bad)
    with pytest.raises(ValueError, match="density|normalize"):
        pop.validate({"sky_density": "0.1"})


def test_mixture_bound_uses_matched_differences() -> None:
    adjacent = ("1/4", Fraction("0.75"), Fraction(33))
    baseline = {CELL: Fraction(1, 8), adjacent: Fraction(1, 2)}
    other = {CELL: Fraction(1, 4), adjacent: Fraction(3, 8)}
    change = pop.contrast(baseline, other)
    if change["difference_in_listed_fraction"] != ["-1/8", "1/8"]:
        pytest.fail("contrast separated the two policies' weights")
    with pytest.raises(ValueError, match="support"):
        pop.contrast(baseline, {CELL: Fraction(1, 4)})
    with pytest.raises(ValueError, match="duplicate JSON key"):
        pop.unique_keys([("bodies", 1), ("bodies", 2)])
