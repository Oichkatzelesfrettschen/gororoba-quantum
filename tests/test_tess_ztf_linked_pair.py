"""The orbits of a linked pair (ztf_linked_pair): their tracks, the cover, the bodies drawn and the rule."""

from __future__ import annotations

import sys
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
        rows = [{"coverage": "0.9", "largest_S": "5.0"}] * 98 + [{"coverage": "0.4", "largest_S": "5.0"}] * 60
        with mock.patch.object(control, "table", return_value=rows), self.assertRaises(SystemExit):
            linked.covered_nulls()

    def test_an_uncovered_cell_is_no_low_score(self) -> None:
        rows = [{"coverage": "0.9", "largest_S": "-inf"}] * 164
        with mock.patch.object(control, "table", return_value=rows), self.assertRaises(SystemExit):
            linked.covered_nulls()


if __name__ == "__main__":
    unittest.main()
