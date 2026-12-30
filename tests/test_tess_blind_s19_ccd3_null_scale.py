"""Pixel placement and seed references of the CCD 3 empirical-null probe."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "docs" / "evidence" / "tess-tglc-star-model"))
import blind_s19_ccd3_null_scale as ns  # noqa: E402


class PlacementTest(unittest.TestCase):
    def setUp(self) -> None:
        self.previous_ccd = ns.b.CCD
        ns.b.set_ccd(3)
        self.directory = tempfile.TemporaryDirectory()
        self.binned = Path(self.directory.name)
        (self.binned / "bins.json").write_text(json.dumps({"columns": [45, 2092], "rows": [1, 2048]}))

    def tearDown(self) -> None:
        self.directory.cleanup()
        ns.b.set_ccd(self.previous_ccd)

    def test_every_point_lies_in_its_core(self) -> None:
        for i, j, _, column, row, *_ in ns.POINTS:
            y, x = ns.window_index(self.binned, i, j, column, row)
            self.assertTrue(0 <= y < ns.b.CORE and 0 <= x < ns.b.CORE)

    def test_pixel_outside_the_core_raises(self) -> None:
        with self.assertRaises(SystemExit):
            ns.window_index(self.binned, 5, 7, 196, 1158)


class DrawTest(unittest.TestCase):
    def test_fresh_draws_use_unspent_ledger_indices(self) -> None:
        refs = [ref for _, _, ref in ns.DRAWS if ref is not None]
        self.assertEqual([int(r.rsplit("#", 1)[1]) for r in refs], [11, 12, 13, 14, 15, 0])
        self.assertEqual(ns.qrng_seeds.resolve(refs[0])[0], 17723)
        self.assertEqual(ns.qrng_seeds.resolve(refs[-1])[0], 63111)
        self.assertEqual(len({ns.qrng_seeds.resolve(r)[1:] for r in refs}), len(refs))

    def test_counts(self) -> None:
        self.assertEqual([c for _, c, _ in ns.DRAWS], [24, 24, 24, 24, 24, 24, 200])


if __name__ == "__main__":
    unittest.main()
