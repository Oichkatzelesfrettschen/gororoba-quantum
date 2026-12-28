"""Unit tests for TESS-Gaia roadmap items R-01, R-02, R-04, and R-05."""

from __future__ import annotations

import json
import math
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT / "gororoba_quantum") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "gororoba_quantum"))
if str(REPO_ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))
if str(REPO_ROOT / "docs/evidence/tess-tglc-star-model") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "docs/evidence/tess-tglc-star-model"))

import blind_s19_ccd3_cross_score as cs  # noqa: E402
import verify_tess_roadmap_r01_r05 as vtr  # noqa: E402

from tess import blind_search, ffi_field, field_reader, operator_factorization  # noqa: E402


class TestTessRoadmapR01ToR05(unittest.TestCase):
    """Test extended outer distance grid, multi-channel dyadic stack, radial sheets, slab 6 prefilter, and trailing."""

    def test_r01_outer_distance_grid_and_multichannel_dyadic_stack(self) -> None:
        grid = blind_search.outer_solar_system_distance_grid()
        self.assertAlmostEqual(float(grid[0]), 26.0, places=12)
        self.assertGreaterEqual(float(grid[-1]), 1000.0)
        self.assertTrue(bool(np.all(np.diff(grid) > 0.0)))

        times, obs, t0, obs0, n0 = vtr._sector_observer_geometry(n_bins=32, span_days=24.97)
        bank = operator_factorization.demodulated_track_bank_px(
            times, obs, t0, obs0, n0, 40.0, n_radial_sheets=1, include_solar_gravity=True
        )
        tree = operator_factorization.build_dyadic_track_tree(bank.dx, bank.dy)
        mx, my = tree.max_abs_dx, tree.max_abs_dy
        ny, nx = 6 + 2 * my, 6 + 2 * mx
        t_idx = np.arange(tree.n_bins, dtype=np.float64)[:, None, None]
        y_idx = np.arange(ny, dtype=np.float64)[None, :, None]
        x_idx = np.arange(nx, dtype=np.float64)[None, None, :]
        u_cube = np.cos(0.21 * t_idx - 0.17 * y_idx + 0.11 * x_idx)
        w_cube = np.broadcast_to(1.0 + 0.3 * np.sin(0.09 * t_idx + 0.13 * y_idx), u_cube.shape)

        snr_dag, su_dag, sw_dag = operator_factorization.dyadic_blind_search_stack(u_cube, w_cube, tree, kappa=1.0)
        cy, cx = slice(my, ny - my), slice(mx, nx - mx)
        for m in range(0, tree.n_tracks, max(1, tree.n_tracks // 12)):
            su_ref = blind_search.shift_sum(u_cube, bank.dx[m], bank.dy[m])
            sw_ref = blind_search.shift_sum(w_cube, bank.dx[m], bank.dy[m])
            snr_ref_core = su_ref[cy, cx] / np.sqrt(sw_ref[cy, cx])
            np.testing.assert_allclose(su_dag[m, cy, cx], su_ref[cy, cx], rtol=0.0, atol=1e-12)
            np.testing.assert_allclose(sw_dag[m, cy, cx], sw_ref[cy, cx], rtol=0.0, atol=1e-12)
            np.testing.assert_allclose(snr_dag[m, cy, cx], snr_ref_core, rtol=0.0, atol=1e-12)

        # Zero-weight frames produce NaN S/N rather than ZeroDivisionError.
        snr_zero, _, _ = operator_factorization.dyadic_blind_search_stack(u_cube, np.zeros_like(w_cube), tree)
        self.assertTrue(bool(np.isnan(snr_zero).all()))

    def test_r02_demodulated_track_bank_validation_and_hyperbolic_extension(self) -> None:
        times, obs, t0, obs0, n0 = vtr._sector_observer_geometry(n_bins=24, span_days=24.97)
        bank1 = operator_factorization.demodulated_track_bank_px(times, obs, t0, obs0, n0, 15.0, n_radial_sheets=1)
        bank5 = operator_factorization.demodulated_track_bank_px(times, obs, t0, obs0, n0, 15.0, n_radial_sheets=5)
        bank_hyp = operator_factorization.demodulated_track_bank_px(
            times, obs, t0, obs0, n0, 25.0, n_radial_sheets=3, max_speed_over_escape=2.0
        )
        self.assertGreater(bank5.raw_candidates, bank1.raw_candidates)
        self.assertGreater(bank5.distinct_tracks, bank1.distinct_tracks)
        self.assertGreater(bank_hyp.distinct_tracks, 10)

        for bad_sheets in (0, -2, True, 2.5):
            with self.assertRaises(ValueError):
                operator_factorization.demodulated_track_bank_px(
                    times,
                    obs,
                    t0,
                    obs0,
                    n0,
                    15.0,
                    n_radial_sheets=bad_sheets,  # type: ignore[arg-type]
                )

    def test_r02_radial_sheets_reach_the_rim_of_the_escape_ball(self) -> None:
        times, obs, t0, obs0, n0 = vtr._sector_observer_geometry(n_bins=16, span_days=24.97)
        v_esc = vtr.escape_speed_au_day(float(np.linalg.norm(obs0 + 14.0 * n0)))
        for sheets in (2, 5):
            bank = operator_factorization.demodulated_track_bank_px(
                times, obs, t0, obs0, n0, 14.0, n_radial_sheets=sheets
            )
            v = bank.velocities_au_day / v_esc
            radial = v @ n0
            tangential = np.linalg.norm(v - radial[:, None] * n0, axis=1)
            self.assertLessEqual(float(np.linalg.norm(v, axis=1).max()), 1.0 + 1e-12)
            rim = np.abs(tangential - 0.92) < 0.01
            self.assertTrue(rim.any())
            # An orbit at 0.92 of the escape speed across the sky may still recede at 0.39 of it.
            self.assertGreater(float(radial[rim].max()), 0.35)
            self.assertLess(float(radial[rim].min()), -0.35)

    def test_r02_every_bin_that_meets_the_range_carries_a_track(self) -> None:
        """With the ball at 10 lattice steps, the count follows from integers: bin j of n meets the range at (k, m) when
        max(0, |2j + 1 - n| - 1)^2 * 100 <= n^2 (100 - k^2 - m^2)."""
        times = np.linspace(-12.485, 12.485, 8)
        angle = 2.0 * np.pi * times / 365.25
        obs = np.stack([np.cos(angle), np.sin(angle), 0.0 * angle], axis=1)
        t0, obs0, n0 = 0.0, np.array([1.0, 0.0, 0.0]), np.array([1.0, 0.0, 0.0])
        step = 21.0 / blind_search.ARCSEC_PER_RAD * 20.0 / float(np.ptp(times))
        speed = 10.0 * step / vtr.escape_speed_au_day(float(np.linalg.norm(obs0 + 20.0 * n0)))
        for sheets in (5, 6, 8):
            bank = operator_factorization.demodulated_track_bank_px(
                times, obs, t0, obs0, n0, 20.0, n_radial_sheets=sheets, max_speed_over_escape=speed
            )
            expected = sum(
                100 * max(0, abs(2 * j + 1 - sheets) - 1) ** 2 <= sheets**2 * (100 - k * k - m * m)
                for k in range(-10, 11)
                for m in range(-10, 11)
                if k * k + m * m <= 100
                for j in range(sheets)
            )
            self.assertEqual(bank.raw_candidates, expected)

    def test_core_peak_equals_the_peak_of_shift_sums(self) -> None:
        times, obs, t0, obs0, n0 = vtr._sector_observer_geometry(n_bins=12, span_days=24.97)
        bank = operator_factorization.demodulated_track_bank_px(times, obs, t0, obs0, n0, 60.0, n_radial_sheets=1)
        side = 2 * (int(max(np.abs(bank.dx).max(), np.abs(bank.dy).max())) + 6) + 1
        t, y, x = np.indices((12, side, side), dtype=np.float64)
        flux = np.sin(1.7 * t + 0.9 * y * y + 1.3 * x * y)
        weight = 1.0 + 0.5 * np.cos(0.8 * t * x + 2.1 * y)
        c = side // 2
        core = (slice(c - 3, c + 4), slice(c - 3, c + 4))
        peak = max(
            float(
                (
                    blind_search.shift_sum(flux, dx, dy)[core] / np.sqrt(blind_search.shift_sum(weight, dx, dy)[core])
                ).max()
            )
            for dx, dy in zip(bank.dx, bank.dy, strict=True)
        )
        self.assertAlmostEqual(vtr._core_peak_snr(flux, weight, bank, c, c), peak, places=12)

    def test_r04_wide_slab6_prefilter_is_finite(self) -> None:
        frame, sky19, ref = vtr._build_synthetic_sector19_frame_and_sky()
        bins6, off6, resp6 = cs.prefilter_model(frame, 6, sky19, ref, None, h=0.01)
        self.assertEqual(len(bins6), cs.PREFILTER_BINS)
        self.assertTrue(bool(np.isfinite(off6).all()))
        self.assertTrue(bool(np.isfinite(resp6).all()))

    def test_r05_subhour_ffi_binning_and_trailed_epsf_kernels(self) -> None:
        t = np.array([0.0, 0.010, 0.025, 0.030, 0.130], dtype=np.float64)
        ok = np.array([True, True, True, True, True])
        edges_30m = field_reader.bin_edges(t, ok, bin_minutes=30.0)
        self.assertEqual(int(np.unique(edges_30m).size), 3)

        with self.assertRaisesRegex(ValueError, "no accepted cadences"):
            field_reader.bin_edges(t, np.zeros_like(ok), bin_minutes=30.0)
        for bad_min in (0.0, -10.0, 1441.0, math.nan, False):
            with self.assertRaisesRegex(ValueError, "invalid bin_minutes"):
                field_reader.bin_edges(t, ok, bin_minutes=bad_min)

        # Verify `ffi_field.bin_frames` honors `bin_minutes=30.0` end-to-end on FITS frames.
        w = WCS(naxis=2)
        w.wcs.ctype = ["RA---TAN", "DEC--TAN"]
        w.wcs.crpix = [10.0, 10.0]
        w.wcs.crval = [45.0, 20.0]
        w.wcs.cd = [[-5.8e-3, 0.0], [0.0, 5.8e-3]]
        hdr = w.to_header(relax=True)
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            paths = []
            # Four exposures spaced by 0.015 d (21.6 min): 4 bins at 10 min, 3 bins at 30 min, 1 bin at 180 min.
            for k, epoch in enumerate((0.0, 0.015, 0.030, 0.045)):
                hdu = fits.ImageHDU(np.full((24, 48), 100.0 + 10.0 * k, dtype=np.float32), header=hdr.copy())
                hdu.header["TSTART"] = epoch - 0.002
                hdu.header["TSTOP"] = epoch + 0.002
                hdu.header["DQUALITY"] = 0
                p = folder / f"f{k}.fits"
                fits.HDUList([fits.PrimaryHDU(), hdu]).writeto(p)
                paths.append(p)
            rec30 = ffi_field.bin_frames(paths, folder / "b30", columns=(5, 24), rows=(1, 20), bin_minutes=30.0)
            rec180 = ffi_field.bin_frames(paths, folder / "b180", columns=(5, 24), rows=(1, 20), bin_minutes=180.0)
            self.assertEqual(rec30["bins"], 3)
            self.assertEqual(rec30["bin_minutes"], 30.0)
            self.assertEqual(rec180["bins"], 1)
            # Retained records pin bins.json of the default width by digest.
            keys = {"frames", "accepted", "bins", "columns", "rows", "reference"}
            self.assertEqual(set(json.loads((folder / "b180/bins.json").read_text(encoding="utf-8"))), keys)

        # Verify `trailed_psf_kernel` accepts both float sigma_px and 23x23 oversampled ePSF grids.
        yy, xx = np.indices((23, 23), dtype=np.float64)
        epsf_grid = np.exp(-((xx - 11.0) ** 2 + (yy - 11.0) ** 2) / (2.0 * (1.6**2)))
        k_grid = operator_factorization.trailed_psf_kernel(epsf_grid, 3.0, -1.5, size=11, n_substeps=17)
        k_gauss = operator_factorization.trailed_psf_kernel(0.8, 3.0, -1.5, size=11, n_substeps=17)
        self.assertAlmostEqual(float(np.sum(k_grid)), 1.0, places=14)
        self.assertAlmostEqual(float(np.sum(k_gauss)), 1.0, places=14)
        np.testing.assert_allclose(k_grid, k_gauss, rtol=0.0, atol=2.5e-2)

    def test_trail_fractions_join_the_untrailed_limit(self) -> None:
        fractions = operator_factorization.analytic_trail_snr_fractions
        self.assertEqual(fractions(0.0, 0.8), (1.0, 1.0))
        for length in (1e-200, 1e-8, 1e-7, 1e-4, 1.59e-3, 1.61e-3, 1e-2):
            v = length / 1.6
            point, trailed = fractions(length, 0.8)
            self.assertAlmostEqual(point, 1.0 - v * v / 12.0, delta=1e-9)
            self.assertAlmostEqual(trailed, 1.0 - v * v / 12.0, delta=1e-9)
            self.assertLessEqual(trailed, 1.0)

    def test_retained_roadmap_verification_record(self) -> None:
        rec_path = REPO_ROOT / "docs/evidence/tess-tglc-star-model/roadmap-r01-r05-verification.json"
        rec = json.loads(rec_path.read_text(encoding="utf-8"))
        vtr.validate(rec)
