"""Controls of the Cayley-Dickson shuffle null: image order, dropped bins and the paired reader."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model"))
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model/cd-shuffle-null"))
import blind_search_ccd as ccd  # noqa: E402
import t4_controls_analyze as reader  # noqa: E402
import t4_controls_table as table  # noqa: E402


class OrderControls(unittest.TestCase):
    def images(self, n=189):
        u = np.arange(1.0, n + 1)[:, None, None] * np.ones((1, 2, 3))
        return u, 2 * u, 3 * u

    def test_flip_reverses_all_three_images(self) -> None:
        for before, after in zip(self.images(), ccd.apply_order_control(*self.images(), "flip"), strict=True):
            np.testing.assert_array_equal(after, before[::-1])

    def test_dropped_bins_are_the_originals_the_shuffle_never_reads(self) -> None:
        # Images of the reversed cube: position r holds original bin 188 - r.
        reversed_images = tuple(x[::-1].copy() for x in self.images())
        for unit, lost in ((9, [180, 182, 183]), (37, [152, 154, 155]), (121, list(range(128, 189)))):
            u, f, w = ccd.apply_order_control(*reversed_images, f"revd{unit}")
            gone = sorted(188 - int(r) for r in np.flatnonzero(w[:, 0, 0] == 0))
            self.assertEqual(gone, lost)
            source, _ = ccd.cd_shuffle(189, unit, False)
            self.assertEqual(sorted(set(range(189)) - set(source[source >= 0].tolist())), lost)
            for x, before in zip((u, f, w), reversed_images, strict=True):
                np.testing.assert_array_equal(x[w[:, 0, 0] > 0], before[w[:, 0, 0] > 0])
                self.assertEqual(np.count_nonzero(x[w[:, 0, 0] == 0]), 0)

    def test_background_windows_commute_with_reversal(self) -> None:
        from tess.blind_search import clean_cube

        # A cube with a gap, missing pixels and unequal spacing: the background of the reversed cube is the reversed
        # background, bit for bit.
        n = 60
        t = np.arange(n) * 0.125 + np.where(np.arange(n) >= 31, 1.6, 0.0) + 1e-4 * np.sin(np.arange(n))
        cube = np.sin(np.arange(n * 20, dtype=float) ** 1.3).reshape(n, 4, 5)
        cube[7:15, 1, 2] = np.nan
        ahead = clean_cube(cube, t, t_max_days=3.0)
        back = clean_cube(cube[::-1].copy(), (t[0] + t[-1]) - t[::-1], t_max_days=3.0)
        self.assertTrue(np.isfinite(ahead[0]).any())
        for x, y in zip(ahead, back, strict=True):
            np.testing.assert_array_equal(x, y[::-1])

    def test_controls_share_the_preparation_of_their_cube(self) -> None:
        keys = [ccd.preparation_key(m) for m in ("forward", "flip", "cd9", "reverse", "revd37", "revd121")]
        self.assertEqual(keys, ["forward"] * 3 + ["reverse"] * 3)
        self.assertEqual(ccd.split_modes("reverse,revd37,flip"), ["reverse", "revd37", "flip"])

    def test_unit_127_is_the_axis_free_base_of_units_83_and_121(self) -> None:
        # Unit 127 reverses bins 0 to 127, and the three units leave the same positions empty and read the same bins.
        sources = {p: ccd.cd_shuffle(189, p, False)[0] for p in (83, 121, 127)}
        np.testing.assert_array_equal(sources[127][:128], np.arange(128)[::-1])
        for source in sources.values():
            self.assertEqual(sorted(source[:128].tolist()), list(range(128)))
            self.assertTrue(np.all(source[128:] == -1))

    def test_unknown_modes_stop(self) -> None:
        with self.assertRaises(ValueError):
            ccd.apply_order_control(*self.images(), "reverse")
        for mode in ("revd0", "revd", "flip9"):
            with self.assertRaises(SystemExit):
                ccd.search_cmd("binned", "out", mode, [(0, 0)])


class PairedReader(unittest.TestCase):
    def test_readings_at_their_edges(self) -> None:
        for mean, error, expected in (
            (-0.10, 0.033, "carries"),
            (-0.10, 0.034, "unresolved"),
            (-0.099, 0.01, "unresolved"),
            (-0.02, 0.04, "unresolved"),
            (-0.019, 0.04, "below half size"),
            (0.2, 0.05, "below half size"),
        ):
            self.assertEqual(reader.reading(mean, error), expected, (mean, error))

    def test_shift_ties_and_halves(self) -> None:
        ref = {c: 6.0 + n for n, c in enumerate(reader.CORES)}
        result = reader.compare({c: v - (0.5 if c[0] < 4 else 0.0) for c, v in ref.items()}, ref)
        self.assertEqual((result["fraction"], result["ties"], result["halves"]), (0.75, 28, [1.0, 0.5]))
        self.assertAlmostEqual(result["mean"], -0.25)
        self.assertAlmostEqual(result["error"], 0.25 / 55**0.5)
        self.assertEqual(result["reading"], "carries")

    def test_reader_pairs_each_shuffle_with_its_own_dropped_bins(self) -> None:
        import contextlib
        import gzip
        import io
        import tempfile
        from unittest import mock

        shift = {"revd37": -0.01, "revd121": -0.05, "cd127": -0.06, "cds127": -0.07, "cd37": -0.21, "cds37": -0.22}
        shift |= {"cd83": -0.25, "cds83": -0.26, "cd121": -0.27, "cds121": -0.28}
        ref = {c: 6.0 + n for n, c in enumerate(reader.CORES)}

        def rows(values):
            return "core\tstatistic\trank\tvalue\n" + "".join(f"{i},{j}\tsnr\t1\t{v}\n" for (i, j), v in values.items())

        with tempfile.TemporaryDirectory() as name:
            stage2, evidence = Path(name, "stage2"), Path(name, "evidence")
            evidence.mkdir()
            with gzip.open(evidence / "peaks-reverse.tsv.gz", "wt") as h:
                h.write(rows(ref))
            for mode, by in shift.items():
                folder = stage2 / f"search3-V4-{mode}"
                folder.mkdir(parents=True)
                for (i, j), v in ref.items():
                    (folder / f"core-{i}-{j}.tsv").write_text(rows({(i, j): v + by}))
            argv = ["t4_controls_analyze.py", str(stage2), str(evidence)]
            with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(io.StringIO()):
                out = reader.main()
                self.assertEqual(len(out), 18)
                for (mode, base), r in out.items():
                    self.assertAlmostEqual(r["mean"], shift[mode] - shift.get(base, 0.0), msg=f"{mode} {base}")
                bases = {mode: base for mode, base in out if base != "reverse"}
                self.assertEqual({bases[m] for m in ("cd37", "cds37")}, {"revd37"})
                late = ("cd83", "cds83", "cd121", "cds121", "cd127", "cds127")
                self.assertEqual({bases[m] for m in late}, {"revd121"})
                (stage2 / "search3-V4-revd121" / "core-3-4.tsv").unlink()
                with self.assertRaises(FileNotFoundError):
                    reader.main()

    def test_missing_repeated_and_nonfinite_rows_stop(self) -> None:
        row = {"core": "0,1", "statistic": "snr", "rank": "1", "value": "2"}
        for rows in ([], [row, row], [dict(row, value="nan")], [dict(row, value="inf")]):
            with self.assertRaises(SystemExit):
                reader.top(rows, (0, 1))
        self.assertEqual(reader.top([row, dict(row, rank="2", value="1")], (0, 1)), 2.0)


class CoreTable(unittest.TestCase):
    PATH = ROOT / "docs/evidence/tess-tglc-star-model/cd-shuffle-null/t4-controls-core-maxima.tsv"

    def test_table_round_trip_and_pooled_shift(self) -> None:
        import tempfile

        scores = {
            m: {c: 6.0 + 0.25 * k + 0.5 * (n % 2) * (m == "cd9") for n, c in enumerate(reader.CORES)}
            for k, m in enumerate(("reverse", *table.MODES))
        }
        with tempfile.TemporaryDirectory() as name:
            path = Path(name, "table.tsv")
            table.write_table(scores, path)
            self.assertEqual(table.read_table(path), scores)
            path.write_text("\n".join(path.read_text().splitlines()[:-1]) + "\n")
            with self.assertRaises(SystemExit):
                table.read_table(path)
        mean, error = table.pooled(scores, ("cd9", "cds9"), ("reverse",))
        # cd9 lies 0.25 or 0.75 above the base in turn and cds9 0.5, so their average is 0.375 or 0.625.
        self.assertAlmostEqual(mean, 0.5)
        self.assertAlmostEqual(error, 0.125 / 55**0.5)

    def test_kept_table_gives_the_recorded_readings(self) -> None:
        scores = table.read_table(self.PATH)
        expected = {
            ("revd121", "reverse"): (-0.151, "carries"),
            ("revd37", "reverse"): (-0.007, "below half size"),
            ("cd127", "revd121"): (0.014, "below half size"),
            ("cd121", "revd121"): (-0.052, "unresolved"),
            ("flip", "reverse"): (-0.001, "below half size"),
        }
        for (mode, base), (shift, words) in expected.items():
            r = reader.compare(scores[mode], scores[base])
            self.assertEqual((round(r["mean"], 3), r["reading"]), (shift, words), (mode, base))

    def test_score_prints_the_axis_readings(self) -> None:
        import contextlib
        import io
        from unittest import mock

        with (
            mock.patch.object(sys, "argv", ["t4_controls_table.py", "score", str(self.PATH)]),
            contextlib.redirect_stdout(io.StringIO()) as printed,
        ):
            table.main()
        self.assertIn("axis 1: flip - reverse: shift -0.001 +- 0.019", printed.getvalue())
        self.assertIn("axis 2: unit 9, both signs - flip: shift -0.201 +- 0.047 (carries)", printed.getvalue())
        self.assertEqual(
            printed.getvalue().split("exploratory:\n")[1].splitlines(),
            [
                "unit 9, both signs - reverse: -0.202 +- 0.044",
                "unit 9, unsigned - flip: -0.212 +- 0.055",
                "unit 37, both signs - revd37: -0.142 +- 0.044",
                "units 83 and 121, both signs - revd121: -0.078 +- 0.035",
                "units 83 and 121, unsigned - cd127: -0.084 +- 0.040",
                "unit 83, unsigned - cd127: -0.103 +- 0.049",
                "unit 121, unsigned - cd127: -0.066 +- 0.039",
                "units 83 and 121, signed - cds127: -0.049 +- 0.038",
            ],
        )


if __name__ == "__main__":
    unittest.main()
