"""Independent support, masked measurements and exhaustive block randomization."""

import unittest
from itertools import product

import numpy as np

from tess import detector_controls as dc


class DetectorControls(unittest.TestCase):
    def test_binomial_boundary(self):
        self.assertLess(dc.independent_upper(range(299), [False] * 299), 0.01)
        self.assertGreater(dc.independent_upper(range(298), [False] * 298), 0.01)
        self.assertGreater(dc.independent_upper(range(299), [True] + [False] * 298), 0.01)
        self.assertEqual(dc.independent_upper(["a"], [True]), 1)
        for ids, flags in [([], []), (["a", "a"], [True, True]), ([1], [1]), ([1, 2], [False])]:
            with self.assertRaises(ValueError):
                dc.independent_upper(ids, flags)

    def test_common_block_signs_and_search_partition(self):
        x = np.array([[1.0, -2, 3], [3, 4, -6], [4, -2, 0]])
        expected = [
            max(sum(a * b for a, b in zip(sign, col, strict=True)) for col in x.T)
            for sign in product((1, -1), repeat=3)
        ]
        np.testing.assert_array_equal(dc.sign_maxima(x), expected)
        np.testing.assert_array_equal(np.maximum(dc.sign_maxima(x[:, :1]), dc.sign_maxima(x[:, 1:])), expected)
        for bad in (x[:, :0], x * np.nan, x[0], np.ones((13, 1))):
            with self.assertRaises(ValueError):
                dc.sign_maxima(bad)

    def test_movers_need_simultaneous_support(self):
        times = np.array([0.0, 1.0, 3.0])
        path = np.array([[0.0, 0.0], [3.0, 1.0], [4.0, 5.0]])
        tracks = np.array([path + 2, path + [2, 0], path[::-1]])
        np.testing.assert_array_equal(
            dc.encounters(times, path, times, tracks), [[False] * 3, [True] * 3, [False, True, False]]
        )
        for t, c in ((times + 1, tracks), (times, tracks * np.nan), (times, tracks[:0]), (times, tracks[:, :2])):
            with self.assertRaises(ValueError):
                dc.encounters(times, path, t, c)

    def test_phase_model_and_normalization(self):
        a = np.zeros((2, 9, 9))
        a[:, 4, 4] = 3
        a[0, 4, 3] = 1
        a[1, 5, 4] = 1
        light, xy = dc.profiles(10 + 2 * a)
        np.testing.assert_allclose(xy, [[-0.25, 0], [0, 0.25]])
        np.testing.assert_allclose(dc.phase_model(a, xy[::-1], 1), light[::-1])
        np.testing.assert_allclose(dc.phase_model(a, xy, 2).sum((1, 2)), 1)
        for bad in (a * np.nan, a * 0, a[:, :8]):
            with self.assertRaises(ValueError):
                dc.profiles(bad)
        with self.assertRaises(ValueError):
            dc.phase_model(a, xy, 3)

    def test_redder_means_receding_and_flat_spectra_are_withheld(self):
        wave = 6600 * (1 + np.arange(-700, 701, 50) / 299792.458)
        x = np.ones((3, len(wave)))
        x[0, 11] += 4
        x[1, 17] += 5
        speed, mask = dc.line_velocity(wave, x, 6600)
        np.testing.assert_array_equal(mask, [True, True, False])
        np.testing.assert_allclose(speed, [-150, 150])
        swapped, _ = dc.line_velocity(wave, x[::-1], 6600)
        np.testing.assert_allclose(swapped, -speed)
        with self.assertRaises(ValueError):
            dc.line_velocity(wave[8:], x[:, 8:], 6600)

    def test_spectral_lag_sign(self):
        x = np.arange(152)
        a = 1 - 0.3 * np.exp(-(((x - 63) / 4) ** 2))
        b = np.roll(a, 3)
        self.assertEqual(dc.spectral_lag(a, b), 3)
        self.assertEqual(dc.spectral_lag(b, a), -3)
        with self.assertRaises(ValueError):
            dc.spectral_lag(x * 0, b)

    def test_local_phase_excludes_distant_neighbor(self):
        y, x = np.indices((9, 9)) - 4
        a = np.exp(-(x * x + y * y)[None, :, :] / np.array([1.0, 2.0])[:, None, None])
        light, phase = dc.profiles(a)
        pos = np.array([[100, 200], [1000, 1000]])
        pred = dc.phase_model(a, phase, 1, positions=(pos, pos[::-1]))
        np.testing.assert_allclose(pred, light[::-1])
        with self.assertRaises(ValueError):
            dc.phase_model(a, phase, 1, positions=(pos[:1], pos))
