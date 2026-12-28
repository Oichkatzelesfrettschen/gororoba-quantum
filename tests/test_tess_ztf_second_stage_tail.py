"""Tests of the null-tail check: the block error, the bars of the two fits, the verdict's three states and the tiles."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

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


if __name__ == "__main__":
    unittest.main()
