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

    def test_gas_on_one_side_is_marked(self) -> None:
        speed, found, errors = spectra(90.0, 120.0, 20.0)
        self.assertTrue(side.rotation(speed, found, errors)["both_sides"])
        found[[0, 4, 5, 6, 7]] = 0.3
        self.assertFalse(side.rotation(speed, found, errors)["both_sides"])

    def test_the_starlight_is_taken_off_under_the_lines(self) -> None:
        # The DAP flags the line channels of STELLAR_MASK; the summed spectrum of pure starlight is zero there too.
        from tempfile import TemporaryDirectory

        from astropy.io import fits

        wave = side.HALPHA * 1.05 * (1.0 + np.arange(-2600.0, 2600.0, 69.0) / side.C_KMS)
        shape = (len(wave), 12, 12)
        mask = np.zeros(shape, np.int16)
        mask[15:60] = 32
        data = {"FLUX": np.full(shape, 7.0), "IVAR": np.ones(shape), "STELLAR": np.full(shape, 7.0)}
        hdus = [fits.ImageHDU(v, name=k) for k, v in data.items()]
        north, east = np.indices((12, 12)) - 5.5
        with TemporaryDirectory() as name:
            path = Path(name) / "cube.fits"
            extra = [fits.ImageHDU(wave, name="WAVE"), fits.ImageHDU(mask, name="STELLAR_MASK")]
            fits.HDUList([fits.PrimaryHDU(), *hdus, *extra]).writeto(path)
            _, found, _ = side.wedge_spectra(path, east, north, 0.05)
        self.assertEqual(float(np.abs(found).max()), 0.0)

    def test_the_error_of_a_wedge_follows_the_noise_of_each_channel(self) -> None:
        from tempfile import TemporaryDirectory

        from astropy.io import fits

        wave = side.HALPHA * 1.05 * (1.0 + np.arange(-2600.0, 2600.0, 69.0) / side.C_KMS)
        shape = (len(wave), 12, 12)
        ivar = np.ones(shape)
        ivar[30] = 0.01
        flux = np.sin(np.arange(np.prod(shape), dtype=float) ** 2).reshape(shape)
        north, east = np.indices((12, 12)) - 5.5
        with TemporaryDirectory() as name:
            path = Path(name) / "cube.fits"
            data = {"FLUX": flux, "IVAR": ivar, "STELLAR": np.zeros(shape), "WAVE": wave}
            hdus = [fits.ImageHDU(v, name=k) for k, v in data.items()]
            fits.HDUList([fits.PrimaryHDU(), *hdus]).writeto(path)
            _, _, errors = side.wedge_spectra(path, east, north, 0.05)
        np.testing.assert_allclose(errors[:, 30] / errors[:, 29], 10.0)

    def test_the_verdicts(self) -> None:
        stars = {"pa_deg": 350.0, "spread_deg": 10.0, "short": [], "failed": []}
        gas = {"axis_deg": 90.0, "interval_half_deg": 10.0, "rotation_gain": 80.0, "k_kms": 100.0}
        gas |= {"chi2": 600.0, "channels": 600, "both_sides": True}
        self.assertEqual(side.decide({**gas, "chi2": 14000.0}, stars)["verdict"], "undecided")
        self.assertEqual(side.decide({**gas, "both_sides": False}, stars)["verdict"], "undecided")
        self.assertEqual(side.decide({**gas, "k_kms": 400.0}, stars)["verdict"], "undecided")
        self.assertEqual(side.decide(gas, stars)["verdict"], "T")
        self.assertEqual(side.decide({**gas, "axis_deg": 355.0}, stars)["verdict"], "D")
        self.assertEqual(side.decide({**gas, "axis_deg": 20.0}, stars)["verdict"], "undecided")
        self.assertEqual(side.decide({**gas, "rotation_gain": 20.0}, stars)["verdict"], "undecided")
        self.assertEqual(side.decide(gas, {**stars, "failed": ["twist"]})["verdict"], "undecided")


if __name__ == "__main__":
    unittest.main()
