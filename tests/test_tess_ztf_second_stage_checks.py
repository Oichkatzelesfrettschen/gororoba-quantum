"""Tests of the second-stage checks: the place rule, the truncation count, the block bars and the retained tables."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model"))

import ztf_second_stage_checks as zc  # noqa: E402


def peak(value: float, column: int, row: int, shell: int = 1, core: str = "0,0") -> dict[str, str]:
    return {"value": str(value), "column": str(column), "row": str(row), "shell": str(shell), "core": core}


class Places(unittest.TestCase):
    def test_a_row_near_a_higher_one_joins_it_and_the_bar_is_included(self) -> None:
        rows = [peak(6.0, 100, 100), peak(7.0, 103, 104), peak(6.5, 109, 104, 2), peak(5.999, 300, 300)]
        self.assertEqual([float(r["value"]) for r in zc.places(rows, 6.0)], [7.0, 6.5])

    def test_a_row_joins_a_listed_place_only(self) -> None:
        # The middle row joins the first place, so the third, 8 px from it, stands alone.
        rows = [peak(8.0, 0, 0), peak(7.0, 4, 0), peak(6.5, 8, 0)]
        self.assertEqual([r["column"] for r in zc.places(rows, 6.0)], ["0", "8"])

    def test_truncation_counts_core_and_shell_pairs(self) -> None:
        rows = [peak(7.0, 0, 0), peak(6.1, 9, 9), peak(5.0, 0, 0, 2), peak(7.0, 0, 0, 1, "0,1")]
        self.assertEqual(zc.truncated(rows, 6.0), 2)


class Nulls(unittest.TestCase):
    def test_distance_of_equal_and_of_disjoint_samples(self) -> None:
        self.assertEqual(zc.distance([1.0, 2.0], [1.0, 2.0]), 0.0)
        self.assertEqual(zc.distance([1.0, 2.0], [3.0, 4.0]), 1.0)

    def test_every_block_of_a_full_grid_has_24_outer_cells(self) -> None:
        grid = {(i * zc.STEP, j * zc.STEP): float(i + j) for i in range(-4, 5) for j in range(-4, 5)}
        self.assertEqual({n for n, _ in zc.block_bars(grid)}, {24})

    def test_the_cell_on_the_control_body_is_dropped(self) -> None:
        self.assertLess(max(zc.offset_cells("xv50").values()), 9.0)
        self.assertEqual(len(zc.offset_cells("xv50")), 79)


class Retained(unittest.TestCase):
    def test_the_retained_tables_are_what_the_script_writes(self) -> None:
        self.assertEqual(zc.main(["--check"]), 0)


if __name__ == "__main__":
    unittest.main()
