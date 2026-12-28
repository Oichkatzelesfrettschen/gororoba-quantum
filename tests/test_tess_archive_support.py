"""Six-state orbit propagation on bounded, deterministic fixtures."""

import runpy
import unittest
from pathlib import Path

import numpy as np

SCRIPT = Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model/survey-response/archive_support.py"
projection = runpy.run_path(str(SCRIPT))["projection"]


class ArchiveSupportTest(unittest.TestCase):
    def test_known_tangent_plane_covariance(self):
        # Twelve opposite unit vectors give sample covariance 2/11 times identity.
        states = np.vstack([np.eye(6), -np.eye(6)])
        response = np.array([[1, 2, 3, 4, 5, 6], [0, -1, 2, -3, 4, -5]])
        scale = np.deg2rad(1 / 3600)

        def line(state):
            east, north = (response @ state) * scale
            return np.array([[np.sqrt(1 - east**2 - north**2), east, north]])

        place, cov = projection(states, line)
        np.testing.assert_allclose(place, [[0, 0]], atol=1e-14)
        np.testing.assert_allclose(cov[0], (response @ response.T) * (2 / 11), rtol=1e-12)

    def test_rejects_missing_or_dependent_directions(self):
        states = np.vstack([np.eye(6), -np.eye(6)])
        states[:, -1] = states[:, -2]
        for bad in (states, states[:, :5], states[:0]):
            with self.assertRaises(ValueError):
                projection(bad, lambda _: self.fail("propagation ran without six state directions"))

    def test_footprint_orientation_and_gap(self):
        margin = runpy.run_path(str(SCRIPT))["margin"]
        box = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]])
        for vertices in (box, box[::-1]):
            self.assertAlmostEqual(margin([0, 0], vertices), 3600)
            self.assertAlmostEqual(margin([1, 0], vertices), 0)
            self.assertAlmostEqual(margin([2, 0], vertices), -3600)
