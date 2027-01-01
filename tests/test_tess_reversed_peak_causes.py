"""The causes of a high reversed peak, each on a peak made to have it (reversed_peak_causes)."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs" / "evidence" / "tess-tglc-star-model"))
import reversed_peak_causes as causes  # noqa: E402

BINS = 40


def peaks(count: int) -> dict[str, np.ndarray]:
    """Peaks on a path along a row, one pixel a bin, with even weights and scores and one null for all shells."""
    path = np.stack([np.stack([500.0 + np.arange(BINS), np.full(BINS, 700.0)])] * count)
    bins = np.ones((count, 2, BINS))
    shell = np.zeros(count, int)
    ones = np.ones(count)
    return {
        "path": path,
        "bins": bins,
        "kappa": np.array(1.0),
        "shell": shell,
        "scale": ones,
        "shell_scale": np.ones((count, 4)),
        "typical": np.full(count, float(BINS)),
    }


class ExcessTest(unittest.TestCase):
    def test_the_bins_by_a_star_are_held_against_their_share_of_the_weight(self) -> None:
        held = peaks(2)
        star = np.array([[510.0, 700.0]])
        near = np.abs(held["path"][0, 0] - 510.0) <= causes.NEAR
        held["bins"][1, 0, near] += 2.0
        share = near.sum() / BINS
        flat, raised = causes.excesses(held, star)
        self.assertAlmostEqual(flat, 0.0, places=12)
        added = 2.0 * near.sum() * (1 - share)
        self.assertAlmostEqual(raised, added / np.sqrt(BINS * share * (1 - share)), places=12)

    def test_a_path_without_a_star_or_with_too_few_bins_does_not_count(self) -> None:
        held = peaks(1)
        self.assertTrue(np.isnan(causes.excesses(held, np.array([[1500.0, 700.0]]))[0]))
        self.assertTrue(np.isnan(causes.excesses(held, np.array([[495.5, 700.0]]))[0]))

    def test_moved_stars_count_each_peak_once_in_the_error(self) -> None:
        held = peaks(6)
        held["bins"][:, 0, :8] += np.arange(6)[:, None]
        own = causes.excesses(held, np.array([[500.0, 700.0]]))
        with mock.patch.object(causes, "moved", return_value=[np.array([20.0, 0.0])]):
            once = causes.star_gap(held, np.array([[500.0, 700.0]]))
            moved = causes.excesses(held, np.array([[520.0, 700.0]]))
        with mock.patch.object(causes, "moved", return_value=[np.array([20.0, 0.0])] * 8):
            eight = causes.star_gap(held, np.array([[500.0, 700.0]]))
        np.testing.assert_allclose(once, eight)
        np.testing.assert_allclose(once, [(own - moved).mean(), (own - moved).std(ddof=1) / np.sqrt(6)])


class ClassTest(unittest.TestCase):
    def test_each_cause_is_named_and_the_first_one_wins(self) -> None:
        held = peaks(5)
        held["shell"][0] = held["shell"][1] = causes.FAR_SHELL
        held["shell_scale"][0, causes.FAR_SHELL] = 2.0
        near = np.abs(held["path"][0, 0] - 510.0) <= causes.NEAR
        held["bins"][0, 0, near] += 2.0
        held["bins"][1, 0, near] += 2.0
        held["typical"][3] = 3.0 * BINS
        rows = [{"value": "8.0", "column": "900", "row": "700"} for _ in range(5)]
        rows[2]["column"] = "60"
        with mock.patch.object(causes, "star_places", return_value=np.array([[510.0, 700.0]])):
            named = causes.causes("45", held, rows, 7.0)
        self.assertEqual(named, ["far trial", "star on the path", "edge", "thin", "none of these"])


class CountTest(unittest.TestCase):
    def test_a_listed_peak_takes_the_scale_of_its_own_shell(self) -> None:
        held = peaks(2)
        held["shell"][1] = causes.FAR_SHELL
        held["shell_scale"][1, causes.FAR_SHELL] = 1.25
        found = causes.rescaled(held, [{"value": "6.0"}, {"value": "6.0"}])
        self.assertEqual([float(r["value"]) for r in found], [6.0, 4.8])
        place = {"column": "1", "row": "2"}
        listed = [place | {"delta_au": far, "value": "6.0"} for far in ("30", "90")]
        searched = [place | {"delta_au": "90", "value": "5.0"}]
        np.testing.assert_allclose(causes.against_search(listed, searched), [1.2])

    def test_far_peaks_count_among_the_highest_of_each_core(self) -> None:
        rows = [
            {"core": core, "value": str(value), "delta_au": str(far)}
            for core, value, far in (("0,0", 5, 90), ("0,0", 6, 40), ("0,0", 7, 80), ("0,1", 4, 100), ("0,1", 9, 30))
        ]
        self.assertEqual([causes.beyond(rows, n) for n in (1, 2, 3)], [1, 2, 3])

    def test_a_planted_body_is_found_within_two_pixels_over_the_bar(self) -> None:
        first = causes.ccd.grid7_injections(causes.AREA[0][0], causes.AREA[1][0])[0]
        row = {"column": str(first[0] + 1), "row": str(first[1] + 1), "value": "7.5"}
        self.assertEqual(sum(causes.found_bodies([row], 7.0)), 1)
        self.assertEqual(sum(causes.found_bodies([row], 7.5)), 0)
        self.assertEqual(sum(causes.found_bodies([row | {"column": str(first[0] + 3)}], 7.0)), 0)


if __name__ == "__main__":
    unittest.main()
