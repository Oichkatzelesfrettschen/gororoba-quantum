"""Header parsing and row-strip extraction of tess_ffi_strips on a synthetic calibrated image."""

import io
import sys
import unittest
from pathlib import Path

import numpy as np
from astropy.io import fits

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "docs" / "evidence" / "tess-tglc-star-model"))
import tess_ffi_strips as strips  # noqa: E402


def image_bytes(data, cards=300):
    primary = fits.PrimaryHDU()
    for i in range(cards):
        primary.header[f"PAD{i:05d}"] = i
    image = fits.ImageHDU(data.astype(np.float32))
    image.header["TSTART"] = 1.0
    image.header["TSTOP"] = 1.1
    image.header["DQUALITY"] = 0
    buffer = io.BytesIO()
    fits.HDUList([primary, image]).writeto(buffer)
    return buffer.getvalue()


class StripTest(unittest.TestCase):
    def test_header_offset_and_strip_match_the_image(self):
        data = np.arange(30 * 17, dtype=np.float32).reshape(30, 17) / 7.0
        raw = image_bytes(data)
        parsed = strips.parse_headers(raw)
        self.assertIsNotNone(parsed)
        header, offset = parsed
        self.assertEqual((header["NAXIS1"], header["NAXIS2"]), (17, 30))

        def fetch(url, start, end):
            return raw[start : end + 1]

        _, band = strips.strip_of("x", offset, 17, (5, 12), fetch=fetch)
        np.testing.assert_array_equal(band, data[4:12].astype(np.float64))

    def test_a_truncated_header_reads_as_incomplete(self):
        raw = image_bytes(np.zeros((4, 4)))
        _, offset = strips.parse_headers(raw)
        self.assertIsNone(strips.parse_headers(raw[: offset - 2880]))

    def test_a_primary_with_data_is_rejected(self):
        buffer = io.BytesIO()
        fits.HDUList([fits.PrimaryHDU(np.zeros((2, 2))), fits.ImageHDU(np.zeros((2, 2), np.float32))]).writeto(buffer)
        with self.assertRaises(ValueError):
            strips.parse_headers(buffer.getvalue())


if __name__ == "__main__":
    unittest.main()
