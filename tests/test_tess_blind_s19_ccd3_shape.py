"""Seed-free tests of the CCD 3 shape probe: the ePSF amplitude fit and the summary's empty-cell rule."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model"))

import blind_s19_ccd3_shape as probe  # noqa: E402

YY, XX = np.indices((9, 9)) - 4
KERNEL = np.exp(-(XX * XX + YY * YY) / (2.0 * 0.65**2))


def row(group: str, distance: float, factor: float, amplitude: float, recovered: bool = True) -> tuple:
    """One stamps.tsv row in HEADER order with the fields summarize reads set."""
    return (
        group,
        "0,0",
        "forward",
        10,
        20,
        distance,
        7.0,
        0.6,
        0.01,
        1.0,
        0.1,
        0.65,
        189,
        factor,
        recovered,
        amplitude,
    )


class EpsfAmplitudeTest(unittest.TestCase):
    def test_recovers_amplitude_over_a_constant(self):
        stamp = 3.5 * KERNEL + 0.25
        self.assertAlmostEqual(probe.epsf_amplitude(stamp, np.ones_like(stamp), KERNEL), 3.5, places=10)

    def test_skips_pixels_without_weight(self):
        stamp = 2.0 * KERNEL - 0.5
        variance = np.ones_like(stamp)
        variance[0, :] = np.nan
        stamp[1, :] = np.nan
        self.assertAlmostEqual(probe.epsf_amplitude(stamp, variance, KERNEL), 2.0, places=10)

    def test_too_few_pixels_is_nan(self):
        stamp = np.full((9, 9), np.nan)
        stamp[4, 4:7] = 1.0
        self.assertTrue(np.isnan(probe.epsf_amplitude(stamp, np.ones_like(stamp), KERNEL)))


class SummarizeTest(unittest.TestCase):
    def test_ratio_is_per_unit_factor(self):
        rows = [
            row("injection", 33.0, 1.0, 2.0),
            row("injection", 33.0, 2.0, 4.0),
            row("injection", 80.0, 1.0, 1.0),
            row("injection", 80.0, 3.0, 3.0),
            row("null", 30.0, 0.0, 0.0, recovered=False),
        ]
        text = probe.summarize(rows)
        self.assertIn("ratio 80 au over 33 au: 0.5000", text)

    def test_empty_distance_cell_is_nan(self):
        text = probe.summarize([row("injection", 33.0, 1.0, 2.0)])
        self.assertIn("at 80 au: nan (0 copies)", text)
        self.assertIn("ratio 80 au over 33 au: nan", text)


if __name__ == "__main__":
    unittest.main()
