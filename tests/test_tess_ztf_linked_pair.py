"""The orbits of a linked pair (ztf_linked_pair): their tracks, the cover, the bodies drawn and the rule."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs" / "evidence" / "tess-tglc-star-model"))
import sector_link_control as control  # noqa: E402
import ztf_linked_pair as linked  # noqa: E402

from tess import sector_link  # noqa: E402


def apart(a: np.ndarray, b: np.ndarray) -> float:
    """The farthest two tracks run from each other once the middle of their range of gaps is taken out."""
    gap = a - b
    gap = gap - (gap.max(0) + gap.min(0)) / 2
    return float(np.hypot(gap[:, 0], gap[:, 1]).max())


def null_rows() -> list[dict[str, str]]:
    return [{"cell_x": str(x), "cell_y": str(y), "coverage": "0.9", "largest_S": "5.0"} for x, y in linked.cells()]


class CoverTest(unittest.TestCase):
    def test_every_track_lies_near_a_kept_one_and_the_kept_ones_apart(self) -> None:
        t = np.linspace(-50.0, 50.0, 21)
        rate, bend = (v.ravel() for v in np.meshgrid(np.linspace(-0.2, 0.2, 41), np.linspace(-2e-3, 2e-3, 9)))
        tracks = np.stack([rate[:, None] * t + 5.0, bend[:, None] * t * t - 3.0], -1)
        kept = linked.cover(tracks, 1.2)
        self.assertLess(len(kept), len(tracks) // 4)
        self.assertLess(max(min(apart(a, tracks[k]) for k in kept) for a in tracks), 1.2001)
        gaps = [apart(tracks[a], tracks[b]) for a in kept for b in kept if a < b]
        self.assertGreater(min(gaps), 1.1999)

    def test_a_shift_alone_makes_no_second_track(self) -> None:
        t = np.linspace(-50.0, 50.0, 21)
        one = np.stack([0.1 * t, -0.05 * t], -1)
        self.assertEqual(len(linked.cover(np.stack([one, one + [30.0, -20.0]]))), 1)


class PairTest(unittest.TestCase):
    def test_the_least_misfit_of_the_linker_lies_in_the_box(self) -> None:
        for names in (linked.PAIR, linked.XV50):
            lines, measured, sectors = both = linked.pair(names)
            chi, x = sector_link.link(lines[None], measured[None], control.HAN, sectors)
            self.assertLess(chi[0], control.LEVEL)
            self.assertTrue(linked.judged(x, lines, both)[3][0])
            found = linked.box(both, lines)
            assert found is not None  # noqa: S101
            self.assertTrue((found[0] <= x[0]).all() and (x[0] <= found[1]).all())

    def test_a_pair_that_moves_backward_has_no_orbit(self) -> None:
        lines, measured, sectors = linked.pair(linked.PAIR)
        self.assertIsNone(linked.box((lines, -measured, sectors), lines))

    def test_a_peak_that_is_not_listed_is_refused(self) -> None:
        with self.assertRaises(SystemExit):
            linked.pair(("ccd4", "1", "1", "714", "978"))


class RuleTest(unittest.TestCase):
    def test_no_null_cell_holds_the_target(self) -> None:
        cells = linked.cells()
        self.assertEqual(len(cells), 164)
        self.assertGreaterEqual(min(np.hypot(*c) for c in cells), linked.CLEAR)

    def test_the_target_has_to_exceed_all_of_the_null(self) -> None:
        null = [float(k) for k in range(164)]
        self.assertLessEqual(linked.share(null, 163.5), linked.LEVEL)
        self.assertGreater(linked.share(null, 163.0), linked.LEVEL)

    def test_too_few_covered_cells_are_refused(self) -> None:
        rows = null_rows()
        self.refused(rows[:-1])
        self.refused([{**r, "coverage": "0.9" if k < 98 else "0.4"} for k, r in enumerate(rows)])
        with mock.patch.object(control, "table", return_value=rows):
            self.assertEqual(len(linked.covered_nulls()), 164)

    def test_an_uncovered_cell_is_no_low_score(self) -> None:
        self.refused([{**r, "largest_S": "-inf"} for r in null_rows()])
        self.refused([{**r, "coverage": "nan" if k == 9 else "0.9"} for k, r in enumerate(null_rows())])

    def test_the_largest_value_is_sought_where_all_discs_overlap(self) -> None:
        best = np.zeros((101, 101))
        best[50, 50 + 26] = 9.0
        self.assertEqual(linked.largest(best, ((26.0, 0.0), 3.0))[0], 9.0)
        self.assertEqual(linked.largest(best, ((26.0, 0.0), 3.0), ((0.0, 0.0), 24.0))[0], 0.0)
        self.assertEqual(linked.largest(best, ((40.0, 0.0), 3.0), ((0.0, 0.0), 24.0))[0], -np.inf)

    def refused(self, rows: list[dict[str, str]]) -> None:
        with mock.patch.object(control, "table", return_value=rows), self.assertRaises(SystemExit):
            linked.covered_nulls()

    def test_a_body_without_weight_is_refused_and_one_out_of_reach_is_lost(self) -> None:
        bare = np.full((201, 201), -np.inf)
        with self.assertRaises(SystemExit):
            linked.recovered(bare, (5.0, 5.0), (0.0, 0.0))
        self.assertEqual(linked.recovered(bare, (60.0, 0.0), (0.0, 0.0)), 0.0)
        self.assertEqual(linked.recovered(np.full((201, 201), 4.0), (5.0, 5.0), (0.0, 0.0)), 4.0)

    def test_a_shorter_list_of_images_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            listed = Path(folder) / linked.PLACE / "place-frames.csv"
            listed.parent.mkdir()
            listed.write_text("name,forward\na,1\nb,1\nc,0\n")
            whole = linked.pictures(Path(folder))
            self.assertEqual(whole["images"], "2")
            with mock.patch.object(linked.control, "table", lambda _: [whole]):
                linked.same_pictures(Path(folder))
                listed.write_text("name,forward\na,1\nc,0\n")
                with self.assertRaises(SystemExit):
                    linked.same_pictures(Path(folder))

    def test_partial_or_empty_bodies_and_a_failed_control_are_refused(self) -> None:
        whole = [
            {"magnitude": str(m), "largest_S": "9.0", "color": str(linked.COLORS[k % 2])}
            for m in linked.BODIES
            for k in range(linked.COUNT)
        ]
        good = [{"largest_S": "29.9", "largest_null": "7.2"}]
        with mock.patch.object(control, "table", return_value=whole):
            self.assertEqual(len(linked.planted_bodies()), len(whole))
        for rows in (
            whole[1:],
            [{**whole[0], "largest_S": "nan"}, *whole[1:]],
            [whole[0]] * len(whole),
            [{**r, "color": "0.65"} for r in whole],
        ):
            with mock.patch.object(control, "table", return_value=rows), self.assertRaises(SystemExit):
                linked.planted_bodies()
        for rows in ([], [{"largest_S": "7.0", "largest_null": "7.2"}]):
            with mock.patch.object(control, "table", return_value=rows), self.assertRaises(SystemExit):
                linked.known_body()
        with mock.patch.object(control, "table", return_value=good):
            linked.known_body()

    def test_a_place_with_a_missing_image_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            place = Path(name) / "store" / linked.PLACE
            (place / "frames").mkdir(parents=True)
            row = "forward,filefracday,field,filtercode,ccdid,imgtypecode,qid\n1,20191203123456,100,zg,1,o,1\n"
            (place / "place-frames.csv").write_text(row)
            with self.assertRaises(SystemExit):
                linked.workspace(place.parent)
            for lost in linked.stack.names(linked.csv.DictReader(row.splitlines()).__next__())[1]:
                (place / "frames" / lost).touch()
            with self.assertRaises(SystemExit):
                linked.workspace(place.parent)
            (place / "tess-vectors.json").touch()
            self.assertTrue((linked.workspace(place.parent) / linked.PLACE / "frames").is_dir())


class BodyTest(unittest.TestCase):
    def test_only_the_second_body_in_g_is_fainter(self) -> None:
        bodies = [(np.zeros(2), 21.0), (np.ones(2), 21.0)]
        tasks = [("store", {"filtercode": f}, None, 9, None, bodies) for f in ("zg", "zr")]
        found = [[m for _, m in t[5]] for t in linked.colored(tasks)]
        np.testing.assert_allclose(found, [[21.0, 21.45], [21.0, 21.0]])

    def test_bodies_repeat_and_some_lie_beyond_the_limit_of_the_linker(self) -> None:
        both = linked.pair(linked.PAIR)
        with mock.patch.object(linked, "COUNT", 6):
            once, again = (linked.drawn(None, both, 21.8) for _ in range(2))
        self.assertEqual(len({c for c, *_ in once}), 6)
        for a, b in zip(once, again, strict=True):
            np.testing.assert_array_equal(a[1], b[1])
            np.testing.assert_array_equal(a[3][1], b[3][1])
        held = both[2][0]
        rates = [
            sector_link.motion(sector_link.seen(r[None], v[None], held, np.array([d])), held)[0]
            for _, _, _, (r, v, d) in once
        ]
        off = (np.array(rates) - both[1][:2]) / control.HAN
        self.assertGreater((off**2).sum(1).max(), 1.0)


if __name__ == "__main__":
    unittest.main()
