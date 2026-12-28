"""Known translations, clipping, window controls and detector degeneracy."""

import hashlib
import unittest
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import numpy as np
from astropy.io import fits

from tess import microobservatory as mo


class Registration(unittest.TestCase):
    def setUp(self):
        self.xy = np.array([[31, 31], [65, 30], [57, 68]])
        self.image = np.full((100, 100), 300.0)
        self.image[31, 31], self.image[30, 65], self.image[68, 57] = 1500, 1700, 1200

    def test_local_clipping_and_uniform_sky(self):
        self.image[0, 0] = 4095
        xy, flux = mo.measure(self.image, self.xy, 4095)
        np.testing.assert_allclose(xy, self.xy)
        np.testing.assert_allclose(flux, [1200, 1400, 900])
        for bad in (4095, np.nan):
            self.image[31, 31] = bad
            with self.assertRaisesRegex(ValueError, "core"):
                mo.measure(self.image, self.xy, 4095)

    def test_wings_and_sky_separation(self):
        self.image[31, 35] += 400
        core, _ = mo.aperture(self.image, self.xy)
        wide, _ = mo.aperture(self.image, self.xy, radius=4.5)
        np.testing.assert_equal(wide - core, [400, 0, 0])
        for invalid in (0, -1, 5, np.nan):
            with self.assertRaises(ValueError):
                mo.aperture(self.image, self.xy, radius=invalid)

    def test_bad_geometry(self):
        for seeds in (self.xy - 25, self.xy[[0, 1, 1]], self.xy + 10):
            with self.assertRaises(ValueError):
                mo.measure(self.image, seeds, 4095)

    def test_signed_shift_and_ambiguity(self):
        reference = mo.pattern(self.image)
        shift, _ = mo.translation(np.roll(reference, (9, -11), (0, 1)), reference)
        np.testing.assert_equal(shift, [-11, 9])
        with self.assertRaisesRegex(ValueError, "empty"):
            mo.translation(reference * 0, reference)
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            mo.translation(np.tile(reference, (1, 2)), reference)


class WindowTests(unittest.TestCase):
    def setUp(self):
        self.t = np.arange(30)
        self.flux = np.exp(0.02 * self.t[:, None]) * [2000, 3000, 4000]
        self.edges = [9.5, 10, 20, 20.1]
        self.t = self.t.astype(float)
        self.t[20:] += 1

    def test_target_and_comparison(self):
        self.flux[10:20, 0] *= 0.99
        result = mo.contrasts(self.t, self.flux, self.edges)
        np.testing.assert_allclose(result["fractional_drop"], [0.01, 0.01, 0, 0.01], atol=1e-12)
        self.assertTrue(result["passes_contrast"])
        self.flux[10:20, 1] *= 0.98
        result = mo.contrasts(self.t, self.flux, self.edges)
        self.assertAlmostEqual(result["fractional_drop"][2], 0.02)
        self.assertFalse(result["passes_contrast"])

    def test_field_response_alias(self):
        centers = np.tile([[80, 90], [140, 150], [160, 180]], (30, 1, 1))
        centered = mo.detector_support(self.t, centers, self.edges)
        self.assertEqual(centered["other_core_overlap"], 29)
        centers[10:20, :, 0] += 40
        moved = mo.detector_support(self.t, centers, self.edges)
        self.assertEqual(moved["other_core_overlap"], 0)
        self.flux[centers[:, 0, 0] == 120, 0] *= 0.99
        self.assertTrue(mo.contrasts(self.t, self.flux, self.edges)["passes_contrast"])

    def test_invalid_series(self):
        for t in (self.t * 0, self.t[::-1], self.t + 1):
            with self.assertRaises(ValueError):
                mo.contrasts(t, self.flux, self.edges)
        for value in (0, -1, np.nan, np.inf):
            self.flux[0, 0] = value
            with self.assertRaises(ValueError):
                mo.contrasts(self.t, self.flux, self.edges)


def frame(band="Clear"):
    image = np.full((500, 650), 300, dtype=np.int16)
    image[31, 31] = 1500
    hdu = fits.PrimaryHDU(image)
    hdu.header.update(OBJECT="field", INSTRUME="Main", TELESCOP="test", FILTER=band, EXPTIME=60, IM_SCALE=5.21)
    hdu.header["DATE-OBS"] = "2017-12-19T18:33:43.317-0700"
    raw = BytesIO()
    hdu.writeto(raw)
    return raw.getvalue()


class InputTests(unittest.TestCase):
    def test_clock_and_band(self):
        image, meta, mid = mo.read_image(frame())
        self.assertEqual(mid.isoformat(), "2017-12-20T01:34:13.317000+00:00")
        with self.assertRaises(ValueError):
            mo.utc("2017-12-19T18:33:43")
        with self.assertRaisesRegex(ValueError, "mixed"):
            mo.reduce_frame(("x", frame("Red")), reference=image, identity=meta, seeds=[], ceiling=4095)

    def test_digest_and_empty_archive(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "frames.zip"
            with ZipFile(path, "w"):
                pass
            for digest, message in [("wrong", "digest"), (hashlib.sha256(path.read_bytes()).hexdigest(), "distinct")]:
                with self.assertRaisesRegex(ValueError, message):
                    mo.analyze(path, digest, [], 4095, [0] * 4)
