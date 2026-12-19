"""Exhaustive checks of the closed-form Cayley-Dickson sign-table invariants in cd_scaling."""

from __future__ import annotations

import unittest
from fractions import Fraction

import numpy as np

from cd_core import cd_sign
from cd_scaling import cd_sign_bent_and_associator_profile, cd_sign_table_2d_walsh_spectrum


def _associator_agreements(bits: int) -> int:
    dim = 1 << bits
    sign = np.array([[cd_sign(dim, p, q) for q in range(dim)] for p in range(dim)], dtype=np.int8)
    p, q, r = np.meshgrid(np.arange(dim), np.arange(dim), np.arange(dim), indexing="ij")
    lhs = sign[p, q] * sign[p ^ q, r]
    rhs = sign[q, r] * sign[p, q ^ r]
    return int(np.sum(lhs == rhs))


class TestCdScaling(unittest.TestCase):
    def test_sign_table_is_bent_with_its_row_sums(self) -> None:
        for bits in range(1, 8):
            dim = 1 << bits
            w2, row_l1 = cd_sign_table_2d_walsh_spectrum(bits)
            np.testing.assert_allclose(np.abs(w2), float(dim), atol=1e-9)
            rows = [sum(cd_sign(dim, p, k ^ p) for p in range(dim)) for k in range(dim)]
            self.assertEqual(rows, [2 - dim] + [2] * (dim - 1))
            self.assertEqual(row_l1, sum(abs(v) for v in rows))

    def test_linear_twist_distances_follow_from_bentness(self) -> None:
        for bits in range(2, 5):
            dim = 1 << bits
            w2, _ = cd_sign_table_2d_walsh_spectrum(bits)
            distances = np.rint((dim * dim - w2) / 2).astype(int)
            profile = cd_sign_bent_and_associator_profile(bits)
            self.assertEqual(int(distances.min()), profile.linear_twist_mismatches)
            self.assertEqual(int(np.sum(distances == profile.linear_twist_mismatches)), dim * (dim + 1) // 2)

    def test_associator_closed_form_matches_exhaustive_count(self) -> None:
        for bits in range(2, 7):
            profile = cd_sign_bent_and_associator_profile(bits)
            self.assertEqual(Fraction(_associator_agreements(bits), 1 << (3 * bits)), profile.associator_fraction)

    def test_cariow_values_and_visibility_horizon(self) -> None:
        self.assertEqual(cd_sign_bent_and_associator_profile(4).cariow_multiplications, 122)
        self.assertEqual(cd_sign_bent_and_associator_profile(5).cariow_multiplications, 498)
        self.assertGreater(cd_sign_bent_and_associator_profile(9).visibility_ratio, 1)
        self.assertLess(cd_sign_bent_and_associator_profile(10).visibility_ratio, 1)
