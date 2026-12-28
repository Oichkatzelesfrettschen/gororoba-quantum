"""Seed-free tests for the shift-and-stack search over a TESS bin cube."""

from __future__ import annotations

import math
import unittest
from unittest import mock

import numpy as np
from scipy.stats import norm

import tess.blind_search as blind_search
from tess.blind_search import (
    apparent_radec,
    centre_kernel,
    clean_cube,
    distance_grid,
    escape_speed_au_day,
    huber_kappa,
    local_peaks,
    matched_filter,
    score_images,
    shift_sum,
    tangent_basis,
    velocity_grid,
)

# ANU QRNG docs/evidence/anu_qrng/draw-2026-12-20T224850Z.json, index 2.
NULL_SEED = 39703


def _gaussian_field(shape: tuple[int, ...], stride: int = 7919) -> np.ndarray:
    """Seed-free Gaussian values: quantiles at (k + 1/2)/N under a fixed coprime permutation."""
    count = int(np.prod(shape))
    quantiles = norm.ppf((np.arange(count) + 0.5) / count)
    return quantiles[(np.arange(count) * stride) % count].reshape(shape)


def _kernel() -> np.ndarray:
    yy, xx = np.indices((11, 11))
    k = np.exp(-0.5 * ((xx - 5) ** 2 + (yy - 5) ** 2) / 0.9**2)
    return k / k.sum()


class FrameWeights(unittest.TestCase):
    def test_clipped_and_plain_normalizations(self):
        frame = np.arange(-4.0, 5.0).reshape(3, 3)
        f = np.stack([frame, 4 * frame, frame * 0])
        w = np.ones_like(f)
        u, plain, precision = blind_search.weighted_score_images(f, w)
        scale = 2 * blind_search.MAD_TO_SIGMA
        np.testing.assert_allclose(u[0], score_images(f, w)[0] / scale)
        np.testing.assert_allclose(u[1] * 4, u[0])
        np.testing.assert_allclose(plain[1] * 4, plain[0])
        np.testing.assert_allclose(precision[1] * 16, precision[0])
        np.testing.assert_allclose(precision[0], scale**-2)
        for image in (u, plain, precision):
            np.testing.assert_array_equal(image[2], 0)

    def test_extreme_precision_cannot_count_as_support(self):
        f = np.arange(-4.0, 5.0).reshape(1, 3, 3) * np.array([1e-200, 1e-20, 1e20, 1e200])[:, None, None]
        for arr in blind_search.weighted_score_images(f, np.ones_like(f)):
            np.testing.assert_array_equal(arr, 0)

    def test_nonfinite_inputs_lose_support(self):
        f = np.arange(9.0).reshape(1, 3, 3)
        w = np.ones_like(f)
        w[0, 0] = (np.nan, 0, np.inf)
        f[0, 1, 1] = np.nan
        u, plain, precision = blind_search.weighted_score_images(f, w)
        self.assertEqual(np.count_nonzero(precision), 5)
        for image in (u, plain, precision):
            self.assertTrue(np.isfinite(image).all())
            np.testing.assert_array_equal(image[precision == 0], 0)


class TestHuberKappa(unittest.TestCase):
    def test_matches_numerical_integration(self) -> None:
        z = np.linspace(-12, 12, 240_001)
        for c in (0.5, 1.345, 3.0):
            numeric = np.trapezoid(np.minimum(z * z, c * c) * norm.pdf(z), z)
            self.assertAlmostEqual(huber_kappa(c), float(numeric), places=7)
        self.assertAlmostEqual(huber_kappa(12.0), 1.0, places=9)
        with self.assertRaises(ValueError):
            huber_kappa(0.0)


class TestStacking(unittest.TestCase):
    def test_shift_sum_collects_a_moving_point(self) -> None:
        n, size = 8, 24
        cube = np.zeros((n, size, size))
        dx = np.arange(n)
        dy = -(np.arange(n) // 2)
        for t in range(n):
            cube[t, 10 + dy[t], 5 + dx[t]] = 1.0
        stacked = shift_sum(cube, dx, dy)
        self.assertEqual(stacked[10, 5], float(n))
        self.assertEqual(float(stacked.sum()), float(n))

    def test_shift_sum_drops_terms_leaving_the_frame(self) -> None:
        cube = np.ones((3, 4, 4))
        stacked = shift_sum(cube, [0, 3, -3], [0, 0, 0])
        self.assertEqual(stacked[0, 0], 2.0)
        self.assertEqual(stacked[0, 3], 2.0)
        self.assertEqual(stacked[0, 1], 1.0)
        with self.assertRaises(ValueError):
            shift_sum(cube, [0, 1], [0, 1])


class TestMatchedFilter(unittest.TestCase):
    def test_point_source_amplitude_is_exact(self) -> None:
        k = _kernel()
        residual = np.zeros((1, 31, 31))
        residual[0, 10:21, 8:19] = 4.5 * k
        variance = np.full(residual.shape, 2.0)
        f, w = matched_filter(residual, variance, k)
        self.assertAlmostEqual(f[0, 15, 13] / w[0, 15, 13], 4.5, places=12)
        self.assertAlmostEqual(w[0, 15, 13], float((k * k).sum()) / 2.0, places=12)

    def test_unsupported_pixels_carry_no_weight(self) -> None:
        k = _kernel()
        residual = np.ones((1, 15, 15))
        variance = np.ones((1, 15, 15))
        variance[0, 7, 7] = np.nan
        _, w = matched_filter(residual, variance, k)
        self.assertAlmostEqual(w[0, 7, 7], float((k * k).sum() - k[5, 5] ** 2), places=12)

    def test_centre_kernel_samples_integer_pixels(self) -> None:
        grid = np.arange(23 * 23, dtype=float).reshape(23, 23)
        self.assertEqual(centre_kernel(grid)[5, 5], grid[11, 11])
        with self.assertRaises(ValueError):
            centre_kernel(np.zeros((21, 21)))

    def test_score_images_clip_an_outlier(self) -> None:
        f = _gaussian_field((1, 40, 40))
        f[0, 20, 20] = 1e3
        w = np.ones_like(f)
        u = score_images(f, w)
        self.assertLessEqual(float(np.max(np.abs(u))), 1.345 + 1e-12)
        self.assertGreater(float(u[0, 20, 20]), 1.3)


class TestCleaning(unittest.TestCase):
    def test_static_sky_cancels_and_a_moving_source_survives(self) -> None:
        n, size = 81, 40
        t = np.arange(n) * 0.125
        yy, xx = np.indices((size, size))
        static = 50.0 + 0.3 * xx + 0.2 * yy
        cube = static[None, :, :] + 0.1 * _gaussian_field((n, size, size))
        x_source = 4.0 + 3.0 * t
        for index in range(n):
            x = round(x_source[index])
            if 0 <= x < size:
                cube[index, 20, x] += 5.0
        residual, variance = clean_cube(cube, t)
        mid = n // 2
        x_mid = round(x_source[mid])
        self.assertGreater(residual[mid, 20, x_mid], 4.5)
        quiet = np.abs(residual[mid, 5:15, 5:35])
        self.assertLess(float(np.nanmedian(quiet)), 0.15)
        self.assertTrue(np.isnan(residual[0]).all())
        self.assertTrue(np.all(variance[mid][np.isfinite(variance[mid])] > 0))

    def test_rejects_unordered_times(self) -> None:
        with self.assertRaises(ValueError):
            clean_cube(np.zeros((3, 2, 2)), np.array([0.0, 2.0, 1.0]))

    def test_side_sample_rule_drops_a_bin_beside_a_gap(self) -> None:
        # Bins every 0.125 d with a gap from 3.375 to 6.5 d: the 1.5 to 5.0 d window before the bin at 8.125 d holds
        # the bins from 3.125 to 3.25 d and from 6.5 to 6.625 d, four samples.
        t = np.r_[np.arange(0, 28), np.arange(52, 100)] * 0.125
        cube = np.ones((len(t), 3, 3)) + 0.01 * np.sin(np.arange(len(t)))[:, None, None]
        index = int(np.flatnonzero(np.isclose(t, 8.125))[0])
        left = ((t[index] - t >= 1.5) & (t[index] - t <= 5.0)).sum()
        kept, _ = clean_cube(cube, t, min_side_samples=int(left))
        dropped, _ = clean_cube(cube, t, min_side_samples=int(left) + 1)
        self.assertTrue(np.isfinite(kept[index]).all())
        self.assertTrue(np.isnan(dropped[index]).all())
        with self.assertRaises(ValueError):
            clean_cube(cube, t, min_side_samples=0)


class TestGeometry(unittest.TestCase):
    def test_velocity_grid_stays_inside_the_escape_disk(self) -> None:
        n0 = np.array([0.3, 0.5, 0.81])
        n0 /= np.linalg.norm(n0)
        grid = velocity_grid(n0, 57.0, 27.0)
        speeds = np.linalg.norm(grid, axis=1)
        self.assertLessEqual(float(speeds.max()), escape_speed_au_day(58.0) * (1 + 1e-12))
        self.assertTrue(np.any(speeds == 0.0))
        self.assertLess(float(np.max(np.abs(grid @ n0))), 1e-15)
        step = (21.0 / (180 * 3600 / math.pi)) * 57.0 / 27.0
        self.assertAlmostEqual(float(np.sort(np.unique(np.round(speeds, 15)))[1]), step, places=12)

    def test_escape_speed_at_one_au(self) -> None:
        self.assertAlmostEqual(escape_speed_au_day(1.0) / (86400 / 149_597_870.7), 42.12, places=1)

    def test_static_body_and_observer_keep_their_direction(self) -> None:
        n0 = np.array([1.0, 1.0, 1.0]) / math.sqrt(3.0)
        times = np.linspace(0.0, 10.0, 5)
        tess = np.zeros((5, 3))
        radec = apparent_radec(times, tess, 5.0, np.zeros(3), n0, 40.0, np.zeros(3))
        self.assertTrue(np.allclose(radec[:, 0], 45.0))
        self.assertTrue(np.allclose(radec[:, 1], math.degrees(math.asin(1 / math.sqrt(3.0)))))

    def test_tangent_basis_is_orthonormal(self) -> None:
        east, north = tangent_basis(np.array([0.2, -0.4, 0.5]))
        self.assertAlmostEqual(float(east @ north), 0.0, places=15)
        self.assertAlmostEqual(float(np.linalg.norm(north)), 1.0, places=15)
        self.assertGreater(float(north[2]), 0.0)
        with self.assertRaises(ValueError):
            tangent_basis(np.array([0.0, 0.0, 1.0]))

    def test_distance_grid_spans_the_range(self) -> None:
        grid = distance_grid()
        self.assertEqual(grid[0], 30.0)
        self.assertGreaterEqual(grid[-1], 100.0)
        self.assertLess(grid[-2], 100.0)


class TestNullSpread(unittest.TestCase):
    def test_robust_stack_matches_the_matched_filter_spread_on_white_bins(self) -> None:
        # The stride-permuted quantile field of _gaussian_field is not white across pixels and bins; this test needs
        # independent bins, so it draws them.
        n, size = 48, 80
        residual = np.random.default_rng(NULL_SEED).standard_normal((n, size, size))
        f, w = matched_filter(residual, np.ones_like(residual), _kernel())
        u = score_images(f, w)
        zeros = np.zeros(n, dtype=int)
        weight = shift_sum(w, zeros, zeros)
        robust = (shift_sum(u, zeros, zeros) / np.sqrt(huber_kappa() * weight))[8:-8, 8:-8]
        plain = (shift_sum(f, zeros, zeros) / np.sqrt(weight))[8:-8, 8:-8]
        self.assertLess(abs(float(np.mean(robust))), 0.1)
        self.assertAlmostEqual(float(np.std(plain)), 1.0, delta=0.12)
        self.assertAlmostEqual(float(np.std(robust) / np.std(plain)), 1.0, delta=0.05)


class TestPeaks(unittest.TestCase):
    def test_merges_nearby_maxima_and_orders_by_value(self) -> None:
        values = np.zeros((20, 20))
        values[5, 5] = 3.0
        values[5, 7] = 2.0
        values[15, 15] = 4.0
        peaks = local_peaks(values, np.ones_like(values, dtype=bool))
        self.assertEqual([(v, x, y) for v, x, y in peaks[:2]], [(4.0, 15, 15), (3.0, 5, 5)])
        self.assertNotIn((2.0, 7, 5), peaks)


class TestMatchedFilterWorkers(unittest.TestCase):
    """The per-bin thread route of matched_filter returns the single call's bytes."""

    def setUp(self) -> None:
        # The gate runs each test in one slot (GOROROBA_WORKERS=1), which would bound every thread count to 1.
        patcher = mock.patch.object(blind_search.parallel, "workers", lambda: 16)
        patcher.start()
        self.addCleanup(patcher.stop)

    @staticmethod
    def _cube() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        residual = _gaussian_field((9, 40, 44))
        variance = 1.0 + 0.5 * np.sin(np.arange(residual.size, dtype=np.float64).reshape(residual.shape))
        residual[2, 5:9, 3] = np.nan
        variance[4, 10, 10] = 0.0
        variance[5, 1:3, 1:3] = -1.0
        variance[6, 7, 7] = np.nan
        # A kernel that is not symmetric under the flip of either axis, so a flipped footprint changes the bits.
        yy, xx = np.indices((11, 11))
        kernel = np.exp(-0.5 * (((xx - 4) / 1.3) ** 2 + ((yy - 6) / 0.8) ** 2)) * (1.0 + 0.05 * xx + 0.02 * yy)
        return residual, variance, kernel / kernel.sum()

    @staticmethod
    def _same_bytes(a: np.ndarray, b: np.ndarray) -> bool:
        return a.dtype == b.dtype and a.shape == b.shape and a.tobytes() == b.tobytes()

    def test_thread_counts_return_the_single_call_bytes(self) -> None:
        residual, variance, kernel = self._cube()
        f, w = matched_filter(residual, variance, kernel)
        self.assertGreater(float(np.abs(f).max()), 0.0)
        for workers in (2, 3, 16):
            threaded_f, threaded_w = matched_filter(residual, variance, kernel, workers=workers)
            self.assertTrue(self._same_bytes(f, threaded_f), workers)
            self.assertTrue(self._same_bytes(w, threaded_w), workers)

    def test_the_process_budget_bounds_the_thread_count(self) -> None:
        residual, variance, kernel = self._cube()
        real = blind_search.correlate
        bins: list[int] = []

        def spy(values, weights, **kwargs):
            bins.append(values.shape[0])
            return real(values, weights, **kwargs)

        with (
            mock.patch.object(blind_search.parallel, "workers", lambda: 1),
            mock.patch.object(blind_search, "correlate", spy),
        ):
            matched_filter(residual, variance, kernel, workers=4)
        self.assertEqual(bins, [residual.shape[0]] * 2)

    def test_a_planted_flip_of_the_threaded_footprint_is_detected(self) -> None:
        residual, variance, kernel = self._cube()
        f, w = matched_filter(residual, variance, kernel)
        real = blind_search.correlate

        def flipped(values, weights, output=None, **kwargs):
            # Only the per-bin calls of the thread route pass output.
            return real(values, weights[:, ::-1, :] if output is not None else weights, output=output, **kwargs)

        with mock.patch.object(blind_search, "correlate", flipped):
            planted_f, planted_w = matched_filter(residual, variance, kernel, workers=2)
        self.assertFalse(self._same_bytes(f, planted_f))
        self.assertFalse(self._same_bytes(w, planted_w))

    def test_one_worker_is_the_single_call_on_the_whole_cube(self) -> None:
        residual, variance, kernel = self._cube()
        real = blind_search.correlate
        shapes: list[tuple[int, ...]] = []

        def spy(values, weights, **kwargs):
            shapes.append(values.shape)
            return real(values, weights, **kwargs)

        with mock.patch.object(blind_search, "correlate", spy):
            matched_filter(residual, variance, kernel)
            matched_filter(residual, variance, kernel, workers=1)
        self.assertEqual(shapes, [residual.shape] * 4)
