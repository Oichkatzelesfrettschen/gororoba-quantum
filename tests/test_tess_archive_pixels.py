"""Finite-aperture and matched-track controls for the archive measurement."""

import runpy
import unittest
from pathlib import Path

import numpy as np

SCRIPT = Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model/survey-response/archive_pixels.py"
analysis = runpy.run_path(str(SCRIPT))
aperture, joint = analysis["aperture"], analysis["joint"]


class ArchivePixelsTest(unittest.TestCase):
    def test_signed_signal_clipped_sky_and_incomplete_aperture(self):
        data = np.full((60, 60), 600.0)
        data[12, 5] -= 13
        data[35, 35] += 8
        xy = np.array([[5, 12], [35, 35], [2, 30]])
        flux, sky = aperture(data, xy)
        self.assertLess(sky[0], sky[1])
        np.testing.assert_array_equal(flux[:2], [-13, 8])
        self.assertTrue(np.isnan(flux[2]))
        data[35, 36] = np.nan
        self.assertTrue(np.isnan(aperture(data, xy)[0][1]))

    def test_missing_track_reduces_common_support(self):
        a = np.zeros(101)
        b = np.zeros(101)
        a[0], b[0] = 1, 2
        a[1] = 2
        b[2] = 3
        b[3] = np.nan
        r = joint([a, b])
        self.assertEqual(r["controls_at_or_above"], 2)
        self.assertEqual(r["common_tracks"], 99)
        self.assertAlmostEqual(r["upper_rank"], 3 / 100)
        a[4] = np.nan
        self.assertIsNone(joint([a, b])["upper_rank"])
        with self.assertRaises(ValueError):
            joint([])
        b[0] = np.nan
        with self.assertRaises(ValueError):
            joint([a, b])

    def test_constant_frame_lacks_noise_calibration(self):
        self.assertIsNone(analysis["edge_comparison"](np.ones((1489, 30)), np.array([6.0, 1160.0])))

    def test_wrong_field_and_duplicate_frame(self):
        r = dict(filter="i", image="frame-i-005934-1-0177", survey="SDSS")
        h = dict(FILTER="i", FRAME=179, RUN=5934, CAMCOL=1, RERUN="301")
        analysis["check_sdss"](h, r)
        with self.assertRaises(ValueError):
            analysis["check_sdss"]({**h, "FRAME": 178}, r)
        with self.assertRaises(ValueError):
            analysis["inventory"]({"cadc": [r] * 28})
