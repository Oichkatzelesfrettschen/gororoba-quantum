"""Card-free tests of the between-member tracks of the forced cross-sector read."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model"))

import blind_s19_cross_between as cb  # noqa: E402
import blind_s19_cross_standin as standin  # noqa: E402

COUNTS = (3, 2, 2, 2)


def linear_family() -> np.ndarray:
    """Members whose tracks are linear in the four grid terms: 3 bins of (x, y)."""
    unit = (standin.unit_grid(COUNTS) + 1) / 2
    x = 10 * unit[:, :1] + 3 * unit[:, 1:2] + np.arange(3)
    y = 5 * unit[:, 2:3] - 2 * unit[:, 3:4] * np.arange(3)
    return np.stack([x, y], -1)


class BetweenTest(unittest.TestCase):
    def test_a_linear_family_gives_its_own_track_at_any_point(self) -> None:
        point = np.array([0.8, 0.25, 0.5, 0.75])
        track = cb.between_track(linear_family(), COUNTS, point)
        np.testing.assert_allclose(track[:, 0], 8 + 0.75 + np.arange(3))
        np.testing.assert_allclose(track[:, 1], 2.5 - 1.5 * np.arange(3))

    def test_a_corner_gives_the_member_there(self) -> None:
        family = linear_family()
        np.testing.assert_allclose(cb.between_track(family, COUNTS, np.ones(4)), family[-1])
        np.testing.assert_allclose(cb.between_track(family, COUNTS, np.zeros(4)), family[0])

    def test_the_nearest_member_and_its_distances(self) -> None:
        family = linear_family()
        track = family[5] + np.array([[0.3, 0.4], [0.0, 0.0], [0.0, 0.0]])
        family[2] = np.nan
        member, gap, widest = cb.nearest(family, track)
        self.assertEqual(member, 5)
        self.assertAlmostEqual(gap, (0.25 / 3) ** 0.5)
        self.assertAlmostEqual(widest, 0.5)

    def test_a_grid_that_does_not_hold_the_members_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as held:
            path = Path(held) / "standin.json"
            path.write_text(json.dumps({"mode": "anchor", "members": 126}))
            self.assertEqual(cb.grid_of(Path(held)), standin.ANCHOR_GRID)
            path.write_text(json.dumps({"mode": "anchor", "members": 675}))
            with self.assertRaises(ValueError):
                cb.grid_of(Path(held))

    def test_the_retained_summary_follows_from_its_tables(self) -> None:
        out = Path(cb.__file__).parent / "blind-s19-cam3-ccd2/between-members"
        self.assertEqual(cb.report(out), (out / "summary.txt").read_text())


if __name__ == "__main__":
    unittest.main()
