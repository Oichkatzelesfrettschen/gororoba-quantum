"""Offline checks of the forced reads at the sector 19 candidates of Rice and Laughlin 2020."""

from __future__ import annotations

import math
import sys
import unittest
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np
from astropy.wcs import WCS

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model/rice-laughlin-2020"))

import rice_laughlin_forced as rl  # noqa: E402

from tess.blind_search import huber_kappa, matched_filter, score_images, shift_sum  # noqa: E402


def noise(shape: tuple[int, ...]) -> np.ndarray:
    """A fixed near-Gaussian field: Box-Muller on the fractional parts of two irrational sequences."""
    index = np.arange(1, math.prod(shape) + 1, dtype=np.float64)
    a = np.modf(np.sin(index * 12.9898) * 43758.5453)[0] % 1.0
    b = np.modf(np.sin(index * 78.233) * 23421.6312)[0] % 1.0
    return (np.sqrt(-2.0 * np.log(np.clip(a, 1e-12, 1.0))) * np.cos(2.0 * np.pi * b)).reshape(shape)


class Rules(unittest.TestCase):
    def test_level_counts_controls_at_or_above_the_score(self) -> None:
        self.assertEqual(rl.level(5.0, [1.0, 2.0, 3.0, 4.0]), (0, Fraction(1, 5)))
        self.assertEqual(rl.level(3.0, [1.0, 2.0, 3.0, 4.0]), (2, Fraction(3, 5)))
        for bad in ([], [1.0, float("nan")]):
            with self.assertRaises(ValueError):
                rl.level(5.0, bad)

    def test_verdict_rule(self) -> None:
        controls = [1.0, 2.0, 3.0, 4.0]
        self.assertEqual(rl.verdict(5.0, controls, 0.5), "confirms")
        self.assertEqual(rl.verdict(5.0, controls, 0.49), "cannot reach")
        self.assertEqual(rl.verdict(1.5, controls, 0.8), "contradicts")
        self.assertEqual(rl.verdict(1.5, controls, 0.79), "undecided")
        self.assertEqual(rl.verdict(2.5, controls, 1.0), "undecided")
        self.assertEqual(rl.verdict(4.0, controls, 1.0), "undecided")
        self.assertEqual(rl.verdict(5.0, controls, None), "cannot reach")

    def test_midrank_and_its_exact_law(self) -> None:
        self.assertEqual(rl.midrank(5.0, [1.0, 2.0, 3.0]), Fraction(7, 8))
        self.assertEqual(rl.midrank(2.0, [1.0, 2.0, 3.0]), Fraction(1, 2))
        # One candidate, three controls: the four ranks are equally likely, and the two extreme ones give p 1/2.
        self.assertEqual(rl.permutation_p([Fraction(7, 8)], [3]), (Fraction(7, 8), Fraction(1, 2)))
        # Two candidates at the top of one control each: only (top, top) and (bottom, bottom) reach that mean.
        self.assertEqual(rl.permutation_p([Fraction(3, 4)] * 2, [1, 1]), (Fraction(3, 4), Fraction(1, 2)))

    def test_flux_scale(self) -> None:
        self.assertAlmostEqual(rl.flux_e_s(21.27), 0.91)
        self.assertAlmostEqual(rl.flux_e_s(21.27 + 2.5), 0.091)

    def test_bracket_distances(self) -> None:
        low, high = rl.bracket_distances(106.7)
        self.assertTrue(low <= 106.7 < high)
        self.assertAlmostEqual(high / low, 1.1)
        self.assertAlmostEqual(rl.bracket_distances(201.7)[1], 30.0 * 1.1**20)

    def test_translates_keep_every_stacked_pixel_inside_the_edge(self) -> None:
        pixels = np.array([[30, 42], [31, 42]])
        shifts = np.stack([np.stack([np.arange(20), np.zeros(20, int)], 1)])
        found = rl.translate_offsets(pixels, shifts, np.array([19.0, 0.0]))
        self.assertEqual(sorted(found), [(0, dy) for dy in (-24, -16, -8, 8, 16, 24)])
        for dx, dy in found:
            stacked = pixels[:, None, :] + np.array([dx, dy]) + shifts[0][None]
            self.assertTrue((stacked >= 12).all() and (stacked <= 71).all())
        # A track that leaves no room along itself has no translate.
        self.assertEqual(rl.translate_offsets(np.array([[60, 42]]), shifts, np.array([19.0, 0.0])), [])

    def test_stack_at_is_shift_sum_at_the_pixels(self) -> None:
        cube = noise((6, 20, 24))
        shifts = np.array([[[t, -t] for t in range(6)], [[-3 * t, t] for t in range(6)]])
        pixels = np.array([[0, 0], [23, 19], [10, 7]])
        (found,) = rl.stack_at((cube,), shifts, pixels)
        for track, row in zip(shifts, found, strict=True):
            full = shift_sum(cube, track[:, 0], track[:, 1])
            np.testing.assert_allclose(row, full[pixels[:, 1], pixels[:, 0]])


class PlantedSource(unittest.TestCase):
    """A source moving on the reference track of a synthetic tile, read by the scoring path of run."""

    def scene(self, amplitude: float) -> dict[str, Any]:
        times = np.linspace(rl.FIRST_TIME, rl.EPOCH, 48)
        wcs = WCS(naxis=2)
        wcs.wcs.ctype = ["RA---TAN", "DEC--TAN"]
        wcs.wcs.crval = [90.0, 40.0]
        wcs.wcs.crpix = [42.5, 42.5]
        wcs.wcs.cdelt = [-21.0 / 3600.0, 21.0 / 3600.0]
        hours = np.arange(rl.VECTOR_SPAN[0], rl.VECTOR_SPAN[1], 1.0 / 24.0)
        east = np.array([-1.0, 0.0, 0.0])
        table = (hours, np.outer((hours - rl.EPOCH) * 0.0165, east))
        ra, dec = wcs.all_pix2world([[58.0, 42.0]], 0)[0]
        row = {"ra_deg": str(ra), "dec_deg": str(dec), "distance_au": "90", "shift_x": "0", "shift_y": "0"}
        geometry = rl.Geometry(wcs, times, table, row)
        still = geometry.positions(90.0, np.zeros((1, 3)), times, geometry.tess)[0]
        row["shift_x"], row["shift_y"] = (f"{v:.0f}" for v in still[-1] - still[0])
        yy, xx = np.indices((rl.TILE, rl.TILE))
        residual = noise((len(times), rl.TILE, rl.TILE))
        for t, (x, y) in enumerate(still):
            residual[t] += amplitude * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / 2.0)
        kernel = np.exp(-(np.arange(-5, 6)[:, None] ** 2 + np.arange(-5, 6)[None] ** 2) / 2.0)
        # The engine's own seed of the null's track sample.
        from blind_search_ccd import NULL_TRACK_SEED

        pool = geometry.shifts([90.0, 99.0])[0]
        images, nulls = [], []
        for cube in (residual, residual[::-1].copy()):
            f, w = matched_filter(cube, np.ones_like(cube), kernel)
            images.append((score_images(f, w), w, f))
            nulls.append(rl.null_maps(images[-1][0], w, pool, NULL_TRACK_SEED, huber_kappa()))
        return rl.read_row(row, (geometry, geometry), (images[0], images[1]), (nulls[0], nulls[1]), huber_kappa())[0]

    def test_the_source_stands_above_every_control(self) -> None:
        found = self.scene(1.0)
        controls = rl.controls_of(found)
        self.assertGreaterEqual(len(controls), 4)
        self.assertEqual(rl.level(found["score"], controls)[0], 0)
        self.assertGreater(found["score"], max(controls) + 3.0)
        self.assertLess(found["published_shift_misfit_px"], 1.5)

    def test_without_the_source_the_score_does_not_stand_out(self) -> None:
        found = self.scene(0.0)
        self.assertLess(found["score"], 6.0)


class RetainedTables(unittest.TestCase):
    def test_every_table_recomputes_from_the_score_files(self) -> None:
        out = rl.HERE / "tables"
        self.assertEqual(len(list((out / "scores").glob("*.json"))), 11)
        for name, text in rl.tables(out).items():
            self.assertEqual((out / name).read_text(), text, name)


class Reach(unittest.TestCase):
    def test_the_forward_control_at_the_same_translate_is_left_out(self) -> None:
        controls = [
            {"direction": "forward", "offset": [0, 8], "score": 9.0},
            {"direction": "reverse", "offset": [0, 8], "score": 2.0},
        ]
        result: dict[str, Any] = {"primary": {"controls": controls}, "injected": [{"offset": [0, 8], "score": 5.0}]}
        self.assertEqual(rl.reach_of(result)[0], 1.0)
        result["injected"][0]["score"] = 1.0
        self.assertEqual(rl.reach_of(result)[0], 0.0)


if __name__ == "__main__":
    unittest.main()
