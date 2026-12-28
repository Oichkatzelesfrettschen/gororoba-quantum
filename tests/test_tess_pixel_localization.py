"""Finite checks for the fixed TESS detection decision and native-pixel fit."""

import unittest
from itertools import product

import numpy as np

from tess import pixel_localization as px


class TestPixelLocalization(unittest.TestCase):
    def test_schedule_and_control_footprints(self):
        self.assertEqual((len(px.SITES), len(set(px.SITES)), len(px.HELD)), (50, 50, 6))
        self.assertEqual(len(px.BANK) * len(px.mp.OFFSETS), 200)
        self.assertEqual(len(px.INJECTIONS) * len(px.HELD) * len(px.PHASES) * len(px.FLUXES), 192)
        for a, b in product(px.SITES, px.mp.SITES):
            self.assertGreater(max(abs(a[0] - b[0]), abs(a[1] - b[1])), 2 * (px.mp.HALF + px.mp.BLEED_HALF))
        self.assertTrue(set(px.BANK).isdisjoint(px.INJECTIONS))

    def test_bin_membership_and_mask(self):
        frames = np.arange(12.0).reshape(3, 2, 2)
        labels = np.array([0, 0, 1])
        mask = np.zeros((2, 2, 2), dtype=bool)
        mask[0, 1, 1] = True
        expected = np.array([[[2, 3], [4, np.nan]], [[8, 9], [10, 11]]])
        np.testing.assert_array_equal(px.combine(frames, labels, mask), expected)
        with self.assertRaises(ValueError):
            px.combine(frames, labels[:-1], mask)

    def test_profile_and_normalized_derivatives(self):
        dt = np.linspace(-1, 1, 9)
        x = np.arange(-4, 5) - dt[:, None] * 1.17
        y = np.arange(-3, 5) + dt[:, None] * 0.73
        theta = np.array([0.23, -0.36, 0.17, -0.28, 4.1, 1.12])
        signal = px.source_model(theta, x, y, dt)
        np.testing.assert_allclose(signal.sum(axis=1), theta[4], atol=1e-13, rtol=0)
        data = signal + dt[:, None] * 2 + np.arange(signal.shape[1])
        np.testing.assert_allclose(px.profile(data), px.profile(signal), atol=4e-14, rtol=0)
        analytic = px.source_model(theta, x, y, dt, derivative=True)
        for k, step in enumerate(1e-5 * np.eye(len(theta))):
            plus = px.source_model(theta + step, x, y, dt)
            minus = px.source_model(theta - step, x, y, dt)
            numeric = px.profile((plus - minus) / 2e-5).ravel()
            np.testing.assert_allclose(analytic[:, k], numeric, atol=2e-10, rtol=0)

    def test_joint_fit_recovers_native_signal_and_profiles_nuisances(self):
        dt = np.linspace(-1.4, 1.4, 19)
        seed = np.column_stack((17 + dt * 3, 16 + dt))
        theta = np.array([0.21, -0.23, 0.31, -0.28, 12.2, 0.8])
        truth = seed + theta[:2] + dt[:, None] * theta[2:4]
        yy, xx = np.indices((34, 34))
        frames = xx**2 + yy * 2 + 12 * dt[:, None, None]
        frames += 1e-4 * np.sin(dt[:, None, None] * xx * yy)
        planted = px.mp.plant(frames, truth, theta[4])
        fit = px.joint_fit(planted, seed, dt)
        self.assertTrue(fit["valid"])
        self.assertEqual(fit["rank"], len(theta))
        self.assertEqual(fit["residual_dof"], 18 * (fit["pixels_per_frame"] - 1) - 6)
        np.testing.assert_allclose(fit["parameters"], theta, atol=5e-4, rtol=0)
        self.assertGreater(np.linalg.eigvalsh(fit["covariance"]).min(), 0)
        planted[:, 16, 16] = np.nan
        with self.assertRaises(ValueError):
            px.joint_fit(planted, seed, dt)

    def test_degeneracy_and_boundaries_suppress_intervals(self):
        for matrix, interior in ((np.ones((10, 6)), True), (np.eye(6), False)):
            result = px.curvature(matrix, 1.0, 21, interior=interior)
            self.assertFalse(result["valid"])
            self.assertIsNone(result["covariance"])
        full = px.curvature(np.eye(6) * 2.0, 9, 36, interior=True)
        np.testing.assert_array_equal(full["covariance"], np.eye(6) / 16)

    def test_detections_do_not_depend_on_fit_or_plant_labels(self):
        null = {"available": True, "bins": [1, 2], "huber": {"score": 3.0}}
        controls = list(range(19))
        hit = dict(null, huber={"score": 19.0})
        self.assertEqual(px.classify(hit, null, controls), "detected")
        self.assertEqual(px.classify(hit, hit, controls), "unplanted_alarm")
        self.assertEqual(px.classify(null, null, controls), "below_threshold")
        self.assertEqual(px.classify(hit, null, controls[:-1]), "uncalibrated")
        with self.assertRaises(ValueError):
            px.classify(hit, dict(null, bins=[2, 3]), controls)

    def test_displacement_errors_and_coverage_use_distinct_targets(self):
        truth = np.zeros((3, 2))
        path = np.array([[0, 0], [4, 0], [0.5, 0]])
        errors = px.errors(path, truth, 1.0)
        self.assertTrue(errors["localized"])
        self.assertFalse(errors["trajectory"])
        fit = {"covariance": np.eye(6), "parameters": [0, 0, 0, 0, 2, px.mp.SIGMA]}
        self.assertEqual(
            px.coverage(path, truth, 1.0, 5, fit), {"position": True, "velocity": False, "flux": False, "sigma": True}
        )


if __name__ == "__main__":
    unittest.main()
