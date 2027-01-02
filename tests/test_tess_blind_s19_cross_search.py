"""Seed-free tests of the cross-sector family search: trial construction, dilation, member choice and the p-value."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
import unittest.mock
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
        # The end bins sit at rint(+1.375 px) and rint(-1.375 px) about the midpoint position.
        self.assertEqual(int(shifts[0][-1, 0] - shifts[0][0, 0]), 2)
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


class Sector73MembersTest(unittest.TestCase):
    def test_a_shared_sector_73_member_counts_once(self) -> None:
        match = np.array([4, 4, -1, 2, 7])
        usable = np.zeros(8, dtype=bool)
        usable[[2, 4]] = True
        self.assertEqual(cs.sector73_members([0, 1, 2, 3, 4], match, usable), [4, 2])

    def test_a_nan_score_has_no_p_value(self) -> None:
        self.assertTrue(np.isnan(cs.rank_p_value(float("nan"), np.arange(10.0))))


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


def _old_interp(pixels: np.ndarray, times: np.ndarray, at: np.ndarray) -> np.ndarray:
    out = np.empty((pixels.shape[0], len(at), 2))
    for m in range(pixels.shape[0]):
        for axis in range(2):
            out[m, :, axis] = np.interp(at, times, np.asarray(pixels[m, :, axis], dtype=np.float64))
    return out


def _old_trials(pixels: np.ndarray, times: np.ndarray, at: np.ndarray, t0: float):
    usable = np.isfinite(pixels).all(axis=(1, 2))
    seen: dict[bytes, int] = {}
    shifts: list[np.ndarray] = []
    members_of: list[list[int]] = []
    for m in np.nonzero(usable)[0]:
        ref = _old_interp(pixels[m : m + 1], times, np.array([t0]))[0, 0]
        s = np.rint(_old_interp(pixels[m : m + 1], times, at)[0] - ref[None, :]).astype(np.int64)
        key = s.tobytes()
        if key not in seen:
            seen[key] = len(shifts)
            shifts.append(s)
            members_of.append([])
        members_of[seen[key]].append(int(m))
    return shifts, members_of


class ChunkedTrialsTest(unittest.TestCase):
    """The chunked, vectorized trial construction reproduces the per-member np.interp loop it replaced."""

    def family(self) -> np.ndarray:
        grid = np.linspace(-3.0, 3.0, 9)
        tracks = [line(60.0 + 0.37 * a, 30.0 - 0.21 * b, a, b) for a in grid for b in grid]
        pixels = np.stack(tracks).astype(np.float32)
        pixels[5, 3, 0] = np.nan
        return pixels

    def test_interpolation_equals_np_interp_bit_for_bit(self):
        pixels = self.family()[:40]
        pixels = pixels[np.isfinite(pixels).all(axis=(1, 2))]
        reversed_times = 2.0 * T0 - TIMES[::-1] + 0.01
        for at in (TIMES, reversed_times, np.array([TIMES[0] - 1.0, TIMES[0], T0, TIMES[-1], TIMES[-1] + 1.0])):
            np.testing.assert_array_equal(cs.interpolate_tracks(pixels, TIMES, at), _old_interp(pixels, TIMES, at))

    def test_trials_and_members_match_the_first_seen_loop(self):
        pixels = self.family()
        reversed_times = 2.0 * T0 - TIMES[::-1] + 0.01
        for at in (TIMES, reversed_times):
            with unittest.mock.patch.object(cs, "CHUNK_MEMBERS", 7):
                shifts, members_of, _, usable = cs.build_trials(pixels, TIMES, at, T0)
            old_shifts, old_members = _old_trials(pixels, TIMES, at, T0)
            self.assertFalse(usable[5])
            self.assertEqual(members_of, old_members)
            self.assertEqual(len(shifts), len(old_shifts))
            for new, old in zip(shifts, old_shifts, strict=True):
                np.testing.assert_array_equal(new, old)

    def test_a_family_without_a_usable_member_has_no_trial(self):
        pixels = np.full((20, len(TIMES), 2), np.nan, dtype=np.float32)
        with unittest.mock.patch.object(cs, "CHUNK_MEMBERS", 7):
            shifts, members_of, reference, usable = cs.build_trials(pixels, TIMES, TIMES, T0)
        self.assertEqual((shifts, members_of), ([], []))
        self.assertFalse(usable.any())
        self.assertTrue(np.isnan(reference).all())

    def test_a_chunk_without_a_usable_member_leaves_the_others(self):
        pixels = self.family()
        pixels[7:14] = np.nan
        with unittest.mock.patch.object(cs, "CHUNK_MEMBERS", 7):
            shifts, members_of, _, _ = cs.build_trials(pixels, TIMES, TIMES, T0)
        old_shifts, old_members = _old_trials(pixels, TIMES, TIMES, T0)
        self.assertEqual(members_of, old_members)
        np.testing.assert_array_equal(np.stack(shifts), np.stack(old_shifts))


class LoadDirTest(unittest.TestCase):
    """Empty bins of the cutout grid leave the cube, the times and the tracks, so the orbit split finds the gap."""

    def test_all_nan_bins_are_dropped_and_the_split_lands_on_the_gap(self):
        import tempfile

        times = np.arange(20, dtype=np.float64) * 0.125 + 1000.0
        cube = np.ones((20, 6, 7), dtype=np.float32)
        cube[8:11] = np.nan
        cube[3, 2, 2] = np.nan
        pixels = np.stack([np.stack([np.full(20, 3.0), np.arange(20, dtype=np.float64)], axis=1)] * 2).astype(
            np.float32
        )
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            np.save(d / "cube.npy", cube)
            np.save(d / "time.npy", times)
            (d / "origin.json").write_text(json.dumps({"sector": 59, "camera": 1, "ccd": 4, "column0": 0, "row0": 0}))
            np.savez(d / "family.npz", params=np.zeros((2, 4)), pixels=pixels)
            data = cs.load_dir(d)
        self.assertEqual(data["cube"].shape[0], 17)
        self.assertEqual(len(data["times"]), 17)
        self.assertEqual(data["pixels"].shape, (2, 17, 2))
        self.assertEqual(int(np.argmax(np.diff(data["times"]))) + 1, 8)
        np.testing.assert_array_equal(data["pixels"][0, 8:, 1], np.arange(11, 20, dtype=np.float32))


class BundlePlacesTest(unittest.TestCase):
    def test_the_score_of_a_place_is_the_largest_member_score_there(self) -> None:
        shape = (20, 30)
        first = np.full(shape, -np.inf)
        first[10, 15], first[12, 15] = 2.0, 5.0
        second = np.full(shape, -np.inf)
        second[11, 16] = 3.0
        best = cs.bundle_best([(first, [[15, 10]]), (second, [[16, 11], [16, 11]])], shape, reach=3)
        self.assertEqual(best.shape, (7, 7))
        self.assertEqual(best[3, 3], 3.0)
        self.assertEqual(best[5, 3], 5.0)
        self.assertTrue(np.isnan(best[3, 4]))

    def test_a_place_that_leaves_the_frame_has_no_score(self) -> None:
        best = cs.bundle_best([(np.zeros((6, 6)), [[1, 1]])], (6, 6), reach=3)
        self.assertTrue(np.isnan(best[3, 1]))
        self.assertEqual(best[3, 2], 0.0)
        self.assertTrue(np.isnan(cs.bundle_best([(np.zeros((6, 6)), [[-5, 2]])], (6, 6), reach=3)).all())

    def test_the_exclusion_grows_with_the_bundle(self) -> None:
        base = cs.RANDOM_EXCLUDE_PX + 2 * cs.FORCED_HALF + cs.BUNDLE_MARGIN_PX
        centers = np.array([[10, 20], [14, 21], [0, 0]])
        still = np.zeros((3, 2), dtype=np.int64)
        self.assertEqual(cs.bundle_exclusion([still], [[0, 1]], centers), base + 4)
        self.assertEqual(cs.bundle_exclusion([still, still], [[0], [1]], centers), base + 4)
        self.assertEqual(cs.bundle_exclusion([still], [[0]], centers), base)
        with self.assertRaises(ValueError):
            cs.bundle_exclusion([], [], centers)

    def test_the_exclusion_covers_trials_that_part_after_a_shared_midpoint(self) -> None:
        base = cs.RANDOM_EXCLUDE_PX + 2 * cs.FORCED_HALF + cs.BUNDLE_MARGIN_PX
        centers = np.array([[10, 10], [10, 10]])
        right = np.array([[-10, 0], [0, 0], [10, 0]])
        exclude = cs.bundle_exclusion([right, -right], [[0], [1]], centers)
        self.assertEqual(exclude, base + 20)
        # The second trial moved by 20 px reads the first trial's pixel of the last bin; that place is excluded.
        self.assertEqual(centers[1, 0] + (-right)[2, 0] + 20, centers[0, 0] + right[2, 0])

    def test_the_exclusion_follows_the_trials_of_the_pass_read(self) -> None:
        # A gap makes the reversed time grid differ from the forward one, so the two passes stack other pixels.
        times = np.array([0.0, 1.0, 2.0, 7.0, 8.0])
        t0 = 0.5 * (times[0] + times[-1])
        still = np.full((5, 2), 10.0)
        swerving = still.copy()
        swerving[2, 0] = 30.0
        pixels = np.stack([still, swerving]).astype(np.float32)
        spans = []
        for at in (times, 2.0 * t0 - times[::-1]):
            shifts, members_of, reference, usable = cs.build_trials(pixels, times, at, t0)
            centers = np.rint(np.where(usable[:, None], reference, 0.0)).astype(np.int64)
            spans.append(cs.bundle_exclusion(shifts, members_of, centers))
            held = [centers[m] + shift for shift, members in zip(shifts, members_of, strict=True) for m in members]
            spread = int(np.max(np.max(held, axis=0) - np.min(held, axis=0)))
            self.assertEqual(spans[-1], cs.RANDOM_EXCLUDE_PX + 2 * cs.FORCED_HALF + cs.BUNDLE_MARGIN_PX + spread)
        base = cs.RANDOM_EXCLUDE_PX + 2 * cs.FORCED_HALF + cs.BUNDLE_MARGIN_PX
        self.assertEqual(spans, [base + 20, base + 4])

    def test_the_margin_keeps_the_kernel_response_below_one_part_in_ten_thousand(self) -> None:
        from scipy.signal import correlate2d

        kernel = cs.gaussian_kernel()
        response = correlate2d(kernel, kernel, mode="full")
        center = response.shape[0] // 2
        response = response / response[center, center]
        # A null patch lies at least RANDOM_EXCLUDE_PX + BUNDLE_MARGIN_PX px from a pixel the bundle stacks.
        nearest = cs.RANDOM_EXCLUDE_PX + cs.BUNDLE_MARGIN_PX
        self.assertLess(response[center, center + nearest], 1e-4)
        self.assertGreater(response[center, center + cs.RANDOM_EXCLUDE_PX], 1e-2)

    def test_a_midpoint_outside_the_frame_scores_where_an_offset_brings_it_in(self) -> None:
        scores = np.zeros((6, 6))
        scores[2, 1] = 4.0
        best = cs.bundle_best([(scores, [[-2, 2]])], (6, 6), reach=3)
        self.assertEqual(best[3, 6], 4.0)
        self.assertEqual(best[3, 5], 0.0)
        self.assertTrue(np.isnan(best[3, 4]))

    def test_a_midpoint_at_the_border_has_no_forced_score(self) -> None:
        scores = cs.interior(np.zeros((6, 8)))
        self.assertTrue(np.isneginf(scores[0]).all() and np.isneginf(scores[:, 0]).all())
        self.assertTrue(np.isneginf(scores[-1]).all() and np.isneginf(scores[:, -1]).all())
        self.assertTrue((scores[1:-1, 1:-1] == 0.0).all())
        best = cs.bundle_best([(scores, [[0, 3]])], (6, 8), reach=2)
        self.assertTrue(np.isnan(best[2, 2]))
        self.assertEqual(best[2, 3], 0.0)

    def test_incomplete_uninjected_places_leave_the_read_unread(self) -> None:
        head = "member\tdx\tdy\tscore\tp\tplaces\tp_reverse\trecovered\n"
        rows = [f"{k}\t{dx}\t{dy}\t2.0\t0.500000\t1000\t0.400000\t0\n" for k, (dx, dy) in enumerate(cs.INJECT_PLACES)]
        self.assertEqual(len(rows), 16)
        self.assertEqual(cs.plain_controls(head + "".join(rows)), 0)
        hit = rows[3].replace("0.500000\t1000\t0.400000\t0", "0.004000\t1000\t0.400000\t1")
        self.assertEqual(cs.plain_controls(head + "".join(rows[:3] + [hit] + rows[4:])), 1)
        # Fewer places than the check prescribes, a place read twice, a rank that is not finite, a cut row.
        self.assertIsNone(cs.plain_controls(head + "".join(rows[:15])))
        self.assertIsNone(cs.plain_controls(head + "".join(rows[:15] + rows[:1])))
        self.assertIsNone(cs.plain_controls(head + "".join(rows[:15]) + rows[15].replace("0.500000", "nan")))
        self.assertIsNone(cs.plain_controls(head + "".join(rows[:15]) + rows[15].replace("0.400000", "nan")))
        self.assertIsNone(cs.plain_controls(head + "".join(rows[:15]) + "7\t0\t16\n"))
        self.assertIsNone(cs.plain_controls(head))
        self.assertEqual(cs.outcome(0.004, 0.5, None), "unread")
        self.assertEqual(cs.outcome(0.5, 0.5, None), "unread")
        self.assertEqual(cs.outcome(0.004, 0.5, 0), "survives")

    def test_every_pair_of_ranks_has_one_outcome(self) -> None:
        nan = float("nan")
        cases = {
            (0.5, 0.5, 0): "not seen",
            (0.5, 0.001, 0): "not seen",
            (0.01, 0.5, 2): "survives",
            (0.01, 0.01, 0): "structure",
            (0.001, 0.5, 3): "unread",
            (nan, 0.5, 0): "unread",
            (0.001, nan, 0): "unread",
            (0.5, nan, 0): "unread",
            (0.0101, 0.5, 0): "not seen",
        }
        for (p, p_rev, hits), word in cases.items():
            self.assertEqual(cs.outcome(p, p_rev, hits), word, (p, p_rev, hits))

    def test_a_place_ranks_among_the_places_outside_its_exclusion(self) -> None:
        best = np.zeros((9, 9))
        best[4, 4], best[4, 5], best[0, 0], best[8, 8] = 5.0, 9.0, 7.0, np.nan
        score, p, places = cs.place_p_value(best, (0, 0), 1)
        self.assertEqual((score, places), (5.0, 71))
        self.assertAlmostEqual(p, 2 / 72)
        score, p, places = cs.place_p_value(best, (-4, -4), 1)
        self.assertEqual((score, places), (7.0, 76))
        self.assertAlmostEqual(p, 2 / 77)

    def test_a_place_without_a_score_or_without_other_places_has_no_p_value(self) -> None:
        best = np.zeros((9, 9))
        best[4, 4] = np.nan
        self.assertTrue(np.isnan(cs.place_p_value(best, (0, 0), 1)[1]))
        score, p, places = cs.place_p_value(np.ones((3, 3)), (0, 0), 5)
        self.assertEqual((score, places), (1.0, 0))
        self.assertTrue(np.isnan(p))

    def test_own_place_injections_stay_at_the_family_place(self) -> None:
        self.assertEqual(cs.inject_places(3, own=True), ((0, 0), (0, 0), (0, 0)))
        self.assertEqual(cs.inject_places(3, own=False), cs.INJECT_PLACES[:3])
        self.assertEqual(cs.inject_places(16, own=False), cs.INJECT_PLACES)
        with self.assertRaisesRegex(SystemExit, "--own takes a flux above 0"):
            cs.inject1_cmd(Path("unread"), 0.0, 16, own=True)

    def test_bright_mask_takes_the_median_over_bins_and_grows(self) -> None:
        cube = np.ones((4, 6, 7))
        cube[:, 2, 3] = 50.0
        cube[0, 4, 5] = 900.0
        cube[2] = np.nan
        cube[:, 0, 0] = np.nan
        self.assertEqual(np.argwhere(cs.bright_mask(cube, 10.0, 0)).tolist(), [[2, 3]])
        grown = cs.bright_mask(cube, 10.0, 1)
        self.assertEqual(int(grown.sum()), 9)
        self.assertTrue(grown[1:4, 2:5].all())
        self.assertFalse(cs.bright_mask(cube, 100.0, 2).any())

    def test_bright_mask_is_strict_at_the_threshold_and_grows_into_the_frame_alone(self) -> None:
        cube = np.ones((2, 4, 4))
        cube[:, 0, 0] = 10.0
        self.assertFalse(cs.bright_mask(cube, 10.0, 1).any())
        self.assertEqual(np.argwhere(cs.bright_mask(cube, 9.0, 1)).tolist(), [[0, 0], [0, 1], [1, 0], [1, 1]])
        cube[:, 3, 3] = np.inf
        self.assertTrue(cs.bright_mask(cube, 9.0, 0)[3, 3])
        for threshold, grow in ((0.0, 1), (5.0, -1)):
            with self.assertRaisesRegex(SystemExit, "threshold above 0"):
                cs.mask_cmd(Path("unread"), Path("unwritten"), threshold, grow)

    def test_assignment_reserves_the_only_clear_place_of_a_later_track(self) -> None:
        tracks = np.stack([line(24, 24, 0), line(24, 75, 0)])
        mask = np.ones((100, 50), dtype=bool)
        for x, y in [(40, 24), (8, 24), (40, 75)]:
            mask[y - 1 : y + 2, x - 1 : x + 2] = False
        picks = np.arange(2)
        self.assertEqual(cs.clear_places(tracks, mask, picks)[1][-1], 0)
        self.assertEqual(cs.assigned_places(tracks, mask, picks), [(-16, 0, 0, 1), (16, 0, 12, 1)])
        mask[24, 8] = True
        rows = cs.assigned_places(tracks, mask, picks)
        self.assertEqual(sum(row[-1] for row in rows), 1)
        self.assertEqual(len({row[:2] for row in rows}), 2)
        mask[24, 40] = True
        rows = cs.assigned_places(tracks, mask, picks)
        self.assertEqual(rows[1][:2], (16, 0))
        self.assertNotEqual(rows[0][:2], rows[1][:2])
        mask[:] = True
        self.assertEqual(cs.assigned_places(tracks, mask, picks), [(16, 0, 12, 0), (-16, 0, 12, 0)])
        with self.assertRaises(ValueError):
            cs.assigned_places(tracks, mask, np.zeros(2, dtype=int))

    def test_assignment_respects_rounded_patches_and_edges(self) -> None:
        tracks = np.stack([line(16.5, 15.5, 0), line(17, 16, 0)])
        mask = np.zeros((33, 34), dtype=bool)
        mask[14, 3] = True
        picks = np.arange(2)
        rows = cs.assigned_places(tracks, mask, picks)
        for i, (dx, dy, lost, ok) in enumerate(rows):
            self.assertEqual(lost, cs.masked_bins(tracks[i], mask, cs.INJECT_PLACES[i]))
            self.assertEqual(ok, 1)
            self.assertEqual(cs.masked_bins(tracks[i], mask, (dx, dy)), 0)
        self.assertEqual(rows[0][:2], (16, 0))
        self.assertEqual(rows[1][:2], (-16, 0))

    def test_masked_bins_counts_the_patch_and_the_frame(self) -> None:
        mask = np.zeros((9, 12), dtype=bool)
        mask[4, 6] = True
        track = np.array([[2.0, 4.0], [4.0, 4.0], [5.2, 4.0], [9.0, 4.0]])
        self.assertEqual(cs.masked_bins(track, mask, (0, 0)), 1)
        self.assertEqual(cs.masked_bins(track, mask, (0, 2)), 0)
        self.assertEqual(cs.masked_bins(track, mask, (1, 1)), 2)
        self.assertEqual(cs.masked_bins(track, mask, (2, 0)), 3)
        self.assertEqual(cs.masked_bins(track, mask, (0, -4)), 4)
        self.assertEqual(len(cs.ring_places()), 128)
        self.assertTrue(set(cs.INJECT_PLACES) <= set(cs.ring_places()))

    def test_clear_places_moves_a_pick_to_the_nearest_free_place_of_the_ring(self) -> None:
        mask = np.zeros((80, 130), dtype=bool)
        tracks = np.zeros((2, 3, 2))
        tracks[:, :, 0] = 60.0
        tracks[:, :, 1] = 40.0
        picks = np.array([0, 1])
        self.assertEqual(cs.clear_places(tracks, mask, picks), [(16, 0, 0, 1), (-16, 0, 0, 1)])
        mask[40, 76] = True
        self.assertEqual(cs.clear_places(tracks, mask, picks)[0], (16, -2, 3, 1))
        mask[:] = True
        self.assertEqual(cs.clear_places(tracks, mask, picks), [(16, 0, 3, 0), (-16, 0, 3, 0)])

    def test_injection_checks_table_against_the_current_tracks_and_mask(self) -> None:
        data = {"cube": np.ones((2, 60, 60)), "pixels": np.full((2, 2, 2), 30.0)}
        data["cube"][:, 30, 46] = np.nan
        with tempfile.TemporaryDirectory() as tmp, unittest.mock.patch.object(cs, "load_dir", return_value=data):
            path = Path(tmp) / "assigned.tsv"
            for member in (-1, 0, 2):
                path.write_text(f"member\tdx\tdy\tclear\n{member}\t16\t0\t1\n")
                with self.assertRaisesRegex(SystemExit, "member|masked"):
                    cs.inject1_cmd(Path(tmp), 0.26, 1, table=path)

    def test_table_requires_a_clear_flag_unique_members_and_ring_sites(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            table = Path(tmp) / "places.tsv"
            for text in (
                "member\tdx\tdy\n0\t16\t0\n",
                "0\t16\t0\t1\n1\t16\t1\t1\n",
                "member\tdx\tdy\tclear\n1\t0\t0\t1\n",
                "member\tdx\tdy\tclear\n1\t16\t0\t1\n1\t16\t1\t1\n",
            ):
                table.write_text(text)
                with self.assertRaises(SystemExit):
                    cs.read_places(table)

    def test_read_places_returns_the_members_and_places_of_a_clear_table(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            table = Path(tmp) / "clear-places.tsv"
            table.write_text(
                "member\tdx\tdy\tregistered_dx\tregistered_dy\tmasked_bins_registered\tclear\n7\t16\t-2\t16\t0\t3\t1\n"
            )
            members, places = cs.read_places(table)
            self.assertEqual((members.tolist(), places), ([7], ((16, -2),)))
            table.write_text("member\tdx\tdy\n")
            with self.assertRaisesRegex(SystemExit, "holds no place"):
                cs.read_places(table)
            table.write_text("member\tdx\tdy\tclear\n3\t16\t0\t1\n9\t16\t0\t1\n")
            with self.assertRaisesRegex(SystemExit, "names a place twice"):
                cs.read_places(table)
            table.write_text("member\tdx\tdy\tclear\n3\t16\t0\t1\n9\t16\t8\t0\n")
            with self.assertRaisesRegex(SystemExit, "not clear"):
                cs.read_places(table)
        with self.assertRaisesRegex(SystemExit, "not both"):
            cs.inject1_cmd(Path("unread"), 0.3, 16, own=True, table=Path("unread"))

    def test_mask_writes_a_copy_once_and_refuses_a_whole_mask(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "in"
            source.mkdir()
            cube = np.ones((3, 5, 5), dtype=np.float32)
            cube[:, 2, 2] = 40.0
            np.save(source / "cube.npy", cube)
            np.save(source / "time.npy", np.arange(3.0))
            (source / "origin.json").write_text("{}")
            np.savez(source / "family.npz", params=np.zeros((1, 6)), pixels=np.zeros((1, 3, 2)))
            cs.mask_cmd(source, Path(tmp) / "out", 10.0, 1)
            masked = np.load(Path(tmp) / "out" / "cube.npy")
            self.assertEqual(masked.dtype, np.float32)
            self.assertEqual(int(np.isnan(masked[0]).sum()), 9)
            self.assertTrue((masked[:, 0, 0] == 1.0).all())
            record = json.loads((Path(tmp) / "out" / "mask.json").read_text())
            self.assertEqual(
                (record["masked_pixels"], record["pixels"], record["masked_rows"]), (9, 25, [0, 3, 3, 3, 0])
            )
            with self.assertRaisesRegex(SystemExit, "written once"):
                cs.mask_cmd(source, Path(tmp) / "out", 10.0, 1)
            with self.assertRaisesRegex(SystemExit, "covers every pixel"):
                cs.mask_cmd(source, Path(tmp) / "all", 0.5, 0)
            self.assertFalse((Path(tmp) / "all").exists())

    def test_member_places_reads_the_midpoint_moved_by_each_offset(self) -> None:
        scores = np.arange(30.0).reshape(5, 6)
        scores[0, 0] = -np.inf
        grid = cs.member_places(scores, np.array([1, 2]), reach=2)
        self.assertEqual(grid.shape, (5, 5))
        self.assertEqual(grid[2, 2], scores[2, 1])
        self.assertEqual(grid[2 + 1, 2 + 2], scores[3, 3])
        self.assertEqual(grid[2 - 2, 2 + 0], scores[0, 1])
        self.assertTrue(np.isnan(grid[2 - 2, 2 - 1]))
        self.assertTrue(np.isnan(grid[2, 2 - 2]))
        self.assertTrue(np.isnan(cs.member_places(scores, np.array([40, 40]), reach=2)).all())

    def test_low_rank_counts_the_far_places_at_or_below_the_middle(self) -> None:
        grid = np.full((9, 9), np.nan)
        grid[4, 4] = 1.0
        grid[0, 0], grid[0, 8], grid[8, 0], grid[8, 8] = 0.5, 1.0, 2.0, 3.0
        grid[4, 5] = -9.0
        score, p_low, places = cs.low_rank(grid, 2)
        self.assertEqual((score, places), (1.0, 4))
        self.assertAlmostEqual(p_low, 3 / 5)
        self.assertTrue(np.isnan(cs.low_rank(np.full((9, 9), np.nan), 2)[1]))
        self.assertEqual(cs.low_counts([0.5, 0.01, 0.002, float("nan")]), (2, 3))
        self.assertEqual(cs.low_counts([float("nan")] * 16), (0, 0))
        with self.assertRaisesRegex(SystemExit, "flux of 0 or more"):
            cs.subtract_cmd(Path("unread"), -0.1, 16)

    def test_the_injected_places_are_distinct_and_inside_the_offset_square(self) -> None:
        self.assertEqual(len(set(cs.INJECT_PLACES)), 16)
        for dx, dy in cs.INJECT_PLACES:
            self.assertEqual(max(abs(dx), abs(dy)), 16)
            self.assertLessEqual(max(abs(dx), abs(dy)), cs.RANDOM_OFFSET_PX)
