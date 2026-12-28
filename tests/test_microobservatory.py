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

    def test_clipped_sky(self):
        self.image[31, 38] = 4095
        with self.assertRaisesRegex(ValueError, "stamp"):
            mo.measure(self.image, self.xy, 4095)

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

    def test_reference_order(self):
        self.flux[10:20] *= [0.9 * 0.908, 0.908, 1.0]
        direct = mo.contrasts(self.t, self.flux, self.edges)
        reverse = mo.contrasts(self.t, self.flux[:, [0, 2, 1]], self.edges)
        self.assertTrue(direct["passes_contrast"])
        self.assertTrue(reverse["passes_contrast"])
        self.assertTrue(direct["directed_fractional_check"])
        self.assertFalse(reverse["directed_fractional_check"])
        self.assertAlmostEqual(direct["fractional_drop"][3], reverse["fractional_drop"][3])

    def test_invalid_series(self):
        for t in (self.t * 0, self.t[::-1], self.t + 1):
            with self.assertRaises(ValueError):
                mo.contrasts(t, self.flux, self.edges)
        for value in (0, -1, np.nan, np.inf):
            self.flux[0, 0] = value
            with self.assertRaises(ValueError):
                mo.contrasts(self.t, self.flux, self.edges)


def frame(band="Clear", *, peak=1500, minute=0, extra=False, **cards):
    image = np.full((500, 650), 300, dtype=np.int16)
    image[31, 31] = peak
    image[30, 65], image[68, 57] = 1700, 1200
    hdu = fits.PrimaryHDU(image)
    hdu.header.update(OBJECT="field", INSTRUME="Main", TELESCOP="test", FILTER=band, EXPTIME=60, IM_SCALE=5.21)
    hdu.header["DATE-OBS"] = "2017-12-19T18:33:43.317-0700" if minute == 0 else f"2017-12-20T00:{minute:02d}:00Z"
    hdu.header.update(cards)
    raw = BytesIO()
    fits.HDUList([hdu, fits.ImageHDU()] if extra else [hdu]).writeto(raw)
    return raw.getvalue()


class InputTests(unittest.TestCase):
    def test_clock_and_band(self):
        image, meta, mid = mo.read_image(frame())
        self.assertEqual(mid.isoformat(), "2017-12-20T01:34:13.317000+00:00")
        with self.assertRaises(ValueError):
            mo.utc("2017-12-19T18:33:43")
        with self.assertRaisesRegex(ValueError, "mixed"):
            mo.reduce_frame(("x", frame("Red")), reference=image, identity=meta, seeds=[], ceiling=4095)

    def test_truncated_and_duplicate_cards(self):
        raw = frame()
        with self.assertRaisesRegex(ValueError, "incomplete FITS"):
            mo.read_image(raw[:-1])
        card = fits.Card("EXPTIME", 120.0).image.encode("ascii")
        offset = raw.index(b"END " + b" " * 76)
        with self.assertRaisesRegex(ValueError, "duplicate FITS card"):
            mo.read_image(raw[:offset] + card + raw[offset:2800] + raw[2880:])

    def test_invalid_fits(self):
        for options in [
            dict(extra=True),
            dict(peak=-1),
            dict(peak=4096),
            dict(BSCALE=True),
            dict(BZERO=False),
            dict(BZERO=42),
            dict(BSCALE=2),
            dict(BLANK=-1),
            dict(EXPTIME=True),
            dict(IM_SCALE=0),
        ]:
            with self.subTest(options=options), self.assertRaises(ValueError):
                mo.read_image(frame(**options))
        for image in (
            np.ones(10, dtype=np.int16),
            np.ones((500, 650), dtype=np.float32),
            np.ones((500, 649), dtype=np.int16),
        ):
            raw = BytesIO()
            fits.PrimaryHDU(image).writeto(raw)
            with self.assertRaisesRegex(ValueError, "primary CCD"):
                mo.read_image(raw.getvalue())

    def test_replay(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "frames.zip"
            with ZipFile(path, "w") as archive:
                for i in range(1, 31):
                    archive.writestr(f"{i:02}.fits", frame(minute=i, peak=1488 if 11 <= i <= 20 else 1500))
            result = mo.analyze(
                path,
                hashlib.sha256(path.read_bytes()).hexdigest(),
                [[31, 31], [65, 30], [57, 68]],
                4095,
                ["2017-12-20T00:" + edge + "Z" for edge in ("10:45", "11:00", "21:00", "21:15")],
            )
            self.assertEqual(result["accepted"], 30)
            self.assertEqual(result["summary"]["window_counts"], [10, 10, 10])
            self.assertAlmostEqual(result["summary"]["fractional_drop"][3], 0.01)

    def test_digest_and_empty_archive(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "frames.zip"
            with ZipFile(path, "w"):
                pass
            for digest, message in [("wrong", "digest"), (hashlib.sha256(path.read_bytes()).hexdigest(), "distinct")]:
                with self.assertRaisesRegex(ValueError, message):
                    mo.analyze(path, digest, [], 4095, [0] * 4)
