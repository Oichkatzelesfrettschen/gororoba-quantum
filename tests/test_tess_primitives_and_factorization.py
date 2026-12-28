"""Tests for consolidated TESS primitives, operator factorizations, and quantum hardware bounds."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
from scipy.integrate import solve_ivp

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT / "gororoba_quantum") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "gororoba_quantum"))
if str(REPO_ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))

import solar_system_quantum_bounds as ssqb  # noqa: E402

from tess import (  # noqa: E402
    blind_search,
    calibration,
    dyadic_calibration,
    ffi_field,
    field_reader,
    gaia_calibration,
    gls_photometry,
    operator_factorization,
    paired,
    path_photometry,
    primitives,
)


def _window_fixture() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Deterministic float32 cube, epochs and path shared by the temporal-window pins."""
    frame, row, col = np.indices((24, 15, 15), dtype=np.float64)
    cube = (100.0 + 7.0 * np.sin(1.3 * frame + 0.7 * row) * np.cos(0.9 * col)).astype(np.float32)
    times = np.linspace(0.0, 9.2, 24)
    path = np.column_stack((7.0 + 1.0 * (np.arange(24) - 11), np.full(24, 7.25)))
    return cube, times, path


class TestTessPrimitivesAndFactorization(unittest.TestCase):
    """Verify shared detector primitives, operator factorizations, and retained hardware bounds."""

    def test_consolidated_primitives_identity_and_contracts(self) -> None:
        self.assertEqual(ffi_field.SCIENCE_COLUMNS, (45, 2092))
        self.assertEqual(primitives.SCIENCE_COLUMNS, (45, 2092))
        self.assertEqual(ffi_field.SCIENCE_ROWS, (1, 2048))
        self.assertEqual(primitives.SCIENCE_ROWS, (1, 2048))
        self.assertEqual(ffi_field.SATURATION, 80000.0)
        self.assertEqual(primitives.SATURATION_LIMIT_E_S, 80000.0)
        self.assertEqual(ffi_field.BLEED_HALF, 7)
        self.assertEqual(primitives.BLEED_DILATION_HALF_ROWS, 7)
        self.assertEqual(primitives.BLEED_DILATION_ROWS, 15)
        self.assertEqual(dyadic_calibration.MAD_TO_SIGMA, 1.4826)
        self.assertEqual(gls_photometry.MAD_TO_SIGMA, primitives.MAD_TO_SIGMA)
        self.assertIs(paired.on_science_pixels, primitives.on_science_pixels)
        self.assertIs(field_reader.on_science_pixels, primitives.on_science_pixels)
        self.assertIs(gaia_calibration.sha256_is_odd, primitives.sha256_is_odd)

        self.assertTrue(primitives.on_science_pixels(45, 1, 140))
        self.assertFalse(primitives.on_science_pixels(44, 1, 140))
        self.assertTrue(primitives.on_science_pixels(1953, 1909, 140))
        self.assertFalse(primitives.on_science_pixels(1954, 1909, 140))

        ids = primitives.validate_gaia_identifiers(["1234567890123", "9876543210987"])
        self.assertEqual(ids, ("1234567890123", "9876543210987"))
        for bad in (["0123"], ["123", "123"], ["12a3"]):
            with self.assertRaisesRegex(ValueError, "invalid source identifiers"):
                primitives.validate_gaia_identifiers(bad)

    def test_temporal_exclusion_slice_and_calibration_empty_side_contract(self) -> None:
        times = np.linspace(0.0, 6.0, 25, dtype=np.float64)
        cube = np.ones((25, 21, 21), dtype=np.float64) * 10.0
        track = np.column_stack((np.linspace(6.0, 14.0, 25), np.full(25, 10.0)))

        self.assertIsNone(path_photometry.matched_patch(cube, times, 0, track, 10, 10))
        self.assertIsNone(gls_photometry.gls_matched_patch(cube, times, 0, track, 10, 10))
        patch, noise = calibration.background(cube, times, track, 0, 10, 10)
        self.assertEqual(patch.shape, (11, 11))
        self.assertEqual(noise.shape, (11, 11))
        self.assertTrue(bool(np.isnan(patch).all()))
        self.assertTrue(bool(np.isnan(noise).all()))

        mid_patch = path_photometry.matched_patch(cube, times, 12, track, 10, 10, allow_partial=True)
        self.assertIsNotNone(mid_patch)
        if mid_patch is not None:
            self.assertEqual(float(np.nanmax(np.abs(mid_patch))), 0.0)

    def test_temporal_window_callers_keep_float32_reductions_and_accept_open_windows(self) -> None:
        cube, times, path = _window_fixture()
        patch, noise = calibration.background(cube, times, path, 11, 7, 7)
        self.assertEqual(float(np.nansum(patch)), 46.393028259277344)
        self.assertEqual(float(np.nansum(noise)), 355.22848999500275)
        self.assertEqual(float(patch[5, 5]), 2.02642822265625)

        matched = path_photometry.matched_patch(cube, times, 11, path, 7, 7, allow_partial=True)
        self.assertIsNotNone(matched)
        if matched is not None:
            self.assertEqual(float(np.nansum(matched)), -0.6961898803710938)

        default = (-8.68648910522461, 2738.748157285865)
        pinned: tuple[tuple[dict[str, float], tuple[float, float] | None], ...] = (
            ({}, default),
            ({"t_min_days": 0.0}, (9.611400604248047, 2998.1039266334706)),
            ({"t_max_days": float("inf")}, default),
            ({"exclusion_radius_px": -3.0}, default),
            ({"t_min_days": 3.0, "t_max_days": 2.0}, None),
            ({"t_max_days": 1.0}, None),
        )
        for kwargs, expected in pinned:
            result = gls_photometry.gls_matched_patch(cube, times, 11, path, 7, 7, **kwargs)  # type: ignore[arg-type]
            if expected is None:
                self.assertIsNone(result, kwargs)
                continue
            self.assertIsNotNone(result, kwargs)
            if result is not None:
                self.assertEqual((float(np.nansum(result[0])), float(np.nansum(result[1]))), expected, kwargs)

        # A one-sided window returns None before any slicing: on an integer cube and next to the cube edge.
        last = len(cube) - 1
        for dtype in (np.float32, np.int32):
            typed = cube.astype(dtype)
            for idx, (col, row) in ((0, (7, 7)), (last, (7, 7)), (0, (2, 2)), (last, (12, 12))):
                self.assertIsNone(path_photometry.matched_patch(typed, times, idx, path, col, row), (dtype, idx))
                self.assertIsNone(gls_photometry.gls_matched_patch(typed, times, idx, path, col, row), (dtype, idx))

        # An infinite track position lies outside every exclusion disk, so its frame keeps its samples.
        far = path.copy()
        far[::2] = np.inf
        far_patch, _ = calibration.background(cube, times, far, 11, 7, 7)
        self.assertEqual(int(np.isfinite(far_patch).sum()), 101)

        # A frame whose track position is NaN contributes no background sample, as before the refactor.
        unplaced = path.copy()
        unplaced[:] = np.nan
        empty_patch, empty_noise = calibration.background(cube, times, unplaced, 11, 7, 7)
        self.assertTrue(bool(np.isnan(empty_patch).all()))
        self.assertTrue(bool(np.isnan(empty_noise).all()))

        grid = np.ones((23, 23), dtype=np.float32)
        self.assertEqual(primitives.sample_epsf_patch(grid, 7.0, 7.0, 7, 7).dtype, np.float32)

    def test_sample_epsf_patch_at_integer_pixel_center(self) -> None:
        yy, xx = np.indices((23, 23), dtype=np.float64)
        grid = np.exp(-((xx - 11.0) ** 2 + (yy - 11.0) ** 2) / 8.0)
        sampled = primitives.sample_epsf_patch(grid, 10.0, 14.0, 10, 14)
        expected = blind_search.centre_kernel(grid)
        np.testing.assert_allclose(sampled, expected, rtol=0.0, atol=1e-15)

    def test_observer_coupled_perspective_bound_and_five_sheet_demodulation(self) -> None:
        row15 = operator_factorization.rk4_demodulated_linearity_supremum_px(
            15.0, "opposition", half_steps=40, angles=12
        )
        self.assertGreater(row15["rk4_demodulated_sup_px"], 0.44)
        self.assertLessEqual(row15["rk4_demodulated_sup_px"], row15["coupled_bound_px"])
        # The radial-sheet residual peaks at the sheet edges and stays above 0.10 px at 14 au.
        self.assertGreater(row15["rk4_5sheet_radial_demod_sup_px"], 0.10)

        row30 = operator_factorization.rk4_demodulated_linearity_supremum_px(
            30.0, "quadrature", half_steps=40, angles=12
        )
        self.assertLess(row30["rk4_demodulated_sup_px"], 0.10)
        self.assertLessEqual(row30["rk4_demodulated_sup_px"], 1.05 * row30["coupled_bound_px"])

    def test_dyadic_track_tree_exact_parity_with_shift_sum(self) -> None:
        dx, dy = ssqb._rounded_tracks_at_distance(35.0, n_bins=48, span_days=24.97)
        tree = operator_factorization.build_dyadic_track_tree(dx, dy)
        self.assertGreater(tree.compression_ratio, 3.0)

        mx, my = tree.max_abs_dx, tree.max_abs_dy
        ny, nx = 10 + 2 * my, 10 + 2 * mx
        t_idx = np.arange(tree.n_bins, dtype=np.float64)[:, None, None]
        y_idx = np.arange(ny, dtype=np.float64)[None, :, None]
        x_idx = np.arange(nx, dtype=np.float64)[None, None, :]
        cube_f64 = np.cos(0.19 * t_idx - 0.27 * y_idx + 0.13 * x_idx)
        cube_i64 = np.rint(cube_f64 * 4096.0).astype(np.int64)

        out_f64 = operator_factorization.evaluate_dyadic_track_tree(cube_f64, tree)
        out_i64 = operator_factorization.evaluate_dyadic_track_tree(cube_i64, tree)

        cy, cx = slice(my, ny - my), slice(mx, nx - mx)
        for m in range(0, tree.n_tracks, max(1, tree.n_tracks // 25)):
            ref_f64 = blind_search.shift_sum(cube_f64, dx[m], dy[m])
            ref_i64 = blind_search.shift_sum(cube_i64.astype(np.float64), dx[m], dy[m]).astype(np.int64)
            np.testing.assert_allclose(out_f64[m, cy, cx], ref_f64[cy, cx], rtol=0.0, atol=1e-12)
            np.testing.assert_array_equal(out_i64[m, cy, cx], ref_i64[cy, cx])

        # Multi-member cross-sector family (full-sector multiplicity 25, below wide strip 59-1-4's measured 43.1).
        seg = operator_factorization.segmented_partial_sum_gain(np.repeat(dx, 25, axis=0), np.repeat(dy, 25, axis=0), 8)
        self.assertGreater(seg["speedup_over_per_bin_gather"], 3.0)

    def test_integer_stacks_do_not_wrap_at_the_width_of_the_input(self) -> None:
        tree = operator_factorization.build_dyadic_track_tree(np.zeros((1, 2), int), np.zeros((1, 2), int))
        for kind in (np.int8, np.uint8, np.int16, np.uint16, np.int32, np.uint32):
            top = np.iinfo(kind).max
            out = operator_factorization.evaluate_dyadic_track_tree(np.full((2, 4, 4), top, kind), tree)
            np.testing.assert_array_equal(out, np.full((1, 4, 4), 2 * int(top)))
        for value, wide in ((1 << 63, np.uint64), (1 << 62, np.int64), (-(1 << 63), np.int64)):
            with self.assertRaises(OverflowError):
                operator_factorization.evaluate_dyadic_track_tree(np.full((2, 4, 4), value, wide), tree)
        out = operator_factorization.evaluate_dyadic_track_tree(np.ones((2, 4, 4), bool), tree)
        np.testing.assert_array_equal(out, np.full((1, 4, 4), 2))

    def test_threads_give_the_bits_of_one_thread(self) -> None:
        dx, dy = ssqb._rounded_tracks_at_distance(60.0, n_bins=16, span_days=24.97)
        tree = operator_factorization.build_dyadic_track_tree(dx, dy)
        ny, nx = 2 * tree.max_abs_dy + 5, 2 * tree.max_abs_dx + 9
        frame, row, col = np.indices((16, ny, nx), dtype=np.float64)
        cube = np.cos(0.19 * frame - 0.27 * row + 0.13 * col)
        whole = operator_factorization.evaluate_dyadic_track_tree(cube, tree)
        with (
            mock.patch.object(operator_factorization, "THREADED_PIXEL_ADDITIONS", 0),
            mock.patch.object(operator_factorization.parallel, "workers", return_value=3),
        ):
            threaded = operator_factorization.evaluate_dyadic_track_tree(cube, tree)
        np.testing.assert_array_equal(threaded, whole)

    def test_lagrange_series_matches_circular_closed_form_and_integrated_eccentric_orbit(self) -> None:
        mu = operator_factorization.GM_SUN_AU3_DAY2
        tau = np.array([40.0, 20.0])
        r0 = np.array([1.0, 0.0, 0.0])
        mean_motion = np.sqrt(mu)
        f, g = operator_factorization._lagrange_fg_fifth_order(tau, r0, np.array([0.0, mean_motion, 0.0]))
        f_err = np.abs(f - np.cos(mean_motion * tau))
        self.assertLess(float(f_err[0]), 2.0e-4)
        self.assertAlmostEqual(float(np.log2(f_err[0] / f_err[1])), 6.0, delta=0.1)
        self.assertLess(float(np.abs(mean_motion * g - np.sin(mean_motion * tau))[0]), 2.0e-4)

        v0 = np.array([0.006, 0.014, 0.003])

        def rhs(_t: float, state: np.ndarray) -> np.ndarray:
            return np.concatenate((state[3:], -mu * state[:3] / np.linalg.norm(state[:3]) ** 3))

        errors = []
        for span in (16.0, 8.0):
            truth = solve_ivp(rhs, (0.0, span), np.concatenate((r0, v0)), method="DOP853", rtol=1e-12, atol=1e-15).y[
                :3, -1
            ]
            f, g = operator_factorization._lagrange_fg_fifth_order(np.array([span]), r0, v0)
            errors.append(float(np.linalg.norm(f[0] * r0 + g[0] * v0 - truth)))
        self.assertLess(errors[0], 1.0e-5)
        self.assertAlmostEqual(float(np.log2(errors[0] / errors[1])), 6.0, delta=0.5)

    def test_heliocentric_linear_track_fits_bound_and_hyperbolic_bodies(self) -> None:
        ephem = ssqb.run_ephemeris_benchmarks()
        self.assertEqual(len(ephem), 5)
        registered = {row["body_class"]: row for row in ephem}["hyperbolic_interstellar_25au_v_inf_30km_s"]
        self.assertAlmostEqual(registered["v_inf_km_s"], 30.0, places=9)
        self.assertLess(registered["pi_delta_rel_error"], 1e-8)
        by_class = {row["body_class"]: row for row in ephem}

        mba = by_class["main_belt_asteroid_2.5au"]
        self.assertLess(mba["fit6_max_residual_px"], 0.01)
        self.assertLess(mba["pi_delta_rel_error"], 1e-3)
        self.assertGreater(mba["straight4_30au_max_residual_px"], 10.0)

        iso = by_class["hyperbolic_interstellar_25au_e_gt_1"]
        self.assertTrue(bool(iso["is_unbound_hyperbolic"]))
        self.assertLess(iso["fit6_max_residual_px"], 1e-4)
        self.assertLess(iso["pi_delta_rel_error"], 1e-5)

    def test_retained_quantum_bounds_record_schema_and_verdicts(self) -> None:
        record_path = REPO_ROOT / "docs/evidence/tess-tglc-star-model/solar-system-quantum-bounds.json"
        record = json.loads(record_path.read_text(encoding="utf-8"))
        ssqb.validate(record)
        self.assertEqual(record["predictions"]["C0"]["status"], "no_computed_cell_reaches_unit_speedup")
        self.assertEqual(record["predictions"]["P_Q2"]["status"], "falsified")
        self.assertEqual(record["predictions"]["P_Q3"]["status"], "holds")
        cross = record["fault_tolerant_crossover"]
        table = next(r for r in record["regimes"] if r["regime"] == "R3_tess_cross_sector_wide_family")
        loads = 2.0 * (float(table["qrom_table_entries"]) - 1.0)
        self.assertAlmostEqual(cross["wide_qram_free_gates_per_iteration"], 512.0 + loads)
        self.assertLess(cross["wide_qram_free_eps_2q_star"], cross["wide_eps_2q_star"])
        self.assertLess(float(record["summary_bounds"]["max_speedup_upper_bound"]), 1.0e-3)
