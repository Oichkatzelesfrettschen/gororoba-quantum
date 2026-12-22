"""Cayley-Dickson shuffle null of the CCD search: bin map, pair signs, static cancellation and mode parsing."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model"))
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import blind_search_ccd as ccd  # noqa: E402


class CdShuffle(unittest.TestCase):
    def test_map_is_an_involution_on_the_live_bins(self) -> None:
        for p in (1, 5, 64, 127):
            source, _ = ccd.cd_shuffle(140, p, signed=True)
            live = np.nonzero(source >= 0)[0]
            self.assertTrue(np.array_equal(source[source[live]], live))
            self.assertTrue(np.all(source[live] == live ^ p))
            self.assertGreaterEqual(len(live), 128)

    def test_pairs_carry_opposite_signs(self) -> None:
        for p in range(1, 128):
            source, sign = ccd.cd_shuffle(140, p, signed=True)
            live = np.nonzero(source >= 0)[0]
            self.assertTrue(np.all(sign[live] == -sign[source[live]]), p)

    def test_signed_stack_cancels_a_static_residual_and_unsigned_keeps_it(self) -> None:
        n, side = 140, 6
        u = np.zeros((n, side, side))
        u[:, 2, 3] = 1.5
        f, w = u.copy(), np.ones_like(u)
        for signed, expected in ((True, 0.0), (False, None)):
            source, sign = ccd.cd_shuffle(n, 37, signed)
            u2, _, w2 = ccd.apply_cd_shuffle(u, f, w, source, sign)
            total = u2[:, 2, 3].sum()
            live = int((source >= 0).sum())
            self.assertAlmostEqual(total, 0.0 if expected is not None else 1.5 * live)
            self.assertEqual(int((w2[:, 2, 3] > 0).sum()), live)

    def test_signed_stack_suppresses_a_mover_on_its_own_track(self) -> None:
        n, side = 128, 140
        u = np.zeros((n, side, side))
        for t in range(n):
            u[t, 10, 5 + t] = 1.0
        f, w = u.copy(), np.ones_like(u)
        forward = sum(u[t, 10, 5 + t] for t in range(n))
        source, sign = ccd.cd_shuffle(n, 1, signed=True)
        u2, _, _ = ccd.apply_cd_shuffle(u, f, w, source, sign)
        shuffled = sum(u2[t, 10, 5 + t] for t in range(n))
        self.assertEqual(forward, 128.0)
        self.assertEqual(shuffled, 0.0)

    def test_mode_names(self) -> None:
        self.assertTrue(ccd.CD_MODE.match("cd1") and ccd.CD_MODE.match("cds127"))
        self.assertIsNone(ccd.CD_MODE.match("cd0"))
        self.assertIsNone(ccd.CD_MODE.match("cdx5"))
        with self.assertRaises(SystemExit):
            ccd.cd_shuffle(140, 256, signed=False)


if __name__ == "__main__":
    unittest.main()
