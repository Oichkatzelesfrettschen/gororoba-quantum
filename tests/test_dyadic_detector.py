"""Deterministic, seed-free cross-domain tests for the overcomplete dyadic Haar
octave-whitened matched filter and multichannel PVI discontinuity detector.
"""

from __future__ import annotations

import unittest

import numpy as np

from dyadic_detector import (
    dyadic_multichannel_pvi,
    dyadic_octave_matched_filter,
    undecimated_haar_detail,
)


def _deterministic_red_noise(n: int) -> np.ndarray:
    """Deterministic multi-harmonic 1/f-like colored noise (seed-free)."""
    t = np.arange(n, dtype=np.float64)
    noise = np.zeros(n, dtype=np.float64)
    # Power-law amplitude ~ 1/k across harmonic frequencies k = 1..64
    for k in range(1, 65):
        phase = 0.7 * k * k + 1.3 * k
        noise += (1.0 / float(k)) * np.sin(2.0 * np.pi * k * t / n + phase)
    return noise


class TestDyadicDetector(unittest.TestCase):
    def test_undecimated_haar_is_shift_invariant_and_constant_invariant(self) -> None:
        n = 64
        x = np.zeros(n, dtype=np.float64)
        x[20:28] = -1.0
        x_shifted = np.roll(x, 3)

        w0 = undecimated_haar_detail(x, 2)
        w0_const = undecimated_haar_detail(x + 42.5, 2)
        w0_shifted = undecimated_haar_detail(x_shifted, 2)

        np.testing.assert_allclose(w0, w0_const, atol=1e-12)
        # Interior shifted coefficients match exactly.
        np.testing.assert_allclose(w0[:-3], w0_shifted[3:], atol=1e-12)

    def test_dyadic_filter_beats_raw_matched_filter_on_tess_transit_in_red_noise(self) -> None:
        # TESS/Kepler-style localized boxcar transit dip (6 bins) in strong 1/f stellar rotation drift
        # (periods 32..512 bins) plus small white-like high-frequency floor.
        n = 512
        t = np.arange(n, dtype=np.float64)
        stellar_drift = np.zeros(n, dtype=np.float64)
        for k in range(1, 17):
            stellar_drift += (12.0 / float(k)) * np.sin(2.0 * np.pi * k * t / n + 0.7 * k * k)
        hf_noise = 0.08 * np.cos(2.0 * np.pi * 137.0 * t / n) + 0.08 * np.sin(2.0 * np.pi * 211.0 * t / n)
        background = stellar_drift + hf_noise

        template = np.zeros(n, dtype=np.float64)
        template[240:246] = -1.0
        true_depth = 1.2
        sig = background + true_depth * template

        # Naive unweighted time-domain matched filter (blind to 1/f noise spectrum)
        raw_amp = float(np.dot(sig - np.mean(sig), template) / np.dot(template, template))
        raw_se = float(np.std(background) / np.sqrt(np.dot(template, template)))
        raw_snr = abs(raw_amp / raw_se)

        dyadic_sig = dyadic_octave_matched_filter(sig, template)
        dyadic_null = dyadic_octave_matched_filter(background, template)

        # Dyadic octave whitening beats naive matched filtering by > 3x while rejecting pure red-noise null.
        self.assertGreater(dyadic_sig.snr, 3.0 * raw_snr)
        self.assertGreater(dyadic_sig.snr, 5.0)
        self.assertLess(abs(dyadic_null.snr), 3.0)

    def test_dyadic_filter_recovers_damped_ringdown_echo_in_smooth_drift(self) -> None:
        # Cataldo/black-hole-style damped sinusoidal echo embedded in smooth background drift.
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

        self.assertGreater(dyadic_sig.snr, 6.0)
        self.assertLess(abs(dyadic_null.snr), 3.0)

    def test_multichannel_pvi_localizes_heliospheric_current_sheet(self) -> None:
        # 3-component heliospheric magnetic field (Bx, By, Bz) with turbulent background + sharp current sheet at t=150.
        n = 300
        t = np.arange(n, dtype=np.float64)
        bx = 0.25 * _deterministic_red_noise(n)
        by = 0.25 * np.roll(_deterministic_red_noise(n), 37)
        bz = 0.25 * np.roll(_deterministic_red_noise(n), 91)
        # Sharp Harris-like current-sheet reversal in Bx and By at index 150
        bx[150:] += 4.5
        by[150:] -= 3.5
        b_field = np.column_stack([bx, by, bz])

        res = dyadic_multichannel_pvi(b_field, scale_power=0)
        # Exact peak localization at t=149 (increment b[150] - b[149]) with high PVI (> 5).
        self.assertEqual(res.peak_index, 149)
        self.assertGreater(res.peak_pvi, 5.0)
        # Background median PVI is ~1 by construction.
        self.assertLess(float(np.median(res.pvi)), 1.5)
        self.assertEqual(len(t), n)
