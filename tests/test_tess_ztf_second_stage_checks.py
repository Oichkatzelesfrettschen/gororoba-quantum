"""Tests of the second-stage checks: the place rule, the truncation count, the block bars and the retained tables."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model"))

import numpy as np  # noqa: E402
import ztf_second_stage_checks as zc  # noqa: E402
import ztf_second_stage_depth as zd  # noqa: E402


def peak(value: float, column: int, row: int, shell: int = 1, core: str = "0,0") -> dict[str, str]:
    place = {"column": str(column), "row": str(row), "shell": str(shell), "core": core}
    return {"statistic": "snr", "value": str(value), **place}


class Places(unittest.TestCase):
    def test_a_row_near_a_higher_one_joins_it_and_the_bar_is_included(self) -> None:
        rows = [peak(6.0, 100, 100), peak(7.0, 103, 104), peak(6.5, 109, 104, 2), peak(5.999, 300, 300)]
        self.assertEqual([float(r["value"]) for r in zc.places(rows, 6.0)], [7.0, 6.5])

    def test_a_row_joins_a_listed_place_only(self) -> None:
        # The middle row joins the first place, so the third, 8 px from it, stands alone.
        rows = [peak(8.0, 0, 0), peak(7.0, 4, 0), peak(6.5, 8, 0)]
        self.assertEqual([r["column"] for r in zc.places(rows, 6.0)], ["0", "8"])

    def test_truncation_counts_core_and_shell_pairs(self) -> None:
        rows = [peak(5.0, 0, 0, s, f"{a},{b}") for a in range(8) for b in range(8) for s in (1, 2, 3, 4)]
        rows[0]["value"], rows[9]["value"] = "6.1", "7.0"
        rows.append({**peak(1.0, 0, 0), "statistic": "robust"})
        self.assertEqual(zc.truncated(rows, 6.0), 2)
        with self.assertRaises(ValueError):
            zc.truncated(rows[1:-1], 6.0)


class Nulls(unittest.TestCase):
    def test_distance_of_equal_and_of_disjoint_samples(self) -> None:
        self.assertEqual(zc.distance([1.0, 2.0], [1.0, 2.0]), 0.0)
        self.assertEqual(zc.distance([1.0, 2.0], [3.0, 4.0]), 1.0)

    def test_every_block_of_a_full_grid_has_24_outer_cells(self) -> None:
        grid = {(i * zc.STEP, j * zc.STEP): float(i + j) for i in range(-4, 5) for j in range(-4, 5)}
        self.assertEqual({n for n, _ in zc.block_bars(grid)}, {24})

    def test_the_cell_on_the_control_body_is_dropped(self) -> None:
        self.assertLess(max(zc.offset_cells("xv50").values()), 9.0)
        self.assertEqual(len(zc.offset_cells("xv50")), 73)


class Depth(unittest.TestCase):
    def test_a_cutout_holds_the_tilted_map_and_its_crop_margin(self) -> None:
        # half 320 + 96 + 12 arcsec: 857 arcsec a side, times cos 3.4 + sin 3.4 degrees, over 1.012, and 40 px a side
        self.assertEqual(zd.cutout_side(0.0), 977)
        self.assertLess(zd.cutout_side(0.0, 0.0), zd.cutout_side(0.0))

    def test_the_limit_shifts_g_by_the_color_and_caps_a_night(self) -> None:
        def frame(band: str, day: float, limit: float = 22.0) -> dict[str, str]:
            return {"filtercode": band, "obsjd": str(2458800.7 + day), "maglimit": str(limit)}

        pair = [frame("zr", 0), frame("zg", 0, 22.65)]
        self.assertAlmostEqual(zc.joined_limit(pair), 22.0 + 1.25 * np.log10(2.0))
        crowded = [frame("zr", 0.001 * k) for k in range(166)]
        self.assertAlmostEqual(zc.joined_limit(crowded), 22.0 + 1.25 * np.log10(6.0))
        self.assertAlmostEqual(zc.joined_limit(crowded, None), 22.0 + 1.25 * np.log10(166.0))
        mixed = crowded[:83] + [frame("zg", 0.001 * k, 22.65) for k in range(83)]
        self.assertAlmostEqual(zc.joined_limit(mixed), 22.0 + 1.25 * np.log10(6.0))
        self.assertEqual(zc.joined_limit([]), -np.inf)

    def test_a_pool_that_includes_each_cell_in_its_own_scale_passes_too_often(self) -> None:
        self.assertGreater(zc.false_rate(24, 0.05 / 119), 5 * 0.05 / 119)
        self.assertLess(abs(zc.false_rate(100000, 0.01) - 0.01), 1e-4)

    def test_the_box_holds_the_path(self) -> None:
        ra, dec, width, height = zd.box(np.array([70.0, 71.0]), np.array([60.0, 60.2]))
        self.assertAlmostEqual(ra, 70.5)
        self.assertAlmostEqual(dec, 60.1)
        self.assertAlmostEqual(width, np.cos(np.radians(60.1)) + 0.04)
        self.assertAlmostEqual(height, 0.24)

    def test_every_admitted_place_has_a_box(self) -> None:
        for ccd in zc.KNOWN:
            places, boxes = zc.read(zd.TABLES / f"places-{ccd}-forward.tsv"), zc.read(zd.TABLES / f"box-{ccd}.tsv")
            self.assertEqual([int(b["place"]) for b in boxes], list(range(len(places))))


class Retained(unittest.TestCase):
    def test_the_retained_tables_are_what_the_script_writes(self) -> None:
        self.assertEqual(zc.main(["--check"]), 0)


if __name__ == "__main__":
    unittest.main()
