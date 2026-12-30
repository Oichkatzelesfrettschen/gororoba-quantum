"""Calibrated CCD regions, UTC conversion and independent transit controls."""

import os
import subprocess
import sys
import unittest
from datetime import UTC, datetime, timedelta

import numpy as np

from tess.ccd_response import calibrate, sky_trial
from tess.transit_profile import DAY, barycentric, ephemeris, fit, occulted, physical, profile


class Detector(unittest.TestCase):
    def test_dark_includes_bias_and_flats_have_independent_levels(self):
        k = ("Cecilia/Main", "Clear", 60, 270)
        keys = dict(science_key=k, dark_keys=[(k[0], "Opaque", *k[2:])] * 3, flat_keys=[k] * 3, ceiling=4095)
        offset = np.array([[110, 103, 125], [145, 120, 111]])
        response = np.array([[0.8, 1.1, 1.0], [1.2, 1.0, 0.9]])
        darks = np.stack([offset] * 3)
        flats = offset + np.array([1000, 1200, 2000])[:, None, None] * response
        source = np.array([[100, 100, 100], [200, 200, 200]])
        raw = offset + source * response
        self.assertFalse(np.allclose(raw - offset, source))
        np.testing.assert_allclose(calibrate(raw, darks, flats, **keys), source)
        with self.assertRaisesRegex(ValueError, "mismatched"):
            calibrate(raw, darks, flats, **(keys | dict(flat_keys=[(*k[:3], 271)] * 3)))
        for invalid in (np.full_like(flats, 4095), darks):
            with self.assertRaises(ValueError):
                calibrate(raw, darks, invalid, **keys)

    def test_held_out_sky(self):
        t = np.arange(60)
        xy = np.stack([np.column_stack((15 + t, np.full_like(t, row))) for row in (12, 33, 54)], axis=1)
        field = np.broadcast_to(300 + np.arange(90) % 7, (60, 70, 90)).copy()
        field[t[:, None], xy[:, :, 1], xy[:, :, 0]] += 1000
        held, flux, r = sky_trial((field, xy, 4095, t % 2 == 0))
        np.testing.assert_array_equal(held, t[1::2])
        np.testing.assert_allclose(flux, 1000)
        self.assertLess(r["corrected_sky_mad"], r["raw_sky_mad"])
        with self.assertRaisesRegex(ValueError, "insufficient"):
            sky_trial((field, xy, 4095, t < 3))


class Transit(unittest.TestCase):
    def test_profile_imports_only_numeric_stack(self):
        subprocess.run(
            [
                sys.executable,
                "-B",
                "-c",
                "import sys; from tess.transit_profile import profile; "
                "profile(0, .15, 6, .1, 2, 120, (.4, .2)); "
                "sys.exit(bool({'scipy', 'astropy'} & sys.modules.keys()))",
            ],
            env={**os.environ, "PYTHONPATH": os.pathsep.join(dict.fromkeys(sys.path))},
            check=True,
        )

    def test_quadrature_order_and_reuse(self):
        from tess.transit_profile import _quadrature

        _quadrature.cache_clear()
        z = np.linspace(0, 1.2, 101)
        args = (z, 0.15, (0.4, 0.2))
        expected = occulted(*args)
        occulted(*args, order=64)
        np.testing.assert_array_equal(expected, occulted(*args, order=np.int64(32)))
        self.assertEqual(_quadrature.cache_info().misses, 2)
        self.assertEqual(_quadrature.cache_info().hits, 1)
        nodes, weights = np.polynomial.legendre.leggauss(32)
        angles = nodes * np.pi / 2
        offsets, factors = _quadrature(32)
        np.testing.assert_array_equal(offsets, 1 + np.sin(angles))
        np.testing.assert_array_equal(factors, weights * np.cos(angles))
        for values in (offsets, factors):
            with self.assertRaises(ValueError):
                values[0] = 0
        for order in (0, -1, 1.5, True, np.bool_(True)):
            with self.assertRaises((TypeError, ValueError)):
                occulted(*args, order=order)

    def test_uniform_disk_and_contacts(self):
        k = 0.15
        z = np.array([0, 0.05, 0.15, 0.5, 1 - k, 1 + k, 1.2])
        np.testing.assert_allclose(occulted(z, k, (0, 0)), [k * k] * 5 + [0, 0], atol=1e-10)
        x = np.linspace(0, 1.2, 101)
        np.testing.assert_allclose(occulted(x, k, (0.4, 0.2)), occulted(x, k, (0.4, 0.2), 64), atol=2e-7)
        with self.assertRaises(ValueError):
            occulted(x, k, (0.9, 0.2))

    def test_partial_overlap_against_two_circular_segments(self):
        k = 0.15
        z = np.linspace(0.851, 1.149, 299)
        x = (1 + z * z - k * k) / (2 * z)
        y = (z - x) / k

        def segment(distance):
            return np.arccos(distance) - distance * np.sqrt(1 - distance * distance)

        expected = (segment(x) + k * k * segment(y)) / np.pi
        np.testing.assert_allclose(occulted(z, k, (0, 0)), expected, atol=1e-10, rtol=0)

    def test_geometry_and_dilution(self):
        t = np.array([-1.5, 0, 1.5, 24])
        args = (t, 0.15, 6, 0.1, 2, 120, (0.4, 0.2))
        loss = 1 - profile(*args)
        np.testing.assert_allclose(1 - profile(*args, dilution=0.1), 0.9 * loss)
        self.assertAlmostEqual(loss[0], loss[2])
        self.assertEqual(loss[-1], 0)

    def test_injected_timing_and_null(self):
        t = np.linspace(-3.5, 3.5, 180)
        y = profile(t - 0.125, 0.14, 6.2, 0.15, 2.15, 120, (0.4, 0.2), order=64) * (1 + 0.005 * t)

        def solve(flux):
            return fit(t, flux, np.ones_like(t), 2.15, 120, impact=0.15, scale=6, limb=(0.4, 0.2), free_scale=True)

        result = solve(y)
        self.assertAlmostEqual(result["offset_hours"], 0.125, places=5)
        self.assertAlmostEqual(result["radius_ratio"], 0.14, places=5)
        self.assertAlmostEqual(result["scale"], 6.2, places=4)
        with self.assertRaises(ValueError):
            solve(np.ones_like(t))
        with self.assertRaises(ValueError):
            solve(-y)

    def test_utc_offset_and_clock_shift(self):
        t = datetime(2017, 12, 20, 5, tzinfo=UTC)
        site = (31.0427614, 46.6878512, -110.88, 31.68, 0)
        bjd = barycentric([t, t + timedelta(seconds=30)], *site)
        self.assertAlmostEqual((bjd[1] - bjd[0]) * DAY, 30, delta=0.005)
        with self.assertRaises(ValueError):
            barycentric([t.replace(tzinfo=None)], *site)

    def test_clock_deletion_and_units(self):
        c = np.array([1, 2, 3, 5, 7])
        times = 40 + 2.1 * c + np.array([0, 0.01, 0, 0, 0])
        clock = ephemeris(c, times)
        self.assertAlmostEqual(clock["held_out_seconds"][1], 864)
        with self.assertRaises(ValueError):
            ephemeris([1, 1, 3, 4, 5], times)
        solar = physical(0.1, 215, 365.25, 1)
        self.assertAlmostEqual(solar["stellar_kg_m3"], 1408, delta=2)
        self.assertAlmostEqual(solar["jupiter_radii"], 0.973, delta=0.001)

    def test_weighted_clock_deletion(self):
        c = np.arange(7)
        t = 30 + 2.1 * c + np.array([1, 2, 3, 0, -2, 0, 1]) / DAY
        errors = np.arange(1, 8, dtype=float)
        self.assertEqual(ephemeris(c, t), ephemeris(c, t, np.ones(7)))
        result = ephemeris(c, t, errors)
        keep = c != 2
        slope, intercept = np.polyfit(c[keep], t[keep], 1, w=1 / errors[keep])
        self.assertAlmostEqual(result["held_out_seconds"][2], (t[2] - intercept - 2 * slope) * DAY, places=6)
        with self.assertRaises(ValueError):
            ephemeris(c, t, errors - 1)
