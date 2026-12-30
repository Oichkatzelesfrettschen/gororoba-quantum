"""The planted bodies between pixels and on the move (faint_motion), and the fit that a planted pair shares with a
real one."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "docs" / "evidence" / "tess-tglc-star-model"), str(ROOT / "gororoba_quantum")]
import faint_motion as faint  # noqa: E402

from tess import sector_link  # noqa: E402


class LayoutTest(unittest.TestCase):
    def test_bodies_fill_the_pixel_and_move_at_orbital_speed(self) -> None:
        sites = [(s, rate) for i, j in faint.EVERY for s, rate in faint.moving_sites(i, j, 45, 1).items()]
        self.assertEqual(len(sites), 512)
        part = np.array([[s[0], s[1]] for s, _ in sites]) % 1.0
        for axis in part.T:
            self.assertGreater(np.histogram(axis, 4, (0, 1))[0].min(), 100)
        speed = np.array([rate / sector_link.AS * s[3] / np.sqrt(sector_link.GM / s[3]) for s, rate in sites])
        self.assertGreater(speed.min(), 0.79)
        self.assertLess(speed.max(), 1.11)

    def test_a_body_without_a_peak_near_it_is_not_found(self) -> None:
        far = [{"column": "110", "row": "100", "value": "9.0"}]
        row = faint.matched((100.3, 100.4, 0.55, 45.0), 0.0, far, "45", None)
        self.assertEqual(row["score"], "-")


class FitTest(unittest.TestCase):
    def fit(self, slips: tuple[list[float], list[float]], turns: list[list[float]]) -> float:
        n = 2 * faint.peak_trace.HALF + 1
        y, x = np.mgrid[:n, :n] - faint.peak_trace.HALF
        face = np.maximum(6.0 - np.hypot(x, y), 0.0)
        held = {"19": (face[None], np.array([slips[0]])), "45": (face[None], np.array([slips[1]]))}
        with mock.patch.object(faint, "surfaces", held.__getitem__):
            return float(faint.fitted(np.array(turns, float))[0])

    def test_the_loss_at_the_true_orbit_is_that_of_both_errors(self) -> None:
        # peaks 2 and 1 arcsec a day off the truth: the true motions score 4 and 5 where the peaks score 6
        self.assertAlmostEqual(self.fit(([2.0, 0.0], [0.0, -1.0]), [[0, 0, 0, 0]]), 72 - 16 - 25)

    def test_an_orbit_that_turns_to_the_peaks_loses_nothing(self) -> None:
        self.assertAlmostEqual(self.fit(([2.0, 0.0], [0.0, -1.0]), [[0, 0, 0, 0], [2, 0, 0, -1]]), 0.0)

    def test_the_model_of_the_linker_takes_the_nearest_orbit(self) -> None:
        turns = np.array([[0.0, 0.0, 0.0, 0.0], [2.1, 0.0, 0.0, 0.0]])
        chi = faint.least_chi(turns, np.array([[2.1, 2.1], [0.0, 0.0]]), np.array([[0.0, 1.05]]))
        np.testing.assert_allclose(chi, [[5.0], [1.0]])


if __name__ == "__main__":
    unittest.main()
