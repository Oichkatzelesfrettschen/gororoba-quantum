"""Dense controls for projected covariance, missing cadences and bounded detection scores."""

import unittest

import numpy as np

from tess import inference_calibration as ic
from tess import pixel_localization as px


class InferenceCalibration(unittest.TestCase):
    def test_masked_sandwich_includes_nuisance(self):
        mask = np.array([[True, False, True], [True, True, True]])
        points = np.argwhere(mask)
        delta = points[:, None] - points
        cov = np.exp(-np.sum(delta**2, axis=2) / 2)
        y, x = np.mgrid[-1:2, -2:3]
        action = ic.spatial_action(mask, np.exp(-(x * x + y * y) / 2))
        np.testing.assert_allclose(action(np.eye(5)), cov, atol=1e-14)
        j = np.column_stack((np.ones(5), points))
        s = np.arange(1.0, 6.0)
        q = ic.project(j, s, action, interior=True)
        w = np.diag(s**-2)
        bread = np.linalg.inv(j.T @ w @ j)
        dense = bread @ j.T @ w
        np.testing.assert_allclose(q.influence @ j, np.eye(3), atol=1e-14)
        np.testing.assert_allclose(q.nominal, bread)
        np.testing.assert_allclose(q.covariance, dense @ cov @ dense.T)
        self.assertGreater(np.ptp(q.inflation), 0.1)
        self.assertLess(q.effective_rank, 3)

    def test_fail_closed(self):
        for j, s, interior in (
            (np.ones((3, 2)), np.ones(3), True),
            (np.eye(2), np.ones(2), False),
            (np.eye(2), [1, 0], True),
            (np.eye(2), [1, np.nan], True),
        ):
            with self.assertRaises(ValueError):
                ic.project(j, s, lambda a: a, interior=interior)
        for action in (lambda a: -a, lambda a: a[:1], lambda a: np.triu(np.ones_like(a))):
            with self.assertRaises(ValueError):
                ic.project(np.eye(2), np.ones(2), action, interior=True)
        with self.assertRaises(ValueError):
            ic.empirical_kernel(np.ones((2, 2)), np.ones((2, 2), bool))

    def test_empirical_normalization(self):
        keep = np.array([[True, False], [True, True]])
        kernel = ic.empirical_kernel(np.array([[1.0, np.nan], [2.0, 3.0]]), keep)
        np.testing.assert_allclose(kernel[1, 1], 2 / 3)
        dense = ic.spatial_action(keep, kernel)(np.eye(3))
        self.assertGreater(np.linalg.eigvalsh(dense).min(), 0.0)

    def test_cadence_and_nuisance(self):
        t = np.array([0.0, 1.0, 1.5, 8.0, 11.0])
        w = ic.innovations(t, 0.5, 0.95)
        cov = 0.95 ** (np.abs(t[:, None] - t) / 0.5)
        np.testing.assert_allclose(w @ cov @ w.T, np.eye(5), atol=1e-14)
        p = ic.contrast(w)
        np.testing.assert_allclose(p @ np.ones(5), 0, atol=1e-14)
        inv = np.linalg.inv(cov)
        np.testing.assert_allclose(p.T @ p, inv - np.outer(inv.sum(0), inv.sum(0)) / inv.sum(), atol=1e-13)
        for t_bad in ([0, 0], [1, 0], [0, np.nan]):
            with self.assertRaises(ValueError):
                ic.innovations(t_bad, 1, 0.5)

    def test_spatial_precision_after_constant_removal(self):
        covariance = np.array([[2.0, 0.6, 0.2], [0.6, 1.0, 0.1], [0.2, 0.1, 3.0]])
        white = np.linalg.solve(np.linalg.cholesky(covariance), np.eye(3))
        np.testing.assert_allclose(white @ covariance @ white.T, np.eye(3), atol=1e-14)
        precision = np.linalg.inv(covariance)
        target = precision - np.outer(precision.sum(0), precision.sum(0)) / precision.sum()
        transform = ic.contrast(white)
        np.testing.assert_allclose(transform.T @ transform, target, atol=1e-14)
        self.assertFalse(np.allclose(ic.contrast(np.eye(3)), target))

    def test_moving_path_and_zero_flux(self):
        t = np.linspace(0, 2, 15)
        path = np.column_stack((2 + 2 * t, 5 - t))
        x, y = np.arange(9) - path[:, 0, None], np.arange(9) - path[:, 1, None]
        p = np.array([0.1, -0.1, 0.25, 0.05, 10.0, 0.8])
        image = px.source_model(p, x, y, t - t.mean()).reshape(15, 9, 9)
        noise = np.sin(np.arange(image.size)).reshape(image.shape) * 1e-6
        background = np.arange(81).reshape(9, 9) + t[:, None, None]
        spatial = 0.15 ** np.abs(np.subtract.outer(np.arange(81), np.arange(81)))
        fit, stats = ic.motion_fit(image + noise + background, path, t, 1 / 7, 0.8, spatial)
        self.assertTrue(stats["valid"])
        np.testing.assert_allclose(p, fit, atol=1e-5)
        # Profile both nuisance axes directly in the dense precision metric.
        inv = np.linalg.inv(spatial)
        metric = inv - np.outer(inv.sum(0), inv.sum(0)) / inv.sum()
        temporal = ic.innovations(t, 1 / 7, 0.8)
        weight = temporal.T @ temporal
        weight -= np.outer(weight.sum(0), weight.sum(0)) / weight.sum()
        j = px.source_model(fit, x, y, t - t.mean(), derivative=True)
        applied = (weight @ j.T.reshape(6, len(t), 81) @ metric).reshape(6, -1)
        expected = np.linalg.inv(applied @ j) * stats["residual_variance"]
        np.testing.assert_allclose(stats["covariance"], expected, rtol=1e-8, atol=1e-20)
        _, empty = ic.motion_fit(np.zeros_like(image), path, t, 1 / 7, 0.8, spatial)
        self.assertIsNone(empty["covariance"])

    def test_tail_and_clip(self):
        self.assertGreater(ic.null_limits(298)[1], 0.01)
        self.assertLess(ic.null_limits(299)[1], 0.01)
        self.assertEqual(ic.null_limits(199)[0], 0.005)
        self.assertAlmostEqual(ic.clipped_ceiling(np.ones(24), 1.345), 1.345 * np.sqrt(24))
        self.assertLess(ic.clipped_ceiling(np.arange(24), 1.345), 1.345 * np.sqrt(24))
        with self.assertRaises(ValueError):
            ic.null_limits(0)
        with self.assertRaises(ValueError):
            ic.clipped_ceiling(np.zeros(4), 1.0)
