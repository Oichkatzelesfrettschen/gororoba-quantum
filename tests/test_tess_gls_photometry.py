"""Deterministic, seed-free tests for the self-exclusion band on measured fields,
Gauss-Markov GLS patch photometry, and multi-sector IVW + Walsh-Hadamard stacking.
"""

from __future__ import annotations

import math
import unittest
from pathlib import Path

import numpy as np
from scipy.ndimage import map_coordinates
from scipy.stats import norm

from tess.dyadic_calibration import self_exclusion_band
from tess.gls_photometry import (
    gls_matched_patch,
    gls_patch_amplitude,
    gls_track_amplitudes,
    gls_track_stack,
    huber_track_amplitude,
    multisector_ivw_combine,
)
from tess.path_photometry import matched_patch, patch_amplitude

REPO_ROOT = Path(__file__).resolve().parents[1]
SUPPORT_GEOMETRY_TSV = REPO_ROOT / "docs/evidence/tess-tglc-star-model/support-geometry.tsv"


def _gaussian_epsf_grid(sigma_px: float = 0.85) -> np.ndarray:
    """23x23 oversampled (2x) Gaussian ePSF grid normalized so 11x11 core sums to ~1."""
    yy, xx = np.indices((23, 23), dtype=np.float64)
    r2 = ((xx - 11.0) / 2.0) ** 2 + ((yy - 11.0) / 2.0) ** 2
    grid = np.exp(-0.5 * r2 / (sigma_px**2))
    # Normalize over the 11x11 integer-pixel sampling at center phase (0, 0)
    core = grid[1::2, 1::2]
    return grid / float(np.sum(core))


def _make_crowded_cube(
    *,
    n_bins: int = 80,
    size: int = 45,
    rate_px_per_day: float = 0.30,
    dt_days: float = 0.25,
    signal_flux: float = 0.81,
    phase_offset: float = 0.0,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Build a deterministic crowded TESS-like cube with fluctuating star wings on the track perimeter."""
    t = np.arange(n_bins, dtype=np.float64) * dt_days
    # Track moves horizontally across the cube at rate_px_per_day * 1/dt_days? No: rate_px_per_day * t!
    # Keep track well inside [5, size-5] over the full span:
    # With n_bins=80, dt=0.25 d -> span=20 d. Set rate = 1.2 px/day -> 24 px travel across 45 px cube.
    u = 10.0 + rate_px_per_day * t
    v = np.full(n_bins, size / 2.0, dtype=np.float64)
    path = np.column_stack([u, v])
    grid = _gaussian_epsf_grid()

    # Deterministic low-level pixel noise orthogonal across time + slow scattered-light drift
    idx = np.arange(n_bins, dtype=np.float64)
    yy, xx = np.indices((size, size), dtype=np.float64)
    # Multi-harmonic deterministic background noise (amplitude ~0.12 e-/s per pixel)
    cube = (
        0.07
        * np.cos(2.0 * np.pi * (19.0 * idx[:, None, None] / n_bins + 0.13 * xx[None] + 0.29 * yy[None]) + phase_offset)
        + 0.06
        * np.sin(2.0 * np.pi * (31.0 * idx[:, None, None] / n_bins + 0.37 * xx[None] - 0.17 * yy[None]) + phase_offset)
        + 0.05
        * np.cos(2.0 * np.pi * (47.0 * idx[:, None, None] / n_bins - 0.23 * xx[None] + 0.41 * yy[None]) + phase_offset)
    )
    # Add slow scattered-light drift
    cube += 0.20 * np.sin(2.0 * np.pi * idx[:, None, None] / n_bins + phase_offset)

    # Inject bright fluctuating Galactic-plane star-subtraction residuals along y = center +/- 4 px
    # (inside every 11x11 patch perimeter, where ePSF is near zero, with large temporal variance!)
    star_fluct = 12.0 * np.sin(2.0 * np.pi * 11.0 * idx / n_bins + phase_offset) + 9.0 * np.cos(
        2.0 * np.pi * 23.0 * idx / n_bins + phase_offset
    )
    center_y = size // 2
    for dy in (-4, 4):
        for sx in range(8, size - 8, 3):
            cube[:, center_y + dy, sx] += star_fluct

    # Inject moving TNO-2 point source along `path`
    if signal_flux != 0.0:
        py, px = np.indices((11, 11))
        for k, (uk, vk) in enumerate(path):
            ik, jk = round(float(uk)), round(float(vk))
            kern = map_coordinates(grid, [11 + 2 * (py + jk - 5 - vk), 11 + 2 * (px + ik - 5 - uk)], order=1)
            cube[k, jk - 5 : jk + 6, ik - 5 : ik + 6] += signal_flux * kern

    return cube, t, path, grid


class TestTessGLSPhotometry(unittest.TestCase):
    def test_2d_self_exclusion_matches_all_eight_pr1309_tess_fields(self) -> None:
        lines = SUPPORT_GEOMETRY_TSV.read_text(encoding="utf-8").splitlines()
        rows = [line.split("\t") for line in lines[1:] if line.strip()]
        self.assertEqual(len(rows), 8)

        for row in rows:
            field = row[0]
            measured_complete = int(row[8])
            rate = float(row[6])
            angle = float(row[7])
            band = self_exclusion_band(rate, track_angle_deg=angle)

            # Every field with 0 measured complete bins (ed138-104 diagonal -38.3 deg and tno2-19)
            # must be flagged as killing complete support by the 2D lattice theorem.
            if measured_complete == 0:
                self.assertTrue(band.kills_complete_support, msg=f"{field} should fail complete support")
                self.assertGreater(band.blanked_pixels, 0)
            else:
                # Fields with positive complete bins clear at their median rate.
                self.assertFalse(band.kills_complete_support, msg=f"{field} should clear at median rate")

            # Widening t_max above min_t_max_to_clear_days restores complete support for every field.
            repaired = self_exclusion_band(rate, track_angle_deg=angle, t_max_days=band.min_t_max_to_clear_days + 0.10)
            self.assertFalse(repaired.kills_complete_support, msg=f"{field} should clear after widening t_max")

    def test_gls_patch_suppresses_bright_perimeter_star_residuals(self) -> None:
        grid = _gaussian_epsf_grid()
        yy, xx = np.indices((11, 11))
        kernel = map_coordinates(grid, [11 + 2 * (yy - 5), 11 + 2 * (xx - 5)], order=1)
        patch = 0.81 * kernel
        # Add a huge +25 e-/s star-subtraction residual on two perimeter pixels
        patch[0, 0] += 25.0
        patch[10, 10] += 25.0
        pixel_var = np.full((11, 11), 0.1**2, dtype=np.float64)
        pixel_var[0, 0] = 25.0**2
        pixel_var[10, 10] = 25.0**2

        unweighted_amp = float(patch_amplitude(kernel, patch))
        gls_fit = gls_patch_amplitude(kernel, patch, pixel_var)
        self.assertIsNotNone(gls_fit)
        if gls_fit is None:
            self.fail("expected finite GLS fit")

        # GLS recovers 0.81 accurately while unweighted OLS is biased by perimeter star wings.
        self.assertLess(abs(gls_fit.amplitude - 0.81), 0.01)
        self.assertGreater(abs(unweighted_amp - 0.81), 10.0 * abs(gls_fit.amplitude - 0.81))

        # The variance is the amplitude entry of the inverse normal matrix of (intercept, amplitude).
        design = np.column_stack([np.ones(121), kernel.ravel()])
        normal = design.T @ (design / pixel_var.ravel()[:, None])
        self.assertAlmostEqual(gls_fit.variance, float(np.linalg.inv(normal)[1, 1]), delta=1e-12 * gls_fit.variance)

    def test_gls_track_stack_beats_unweighted_and_calibrates_null(self) -> None:
        cube_sig, t, path, grid = _make_crowded_cube(rate_px_per_day=1.2, signal_flux=0.81)
        cube_null, _, _, _ = _make_crowded_cube(rate_px_per_day=1.2, signal_flux=0.0)

        # Unweighted matched_patch + patch_amplitude baseline (widened to 5.0 d for fair bin count)
        # Note: matched_patch uses hardcoded [1.5, 3.0] d -> fails complete support at r=1.2 px/day!
        unweighted_amps = []
        yy, xx = np.indices((11, 11))
        for idx, (u, v) in enumerate(path):
            i, j = round(float(u)), round(float(v))
            p = matched_patch(cube_sig, t, idx, path, i, j, allow_partial=True)
            if p is not None:
                k = map_coordinates(grid, [11 + 2 * (yy + j - 5 - v), 11 + 2 * (xx + i - 5 - u)], order=1)
                amp = float(patch_amplitude(k, p))
                if np.isfinite(amp):
                    unweighted_amps.append(amp)
        unw_arr = np.asarray(unweighted_amps, dtype=np.float64)
        unw_snr = float(np.mean(unw_arr) / (np.std(unw_arr) / np.sqrt(len(unw_arr))))

        gls_sig = gls_track_stack(cube_sig, t, path, grid, t_min_days=1.5, t_max_days=5.0)
        gls_null = gls_track_stack(cube_null, t, path, grid, t_min_days=1.5, t_max_days=5.0)

        # GLS recovers injected flux within 10%, beats unweighted S/N by > 3x, and passes the |S/N| < 3 null gate.
        self.assertAlmostEqual(gls_sig.ivw.amplitude, 0.81, delta=0.08)
        self.assertGreater(gls_sig.walsh.snr_high_sequency, 3.0 * unw_snr)
        self.assertGreater(gls_sig.walsh.snr_high_sequency, 10.0)
        self.assertLess(abs(gls_null.walsh.snr_high_sequency), 3.0)

    def test_multisector_combine_refuses_a_repeated_sector(self) -> None:
        cube, t, path, grid = _make_crowded_cube(rate_px_per_day=1.2, signal_flux=0.81)
        sector = gls_track_stack(cube, t, path, grid, t_min_days=1.5, t_max_days=5.0)
        with self.assertRaises(ValueError):
            multisector_ivw_combine([sector, sector])

    def test_multisector_ivw_combine_scales_by_sqrt_sectors(self) -> None:
        sectors = []
        for phase in (0.0, 1.1, 2.3):
            cube, t, path, grid = _make_crowded_cube(rate_px_per_day=1.2, signal_flux=0.81, phase_offset=phase)
            sectors.append(gls_track_stack(cube, t, path, grid, t_min_days=1.5, t_max_days=5.0))

        combined = multisector_ivw_combine(sectors)
        self.assertEqual(combined.n_sectors, 3)
        self.assertEqual(combined.total_bins, sum(s.ivw.n_valid for s in sectors))
        mean_single_snr = float(np.mean([s.ivw.snr for s in sectors]))
        # Exact inverse-variance scaling across 3 equal-depth sectors yields sqrt(3) gain.
        self.assertAlmostEqual(combined.ivw.snr / mean_single_snr, np.sqrt(3.0), delta=0.10)
        self.assertGreater(combined.walsh.snr_high_sequency, 15.0)

    def test_track_amplitudes_carry_a_flux_unit_independent_of_grid_scale(self) -> None:
        cube, t, path, grid = _make_crowded_cube(rate_px_per_day=1.2, signal_flux=0.81)
        unit_amps, unit_vars = gls_track_amplitudes(cube, t, path, grid)
        scaled_amps, scaled_vars = gls_track_amplitudes(cube, t, path, 1.0e5 * grid)
        valid = np.isfinite(unit_amps)
        self.assertGreater(int(valid.sum()), 40)
        np.testing.assert_allclose(scaled_amps[valid], unit_amps[valid], rtol=1e-9)
        np.testing.assert_allclose(scaled_vars[valid], unit_vars[valid], rtol=1e-9)

    def test_matched_patch_requires_background_samples_on_each_side(self) -> None:
        # Bins every 0.125 d with a gap from 3.375 to 6.5 d: the window 1.5 to 3.0 d before the bin at 8.125 d holds
        # only the bins at 6.5 and 6.625 d.
        t = np.r_[np.arange(0, 28), np.arange(52, 100)] * 0.125
        count, size = len(t), 21
        noise = norm.ppf((np.arange(count * size * size) + 0.5) / (count * size * size))
        cube = noise[(np.arange(count * size * size) * 7919) % noise.size].reshape(count, size, size)
        index = int(np.flatnonzero(np.isclose(t, 8.125))[0])
        path = np.full((count, 2), 10.0)

        def patch(min_side_samples: int) -> object:
            return gls_matched_patch(
                cube,
                t,
                index,
                path,
                10,
                10,
                t_min_days=1.5,
                t_max_days=3.0,
                exclusion_radius_px=0.0,
                min_side_samples=min_side_samples,
            )

        self.assertIsNone(patch(4))
        self.assertIsNotNone(patch(1))
        with self.assertRaises(ValueError):
            patch(0)

    def test_variance_floor_caps_a_quiet_pixel_weight(self) -> None:
        t = np.arange(80) * 0.125
        count, size = len(t), 21
        noise = norm.ppf((np.arange(count * size * size) + 0.5) / (count * size * size))
        cube = noise[(np.arange(count * size * size) * 7919) % noise.size].reshape(count, size, size)
        cube[:, 12, 12] *= 1e-3
        path = np.full((count, 2), 10.0)
        cleaned = gls_matched_patch(cube, t, 40, path, 10, 10, exclusion_radius_px=0.0)
        if cleaned is None:
            self.fail("the patch has background support on both sides")
        _, pixel_var = cleaned
        # The path pixel at the patch centre has no background samples and stays NaN.
        self.assertAlmostEqual(float(pixel_var[7, 7] / np.nanmedian(pixel_var)), 0.1, delta=0.02)

    def test_track_amplitudes_require_time_order(self) -> None:
        t = np.array([0.0, 0.5, 0.25, 1.0])
        cube = np.zeros((4, 21, 21))
        path = np.full((4, 2), 10.0)
        with self.assertRaisesRegex(ValueError, "strictly increasing"):
            gls_track_amplitudes(cube, t, path, np.ones((23, 23)))

    def test_matched_patch_rejects_non_positive_variance_floor(self) -> None:
        cube, t, path, _ = _make_crowded_cube(rate_px_per_day=1.2, signal_flux=0.81)
        u, v = path[len(path) // 2]
        for floor in (0.0, -1.0, float("nan")):
            with self.assertRaises(ValueError):
                gls_matched_patch(cube, t, len(path) // 2, path, round(float(u)), round(float(v)), variance_floor=floor)


def _gaussian_bins(n: int = 401, sigma: float = 1.0) -> np.ndarray:
    """Seed-free Gaussian sample: the n quantiles at (k + 1/2)/n under a fixed coprime permutation."""
    quantiles = norm.ppf((np.arange(n) + 0.5) / n) * sigma
    return quantiles[(np.arange(n) * 7919) % n]


class TestHuberTrackAmplitude(unittest.TestCase):
    def test_breakpoint_solver_agrees_with_iterative_fit(self) -> None:
        noise = _gaussian_bins(n=51)
        variances = np.geomspace(0.125, 16.0, noise.size)
        amplitudes = 7.5 + noise * np.sqrt(variances)
        amplitudes[3] += 40.0
        amplitudes[8] = np.nan
        variances[17] = 0.0
        for limit in (1.345, 3.0):
            with self.subTest(limit=limit):
                expected = huber_track_amplitude(amplitudes, variances, c=limit)
                actual = huber_track_amplitude(amplitudes, variances, c=limit, solver="breakpoints")
                self.assertEqual(actual.n_valid, expected.n_valid)
                np.testing.assert_allclose(
                    [actual.amplitude, actual.standard_error, actual.snr],
                    [expected.amplitude, expected.standard_error, expected.snr],
                    rtol=1e-10,
                    atol=1e-12,
                )

    def test_gaussian_bins_match_the_ivw_mean(self) -> None:
        noise = _gaussian_bins()
        variances = np.full(noise.size, 4.0)
        amplitudes = 3.0 + 2.0 * noise
        huber = huber_track_amplitude(amplitudes, variances)
        ivw_error = math.sqrt(4.0 / noise.size)
        self.assertAlmostEqual(huber.amplitude, 3.0, delta=0.05 * ivw_error)
        self.assertGreater(huber.standard_error, ivw_error)
        self.assertLess(huber.standard_error, 1.1 * ivw_error)
        self.assertEqual(huber.n_valid, noise.size)

    def test_one_contaminated_bin_moves_huber_less_than_ivw(self) -> None:
        noise = _gaussian_bins()
        variances = np.ones(noise.size)
        amplitudes = noise.copy()
        amplitudes[17] = 400.0
        ivw = float(np.mean(amplitudes))
        huber = huber_track_amplitude(amplitudes, variances)
        self.assertGreater(ivw, 0.9)
        self.assertLess(abs(huber.amplitude), 0.02)

    def test_shift_equivariance(self) -> None:
        noise = _gaussian_bins(101)
        variances = 1.0 + (np.arange(101) % 5) / 4.0
        base = huber_track_amplitude(noise, variances)
        shifted = huber_track_amplitude(noise + 7.5, variances)
        self.assertAlmostEqual(shifted.amplitude, base.amplitude + 7.5, places=9)
        self.assertAlmostEqual(shifted.standard_error, base.standard_error, places=9)

    def test_invalid_bins_are_dropped_and_too_few_raise(self) -> None:
        noise = _gaussian_bins(51)
        amplitudes = noise.copy()
        variances = np.ones(51)
        amplitudes[3] = np.nan
        variances[4] = 0.0
        self.assertEqual(huber_track_amplitude(amplitudes, variances).n_valid, 49)
        with self.assertRaises(ValueError):
            huber_track_amplitude(np.array([1.0, np.nan, 2.0]), np.ones(3))
        with self.assertRaises(ValueError):
            huber_track_amplitude(noise, np.ones(51), c=0.0)
        with self.assertRaises(ValueError):
            huber_track_amplitude(np.ones(10), np.ones(10))
