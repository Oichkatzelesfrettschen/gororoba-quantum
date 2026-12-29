"""Tests of the driver of the place stacks: what it computes once, what it withholds and how far it prepares ahead."""

from __future__ import annotations

import io
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import numpy as np
from astropy.io import fits

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model"))

import ztf_second_stage_stack as zs  # noqa: E402


class Now:
    """An executor that runs a task when it is submitted and counts the results not yet taken."""

    open = most = 0

    def __init__(self, *_: object, **__: object) -> None: ...

    def __enter__(self) -> Now:
        return self

    def __exit__(self, *_: object) -> None: ...

    def submit(self, function: object, task: tuple[zs.Job, Path, object]) -> SimpleNamespace:
        Now.open += 1
        Now.most = max(Now.most, Now.open)
        zs.maps_of(task[0], task[1]).touch()

        def result() -> tuple[float, list[object]]:
            Now.open -= 1
            return 0.0, [task[0]]

        return SimpleNamespace(result=result)


class Driver(unittest.TestCase):
    def test_a_set_of_times_is_computed_once_and_another_set_again(self) -> None:
        plain = mock.Mock(side_effect=lambda t: t * 2.0)
        cached = zs.once_a_time(plain)
        first = [cached(np.array(t)) for t in ([1.0, 2.0], [1.0, 2.0], [1.0, 3.0], [[1.0, 2.0]])]
        self.assertEqual(plain.call_count, 3)
        self.assertEqual([f.tolist() for f in first], [[2.0, 4.0], [2.0, 4.0], [2.0, 6.0], [[2.0, 4.0]]])
        with self.assertRaises(ValueError):
            first[0][0] = 9.0

    def test_the_family_has_the_orbits_and_paths_of_the_stack_from_refits_made_once(self) -> None:
        class Place(zs.stack.Geometry):
            def __init__(self, work: str) -> None:
                self.field, self.work, self.near, self.far, self.step = "place", work, 30.0, 40.0, 0.5

            def ground(self, state: object, times: np.ndarray, _: bool = False) -> np.ndarray:
                distance, tilt = np.moveaxis(np.asarray(state), -1, 0)
                bend = (40.0 / distance + tilt)[..., None]
                return np.stack([bend * times, 0.01 * bend * (times - 1828.0) ** 2], -1)

        times = np.linspace(1780.0, 1876.0, 15)
        refits = mock.Mock(side_effect=lambda tasks: [[(d, f) for f in (0.0, 0.02, 0.9)] for _, d in tasks])
        with mock.patch.object(zs.parallel, "ordered_map", lambda _, tasks, **__: refits(tasks)):
            plain = zs.stack.Geometry.family(Place("a"), times)
            with zs.once():
                for _ in range(2):
                    found = Place("a").family(times)
                    self.assertEqual(found[:2], plain[:2])
                    np.testing.assert_array_equal(found[2], plain[2])
                self.assertEqual(refits.call_count, 2)
                Place("b").family(times)
                self.assertEqual(refits.call_count, 3)
            self.assertEqual(zs.REFITS, {})
        self.assertTrue(1 < len(plain[1]) < len(plain[0]))

    def test_a_table_of_orbits_has_the_path_of_each_orbit_to_the_bit(self) -> None:
        geo = zs.stack.Geometry.__new__(zs.stack.Geometry)
        geo.n0, geo.east = np.array([0.6, 0.64, 0.48]), np.array([-0.7298, 0.6837, 0.0])
        geo.n0 /= np.linalg.norm(geo.n0)
        geo.north, geo.tess0 = np.cross(geo.n0, geo.east), np.array([0.31, 0.87, 0.37])
        times = np.linspace(1779.0, 1878.0, 61)
        observer = np.stack([np.cos(times / 58.0), np.sin(times / 58.0), 0.4 * np.sin(times / 58.0)], -1)
        k = np.arange(80)
        waves = [np.sin(1.3 * k) * s for s in (9.0, 7.0, 3e-3, 2e-3)]
        states = np.stack([*waves, 30.0 + 1.1 * k, 4e-4 * np.cos(k)], -1)
        many = zs.path(geo, states, times, observer)
        for one, state in zip(many, states, strict=True):
            np.testing.assert_array_equal(one, zs.stack.Geometry.path(geo, state, times, observer))
            np.testing.assert_array_equal(one, zs.path(geo, state, times, observer))

    def test_the_noise_map_has_the_bits_of_the_stack(self) -> None:
        y, x = np.mgrid[:200, :171]
        data = np.sin(1.7 * x + 0.2 * y) * (3.0 + np.cos(0.31 * y))
        data[:40], data[70:90, 60:75], data[100:101, ::3] = np.nan, np.nan, np.nan
        for ours, theirs in zip(zs.noise_map(data), zs.stack.noise_map(data), strict=True):
            np.testing.assert_array_equal(ours, theirs)

    def test_masked_pixels_decoded_as_data_are_found_again(self) -> None:
        y, x = np.mgrid[:80, :90]
        true = (40.0 * np.sin(1.3 * x) * np.cos(0.7 * y)).astype(np.float32)
        true[:9], true[30:33, 40:44], true[70, 5] = np.nan, np.nan, np.nan
        buffer = io.BytesIO()
        fits.HDUList(
            [fits.PrimaryHDU(), fits.CompImageHDU(true, quantize_level=-0.5, quantize_method=1, tile_shape=(80, 90))]
        ).writeto(buffer)
        buffer.seek(0)
        with fits.open(buffer, disable_image_compression=True) as raw:
            # with another null integer in the header the masked pixels decode as the cutout service decodes them
            for holder in (raw[1].header, raw[1].columns):
                if isinstance(holder, fits.Header) and "ZBLANK" in holder:
                    holder["ZBLANK"] = 2147483647
            wrong = io.BytesIO()
            raw.writeto(wrong)
        wrong.seek(0)
        with fits.open(wrong) as hdus:
            read = np.array(hdus[1].data)
        self.assertTrue(np.isfinite(read).all())
        np.testing.assert_array_equal(np.isnan(zs.without_fill(read)), np.isnan(true))

    def test_an_image_without_masked_pixels_or_with_nan_is_left_alone(self) -> None:
        whole = np.linspace(-50.0, 50.0, 900).reshape(30, 30)
        self.assertIs(zs.without_fill(whole), whole)
        quadrant = np.where(whole < -40.0, np.nan, whole)
        quadrant[29, 29] = -900.0
        self.assertIs(zs.without_fill(quadrant), quadrant)

    def test_the_band_is_found_at_its_width_and_gap_and_an_image_of_the_band_alone_is_all_masked(self) -> None:
        dither = 0.5 * np.modf(np.arange(900).reshape(30, 30) * 0.618)[0]
        sky = 20.0 * np.sin(np.arange(900).reshape(30, 30))
        band = np.zeros((30, 30), bool)
        band[:12] = True
        for gap, found in ((4.5, True), (4.0, False)):
            image = np.where(band, sky[~band].min() - gap - 0.5 + dither, sky)
            masked = np.isnan(zs.without_fill(image))
            np.testing.assert_array_equal(masked, band if found else np.zeros_like(band))
        self.assertTrue(np.isnan(zs.without_fill(dither - 900.0)).all())

    def test_the_target_grid_holds_its_disc_and_keeps_the_rounding_of_the_whole_one(self) -> None:
        self.assertEqual((zs.stack.HALF - zs.HOME) % (2 * zs.stack.COARSE), 0)
        self.assertGreaterEqual(zs.HOME, zs.stack.RADIUS + 12)

    def test_the_stage_withholds_the_place_and_restores_the_stack(self) -> None:
        before = (zs.stack.scan, zs.stack.all_maps, zs.stack.MEASURED, zs.stack.BLIND)
        with tempfile.TemporaryDirectory() as folder, zs.stage(None, Path(folder)):
            self.assertIn("place", zs.stack.BLIND)
            self.assertIn("place", zs.stack.MEASURED)
            self.assertIs(zs.stack.scan, zs.scan)
        self.assertFalse(zs.options().unblind or zs.options(21.4).unblind)
        self.assertEqual((zs.stack.scan, zs.stack.all_maps, zs.stack.MEASURED, zs.stack.BLIND), before)

    def test_the_maps_of_a_job_go_with_their_shared_memory(self) -> None:
        with tempfile.TemporaryDirectory() as name, mock.patch.object(zs, "SHARED", Path(name) / "shm"):
            maps = zs.maps_of(("ccd3-001", 21.4), Path(name))
            maps.parent.mkdir()
            for shared in (False, True):
                if shared:
                    zs.SHARED.mkdir()
                zs.in_memory(maps)
                maps.write_bytes(b"maps")
                self.assertEqual(maps.is_symlink(), shared)
                zs.drop(maps)
                self.assertEqual([p.name for p in Path(name).rglob("*maps*")], [])

    def test_the_preparer_stays_one_job_ahead_and_leaves_no_maps(self) -> None:
        labels = [f"ccd3-{k:03d}" for k in range(1, 5)]
        jobs: list[zs.Job] = [(label, m) for label in labels for m in (None, 21.4)]
        with tempfile.TemporaryDirectory() as name:
            store = Path(name)
            for label in labels:
                (store / label).mkdir()
            done = [jobs[2], jobs[5]]
            for job in done:
                zs.output(job, store).touch()
            searched: list[zs.Job] = []

            def search(job: zs.Job, _: object, __: object, refits: list[object]) -> float:
                self.assertEqual(refits, [job])
                self.assertTrue(zs.maps_of(job, store).exists())
                searched.append(job)
                return 0.0

            with (
                mock.patch.object(zs.concurrent.futures, "ProcessPoolExecutor", Now),
                mock.patch.object(zs, "search", search),
            ):
                zs.search_stage(jobs, store, {})
            self.assertEqual(searched, [job for job in jobs if job not in done])
            self.assertEqual(list(store.glob("*/*-maps.npz")), [])
        self.assertEqual((Now.open, Now.most), (0, 1))


if __name__ == "__main__":
    unittest.main()
