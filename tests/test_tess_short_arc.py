"""Short-arc track rules: the duplicate rule, the 3 px matcher and the seam rule on synthetic tracks."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model/short-arc"))
import compare  # noqa: E402
import rules  # noqa: E402

RADIUS, SPEED = 6.0, 2.05


def track(windows: list[int], x: float, y: float, vx: float = 40.0, vy: float = 0.0, score: float = 10.0) -> Any:
    """A straight track that is at (x, y) at window 0."""
    return [{"window": w, "x": x + vx * w, "y": y + vy * w, "vx": vx, "vy": vy, "score": score} for w in windows]


class DuplicateRule(unittest.TestCase):
    def test_lower_score_of_a_close_pair_is_dropped(self) -> None:
        low = track([3, 4], 100.0, 200.0, vx=41.0, score=8.0)
        high = track([3, 4], 100.0, 200.0, score=14.0)
        self.assertEqual(rules.merge([low, high], RADIUS, SPEED), [1])

    def test_windows_two_apart_still_merge(self) -> None:
        first = track([1, 2], 100.0, 200.0, score=14.0)
        later = track([4, 5], 104.0, 200.0, score=8.0)
        self.assertEqual(rules.merge([first, later], RADIUS, SPEED), [0])

    def test_pair_beyond_any_one_limit_is_kept(self) -> None:
        base = track([3, 4], 0.0, 200.0, score=14.0)
        for name, other in (
            ("position", track([3, 4], 0.0, 206.5, score=8.0)),
            ("velocity", track([3], -6.6, 200.0, vx=42.2, score=8.0)),
            ("windows", track([7, 8], 0.0, 200.0, score=8.0)),
        ):
            with self.subTest(name):
                self.assertEqual(rules.merge([base, other], RADIUS, SPEED), [0, 1])

    def test_pair_at_a_limit_merges(self) -> None:
        base = track([3, 4], 0.0, 200.0, score=14.0)
        self.assertEqual(rules.merge([base, track([3, 4], 0.0, 200.0 + RADIUS, score=8.0)], RADIUS, SPEED), [0])
        still = track([3], 0.0, 200.0, vx=0.0, score=14.0)
        self.assertEqual(rules.merge([still, track([3], -3 * SPEED, 200.0, vx=SPEED, score=8.0)], RADIUS, SPEED), [0])


class Matcher(unittest.TestCase):
    def test_body_within_3_px_of_half_the_peaks_matches(self) -> None:
        distance = np.array([[20.0, 20.0, 20.0, 20.0], [3.0, 2.9, 9.0, 9.0]])
        self.assertEqual(rules.match_body(distance), (1, True))

    def test_farther_or_fewer_peaks_do_not_match(self) -> None:
        self.assertEqual(rules.match_body(np.array([[3.1, 3.1]]))[1], False)
        self.assertEqual(rules.match_body(np.array([[1.0, 9.0, 9.0]]))[1], False)


class Eligibility(unittest.TestCase):
    def test_pair_on_a_window_without_a_stack_is_eligible_but_not_supported(self) -> None:
        low = np.array([2 * compare.CORE, 5 * compare.CORE], float)
        away = np.full(2, -1e6)
        position = np.stack(
            [
                np.stack([low + 10, low + 12, away, away]),  # windows 0 and 1: window 0 holds no stack
                np.stack([away, low + 40, low + 42, away]),  # windows 1 and 2: both scored
            ]
        )
        record = {
            "core": [2, 5],
            "tracks": [],
            "bins": [24, 24, 24, 24],
            "real_max": [-1e9, 5.0, 5.0, 5.0],
            "threshold": 7.0,
            "peaks": [[], [], [], []],
        }
        summed, pairs, _ = compare.score_core(
            record,
            row=5,
            position=position,
            velocity=np.zeros_like(position),
            magnitude=np.full((2, 4), 18.0),
            names=["first", "second"],
            rule=None,
            seams=None,
        )
        self.assertEqual((summed["eligible"], summed["supported"], summed["supported_recovered"]), (2, 1, 0))
        self.assertEqual([p["supported"] for p in pairs], [False, True])


class SeamRule(unittest.TestCase):
    rows = rules.seam_rows([{"bottom": 1}, {"bottom": 137}, {"bottom": 137}], 1)

    def test_rows_are_mosaic_rows(self) -> None:
        self.assertEqual(self.rows.tolist(), [0, 136])

    def test_track_along_a_seam_row_is_on_it(self) -> None:
        self.assertTrue(rules.on_seam(track([1, 2], 0.0, 140.0), self.rows))
        self.assertTrue(rules.on_seam(track([1, 2], 0.0, 132.0, vy=-0.0), self.rows))

    def test_farther_row_or_faster_crossing_is_not(self) -> None:
        self.assertFalse(rules.on_seam(track([1, 2], 0.0, 141.0), self.rows))
        # median y 136.0 on the seam, |vy| above the limit
        self.assertFalse(rules.on_seam(track([1, 2], 0.0, 138.85, vy=-1.9), self.rows))

    def test_crossing_at_the_speed_limit_is_on_it(self) -> None:
        for vy in (rules.SEAM_VY, -rules.SEAM_VY):
            self.assertTrue(rules.on_seam(track([1, 2], 0.0, 136.0 - 1.5 * vy, vy=vy), self.rows))


if __name__ == "__main__":
    unittest.main()
