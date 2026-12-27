"""Controls for correlated-pixel fits, loss of identifiability and recovery accounting."""

import unittest
from itertools import combinations, product

import numpy as np

from tess import velocity_refinement as vr


class TestVelocityRefinement(unittest.TestCase):
    def test_footprints_are_new(self):
        old = vr.mp.SITES + vr.px.SITES + vr.pt.SITES + vr.vc.SITES
        self.assertEqual(len(vr.SITES), 20)
        for a, b in [*combinations(vr.SITES, 2), *product(vr.SITES, old)]:
            self.assertTrue(abs(a[0] - b[0]) > 2 * vr.mp.HALF or abs(a[1] - b[1]) > 2 * (vr.mp.HALF + vr.mp.BLEED_HALF))

    def test_whitening_matches_generalized_least_squares_with_explicit_nuisances(self):
        t, p = 8, 4
        values = np.cos(np.arange(t * p).reshape(t, p) * 0.3)
        rho = vr.RHO
        indices = np.arange(t)
        covariance = rho ** np.abs(indices[:, None] - indices) / (1 - rho**2)
        precision = np.kron(np.linalg.inv(covariance), np.eye(p))
        design = np.column_stack((np.tile(np.eye(p), (t, 1)), np.repeat(np.eye(t)[:, :-1], p, axis=0)))
        coeff = np.linalg.solve(design.T @ precision @ design, design.T @ precision @ values.ravel())
        residual = values.ravel() - design @ coeff
        self.assertAlmostEqual(np.sum(vr.whiten(values, rho) ** 2), residual @ precision @ residual, places=12)
        np.testing.assert_allclose(
            vr.whiten(values + indices[:, None] * 3 + np.arange(p), rho), vr.whiten(values, rho), atol=2e-14, rtol=0
        )
        np.testing.assert_array_equal(vr.whiten(values, 0), vr.px.profile(values))
        with self.assertRaises(ValueError):
            vr.whiten(values, 1.0)

    def test_transformed_jacobian_matches_numerical_change(self):
        dt = np.linspace(-1, 1, 11)
        x = np.arange(-3, 4) - dt[:, None] * 1.7
        y = np.arange(-4, 4) + dt[:, None] * 1.2
        theta = np.array([0.2, -0.31, 0.16, 0.43, 5.0, 1.07])
        matrix = vr.px.source_model(theta, x, y, dt, derivative=True)
        jac = vr.whiten(matrix.reshape(len(dt), -1, len(theta)), vr.RHO, centered=True)
        fast = vr.profiled_jacobian(theta, x, y, dt, vr.RHO)
        self.assertTrue(fast.flags.c_contiguous)
        self.assertEqual(fast.tobytes(), jac.tobytes())
        for k, step in enumerate(1e-5 * np.eye(6)):
            plus = vr.whiten(vr.px.source_model(theta + step, x, y, dt), vr.RHO)
            minus = vr.whiten(vr.px.source_model(theta - step, x, y, dt), vr.RHO)
            np.testing.assert_allclose(jac[:, :, k], (plus - minus) / 2e-5, atol=2e-10, rtol=0)
        theta[4] = 0
        zero = vr.px.source_model(theta, x, y, dt, derivative=True)
        self.assertEqual(np.linalg.matrix_rank(zero), 1)
        np.testing.assert_array_equal(np.delete(zero, 4, axis=1), np.zeros((len(zero), 5)))

    def test_zero_correlation_recovers_independent_fit(self):
        t = np.linspace(-1.3, 1.3, 17)
        path = np.column_stack((17 + t * 3, 16 + t))
        frames = np.sin(t[:, None, None] * np.arange(34**2).reshape(34, 34)) * 0.02
        planted = vr.mp.plant(frames, path + 0.2, 12.0)
        independent = vr.px.joint_fit(planted, path, t)
        repeated = vr.fit_native(planted, path, t, 0.0, 40)
        self.assertTrue(independent["valid"])
        self.assertEqual(independent["parameters"], repeated["parameters"])
        self.assertEqual(independent["evaluations"], repeated["evaluations"])
        self.assertEqual(independent["covariance"], repeated["covariance"])

    def test_fallback_does_not_hide_invalidity_or_select_on_truth(self):
        success = {"valid": True, "within": True, "error": 0.02, "earlier_radius": 0.05, "site_radius": 0.1}
        miss = dict(success, within=False, error=0.8)
        rows = [
            {
                "site": 1,
                "outcome": "detected",
                "raw": success,
                "independent": success,
                "whitened": {"valid": False},
                "fallback": "raw",
            },
            {
                "site": 2,
                "outcome": "detected",
                "raw": success,
                "independent": success,
                "whitened": miss,
                "fallback": "whitened",
            },
            {"site": 3, "outcome": "unavailable"},
        ]
        summary = vr.summary(rows)
        self.assertEqual((summary["scheduled"], summary["detected"], summary["paired"]), (3, 2, 1))
        self.assertEqual(summary["methods"]["whitened"]["valid"], 1)
        self.assertEqual(summary["methods"]["whitened"]["within"], 0)
        self.assertEqual(summary["methods"]["fallback"]["within"], 1)
        self.assertEqual(summary["methods"]["raw"]["within"], 2)


if __name__ == "__main__":
    unittest.main()
