"""Half-pixel matched-filter phases: kernels, half-pixel positions and the forced score."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model/half-pixel"))
import half_pixel_forced as hp  # noqa: E402


def gaussian(dx=0.0, dy=0.0, width=1.0):
    """A 23 x 23 half-pixel grid of a Gaussian centered at index 11, displaced by (dx, dy) pixels."""
    step = (np.arange(23) - 11) / 2
    return np.exp(-((step[:, None] - dy) ** 2 + (step[None, :] - dx) ** 2) / (2 * width**2))


class HalfPixel(unittest.TestCase):
    def test_phase_kernels_are_displaced_sources(self) -> None:
        pixels = np.arange(11) - 5
        for a, b in hp.PHASES:
            expected = np.exp(-((pixels[:, None] - a / 2) ** 2 + (pixels[None, :] - b / 2) ** 2) / 2)
            np.testing.assert_allclose(hp.phase_kernel(gaussian(), a, b), expected, rtol=0, atol=1e-15)
        for bad in ((np.ones((22, 23)), 0, 0), (gaussian(), 2, 0)):
            with self.assertRaises(ValueError):
                hp.phase_kernel(*bad)

    def test_half_positions_split_into_pixel_and_phase(self) -> None:
        whole, phase = hp.split_half([-1.0, -0.5, 0.0, 0.5, 3.5])
        self.assertEqual((whole.tolist(), phase.tolist()), ([-1, -1, 0, 0, 3], [0, 1, 0, 1, 1]))
        np.testing.assert_array_equal(whole + phase / 2, [-1.0, -0.5, 0.0, 0.5, 3.5])

    def test_forced_score_finds_the_moving_source(self) -> None:
        # A source moves half a pixel per bin along columns; each phase stack holds its own filtered image.
        bins, side = 8, 24
        rows, columns = np.indices((side, side))
        images = np.zeros((4, bins, side, side))
        start, move = np.array([8.5, 10.0]), np.stack([np.arange(bins) / 2, np.zeros(bins)], axis=1)
        for k, (a, b) in enumerate(hp.PHASES):
            for t in range(bins):
                x, y = start + move[t]
                images[k, t] = np.exp(-((columns + b / 2 - x) ** 2 + (rows + a / 2 - y) ** 2) / 2)
        weights = np.ones_like(images)
        half = hp.best_score(images, weights, 1.0, start, move, 0.5)
        whole = hp.best_score(images, weights, 1.0, start, move, 1.0)
        self.assertAlmostEqual(half, bins / np.sqrt(bins))
        self.assertLess(whole, 0.97 * half)
        # A swap of the column and row phases loses the source.
        self.assertLess(hp.best_score(images[[0, 2, 1, 3]], weights, 1.0, start, move, 0.5), half)

    def test_summary_uses_each_variants_own_clean_scores(self) -> None:
        rows = []
        for n in range(8):
            for variant, scale, gain in (("whole", 1.0, 5.0), ("half", 2.0, 20.0)):
                clean = scale * (n - 3.5)
                row = {"core": "0,1", "track": str(n), "variant": variant, "clean": str(clean)}
                rows.append(row | {"injected": str(clean + gain)})
        out = hp.summarize(rows)
        self.assertAlmostEqual(out["ratio"], 2.0)
        self.assertAlmostEqual(out["raw_ratio"], 4.0)
        self.assertEqual((out["better"], out["tracks"]), (1.0, 8))
        with self.assertRaises(ValueError):
            hp.summarize(rows[:-1])


if __name__ == "__main__":
    unittest.main()
