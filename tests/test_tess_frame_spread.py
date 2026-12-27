"""Tests of the frame spread of a prepared core."""

from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "docs/evidence/tess-tglc-star-model/orbit-split-contrast"
sys.path.insert(0, str(FOLDER))

import frame_spread as fs  # noqa: E402


class Summary(unittest.TestCase):
    def test_the_segments_are_the_thirds_of_each_orbit(self) -> None:
        parts = fs.thirds(14, 7)
        self.assertEqual(parts, [[0, 1, 2], [3, 4], [5, 6], [7, 8, 9], [10, 11], [12, 13]])
        self.assertEqual([len(p) for p in fs.thirds(194, 96)], [32, 32, 32, 33, 33, 32])

    def test_the_ratios_of_a_constant_source_in_white_noise(self) -> None:
        # Eight bins of spread 1 and one of spread 4: signal 8.25 over noise 3 now.
        spread = dict.fromkeys(range(8), 1.0) | {8: 4.0}
        hot, best, cool, rest = fs.ratios(spread, [6, 7, 8])
        now = 8.25 / 3.0
        self.assertEqual(hot, [8])
        self.assertAlmostEqual(best, math.sqrt(8.0 + 1.0 / 16.0) / now)
        self.assertAlmostEqual(cool, (8.0 / math.sqrt(8.0)) / now)
        self.assertAlmostEqual(rest, (6.0 / math.sqrt(6.0)) / now)
        # Equal spreads leave nothing to gain, and a segment less costs its share of the bins.
        even = fs.ratios(dict.fromkeys(range(9), 2.0), [0, 1, 2])
        self.assertEqual(even[0], [])
        self.assertAlmostEqual(even[1], 1.0)
        self.assertAlmostEqual(even[3], math.sqrt(6.0 / 9.0))

    def test_the_rows_of_a_core_skip_the_bins_without_a_spread(self) -> None:
        record = {
            "camera": "3",
            "ccd": "2",
            "core": "1,2",
            "split": 6,
            "times": [float(t) for t in range(12)],
            "frame_spread": [None, 1.0, 1.0, 1.0, 1.0, 6.0, 1.0, 1.0, 1.0, 1.0, 1.0, None],
            "score_sd": [None] + [0.85] * 10 + [None],
            "clipped_share": [None, 0.18, 0.18, 0.18, 0.18, 0.5, 0.18, 0.18, 0.18, 0.18, 0.18, None],
            "lag_correlation": {"1": 0.25, "2": 0.2, "4": 0.1, "8": 0.05},
        }
        lines, core = fs.rows_of(record)
        self.assertEqual(lines[0][3:8], ("1", "2", "1", "0.00", "1.00"))
        self.assertEqual(
            lines[2], ("3", "2", "1,2", "3", "2", "2", "4.00", "5.00", "3.500", "6.00", "0.583", "0.850", "0.340")
        )
        self.assertEqual(core[:9], ("3", "2", "1,2", "10", "1.000", "1", "5.00", "5.00", "1"))
        self.assertEqual(core[12:], ("+0.250", "+0.200", "+0.100", "+0.050"))
        record["frame_spread"] = [None, None, 1.0, 1.0, 1.0, 6.0, 1.0, 1.0, 1.0, 1.0, 1.0, None]
        with self.assertRaisesRegex(SystemExit, "segment 1"):
            fs.rows_of(record)

    def test_the_measure_of_a_prepared_core(self) -> None:
        # A fixed pattern without a period in the frame stands in for noise.
        f = np.sin(1.7 * np.arange(20 * 8 * 8) ** 1.3).reshape(20, 8, 8)
        f[4] *= 5.0
        w = np.ones((20, 8, 8))
        w[0] = 0.0
        prep = SimpleNamespace(f=f, w=w, u=np.clip(f, -1.0, 1.0), window=(0, 8, 0, 8), split=9, times=np.arange(20.0))
        cells = fs.measure(prep)
        self.assertIsNone(cells["frame_spread"][0])
        self.assertGreater(cells["frame_spread"][4], 3.0 * cells["frame_spread"][3])
        self.assertLess(cells["score_sd"][4], 1.0)
        self.assertIsNone(cells["clipped_share"][0])
        # The bound acts on z over the spread of its own frame, so a frame five times as wide clips no more.
        self.assertLess(abs(cells["clipped_share"][4] - cells["clipped_share"][3]), 0.2)
        source = (ROOT / "gororoba_quantum/tess/gls_photometry.py").read_text()
        self.assertIn(f"HUBER_C = {fs.CLIP}\n", source)
        self.assertEqual(sorted(cells["lag_correlation"]), ["1", "2", "4", "8"])
        self.assertLess(abs(cells["lag_correlation"]["1"]), 0.5)


@pytest.mark.audit
class RetainedFrameSpread(unittest.TestCase):
    def test_the_tables_are_the_recomputation_and_the_hot_bins_end_the_first_orbit(self) -> None:
        found = fs.tables(FOLDER / "tables")
        for name, text in found.items():
            self.assertEqual((FOLDER / "tables" / name).read_text(), text, name)
        rows = [
            dict(zip(fs.CORE_COLUMNS, line.split("\t"), strict=True))
            for line in found["frame-spread-cores.tsv"].splitlines()[1:]
        ]
        self.assertEqual(len(rows), 5)
        for row in rows:
            self.assertGreaterEqual(int(row["hot_in_third"]), 9, row)
            self.assertGreater(float(row["inverse_variance_weights"]), 1.01, row)
            self.assertLess(float(row["without_third"]), 1.0, row)


if __name__ == "__main__":
    unittest.main()
