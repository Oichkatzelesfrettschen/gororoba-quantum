"""Physical detector margins and rejection of incorrect Tautenburg inputs."""

import runpy
import unittest
from pathlib import Path

import numpy as np

SCRIPT = Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model/survey-response/tautenburg_pixels.py"
analysis = runpy.run_path(str(SCRIPT))
margin = analysis["margin_pixels"]


class TautenburgPixelsTest(unittest.TestCase):
    def test_pixel_centers_boundaries_and_exterior_corner(self):
        shape = (5, 9)
        self.assertEqual(margin((0, 0), shape), 0.5)
        self.assertEqual(margin((8, 4), shape), 0.5)
        self.assertEqual(margin((4, 2), shape), 2.5)
        for point in ((-0.5, 2), (8.5, 2), (4, -0.5), (4, 4.5)):
            self.assertEqual(margin(point, shape), 0.0)
        self.assertEqual(margin((4, 5.5), shape), -1.0)
        self.assertEqual(margin((11.5, 8.5), shape), -5.0)

    def test_rejects_nonfinite_position_and_invalid_detector(self):
        for point in ((1, np.nan), (np.inf, 1), (1,)):
            with self.assertRaises(ValueError):
                margin(point, (8, 8))
        with self.assertRaises(ValueError):
            margin((1, 1), (0, 8))

    def test_duplicate_missing_and_substituted_images(self):
        inventory = analysis["inventory"]
        rows = [
            {"survey": "ESA-Tautenburg", "image": f"033_01_2023011620{s}.fits"}
            for s in ("5828", "5853", "5917", "5950")
        ]
        self.assertEqual(inventory({"cadc": rows}), rows)
        for bad in (
            rows[:3],
            rows + [rows[0]],
            rows[:3] + [rows[0]],
            rows[:3] + [dict(rows[3], image="../other.fits")],
        ):
            with self.assertRaises(ValueError):
                inventory({"cadc": bad})
