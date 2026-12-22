"""Deterministic, seed-free cross-domain tests for the overcomplete dyadic
octave-whitened matched filter and multichannel PVI discontinuity detector.
"""

from __future__ import annotations

import unittest

import numpy as np

from dyadic_detector import (
    dyadic_multichannel_pvi,
    dyadic_octave_matched_filter,
    undecimated_dyadic_detail,
    undecimated_haar_detail,
)


def _deterministic_red_noise(n: int) -> np.ndarray:
    """Deterministic multi-harmonic 1/f-like colored noise (seed-free)."""
    t = np.arange(n, dtype=np.float64)
    noise = np.zeros(n, dtype=np.float64)
    for k in range(1, 65):
        phase = 0.7 * k * k + 1.3 * k
        noise += (1.0 / float(k)) * np.sin(2.0 * np.pi * k * t / n + phase)
    return noise


class TestDyadicDetector(unittest.TestCase):
    def test_schur_complement_identity_matches_3block_filter(self) -> None:
        # Projecting a middle-third box on a 3*tau window orthogonal to {1, t} yields
        # [-1, +2, -1]/3 with exact Schur-complement pivot ||s_perp||^2 = 2*tau/3.
        for tau in (4, 6):
            n_win = 3 * tau
            t = np.arange(n_win, dtype=np.float64)
            s = np.zeros(n_win, dtype=np.float64)
            s[tau : 2 * tau] = 1.0
            nuisance = np.column_stack([np.ones(n_win), t])
            proj = nuisance @ np.linalg.lstsq(nuisance, s, rcond=None)[0]
            s_perp = s - proj
            expected = np.concatenate([-np.ones(tau), 2.0 * np.ones(tau), -np.ones(tau)]) / 3.0
            np.testing.assert_allclose(s_perp, expected, atol=1e-12)
            self.assertAlmostEqual(float(np.dot(s_perp, s_perp)), 2.0 * tau / 3.0, places=12)

    def test_undecimated_haar_is_shift_invariant_and_constant_invariant(self) -> None:
        n = 64
        x = np.zeros(n, dtype=np.float64)
        x[20:28] = -1.0
        x_shifted = np.roll(x, 3)

        w0 = undecimated_haar_detail(x, 2)
        w0_const = undecimated_haar_detail(x + 42.5, 2)
        w0_shifted = undecimated_haar_detail(x_shifted, 2)

        np.testing.assert_allclose(w0, w0_const, atol=1e-12)
        np.testing.assert_allclose(w0[:-3], w0_shifted[3:], atol=1e-12)

    def test_noiseless_linear_drift_triggers_wheel_bottom_degenerate_guard(self) -> None:
        # Exact linear drift has zero 2-vanishing-moment detail (only ~1e-15 rounding noise);
        # the filter must flag all octaves degenerate rather than dividing by rounding noise.
        n = 128
        t = np.arange(n, dtype=np.float64)
        linear_drift = 3.5 + 0.25 * t
        template = np.zeros(n, dtype=np.float64)
        template[50:56] = -1.0
        detail = undecimated_dyadic_detail(linear_drift, 2, vanishing_moments=2)
        self.assertLess(float(np.max(np.abs(detail))), 1e-12)

        with self.assertRaisesRegex(ValueError, "wheel bottom stratum"):
            dyadic_octave_matched_filter(linear_drift, template, vanishing_moments=2)

    def test_degenerate_guard_is_invariant_under_units_and_offsets(self) -> None:
        # The rounding floor scales with the data: the transit fixture keeps its S/N and its active
        # octaves from 1e-12 to 1e8, and a noiseless drift at a realistic flux offset stays degenerate.
        n = 512
        t = np.arange(n, dtype=np.float64)
        background = np.zeros(n, dtype=np.float64)
        for k in range(1, 17):
            background += (12.0 / float(k)) * np.sin(2.0 * np.pi * k * t / n + 0.7 * k * k)
        background += 0.08 * np.cos(2.0 * np.pi * 137.0 * t / n) + 0.08 * np.sin(2.0 * np.pi * 211.0 * t / n)
        template = np.zeros(n, dtype=np.float64)
        template[240:246] = -1.0
        sig = background + 1.2 * template
        unit = dyadic_octave_matched_filter(sig, template)
        for scale in (1e-12, 1e8):
            scaled = dyadic_octave_matched_filter(scale * sig, template)
            self.assertEqual(scaled.active_octaves, unit.active_octaves)
            self.assertAlmostEqual(scaled.nominal_snr, unit.nominal_snr, places=6)
            self.assertAlmostEqual(scaled.empirical_snr, unit.empirical_snr, places=6)

        n = 1024
        t = np.arange(n, dtype=np.float64)
        dip = np.zeros(n, dtype=np.float64)
        dip[500:506] = -1.0
        drift = 1e5 + 0.3337 * t + 0.5 * dip
        with self.assertRaisesRegex(ValueError, "wheel bottom stratum"):
            dyadic_octave_matched_filter(drift, dip)

    def test_dyadic_filter_beats_raw_matched_filter_on_tess_transit_in_red_noise(self) -> None:
        n = 512
        t = np.arange(n, dtype=np.float64)
        stellar_drift = np.zeros(n, dtype=np.float64)
        for k in range(1, 17):
            stellar_drift += (12.0 / float(k)) * np.sin(2.0 * np.pi * k * t / n + 0.7 * k * k)
        hf_noise = 0.08 * np.cos(2.0 * np.pi * 137.0 * t / n) + 0.08 * np.sin(2.0 * np.pi * 211.0 * t / n)
        background = stellar_drift + hf_noise

        template = np.zeros(n, dtype=np.float64)
        template[240:246] = -1.0
        sig = background + 1.2 * template

        raw_amp = float(np.dot(sig - np.mean(sig), template) / np.dot(template, template))
        raw_se = float(np.std(background) / np.sqrt(np.dot(template, template)))
        raw_snr = abs(raw_amp / raw_se)

        dyadic_sig = dyadic_octave_matched_filter(sig, template)
        dyadic_null = dyadic_octave_matched_filter(background, template)

        # Both nominal and combined-null-calibrated empirical S/N beat naive matched filtering by > 3x.
        self.assertGreater(dyadic_sig.nominal_snr, 3.0 * raw_snr)
        self.assertGreater(dyadic_sig.empirical_snr, 3.0 * raw_snr)
        self.assertGreater(dyadic_sig.empirical_snr, 5.0)
        self.assertLess(abs(dyadic_null.empirical_snr), 3.0)

    def test_dyadic_filter_recovers_damped_ringdown_echo_in_smooth_drift(self) -> None:
        n = 512
        t = np.arange(n, dtype=np.float64)
        drift = (
            15.0 * np.sin(2.0 * np.pi * t / n) + 10.0 * np.cos(4.0 * np.pi * t / n) + 0.5 * _deterministic_red_noise(n)
        )
        template = np.zeros(n, dtype=np.float64)
        local = t[200:248] - 200.0
        template[200:248] = np.exp(-local / 12.0) * np.cos(2.0 * np.pi * local / 4.0)
        sig = drift + 1.5 * template

        dyadic_sig = dyadic_octave_matched_filter(sig, template)
        dyadic_null = dyadic_octave_matched_filter(drift, template)

        self.assertGreater(dyadic_sig.empirical_snr, 6.0)
        self.assertLess(abs(dyadic_null.empirical_snr), 3.0)

    def test_multichannel_pvi_localizes_current_sheet_and_handles_mixed_units(self) -> None:
        # 1) Same-unit 3-component magnetic field (Bx, By, Bz) with sharp jump between t=149 and t=150.
        n = 300
        bx = 0.25 * _deterministic_red_noise(n)
        by = 0.25 * np.roll(_deterministic_red_noise(n), 37)
        bz = 0.25 * np.roll(_deterministic_red_noise(n), 91)
        bx[150:] += 4.5
        by[150:] -= 3.5
        b_field = np.column_stack([bx, by, bz])

        res_euclid = dyadic_multichannel_pvi(b_field, scale_power=0, standardize_channels=False)
        self.assertEqual(res_euclid.peak_index, 149)
        self.assertGreater(res_euclid.peak_pvi, 5.0)
        self.assertLess(float(np.median(res_euclid.pvi)), 1.5)

        # 2) Mixed-unit heliosphere-style cube: temperature (~1e5 K), speed (~400 km/s), and Bz (~1 nT).
        # The discontinuity sits ONLY in Bz at t=150. Raw Euclidean norm is swamped by temperature;
        # per-channel MAD standardization recovers index 149 cleanly.
        temp_k = 1.0e5 + 1.5e4 * _deterministic_red_noise(n)
        speed_kms = 400.0 + 30.0 * np.roll(_deterministic_red_noise(n), 19)
        bz_only = 0.25 * np.roll(_deterministic_red_noise(n), 53)
        bz_only[150:] += 5.0
        mixed = np.column_stack([temp_k, speed_kms, bz_only])

        raw_mixed = dyadic_multichannel_pvi(mixed, scale_power=0, standardize_channels=False)
        std_mixed = dyadic_multichannel_pvi(mixed, scale_power=0, standardize_channels=True)
        self.assertNotEqual(raw_mixed.peak_index, 149)
        self.assertEqual(std_mixed.peak_index, 149)
        self.assertGreater(std_mixed.peak_pvi, 5.0)

    def test_multichannel_pvi_is_invariant_under_channel_units(self) -> None:
        n = 300
        cube = np.column_stack(
            [
                _deterministic_red_noise(n),
                np.roll(_deterministic_red_noise(n), 19),
                np.roll(_deterministic_red_noise(n), 53),
            ]
        )
        cube[150:, 2] += 5.0
        unit = dyadic_multichannel_pvi(cube, scale_power=0)
        scaled = dyadic_multichannel_pvi(cube * np.array([1e-9, 1.0, 1e7]), scale_power=0)
        self.assertEqual(scaled.peak_index, unit.peak_index)
        np.testing.assert_allclose(scaled.pvi, unit.pvi, rtol=1e-9)
