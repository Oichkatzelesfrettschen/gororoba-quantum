"""Deterministic tests for TESS self-exclusion geometry and the Walsh-Hadamard sign-flip diagnostic."""

from __future__ import annotations

import unittest

import numpy as np

from tess.dyadic_calibration import (
    ivw_matched_amplitude,
    self_exclusion_band,
    walsh_hadamard_null_calibration,
)


class TestTessDyadicCalibration(unittest.TestCase):
    def test_self_exclusion_band_reproduces_tno2_collapse_and_repair(self) -> None:
        slow_tno2 = self_exclusion_band(2.20)
        self.assertAlmostEqual(slow_tno2.critical_rate_px_per_day, 4.0)
        self.assertTrue(slow_tno2.band_nonempty)
        self.assertTrue(slow_tno2.kills_complete_support)
        self.assertAlmostEqual(slow_tno2.band_low_px, 3.60)
        self.assertAlmostEqual(slow_tno2.band_high_px, 6.30)

        repaired = self_exclusion_band(2.20, t_max_days=slow_tno2.min_t_max_to_clear_days + 0.25)
        self.assertFalse(repaired.kills_complete_support)

        fast_kbo = self_exclusion_band(5.70)
        self.assertFalse(fast_kbo.band_nonempty)
        self.assertFalse(fast_kbo.kills_complete_support)

    def test_walsh_calibration_recovers_tno2_signal_and_rejects_null_with_drift(self) -> None:
        # Deterministic 128-bin TNO-2 calibrated trace: A = 0.81 e-/s, slow scattered-light drift,
        # and deterministic zero-mean multi-harmonic fluctuation (seed-free).
        n = 128
        idx = np.arange(n, dtype=np.float64)
        variances = np.full(n, 0.75**2, dtype=np.float64)
        variances[::8] = 4.5**2
        drift = 0.80 * np.sin(2.0 * np.pi * idx / n) + 0.40 * np.cos(4.0 * np.pi * idx / n)
        osc = (
            0.35 * np.cos(2.0 * np.pi * 37.0 * idx / n)
            + 0.30 * np.sin(2.0 * np.pi * 53.0 * idx / n)
            + 0.25 * np.cos(2.0 * np.pi * 61.0 * idx / n)
        )
        osc -= np.mean(osc)

        sig_amps = 0.81 + drift + osc
        null_amps = drift + osc

        ivw_sig = ivw_matched_amplitude(sig_amps, variances)
        wh_sig = walsh_hadamard_null_calibration(sig_amps, variances)
        wh_null = walsh_hadamard_null_calibration(null_amps, variances)

        self.assertEqual(ivw_sig.n_valid, n)
        self.assertAlmostEqual(wh_sig.ivw_amplitude, ivw_sig.amplitude, places=12)
        self.assertGreater(wh_sig.snr_high_sequency, 8.0)
        self.assertLess(abs(wh_null.snr_high_sequency), 1.0)
        self.assertGreater(wh_null.drift_ratio, 1.0)

    def test_track_angle_extends_the_patch_reach(self) -> None:
        row_aligned = self_exclusion_band(2.777)
        diagonal = self_exclusion_band(2.777, track_angle_deg=-38.3)
        self.assertFalse(row_aligned.kills_complete_support)
        self.assertTrue(diagonal.kills_complete_support)
        self.assertAlmostEqual(diagonal.patch_reach_px, 5.0 / np.cos(np.radians(38.3)))
        self.assertTrue(self_exclusion_band(2.649, track_angle_deg=-179.4).kills_complete_support)
        fast = self_exclusion_band(10.0)
        self.assertGreaterEqual(fast.min_t_max_to_clear_days, fast.t_min_days)
        at_bound = self_exclusion_band(2.20, t_max_days=self_exclusion_band(2.20).min_t_max_to_clear_days)
        self.assertTrue(at_bound.kills_complete_support)

    def test_constant_bias_reads_as_signal(self) -> None:
        n = 64
        idx = np.arange(n, dtype=np.float64)
        noise = 0.3 * np.cos(2.0 * np.pi * 29.0 * idx / n) + 0.2 * np.sin(2.0 * np.pi * 23.0 * idx / n)
        biased = walsh_hadamard_null_calibration(0.5 + noise - np.mean(noise), np.ones(n))
        self.assertGreater(biased.snr_high_sequency, 8.0)
