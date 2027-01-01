"""Tests of the body-by-body reading of the ZTF stacks: patches and trials against the stack's, and classes."""

from __future__ import annotations

import importlib.util
import math
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any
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
WHOLE = 150  # arcsec from the middle to the edge of a whole map


def write_image(folder: Path) -> None:
    """A fixed field of incommensurate waves with a masked corner and a bright place, and a round PSF."""
    wcs = WCS(naxis=2)
    wcs.wcs.crpix, wcs.wcs.crval = [201.0, 201.0], [69.96, 39.66]
    wcs.wcs.cd = np.array([[-2.8e-4, 7e-6], [-7e-6, -2.8e-4]])
    wcs.wcs.ctype = ["RA---TAN", "DEC--TAN"]
    header = wcs.to_header()
    header["MAGZP"] = 26.0
    y, x = np.mgrid[:400, :400]
    data = (5.0 * np.sin(1.7 * x + 0.3 * y) * np.cos(2.3 * y - 0.9 * x)).astype(np.float32)
    data += 60.0 * np.exp(-((x - 215.0) ** 2 + (y - 190.0) ** 2) / 30.0).astype(np.float32)
    data[:60, :80] = -400.0
    _, (image, psf) = stack.names(ROW)
    fits.HDUList([fits.PrimaryHDU(), fits.ImageHDU(data, header)]).writeto(folder / image)
    v, u = np.mgrid[-12:13, -12:13]
    kernel = np.exp(-(u**2 + v**2) / (2 * 0.85**2)).astype(np.float32)
    fits.PrimaryHDU(kernel).writeto(folder / psf)


class Patches(unittest.TestCase):
    def test_a_patch_is_the_cut_of_the_whole_map(self) -> None:
        center = np.array([3.3, -7.9])
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            write_image(folder)
            image = sky.Image(folder, ROW, CORNER, center, WHOLE)
            for at in ((0, 0), (-91, 77), (-126, -126), (126, 126)):
                body = (center + np.array(at) + 0.4, 21.4)
                for bodies in ([], [body]):
                    found = image.patch(np.array(at), bodies)
                    whole = sky.driver.cutout_maps((folder, ROW, center, WHOLE, CORNER, bodies))
                    if found is None:
                        self.fail("the patch holds no image")
                    self.assertGreater(found[1].max(), 0)
                    y, x = (slice(WHOLE + a - sky.HALF, WHOLE + a + sky.HALF + 1) for a in at[::-1])
                    for a, b in zip(found, whole[:2], strict=True):
                        np.testing.assert_allclose(a, b[y, x], rtol=1e-4, atol=1e-5 * np.abs(b).max())

    def test_each_body_stands_alone_in_its_patch(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            write_image(folder)
            near = [(np.zeros(2), (np.zeros(2), 21.0)), (np.zeros(2), (np.array([3.0, 0.0]), 21.0))]
            task = folder, ROW, CORNER, np.zeros(2), WHOLE
            both, alone = sky.patches((*task, near)), sky.patches((*task, near[:1]))
            if both is None or alone is None:
                self.fail("the patch holds no image")
            np.testing.assert_array_equal(both[0], alone[0])
            self.assertGreater(np.abs(both[1] - both[0]).max(), 0)

    def test_a_missing_image_gives_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            self.assertIsNone(sky.patches((Path(name), ROW, CORNER, np.zeros(2), WHOLE, [])))


class Search(unittest.TestCase):
    @unittest.skipIf(importlib.util.find_spec("torch") is None, "needs torch")
    def test_each_trial_reads_what_the_search_of_the_stack_reads(self) -> None:
        times = np.array([52.3, 53.3, 58.1, 75.2, 99.9, 100.4, 104.0, 126.3, 149.6])
        rates, half, k = np.arange(-10, 11) * 0.09, 32 + 49 + 13, np.arange(len(times))[:, None, None]
        y, x = np.mgrid[-half : half + 1, -half : half + 1]
        top = (np.sin(1.7 * x + 0.3 * k) * np.cos(2.3 * y - k) * 9.0).astype(np.float32)
        weight = (1.0 + 0.5 * np.sin(0.05 * x + k) * np.cos(0.04 * y)).astype(np.float32)
        weight[:, :, : half + 20] = 0.0
        offsets = np.stack([np.outer(np.sin(0.02 * (times - 100.0) + c), [3.0, -2.0]) for c in range(4)])
        settings: dict[str, Any] = {
            "HALF": 32,
            "T0": 100.0,
            "GROUP_DAYS": 6.0,
            "GROUP_RATE": 0.32,
            "COARSE": 4,
            "WINDOW": 50.0,
        }
        with mock.patch.multiple(stack, **settings), mock.patch.object(stack, "rate_axis", lambda: rates):
            with mock.patch("torch.cuda.is_available", return_value=False):
                best, argument = stack.scan(top, weight, times, offsets, rates)
            held = np.argwhere(np.isfinite(best))[::7]
            code = argument[held[:, 0], held[:, 1]]
            orbit, north, east = code // len(rates) ** 2, code // len(rates) % len(rates), code % len(rates)
            spots = sky.Trials(times, half).spots(
                offsets[orbit], np.stack([rates[east], rates[north]], 1), held[:, ::-1] - 32
            )
            found = sky.summed(np.stack([top, weight]), spots, 0.0)
        self.assertGreater(len(held), 100)
        np.testing.assert_allclose(found, best[held[:, 0], held[:, 1]], rtol=1e-5, atol=1e-5)

    def test_a_trial_with_too_little_weight_has_no_score(self) -> None:
        maps = np.ones((2, 3, 9, 9))
        spots = np.zeros((1, 3, 2), int), np.zeros((1, 3, 2), int)
        self.assertAlmostEqual(float(sky.summed(maps, spots, 2.9)[0]), math.sqrt(3))
        self.assertEqual(float(sky.summed(maps, spots, 3.0)[0]), 0.0)


class Classes(unittest.TestCase):
    def named(self, top: list[float], there: list[float]) -> str:
        rows = [
            {"stack_S": "7", "night": str(k), "top": str(t), "weight": "1", "sky_top": str(s), "sky_weight": "1"}
            for k, (t, s) in enumerate(zip(top, there, strict=True))
        ]
        return sky.name_of(rows)[0]

    def test_each_class_of_the_record_has_its_case(self) -> None:
        flat, none = [3.0, 1.0, 3.0, 1.0, 2.0, 2.0, 3.0, 1.0, 2.5, 1.5], [0.0] * 10
        self.assertEqual(self.named([20.0] + [0.1] * 9, none), "one night")
        self.assertEqual(self.named(flat, [2.0] * 10), "fixed sky")
        self.assertEqual(self.named(flat, none), "steady")
        self.assertEqual(self.named([9.0, -5.0] * 5, none), "unexplained")


class FixedSkyTest(unittest.TestCase):
    def test_a_place_off_the_map_of_a_night_has_no_weight_there(self) -> None:
        maps = np.arange(2 * 3 * 5 * 5, dtype=float).reshape(2, 3, 5, 5) + 1.0
        found = sky.on_maps(maps, np.array([[1, 4], [5, 0], [-1, 2]]))
        np.testing.assert_array_equal(found, [[maps[0, 0, 4, 1], 0.0, 0.0], [maps[1, 0, 4, 1], 0.0, 0.0]])

    def test_a_cell_gives_up_the_flux_its_sky_shows_on_other_nights(self) -> None:
        row = {"top": "6", "weight": "1", "fixed_top": "0", "fixed_weight": "0"}
        self.assertAlmostEqual(sky.without_sky([row] * 4), 12.0)
        star = row | {"fixed_top": "18", "fixed_weight": "3"}
        self.assertAlmostEqual(sky.without_sky([star] * 4), 0.0)
        half = row | {"fixed_top": "9", "fixed_weight": "3"}
        self.assertAlmostEqual(sky.without_sky([half] * 4), 12.0 / math.sqrt(4 + 4 / 3))

    def test_the_other_nights_leave_out_those_where_the_track_is_still_there(self) -> None:
        maps = np.ones((2, 3, 5, 5))
        maps[:, 2, 2, 2] = 7.0
        track = np.array([[0.0, 0.0], [1.0, 0.0], [20.0, 0.0]])
        found = sky.other_nights(maps, track, np.zeros((3, 2)), 0, 2)
        np.testing.assert_array_equal(found, [7.0, 7.0])


if __name__ == "__main__":
    unittest.main()
