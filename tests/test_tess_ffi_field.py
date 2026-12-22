"""Binning of full-frame images and crops of the binned field (tess.ffi_field)."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS

from tess.ffi_field import SATURATION, bin_frames, square

COLUMNS = (5, 36)
ROWS = (1, 24)
SHAPE = (30, 40)


def _wcs() -> WCS:
    w = WCS(naxis=2)
    w.wcs.ctype = ["RA---TAN-SIP", "DEC--TAN-SIP"]
    w.wcs.crpix = [20.0, 12.0]
    w.wcs.crval = [83.8, 35.0]
    w.wcs.cd = [[-5.8e-3, 1.0e-4], [1.2e-4, 5.8e-3]]
    header = w.to_header(relax=True)
    header["A_ORDER"] = 2
    header["B_ORDER"] = 2
    header["A_2_0"] = 2.0e-5
    header["B_0_2"] = -1.5e-5
    header["A_1_1"] = 1.0e-5
    return WCS(header)


def _frames(folder: Path, images: list[np.ndarray], times: list[float], quality: list[int]) -> list[Path]:
    paths = []
    header = _wcs().to_header(relax=True)
    for k, (image, t, q) in enumerate(zip(images, times, quality, strict=True)):
        hdu = fits.ImageHDU(image.astype(np.float32), header=header.copy())
        hdu.header["TSTART"] = t - 0.01
        hdu.header["TSTOP"] = t + 0.01
        hdu.header["DQUALITY"] = q
        path = folder / f"frame{k:03}.fits"
        fits.HDUList([fits.PrimaryHDU(), hdu]).writeto(path)
        paths.append(path)
    return paths


class TestBinFrames(unittest.TestCase):
    def test_bins_average_accepted_frames_and_crops_keep_the_frame_wcs(self) -> None:
        times = [0.0, 0.05, 0.1, 0.40, 0.42, 0.44]
        quality = [0, 0, 2048, 0, 0, 0]
        images = [np.full(SHAPE, 100.0 + 10 * k) for k in range(6)]
        images[2][:] = 1.0e6
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            paths = _frames(folder, images, times, quality)
            record = bin_frames(paths[::-1], folder / "binned", columns=COLUMNS, rows=ROWS)
            self.assertEqual((record["bins"], record["accepted"]), (2, 5))
            field, wcs = square(folder / "binned", 9, 3, 12)
        np.testing.assert_allclose(field["time"], [0.025, 0.42])
        np.testing.assert_allclose(field["flux"][:, 0, 0], [105.0, 140.0])
        self.assertEqual(field["flux"].shape, (2, 12, 12))
        full = _wcs()
        pixels = np.array([[0.0, 0.0], [11.0, 5.5], [3.25, 11.0]])
        np.testing.assert_allclose(wcs.all_pix2world(pixels, 0), full.all_pix2world(pixels + [8.0, 2.0], 0), atol=1e-10)

    def test_saturation_outside_a_crop_bleeds_into_it(self) -> None:
        image = np.full(SHAPE, 100.0)
        # One-based raw row 4 lies 2 rows below a crop that starts at row 6; the bleed reaches 7 rows.
        image[3, 12] = SATURATION
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            paths = _frames(folder, [image, image], [0.0, 0.05], [0, 0])
            bin_frames(paths, folder / "binned", columns=COLUMNS, rows=ROWS)
            field, _ = square(folder / "binned", 10, 6, 10)
        rows = np.flatnonzero(field["mask"][0, :, 12 - 9])
        np.testing.assert_array_equal(rows, np.arange(0, 6))
        self.assertFalse(field["mask"][0, :, 0].any())

    def test_square_refuses_pixels_outside_the_science_area(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            paths = _frames(folder, [np.full(SHAPE, 50.0)], [0.0], [0])
            bin_frames(paths, folder / "binned", columns=COLUMNS, rows=ROWS)
            with self.assertRaises(ValueError):
                square(folder / "binned", 4, 1, 10)
            with self.assertRaises(ValueError):
                square(folder / "binned", 30, 1, 10)


if __name__ == "__main__":
    unittest.main()
