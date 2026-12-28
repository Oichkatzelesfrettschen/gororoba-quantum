"""Regression checks for site-wise calibration, denominator loss and timing."""

import unittest
from itertools import combinations, product

import numpy as np

from tess import velocity_coverage as vc


class TestVelocityCoverage(unittest.TestCase):
    def test_held_sites_avoid_prior_crops_including_bleed_rows(self):
        old = vc.pt.SITES + vc.px.SITES + vc.mp.SITES
        self.assertEqual(len(vc.SITES), 30)
        for a, b in [*combinations(vc.SITES, 2), *product(vc.SITES, old)]:
            self.assertGreater(max(abs(a[0] - b[0]), abs(a[1] - b[1])), 2 * (vc.mp.HALF + vc.mp.BLEED_HALF))

    def test_finite_rank_uses_one_maximum_per_site(self):
        data = {i: [0.0, float(i)] for i in range(15)}
        data[0] = [0.01] * 1000
        rank = vc.site_order(data)
        self.assertEqual((rank["count"], rank["rank"], rank["radius_factor"]), (15, 15, 14.0))
        more = vc.site_order({i: [i] for i in range(19)})
        self.assertEqual((more["rank"], more["radius_factor"]), (18, 17))
        with self.assertRaises(ValueError):
            vc.site_order({i: [i] for i in range(8)})
        with self.assertRaises(ValueError):
            vc.site_order({**data, 16: [np.nan]})

    def test_rearrangement_preserves_frames_and_weakens_a_smooth_trend(self):
        t = np.arange(144)
        perm = vc.rearrange(len(t))
        np.testing.assert_array_equal(np.sort(perm), t)
        self.assertGreaterEqual(perm[1], len(t) * 0.38)
        frames = t[:, None, None] * np.arange(23 * 23).reshape(23, 23)
        seed = np.full((len(t), 2), 11.0)
        self.assertGreater(vc.lag_one(frames, seed, t), 0.99)
        self.assertLess(vc.lag_one(frames, seed, perm), 0.0)
        with self.assertRaises(ValueError):
            vc.lag_one(np.ones_like(frames), seed, perm)

    def test_timing_separates_endpoint_and_derivative(self):
        t = np.array([-1.0, 0.0, 1.0])
        seed = np.column_stack((3 * t + t**3, 2 * t))
        truth = np.column_stack((3 * t, 2 * t))
        parameters = np.array([0.1, 0.2, 0.0, -0.25, 1.0, 1.0])
        step = vc.STEP
        differences = np.array([[-(step**3), 0.0], [step**3, 0.0]])
        measured = vc.timing(seed, truth, parameters, t, differences, 1.9)
        np.testing.assert_allclose(measured["signed_velocity_error"], [1.0, -0.25])
        self.assertAlmostEqual(measured["reference_error_px_day"], np.hypot(step**2, 0.25))
        self.assertAlmostEqual(measured["reference_minus_endpoint_px_day"], 1.0 - step**2)
        self.assertAlmostEqual(measured["bin_span_error_px_day"], np.hypot(8 / 1.9 - 3.0, 3.5 / 1.9 - 2.0))
        with self.assertRaises(ValueError):
            vc.velocity(seed, 0.0)

    def test_invalid_fits_never_disappear_from_detection_denominator(self):
        success = {
            "site": 1,
            "outcome": "detected",
            "valid": True,
            "old_covered": False,
            "covered": True,
            "nominal_covered": False,
            "raw_covered": True,
            "rank": 6,
            "error_px_day": 0.5,
            "old_radius": 0.2,
            "radius": 0.7,
        }
        failure = {
            "site": 2,
            "outcome": "detected",
            "valid": False,
            "raw_covered": False,
            "rank": 6,
            "active_bounds": [True],
            "status": 2,
        }
        summary = vc.summarize([success, dict(success, covered=False), failure, {"site": 3, "outcome": "unavailable"}])
        self.assertEqual((summary["sites"], summary["represented"], summary["abstaining_sites"]), (3, 1, 2))
        self.assertEqual(summary["all_issued_covered"], 0)
        self.assertEqual(summary["covered_per_valid"], 0.5)
        self.assertEqual(summary["covered_per_detection"], 1 / 3)
        self.assertEqual(summary["covered_per_schedule"], 0.25)
        self.assertIsNone(vc.summarize([failure])["covered_per_valid"])


if __name__ == "__main__":
    unittest.main()
