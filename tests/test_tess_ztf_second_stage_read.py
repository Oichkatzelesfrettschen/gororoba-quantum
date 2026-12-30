"""Tests of the reading of the place stacks: the pooled scale and bar, the flag's distance and the closed target."""

from __future__ import annotations

import dataclasses
import math
import statistics
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model"))

import ztf_second_stage_read as zr  # noqa: E402


class Reading(unittest.TestCase):
    def test_each_cell_is_scaled_by_the_others_alone(self) -> None:
        values = [7.1, 7.4, 6.9, 7.3, 8.8, 7.0]
        for k, z in enumerate(zr.without_each(values)):
            rest = values[:k] + values[k + 1 :]
            self.assertAlmostEqual(z, (values[k] - statistics.mean(rest)) / statistics.stdev(rest))

    def test_a_target_passes_exactly_when_it_exceeds_the_bar(self) -> None:
        pool = [float(k) for k in range(999)]
        for level in (0.001, 0.002, 0.0055, 0.05):
            bar = zr.level_bar(pool, level)
            self.assertLessEqual(zr.share(pool, bar + 0.5), level)
            self.assertGreater(zr.share(pool, bar), level)
        self.assertEqual(zr.level_bar(pool, 0.001), 998.0)
        with self.assertRaises(ValueError):
            zr.level_bar(pool, 0.0009)

    def test_the_share_counts_the_target_and_every_tie(self) -> None:
        self.assertEqual(zr.share([1.0, 2.0, 2.0, 3.0], 2.0), 4 / 5)
        self.assertEqual(zr.share([1.0, 2.0, 2.0, 3.0], 9.0), 1 / 5)

    def test_half_is_read_between_magnitudes_and_not_beyond_them(self) -> None:
        self.assertAlmostEqual(zr.half_found({21.4: 1.0, 21.8: 0.75, 22.2: 0.25}) or 0.0, 22.0)
        self.assertIsNone(zr.half_found({21.4: 1.0, 21.8: 0.9, 22.2: 0.6}))
        self.assertAlmostEqual(zr.half_found({21.4: 1.0, 21.8: 0.9, 22.2: 0.5}) or 0.0, 22.2)
        self.assertIsNone(zr.half_found({21.4: 0.5, 21.8: 0.5}))

    def test_depths_agree_within_the_margin_or_when_both_lie_past_the_last_magnitude(self) -> None:
        self.assertTrue(zr.depth_agrees((22.0, 0.2), 22.15))
        self.assertFalse(zr.depth_agrees((21.7, 0.0), 22.15))
        self.assertTrue(zr.depth_agrees((None, 0.7), 22.1))
        self.assertFalse(zr.depth_agrees((None, 0.7), 21.9))
        self.assertFalse(zr.depth_agrees((None, 0.0), 22.3))

    def test_the_flag_takes_the_brightest_entry_within_two_pixels(self) -> None:
        plane = {0: (0.0, 41.0), 1: (30.0, 0.0), 2: (0.0, 500.0)}
        geo = SimpleNamespace(
            n0=np.array([0.0, 0.0, 1.0]),
            seen=np.array([[0.0, 0.0], [10.0, 0.0]]),
            plane=lambda sky: np.array([plane[round(float(x))] for x in sky[:, 0]]),
        )
        rows = [{"ra": str(k), "dec": "0", "g": g} for k, g in enumerate(("11.5", "11.0", "4.0"))]
        with mock.patch.object(zr.stack, "unit", lambda ra, dec: np.stack([ra, dec, np.ones_like(ra)], -1)):
            self.assertEqual(zr.brightest(geo, rows, "g"), ("11.00", f"{20 / 21:.2f}"))
            self.assertEqual(zr.brightest(geo, rows[2:], "g"), ("-", "-"))

    def test_the_targets_stay_closed_until_every_table_is_committed(self) -> None:
        with (
            mock.patch.object(zr, "committed", return_value=["places-nulls.tsv.gz"]),
            mock.patch.object(zr.driver, "prepared") as prepared,
            self.assertRaises(SystemExit),
        ):
            zr.open_stage({}, Path())
        prepared.assert_not_called()

    def test_the_targets_stay_closed_when_the_pool_is_refuted_and_a_place_of_its_own_kind_does(self) -> None:
        def nulls(unlike: list[str]) -> zr.Nulls:
            return zr.Nulls(0.5, 0.0, {}, [0.0] * 640, {}, ["ccd3-001"], unlike, [], (10, 100), 0.0)

        labels = [f"ccd3-{k:03d}" for k in range(1, 9)]
        asked: list[str] = []

        def prepared(jobs: list[zr.driver.Job], *_: object) -> list[object]:
            asked.extend(label for label, _ in jobs)
            return []

        with (
            mock.patch.object(zr, "committed", return_value=[]) as committed,
            mock.patch.object(zr, "new_places", lambda: labels),
            mock.patch.object(zr.driver, "prepared", prepared),
            mock.patch.object(zr.depth, "write"),
        ):
            with mock.patch.object(zr, "judged", lambda: nulls(labels[2:8])), self.assertRaises(SystemExit):
                zr.open_stage({}, Path())
            self.assertEqual(asked, [])
            with mock.patch.object(zr, "judged", lambda: nulls(labels[2:7])):
                zr.open_stage({}, Path())
        self.assertEqual(asked, ["ccd3-002", "ccd3-008"])
        named = {path.name for path in committed.call_args.args[0]}
        self.assertLessEqual({"ztf_second_stage_read.py", "ztf_second_stage_stack.py", "orbit_scan.py"}, named)

    def test_the_band_of_an_image_is_read_with_its_gap_and_share(self) -> None:
        data = np.linspace(0.0, 90.0, 400).reshape(20, 20)
        with tempfile.TemporaryDirectory() as name:
            path = Path(name) / "cutout.fits"
            zr.stack.fits.PrimaryHDU(data).writeto(path)
            self.assertEqual(zr.band_of(path), (0.0, math.inf, 0.0, 5))
            data[:5] = np.linspace(-10.0, -9.5, 100).reshape(5, 20)
            zr.stack.fits.PrimaryHDU(data).writeto(path, overwrite=True)
            width, gap, share, _ = zr.band_of(path)
        self.assertAlmostEqual(width, 0.5)
        self.assertAlmostEqual(gap, data[5, 0] + 9.5)
        self.assertEqual(share, 0.25)

    def test_an_image_without_its_psf_file_is_not_counted_as_stacked(self) -> None:
        with tempfile.TemporaryDirectory() as name, mock.patch.object(zr.stack, "names", lambda _: ("", ("a", "b"))):
            found = []
            for file in ("a", "b"):
                (Path(name) / file).touch()
                found.append(zr.stacked(Path(name), {}))
        self.assertEqual(found, [False, True])

    def test_cells_beside_a_target_that_stand_off_the_others_close_every_target(self) -> None:
        def closed(errors: float, count: int = 776) -> bool:
            return bool(zr.Nulls(0.5, 0.0, {}, [0.0] * 7700, {}, [], [], [], (80, count), errors).refusal())

        self.assertEqual([closed(e) for e in (-3.1, -2.9, 2.9, 3.1, math.inf)], [True, False, False, True, True])
        self.assertTrue(closed(0.0, 0))
        small = zr.Nulls(0.5, 0.0, {}, [0.0] * 1938, {}, [], [], [], (80, 776), 0.0)
        self.assertIn("no target could pass", small.refusal())
        self.assertEqual(dataclasses.replace(small, pool=[0.0] * 1939).refusal(), "")

    def test_the_excess_beside_the_targets_takes_its_error_from_the_places(self) -> None:
        def place(beside: int, others: int) -> list[tuple[bool, bool]]:
            return [(True, k < beside) for k in range(8)] + [(False, k < others) for k in range(72)]

        self.assertAlmostEqual(zr.ring_excess([place(b, 9) for b in (0, 1, 2, 1)]), 0.0)
        high = zr.ring_excess([place(b, 9) for b in (2, 3, 4, 3)])
        self.assertAlmostEqual(high, 8.0 / (statistics.stdev([1, 2, 3, 2]) * 2))
        self.assertEqual(zr.ring_excess([place(3, 9)] * 4), math.inf)

    def test_a_band_the_rule_misses_closes_its_place(self) -> None:
        sky = np.linspace(-80.0, 80.0, 4000).reshape(50, 80)
        dither = np.modf(np.arange(4000).reshape(50, 80) * 0.618)[0]
        band = np.zeros((50, 80), bool)
        band[:10] = True
        for width, missed in ((0.5, False), (0.6, True)):
            image = np.where(band, -100.0 + width * dither, sky)
            self.assertEqual(zr.low_left(zr.driver.without_fill(image)) > zr.LOW, missed)
        image[30, :3] = -300.0
        self.assertGreater(zr.low_left(image), zr.LOW)
        cells = {p: [(1.0, 7.0 + 0.3 * ((37 * j) % 80) / 80, j < 8) for j in range(80)] for p in "abcde"}
        tables = [{"place": p, "images": "9", "most_low": "800" if p == "b" else "4"} for p in "abc"]
        tables.append({"place": "d", "images": "0", "most_low": "0"})
        with (
            mock.patch.object(zr, "new_places", lambda: list("abcde")),
            mock.patch.object(zr, "read_nulls", lambda: cells),
            mock.patch.object(zr.checks, "read", lambda _: tables),
        ):
            nulls = zr.judged()
        self.assertEqual(
            (nulls.unmasked, nulls.thin, nulls.closed, len(nulls.pool)), (["b", "d", "e"], [], {"b", "d", "e"}, 160)
        )

    def test_a_null_cell_near_the_target_of_another_place_is_left_out(self) -> None:
        def place(x: float, y: float) -> SimpleNamespace:
            return SimpleNamespace(
                n0=np.array([0.0, 0.0, 1.0]),
                reference=None,
                ground=lambda *_: np.array([[x, y]]),
                radec=lambda xy: (xy[:, 0], xy[:, 1]),
                plane=lambda sky: sky[:, :2],
            )

        with mock.patch.object(zr.stack, "unit", lambda ra, dec: np.stack([ra, dec, np.ones_like(ra)], -1)):
            near = zr.targets_near(place(100.0, 50.0), [place(208.0, 118.0), place(900.0, 0.0)])
        np.testing.assert_allclose(near, [[108.0, 68.0], [800.0, -50.0]])
        cells = [(x, y) for x in (72.0, 144.0, 216.0) for y in (0.0, 72.0, 144.0)]
        self.assertEqual([c for c in cells if zr.is_near(c, near)], [(72.0, 72.0), (144.0, 72.0)])

    def test_a_slope_on_coverage_keeps_the_well_covered_cells_and_a_thin_place_has_no_null(self) -> None:
        waves = [0.3 * ((37 * j) % 80) / 80 for j in range(80)]
        even = {
            p: [(0.5 + 0.5 * ((11 * j) % 80) / 79, 7.0 + w, j < 8) for j, w in enumerate(waves)]
            for p in ("a", "b", "c")
        }
        even["d"] = even["a"][:59]
        audit = [{"place": p, "images": "9", "most_low": "3"} for p in "abcd"]
        with (
            mock.patch.object(zr, "new_places", lambda: list("abcd")),
            mock.patch.object(zr.checks, "read", lambda _: audit),
        ):
            with mock.patch.object(zr, "read_nulls", lambda: even):
                nulls = zr.judged()
            self.assertEqual((nulls.least, nulls.thin, len(nulls.pool)), (0.5, ["d"], 240))
            steep = {
                p: [(0.7 if j < 15 else 0.9, s + (j >= 15), ring) for j, (_, s, ring) in enumerate(v)]
                for p, v in even.items()
            }
            with mock.patch.object(zr, "read_nulls", lambda: steep):
                nulls = zr.judged()
            self.assertGreater(nulls.errors, 3.0)
            self.assertEqual((nulls.least, nulls.thin, len(nulls.pool)), (0.8, ["d"], 195))

    def test_a_file_counts_as_committed_only_as_head_holds_it(self) -> None:
        tracked = zr.TABLES / "checks.txt"
        self.assertEqual(zr.committed([tracked]), [])
        self.assertEqual(zr.committed([tracked.with_name("never-written.tsv")]), ["never-written.tsv"])
        with mock.patch.object(Path, "read_bytes", return_value=b"changed"):
            self.assertEqual(zr.committed([tracked]), ["checks.txt"])

    def test_the_new_places_are_the_97_and_the_sample_nine_of_them(self) -> None:
        places = zr.new_places()
        self.assertEqual((len(places), len(set(places))), (97, 97))
        self.assertNotIn("ccd3-000", places)
        self.assertNotIn("ccd4-000", places)
        self.assertEqual(len(zr.sample()), 9)
        self.assertLessEqual(set(zr.sample()), set(places))

    def test_an_open_table_splits_its_places_by_the_flag(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            files = {
                "MASKS": folder / "m",
                "NULLS": folder / "n.gz",
                "FOUND": folder / "none",
                "TARGETS": folder / "t",
                "FLAGS": folder / "f",
            }
            labels = [f"ccd3-{k:03d}" for k in range(1, 41)]
            cells = [(p, 7.0 + 0.3 * ((37 * k + 11 * j) % 80) / 80) for k, p in enumerate(labels) for j in range(80)]
            text = "place\tcell_x\tcell_y\tcoverage\tlargest_S\n"
            text += "".join(f"{p}\t72\t0\t{1.0 if k % 80 else 0.4}\t{s:.3f}\n" for k, (p, s) in enumerate(cells))
            files["NULLS"].write_bytes(zr.gzip.compress(text.encode(), mtime=0))
            rows = "".join(f"{p}\t{'11' if p < 'ccd3-020' else '-'}\t-\t{int(p < 'ccd3-020')}\n" for p in labels)
            files["FLAGS"].write_text("place\tstar_G\tgalaxy_K\tflagged\n" + rows)
            files["MASKS"].write_text("place\timages\tmost_low\n" + "".join(f"{p}\t9\t3\n" for p in labels))
            scores = {p: "12.0" if p == "ccd3-030" else "7.1" for p in labels} | {"ccd3-031": "uncovered"}
            body = "".join(f"{p}\t{s}\t40\n" for p, s in scores.items())
            files["TARGETS"].write_text("place\tlargest_S\tdistance_au\n" + body)
            with mock.patch.multiple(zr, **files), mock.patch.object(zr, "new_places", lambda: labels):  # type: ignore[call-overload]
                report = zr.report_text()
        self.assertIn("40 places, 40 of them in the pool with 3160 null cells covered at 0.5", report)
        self.assertIn("target cells open: 39; over the bar: 1; uncovered: ccd3-031", report)
        self.assertIn("no star or galaxy near: 20 places, 1 over the bar", report)
        self.assertIn("  star or galaxy near: 19 places, 0 over the bar", report)
        self.assertIn("    a star: 19 places, 0 over the bar", report)
        self.assertIn("    a galaxy alone: 0 places, 0 over the bar\n", report)
        # a cell too thinly covered to enter the pool still changes the text, through the digest of its table
        digest = zr.hashlib.sha256(zr.gzip.compress(text.encode(), mtime=0)).hexdigest()
        self.assertEqual(report.count(digest), 1)
        self.assertEqual(report.count("sha256 of the tables read"), 1)


if __name__ == "__main__":
    unittest.main()
