"""Joint fit, track noise scale and half-pixel phases of the sector 19 search: the identities their results rest on."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

EVIDENCE = Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model"
for folder in ("half-pixel", "track-scale", "joint-fit"):
    sys.path.insert(0, str(EVIDENCE / folder))
import half_pixel_forced as half  # noqa: E402
import joint_fit as joint  # noqa: E402
import track_scale as scale  # noqa: E402

SIGMA = 0.85


def gaussian_grid() -> np.ndarray:
    axis = (np.arange(23) - 11) / 2
    return np.exp(-(axis[:, None] ** 2 + axis[None] ** 2) / (2 * SIGMA**2))


def correlated(n: int, r: float) -> np.ndarray:
    return r ** np.abs(np.subtract.outer(np.arange(n), np.arange(n)))


class JointFit(unittest.TestCase):
    def test_precision_ignores_a_constant_and_inverts_the_rest(self) -> None:
        covariance = correlated(30, 0.6) + 0.1
        g = joint.precision(covariance)
        project = np.eye(30) - 1 / 30
        np.testing.assert_allclose(g @ np.ones(30), 0, atol=1e-9)
        np.testing.assert_allclose(g @ (project @ covariance @ project), project, atol=1e-9)

    def test_score_has_unit_variance_and_the_norm_as_signal(self) -> None:
        """For u = a s + b 1 + n with cov n = C, s'Gu / sqrt(s'Gs) has mean a sqrt(s'Gs) and variance 1."""
        covariance = correlated(40, 0.7)
        g = joint.precision(covariance)
        s = np.exp(-0.5 * ((np.arange(40) - 13) / 4.0) ** 2)
        norm = s @ g @ s
        weights = g @ s / np.sqrt(norm)
        self.assertAlmostEqual(float(weights @ covariance @ weights), 1.0)
        self.assertAlmostEqual(float(weights @ (3.0 * s + 5.0)), 3.0 * float(np.sqrt(norm)))

    def test_autocorrelation_of_a_gaussian(self) -> None:
        d = np.array([[0.0, 0.0], [1.0, 0.0], [0.0, -1.0], [2.0, 1.0], [40.0, 0.0]])
        found = joint.autocorrelation(gaussian_grid())(d)
        np.testing.assert_allclose(found, np.exp(-(d**2).sum(1) / (4 * SIGMA**2)), atol=0.02)
        self.assertAlmostEqual(float(found[0]), 1.0)

    def test_star_mask_covers_two_pixels_about_a_star(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            table = Path(folder) / "stars.tsv"
            table.write_text("name\tkind\tmag\tcolumn\trow\na\tgaia\t10.0\t110.2\t207.9\nb\tgaia\t10.0\t500.0\t500.0\n")
            mask = joint.star_mask(table, 100, 200, (20, 30))
        yy, xx = np.mgrid[:20, :30]
        np.testing.assert_array_equal(mask, np.hypot(yy - 8, xx - 10) <= 2)


class TrackScale(unittest.TestCase):
    def test_margin_uses_the_threshold_of_the_shell_of_the_peak(self) -> None:
        rows = [
            {"column": "10", "row": "10", "shell": "1"},
            {"column": "11", "row": "10", "shell": "4"},
            {"column": "50", "row": "50", "shell": "4"},
        ]
        bodies = [(10, 10, 1.0, 33.0), (90, 90, 1.0, 33.0)]
        found = scale.margins(rows, np.array([6.6, 7.0, 9.0]), np.array([6.0, 6.0, 6.0, 7.0]), bodies)
        np.testing.assert_allclose(found, [1.1, 0.0])


class HalfPixel(unittest.TestCase):
    def test_phases_sample_the_displaced_kernel(self) -> None:
        rows, columns = np.indices((11, 11)) - 5
        for a, b in half.PHASES:
            exact = np.exp(-((rows - a / 2) ** 2 + (columns - b / 2) ** 2) / (2 * SIGMA**2))
            np.testing.assert_allclose(half.phase_kernel(gaussian_grid(), a, b), exact)

    def test_positions_split_into_pixel_and_phase(self) -> None:
        whole, phase = half.split_half(np.array([3.0, 3.5, -0.5]))
        self.assertEqual(whole.tolist(), [3, 3, -1])
        self.assertEqual(phase.tolist(), [0, 1, 1])


if __name__ == "__main__":
    unittest.main()
