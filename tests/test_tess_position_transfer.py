"""Finite controls for the transfer of position uncertainties and detector routing."""

import unittest
from itertools import combinations, product

import numpy as np

from tess import position_transfer as pt


class TestPositionTransfer(unittest.TestCase):
    def test_schedule_uses_disjoint_detector_pixels(self):
        self.assertEqual(len(pt.SITES), 20)
        self.assertEqual(len(pt.SITES) * len(pt.MOTIONS) * len(pt.WIDTHS) * len(pt.px.FLUXES), 160)
        old = pt.mp.SITES + pt.px.SITES
        for a, b in [*combinations(pt.SITES, 2), *product(pt.SITES, old)]:
            self.assertGreater(max(abs(a[0] - b[0]), abs(a[1] - b[1])), 2 * (pt.mp.HALF + pt.mp.BLEED_HALF))

    def test_width_perturbation_preserves_flux_and_the_original_kernel(self):
        original = np.zeros((2, 19, 19))
        path = np.array([[8.3, 9.1], [9.0, 10.0]])
        expected = pt.mp.plant(original, path, 11.2)
        np.testing.assert_array_equal(pt.plant(original, path, 11.2, 0.8), expected)
        wider = pt.plant(original, path, 11.2, 1.0)
        np.testing.assert_allclose(wider.sum((1, 2)), 11.2, atol=1e-13, rtol=0)
        self.assertLess(wider.max(), expected.max())
        np.testing.assert_array_equal(pt.plant(original, path, 0, 1.0), original)
        with self.assertRaises(ValueError):
            pt.plant(original, path, 1.0, 0.0)

    def test_empirical_radius_uses_77th_error_and_long_axis(self):
        covariance = np.diag([1.0, 1.0, 16.0, 1.0, 1.0, 1.0])
        covariance[:2, :2] = [[5, 4], [4, 5]]
        fit = {"valid": True, "covariance": covariance}
        rows = [
            {
                "site": j % 5,
                "outcome": "detected",
                "flux_e_s": 29.12,
                "joint": dict(fit, reference_error_px=3 * (80 - j), velocity_error_px_day=8 * (j + 1)),
            }
            for j in range(80)
        ]
        self.assertEqual(pt.calibrate(rows), {"position": 77.0, "velocity": 154.0})
        with self.assertRaises(ValueError):
            pt.calibrate(rows[:-1])
        with self.assertRaises(ValueError):
            pt.radial_scales(dict(fit, covariance=np.ones((6, 6))))
        rows[0]["joint"]["valid"] = False
        with self.assertRaises(ValueError):
            pt.calibrate(rows)

    def test_circle_and_ellipse_have_separate_coverage(self):
        fit = {
            "valid": True,
            "covariance": np.diag([1, 4, 1, 1, 1, 1]),
            "reference_error_px": 3.0,
            "velocity_error_px_day": 5.0,
        }
        errors = {"position": np.array([3, 0]), "velocity": np.array([0, 5])}
        result = pt.transferred_intervals(fit, errors, {"position": 2.5, "velocity": 5.0})
        self.assertFalse(result["position"]["nominal_ellipse"])
        self.assertTrue(result["position"]["nominal_circle"])
        self.assertFalse(result["velocity"]["nominal_circle"])
        self.assertTrue(result["velocity"]["scaled_circle"])

    def test_route_depends_only_on_clipping_and_keeps_failures(self):
        self.assertEqual(pt.routes(0)["routed_joint"], "huber")
        self.assertEqual(pt.routes(1)["routed_joint"], "joint")
        self.assertEqual(pt.routes(1)["routed_raw"], "raw")
        with self.assertRaises(ValueError):
            pt.routes(-1)
        success = {"localized": True, "trajectory": True}
        rows = [
            {
                "outcome": "detected",
                "routes": pt.routes(k),
                "fully_clipped_paths": k,
                "huber": success,
                "raw": success,
                "joint": {"valid": False},
            }
            for k in (0, 1)
        ]
        summary = pt.summarize(rows)
        self.assertEqual(summary["detected"], 2)
        self.assertEqual(summary["fits"]["routed_joint"]["trajectory"], 1)
        self.assertEqual(summary["fits"]["routed_raw"]["trajectory"], 2)
        self.assertEqual(summary["fits"]["joint"]["valid"], 0)
        self.assertIsNone(summary["intervals_on_valid_joint"]["position"]["median_radius"])


if __name__ == "__main__":
    unittest.main()
