"""The score surface of a peak: the edges and the coverage of the search, the squares of motion, and the losses."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "docs" / "evidence" / "tess-tglc-star-model"), str(ROOT / "gororoba_quantum")]
import peak_trace  # noqa: E402


def core(shifts: list[np.ndarray], bins: int = 10, side: int = 20) -> Any:
    u, w = np.zeros((bins, side, side)), np.ones((bins, side, side))
    return SimpleNamespace(
        u=u, w=w, times=np.arange(bins), window=(0, side, 0, side), trials=[(1, 0, s) for s in shifts]
    )


class SurfaceTest(unittest.TestCase):
    flat = np.zeros((20, 20)), np.ones((20, 20))

    def test_a_path_that_leaves_the_images_reads_zero_and_not_the_far_side(self) -> None:
        still = np.zeros((10, 2), int)
        gone = still.copy()
        gone[:3, 0] = -8
        prep = core([still, gone])
        prep.u[:, 5, 15:] = 100.0  # where a negative column would wrap to
        prep.u[:, 5, 5] = 1.0
        best, spots = peak_trace.scores_about(prep, (5, 5), self.flat, 1.0)
        np.testing.assert_allclose(best, [10 / np.sqrt(10), 7 / np.sqrt(7)])
        np.testing.assert_array_equal(spots, [[5, 5], [5, 5]])

    def test_a_trial_with_too_few_bins_has_no_score(self) -> None:
        away = np.zeros((10, 2), int)
        away[1:, 1] = 40
        best, _ = peak_trace.scores_about(core([away]), (5, 5), self.flat, 1.0)
        self.assertEqual(best[0], -np.inf)

    def test_squares_hold_the_best_of_each_motion_and_are_read_by_east_and_north(self) -> None:
        rates = np.array([[10.0, 0.0], [12.0, 0.1], [12.0, -0.1], [10.0, 3.0], [40.0, 0.0]])
        surface = peak_trace.squares(np.array([6.0, 4.0, 5.0, 3.0, 5.9]), rates)
        read = peak_trace.read_at(surface, np.array([[0.0, 0.0], [2.0, 0.0], [0.0, 3.0], [1.0, 0.0], [30.0, 0.0]]))
        np.testing.assert_allclose(read, [6.0, 5.0, 3.0, 0.0, 0.0])


if __name__ == "__main__":
    unittest.main()
