"""The rotation fit of side_spectra.py on built wedge spectra."""

import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "docs" / "evidence" / "signed-field-control"))
import side_spectra as side  # noqa: E402


def spectra(axis: float, k_kms: float, flux: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Eight noiseless wedges with unequal line fluxes, a rotation and an error of 1 in every channel."""
    speed = np.arange(-2600.0, 2600.0, 69.0)
    angles = np.arange(8) * 45.0
    out = []
    for k, angle in enumerate(angles):
        v = 40.0 + k_kms * np.cos(np.radians(angle - axis))
        line = np.zeros_like(speed)
        for wave, share in ((side.HALPHA, 1.0), (side.NII, 0.6), (side.NII_WEAK, 0.6 / 2.96)):
            r = wave / side.HALPHA
            line += share * np.exp(-0.5 * ((speed - (side.C_KMS * (r - 1.0) + r * v)) / (130.0 * r)) ** 2)
        out.append(flux * (1.0 + 0.8 * (k % 3)) * line + 0.3)
    return speed, np.stack(out), np.ones((8, len(speed)))


class RotationTest(unittest.TestCase):
    def test_the_axis_does_not_follow_the_brighter_wedges(self) -> None:
        for axis in (20.0, 145.0, 310.0):
            found = side.rotation(*spectra(axis, 120.0, 20.0))
            self.assertLessEqual(side.ka.turn_between(found["axis_deg"], axis), 5.0)
            self.assertAlmostEqual(found["k_kms"], 120.0, delta=10.0)
            self.assertGreater(found["rotation_gain"], side.DETECT)
            self.assertLess(found["interval_half_deg"], 15.0)

    def test_a_faint_line_gives_no_axis(self) -> None:
        found = side.rotation(*spectra(20.0, 120.0, 0.3))
        self.assertLess(found["rotation_gain"], side.DETECT)
        self.assertGreater(found["interval_half_deg"], 60.0)

    def test_the_verdicts(self) -> None:
        stars = {"pa_deg": 350.0, "spread_deg": 10.0, "short": [], "failed": []}
        gas = {"axis_deg": 90.0, "interval_half_deg": 10.0, "rotation_gain": 80.0, "k_kms": 100.0}
        self.assertEqual(side.decide({**gas, "k_kms": 400.0}, stars)["verdict"], "undecided")
        self.assertEqual(side.decide(gas, stars)["verdict"], "T")
        self.assertEqual(side.decide({**gas, "axis_deg": 355.0}, stars)["verdict"], "D")
        self.assertEqual(side.decide({**gas, "axis_deg": 20.0}, stars)["verdict"], "undecided")
        self.assertEqual(side.decide({**gas, "rotation_gain": 20.0}, stars)["verdict"], "undecided")
        self.assertEqual(side.decide(gas, {**stars, "failed": ["twist"]})["verdict"], "undecided")


if __name__ == "__main__":
    unittest.main()
