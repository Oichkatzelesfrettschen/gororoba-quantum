"""Tests of the sector 19 blind search over a CCD: shells, background variants, the grid7 flux grid and admission."""

from __future__ import annotations

import contextlib
import gzip
import importlib.util
import io
import itertools
import json
import os
import sys
import tempfile
import unittest
import warnings
from collections import Counter
from pathlib import Path
from unittest import mock

import numpy as np

# Triton reads this flag when it loads; the fused kernel refuses a module loaded with fusion on.
os.environ.setdefault("TRITON_DEFAULT_FP_FUSION", "0")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "docs" / "evidence" / "tess-tglc-star-model"))

import blind_search_ccd as b  # noqa: E402

HEADER = (
    "core\trank\tstatistic\tvalue\tcolumn\trow\tdelta_au\tv_east_au_day\tv_north_au_day\tother\torbit1\torbit2\tshare1"
)


def _cuda() -> bool:
    try:
        import torch
        import triton  # noqa: F401
    except ImportError:
        return False
    return bool(torch.cuda.is_available())


class OrbitWindowTests(unittest.TestCase):
    def test_perturbation_stays_inside_its_orbit(self):
        times = np.arange(120) / 8.0
        times[60:] += 0.5
        cube = np.sin(np.arange(120 * 9).reshape(120, 3, 3) / 20)
        changed = cube.copy()
        changed[60:] += 7.0

        def read(image, name):
            return b.stage3_background(image, times, name)[0]

        with (
            mock.patch.object(b, "window_clean", return_value=b.clean_cube),
            mock.patch.object(b, "column_median_subtract", side_effect=lambda x: x),
            mock.patch.object(b, "box_median_subtract", side_effect=lambda x, h: x),
        ):
            closed = read(cube, "V4-closed")
            original = read(cube, "V4")
            np.testing.assert_array_equal(closed[:60], read(changed, "V4-closed")[:60])
            self.assertGreater(np.nanmax(abs(original[:60] - read(changed, "V4")[:60])), 1.0)
            self.assertGreater(np.isfinite(original).sum(), np.isfinite(closed).sum())
            self.assertTrue(np.isfinite(closed[30]).all())
            self.assertTrue(np.isnan(closed[59:61]).all())

    def test_options_have_distinct_folders_and_one_order(self):
        paths = {
            b.search_prefix("stage3", "V4b7" + weight + window + null)
            for weight in ("", "-weighted")
            for window in ("", "-closed")
            for null in ("", "-shell", "-balanced")
        }
        self.assertEqual(len(paths), 12)
        for name in ("V4-closed-weighted", "V4-weighted-weighted", "V2k30-closed", "V4-shell-weighted"):
            with self.assertRaises(ValueError):
                b.check_variant(name)


class StratifiedTests(unittest.TestCase):
    def test_same_background_and_distinct_paths(self):
        for suffix in ("-shell", "-balanced"):
            for base in ("V4", "V4b5", "V4b7", "V4b9", "V4b11"):
                name = base + suffix
                self.assertEqual(b.search_prefix("stage3", name), f"search3-{name}")
                cube = np.ones((3, 4, 4))
                with (
                    mock.patch.object(b, "window_clean", return_value=mock.Mock(return_value=(cube, None))),
                    mock.patch.object(b, "box_median_subtract", return_value=cube) as box,
                    mock.patch.object(b, "pixel_variance", return_value=cube),
                ):
                    b.stage3_background(cube, np.arange(3), name)
                self.assertEqual(box.call_args.args[1], 7 if base == "V4" else int(base[3:]) // 2)
        for name in ("V4-", "V4-shell-balanced", "V4b7-raw", "V2k30-shell", "V4k3-shell"):
            with self.assertRaises(ValueError):
                b.check_variant(name)

    def test_strata_and_missing_support(self):
        labels = np.repeat(np.arange(4), [1, 2, 24, 652])
        samples = b.shell_samples(labels)
        self.assertEqual(list(map(len, samples)), [1, 2, 24, 24])
        for i, group in enumerate(samples):
            self.assertEqual(len(set(group)), len(group))
            self.assertTrue(np.all(labels[group] == i))
        for bad in ([0, 1, 2], [0, 1, 2, 3, -1]):
            with self.assertRaises(ValueError):
                b.shell_samples(bad)
        x = np.ones((1, 1))
        self.assertTrue(np.isnan(b._pooled_null(x, 2 * x, x, 50)[0]).all())
        self.assertTrue(np.isfinite(b._pooled_null(x, 2 * x, x, 50, mode="nearest")[0]).all())

    def test_balanced_null_pools_second_moments(self):
        totals = np.arange(4)[:, None, None] * np.ones((4, 8, 8))

        def moments(*args):
            values = totals[args[-1]]
            return values.sum(0), (1 + values**2).sum(0), np.ones_like(values).sum(0)

        args = (None, list(range(4)), (0, 8, 0, 8), 1.0, 1.0, list(range(4)))
        with mock.patch.object(b, "_track_moments", side_effect=moments):
            mean, scale = b.stratified_null(*args, balanced=False)
            pooled, spread = b.stratified_null(*args, balanced=True)
        np.testing.assert_allclose(mean, totals)
        np.testing.assert_allclose(scale, 1)
        np.testing.assert_allclose(pooled, 1.5)
        np.testing.assert_allclose(spread, 1.5)

        with mock.patch.object(b, "_track_moments", side_effect=moments):
            for balanced in (False, True):
                mean, scale = b.stratified_null(*args, balanced=balanced, radius=2)
                self.assertTrue(np.isnan(mean).all())
                self.assertTrue(np.isnan(scale).all())

    def maps(self):
        raw = np.array([4.0, 6.0, 3.0, 8.0])[:, None, None]
        indices = np.arange(4)[:, None, None]
        return dict(
            shell_robust=raw,
            shell_trial=indices,
            shell_share=indices / 10,
            shell_orbit1=raw + 1,
            shell_orbit2=raw - 1,
            robust=raw[3],
            trial_r=indices[3],
            plain_at_r=raw[0],
            plain=raw[2],
            trial_p=indices[2],
            robust_at_p=raw[2],
            orbit1=raw[3] + 1,
            orbit2=raw[3] - 1,
            share_r=indices[3] / 10,
        )

    def test_normalized_missing_and_tied_pixels(self):
        maps = self.maps()
        raw = maps["shell_robust"]
        tied = b.normalized_winners(maps, np.zeros_like(raw), raw)
        self.assertEqual(tied["trial_snr"].item(), 0)
        bad = b.normalized_winners(maps, np.zeros_like(raw), np.array([np.nan, 0.0, -1.0, np.inf])[:, None, None])
        self.assertEqual(bad["trial_snr"].item(), -1)
        self.assertTrue(np.isnan(bad["snr"]).all())
        self.assertFalse(np.isfinite(bad["shell_snr"]).any())

    def test_overflow_does_not_hide_finite_runner_up(self):
        maps = self.maps()
        scale = np.array([1.0, 1.0, 1.0, 1e-320])[:, None, None]
        best = b.normalized_winners(maps, np.zeros_like(scale), scale)
        self.assertEqual(best["trial_snr"].item(), 1)
        self.assertEqual(best["snr"].item(), 6.0)

    def test_only_unique_gaps_separate_orbits(self):
        for times in ([0, 1, 2, 3], [0, 1, 4, 5, 8, 9], [0, 1, 2.00001, 3]):
            with self.assertRaisesRegex(ValueError, "gap"):
                b.orbit_split(np.asarray(times, dtype=float))
        times = np.array([1.0, 2.0, 3.0, 6.0, 7.0])
        self.assertEqual(b.orbit_split(times), 3)
        self.assertEqual(b.orbit_split(-times[::-1]), 2)

    def test_shared_shifts_remain_in_each_stratified_shell(self):
        shifts = np.zeros((4, 2), int)
        for opt in ("-shell", "-balanced"):
            self.assertNotEqual(b.track_key(shifts, 33.0, "V4" + opt), b.track_key(shifts, 45.0, "V4" + opt))
        self.assertEqual(b.track_key(shifts, 33.0, "V4"), b.track_key(shifts, 45.0, "V4"))

    def test_saved_winner_provenance_and_unchanged_raw_rows(self):
        u = np.ones((2, 1, 1))
        trials = [(d, np.array([i, -i]), np.zeros((2, 2), int)) for i, d in enumerate(b.GRID7_DISTANCES)]
        prep = b.PreparedCore(
            u, u, u, np.arange(2), 1, trials, list(range(4)), 0, (0, 1, 0, 1), 45, 1, np.array([1, 0]), np.array([0, 1])
        )
        scale = np.array([1.0, 1.0, 1.0, 2.0])[:, None, None]
        with (
            tempfile.TemporaryDirectory() as root,
            mock.patch.object(b, "GpuStack"),
            mock.patch.object(b, "ENGINE", "fused"),
            mock.patch.object(b, "fused_search", side_effect=lambda *a, **kw: self.maps()),
            mock.patch.object(b, "empirical_null", return_value=(np.zeros((1, 1)), np.ones((1, 1)))),
            mock.patch.object(b, "stratified_null", return_value=(np.zeros_like(scale), scale)),
        ):

            def search(name):
                b.search_prepared(prep, root, "forward", 0, 0, "stage3", name)
                folder = b.search_folder(root, "forward", "stage3", name)
                return folder, (folder / "core-0-0.tsv").read_text().splitlines()[1:]

            _, old = search("V4b7")
            folder, new = search("V4b7-shell")
            self.assertEqual(new[1:], old[1:])
            self.assertEqual(old[0].split("\t")[6], "80.000")
            self.assertEqual(
                new[0].split("\t")[2:],
                [
                    "snr",
                    "6.0000",
                    "45",
                    "1",
                    "45.000",
                    "1.000000e+00",
                    "-1.000000e+00",
                    "6.0000",
                    "7.0000",
                    "5.0000",
                    "0.1000",
                ],
            )
            self.assertIn(new[0] + "\t2", (folder / "shells-core-0-0.tsv").read_text().splitlines())
            with np.load(folder / "core-0-0.npz") as saved:
                self.assertEqual(saved["trial_snr"].item(), 1)
                self.assertEqual(saved["robust"].item(), 8.0)
                np.testing.assert_array_equal(saved["null_scale"], scale)


class ShellTests(unittest.TestCase):
    def test_distance_indices_fall_into_the_four_shells(self) -> None:
        shells = [b.shell_of_distance(d) for d in b.distance_grid()]
        self.assertEqual(shells, [0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3])
        self.assertEqual([b.shell_of_distance(d) for d in b.GRID7_DISTANCES], [0, 1, 2, 3])

    def test_shell_maxima_keep_the_largest_value_of_each_shell(self) -> None:
        rows = [{"shell": "2", "value": "3.5"}, {"shell": "2", "value": "4.5"}, {"shell": "4", "value": "1.0"}]
        self.assertEqual(b.shell_maxima(rows), [-np.inf, 4.5, -np.inf, 1.0])

    @unittest.skipUnless(_cuda(), "needs a CUDA device and triton")
    def test_fused_kernel_matches_the_batched_route_per_shell(self) -> None:
        count, height, width = 40, 60, 70
        grid = np.arange(count * height * width, dtype=np.float64).reshape(count, height, width)
        images = [np.sin(0.37 * grid + k) for k in range(2)]
        dx = np.rint(8 * np.sin(np.arange(count) * 0.3)).astype(int)
        dy = np.rint(5 * np.cos(np.arange(count) * 0.2)).astype(int)
        weights = 1.5 + np.sin(0.11 * grid)
        support = (np.sin(0.05 * grid + 1.0) > -0.6).astype(np.float64)
        scorer = b.GpuStack(images[0], images[1], weights, support, split=17, pad=14)
        many = [
            np.stack([dx + (k % 5) - 2 - (k % 3) * (np.arange(count) > 25), dy + (k // 5) % 3 - 1], 1)
            for k in range(40)
        ]
        shells = np.arange(len(many)) * b.SHELLS // len(many)
        window = (5, 55, 3, 67)
        fused = b.fused_search(scorer, many, window, 1.3, 0.8 * count, group=4, budget_bytes=2e7, shell_of=shells)
        batched = b.torch_search(scorer, many, window, 1.3, 0.8 * count, shell_of=shells)
        self.assertEqual(set(fused), set(batched))
        for name, a in fused.items():
            c = batched[name]
            if "trial" in name:
                np.testing.assert_array_equal(a, c, err_msg=name)
            else:
                np.testing.assert_array_equal(np.isfinite(a), np.isfinite(c), err_msg=name)
                both = np.isfinite(a) & np.isfinite(c)
                self.assertLess(float(np.max(np.abs(a[both] - c[both]), initial=0.0)), 1e-4, name)
        # The overall best is the best of the shell bests, the first shell on a tie, and its track lies in that shell.
        best = fused["shell_robust"]
        np.testing.assert_array_equal(fused["robust"], best.max(0))
        winner = best.argmax(0)
        live = np.argwhere(np.isfinite(fused["robust"]))
        self.assertGreater(len(live), 100)
        for y, x in live[:: len(live) // 7]:
            self.assertEqual(fused["trial_r"][y, x], fused["shell_trial"][winner[y, x], y, x])
            self.assertEqual(shells[fused["trial_r"][y, x]], winner[y, x])
        self.assertGreater(int(np.sum(np.isfinite(best).any((1, 2)))), 1)
        # A pixel's shell track lies in its shell.
        for shell in range(b.SHELLS):
            picked = fused["shell_trial"][shell][np.isfinite(fused["shell_robust"][shell])]
            self.assertTrue(np.all(shells[picked] == shell))


class VariantTests(unittest.TestCase):
    def test_variant_names(self) -> None:
        for name in (
            "V0v",
            "V1",
            "V4",
            "V4w",
            "V2k30",
            "V3k5",
            "V4k3",
            "V4k10",
            "V4b5",
            "V4b7",
            "V4b9",
            "V4b11",
            "V4b13",
        ):
            self.assertEqual(b.check_variant(name), name)
        for name in (
            "V4k",
            "V4k0",
            "V4k03",
            "V5",
            "V4k3x",
            "v4k3",
            "V2k",
            "",
            "V4b",
            "V4b3",
            "V4b8",
            "V4b15",
            "V4b09",
            "V4b9k3",
        ):
            with self.assertRaises(ValueError, msg=name):
                b.check_variant(name)

    def test_v4kn_is_v4_less_its_top_n_modes(self) -> None:
        cube = np.sin(np.arange(96.0)).reshape(6, 4, 4)
        calls: list[tuple] = []

        def clean(c, t, **kw):
            calls.append(("clean", kw["t_max_days"]))
            return c, None

        def record(name, value):
            def inner(residual, *args):
                calls.append((name, *args))
                return residual + value

            return inner

        with (
            mock.patch.object(b, "window_clean", lambda: clean),
            mock.patch.object(b, "column_median_subtract", record("column", 1.0)),
            mock.patch.object(b, "box_median_subtract", record("box", 10.0)),
            mock.patch.object(b, "temporal_modes_subtract", record("modes", 100.0)),
        ):
            residual, _ = b.stage3_background(cube, np.arange(6.0), "V4k3")
        self.assertEqual(calls, [("clean", 3.0), ("column",), ("box", 7), ("modes", 3)])
        np.testing.assert_allclose(residual, cube + 111.0)

    def test_v4bn_is_v4_with_an_n_pixel_box(self) -> None:
        cube = np.sin(np.arange(96.0)).reshape(6, 4, 4)

        def background_calls(name: str) -> list[tuple]:
            calls: list[tuple] = []

            def clean(c, t, **kw):
                self.assertEqual(
                    kw, {"t_max_days": 3.0, "min_side_samples": b.MIN_SIDE_SAMPLES, "variance_floor": b.VARIANCE_FLOOR}
                )
                calls.append(("clean", kw.get("t_max_days")))
                return c, None

            def record(label, value):
                def inner(residual, *args):
                    calls.append((label, *args))
                    return residual + value

                return inner

            with (
                mock.patch.object(b, "window_clean", lambda: clean),
                mock.patch.object(b, "column_median_subtract", record("column", 1.0)),
                mock.patch.object(b, "box_median_subtract", record("box", 10.0)),
                mock.patch.object(b, "temporal_modes_subtract", record("modes", 100.0)),
            ):
                residual, variance = b.stage3_background(cube, np.arange(6.0), name)
            np.testing.assert_allclose(residual, cube + 11.0)
            np.testing.assert_allclose(variance, b.pixel_variance(cube + 11.0))
            return calls

        self.assertEqual(background_calls("V4"), [("clean", 3.0), ("column",), ("box", 7)])
        self.assertEqual(b.BOX_SIZES, (5, 7, 9, 11, 13, 17, 19, 21))
        for size, half in ((5, 2), (7, 3), (9, 4), (11, 5), (13, 6), (17, 8), (19, 9), (21, 10)):
            self.assertEqual(background_calls(f"V4b{size}"), [("clean", 3.0), ("column",), ("box", half)], size)

    def test_window_medians_take_the_gpu_route_only_with_a_cuda_device(self) -> None:
        cuda = mock.Mock()
        for available, expected in ((True, b.gpu_clean_cube), (False, b.clean_cube)):
            cuda.cuda.is_available.return_value = available
            with mock.patch.dict(sys.modules, {"torch": cuda}):
                self.assertIs(b.window_clean(), expected)
        with mock.patch.dict(sys.modules, {"torch": None}):
            self.assertIs(b.window_clean(), b.clean_cube)

    def test_unknown_variant_is_refused_before_any_work(self) -> None:
        with self.assertRaises(ValueError):
            b.stage3_background(np.ones((3, 2, 2)), np.arange(3.0), "V4k0")

    def test_variant_passes_keep_their_own_folders(self) -> None:
        self.assertEqual(b.search_prefix("stage2"), "search")
        self.assertEqual(b.search_prefix("stage3"), "search3")
        self.assertEqual(b.search_prefix("stage3", b.BACKGROUND3), "search3")
        self.assertEqual(b.search_prefix("stage3", "V4k3"), "search3-V4k3")
        self.assertEqual(b.search_folder("o", "grid7", "stage3", "V4k10"), Path("o") / "search3-V4k10-grid7")
        self.assertEqual(b.search_folder("o", "forward", "stage3", "V4b9"), Path("o") / "search3-V4b9-forward")


class ProjectionTests(unittest.TestCase):
    def test_projection_preserves_each_velocity_and_the_short_block(self) -> None:
        times = np.linspace(-12.0, 12.0, 41)
        direction = np.array([1.0, -0.0001, 0.2])
        speeds = b.velocity_grid(direction, 33.0, 24.0)[:67]
        self.assertEqual(len(speeds), 67)
        args = (
            mock.Mock(has_distortion=False),
            times,
            np.zeros((len(times), 3)),
            0.0,
            np.zeros(3),
            direction,
            33.0,
            speeds,
            np.zeros(2),
        )

        def project(wcs, sky):
            return 100 * sky

        with mock.patch.object(b.s19, "track_pixels", side_effect=project) as call:
            ref = list(b.projected_tracks(*args))
            self.assertEqual(call.call_count, 67)
            call.reset_mock()
            got = list(b.projected_tracks(*args, batch_wcs=True))
            self.assertEqual(call.call_count, 2)
            for (v, shifts), (other, actual) in zip(ref, got, strict=True):
                np.testing.assert_array_equal(v, other)
                np.testing.assert_array_equal(shifts, actual)

    def test_distorted_projection_stops_each_track_at_its_own_iteration(self) -> None:
        class Distortion:
            has_distortion = True

            def wcs_world2pix(self, xy, origin):
                return xy

            def pix2foc(self, xy, origin):
                return 1.1 * xy

        sky = np.array([[[0.0008, 0.0]], [[0.8, 0.0]]])
        wcs = Distortion()
        together = b.invert_tracks(wcs, sky)
        separate = np.concatenate([b.invert_tracks(wcs, one[None]) for one in sky])
        flat = b.invert_tracks(wcs, sky.reshape(1, 2, 2))
        np.testing.assert_array_equal(together, separate)
        self.assertNotEqual(together[0, 0, 0], flat[0, 0, 0])

    def test_divergent_projection_delegates_each_path_to_astropy(self) -> None:
        wcs = mock.Mock(has_distortion=True)
        wcs.wcs_world2pix.side_effect = lambda x, origin: x
        wcs.pix2foc.side_effect = lambda x, origin: 3 * x
        wcs.all_world2pix.side_effect = lambda x, origin: x + 1
        sky = np.ones((3, 7, 2))
        np.testing.assert_array_equal(b.invert_tracks(wcs, sky), sky + 1)
        self.assertEqual(wcs.all_world2pix.call_count, len(sky))

    def test_malformed_velocity_batch(self) -> None:
        with self.assertRaises(ValueError):
            b.apparent_radec(np.arange(5), np.zeros((5, 3)), 0, np.zeros(3), np.ones(3), 33, np.zeros((2, 2)))


class GridTests(unittest.TestCase):
    def test_grid7_holds_sixteen_tracks_in_each_factor_distance_cell(self) -> None:
        tracks = b.grid7_injections(0, 0)
        self.assertEqual(len(tracks), 256)
        cells = Counter((f, d) for *_, f, d in tracks)
        self.assertEqual(set(cells.values()), {16})
        self.assertEqual(set(cells), {(f, d) for f in b.GRID7_FACTORS for d in b.GRID7_DISTANCES})
        positions = {(c % b.CORE, r % b.CORE) for c, r, *_ in tracks}
        self.assertEqual(positions, {(ox, oy) for ox, oy, _ in b.FLUX_OFFSETS})
        by_position: dict[tuple[int, int], set[float]] = {}
        for c, r, f, _ in tracks:
            by_position.setdefault((c % b.CORE, r % b.CORE), set()).add(f)
        self.assertTrue(all(len(f) == len(b.GRID7_FACTORS) for f in by_position.values()))

    def test_grid7_places_tracks_on_the_flux_offset_positions_of_the_grid_mode(self) -> None:
        old = [(c, r) for c, r, *_ in b.grid_injections(3, 5)]
        new = [(c, r) for c, r, *_ in b.grid7_injections(3, 5)]
        self.assertEqual(old, new)

    def test_grid7_unit_flux(self) -> None:
        self.assertEqual(b.GRID7_UNIT_FLUX, 0.91)


class RankMarginTests(unittest.TestCase):
    def test_margin_is_above_one_where_the_rank_verdict_holds(self) -> None:
        eps = float(np.finfo(np.float64).eps)
        s = np.array([[1.0, 1e-3], [1.0, 1e-20], [4.0, 4.0]])
        rows = np.array([100, 100, 50])
        margin = b.rank_margin(s, rows, 12)
        self.assertAlmostEqual(margin[0], 1e-3 / (100 * eps), delta=1e-6 * margin[0])
        self.assertEqual((margin > 1).tolist(), [True, False, True])


class SectorOptionTests(unittest.TestCase):
    """The field of sector 45 in sector-45/: the frame header, and TESS and the bin times at five times."""

    def tearDown(self) -> None:
        b.set_sector(19)
        b.set_ccd(4)

    def reach(self, i: int, j: int) -> np.ndarray:
        """The farthest a path of the search goes from the middle of core i, j: columns and rows."""
        from astropy.io import fits

        folder = b.HERE / "sector-45"
        held = json.loads((folder / "field.json").read_text())
        times, tess = np.array(held["times"]), np.array(held["tess"])
        frame = b.frame_wcs(fits.Header.fromstring((folder / "wcs.txt").read_text()))
        middle = np.array([44 + (i + 0.5) * b.CORE - 0.5, (j + 0.5) * b.CORE - 0.5])
        n0 = b._unit(*frame.all_pix2world(middle[None], 0)[0])
        most = np.zeros(2)
        for delta in b.distance_grid()[:2]:
            speeds = b.velocity_grid(n0, delta, times[-1] - times[0])
            rim = speeds[np.linalg.norm(speeds, axis=1) > 0.9 * np.linalg.norm(speeds, axis=1).max()]
            for _, path in b.projected_tracks(frame, times, tess, times[2], tess[2], n0, delta, rim, middle, True):
                most = np.maximum(most, np.abs(path).max(0))
        return most

    def test_sector_19_keeps_the_margins_and_seeds_of_its_retained_passes(self) -> None:
        self.assertEqual((b.SECTOR, b.MARGIN_COLUMNS, b.MARGIN_ROWS), (19, 80, 24))
        self.assertEqual(b.core_geometry(3, 4, 2048, 2048), (768, 1024, 688, 1104, 1000, 1304))
        self.assertEqual(b.null_track_seed(), 31426)
        b.set_ccd(3)
        self.assertEqual(b.null_track_seed(), 50013)

    def test_no_path_of_sector_45_leaves_the_cut_of_its_core(self) -> None:
        filter_reach = 5
        b.set_sector(45)
        for core in itertools.product(range(8), repeat=2):
            columns, rows = self.reach(*core)
            self.assertLessEqual(columns + filter_reach, b.MARGIN_COLUMNS, core)
            self.assertLessEqual(rows + filter_reach, b.MARGIN_ROWS, core)
        # the margins of sector 19, as they stand or turned, would cut the longest paths
        columns, rows = self.reach(0, 0)
        self.assertGreater(rows, 80)
        self.assertGreater(columns, 24)

    def test_sector_45_has_its_own_seed_bodies_and_field(self) -> None:
        b.set_sector("45")
        with self.assertRaises(SystemExit):
            b.null_track_seed()  # CCD 4 of sector 45 has no recorded draw
        with self.assertRaises(SystemExit):
            b.known_path()  # nor a table of its catalogued bodies
        b.set_ccd(3)
        self.assertEqual(b.null_track_seed(), 17310)
        self.assertEqual(b.known_path().parent.name, "sector-45")
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(SystemExit):
                b.check_field(folder)
            Path(folder, "field.json").write_text(json.dumps({"sector": 19, "camera": 1, "ccd": 3}))
            with self.assertRaisesRegex(SystemExit, "not sector 45 camera 1 CCD 3"):
                b.check_field(folder)
        with self.assertRaises(SystemExit):
            b.set_sector(44)


class GaiaServiceTests(unittest.TestCase):
    def test_a_query_names_the_copy_it_asks(self) -> None:
        import remote_field_selection as selection

        self.addCleanup(selection.set_gaia_service, "esa")
        asked = []

        def answer(request, timeout):
            asked.append((request.full_url, request.data.decode()))
            return contextlib.nullcontext(io.BytesIO(b"count_all\n1\n"))

        with tempfile.TemporaryDirectory() as folder, mock.patch("urllib.request.urlopen", side_effect=answer):
            (Path(folder) / "queries").mkdir()
            query = "SELECT COUNT(*) FROM gaiadr3.gaia_source"
            selection.tap((Path(folder), "a", query))
            selection.set_gaia_service("irsa")
            selection.tap((Path(folder), "b", query))
            saved = [(Path(folder) / "queries" / f"{n}.adql").read_text() for n in "ab"]
        self.assertEqual(saved, [query, "SELECT COUNT(*) FROM gaia_dr3_source"])
        self.assertIn("gea.esac.esa.int", asked[0][0])
        self.assertIn("irsa.ipac.caltech.edu", asked[1][0])
        with self.assertRaises(SystemExit):
            selection.set_gaia_service("elsewhere")


class CcdOptionTests(unittest.TestCase):
    def tearDown(self) -> None:
        b.set_ccd(4)
        b.set_camera(1)

    def test_camera_is_one_to_four_and_one_by_default(self) -> None:
        self.assertEqual(b.CAMERA, 1)
        b.set_camera("3")
        self.assertEqual(b.CAMERA, 3)
        for bad in ("0", "5", "x", ""):
            with self.assertRaises(SystemExit):
                b.set_camera(bad)

    def test_binned_directory_must_belong_to_the_selected_camera(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            b.set_camera(3)
            with self.assertRaisesRegex(SystemExit, "camera 3 CCD 4"):
                b.check_field(folder)  # a legacy directory counts as camera 1
            Path(folder, "field.json").write_text(json.dumps({"sector": 19, "camera": 3, "ccd": 4}))
            b.check_field(folder)
            b.set_camera(1)
            with self.assertRaisesRegex(SystemExit, "holds sector 19 camera 3 CCD 4, not camera 1 CCD 4"):
                b.check_field(folder)

    def test_the_frames_and_the_known_bodies_follow_the_camera(self) -> None:
        b.set_camera(3)
        b.set_ccd(2)
        self.assertEqual(b.known_path().parent.name, "blind-s19-cam3-ccd2")
        with tempfile.TemporaryDirectory() as folder:
            for camera in (1, 3):
                Path(folder, f"tess2019332135924-s0019-{camera}-2-0164-s_ffic.fits").write_bytes(b"")
            seen: list[Path] = []

            def frames(paths: list[Path], out: Path) -> str:
                seen.extend(paths)
                return "record"

            with mock.patch.object(b, "bin_frames", side_effect=frames), mock.patch("builtins.print"):
                b.bin_cmd(folder, folder)
            self.assertEqual([p.name for p in seen], ["tess2019332135924-s0019-3-2-0164-s_ffic.fits"])
            self.assertEqual(json.loads(Path(folder, "field.json").read_text()), {"sector": 19, "camera": 3, "ccd": 2})
        with (
            mock.patch.object(sys, "argv", ["x", "compare", "a", "b", "--camera", "3"]),
            self.assertRaisesRegex(SystemExit, "camera 1"),
        ):
            b.main()

    def test_option_parsing(self) -> None:
        self.assertEqual(b.take_option(["a", "--ccd", "3", "b"], "--ccd"), ("3", ["a", "b"]))
        self.assertEqual(b.take_option(["a", "b"], "--ccd"), (None, ["a", "b"]))
        self.assertEqual(b.take_option(["a", "--gpu"], "--gpu", flag=True), (True, ["a"]))
        with self.assertRaises(SystemExit):
            b.take_option(["a", "--ccd"], "--ccd")

    def test_ccd_is_one_to_four_and_four_by_default(self) -> None:
        self.assertEqual(b.CCD, 4)
        b.set_ccd("3")
        self.assertEqual(b.CCD, 3)
        for bad in ("0", "5", "x", ""):
            with self.assertRaises(SystemExit):
                b.set_ccd(bad)

    def test_binned_directory_must_belong_to_the_selected_ccd(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            b.check_field(folder)  # a legacy directory counts as CCD 4
            b.set_ccd(3)
            with self.assertRaises(SystemExit):
                b.check_field(folder)
            Path(folder, "field.json").write_text(json.dumps({"sector": 19, "camera": 1, "ccd": 3}))
            b.check_field(folder)
            b.set_ccd(4)
            with self.assertRaises(SystemExit):
                b.check_field(folder)

    def test_known_bodies_follow_the_ccd(self) -> None:
        self.assertEqual(b.known_path(), b.KNOWN)
        b.set_ccd(3)
        self.assertEqual(b.known_path().parent.name, "blind-s19-ccd3")


def _row(core, rank, value, column, row, delta, shell=None):
    cells = [core, rank, "snr", f"{value:.4f}", column, row, f"{delta:.3f}", "0", "0", f"{value:.4f}"]
    cells += ["3.0000", "3.0000", "0.5000"]
    return "\t".join(map(str, cells + ([shell] if shell else []))) + "\n"


class ConeBoxTests(unittest.TestCase):
    """The box that splits a Gaia cone query: unchanged below a reach of 89 degrees, finite up to the pole."""

    def test_a_cone_below_89_degrees_keeps_the_former_box(self) -> None:
        radius = b.rfp.CONE_DEG
        for ra, dec in ((100.0, 30.0), (20.0, -60.0), (200.0, 88.0)):
            span = radius / np.cos(np.deg2rad(min(abs(dec) + radius, 89.0))) + 0.01
            self.assertEqual(b.rfp.cone_box(ra, dec), (ra - span, ra + span, dec - radius - 0.01, dec + radius + 0.01))

    def test_a_cone_that_reaches_past_89_degrees_takes_a_box_that_holds_its_rim(self) -> None:
        ra, dec, radius = 83.62101659016729, 88.3436073242472, b.rfp.CONE_DEG
        ra0, ra1, dec0, dec1 = b.rfp.cone_box(ra, dec)
        self.assertLess(ra1 - ra, 24.0)
        bearing = np.deg2rad(np.arange(0.0, 360.0, 0.25))
        d, r = np.deg2rad(dec), np.deg2rad(radius)
        rim_dec = np.arcsin(np.sin(d) * np.cos(r) + np.cos(d) * np.sin(r) * np.cos(bearing))
        rim_ra = ra + np.rad2deg(
            np.arctan2(np.sin(bearing) * np.sin(r) * np.cos(d), np.cos(r) - np.sin(d) * np.sin(rim_dec))
        )
        self.assertTrue(((rim_ra > ra0) & (rim_ra < ra1)).all())
        self.assertTrue(((np.rad2deg(rim_dec) > dec0) & (np.rad2deg(rim_dec) < dec1)).all())
        self.assertGreater(float(np.abs(rim_ra - ra).max()), ra1 - ra - 0.02)

    def test_a_cone_that_holds_a_pole_or_crosses_the_origin_is_refused(self) -> None:
        for ra, dec in ((100.0, 89.4), (100.0, -89.5), (5.0, 85.0), (355.0, 85.0), (30.0, 89.2)):
            with self.subTest(ra=ra, dec=dec), self.assertRaisesRegex(ValueError, "origin or a pole"):
                b.rfp.cone_box(ra, dec)


class AdmitShellTests(unittest.TestCase):
    """admit3 on synthetic passes: reversed shell maxima set R_s, and a grid7 track meets its own shell's R_s."""

    reverse_shell = (6.0, 5.5, 5.0, 4.5)
    by_distance = {33.0: 7.0, 45.0: 5.2, 60.0: 5.2, 80.0: 5.2}
    forward_value = 1.0

    def build(self, root: Path, shells: bool) -> tuple[Path, Path]:
        binned, out = root / "binned", root / "out"
        binned.mkdir()
        (binned / "bins.json").write_text(json.dumps({"columns": [45, 2092], "rows": [1, 2048]}))
        c0, r0 = 45, 1
        tracks = b.grid7_injections(c0, r0)
        for mode in ("forward", "reverse", "grid7"):
            folder = out / f"search3-{mode}"
            folder.mkdir(parents=True)
            for j in range(8):
                for i in range(8):
                    core = f"{i},{j}"
                    plain, sheets = [], []
                    if mode == "forward":
                        plain = [_row(core, 1, self.forward_value, 60, 60, 40.0)]
                    elif mode == "reverse":
                        top = i == 0 and j == 0
                        values = self.reverse_shell if top else (1.0,) * 4
                        plain = [_row(core, 1, max(values), 100, 100, 40.0)]
                        sheets = [_row(core, 1, v, 100 + s, 100, 40.0, s + 1) for s, v in enumerate(values)]
                    else:
                        for c, r, _, delta in tracks[4 * (8 * j + i) : 4 * (8 * j + i) + 4]:
                            value = self.by_distance[delta]
                            plain.append(_row(core, len(plain) + 1, value, c, r, delta))
                            sheets.append(
                                _row(core, len(sheets) + 1, value, c, r, delta, b.shell_of_distance(delta) + 1)
                            )
                    (folder / f"core-{i}-{j}.tsv").write_text(HEADER + "\n" + "".join(plain))
                    if shells:
                        (folder / f"shells-core-{i}-{j}.tsv").write_text(HEADER + "\tshell\n" + "".join(sheets))
        return binned, out

    def run_admit(self, shells: bool) -> tuple[str, Path]:
        root = Path(tempfile.mkdtemp())
        binned, out = self.build(root, shells)
        evidence = root / "evidence"
        captured = io.StringIO()
        with contextlib.redirect_stdout(captured):
            b.admit_cmd(binned, out, evidence, detector="stage3")
        return captured.getvalue(), evidence

    def test_invalid_control_cannot_set_threshold(self):
        for defect in ("missing shell", "wrong core", "nonfinite"):
            with self.subTest(defect=defect), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                binned, out = self.build(root, True)
                for path in (out / "search3-reverse").glob("shells-core-*.tsv"):
                    lines = path.read_text().splitlines()
                    if defect == "missing shell":
                        lines.pop()
                    elif defect == "wrong core":
                        lines[-1] = "9,9" + lines[-1][3:]
                    else:
                        lines[-1] = lines[-1].replace(lines[-1].split("\t")[3], "nan", 1)
                    path.write_text("\n".join(lines) + "\n")
                with self.assertRaisesRegex(ValueError, "incomplete|invalid"):
                    b.admit_cmd(binned, out, root / "evidence", detector="stage3")
                self.assertFalse((root / "evidence" / "thresholds.tsv").exists())

    def test_new_variants_require_shell_tables(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            binned, out = self.build(root, False)
            for mode in ("reverse", "forward", "grid7"):
                (out / f"search3-{mode}").rename(out / f"search3-V4-shell-{mode}")
            with self.assertRaisesRegex(ValueError, "missing shell"):
                b.admit_cmd(binned, out, root / "evidence", detector="stage3", variant="V4-shell")

    def test_shell_thresholds_and_grid7_recovery(self) -> None:
        text, evidence = self.run_admit(True)
        self.assertEqual(
            (evidence / "thresholds.tsv").read_text(),
            "shell\tR_s\n1\t6.0000\n2\t5.5000\n3\t5.0000\n4\t4.5000\nall\t6.0000\n",
        )
        self.assertIn("grid7 factors 1, 1.5 and 2: 144 of 192 by shell thresholds, 48 by R", text)
        self.assertIn("grid7 factor 3.0 at 80.0 au (shell S4): 16 of 16 by shell threshold, 0 by R", text)
        self.assertIn("grid7 factor 1.0 at 45.0 au (shell S2): 0 of 16 by shell threshold, 0 by R", text)
        rows = (evidence / "injections-grid7.tsv").read_text().splitlines()
        self.assertEqual(len(rows) - 1, 256)
        with gzip.open(evidence / "peaks-shells-reverse.tsv.gz", "rt") as handle:
            self.assertEqual(handle.readline().rstrip("\n"), HEADER + "\tshell")

    def test_a_census_without_a_body_admits_a_peak_with_no_nearest_body(self) -> None:
        self.forward_value = 8.0
        with tempfile.TemporaryDirectory() as folder:
            census = Path(folder) / "known-bodies.tsv"
            census.write_text(b.KNOWN.read_text().splitlines()[0] + "\n")
            with mock.patch.object(b, "known_path", return_value=census):
                text, evidence = self.run_admit(False)
        rows = [line.split("\t") for line in (evidence / "admission.tsv").read_text().splitlines()]
        named = [dict(zip(rows[0], row, strict=True)) for row in rows[1:]]
        self.assertEqual(len(named), 64)
        self.assertEqual(
            {(r["nearest_known"], r["nearest_px"], r["identification"]) for r in named}, {("-", "inf", "new candidate")}
        )
        self.assertEqual((evidence / "known-bodies-recovered.tsv").read_text().count("\n"), 1)
        self.assertIn("forward robust peaks above R: 64", text)

    def test_a_pass_without_shell_rows_scores_against_the_single_threshold(self) -> None:
        text, evidence = self.run_admit(False)
        self.assertFalse((evidence / "thresholds.tsv").exists())
        self.assertIn("grid7 factors 1, 1.5 and 2: - of 192 by shell thresholds, 48 by R", text)


class PixelVarianceTests(unittest.TestCase):
    def test_a_pixel_nan_in_every_bin_stays_nan_without_a_warning(self) -> None:
        rng = np.random.default_rng(b.NOISE_SEED)
        residual = rng.normal(0.0, 2.0, (30, 4, 5)).astype(np.float32)
        residual[:, 1, 2] = np.nan
        residual[3, 0, 0] = np.nan
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            variance = b.pixel_variance(residual)
        self.assertTrue(np.isnan(variance[:, 1, 2]).all())
        self.assertTrue(np.isnan(variance[3, 0, 0]))
        finite = residual.copy()
        finite[:, 1, 2] = 0.0
        reference = b.pixel_variance(finite)
        keep = np.isfinite(residual)
        keep[:, 1, 2] = False
        np.testing.assert_array_equal(variance[keep], reference[keep])


class ColumnMedianTests(unittest.TestCase):
    def test_a_column_nan_in_every_row_stays_nan_without_a_warning(self) -> None:
        rng = np.random.default_rng(b.NOISE_SEED)
        residual = rng.normal(0.0, 2.0, (6, 7, 5))
        residual[2, :, 3] = np.nan
        residual[4, 1, 0] = np.nan
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            out = b.column_median_subtract(residual)
        self.assertTrue(np.isnan(out[2, :, 3]).all())
        self.assertTrue(np.isnan(out[4, 1, 0]))
        finite = residual.copy()
        finite[2, :, 3] = 0.0
        expected = finite - np.nanmedian(finite, axis=1, keepdims=True)
        keep = np.isfinite(residual)
        np.testing.assert_array_equal(out[keep], expected[keep])


def _stack(count: int = 23, height: int = 31, width: int = 37, pad: int = 12, split: int = 11):
    """A GpuStack of sine-hash images with NaN, infinite and overflowing float64 entries in every image."""
    grid = np.arange(count * height * width, dtype=np.float64).reshape(count, height, width)
    images = [
        np.sin(0.37 * grid),
        np.sin(0.37 * grid + 1.0),
        1.5 + np.sin(0.11 * grid),
        (np.sin(0.05 * grid + 1.0) > -0.6).astype(np.float64),
    ]
    for k, image in enumerate(images):
        image[(grid % (131 + k)) == 0] = np.nan
    images[0][(grid % 149) == 1] = np.inf
    # A signed shuffle multiplies zeros by -1, so the images carry negative zeros.
    images[0][(grid % 163) == 3] = -0.0
    images[1][(grid % 167) == 3] = -0.0
    images[1][(grid % 151) == 1] = -np.inf
    images[1][(grid % 157) == 2] = 1e300
    scorer = b.GpuStack(images[0], images[1], images[2], images[3], split=split, pad=pad)
    return scorer, images


def _tracks(count: int, pad: int, n: int) -> list[np.ndarray]:
    """Tracks whose relative patterns clip against the padded image (up to 2 pad - 2 columns and rows apart)."""
    bins = np.arange(count)
    return [
        np.stack(
            [
                np.rint((pad - 1) * np.sin(0.21 * bins + 0.9 * k) * np.cos(0.05 * k)).astype(int),
                np.rint((pad - 1) * np.cos(0.17 * bins - 0.7 * k)).astype(int),
            ],
            1,
        )
        for k in range(n)
    ]


def _emulated_partials(data: np.ndarray, first: np.ndarray, bins: np.ndarray, rel: np.ndarray) -> np.ndarray:
    """What the partial-sum kernel computes, in NumPy float32: per pattern, the bins summed in order from +0.0, a term
    outside the padded image or past the run's bins the +0.0 the loop route never adds."""
    hp, wp = data.shape[2:]
    rows, cols = np.indices((hp, wp))
    out = np.zeros((len(first), 4, hp, wp), dtype=np.float32)
    for q in range(len(first)):
        acc = np.zeros((4, hp, wp), dtype=np.float32)
        for k in range(rel.shape[1]):
            y, x = rows + int(rel[q, k, 1]), cols + int(rel[q, k, 0])
            ok = (k < bins[q]) & (y >= 0) & (y < hp) & (x >= 0) & (x < wp)
            moved = data[:, min(int(first[q]) + k, data.shape[1] - 1)][:, np.clip(y, 0, hp - 1), np.clip(x, 0, wp - 1)]
            acc = acc + np.where(ok, moved, np.float32(0.0))
        out[q] = acc
    return out


@unittest.skipUnless(importlib.util.find_spec("torch") is not None, "needs torch")
class PartialLogicTests(unittest.TestCase):
    def test_kernel_index_and_mask_logic_equals_the_loop_in_every_bit(self) -> None:
        import torch

        count, height, width, pad, split = 23, 31, 37, 12, 11
        hp, wp = height + 2 * pad, width + 2 * pad
        grid = np.arange(4 * count * hp * wp, dtype=np.float64).reshape(4, count, hp, wp)
        data = np.sin(0.013 * grid).astype(np.float32)
        data[(grid % 29) == 0] = -0.0
        data[:, :, :pad] = 0.0
        data[:, :, :, :pad] = 0.0
        scorer = object.__new__(b.GpuStack)
        scorer.torch, scorer.data, scorer.count, scorer.split = torch, torch.from_numpy(data), count, split
        runs = scorer.runs(5)
        shifts = np.stack(_tracks(count, pad, 40))
        keys = [
            np.unique((shifts[:, a:e] - shifts[:, a : a + 1]).reshape(len(shifts), -1), axis=0, return_inverse=True)
            for a, e in runs
        ]
        counts = [len(k[0]) for k in keys]
        self.assertEqual(sorted({e - a for a, e in runs}), [1, 2, 5])
        buffer = torch.empty((sum(counts), 4, hp, wp), dtype=torch.float32)
        scorer.loop_partials(buffer, runs, keys, counts)
        tables = b.pattern_tables(runs, keys, counts)
        self.assertGreater(int(np.abs(tables[2]).max()), 5)
        emulated = _emulated_partials(data, *tables)
        np.testing.assert_array_equal(buffer.numpy().view(np.int32), emulated.view(np.int32))


@unittest.skipUnless(_cuda(), "needs a CUDA device and triton")
class SearchStageTests(unittest.TestCase):
    def test_device_cast_gives_the_bits_of_the_host_cast(self) -> None:
        scorer, images = _stack()
        count, height, width = images[0].shape
        with np.errstate(over="ignore"):
            host = np.nan_to_num(np.stack(images).astype(np.float32), nan=0.0, posinf=0.0, neginf=0.0)
        got = scorer.data[:, :, scorer.pad : scorer.pad + height, scorer.pad : scorer.pad + width].cpu().numpy()
        np.testing.assert_array_equal(got.view(np.int32), host.view(np.int32))
        self.assertEqual(float(scorer.data[:, :, : scorer.pad].abs().sum()), 0.0)

    def test_partial_kernel_equals_the_loop_in_every_bit(self) -> None:
        scorer, _ = _stack()
        runs = scorer.runs(5)
        # The orbit split at bin 11 leaves runs of 5, 5, 1 and 5, 5, 2 bins; the tracks clip against the padded image.
        self.assertEqual(sorted({e - a for a, e in runs}), [1, 2, 5])
        shifts = np.stack(_tracks(scorer.count, scorer.pad, 40))
        chunks, built = {}, {}
        for route in ("loop", "kernel"):
            with (
                mock.patch.object(b, "PARTIALS", route),
                mock.patch.object(scorer, "build_partials", wraps=scorer.build_partials) as kernel,
            ):
                chunks[route] = [
                    (start, scorer.buffer[: sum(len(k[0]) for k in keys)].cpu().numpy())
                    for start, _, keys, _ in scorer.partial_chunks(shifts, runs, 3.0e6)
                ]
                built[route] = kernel.call_count
        # The kernel route launches the Triton kernel for every chunk and the loop route never does.
        self.assertEqual(built, {"loop": 0, "kernel": len(chunks["kernel"])})
        self.assertGreater(len(chunks["loop"]), 1)
        self.assertEqual([c[0] for c in chunks["loop"]], [c[0] for c in chunks["kernel"]])
        for (_, loop), (_, kernel) in zip(chunks["loop"], chunks["kernel"], strict=True):
            np.testing.assert_array_equal(loop.view(np.int32), kernel.view(np.int32))

    def test_search_maps_are_equal_across_partial_routes_and_launch_shapes(self) -> None:
        scorer, _ = _stack()
        many = _tracks(scorer.count, scorer.pad, 36)
        shells = np.arange(len(many)) * b.SHELLS // len(many)
        window = (4, 27, 3, 34)
        maps, built = {}, {}
        for label, route, extra in (
            ("loop", "loop", {}),
            ("kernel", "kernel", {}),
            ("wide", "kernel", {"block": 64, "num_warps": 2}),
        ):
            with (
                mock.patch.object(b, "PARTIALS", route),
                mock.patch.object(scorer, "build_partials", wraps=scorer.build_partials) as kernel,
            ):
                maps[label] = b.fused_search(
                    scorer, many, window, 1.3, 0.5 * scorer.count, group=5, budget_bytes=4.0e6, shell_of=shells, **extra
                )
                built[label] = kernel.call_count
        self.assertEqual(built["loop"], 0)
        self.assertGreater(min(built["kernel"], built["wide"]), 0)
        self.assertGreater(int(np.isfinite(maps["loop"]["robust"]).sum()), 100)
        for label in ("kernel", "wide"):
            for name, expected in maps["loop"].items():
                got = np.ascontiguousarray(maps[label][name])
                want = np.ascontiguousarray(expected)
                self.assertEqual((got.dtype, got.shape), (want.dtype, want.shape), f"{label} {name}")
                # Bytes, not values: +0.0 and -0.0 compare equal as numbers.
                self.assertEqual(got.tobytes(), want.tobytes(), f"{label} {name}")


@unittest.skipUnless(_cuda(), "needs a CUDA device and triton")
class WindowMedianTests(unittest.TestCase):
    def test_gpu_window_medians_equal_clean_cube_at_the_stage_3_window(self) -> None:
        from tess.blind_search import clean_cube

        times = 0.125 * np.arange(60) + 0.4 * (np.arange(60) >= 30)
        cube = np.sin(np.arange(60 * 9 * 11, dtype=np.float64) * 0.77).reshape(60, 9, 11) * 3.0 + 50.0
        cube[(np.arange(cube.size).reshape(cube.shape) % 17) == 3] = np.nan
        cube[:, 2, 4] = np.nan
        cube[10:50, 6, 7] = np.nan
        residual, variance = clean_cube(
            cube, times, t_max_days=3.0, min_side_samples=b.MIN_SIDE_SAMPLES, variance_floor=b.VARIANCE_FLOOR
        )
        gpu_residual, gpu_variance = b.gpu_clean_cube(
            cube, times, t_max_days=3.0, min_side_samples=b.MIN_SIDE_SAMPLES, variance_floor=b.VARIANCE_FLOOR
        )
        self.assertGreater(int(np.isfinite(residual).sum()), 1000)
        self.assertLess(int(np.isfinite(residual).sum()), residual.size)
        np.testing.assert_array_equal(gpu_residual.view(np.int64), residual.view(np.int64))
        np.testing.assert_array_equal(gpu_variance.view(np.int64), variance.view(np.int64))

    def test_gpu_window_medians_equal_clean_cube_at_the_stage_2_window(self) -> None:
        from tess.blind_search import clean_cube

        times = 0.125 * np.arange(60) + 0.4 * (np.arange(60) >= 30)
        cube = np.cos(np.arange(60 * 9 * 11, dtype=np.float64) * 0.53).reshape(60, 9, 11) * 2.0 + 40.0
        cube[(np.arange(cube.size).reshape(cube.shape) % 13) == 5] = np.nan
        residual, variance = clean_cube(
            cube, times, min_side_samples=b.MIN_SIDE_SAMPLES, variance_floor=b.VARIANCE_FLOOR
        )
        gpu_residual, gpu_variance = b.gpu_clean_cube(
            cube, times, min_side_samples=b.MIN_SIDE_SAMPLES, variance_floor=b.VARIANCE_FLOOR
        )
        self.assertGreater(int(np.isfinite(residual).sum()), 1000)
        np.testing.assert_array_equal(gpu_residual.view(np.int64), residual.view(np.int64))
        np.testing.assert_array_equal(gpu_variance.view(np.int64), variance.view(np.int64))

    def test_gpu_window_medians_overflow_as_numpy_does_below_600_samples(self) -> None:
        # Along an axis shorter than 600, numpy's nanmedian sums the two middle samples for an odd count too, so a
        # median of 1e308 overflows to inf; the GPU route uses the same formula.
        from tess.blind_search import clean_cube

        times = 0.125 * np.arange(41)
        cube = np.sin(np.arange(41 * 3 * 3, dtype=np.float64)).reshape(41, 3, 3) + 50.0
        cube[:, 1, 1] = 1e308
        cube[::2, 1, 1] = np.nan
        with np.errstate(over="ignore", invalid="ignore"):
            residual, variance = clean_cube(
                cube, times, t_max_days=3.0, min_side_samples=b.MIN_SIDE_SAMPLES, variance_floor=b.VARIANCE_FLOOR
            )
        gpu_residual, gpu_variance = b.gpu_clean_cube(
            cube, times, t_max_days=3.0, min_side_samples=b.MIN_SIDE_SAMPLES, variance_floor=b.VARIANCE_FLOOR
        )
        self.assertTrue(np.isinf(residual[1::2, 1, 1]).any())
        np.testing.assert_array_equal(gpu_residual.view(np.int64), residual.view(np.int64))
        np.testing.assert_array_equal(gpu_variance.view(np.int64), variance.view(np.int64))


class LocalPeaksLimitTests(unittest.TestCase):
    def test_limit_keeps_the_first_peaks_an_unlimited_scan_keeps(self) -> None:
        from tess.blind_search import local_peaks

        rng = np.random.default_rng(b.NOISE_SEED)
        values = rng.normal(0.0, 1.0, (48, 52))
        valid = rng.random(values.shape) > 0.1
        everything = local_peaks(values, valid)
        self.assertGreater(len(everything), 60)
        self.assertEqual(local_peaks(values, valid, limit=None), everything)
        for limit in (1, 7, 60, len(everything), len(everything) + 5):
            self.assertEqual(local_peaks(values, valid, limit=limit), everything[:limit])


if __name__ == "__main__":
    unittest.main()
