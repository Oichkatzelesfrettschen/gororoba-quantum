"""Synthetic-data tests of the in-grid forced scorer: body selection, nearest trial, p-values and a planted source."""

from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

import numpy as np
from astropy.io import fits

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model"))

import in_grid_forced_scores as fs  # noqa: E402

from tess.blind_search import huber_kappa, matched_filter, score_images, shift_sum  # noqa: E402
from tess.ffi_field import frame_wcs  # noqa: E402

BINS = 12
SIDE = 48
# Index 518 of draw-2026-12-21T200802Z.json, the seed of the pool reproducibility test.
POOL_TEST_SEED = 3609


def hash_noise(count: int, offset: float = 0.0) -> np.ndarray:
    """Deterministic pseudo-noise of zero mean and unit variance, with no generator seed."""
    k = np.arange(count, dtype=np.float64) + offset
    value = np.sin(k * 12.9898 + 78.233) * 43758.5453
    u = value - np.floor(value)
    return (u - 0.5) * np.sqrt(12.0)


def kernel() -> np.ndarray:
    axis = np.arange(-2, 3, dtype=np.float64)
    k = np.exp(-(axis[None, :] ** 2 + axis[:, None] ** 2) / (2.0 * 0.8**2))
    return k / k.sum()


def planted_stack(amplitude: float) -> tuple[np.ndarray, np.ndarray, tuple[int, int]]:
    """The shift-and-add of a noise cube with a source of the given amplitude along a known integer track.

    Returns (acc, shifts, t0 pixel); the source sits at (x, y) = t0 + shifts[t]."""
    noise = hash_noise(BINS * SIDE * SIDE).reshape(BINS, SIDE, SIDE)
    shifts = np.stack([np.arange(BINS) - BINS // 2, (np.arange(BINS) - BINS // 2) // 2], axis=1)
    t0 = (20, 24)
    k = kernel()
    cube = noise.copy()
    for t in range(BINS):
        x, y = t0[0] + shifts[t, 0], t0[1] + shifts[t, 1]
        cube[t, y - 2 : y + 3, x - 2 : x + 3] += amplitude * k / k.max()
    f, w = matched_filter(cube, np.ones_like(cube), k)
    u = score_images(f, w)
    support = (w > 0).astype(np.float64)
    acc = np.stack([shift_sum(p, shifts[:, 0], shifts[:, 1]) for p in (u, f, w, support)])
    return acc, shifts, t0


class Selection(unittest.TestCase):
    def test_census_selection_counts(self) -> None:
        rows = fs.census.read_tsv(fs.census.OUT_BODIES)
        self.assertEqual(len(fs.select_bodies(rows, 3)), 15)
        self.assertEqual(len(fs.select_bodies(rows, 4)), 12)

    def test_selection_filters_grid_and_science(self) -> None:
        rows = [
            {"ccd": "3", "inside_grid": "true", "on_science": "true", "name": "a"},
            {"ccd": "3", "inside_grid": "false", "on_science": "true", "name": "b"},
            {"ccd": "3", "inside_grid": "true", "on_science": "false", "name": "c"},
            {"ccd": "4", "inside_grid": "true", "on_science": "true", "name": "d"},
        ]
        self.assertEqual([r["name"] for r in fs.select_bodies(rows, 3)], ["a"])


class Projection(unittest.TestCase):
    def test_a_track_has_the_pixels_it_has_alone(self) -> None:
        header = ROOT / "docs/evidence/tess-tglc-star-model/sector-45/wcs.txt"
        wcs = frame_wcs(fits.Header.fromstring(header.read_text()))
        # tracks of 20 places from the middle of the CCD to a corner, where the distortion takes most steps
        start = np.linspace([1100.0, 1000.0], [2080.0, 2040.0], 40)
        pixels = start[:, None] + np.arange(20.0)[:, None] * [0.31, -0.17]
        radec = wcs.all_pix2world(pixels.reshape(-1, 2), 0).reshape(pixels.shape)
        alone = np.stack([wcs.all_world2pix(track, 0) for track in radec])
        together = wcs.all_world2pix(radec.reshape(-1, 2), 0).reshape(pixels.shape)
        found = fs.trial_pixels(wcs, radec)
        np.testing.assert_allclose(found, alone, rtol=0, atol=1e-10)
        self.assertGreater(np.abs(together - alone).max(), 1e-8)


class NearestTrial(unittest.TestCase):
    def test_smallest_largest_miss_not_smallest_mean(self) -> None:
        body = np.zeros((5, 2))
        flat = np.zeros((5, 2)) + 0.3
        spike = np.zeros((5, 2))
        spike[2, 0] = 0.9
        index, miss = fs.nearest_trial(body, np.stack([spike, flat]))
        self.assertEqual(index, 1)
        self.assertAlmostEqual(miss, float(np.hypot(0.3, 0.3)))

    def test_first_of_equal_misses(self) -> None:
        body = np.zeros((3, 2))
        trial = np.zeros((3, 2)) + 1.0
        index, _ = fs.nearest_trial(body, np.stack([trial, trial]))
        self.assertEqual(index, 0)


class PValue(unittest.TestCase):
    def test_arithmetic(self) -> None:
        null = np.linspace(0.0, 1.0, 1000)
        self.assertAlmostEqual(fs.p_value(2.0, null), 1.0 / 1001.0)
        self.assertAlmostEqual(fs.p_value(-1.0, null), 1.0)
        self.assertAlmostEqual(fs.p_value(null[500], null), 501.0 / 1001.0)

    def test_ties_count_as_at_or_above(self) -> None:
        self.assertAlmostEqual(fs.p_value(3.0, np.array([3.0, 3.0, 1.0])), 3.0 / 4.0)


class Verdicts(unittest.TestCase):
    def test_fs1_replay_to_one_hundredth(self) -> None:
        self.assertEqual(fs.verdict_fs1(8.3526, 8.353), fs.HOLDS)
        self.assertEqual(fs.verdict_fs1(8.37, 8.353), fs.FAILS)
        self.assertEqual(fs.verdict_fs1(math.nan, 8.353), fs.UNTESTED)

    def test_fs2_and_fs3(self) -> None:
        self.assertEqual(fs.verdict_fs2(5.0, 5.4), fs.HOLDS)
        self.assertEqual(fs.verdict_fs2(5.0, 5.6), fs.FAILS)
        self.assertEqual(fs.verdict_fs2(math.nan, 5.6), fs.UNTESTED)
        self.assertEqual(fs.verdict_fs3(6.9, 7.013), fs.HOLDS)
        self.assertEqual(fs.verdict_fs3(7.013, 7.013), fs.FAILS)

    def test_fs4_deep_three_way(self) -> None:
        self.assertEqual(fs.verdict_fs4_deep(5.0, 10.0, 0.005), fs.HOLDS)
        self.assertEqual(fs.verdict_fs4_deep(5.0, 10.0, 0.02), fs.INCONCLUSIVE)
        self.assertEqual(fs.verdict_fs4_deep(5.0, 10.0, 0.2), fs.FAILS)
        self.assertEqual(fs.verdict_fs4_deep(2.0, 10.0, 0.005), fs.FAILS)
        self.assertEqual(fs.verdict_fs4_deep(math.nan, 10.0, math.nan), fs.UNTESTED)

    def test_faint_count_skips_untested(self) -> None:
        rows = [
            {"predicted_score": 2.0, "p": 0.005},
            {"predicted_score": 2.0, "p": 0.5},
            {"predicted_score": 2.0, "p": math.nan},
            {"predicted_score": 9.0, "p": 0.001},
        ]
        self.assertEqual(fs.faint_count(rows), 1)

    def test_aggregate(self) -> None:
        self.assertEqual(fs.aggregate([fs.HOLDS, fs.UNTESTED]), fs.HOLDS)
        self.assertEqual(fs.aggregate([fs.HOLDS, fs.INCONCLUSIVE]), fs.INCONCLUSIVE)
        self.assertEqual(fs.aggregate([fs.HOLDS, fs.FAILS, fs.INCONCLUSIVE]), fs.FAILS)
        self.assertEqual(fs.aggregate([fs.UNTESTED]), fs.UNTESTED)

    def test_body_verdicts_route(self) -> None:
        recovered = {"recovered": True, "forced_nearest": 9.0, "retained_peak": 10.0, "predicted_score": 12.0, "R": 7.0}
        recovered["replay_score"] = 10.004
        self.assertEqual(fs.body_verdicts(recovered), {"FS-1": fs.HOLDS})
        recovered.update(forced_exact=9.3, p=0.001)
        self.assertEqual(fs.body_verdicts(recovered), {"FS-1": fs.HOLDS, "FS-2": fs.HOLDS})
        unrecovered = {"recovered": False, "forced_nearest": 4.0, "predicted_score": 9.0, "R": 7.0}
        unrecovered.update(forced_exact=4.2, p=0.004)
        self.assertEqual(fs.body_verdicts(unrecovered), {"FS-3": fs.HOLDS, "FS-2": fs.HOLDS, "FS-4": fs.HOLDS})


class ParallelExclusion(unittest.TestCase):
    def test_pool_map_matches_the_serial_exclusion_in_body_order(self) -> None:
        slow = np.stack([np.array([[10.0 + 7 * b + t, 12.0 + 3 * b - t] for t in range(BINS)]) for b in range(4)])
        shape = (40, 60)
        jobs = [
            (slow, np.stack([np.arange(BINS) * k, np.arange(BINS) // 2 * k], axis=1), shape) for k in (1, -1, 2, 0, 3)
        ]
        serial = [fs.time_matched_allowed(*job) for job in jobs]
        mapped = fs.parallel.ordered_map(fs.allowed_job, jobs, min_items=1)
        self.assertEqual(len(mapped), len(serial))
        for a, b in zip(serial, mapped, strict=True):
            self.assertEqual(a.tobytes(), b.tobytes())
        self.assertFalse(all(m.all() for m in mapped))


class Fs1Failure(unittest.TestCase):
    """A failed FS-1 control leaves every later prediction untested."""

    @staticmethod
    def rows(replay: float) -> list[dict[str, object]]:
        base = {"V": 20.0, "R": 7.0, "forced_nearest": 4.0, "forced_exact": 4.2, "difference": 0.2, "p": 0.004}
        recovered = dict(
            base,
            ccd=3,
            name="a",
            recovered=True,
            retained_peak=10.0,
            replay_score=replay,
            replay_gap=0.0,
            predicted_score=12.0,
            exact_over_predicted=0.35,
        )
        unrecovered = dict(
            base,
            ccd=3,
            name="b",
            recovered=False,
            retained_peak=math.nan,
            predicted_score=9.0,
            exact_over_predicted=0.46,
        )
        return [recovered, unrecovered]

    def test_summary_keeps_later_predictions_untested(self) -> None:
        held = fs.summary_lines(self.rows(10.004), "all")
        self.assertTrue(held[0].startswith("FS-1: holds"))
        self.assertEqual([line.split(":")[0] for line in held], ["FS-1", "FS-2", "FS-3", "FS-4"])
        failed = fs.summary_lines(self.rows(11.0), "all")
        self.assertTrue(failed[0].startswith("FS-1: fails"))
        self.assertEqual(failed[1:], ["FS-2 to FS-4 untested: FS-1 fails"])

    def test_body_verdicts_follow_the_fs1_outcome(self) -> None:
        recovered, unrecovered = self.rows(11.0)
        self.assertTrue(fs.fs1_failed([recovered, unrecovered]))
        self.assertFalse(fs.fs1_failed(self.rows(10.004)))
        self.assertEqual(
            fs.body_verdicts(recovered, fs1_failed=True),
            {"FS-1": fs.FAILS, "FS-2": fs.UNTESTED},
        )
        self.assertEqual(
            fs.body_verdicts(unrecovered, fs1_failed=True),
            {"FS-3": fs.UNTESTED, "FS-2": fs.UNTESTED, "FS-4": fs.UNTESTED},
        )
        self.assertEqual(fs.body_verdicts(unrecovered)["FS-3"], fs.HOLDS)


class Windows(unittest.TestCase):
    def test_window_max_clips_at_edges(self) -> None:
        z = np.full((6, 6), -np.inf)
        z[0, 0] = 4.0
        z[3, 3] = 2.0
        got = fs.window_max(z, np.array([0, 3, 5, 9]), np.array([0, 4, 5, 0]))
        self.assertEqual(got[0], 4.0)
        self.assertEqual(got[1], 2.0)
        self.assertTrue(np.isnan(got[2]))
        self.assertTrue(np.isnan(got[3]))

    def test_value_at_pixel(self) -> None:
        z = np.full((4, 4), -np.inf)
        z[1, 2] = 3.5
        self.assertEqual(fs.value_at(z, 2, 1), 3.5)
        self.assertTrue(math.isnan(fs.value_at(z, 0, 0)))
        self.assertTrue(math.isnan(fs.value_at(z, 9, 0)))

    def test_time_matched_exclusion(self) -> None:
        # One slow body fixed at (50, 50) in both bins; the pattern moves 30 px in x between bins, so a t0 pixel is
        # excluded when it lies within 10 px of (50, 50) at bin 0 or of (20, 50) at bin 1, not near (80, 50).
        slow = np.array([[[50.0, 50.0], [50.0, 50.0]]])
        shifts = np.array([[0, 0], [30, 0]])
        allowed = fs.time_matched_allowed(slow, shifts, (100, 100))
        self.assertFalse(allowed[50, 50])
        self.assertFalse(allowed[50, 20])
        self.assertTrue(allowed[50, 80])
        self.assertTrue(allowed[50, 35])
        self.assertTrue(allowed[10, 10])

    def test_time_matched_exclusion_reaches_past_the_frame_edge(self) -> None:
        # A slow body 5 px outside the left edge excludes the frame pixels within 10 px of it.
        slow = np.array([[[-5.0, 50.0]]])
        allowed = fs.time_matched_allowed(slow, np.array([[0, 0]]), (100, 100))
        self.assertFalse(allowed[50, 0])
        self.assertFalse(allowed[50, 4])
        self.assertTrue(allowed[50, 5])
        self.assertTrue(allowed[10, 0])

    def test_anchor_is_the_horizons_pixel(self) -> None:
        # The census (column, row) sets the core and the core-local pixel; t0_core, the two-body pixel 3 px away,
        # does not.
        size = fs._ccd().CORE
        info = {"c0": 100, "r0": 200}
        body = {"column": 100 + 2 * size + 10.4, "row": 200 + size + size - 0.4, "t0_core": (13.4, size + 2.6)}
        self.assertEqual(fs.anchor_core(body, info, 4 * size, 4 * size), (2, 1))
        self.assertEqual(fs.anchor_pixel(body, info, 2, 1, size), (10, size))

    def test_replay_trial_takes_the_distance_then_the_nearest_velocity(self) -> None:
        deltas = np.array([30.0, 33.0, 33.0, 33.0004, 36.0])
        velocities = np.array([[0.0, 0.0], [1.0, 0.0], [0.0, 1.0], [0.9, 0.1], [1.0, 0.0]])
        pick, gap = fs.replay_trial(deltas, velocities, 33.0, np.array([0.9, 0.12]))
        self.assertEqual(pick, 3)
        self.assertAlmostEqual(gap, 0.02)
        with self.assertRaises(SystemExit):
            fs.replay_trial(deltas, velocities, 31.0, np.array([0.0, 0.0]))

    def test_match_peak_row_needs_one_row_by_rank_value_and_position(self) -> None:
        table = {"peak_score": "7.1234", "column": "500", "row": "600", "peak_rank_in_core": "2"}
        good = {"rank": "2", "value": "7.1236", "column": "505", "row": "598"}
        peaks = [
            good,
            {"rank": "1", "value": "7.1234", "column": "500", "row": "600"},
            {"rank": "2", "value": "7.1300", "column": "500", "row": "600"},
            {"rank": "2", "value": "7.1234", "column": "540", "row": "600"},
        ]
        self.assertIs(fs.match_peak_row("b", table, peaks), good)
        with self.assertRaises(SystemExit):
            fs.match_peak_row("b", table, peaks + [dict(good)])

    def test_pool_is_allowed_and_reproducible(self) -> None:
        allowed = np.ones((64, 64), dtype=bool)
        allowed[:, :32] = False
        first = fs.draw_pool(POOL_TEST_SEED, [allowed, allowed], size=50)
        again = fs.draw_pool(POOL_TEST_SEED, [allowed, allowed], size=50)
        self.assertEqual(len(first), 2)
        for a, b in zip(first, again, strict=True):
            self.assertEqual(a.shape, (50, 2))
            np.testing.assert_array_equal(a, b)
            self.assertTrue(allowed[a[:, 1], a[:, 0]].all())
        self.assertFalse(np.array_equal(first[0], first[1]))


class PlantedSource(unittest.TestCase):
    def test_planted_track_scores_above_the_null(self) -> None:
        acc, shifts, t0 = planted_stack(3.0)
        kappa, cover = huber_kappa(), 0.5 * BINS
        z = fs.normalized_map(acc, np.zeros(acc.shape[1:]), np.ones(acc.shape[1:]), kappa, cover)
        planted = fs.window_max(z, np.array([t0[0]]), np.array([t0[1]]))[0]
        ys, xs = np.mgrid[8 : SIDE - 8, 8 : SIDE - 8]
        far = np.hypot(xs - t0[0], ys - t0[1]) > 6
        null = fs.window_max(z, xs[far], ys[far])
        self.assertTrue(np.isfinite(null).all())
        self.assertGreater(planted, null.max())
        self.assertEqual(fs.p_value(float(planted), null), 1.0 / (1.0 + len(null)))

    def test_without_the_source_the_t0_pixel_is_unremarkable(self) -> None:
        acc, _, t0 = planted_stack(0.0)
        z = fs.normalized_map(acc, np.zeros(acc.shape[1:]), np.ones(acc.shape[1:]), huber_kappa(), 0.5 * BINS)
        ys, xs = np.mgrid[8 : SIDE - 8, 8 : SIDE - 8]
        null = fs.window_max(z, xs.ravel(), ys.ravel())
        here = fs.window_max(z, np.array([t0[0]]), np.array([t0[1]]))[0]
        self.assertLess(here, null.max())

    def test_uncovered_pixels_score_minus_infinity(self) -> None:
        acc, _, _ = planted_stack(0.0)
        acc[3] = 0.0
        z = fs.normalized_map(acc, np.zeros(acc.shape[1:]), np.ones(acc.shape[1:]), huber_kappa(), 0.5 * BINS)
        self.assertTrue(np.isneginf(z).all())


if __name__ == "__main__":
    unittest.main()
