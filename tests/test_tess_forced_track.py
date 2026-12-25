"""Forced flux on planted bodies in deterministic pseudo-noise, each function with an input it refuses."""

from __future__ import annotations

import math
import unittest

import numpy as np

from tess import forced_track as ft
from tess.gls_photometry import HUBER_C

BINS, SIDE, FLUX = 100, 96, 8.0
OFFSETS = ft.offset_places(48)


def noise(shape: tuple[int, ...]) -> np.ndarray:
    k = np.arange(math.prod(shape), dtype=np.float64)
    u = np.sin(k * 12.9898 + 78.233) * 43758.5453
    value: np.ndarray = ((u - np.floor(u)) - 0.5).reshape(shape) * math.sqrt(12.0)
    return value


def positions(instants: int, step: float) -> np.ndarray:
    """A track of `step` pixels a bin along a slanted line that wraps inside the middle of the frame."""
    t = np.arange(BINS)[:, None] + (np.arange(instants) + 0.5)[None] / instants - 0.5
    start = (t[:, instants // 2] * step) % 12
    along = start[:, None] + (t - t[:, instants // 2, None]) * step
    value: np.ndarray = np.stack([42.3 + 0.8 * along, 44.6 + 0.6 * along], -1)
    return value


def plant(cube: np.ndarray, step: float, flux: float) -> np.ndarray:
    """The cube with a Gaussian source of 0.8 px smeared over 101 instants of each bin."""
    out = cube.copy()
    for t, track in enumerate(positions(101, step)):
        (x0, y0), (x1, y1) = np.floor(track.min(0)).astype(int) - 5, np.ceil(track.max(0)).astype(int) + 6
        y, x = np.mgrid[y0:y1, x0:x1]
        r2 = (x[..., None] - track[:, 0]) ** 2 + (y[..., None] - track[:, 1]) ** 2
        out[t, y0:y1, x0:x1] += flux * np.exp(-r2 / 1.28).mean(-1) / (2 * np.pi * 0.64)
    return out


class Forced(unittest.TestCase):
    cube: np.ndarray
    var: np.ndarray
    f: np.ndarray
    w: np.ndarray

    @classmethod
    def setUpClass(cls) -> None:
        cls.cube = plant(noise((BINS, SIDE, SIDE)), 1.3, FLUX)
        cls.var = np.ones_like(cls.cube)
        cls.f, cls.w = ft.forced_flux(cls.cube, cls.var, positions(9, 1.3), OFFSETS)

    def test_planted_flux_within_its_error_and_offset_places_at_zero(self) -> None:
        flux = self.f.sum(-1) / self.w.sum(-1)
        error = 1 / np.sqrt(self.w.sum(-1))
        self.assertLess(abs(flux[0] - FLUX), 3 * error[0])
        self.assertGreater(FLUX, 10 * error[0])
        self.assertLess(abs(flux[1]), 3 * error[1])
        # 48 places, so the largest of them is held to 4 errors
        self.assertLess(np.abs(flux[1:] / error[1:]).max(), 4)

    def test_score_stands_above_the_offset_places(self) -> None:
        scale = ft.bin_scale(self.f[None], self.w[None])
        score, ceiling, bins = ft.track_scores(self.f, self.w, scale)
        mu, sd = ft.offset_null(score, bins)
        self.assertGreater((score[0] - mu) / sd, 10)
        self.assertLess(abs(mu), 1)
        self.assertTrue((np.abs(score) <= ceiling + 1e-12).all())
        median, mean = ft.flux_amplitudes(self.f, self.w, scale)
        self.assertLess(abs(mean[0] - FLUX), 3 / math.sqrt(self.w[0].sum()))
        self.assertLess(abs(median[0] - FLUX), 4 / math.sqrt(self.w[0].sum()))
        explicit = ft.track_scores(self.f, self.w, scale, HUBER_C)[0]
        np.testing.assert_array_equal(score, explicit)

    def test_smeared_source_is_not_biased(self) -> None:
        for step in (0.5, 4.0, 8.0):
            cube = plant(np.zeros((BINS, SIDE, SIDE)), step, FLUX)
            f, w = ft.forced_flux(cube, self.var, positions(9, step), OFFSETS[:1])
            self.assertLess(abs(f.sum() / w.sum() / FLUX - 1), 0.02, step)

    def test_stamp_outside_the_frame_and_unusable_pixels_carry_no_weight(self) -> None:
        var = self.var.copy()
        var[0] = 0.0
        var[1] = np.nan
        f, w = ft.forced_flux(self.cube, var, positions(9, 1.3), np.array([[0, 0], [SIDE, 0]]))
        self.assertEqual(float(np.abs(w[0, :2]).sum()), 0.0)
        self.assertEqual(float(np.abs(f[1]).sum() + w[1].sum()), 0.0)


class Paired(unittest.TestCase):
    def test_sees_a_change_of_three_percent_and_none_without_it(self) -> None:
        before = 10.0 + noise((400,))
        scatter = np.exp(0.05 * noise((800,))[400:])
        groups = np.arange(400) % 40
        changed = ft.paired_change(before, 1.03 * before * scatter, groups)
        same = ft.paired_change(before, before * scatter, groups)
        self.assertEqual((changed.bodies, changed.groups), (400, 40))
        self.assertLess(abs(changed.mean_log_ratio - math.log(1.03)), 3 * changed.standard_error)
        self.assertGreater(changed.mean_log_ratio, 5 * changed.standard_error)
        self.assertLess(abs(same.mean_log_ratio), 3 * same.standard_error)


class Refusals(unittest.TestCase):
    def test_each_function_refuses_an_input(self) -> None:
        one = np.ones((2, 3))
        cases = {
            "offset_places": lambda: ft.offset_places(4, inner=40.0, outer=14.0),
            "track_kernel": lambda: ft.track_kernel(np.full((2, 3, 2), np.nan)),
            "forced_flux": lambda: ft.forced_flux(one[None], one[None], np.zeros((2, 3, 2)), OFFSETS),
            "bin_scale": lambda: ft.bin_scale(np.ones((1, 3)), np.ones((1, 3))),
            "track_scores": lambda: ft.track_scores(one, one, np.ones(3), 0.0),
            "offset_null": lambda: ft.offset_null(np.ones(1), np.ones(1)),
            "flux_amplitudes": lambda: ft.flux_amplitudes(one, one, np.ones(4)),
            "paired_change": lambda: ft.paired_change(np.array([1.0, -1.0]), np.ones(2), np.arange(2)),
        }
        for name, call in cases.items():
            with self.subTest(name), self.assertRaises(ValueError):
                call()


if __name__ == "__main__":
    unittest.main()
