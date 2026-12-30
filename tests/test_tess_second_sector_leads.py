"""Tests of the closer look at the two leads of the sector 45 search."""

from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path

import numpy as np

SOURCE = Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model/second_sector_leads.py"
SPEC = importlib.util.spec_from_file_location("second_sector_leads", SOURCE)
if SPEC is None or SPEC.loader is None:
    raise ImportError(SOURCE)
LEADS = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = LEADS
SPEC.loader.exec_module(LEADS)


def test_the_tail_gives_back_the_count_of_an_exponential() -> None:
    values = [5.0 - 0.25 * math.log((k + 0.5) / 1000) for k in range(1000)]
    got = LEADS.expected(values, 5.0 + 0.25 * math.log(1000), 200)
    if not 0.9 < got < 1.1:
        raise AssertionError(got)


def test_a_residual_counts_once() -> None:
    rows = [{"column": str(c), "row": "10"} for c in (100, 110, 125, 119, 200)]
    if LEADS.apart(rows, 3).tolist() != [[100, 10], [125, 10], [200, 10]]:
        raise AssertionError(LEADS.apart(rows, 3))


def test_the_sky_goes_back_to_the_pixels_it_came_from() -> None:
    at = [(c, r) for c in range(100, 2100, 400) for r in range(100, 2100, 400)]
    sky = [(80 + 0.006 * c + 1e-7 * c * r, 30 - 0.006 * r + 2e-7 * c * c) for c, r in at]
    rows = [
        {"column": str(c), "row": str(r), "ra": str(a), "dec": str(d)} for (c, r), (a, d) in zip(at, sky, strict=True)
    ]
    c, r = 1234.0, 567.0
    got = LEADS.sector19_pixels(
        rows, np.array([80 + 0.006 * c + 1e-7 * c * r]), np.array([30 - 0.006 * r + 2e-7 * c * c])
    )
    if not np.allclose(got, [[c, r]], atol=0.1):
        raise AssertionError(got)


def test_a_body_that_stands_still_keeps_its_place_in_the_middle_of_the_sector() -> None:
    peak = {"column": "323", "row": "169", "delta_au": "77.812", "v_east_au_day": "0", "v_north_au_day": "0"}
    path = LEADS.Orbit(peak).path()
    if not np.allclose(path[50], [323, 169], atol=0.01) or np.ptp(path[:, 1]) < 40:
        raise AssertionError(path[[0, 50, 100]])


def test_the_distance_of_a_peak_does_not_place_a_known_body_in_the_other_sector() -> None:
    forward = LEADS.peaks(LEADS.read.FORWARD)
    if LEADS.missed("84922 (2003 VS2)", "ccd4", forward) < 500:
        raise AssertionError("the place is near: the text says that it is not")


def test_the_retained_leads_follow_from_the_tables() -> None:
    if LEADS.main(["report", "--check"]) != 0:
        raise AssertionError("the leads differ")
