"""Tests of the recovery by flux and distance at one false-alarm threshold."""

from __future__ import annotations

import math
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import pytest

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "docs/evidence/tess-tglc-star-model/background-box-size"
sys.path.insert(0, str(FOLDER))

import background_box_size as bbs  # noqa: E402
import completeness as cp  # noqa: E402

FACTORS, DISTANCES = ("0.55", "0.65", "0.75", "0.85"), ("33.0", "45.0", "60.0", "80.0")


def write_folder(folder: Path, score: dict[str, float], forced_less: float = 0.2) -> None:
    """A folder of sixteen injections a cell whose printed peak is score[factor] at every distance and size.

    The forced reads of column 0 at 33 au lack the last segment of their flux.
    """
    maxima = "core\tvalue\n" + "".join(f"{i},0\t{6.0 + 0.01 * i:.4f}\n" for i in range(64))
    forced = ["\t".join((*bbs.KEY, "box_px", "kind", "snr", "null_scale", "flux_5", "flux_6"))]
    for size in cp.SIZES:
        lines = ["\t".join((*bbs.KEY, "peak_score"))]
        for f in FACTORS:
            for d in DISTANCES:
                for n in range(cp.CELL):
                    key = (str(n), d.split(".")[0], f, d)
                    lines.append("\t".join((*key, f"{score[f]:.3f}")))
                    last = "nan" if (n, d) == (0, "33.0") else "1.0"
                    read = (f"{score[f] - forced_less:.4f}", "1.4", "1.0", last)
                    forced.append("\t".join((*key, str(size), "injected", *read)))
                    forced.append("\t".join((*key, str(size), "displaced", "9.0", "2.0", "nan", "nan")))
        (folder / f"injections-grid7-b{size}.tsv").write_text("\n".join(lines) + "\n")
        (folder / f"reverse-core-maxima-b{size}.tsv").write_text(maxima)
    (folder / "forced-tracks.tsv").write_text("\n".join(forced) + "\n")


class Threshold(unittest.TestCase):
    def test_the_threshold_is_the_median_of_the_largest_draw(self) -> None:
        values = [6.0 + 0.01 * i for i in range(64)]
        location, scale = bbs.gumbel_fit(values)
        # The law of the largest of n draws is the same law moved by scale ln n; its median lies -scale ln ln 2 on.
        expected = location + scale * math.log(64) - scale * math.log(math.log(2.0))
        self.assertAlmostEqual(cp.median_threshold(values), expected)
        self.assertGreater(cp.median_threshold(values), max(values))
        share = math.exp(-math.exp(-(cp.median_threshold(values) - location) / scale)) ** 64
        self.assertAlmostEqual(share, 0.5)

    def test_the_crossing_of_one_half(self) -> None:
        self.assertEqual(cp.crossing([(0.55, 0.25), (0.65, 0.75), (0.75, 0.9), (0.85, 1.0)]), "0.600")
        self.assertEqual(cp.crossing([(0.85, 1.0), (0.55, 0.3), (0.65, 0.4), (0.75, 0.5)]), "0.750")
        self.assertEqual(cp.crossing([(0.55, 0.5), (0.65, 0.4)]), "under 0.55")
        self.assertEqual(cp.crossing([(0.55, 0.1), (0.65, 0.2), (0.75, 0.3), (0.85, 0.49)]), "over 0.85")
        # The first crossing stands where the share falls again.
        self.assertEqual(cp.crossing([(0.55, 0.4), (0.65, 0.6), (0.75, 0.4), (0.85, 0.8)]), "0.600")


class Tables(unittest.TestCase):
    def test_the_counts_by_factor_and_distance(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            limit = cp.median_threshold([6.0 + 0.01 * i for i in range(64)])
            # The two bright factors lie above the threshold by the list; the forced read of one of them does not.
            write_folder(folder, {"0.55": 5.0, "0.65": limit - 0.01, "0.75": limit + 0.1, "0.85": limit + 1.0})
            found = cp.tables(folder)
            rows = [
                dict(zip(cp.COLUMNS, line.split("\t"), strict=True))
                for line in found["completeness.tsv"].splitlines()[1:]
            ]
            self.assertEqual(len(rows), 3 * 25)
            first = [r for r in rows if r["box_px"] == "15"]
            cell = {(r["factor_of_0.91_e_s"], r["delta_au"]): r for r in first}
            self.assertEqual((cell["0.75", "33.0"]["listed"], cell["0.75", "33.0"]["forced"]), ("16", "0"))
            self.assertEqual((cell["0.85", "80.0"]["listed"], cell["0.85", "80.0"]["forced"]), ("16", "16"))
            self.assertEqual((cell["0.65", cp.ALL]["injections"], cell["0.65", cp.ALL]["listed"]), ("64", "0"))
            self.assertEqual((cell[cp.ALL, "45.0"]["listed"], cell[cp.ALL, "45.0"]["forced"]), ("32", "16"))
            total = cell[cp.ALL, cp.ALL]
            self.assertEqual((total["injections"], total["listed"], total["forced"]), ("256", "128", "64"))
            self.assertEqual((total["listed_share"], total["forced_share"]), ("0.500", "0.250"))
            limits = [line.split("\t") for line in found["completeness-limit.tsv"].splitlines()[1:]]
            self.assertEqual(
                limits[0][2:], ["0.69", "128", "64", "0.500", "0.700", "0.800", "0", "0", "1"] + limits[0][11:]
            )
            self.assertEqual(limits[0][12], "1.400")
            self.assertAlmostEqual(float(limits[0][11]), 0.5 * (2.0 * limit - 0.01 + 0.1) - 0.2, places=3)
            self.assertEqual(cp.failed(found["completeness-controls.tsv"]), [])
            places = [line.split("\t") for line in found["completeness-places.tsv"].splitlines()[1:]]
            self.assertEqual(len(places), 3 * 4 * 16)
            # Four factors a column and distance: two listed, one forced; a displaced read without flux is not counted.
            self.assertEqual(places[0], ["15", "33.0", "0", "4", "2", "1", "4"])
            self.assertEqual(places[1], ["15", "33.0", "1", "4", "2", "1", "0"])
            self.assertEqual(places[16], ["15", "45.0", "0", "4", "2", "1", "0"])

    def test_the_paired_counts_against_the_first_size(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            limit = cp.median_threshold([6.0 + 0.01 * i for i in range(64)])
            write_folder(folder, {"0.55": 5.0, "0.65": 5.0, "0.75": limit + 0.1, "0.85": limit + 1.0})
            # At 7 px the faintest factor rises above the threshold and the brightest falls under it.
            path = folder / "injections-grid7-b7.tsv"
            text = path.read_text().replace("\t0.55\t33.0\t5.000", f"\t0.55\t33.0\t{limit + 0.5:.3f}")
            path.write_text(text.replace(f"\t0.85\t80.0\t{limit + 1.0:.3f}", "\t0.85\t80.0\t5.000"))
            limits = [line.split("\t") for line in cp.tables(folder)["completeness-limit.tsv"].splitlines()[1:]]
            self.assertEqual([row[8:11] for row in limits], [["0", "0", "1"], ["0", "0", "1"], ["16", "16", "1"]])
            path.write_text(text)
            limits = [line.split("\t") for line in cp.tables(folder)["completeness-limit.tsv"].splitlines()[1:]]
            self.assertEqual(limits[2][8:11], ["16", "0", f"{2.0 / 2.0**16:.2g}"])

    def test_a_printed_peak_within_the_rounding_of_the_threshold_is_not_found(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            limit = cp.median_threshold([6.0 + 0.01 * i for i in range(64)])
            edge = round(limit, 3) + 0.0
            write_folder(folder, {"0.55": 5.0, "0.65": 5.0, "0.75": 5.0, "0.85": edge})
            total = cp.tables(folder)["completeness.tsv"].splitlines()[25].split("\t")
            self.assertEqual(total[5], "0")

    def test_the_controls_fail_on_an_uneven_cell_and_on_another_law(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            write_folder(folder, dict.fromkeys(FACTORS, 5.0))
            path = folder / "injections-grid7-b9.tsv"
            path.write_text("\n".join(path.read_text().splitlines()[:-1]) + "\n")
            (folder / "threshold-law.tsv").write_text("box_px\tT\trecovered_at_T\n15\t9.000\t0\n7\t6.944\t3\n")
            bad = cp.failed(cp.tables(folder)["completeness-controls.tsv"])
            self.assertEqual([line.split("\t")[:2] for line in bad], [["C1", "15"], ["C2", "9"], ["C1", "7"]])

    def test_a_lattice_that_lacks_a_distance_fails_before_a_table_is_written(self) -> None:
        engine = (FOLDER.parent / "blind_search_ccd.py").read_text()
        self.assertIn(f"GRID7_DISTANCES = {cp.DISTANCES}\n", engine)

        def without(path: Path, mark: str) -> None:
            path.write_text("".join(line for line in path.read_text().splitlines(keepends=True) if mark not in line))

        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            write_folder(folder, dict.fromkeys(FACTORS, 5.0))
            # At 7 px the list and the forced reads both lack 80 au: the cells that remain are even.
            without(folder / "injections-grid7-b7.tsv", "\t80.0\t")
            without(folder / "forced-tracks.tsv", "\t80.0\t7\t")
            bad = cp.failed(cp.tables(folder)["completeness-controls.tsv"])
            self.assertEqual([line.split("\t")[:2] for line in bad], [["C2", "7"]])
            with mock.patch.object(sys, "argv", ["completeness.py", str(folder)]), self.assertRaises(SystemExit):
                cp.main()
            self.assertFalse((folder / "completeness.tsv").exists())
            # Every size lacks it: the places agree between sizes and the lattice is still not whole.
            for size in (15, 9):
                without(folder / f"injections-grid7-b{size}.tsv", "\t80.0\t")
            without(folder / "forced-tracks.tsv", "\t80.0\t")
            bad = cp.failed(cp.tables(folder)["completeness-controls.tsv"])
            self.assertEqual([line.split("\t")[:2] for line in bad], [["C2", "15"], ["C2", "9"], ["C2", "7"]])


@pytest.mark.audit
class RetainedCompleteness(unittest.TestCase):
    def test_the_tables_are_the_recomputation_and_the_controls_hold(self) -> None:
        for name in ("tables", "tables-ccd4", "tables-cam3-ccd2"):
            found = cp.tables(FOLDER / name)
            for table, text in found.items():
                self.assertEqual((FOLDER / name / table).read_text(), text, f"{name}/{table}")
            self.assertEqual(cp.failed(found["completeness-controls.tsv"]), [], name)


if __name__ == "__main__":
    unittest.main()
