"""Tests of the body-by-body reading of the ZTF stacks: its patches against the stack's own maps, and its trials."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model"))

import ztf_second_stage_sky as sky  # noqa: E402

stack = sky.stack
ROW = {"filefracday": "20191202281319", "field": "702", "ccdid": "7", "qid": "2", "filtercode": "zg"}
ROW["imgtypecode"] = "o"
CENTER = stack.unit(69.96, 39.66)
CORNER = (CENTER, *stack.basis(CENTER))


def write_image(folder: Path) -> None:
    """A fixed field of incommensurate waves with a masked corner, and a round PSF."""
    wcs = WCS(naxis=2)
    wcs.wcs.crpix, wcs.wcs.crval = [201.0, 201.0], [69.96, 39.66]
    wcs.wcs.cd = np.array([[-2.8e-4, 7e-6], [-7e-6, -2.8e-4]])
    wcs.wcs.ctype = ["RA---TAN", "DEC--TAN"]
    header = wcs.to_header()
    header["MAGZP"] = 26.0
    y, x = np.mgrid[:400, :400]
    data = (5.0 * np.sin(1.7 * x + 0.3 * y) * np.cos(2.3 * y - 0.9 * x)).astype(np.float32)
    data[:60, :80] = -400.0
    _, (image, psf) = stack.names(ROW)
    fits.HDUList([fits.PrimaryHDU(), fits.ImageHDU(data, header)]).writeto(folder / image)
    v, u = np.mgrid[-12:13, -12:13]
    kernel = np.exp(-(u**2 + v**2) / (2 * 0.85**2)).astype(np.float32)
    fits.PrimaryHDU(kernel).writeto(folder / psf)


class Patches(unittest.TestCase):
    def test_a_patch_has_the_bits_of_the_stack_with_and_without_a_body(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            write_image(folder)
            image = sky.Image(folder, ROW, CORNER)
            for at in ((0.0, 0.0), (-91.3, 77.8)):
                for bodies in ([], [(np.array(at) + 0.4, 21.4)]):
                    found = image.patch(np.array(at), bodies)
                    task = (folder, ROW, np.array(at), sky.HALF, CORNER, bodies)
                    whole = sky.driver.cutout_maps(task)
                    if found is None:
                        self.fail("the patch holds no image")
                    self.assertGreater(found[1].max(), 0)
                    for a, b in zip(found, whole[:2], strict=True):
                        np.testing.assert_array_equal(a, b)

    def test_each_body_stands_alone_in_its_patch(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            write_image(folder)
            near = [(np.zeros(2), 21.0), (np.array([3.0, 0.0]), 21.0)]
            both = sky.patches((folder, ROW, CORNER, near))
            alone = sky.patches((folder, ROW, CORNER, near[:1]))
            if both is None or alone is None:
                self.fail("the patch holds no image")
            np.testing.assert_array_equal(both[0], alone[0])

    def test_a_missing_image_gives_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            self.assertIsNone(sky.patches((Path(name), ROW, CORNER, [(np.zeros(2), None)])))


class Trials(unittest.TestCase):
    def place(self) -> sky.Place:
        """Two orbits, of which one bends away from the body's own."""
        out = sky.Place.__new__(sky.Place)
        out.times = stack.T0 + np.linspace(-48.0, 48.0, 13)
        dt = out.times - stack.T0
        bend = np.outer(0.02 * dt**2, [1.0, 0.0])
        drift = np.outer(dt, [0.6, -0.4])
        out.geo = mock.Mock()
        out.geo.ground = lambda state, times: np.zeros((len(times), 2))
        out.reference = np.zeros((13, 2))
        out.offsets = np.stack([drift, bend])
        return out

    def test_the_trials_follow_the_body_and_leave_out_the_orbit_that_bends(self) -> None:
        found = self.place().trials(None, np.array([72.3, -71.6]), np.array([0.3, 0.1]))
        self.assertGreater(len(found), 0)
        self.assertLessEqual(np.abs(found).max(), sky.STRAY)
        # the rates tried reach the one that cancels the drift to half a step
        self.assertLess(np.abs(found - found[:, :1]).max((1, 2)).min(), 2 * 48 * stack.RATE_STEP / 2 + 1e-9)

    def test_the_largest_score_is_that_of_the_trial_on_the_body(self) -> None:
        maps = np.zeros((2, 13, 2 * sky.HALF + 1, 2 * sky.HALF + 1), np.float32)
        maps[1] = 4.0
        maps[0, :, sky.HALF + 2, sky.HALF - 1] = 8.0
        tracks = np.stack([np.zeros((13, 2)), np.tile([-1.0, 2.0], (13, 1))])
        self.assertAlmostEqual(sky.best_along(maps, tracks), 13 * 8 / np.sqrt(13 * 4), places=5)
        self.assertEqual(sky.best_along(maps, tracks[:0]), 0.0)


if __name__ == "__main__":
    unittest.main()
