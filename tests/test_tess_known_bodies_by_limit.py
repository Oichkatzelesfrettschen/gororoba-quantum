"""Seed-free tests of the known-body census by limit: the largest-miss track fit and the reversal guard of grid-cost."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model/search-limits"))

import known_bodies_by_limit as census  # noqa: E402


class LargestMissFit(unittest.TestCase):
    def test_curved_track_within_cut_by_minimax(self) -> None:
        # A stationary body plus the east offsets 0.36 t^2 + 0.1 t^3 px at t = -2..2 d: the least-squares rate
        # 0.34 px/d misses by 1.56 px, the minimax rate 0.40 px/d by 1.44 px, so only the minimax fit passes 1.5 px.
        tau = np.array([-2.0, -1.0, 0.0, 1.0, 2.0])
        frame = census.tangent_frame(np.array([[1.0, 0.0, 0.0]]))
        shift = np.zeros((len(tau), 3))
        true_px = np.zeros((1, len(tau), 2))
        true_px[0, :, 0] = 0.36 * tau**2 + 0.1 * tau**3
        _, miss = census.node_matches(true_px, frame, tau, shift, 40.0)
        self.assertLess(miss[0], census.MATCH_PX)
        self.assertAlmostEqual(miss[0], 1.44, delta=0.01)

    def test_straight_track_fits_exactly(self) -> None:
        tau = np.linspace(-12.0, 12.0, 25)
        frame = census.tangent_frame(np.array([[0.6, 0.8, 0.0]]))
        n0, east, north = frame
        shift = np.zeros((len(tau), 3))
        velocity = 2e-3 * east + 1e-3 * north
        path = 40.0 * n0[:, None, :] + tau[None, :, None] * velocity[:, None, :]
        true_px = census.offsets_px(path, n0, east, north)
        speed, miss = census.node_matches(true_px, frame, tau, shift, 40.0)
        self.assertLess(miss[0], 1e-6)
        self.assertAlmostEqual(speed[0], float(np.hypot(2e-3, 1e-3)), places=9)


class ReversalGuard(unittest.TestCase):
    def test_disk_factor_enters_the_guard(self) -> None:
        rows = census.grid_cost()
        base = [r for r in rows if r["floor_au"] == 30.0 and r["ceiling_au"] < 150.0 and r["disk_factor"] == 1.0]
        self.assertTrue(base[0]["reversal_guard_ok"])
        for row in rows:
            if row["disk_factor"] > 1.0:
                self.assertFalse(row["reversal_guard_ok"], row)


if __name__ == "__main__":
    unittest.main()
