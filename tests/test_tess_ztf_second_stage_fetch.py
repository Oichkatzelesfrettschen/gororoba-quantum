"""Tests of the cutout fetcher: the ceiling, the manifest that resumes a store, absent files and the size by date."""

from __future__ import annotations

import fcntl
import http.client
import sys
import tempfile
import unittest
import urllib.error
from email.message import Message
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model"))

import ztf_second_stage_fetch as zf  # noqa: E402

FITS = b"SIMPLE  =" + b" " * 91


class Fetch(unittest.TestCase):
    def setUp(self) -> None:
        held = tempfile.TemporaryDirectory()
        self.addCleanup(held.cleanup)
        self.store = Path(held.name)

    def one(self, budget: zf.Budget, name: str, most: int = 100) -> str:
        return zf.fetch_one((budget, self.store, "ccd3-001", (name, f"https://example.invalid/{name}", most)))

    def test_no_request_starts_that_could_pass_the_ceiling(self) -> None:
        budget = zf.Budget(self.store / "manifest.tsv", ceiling=250)
        with mock.patch.object(zf.stack, "get", return_value=FITS) as get:
            self.assertEqual([self.one(budget, n) for n in "ab"], ["new", "new"])
            with self.assertRaises(SystemExit):
                self.one(budget, "c")
        self.assertEqual((get.call_count, budget.spent), (2, 200))

    def test_a_second_run_counts_what_is_held_and_asks_for_nothing(self) -> None:
        with mock.patch.object(zf.stack, "get", return_value=FITS):
            self.one(zf.Budget(self.store / "manifest.tsv"), "a")
        again = zf.Budget(self.store / "manifest.tsv")
        with mock.patch.object(zf.stack, "get") as get:
            self.assertEqual(self.one(again, "a"), "held")
        self.assertEqual((get.call_count, again.spent), (0, 100))

    def test_an_absent_file_is_recorded_and_a_wrong_answer_ends_the_run(self) -> None:
        budget = zf.Budget(self.store / "manifest.tsv")
        gone = urllib.error.HTTPError("", 404, "", Message(), None)
        self.addCleanup(gone.close)
        with mock.patch.object(zf.stack, "get", side_effect=gone):
            self.assertEqual(self.one(budget, "a"), "absent")
        self.assertEqual(zf.Budget(self.store / "manifest.tsv").known["ccd3-001/a"]["bytes"], "0")
        for body in (b"<html>", FITS + b"more"):
            with mock.patch.object(zf.stack, "get", return_value=body), self.assertRaises(SystemExit):
                self.one(budget, "b")

    def test_a_retry_is_counted_by_its_reason_and_the_file_still_arrives(self) -> None:
        budget = zf.Budget(self.store / "manifest.tsv")
        busy = urllib.error.HTTPError("", 503, "", Message(), None)
        self.addCleanup(busy.close)
        with (
            mock.patch.object(zf.stack, "get", side_effect=[busy, FITS]),
            mock.patch.object(zf.time, "sleep"),
        ):
            self.assertEqual(self.one(budget, "a"), "new")
        self.assertEqual(budget.retried, {"503": 1})

    def test_a_hung_file_gives_way_to_the_others_and_comes_in_the_next_pass(self) -> None:
        budget = zf.Budget(self.store / "manifest.tsv")
        asked: list[str] = []

        def answer(url: str, timeout: float) -> bytes:
            asked.append(url[-1])
            if asked == ["a"]:
                raise TimeoutError
            return FITS

        wanted = [(n, f"https://example.invalid/{n}", 100) for n in "abc"]
        with (
            mock.patch.object(zf.stack, "get", side_effect=answer),
            mock.patch.object(zf.time, "sleep"),
            mock.patch.object(zf, "CONNECTIONS", 1),
        ):
            states, left = zf.fetch_all(budget, self.store, "ccd3-001", wanted)
        self.assertEqual((asked, states, left), (["a", "b", "c", "a"], ["new"] * 3, []))
        self.assertEqual((budget.asked, budget.spent), (0, 300))

    def test_a_hang_in_the_handshake_gives_way_and_a_cut_body_is_asked_for_again(self) -> None:
        budget = zf.Budget(self.store / "manifest.tsv")
        hang = urllib.error.URLError(TimeoutError("The handshake operation timed out"))
        with (
            mock.patch.object(zf.stack, "get", side_effect=[hang, http.client.IncompleteRead(b"SIMPLE"), FITS]) as get,
            mock.patch.object(zf.time, "sleep"),
        ):
            self.assertEqual((self.one(budget, "a"), get.call_count), ("late", 1))
            self.assertEqual((self.one(budget, "a"), get.call_count), ("new", 3))
        self.assertEqual(budget.retried, {"TimeoutError": 1, "IncompleteRead": 1})
        self.assertEqual((budget.asked, budget.spent), (0, 100))

    def test_a_second_fetch_on_one_store_is_refused(self) -> None:
        prepared = ("ccd3-001", self.store, None, [("a", "https://example.invalid/a", 100)] * 2)
        argv = ["fetch", "ccd3", "1", "binned", "tables", str(self.store)]
        with (self.store / "fetch.lock").open("w") as held, mock.patch.object(zf, "prepare", return_value=prepared):
            fcntl.flock(held, fcntl.LOCK_EX)
            with self.assertRaises(SystemExit):
                zf.main(argv)

    def test_files_that_never_arrive_are_named_and_hold_no_bytes_of_the_ceiling(self) -> None:
        budget = zf.Budget(self.store / "manifest.tsv", ceiling=100)
        with (
            mock.patch.object(zf.stack, "get", side_effect=TimeoutError) as get,
            mock.patch.object(zf.time, "sleep"),
        ):
            wanted = [("a", "https://example.invalid/a", 100)]
            self.assertEqual(zf.fetch_all(budget, self.store, "ccd3-001", wanted), ([], wanted))
        self.assertEqual((get.call_count, budget.asked, budget.known), (zf.PASSES, 0, {}))

    def test_an_empty_answer_is_asked_for_again_and_a_missing_file_ends_the_run(self) -> None:
        budget = zf.Budget(self.store / "manifest.tsv")
        with (
            mock.patch.object(zf.stack, "get", side_effect=[b"", FITS]),
            mock.patch.object(zf.time, "sleep"),
        ):
            self.assertEqual(self.one(budget, "a"), "new")
        self.assertEqual((budget.retried, budget.pace.interval), ({"empty": 1}, 1.2 * zf.START_S * 0.997))
        next(self.store.rglob("a")).unlink()
        with self.assertRaises(SystemExit):
            self.one(budget, "a")

    def test_a_psf_file_another_place_holds_is_copied_and_not_asked_for(self) -> None:
        name = "ztf_1_diffimgpsf.fits"
        for place in ("ccd3-001", "ccd3-002"):
            (self.store / place / "frames").mkdir(parents=True)
        frames = self.store / "ccd3-001" / "frames"
        with mock.patch.object(zf.stack, "get", return_value=FITS) as get:
            first = zf.Budget(self.store / "manifest.tsv")
            zf.fetch_one((first, frames, "ccd3-001", (name, "https://example.invalid/p", zf.PSF_BYTES)))
            again = zf.Budget(self.store / "manifest.tsv")
            other = self.store / "ccd3-002" / "frames"
            task = (again, other, "ccd3-002", (name, "https://example.invalid/p", zf.PSF_BYTES))
            self.assertEqual(zf.fetch_one(task), "copied")
        self.assertEqual((get.call_count, (other / name).read_bytes(), again.spent), (1, FITS, 200))
        self.assertIn(f"ccd3-002/{name}", zf.Budget(self.store / "manifest.tsv").known)

    def test_the_pace_spaces_requests_and_follows_the_answers(self) -> None:
        clock = [100.0]
        slept: list[float] = []
        pace = zf.Pace()
        with (
            mock.patch.object(zf.time, "monotonic", lambda: clock[0]),
            mock.patch.object(zf.time, "sleep", slept.append),
        ):
            for _ in range(3):
                pace.wait()
            for wait, due in zip(slept, (0.0, zf.START_S, 2 * zf.START_S), strict=True):
                self.assertAlmostEqual(wait, due)
            clock[0] = 200.0
            pace.wait()
            self.assertEqual(slept[-1], 0.0)
            for _ in range(4):
                pace.answered(False)
            self.assertAlmostEqual(pace.interval, 1.2 * zf.START_S)
            for _ in range(9):
                clock[0] += 6.0
                pace.answered(False)
            self.assertEqual(pace.interval, zf.SLOWEST_S)
        for _ in range(900):
            pace.answered(True)
        self.assertEqual(pace.interval, zf.FASTEST_S)

    def test_a_cutout_grows_with_the_date_and_the_family(self) -> None:
        path = np.zeros((3, 2))
        family = np.stack([path, path + np.array([[0.0], [0.0], [50.0]])])
        geo = SimpleNamespace(
            reference=None, ground=lambda *_: path, family=lambda _: (None, None, family), radec=lambda xy: xy.T
        )
        rows = [{"btjd": str(zf.stack.T0 + d)} for d in (0.0, 40.0, 40.0)]
        with mock.patch.object(zf.stack, "names", return_value=("f/", ["image", "psf"])):
            sizes = [size for name, _, size in zf.requests(geo, rows) if name == "image"]
        self.assertLess(sizes[0], sizes[1])
        self.assertLess(sizes[1], sizes[2])

    def test_the_far_family_ends_past_the_trial_distance_and_the_near_one_stays(self) -> None:
        for distance, far, want in (("103.568", 130.0, 1.45 * 103.568), ("70.0", 130.0, 130.0), ("50.0", 72.5, 72.5)):
            with mock.patch.object(zf.depth, "geometry", return_value=SimpleNamespace(far=far)):
                got = zf.geometry({"delta_au": distance}, self.store, self.store).far
            self.assertAlmostEqual(got, want)


if __name__ == "__main__":
    unittest.main()
