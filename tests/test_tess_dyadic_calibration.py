"""Deterministic tests for TESS self-exclusion geometry and the Walsh-Hadamard sign-flip diagnostic."""

from __future__ import annotations

import unittest

import numpy as np

from cd_core import cd_sign
from tess.dyadic_calibration import (
    _cached_walsh_sequencies,
    _walsh_sequencies,
    fwht_1d,
    ivw_matched_amplitude,
    self_exclusion_band,
    walsh_hadamard_null_calibration,
)
from tess.path_photometry import matched_patch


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

    def test_off_line_pixels_and_track_angle(self) -> None:
        # A corner pixel off the track line loses its background at r = 3.1 px/day and 35 deg,
        # although the on-axis band [6.3, 7.65] clears the on-line reach 5 / cos(35 deg) = 6.10.
        corner = self_exclusion_band(3.1, track_angle_deg=35.0)
        self.assertGreater(corner.band_low_px, 5.0 / np.cos(np.radians(35.0)))
        self.assertTrue(corner.kills_complete_support)
        self.assertTrue(self_exclusion_band(2.777, track_angle_deg=-38.3).kills_complete_support)
        self.assertTrue(self_exclusion_band(2.649, track_angle_deg=-179.4).kills_complete_support)
        self.assertFalse(self_exclusion_band(5.70).kills_complete_support)

    def test_band_matches_matched_patch_on_a_synthetic_track(self) -> None:
        # Three-hour bins over twelve days; lags 1.5 and 3.0 days fall on bins, so the sampled
        # window ends coincide with the continuous ones and the two verdicts must agree.
        t = np.arange(96) * 0.125
        index = 48
        cube = np.ones((len(t), 81, 81))
        cases = {(3.1, 35.0): True, (2.777, -38.3): True, (2.649, 180.0): True, (5.7, 0.0): False, (2.736, 179.6): None}
        for (rate, angle), expected in cases.items():
            step = rate * np.array([np.cos(np.radians(angle)), np.sin(np.radians(angle))])
            path = 40.0 + (t - t[index])[:, None] * step[None, :]
            killed = matched_patch(cube.copy(), t, index, path, 40, 40) is None
            band = self_exclusion_band(rate, track_angle_deg=angle)
            self.assertEqual(killed, band.kills_complete_support, (rate, angle))
            if expected is not None:
                self.assertEqual(killed, expected, (rate, angle))

    def test_clearing_threshold_is_an_infimum(self) -> None:
        for rate, angle in ((2.20, 0.0), (3.1, 35.0), (2.777, -38.3)):
            threshold = self_exclusion_band(rate, track_angle_deg=angle).min_t_max_to_clear_days
            below = self_exclusion_band(rate, track_angle_deg=angle, t_max_days=threshold - 1e-6)
            above = self_exclusion_band(rate, track_angle_deg=angle, t_max_days=threshold + 1e-6)
            self.assertTrue(below.kills_complete_support)
            self.assertFalse(above.kills_complete_support)
        fast = self_exclusion_band(10.0)
        self.assertEqual(fast.min_t_max_to_clear_days, fast.t_min_days)
        self.assertFalse(self_exclusion_band(10.0, t_max_days=1.6).kills_complete_support)

    def test_constant_bias_reads_as_signal(self) -> None:
        n = 64
        idx = np.arange(n, dtype=np.float64)
        noise = 0.3 * np.cos(2.0 * np.pi * 29.0 * idx / n) + 0.2 * np.sin(2.0 * np.pi * 23.0 * idx / n)
        biased = walsh_hadamard_null_calibration(0.5 + noise - np.mean(noise), np.ones(n))
        self.assertGreater(biased.snr_high_sequency, 8.0)

    def test_fwht_and_sequency_match_the_hadamard_matrix(self) -> None:
        hadamard = np.ones((1, 1))
        for _ in range(4):
            hadamard = np.block([[hadamard, hadamard], [hadamard, -hadamard]])
        x = np.cos(np.arange(16) * 0.7) + 0.1 * np.arange(16)
        np.testing.assert_allclose(fwht_1d(x), hadamard @ x, atol=1e-12)
        changes = np.sum(hadamard[:, 1:] != hadamard[:, :-1], axis=1)
        np.testing.assert_array_equal(_walsh_sequencies(16), changes)


def _sylvester(order: int) -> np.ndarray:
    hadamard = np.ones((1, 1))
    while hadamard.shape[0] < order:
        hadamard = np.block([[hadamard, hadamard], [hadamard, -hadamard]])
    return hadamard


class TestSignFlipFamilies(unittest.TestCase):
    """Any column-orthogonal +-1 family gives the sign-flip null one mean square, sum w^2 a^2 / sum w."""

    def test_cayley_dickson_sign_tables_are_hadamard(self) -> None:
        for exponent in range(1, 7):
            dim = 2**exponent
            table = np.array([[cd_sign(dim, p, q) for q in range(dim)] for p in range(dim)], dtype=np.int64)
            np.testing.assert_array_equal(table @ table.T, dim * np.eye(dim, dtype=np.int64))
            np.testing.assert_array_equal(table.T @ table, dim * np.eye(dim, dtype=np.int64))

    def test_families_share_the_mean_square_null(self) -> None:
        bins, order = 45, 64
        t = np.arange(bins)
        amplitudes = np.sin(0.7 * t) + 0.01 * t
        weights = 1.0 + 0.5 * np.cos(0.3 * t) ** 2
        cd_table = np.array([[cd_sign(order, p, q) for q in range(order)] for p in range(order)], dtype=float)
        expected = float(np.sum(weights**2 * amplitudes**2) / np.sum(weights))
        for family in (_sylvester(order), cd_table):
            rows = family[:, :bins]
            flipped = rows @ (weights * amplitudes) / np.sqrt(np.sum(weights))
            self.assertAlmostEqual(float(np.mean(flipped**2)), expected, places=10)


def test_cached_walsh_map_uses_immutable_storage() -> None:
    cached = _cached_walsh_sequencies(16)
    np.testing.assert_array_equal(cached, _walsh_sequencies(16))
    with np.testing.assert_raises(ValueError):
        cached.setflags(write=True)
