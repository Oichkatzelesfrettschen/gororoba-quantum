"""Deterministic tests for TESS self-exclusion geometry, Walsh-Hadamard temporal calibration,
and exact 2^n Cayley-Dickson bentness and associator scaling laws.
"""

from __future__ import annotations

import unittest
from fractions import Fraction

import numpy as np

from cd_core import cd_sign
from coherent_cd_sign import associator_return
from tess.dyadic_calibration import (
    cd_sign_bent_and_associator_profile,
    cd_sign_table_2d_walsh_spectrum,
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

    def test_cd_sign_table_is_bent_and_matches_cariow_row_sum_law(self) -> None:
        for bits in (1, 2, 3, 4, 5):
            dim = 1 << bits
            w2, row_l1 = cd_sign_table_2d_walsh_spectrum(bits)
            np.testing.assert_allclose(np.abs(w2), float(dim), atol=1e-9)
            if bits >= 2:
                profile = cd_sign_bent_and_associator_profile(bits)
                self.assertEqual(row_l1, 3 * dim - 4)
                self.assertEqual((dim * dim - row_l1) // 2, profile.cariow_row_twist_mismatches)

    def test_cd_associator_closed_form_matches_exhaustive_and_qiskit_circuit(self) -> None:
        for bits in (2, 3, 4):
            dim = 1 << bits
            assoc_count = 0
            for p in range(dim):
                for q in range(dim):
                    spq = cd_sign(dim, p, q)
                    pq = p ^ q
                    for r in range(dim):
                        lhs = spq * cd_sign(dim, pq, r)
                        rhs = cd_sign(dim, q, r) * cd_sign(dim, p, q ^ r)
                        if lhs == rhs:
                            assoc_count += 1
            profile = cd_sign_bent_and_associator_profile(bits)
            self.assertEqual(Fraction(assoc_count, dim**3), profile.associator_fraction)

        from qiskit.quantum_info import Statevector

        qc = associator_return(3, measure=False)
        sv = Statevector.from_instruction(qc)
        p0_qiskit = float(abs(sv.data[0]) ** 2)
        profile3 = cd_sign_bent_and_associator_profile(3)
        self.assertAlmostEqual(p0_qiskit, float(profile3.return_probability), places=12)

    def test_cd_high_dimensional_horizon_and_cariow_values(self) -> None:
        self.assertEqual(cd_sign_bent_and_associator_profile(4).cariow_multiplications, 122)
        self.assertEqual(cd_sign_bent_and_associator_profile(5).cariow_multiplications, 498)
        self.assertGreater(cd_sign_bent_and_associator_profile(9).visibility_ratio, 1)
        self.assertLess(cd_sign_bent_and_associator_profile(10).visibility_ratio, 1)

        p14 = cd_sign_bent_and_associator_profile(14)
        p15 = cd_sign_bent_and_associator_profile(15)
        p16 = cd_sign_bent_and_associator_profile(16)
        self.assertEqual(p14.dim, 16384)
        self.assertEqual(p15.dim, 32768)
        self.assertEqual(p16.dim, 65536)
        self.assertEqual(p14.associator_mean, Fraction(7 * (1 << 12) - 3, 1 << 38))
        self.assertEqual(p15.cariow_multiplications, (32768 * 32768 - 32768 + 4) // 2)
