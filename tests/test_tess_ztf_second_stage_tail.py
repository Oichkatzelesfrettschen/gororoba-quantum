"""Tests of the null-tail check: the block error, the bars of the two fits, the verdict's three states and the tiles."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model"))

import ztf_second_stage_tail as zt  # noqa: E402

GRID = [(i, j) for i in range(27) for j in range(27)]
FIRST = [7.0 + 0.01 * k for k in range(161)]


class Tail(unittest.TestCase):
    def test_the_tiles_share_no_cell(self) -> None:
        cells = [(i, j) for t, u in ((0, 0), *zt.TILES) for i in zt.span(t) for j in zt.span(u)]
        self.assertEqual(len(cells), len(set(cells)))

    def test_the_block_error_of_scattered_and_of_clustered_hits(self) -> None:
        scattered = {k: int(k[0] % 9 == 0 and k[1] % 9 == 0) for k in GRID}
        clustered = {k: int(k[0] < 3 and k[1] < 3) for k in GRID}
        self.assertEqual(sum(scattered.values()), sum(clustered.values()))
        self.assertGreater(zt.block_error(clustered), 2.5 * zt.block_error(scattered))

    def test_two_hits_in_one_block_err_more_than_two_apart(self) -> None:
        one, apart = ({k: int(k in hits) for k in GRID} for hits in ({(0, 0), (1, 1)}, {(0, 0), (9, 9)}))
        self.assertAlmostEqual(zt.block_error(one), 2.0, places=6)
        self.assertAlmostEqual(zt.block_error(apart), 2**0.5, delta=0.02)
        # against 5.73 expected cells the rule takes 1.87: one block passes and two apart refute
        self.assertLess(5.73 - 2, 2 * zt.block_error(one))
        self.assertGreater(5.73 - 2, 2 * zt.block_error(apart))

    def test_the_slope_inside_tiles_leaves_out_what_a_tile_shares(self) -> None:
        cells = [(i, j) for t, u in ((0, 0), (1, 0)) for i in zt.span(t) for j in zt.span(u)]
        share = {k: 0.5 + 0.01 * k[1] - 0.3 * (k[0] > zt.stack.CELLS) for k in cells}
        scores = {k: 7.0 + 2.0 * share[k] + 5.0 * (k[0] > zt.stack.CELLS) for k in cells}
        self.assertIn("inside tiles 2.00, error 0.00", zt.coverage_slope(scores, share))

    def test_the_bars_are_the_quantiles_of_their_laws(self) -> None:
        p = (np.arange(200000) + 0.5) / 200000
        gumbel, laplace = -np.log(-np.log(p)), np.sign(p - 0.5) * -np.log(1 - 2 * np.abs(p - 0.5))
        self.assertAlmostEqual(zt.bars(list(gumbel))["gumbel"], -np.log(-np.log(0.99)), delta=0.02)
        self.assertAlmostEqual(zt.bars(list(laplace))["exponential"], np.log(50.0), delta=0.02)

    def test_the_verdict_reads_each_state(self) -> None:
        def states(hits: int, cells: int = len(GRID)) -> set[str]:
            scores = {k: 99.0 if 0 < (n + 1) % 7 == 1 and n // 7 < hits else 7.0 for n, k in enumerate(GRID[:cells])}
            return {line.rsplit(": ", 1)[1] for line in zt.verdict(scores, FIRST)}

        self.assertEqual(states(7), {"not refuted"})
        self.assertEqual(states(40), {"refuted"})
        self.assertEqual(states(0), {"refuted"})
        self.assertEqual(states(4, 400), {"unread"})

    def test_a_moved_grid_reads_the_sky_its_cells_are_labeled_with(self) -> None:
        moved = zt.Moved.__new__(zt.Moved)
        moved.shift = np.array((zt.stack.CELL * zt.SIDE, 0.0))
        with mock.patch.object(zt.stack.Geometry, "ground", lambda *_: np.zeros((2, 2))):
            path = moved.ground(None, np.zeros(2))
        # the center of tile (1, 0) is the cell SIDE steps east of the target
        self.assertEqual(list(zt.span(1))[zt.stack.CELLS], zt.SIDE)
        self.assertEqual(path.tolist(), [[zt.stack.CELL * zt.SIDE, 0.0]] * 2)

    def test_a_cell_is_left_out_of_its_own_scale(self) -> None:
        kept = {
            (i, j): 7.0 + 0.1 * ((i + j) % 2) for t, u in ((0, 0), *zt.TILES) for i in zt.span(t) for j in zt.span(u)
        }
        kept[0, 0] = 9.0
        self.assertIn("1 above the exponential bar, 1 above the gumbel bar", zt.own_scale(kept, FIRST))

    def test_the_variance_ratio_sees_a_raised_tile_alone(self) -> None:
        flat = {
            (i, j): 7.0 + 0.1 * ((j + 4) // 3 % 3)
            for t, u in ((0, 0), *zt.TILES)
            for i in zt.span(t)
            for j in zt.span(u)
        }
        raised = {k: v + (k[0] > zt.stack.CELLS) for k, v in flat.items()}
        ratio = [float(zt.tile_spread(cells).split()[6]) for cells in (flat, raised)]
        self.assertLess(ratio[0], 0.01)
        self.assertGreater(ratio[1], 50.0)


if __name__ == "__main__":
    unittest.main()
