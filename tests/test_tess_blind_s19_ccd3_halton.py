"""The vectorized Halton sequence of the cross-sector scorer keeps every bit of the per-point radical inverse."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model"))

import blind_s19_ccd3_cross_score as cs  # noqa: E402


def per_point(count: int, dims: int, start: int) -> np.ndarray:
    out = np.empty((count, dims))
    for d in range(dims):
        p = cs.HALTON_PRIMES[d]
        for i in range(count):
            f, r, n = 1.0, 0.0, start + i + 1
            while n:
                f /= p
                r += f * (n % p)
                n //= p
            out[i, d] = 2.0 * r - 1.0
    return out


class HaltonBits(unittest.TestCase):
    def test_matches_per_point_loop(self):
        for count, dims, start in ((1, 1, 0), (5000, 6, 0), (3000, 6, 1), (2000, 4, 123457)):
            with self.subTest(count=count, dims=dims, start=start):
                got, want = cs.halton(count, dims, start), per_point(count, dims, start)
                self.assertEqual(got.tobytes(), want.tobytes())

    def test_empty(self):
        self.assertEqual(cs.halton(0, 3).shape, (0, 3))
