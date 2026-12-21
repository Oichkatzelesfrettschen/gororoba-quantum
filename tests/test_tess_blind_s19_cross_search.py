"""Seed-free tests of the cross-sector family search: trial construction, dilation, member choice and the p-value."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model"))

import blind_s19_cross_search as cs  # noqa: E402

BINS = 12
TIMES = np.arange(BINS, dtype=np.float64) * 0.125 + 1000.0
T0 = 0.5 * (TIMES[0] + TIMES[-1])


def line(x_mid: float, y_mid: float, vx: float, vy: float = 0.0) -> np.ndarray:
    """A straight track through (x_mid, y_mid) at T0, velocity (vx, vy) px per day, as (bins, 2)."""
    dt = TIMES - T0
    return np.stack([x_mid + vx * dt, y_mid + vy * dt], axis=1)


class BuildTrialsTest(unittest.TestCase):
    def test_distinct_sequences_and_member_lists(self):
        pixels = np.stack([line(50.0, 40.0, 2.0), line(50.2, 40.1, 2.0), line(50.0, 40.0, 6.0)])
        shifts, members_of, reference, usable = cs.build_trials(pixels, TIMES, TIMES, T0)
        self.assertTrue(usable.all())
        self.assertEqual(len(shifts), 2)
        self.assertEqual(members_of, [[0, 1], [2]])
        self.assertTrue(np.allclose(reference[0], [50.0, 40.0]))
        # Midpoint bins carry no shift; the track spans (bins - 1) * 0.125 d at 2 px/d.
        self.assertEqual(int(shifts[0][-1, 0] - shifts[0][0, 0]), round(2.0 * (TIMES[-1] - TIMES[0])))
        self.assertEqual(shifts[0].shape, (BINS, 2))

    def test_off_cutout_member_dropped(self):
        pixels = np.stack([line(50.0, 40.0, 2.0), line(50.0, 40.0, 2.0)])
        pixels[1, 3, :] = np.nan
        shifts, members_of, _, usable = cs.build_trials(pixels, TIMES, TIMES, T0)
        self.assertEqual(usable.tolist(), [True, False])
        self.assertEqual(members_of, [[0]])
        self.assertEqual(len(shifts), 1)

    def test_time_reversal_mirrors_the_shifts(self):
        pixels = np.stack([line(50.0, 40.0, 4.0, 1.0)])
        at = 2.0 * T0 - TIMES[::-1]
        forward, _, _, _ = cs.build_trials(pixels, TIMES, TIMES, T0)
        reverse, _, _, _ = cs.build_trials(pixels, TIMES, at, T0)
        # Uniform bins: the reversed labels equal the forward times, so the sequences agree.
        self.assertTrue(np.array_equal(forward[0], reverse[0]))


class SearchMaskTest(unittest.TestCase):
    def test_dilation_is_a_square_of_two_pixels(self):
        reference = np.array([[10.2, 12.0], [30.0, 12.4]])
        usable = np.array([True, True])
        mask, window = cs.search_mask(reference, usable, (40, 50))
        self.assertEqual(int(mask.sum()), 2 * 25)
        self.assertEqual(window, (10, 15, 8, 33))
        self.assertTrue(mask[12, 12] and mask[10, 8] and not mask[9, 8] and not mask[12, 13 + 4])

    def test_unusable_member_adds_nothing(self):
        reference = np.array([[10.0, 12.0], [np.nan, np.nan]])
        mask, _ = cs.search_mask(reference, np.array([True, False]), (40, 50))
        self.assertEqual(int(mask.sum()), 25)

    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            cs.search_mask(np.array([[500.0, 12.0]]), np.array([True]), (40, 50))


class PValueTest(unittest.TestCase):
    def test_rank_against_null(self):
        null = np.arange(1, 1001, dtype=np.float64)
        self.assertEqual(cs.rank_p_value(2000.0, null), 1 / 1001)
        self.assertEqual(cs.rank_p_value(500.5, null), (1 + 500) / 1001)
        self.assertEqual(cs.rank_p_value(-1.0, null), 1.0)

    def test_ties_count_against_the_score(self):
        self.assertEqual(cs.rank_p_value(3.0, np.array([3.0, 3.0, 1.0])), 3 / 4)

    def test_nan_null_dropped(self):
        self.assertEqual(cs.rank_p_value(5.0, np.array([np.nan, 1.0, 9.0])), 2 / 3)

    def test_peak_p_multiplies_by_members_and_caps(self):
        self.assertAlmostEqual(cs.peak_p73([0.01, 0.2, 0.5]), 0.03)
        self.assertEqual(cs.peak_p73([0.6, 0.7]), 1.0)
        self.assertEqual(cs.peak_p73([]), 1.0)


class MembersNearPeakTest(unittest.TestCase):
    def setUp(self):
        self.pixels = np.stack(
            [line(50.0, 40.0, 2.0), line(50.5, 40.3, 2.0), line(50.0, 44.0, 2.0), line(50.0, 40.0, 40.0)]
        )

    def test_neighbours_within_a_pixel(self):
        near, fallback = cs.members_near_peak(self.pixels, TIMES, T0, (50, 40), 0)
        self.assertEqual(near, [0, 1])
        self.assertFalse(fallback)

    def test_fallback_to_nearest(self):
        near, fallback = cs.members_near_peak(self.pixels, TIMES, T0, (50, 42), 0)
        self.assertEqual(len(near), 1)
        self.assertTrue(fallback)


class DrawTest(unittest.TestCase):
    def setUp(self):
        draw = ROOT / "docs/evidence/anu_qrng/draw-2026-12-20T224850Z.json"
        self.seed = int(json.loads(draw.read_text())["values"][0])

    def test_draws_are_deterministic_and_outside_the_exclusion(self):
        members = np.array([3, 5, 8])
        a = cs.random_track_draws(self.seed, members, 200)
        b = cs.random_track_draws(self.seed, members, 200)
        self.assertEqual(a, b)
        self.assertTrue(all(m in (3, 5, 8) for m, _, _ in a))
        self.assertTrue(all(max(abs(x), abs(y)) > cs.RANDOM_EXCLUDE_PX for _, x, y in a))
        self.assertTrue(all(max(abs(x), abs(y)) <= cs.RANDOM_OFFSET_PX for _, x, y in a))


class KernelAndInjectionTest(unittest.TestCase):
    def test_kernel_unit_sum_and_peak_centred(self):
        k = cs.gaussian_kernel()
        self.assertAlmostEqual(float(k.sum()), 1.0, places=12)
        self.assertEqual(np.unravel_index(int(np.argmax(k)), k.shape), (5, 5))

    def test_injected_flux_per_bin(self):
        cube = np.zeros((BINS, 40, 60))
        cube[2] = np.nan
        track = line(30.3, 20.6, 1.0)[None]
        out = cs.gaussian_inject(cube, track, 2.0)
        self.assertTrue(np.isnan(out[2]).all())
        self.assertAlmostEqual(float(out[0].sum()), 2.0, places=2)
        self.assertTrue((cube[0] == 0).all())

    def test_match_members(self):
        a = np.array([[33.0, 0.0, 0.0, 0.1], [34.65, 0.5, 0.0, 0.0]])
        b = a[::-1].copy()
        self.assertEqual(cs.match_members(a, b).tolist(), [1, 0])


if __name__ == "__main__":
    unittest.main()
