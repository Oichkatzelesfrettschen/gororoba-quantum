"""Positive and adverse controls for the TESS search family."""

import itertools
import unittest

import numpy as np

from tess import selection as s


class Selection(unittest.TestCase):
    def test_ordered_backgrounds_keep_direction(self):
        def subtract(state, half):
            return 100 * state + 2 * half + 1

        paths = dict(s.backgrounds(np.array([0]), subtract))
        self.assertEqual(len(paths), 64)
        self.assertEqual(len(s.CASCADES), 60)
        self.assertEqual(len(s.SUBSETS), 15)
        self.assertEqual(paths[(5, 7)].item(), 507)
        self.assertEqual(paths[(7, 5)].item(), 705)
        self.assertEqual(set(paths), {(w,) for w in s.WIDTHS} | set(s.CASCADES))

    def test_crossing_breaks_alias_at_every_site(self):
        axis = tuple(range(4))
        grid = [(i, 2, i, i) for i in axis]
        copies = [s.crossed_grid(grid, axis, axis, f, d) for f, d in itertools.product(axis, repeat=2)]
        for i in axis:
            self.assertEqual({g[i][2:] for g in copies}, set(itertools.product(axis, repeat=2)))
            self.assertEqual(len({g[i][2:] for g in copies[::5]}), 4)
        with self.assertRaises(ValueError):
            s.crossed_grid(grid, axis, axis, -1, 0)
        for bad in ((0, 1, 1, 2, 3), (0, 0, 2, 3)):
            with self.assertRaises(ValueError):
                s.crossed_grid(grid, axis, bad, 0, 0)
            with self.assertRaises(ValueError):
                s.crossed_grid(grid, bad, axis, 0, 0)

    def test_a_masked_value_cannot_supply_a_score(self):
        train = np.arange(24.0).reshape(6, 4)
        incomplete = np.ma.masked_equal(train, 23)
        with self.assertRaisesRegex(ValueError, "missing scores"):
            list(s.combinations_of_scores(incomplete, train))
        with self.assertRaisesRegex(ValueError, "missing scores"):
            list(s.combinations_of_scores(train, incomplete))

        shape = (64, 1, 1, len(s.CHOICES))
        controls = {str(i): np.full(shape, float(i)) for i in range(19)}

        def rank(peaks):
            return s.ccd_ranks(peaks, controls, ["shell"], ["bank"], exchangeable=True)

        np.testing.assert_array_equal(rank(np.ma.array([19.0], mask=False)), [0.05])
        with self.assertRaisesRegex(ValueError, "missing scores"):
            rank(np.ma.array([19.0], mask=True))
        with self.assertRaisesRegex(ValueError, "missing scores"):
            rank([np.ma.array([19.0], mask=True)])
        last = np.ma.array(controls["18"], mask=False)
        last[-1, -1, -1, -1] = np.ma.masked
        controls["18"] = last
        with self.assertRaisesRegex(ValueError, "missing scores"):
            rank([19.0])

    def test_joint_score_envelope_requires_signed_gls_and_zero(self):
        train = np.array([[1, 1, 0, 1], [1, 0, 1, -1], [-1, -1, 0, 1], [-1, 0, -1, -1], [0, 0, 0, 0]])
        data = np.array([[-1, 1, 1, 0], [-1, -1, -1, -1], [0, 0, 0, 0], [3, 2, 1, 4]])
        scores = dict(s.combinations_of_scores(data, train))
        singles = np.maximum.reduce([v for (rule, _), v in scores.items() if rule == "single"])
        signed = [v for (rule, widths), v in scores.items() if rule == "gls" and len(widths) > 2]
        self.assertEqual(len(signed), 5)
        maximum = np.maximum.reduce(list(scores.values()))
        self.assertGreater(maximum[0], singles[0])
        self.assertLess(singles[1], 0)
        np.testing.assert_allclose(maximum, np.maximum.reduce([np.maximum(singles, 0), *signed]), atol=1e-12)

    def test_covariance_and_signed_scores(self):
        x = np.arange(8.0)
        train = np.column_stack([x] * 4)
        data = np.array([[-1.0] * 4, [6.0] * 4])
        combined = dict(s.combinations_of_scores(data, train))
        self.assertEqual(len(combined), 70)
        self.assertEqual(tuple(combined), s.CHOICES[:70])
        np.testing.assert_allclose(combined["gls", s.WIDTHS], combined["single", (5,)])
        self.assertEqual(combined["geometric", s.WIDTHS][0], 0.0)
        with self.assertRaises(ValueError):
            list(s.combinations_of_scores(data, train * 0))

    def test_joint_rank_includes_last_bank_and_ties(self):
        shape = (64, 2, 2, len(s.CHOICES))
        controls = {str(i): np.full(shape, float(i)) for i in range(19)}
        controls["0"][-1, 1, 1, -1] = 22

        def ranks():
            return s.ccd_ranks([23, 22, 18], controls, ["near", "far"], ["linear", "bent"], exchangeable=True)

        np.testing.assert_allclose(ranks(), [0.05, 0.1, 0.15])
        with self.assertRaises(ValueError):
            s.ccd_ranks([23], controls, ["near", "far"], ["linear", "bent"], exchangeable=False)
        controls["1"][0, 0, 0, 0] = np.nan
        with self.assertRaises(ValueError):
            ranks()
        controls["1"] = np.zeros(shape)[:-1]
        with self.assertRaises(ValueError):
            ranks()
        del controls["1"]
        with self.assertRaises(ValueError):
            ranks()

    def test_control_identity_and_common_precision(self):
        shape = (64, 1, 1, len(s.CHOICES))
        controls = {str(i): np.full(shape, float(i)) for i in range(19)}

        def rank(shells):
            return s.ccd_ranks([18.0 + 2**-24], controls, shells, ["tracks"], exchangeable=True)

        with self.assertRaises(ValueError):
            rank("x")
        controls["1"] = controls["0"].copy()
        with self.assertRaises(ValueError):
            rank(["x"])
        controls["1"] = np.full(shape, 1.0)
        controls["18"] = controls["18"].astype(np.float32)
        with self.assertRaises(ValueError):
            rank(["x"])

    def test_choice_scaling_is_frozen_outside_the_rank_sample(self):
        shape = (64, 1, 1, len(s.CHOICES))

        def image(i):
            a = np.full(shape, float(i))
            a[..., 0] *= 100
            return a

        controls = {str(i): image(i) for i in range(19)}
        training = {"a": image(-1), "b": image(20)}
        candidate = image(0)
        candidate[-1, 0, 0, -1] = 19.0

        def rank(sample):
            return s.ccd_ranks(candidate, controls, ["s"], ["b"], exchangeable=True, training=sample).min()

        self.assertEqual(rank(None), 0.95)
        self.assertEqual(rank(training), 0.05)
        for bad in ({"1": image(-2)}, {"c": image(1)}, {"c": candidate.copy()}):
            with self.assertRaises(ValueError):
                rank(training | bad)

    def test_motion_offsets(self):
        grid = s.motion_grid([0, 1, 2], 1, [(30, -10)], [(2, 0)], [(0.5, 0)])
        _, path = next(grid)
        np.testing.assert_allclose(path, [[-28.5, 10], [0.5, 0], [31.5, -10]])

    def test_recovery_denominator_and_wilson_interval(self):
        rows = [("slow", i, i < 2) for i in range(4)]
        cell, n, k, p, low, high = next(s.recovery_by_cell(rows))
        self.assertEqual((cell, n, k, p), ("slow", 4, 2, 0.5))
        self.assertAlmostEqual(low, 0.15004, places=5)
        self.assertAlmostEqual(high, 0.84996, places=5)
        self.assertEqual(next(s.recovery_by_cell([("far", 1, False)]))[-2], 0)
        with self.assertRaises(ValueError):
            list(s.recovery_by_cell(rows + rows))
