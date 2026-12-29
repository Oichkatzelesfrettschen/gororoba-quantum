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

        def result() -> float:
            Now.open -= 1
            return 0.0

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

    def test_a_family_is_computed_once_for_each_geometry_and_set_of_times(self) -> None:
        plain = mock.Mock(side_effect=lambda *a: a)
        family = zs.family_once(plain)
        one, other, times = object(), object(), np.array([1.0, 2.0])
        for geo, reverse in ((one, False), (one, False), (one, True), (other, False)):
            self.assertIs(family(geo, times, reverse)[0], geo)
        family(one, times + 1.0)
        self.assertEqual(plain.call_count, 4)

    def test_a_freed_geometry_never_lends_its_family_to_the_next(self) -> None:
        class Place:
            pass

        family = zs.family_once(lambda *_: [])
        # each place is freed before the next is made, so CPython gives most of them one id
        found = [family(Place(), np.array([1.0])) for _ in range(50)]
        self.assertEqual(len({id(f) for f in found}), 50)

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
        self.assertIs(zs.without_fill(np.zeros((4, 4))).any(), np.False_)
        quadrant = np.where(whole < -40.0, np.nan, whole)
        quadrant[29, 29] = -900.0
        self.assertIs(zs.without_fill(quadrant), quadrant)

    def test_the_stage_withholds_the_place_and_restores_the_stack(self) -> None:
        before = (zs.stack.scan, zs.stack.all_maps, zs.stack.MEASURED, zs.stack.BLIND)
        with tempfile.TemporaryDirectory() as folder, zs.stage(None, Path(folder)):
            self.assertIn("place", zs.stack.BLIND)
            self.assertIn("place", zs.stack.MEASURED)
            self.assertIs(zs.stack.scan, zs.scan)
        self.assertFalse(zs.options().unblind or zs.options(21.4).unblind)
        self.assertEqual((zs.stack.scan, zs.stack.all_maps, zs.stack.MEASURED, zs.stack.BLIND), before)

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

            def search(job: zs.Job, *_: object) -> float:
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
