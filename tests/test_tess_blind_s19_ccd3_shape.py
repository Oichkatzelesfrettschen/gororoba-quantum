"""Seed-free tests of the CCD 3 shape probe: the ePSF amplitude fit and the summary's empty-cell rule."""

from __future__ import annotations

import gzip
import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model"))

import blind_s19_ccd3_shape as probe  # noqa: E402

YY, XX = np.indices((9, 9)) - 4
KERNEL = np.exp(-(XX * XX + YY * YY) / (2.0 * 0.65**2))


def row(group: str, distance: float, factor: float, amplitude: float, recovered: bool = True) -> tuple:
    """One stamps.tsv row in HEADER order with the fields summarize reads set."""
    return (
        group,
        "0,0",
        "forward",
        10,
        20,
        distance,
        7.0,
        0.6,
        0.01,
        1.0,
        0.1,
        0.65,
        189,
        factor,
        recovered,
        amplitude,
    )


class EpsfAmplitudeTest(unittest.TestCase):
    def test_recovers_amplitude_over_a_constant(self):
        stamp = 3.5 * KERNEL + 0.25
        self.assertAlmostEqual(probe.epsf_amplitude(stamp, np.ones_like(stamp), KERNEL), 3.5, places=10)

    def test_skips_pixels_without_weight(self):
        stamp = 2.0 * KERNEL - 0.5
        variance = np.ones_like(stamp)
        variance[0, :] = np.nan
        stamp[1, :] = np.nan
        self.assertAlmostEqual(probe.epsf_amplitude(stamp, variance, KERNEL), 2.0, places=10)

    def test_too_few_pixels_is_nan(self):
        stamp = np.full((9, 9), np.nan)
        stamp[4, 4:7] = 1.0
        self.assertTrue(np.isnan(probe.epsf_amplitude(stamp, np.ones_like(stamp), KERNEL)))


class SummarizeTest(unittest.TestCase):
    def test_ratio_is_per_unit_factor(self):
        rows = [
            row("injection", 33.0, 1.0, 2.0),
            row("injection", 33.0, 2.0, 4.0),
            row("injection", 80.0, 1.0, 1.0),
            row("injection", 80.0, 3.0, 3.0),
            row("null", 30.0, 0.0, 0.0, recovered=False),
        ]
        text = probe.summarize(rows)
        self.assertIn("ratio 80 au over 33 au: 0.5000", text)

    def test_a_five_column_table_is_summarized_as_listed(self):
        rows = [row("injection", 33.0, 1.0, 2.0), row("null", 30.0, 0.0, 0.0, recovered=False)]
        self.assertIn("(recovered 1)", probe.summarize(rows))
        text = probe.summarize(rows, listed=True)
        self.assertIn("(listed 1)", text)
        self.assertIn("listed injection: 1 finite sigma", text)
        self.assertNotIn("recovered", text)
        self.assertEqual(probe.GRID7_DEFAULT, (1.0, 1.5, 2.0, 3.0))

    def test_empty_distance_cell_is_nan(self):
        text = probe.summarize([row("injection", 33.0, 1.0, 2.0)])
        self.assertIn("at 80 au: nan (0 copies)", text)
        self.assertIn("ratio 80 au over 33 au: nan", text)


class TasksTest(unittest.TestCase):
    """tasks() takes each grid7 injection exactly once and one reversed maximum per core."""

    C0, R0 = 45, 1

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.binned = root / "binned"
        self.binned.mkdir()
        (self.binned / "bins.json").write_text(json.dumps({"columns": [self.C0, 2092], "rows": [self.R0, 2048]}))
        self.admitted = root / "V4"
        self.admitted.mkdir()
        core = probe.b.CORE
        reverse = "".join(
            f"{i},{j}\t1\tsnr\t5.0\t{self.C0 + core * i + 128}\t{self.R0 + core * j + 128}\t30.0\t0\t0\n"
            for j in range(8)
            for i in range(8)
        )
        with gzip.open(self.admitted / "peaks-reverse.tsv.gz", "wt") as handle:
            handle.write(
                "core\trank\tstatistic\tvalue\tcolumn\trow\tdelta_au\tv_east_au_day\tv_north_au_day\n" + reverse
            )
        (self.admitted / "admission.tsv").write_text("core\tcolumn\trow\tscore\tplain\tdelta_au\tv_east\tv_north\n")
        self.grid = probe.b.grid7_injections(self.C0, self.R0)

    def tearDown(self):
        self.tmp.cleanup()

    def write_grid(self, rows):
        body = "".join(f"{c}\t{r}\t{f}\t{d}\t1\t9.0\t9.0\tTrue\tTrue\n" for c, r, f, d in rows)
        (self.admitted / "injections-grid7.tsv").write_text("column\trow\tfactor\tdelta_au\tshell\ta\tb\tc\td\n" + body)

    def test_complete_grid(self):
        self.write_grid(self.grid)
        work = probe.tasks(self.binned, self.binned, "V4", self.admitted)
        kinds = [w[3] for w in work]
        self.assertEqual(kinds.count("reverse"), 64)
        self.assertEqual(sum(len(w[6]) for w in work if w[3] == "grid7"), len(self.grid))

    def test_duplicate_row_in_place_of_a_missing_one_is_refused(self):
        self.write_grid([self.grid[0], *self.grid[:-1]])
        with self.assertRaises(SystemExit):
            probe.tasks(self.binned, self.binned, "V4", self.admitted)


if __name__ == "__main__":
    unittest.main()
