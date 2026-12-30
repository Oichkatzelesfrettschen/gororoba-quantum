"""Offline checks of the forced reads at the sector 19 candidates of Rice and Laughlin 2020."""

from __future__ import annotations

import json
import math
import os
import shutil
import sys
import tempfile
import unittest
import zipfile
from collections.abc import Callable
from fractions import Fraction
from io import BytesIO
from pathlib import Path
from typing import Any
from unittest import mock

import numpy as np
import pytest
from astropy.io import fits
from astropy.wcs import WCS

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model/rice-laughlin-2020"))

import published_shift_direction as psd  # noqa: E402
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
        self.assertEqual(rl.verdict(5.0, [], 1.0), "cannot reach")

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

    def test_translate_edge_is_twelve_pixels_and_not_eleven(self) -> None:
        shifts = np.stack([np.stack([np.arange(20), np.zeros(20, int)], 1)])
        along = np.array([19.0, 0.0])
        for row, offset, inside in (
            (35, (0, -24), False),
            (36, (0, -24), True),
            (47, (0, 24), True),
            (48, (0, 24), False),
        ):
            found = rl.translate_offsets(np.array([[30, row]]), shifts, along)
            self.assertEqual(offset in found, inside, (row, offset))

    def test_family_snr_subtracts_the_null_mean_and_divides_by_the_scale(self) -> None:
        w = np.ones((4, 10, 10))
        u = np.full((4, 10, 10), 3.0)
        null = (np.full((10, 10), 5.0), np.full((10, 10), 2.0))
        shifts = np.zeros((1, 4, 2), int)
        found = rl.family_snr(u, w, null, shifts, np.array([[4, 4]]), 1.0)
        self.assertAlmostEqual(found[0, 0], (12.0 / 2.0 - 5.0) / 2.0)

    def test_null_maps_return_the_mean_and_the_standard_deviation(self) -> None:
        u = 3.0 * noise((4, 20, 20)) + 1.0
        w = np.ones_like(u)
        pool = np.zeros((1, 4, 2), int)
        mean, scale = rl.null_maps(u, w, pool, 1, 1.0)
        robust = u.sum(0) / 2.0
        boxes = np.pad(robust, rl.NULL_RADIUS, mode="edge")
        size = 2 * rl.NULL_RADIUS + 1
        for y, x in ((0, 0), (10, 7)):
            box = boxes[y : y + size, x : x + size]
            self.assertAlmostEqual(mean[y, x], box.mean())
            self.assertAlmostEqual(scale[y, x], box.std())

    def test_reversal_guard_refuses_a_slow_spacecraft(self) -> None:
        hours = np.arange(rl.VECTOR_SPAN[0], rl.VECTOR_SPAN[1], 1.0 / 24.0)
        n0 = np.array([0.0, 0.0, 1.0])
        east = np.array([1.0, 0.0, 0.0])
        self.assertGreater(rl.reversal_guard((hours, np.outer(hours, 0.0165 * east)), rl.EPOCH - 5.0, n0), 0.01)
        with self.assertRaises(ValueError):
            rl.reversal_guard((hours, np.outer(hours, 1e-5 * east)), rl.EPOCH - 5.0, n0)

    def test_stack_at_is_shift_sum_at_the_pixels(self) -> None:
        cube = noise((6, 20, 24))
        shifts = np.array([[[t, -t] for t in range(6)], [[-3 * t, t] for t in range(6)]])
        pixels = np.array([[0, 0], [23, 19], [10, 7]])
        (found,) = rl.stack_at((cube,), shifts, pixels)
        for track, row in zip(shifts, found, strict=True):
            full = shift_sum(cube, track[:, 0], track[:, 1])
            np.testing.assert_allclose(row, full[pixels[:, 1], pixels[:, 0]])


class PooledTracks(unittest.TestCase):
    def test_the_pool_gives_the_tracks_of_the_serial_loop_in_the_order_of_distances(self) -> None:
        times = np.linspace(rl.FIRST_TIME, rl.EPOCH, 40)
        wcs = WCS(naxis=2)
        wcs.wcs.ctype = ["RA---TAN", "DEC--TAN"]
        wcs.wcs.crval = [90.0, 40.0]
        wcs.wcs.crpix = [42.5, 42.5]
        wcs.wcs.cdelt = [-21.0 / 3600.0, 21.0 / 3600.0]
        hours = np.arange(rl.VECTOR_SPAN[0], rl.VECTOR_SPAN[1], 1.0 / 24.0)
        table = (hours, np.outer((hours - rl.EPOCH) * 0.0165, np.array([-1.0, 0.0, 0.0])))
        row = {"ra_deg": "90.0", "dec_deg": "40.0", "distance_au": "90", "shift_x": "0", "shift_y": "0"}
        geometry = rl.Geometry(wcs, times, table, row)
        distances = [rl.trial_distance(k) for k in range(rl.POOLED_DISTANCES + 2)]
        found: dict[bytes, tuple[np.ndarray, float]] = {}
        for distance in distances:
            _, tracks = rl.distance_tracks((geometry, distance))
            for track in tracks:
                found.setdefault(track.tobytes(), (track, distance))
        with mock.patch.dict(os.environ, {"GOROROBA_WORKERS": "3"}):
            tracks, labels = geometry.shifts(distances)
        np.testing.assert_array_equal(tracks, np.stack([f[0] for f in found.values()]))
        self.assertEqual([label[0] for label in labels], [f[1] for f in found.values()])
        # Later distances repeat tracks of earlier ones, so the order of the merge decides the labels.
        self.assertLess(len(found), sum(len(rl.distance_tracks((geometry, d))[1]) for d in distances))


class PlantedSource(unittest.TestCase):
    """A source moving on the reference track of a synthetic tile, read by the scoring path of run."""

    def scene(self, amplitude: float, distance: float = 90.0, column: float = 58.0, sign: int = 1) -> dict[str, Any]:
        # A gap off the middle, so that the reversed time axis differs from the forward one.
        times = np.concatenate([np.linspace(rl.FIRST_TIME, rl.FIRST_TIME + 8.0, 20), np.linspace(1827.0, rl.EPOCH, 28)])
        wcs = WCS(naxis=2)
        wcs.wcs.ctype = ["RA---TAN", "DEC--TAN"]
        wcs.wcs.crval = [90.0, 40.0]
        wcs.wcs.crpix = [42.5, 42.5]
        wcs.wcs.cdelt = [-21.0 / 3600.0, 21.0 / 3600.0]
        hours = np.arange(rl.VECTOR_SPAN[0], rl.VECTOR_SPAN[1], 1.0 / 24.0)
        east = np.array([-1.0, 0.0, 0.0])
        table = (hours, np.outer((hours - rl.EPOCH) * 0.0165, east))
        ra, dec = wcs.all_pix2world([[column, 42.0]], 0)[0]
        row = {"ra_deg": str(ra), "dec_deg": str(dec), "distance_au": str(distance), "shift_x": "0", "shift_y": "0"}
        geometry = rl.Geometry(wcs, times, table, row)
        backwards = rl.Geometry(wcs, times[0] + times[-1] - times[::-1], table, row)
        still = geometry.positions(distance, np.zeros((1, 3)), times, geometry.tess)[0]
        row["shift_x"], row["shift_y"] = (f"{sign * v:.0f}" for v in still[-1] - still[0])
        yy, xx = np.indices((rl.TILE, rl.TILE))
        residual = noise((len(times), rl.TILE, rl.TILE))
        for t, (x, y) in enumerate(still):
            residual[t] += amplitude * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / 2.0)
        kernel = np.exp(-(np.arange(-5, 6)[:, None] ** 2 + np.arange(-5, 6)[None] ** 2) / 2.0)
        # The engine's own seed of the null's track sample.
        from blind_search_ccd import NULL_TRACK_SEED

        pool = geometry.shifts([distance, 1.1 * distance])[0]
        images, nulls = [], []
        for cube in (residual, residual[::-1].copy()):
            f, w = matched_filter(cube, np.ones_like(cube), kernel)
            images.append((score_images(f, w), w, f))
            nulls.append(rl.null_maps(images[-1][0], w, pool, NULL_TRACK_SEED, huber_kappa()))
        return rl.read_row(row, (geometry, backwards), (images[0], images[1]), (nulls[0], nulls[1]), huber_kappa())[0]

    def test_the_source_stands_above_every_control(self) -> None:
        found = self.scene(1.0)
        controls = rl.controls_of(found)
        self.assertGreaterEqual(len(controls), 4)
        self.assertEqual(rl.level(found["score"], controls)[0], 0)
        self.assertGreater(found["score"], max(controls) + 3.0)
        self.assertLess(found["published_shift_misfit_px"], 1.5)

    def test_both_time_axes_give_controls_and_the_sign_is_read(self) -> None:
        found = self.scene(1.0, sign=-1)
        self.assertEqual(found["published_shift_sign"], -1)
        names = [c["direction"] for c in found["controls"]]
        self.assertEqual(names.count("reverse"), names.count("forward") + 1)
        self.assertEqual(found["translate_rule"], "reference")

    def test_a_small_family_takes_the_family_translate_rule(self) -> None:
        self.assertEqual(self.scene(0.0, distance=200.0, column=52.0)["translate_rule"], "family")

    def test_without_the_source_the_score_does_not_stand_out(self) -> None:
        found = self.scene(0.0)
        self.assertLess(found["score"], 6.0)


def planted(displacement: np.ndarray, amplitude: float, place: np.ndarray) -> tuple[Any, np.ndarray]:
    """Score images on both time axes of a noise cube with a Gaussian source on a straight track through the place."""
    times = np.concatenate([np.linspace(1816.1, 1824.0, 20), np.linspace(1827.0, 1841.0, 28)])
    kernel = np.exp(-(np.arange(-5, 6)[:, None] ** 2 + np.arange(-5, 6)[None] ** 2) / 2.0)
    yy, xx = np.indices((rl.TILE, rl.TILE))
    residual = noise((len(times), rl.TILE, rl.TILE))
    for t, moment in enumerate(times):
        x, y = place + displacement * (moment - rl.EPOCH) / (rl.EPOCH - times[0])
        residual[t] += amplitude * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / 2.0)
    images = []
    for cube in (residual, residual[::-1].copy()):
        f, w = matched_filter(cube, np.ones_like(cube), kernel)
        images.append((score_images(f, w), w, f))
    return (images[0], images[1]), times


class SecondRead(unittest.TestCase):
    def test_a_straight_mover_is_read_by_its_family_and_not_by_the_opposite_one(self) -> None:
        shift = np.array([14.0, 0.0])
        place = np.array([42.0, 42.0])
        images, times = planted(shift, 1.0, place)
        matched = rl.read_family(place, times, shift, images, huber_kappa())[0]
        opposite = rl.read_family(place, times, -shift, images, huber_kappa())[0]
        self.assertTrue(matched["read"] and opposite["read"])
        values = rl.controls_of(matched)
        self.assertEqual(rl.level(matched["score"], values)[0], 0)
        self.assertGreater(matched["score"], opposite["score"] + 3.0)
        names = [c["direction"] for c in matched["controls"]]
        self.assertEqual(names.count("reverse"), names.count("forward") + 1)

    def test_a_member_that_fails_at_one_position_is_dropped_at_all(self) -> None:
        shift = np.array([30.0, 0.0])
        place = np.array([66.0, 45.0])
        images, times = planted(shift, 0.0, place)
        record, keep = rl.read_family(place, times, shift, images, huber_kappa())
        members, offsets = keep["members"], keep["offsets"]
        self.assertGreater(len(offsets), 0)
        self.assertLess(record["members"], record["members_at_place"])
        self.assertLess(record["members_at_place"], record["total"])
        rates, pixels = np.nonzero(members)
        for axis, family in zip((times, rl.reversed_axis(times)), keep["axis_families"], strict=True):
            np.testing.assert_array_equal(family, rl.straight_tracks(axis, shift + np.array(rl.RATES, float)))
            for offset in [(0, 0), *offsets]:
                stacked = family[rates] + (keep["pixels"][pixels] + np.array(offset))[:, None, :]
                self.assertTrue((stacked >= 12).all() and (stacked <= 71).all())

    def test_a_track_that_leaves_the_tile_is_not_read(self) -> None:
        shift = np.array([40.0, 0.0])
        place = np.array([22.0, 42.0])
        images, times = planted(shift, 0.0, place)
        record = rl.read_family(place, times, shift, images, huber_kappa())[0]
        self.assertEqual((record["read"], record["members"], record["translates"]), (False, 0, []))

    def test_the_nearest_passing_member_replaces_an_exact_track_that_fails(self) -> None:
        shift = np.array([30.0, 0.0])
        place = np.array([69.6, 45.0])
        images, times = planted(shift, 0.0, place)
        self.assertFalse(rl.read_family(place, times, shift, images, huber_kappa())[0]["read"])
        record = rl.read_family(place, times, shift, images, huber_kappa(), fallback=True)[0]
        self.assertTrue(record["read"])
        self.assertEqual(record["reference_rate"], [0, 0])
        self.assertLess(record["reference_pixel"][0], 70)
        inside = rl.read_family(np.array([42.0, 42.0]), times, shift, images, huber_kappa(), fallback=True)[0]
        self.assertEqual((inside["reference_rate"], inside["reference_pixel"]), ([0, 0], [42, 42]))

    def test_the_reversed_axis_mirrors_the_times_between_the_first_and_the_last(self) -> None:
        np.testing.assert_array_equal(rl.reversed_axis(np.array([1.0, 2.0, 10.0])), [1.0, 9.0, 10.0])

    def test_straight_tracks_move_by_the_displacement_up_to_the_epoch(self) -> None:
        times = np.array([rl.EPOCH - 20.0, rl.EPOCH - 10.0, rl.EPOCH, rl.EPOCH + 2.0])
        found = rl.straight_tracks(times, np.array([[30.0, -10.0]]))[0]
        np.testing.assert_array_equal(found, [[-30, 10], [-15, 5], [0, 0], [3, -1]])

    def test_the_tile_bounded_null_pools_the_real_pixels_alone(self) -> None:
        u = 2.0 * noise((4, 20, 24)) + 1.0
        w = np.ones_like(u)
        tracks = np.zeros((1, 4, 2), int)
        mean, scale = rl.second_null((u, w, u), tracks, 1.0)
        robust = u.sum(0) / 2.0
        # NULL_RADIUS exceeds the tile, so every pixel pools the whole tile once.
        np.testing.assert_allclose(mean, robust.mean())
        np.testing.assert_allclose(scale, robust.std())
        self.assertAlmostEqual(float(robust.std()), 2.0, delta=0.2)
        other = rl.box_null(robust, robust * robust, np.ones_like(robust))
        for a, b in zip((mean, scale), other, strict=True):
            np.testing.assert_allclose(a, b)

    def test_box_null_clips_the_box_to_the_image(self) -> None:
        image = noise((130, 140))
        mean, scale = rl.box_null(image, image * image, np.ones_like(image))
        for y, x in ((0, 0), (65, 70), (129, 3)):
            box = image[max(y - 50, 0) : y + 51, max(x - 50, 0) : x + 51]
            self.assertAlmostEqual(mean[y, x], box.mean())
            self.assertAlmostEqual(scale[y, x], box.std())

    def test_direct_flux_returns_the_planted_flux_of_each_orbit(self) -> None:
        kernel = np.exp(-(np.arange(-5, 6)[:, None] ** 2 + np.arange(-5, 6)[None] ** 2) / 2.0)
        total = float(kernel.sum())
        cube = np.zeros((6, 30, 30))
        track = np.stack([np.arange(6), np.zeros(6, int)], 1)
        for t in range(6):
            amplitude = (2.0 if t < 3 else 4.0) / total
            cube[t, 10:21, 5 + t : 16 + t] += amplitude * kernel
        f, w = matched_filter(cube, np.ones_like(cube), kernel)
        found = rl.direct_flux(f, w, track, np.array([10, 15]), 3, total)
        for name, flux, bins in (("orbit1", 2.0, 3), ("orbit2", 4.0, 3), ("all", 3.0, 6)):
            value = found[name]
            self.assertIsNotNone(value)
            np.testing.assert_allclose(np.asarray(value), [flux, total / math.sqrt(bins * float((kernel**2).sum()))])


@pytest.mark.audit
class RetainedTables(unittest.TestCase):
    def test_every_table_recomputes_from_the_score_files(self) -> None:
        out = rl.HERE / "tables"
        self.assertEqual(len(list((out / "scores").glob("*.json"))), 11)
        for name, text in rl.tables(out).items():
            self.assertEqual((out / name).read_text(), text, name)


@pytest.mark.audit
class RetainedSecondTables(unittest.TestCase):
    def test_the_second_and_control_tables_recompute_from_their_score_files(self) -> None:
        out = rl.HERE / "tables"
        for folder, found in (("second", rl.second_tables(out)), ("control", rl.control_tables(out))):
            for name, text in found.items():
                self.assertEqual((out / folder / name).read_text(), text, name)

    def test_a_missing_second_score_file_fails_the_check(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "tables"
            shutil.copytree(rl.HERE / "tables", out)
            rl.table(out, check=True)
            (out / "second" / "scores" / "07.json").unlink()
            with self.assertRaisesRegex(SystemExit, "second score files cover"):
                rl.table(out, check=True)


@pytest.mark.audit
class ControlInputs(unittest.TestCase):
    """table --check refuses a copy whose control score files break a property the tables do not recompute."""

    def tampered(self, name: str, change: Callable[[Path, dict[str, Any]], None], whole: bool = False) -> None:
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "tables"
            if whole:
                shutil.copytree(rl.HERE / "tables", out, ignore=shutil.ignore_patterns("second"))
            else:
                shutil.copytree(rl.HERE / "tables" / "control", out / "control")
                shutil.copy(rl.HERE / "tables" / "plan.tsv", out)
            rl.check_control_inputs(out)
            path = out / "control" / name
            result = json.loads(path.read_text())
            change(path, result)
            if path.exists():
                path.write_text(json.dumps(result, indent=1) + "\n")
            if whole:
                rl.table(out, check=True)
            else:
                rl.check_control_inputs(out)

    def test_the_check_of_the_tables_reads_the_control_files(self) -> None:
        def vectors(path: Path, result: dict[str, Any]) -> None:
            result["vectors_sha256"] = "0" * 64

        with self.assertRaisesRegex(SystemExit, "control wd81-142.json: other spacecraft vectors"):
            self.tampered("wd81-142.json", vectors, whole=True)

    def test_every_tampered_control_file_fails(self) -> None:
        def vectors(path: Path, result: dict[str, Any]) -> None:
            result["vectors_sha256"] = "0" * 64

        def flux(path: Path, result: dict[str, Any]) -> None:
            result["flux_e_s"] *= 1.0 + 1e-9

        def null(path: Path, result: dict[str, Any]) -> None:
            result["null_check"][0]["largest_difference"] = 2.0 * rl.NULL_BOUND

        def family_null(path: Path, result: dict[str, Any]) -> None:
            result["families"]["matched"]["null_check"][1]["mask_differs"] = 1

        def unchecked(path: Path, result: dict[str, Any]) -> None:
            result["families"]["matched"]["null_check"] = []

        def placed(path: Path, result: dict[str, Any]) -> None:
            result["injected"][0]["bins_placed"] = 0

        def missing(path: Path, result: dict[str, Any]) -> None:
            path.unlink()

        def added(path: Path, result: dict[str, Any]) -> None:
            (path.parent / "wd81-204.json").write_text(json.dumps(result))

        changes = [
            ("wd81-142.json", "vectors", vectors),
            ("second-wd81-142.json", "vectors", vectors),
            ("wd81.json", "flux_e_s", flux),
            ("wd81-142.json", "null maps", null),
            ("second-wd81-142.json", "null maps", family_null),
            ("second-wd81-142.json", "unchecked", unchecked),
            ("wd81-142.json", "placed no bin", placed),
            ("second-wd81-142.json", "placed no bin", placed),
            ("wd81.json", "control score files are", missing),
            ("wd81-142.json", "control score files are", added),
        ]
        for name, message, change in changes:
            with self.subTest(name=name, message=message), self.assertRaisesRegex(SystemExit, message):
                self.tampered(name, change)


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

    def test_a_missing_score_is_not_recovered_and_a_tie_is_not_above(self) -> None:
        controls = [{"direction": "reverse", "offset": [0, 0], "score": 2.0}]
        injected = [{"offset": [0, 8], "score": 5.0}, {"offset": [0, -8], "score": None}]
        self.assertEqual(rl.reach_of({"primary": {"controls": controls}, "injected": injected})[0], 0.5)
        injected = [{"offset": [0, 8], "score": 2.0}]
        self.assertEqual(rl.reach_of({"primary": {"controls": controls}, "injected": injected})[0], 0.0)


@pytest.mark.audit
class Inputs(unittest.TestCase):
    """table --check refuses a copy of the retained tables whose score files or plan break a property."""

    def tampered(self, change: Callable[[Path, dict[str, Any]], None] | None) -> None:
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "tables"
            shutil.copytree(rl.HERE / "tables", out, ignore=shutil.ignore_patterns("second"))
            if change is not None:
                path = out / "scores" / "07.json"
                result = json.loads(path.read_text())
                change(out, result)
                if path.exists():
                    path.write_text(json.dumps(result, indent=1) + "\n")
            rl.table(out, check=True)

    def test_the_untouched_copy_passes(self) -> None:
        self.tampered(None)

    def test_every_tampered_copy_fails(self) -> None:
        def missing(out: Path, result: dict[str, Any]) -> None:
            (out / "scores" / "07.json").unlink()

        def flux(out: Path, result: dict[str, Any]) -> None:
            result["flux_e_s"] *= 1.0 + 1e-9

        def difference(out: Path, result: dict[str, Any]) -> None:
            result["null_check"][0]["largest_difference"] = 2.0 * rl.NULL_BOUND

        def mask(out: Path, result: dict[str, Any]) -> None:
            result["null_check"][1]["mask_differs"] = 1

        def science(out: Path, result: dict[str, Any]) -> None:
            result["tile"]["pixels_off_science"] = 1

        def placed(out: Path, result: dict[str, Any]) -> None:
            result["injected"][0]["bins_placed"] = 0

        def uncovered(out: Path, result: dict[str, Any]) -> None:
            result["primary"]["members_uncovered"] = [0, 1]

        def vectors(out: Path, result: dict[str, Any]) -> None:
            result["vectors_sha256"] = "0" * 64

        def score(out: Path, result: dict[str, Any]) -> None:
            result["primary"]["score"] += 1.0

        changes = {
            "differs from its recomputation": score,
            "score files cover": missing,
            "flux_e_s": flux,
            "null maps": difference,
            "null maps differ": mask,
            "science": science,
            "placed no bin": placed,
            "without coverage": uncovered,
            "vectors": vectors,
        }
        for message, change in changes.items():
            with self.subTest(message), self.assertRaisesRegex(SystemExit, message):
                self.tampered(change)


class Tile(unittest.TestCase):
    """read_tile refuses a tile that holds nothing to read."""

    def write(self, folder: str, flux: float, column: int, quality: int = 0) -> Path:
        primary = fits.PrimaryHDU()
        primary.header.update({"SECTOR": 19, "CAMERA": 3, "CCD": 2})
        n = 48
        cube = np.full((n, rl.TILE, rl.TILE), flux, np.float32)
        table = fits.BinTableHDU.from_columns(
            [
                fits.Column("TIME", "D", array=np.linspace(1816.0, 1822.0, n)),
                fits.Column("QUALITY", "J", array=np.full(n, quality)),
                fits.Column("FLUX", f"{rl.TILE**2}E", dim=f"({rl.TILE},{rl.TILE})", array=cube),
            ]
        )
        for axis, value in ((1, column), (2, 100)):
            table.header.update({f"{axis}CDL5P": 1.0, f"{axis}CRV5P": value, f"{axis}CRP5P": 1})
        aperture = fits.ImageHDU(np.zeros((rl.TILE, rl.TILE), np.int32))
        buffer = BytesIO()
        fits.HDUList([primary, table, aperture]).writeto(buffer)
        path = Path(folder) / "tile.zip"
        with zipfile.ZipFile(path, "w") as z:
            z.writestr("tile.fits", buffer.getvalue())
        return path

    def test_the_tile_that_reads_and_the_three_that_are_refused(self) -> None:
        cases = (
            (100.0, 1000, 0, None),
            (90000.0, 1000, 0, "no unmasked pixel"),
            (100.0, 2100, 0, "no science pixel"),
            (100.0, 1000, 1, "no usable frame"),
        )
        for flux, column, quality, refusal in cases:
            with self.subTest(refusal=refusal), tempfile.TemporaryDirectory() as folder:
                path = self.write(folder, flux, column, quality)
                if refusal is None:
                    self.assertEqual(rl.read_tile(path, 3, 2)[2]["pixels_off_science"], 0)
                else:
                    with self.assertRaisesRegex(ValueError, refusal):
                        rl.read_tile(path, 3, 2)


class PublishedShiftDirection(unittest.TestCase):
    times = np.linspace(1816.1, 1841.0, 194)

    def test_a_square_centered_on_the_place_holds_both_directions_and_the_midpoint_tile_one(self) -> None:
        shift = np.array([36.0, 0.0])
        side = 140
        centered = psd.room(np.array([70.0, 70.0]), self.times, shift, side)
        for name in psd.SIGNS:
            members, at_place, translates = centered[name]
            self.assertEqual((members, at_place), (13 * len(rl.RATES), 13 * len(rl.RATES)))
            self.assertGreaterEqual(translates, psd.TRANSLATES)
        # An 84 px tile centered on the midpoint of the mirror motion: the place lies half the shift from its center.
        tile = psd.room(np.array([42.0 - 18.0, 42.0]), self.times, shift, rl.TILE)
        self.assertGreater(tile["mirror"][2], 0)
        self.assertEqual(tile["printed"][2], 0)
        self.assertLess(tile["printed"][1], tile["mirror"][1])

    def test_a_side_too_small_for_the_family_keeps_fewer_members_at_the_place(self) -> None:
        small = psd.room(np.array([60.0, 60.0]), self.times, np.array([42.0, 3.0]), 120)
        self.assertTrue(all(at_place < members for members, at_place, _ in small.values()))

    def record(self, score: float, sign: int) -> dict[str, Any]:
        controls = [
            {"direction": d, "offset": [0, 8 * k], "score": 2.0 + 0.1 * k}
            for d in ("forward", "reverse")
            for k in range(0 if d == "reverse" else 1, 4)
        ]
        return {
            "read": True,
            "total": 1485,
            "members": 1400,
            "score": score,
            "best_rate": [0, 0],
            "controls": controls,
            "sign": sign,
        }

    def result(self, number: int, direction: str, score: float, twin: float) -> dict[str, Any]:
        sign = psd.SIGNS[direction]
        injected = [
            {"offset": [0, 8 * k], "factor": f, "score": 5.0, "exact_score": 5.0}
            for k in range(1, 4)
            for f in rl.FACTORS
        ]
        return {
            "number": number,
            "direction": direction,
            "seconds": 12.3,
            "injected": injected,
            "families": {"matched": self.record(score, sign), "opposite": self.record(twin, -sign)},
        }

    def test_the_table_gives_each_direction_its_run_and_the_other_runs_score_of_the_same_tracks(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            scores = Path(folder) / "direction" / "scores"
            scores.mkdir(parents=True)
            (scores / "08-printed.json").write_text(json.dumps(self.result(8, "printed", 3.1, 1.9)))
            (scores / "08-mirror.json").write_text(json.dumps(self.result(8, "mirror", 1.9, 3.1)))
            (scores / "09-printed.json").write_text(json.dumps(self.result(9, "printed", 2.25, 2.2)))
            lines = [line.split("\t") for line in psd.direction_table(Path(folder)).splitlines()]
            self.assertEqual(tuple(lines[0]), psd.DIRECTION_COLUMNS)
            rows = [dict(zip(lines[0], line, strict=True)) for line in lines[1:]]
            self.assertEqual(
                [(r["number"], r["direction"]) for r in rows], [("8", "mirror"), ("8", "printed"), ("9", "printed")]
            )
            self.assertEqual([r["sign"] for r in rows], ["-1", "1", "1"])
            self.assertEqual([r["other_run_score"] for r in rows], ["1.900", "3.100", "-"])
            self.assertEqual([r["verdict"] for r in rows], ["contradicts", "confirms", "undecided"])
            self.assertEqual(rows[0]["members_kept"], "1400")
            unread = self.result(10, "printed", 2.0, 2.0)
            unread["families"]["matched"]["read"] = False
            (scores / "10-printed.json").write_text(json.dumps(unread))
            with self.assertRaisesRegex(SystemExit, "not read"):
                psd.direction_table(Path(folder))

    def test_a_candidate_of_another_ccd_and_a_field_of_another_ccd_are_refused(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            header = "number\tcamera\tccd\tbaseline\n"
            (out / "published.tsv").write_text(header + "8\t3\t2\tpoly\n14\t3\t3\tpoly\n")
            self.assertEqual(psd.row_of(out, 8)["ccd"], "2")
            with self.assertRaisesRegex(SystemExit, "not on camera 3 CCD 2"):
                psd.row_of(out, 14)
            (out / "field.json").write_text(json.dumps({"sector": 19, "camera": 1, "ccd": 4}))
            with self.assertRaisesRegex(SystemExit, "not the binned field"):
                psd.frame_of(out)


@pytest.mark.audit
class RetainedDirectionTable(unittest.TestCase):
    def test_the_direction_table_recomputes_from_its_twelve_score_files(self) -> None:
        out = rl.HERE / "tables"
        self.assertEqual(len(list((out / "direction" / "scores").glob("*.json"))), 2 * len(psd.NUMBERS))
        psd.check_direction_inputs(out)
        self.assertEqual((out / "direction" / "direction.tsv").read_text(), psd.direction_table(out))

    def test_a_copy_that_lacks_a_run_or_changes_its_square_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "tables"
            shutil.copytree(rl.HERE / "tables", out)
            path = out / "direction" / "scores" / "13-mirror.json"
            result = json.loads(path.read_text())
            path.write_text(json.dumps(dict(result, size=result["size"] + 2)))
            with self.assertRaisesRegex(SystemExit, "another square"):
                psd.check_direction_inputs(out)
            path.write_text(json.dumps(dict(result, direction="printed")))
            with self.assertRaisesRegex(SystemExit, "holds candidate 13 printed"):
                psd.check_direction_inputs(out)
            path.unlink()
            with self.assertRaisesRegex(SystemExit, "direction score files are"):
                psd.check_direction_inputs(out)

    def test_every_tampered_field_of_a_score_file_is_refused(self) -> None:
        def corner(result: dict[str, Any]) -> None:
            result["corner"][0] += 1

        def field(result: dict[str, Any]) -> None:
            result["field"]["ccd"] = 3

        def vectors(result: dict[str, Any]) -> None:
            result["vectors_sha256"] = "0" * 64

        def flux(result: dict[str, Any]) -> None:
            result["flux_e_s"] *= 1.0 + 1e-9

        def sign(result: dict[str, Any]) -> None:
            result["families"]["matched"]["sign"] *= -1

        def null(result: dict[str, Any]) -> None:
            result["families"]["opposite"]["null_check"][1]["mask_differs"] = 1

        def placed(result: dict[str, Any]) -> None:
            result["injected"][-1]["bins_placed"] = 0

        changes = {
            "another square": corner,
            "another field": field,
            "other spacecraft vectors": vectors,
            "flux_e_s differs": flux,
            "another sign": sign,
            "null maps differ": null,
            "placed no bin": placed,
        }
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "tables"
            shutil.copytree(rl.HERE / "tables", out)
            path = out / "direction" / "scores" / "13-mirror.json"
            text = path.read_text()
            for message, change in changes.items():
                result = json.loads(text)
                change(result)
                path.write_text(json.dumps(result))
                with self.subTest(message), self.assertRaisesRegex(SystemExit, message):
                    psd.check_direction_inputs(out)
            path.write_text(text)
            psd.check_direction_inputs(out)
            # Twelve files under other names than the record's are not the record's twelve.
            path.rename(path.with_name("14-mirror.json"))
            with self.assertRaisesRegex(SystemExit, "direction score files are"):
                psd.check_direction_inputs(out)


if __name__ == "__main__":
    unittest.main()
