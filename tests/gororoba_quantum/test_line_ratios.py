"""The readings of line_ratios.py on built fields whose answer is known."""

import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "docs" / "evidence" / "signed-field-control"))
import line_ratios as lr  # noqa: E402

RAMP = np.linspace(0.0, 1.0, 300)
# A second ramp in an order unrelated to the first: the golden-ratio sequence.
MIXED = np.modf(np.arange(300) * 0.6180339887498949)[0]


class ReadingTest(unittest.TestCase):
    def test_width_that_follows_the_ratio_rises_and_mixed_or_falling_width_does_not(self) -> None:
        self.assertEqual(lr.rising(RAMP + 0.5 * MIXED, RAMP, 20.0)["reading"], "rises")
        self.assertEqual(lr.rising(MIXED, RAMP, 20.0)["reading"], "does not rise")
        self.assertEqual(lr.rising(-RAMP, RAMP, 20.0)["reading"], "does not rise")
        self.assertEqual(lr.rising(np.zeros(300), RAMP, 20.0)["reading"], "does not rise")

    def test_errors_count_beams_and_not_spaxels(self) -> None:
        weak = RAMP + 1.5 * MIXED
        self.assertEqual(lr.rising(weak, RAMP, 300.0)["reading"], "rises")
        self.assertEqual(lr.rising(weak, RAMP, 9.0)["reading"], "does not rise")
        self.assertEqual(lr.rising(RAMP, RAMP, 7.9)["reading"], "too few beams")

    def test_the_split_needs_both_quantities(self) -> None:
        apart = np.arange(300) < 100
        wind = np.where(apart, 1.0, 0.0) + 0.5 * MIXED
        both = {"width_kms": wind, "log_nii_ha": wind}
        self.assertEqual(lr.split(both, apart, 0.05)["reading"], "wider and higher")
        self.assertEqual(lr.split({**both, "log_nii_ha": MIXED}, apart, 0.05)["reading"], "not both")
        self.assertEqual(lr.split({**both, "width_kms": -wind}, apart, 0.05)["reading"], "not both")
        self.assertEqual(lr.split(both, apart, 0.019)["reading"], "too few beams")
        self.assertEqual(lr.split(both, np.zeros(300, dtype=bool), 0.05)["reading"], "too few beams")

    def test_the_diagram_places_known_points(self) -> None:
        # An H II region, a Seyfert nucleus, and a point between the two curves.
        got = lr.diagram(np.array([-0.6, 0.6, -0.1]), np.array([-0.3, 1.0, -0.1]))
        self.assertEqual([got["star_forming"], got["beyond_starburst"], got["between"]], [1 / 3, 1 / 3, 1 / 3])


if __name__ == "__main__":
    unittest.main()
