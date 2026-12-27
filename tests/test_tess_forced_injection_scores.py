"""Tests of the long-list scores of the injections a core's peak list cuts off."""

from __future__ import annotations

import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "docs/evidence/tess-tglc-star-model/background-box-size"
sys.path.insert(0, str(FOLDER))

import background_box_size as bbs  # noqa: E402
import forced_injection_scores as fis  # noqa: E402

CORE_HEADER = (
    "core\trank\tstatistic\tvalue\tcolumn\trow\tdelta_au\tv_east_au_day\tv_north_au_day\tother\torbit1\torbit2\tshare1"
)
# Two injections in each of the cores 0,0 and 1,0, and one in core 2,0 that every size scores.
PLACES = ((109, 65), (237, 65), (365, 65), (493, 65), (621, 65))
SCORES = {15: ("6.000", "nan", "5.500", "nan", "6.200"), 7: ("6.300", "5.900", "nan", "nan", "6.400")}
MAXIMA = "core\tvalue\n0,0\t5.5000\n1,0\t6.5000\n2,0\t6.0000\n"


def core_file(core: str, peaks: list[tuple[int, str, float, int, int]]) -> str:
    lines = [CORE_HEADER]
    for rank, statistic, value, column, row in peaks:
        lines.append(f"{core}\t{rank}\t{statistic}\t{value:.4f}\t{column}\t{row}\t45.000\t0\t0\t9.0\t5.0\t5.0\t0.5")
    return "\n".join(lines) + "\n"


class Forced(unittest.TestCase):
    def setUp(self) -> None:
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        root = Path(self.scratch.name)
        self.tables = root / "tables"
        self.tables.mkdir()
        for size, scores in SCORES.items():
            lines = ["\t".join((*bbs.KEY, "peak_score"))]
            lines += [f"{c}\t{r}\t0.55\t45.0\t{s}" for (c, r), s in zip(PLACES, scores, strict=True)]
            (self.tables / f"injections-grid7-b{size}.tsv").write_text("\n".join(lines) + "\n")
            (self.tables / f"reverse-core-maxima-b{size}.tsv").write_text(MAXIMA)
        self.outs = {}
        long = {
            15: {
                "0,0": [
                    (1, "snr", 6.0004, 110, 65),
                    (2, "robust", 9.0, 237, 65),
                    (240, "snr", 4.2, 238, 66),
                    (241, "snr", 3.0, 50, 50),
                ],
                "1,0": [
                    (1, "snr", 5.4998, 365, 64),
                    (2, "snr", 5.0, 300, 20),
                    (900, "snr", 3.3, 493, 67),
                    (901, "snr", 3.2, 400, 9),
                ],
            },
            7: {
                "0,0": [(1, "snr", 6.3001, 109, 65), (2, "snr", 5.9003, 237, 66), (3, "snr", 3.1, 50, 50)],
                "1,0": [(1, "snr", 5.2, 300, 20), (350, "snr", 4.6, 366, 65), (351, "snr", 3.4, 496, 65)],
            },
        }
        for size, cores in long.items():
            out = root / f"out{size}"
            folder = out / f"search3-{fis.variant_of(size)}-grid7"
            folder.mkdir(parents=True)
            for core, peaks in cores.items():
                (folder / f"core-{core.replace(',', '-')}.tsv").write_text(core_file(core, peaks))
            self.outs[size] = out

    def rows(self) -> list[dict[str, str]]:
        (self.tables / "forced-injections.tsv").write_text(fis.table(bbs.rule_sizes(self.tables), self.outs))
        return bbs.read(self.tables / "forced-injections.tsv")

    def test_wanted_names_the_cores_with_an_injection_that_a_size_does_not_score(self) -> None:
        self.assertEqual(fis.wanted(bbs.rule_sizes(self.tables)), ["0 0", "1 0"])
        self.assertEqual((fis.variant_of(15), fis.variant_of(7)), ("V4", "V4b7"))

    def test_the_table_gives_each_injection_of_a_core_read_its_largest_snr_peak_within_reach(self) -> None:
        rows = self.rows()
        self.assertEqual(len(rows), 8)
        cells = {
            (r["box_px"], r["column"]): (r["retained"], r["forced"], r["rank"], r["list_rows"], r["list_end"])
            for r in rows
        }
        self.assertEqual(cells["15", "109"], ("6.000", "6.0004", "1", "3", "3.0000"))
        # The robust row at the place is not an snr peak; the snr row a pixel away is the peak.
        self.assertEqual(cells["15", "237"], ("nan", "4.2000", "240", "3", "3.0000"))
        self.assertEqual(cells["15", "493"], ("nan", "3.3000", "900", "4", "3.2000"))
        # At 7 by 7 the nearest peak of the last injection lies 3 pixels off, beyond reach.
        self.assertEqual(cells["7", "493"], ("nan", "nan", "", "3", "3.4000"))
        self.assertEqual(cells["7", "365"], ("nan", "4.6000", "350", "3", "3.4000"))

    def test_the_filled_sizes_take_the_long_list_score_where_the_retained_table_has_none(self) -> None:
        tables = bbs.rule_sizes(self.tables)
        filled = fis.filled(tables, self.rows())
        self.assertEqual(
            [r["peak_score"] for r in filled[15].injections], ["6.000", "4.200", "5.500", "3.300", "6.200"]
        )
        self.assertEqual([r["peak_score"] for r in filled[7].injections], ["6.300", "5.900", "4.600", "nan", "6.400"])
        self.assertEqual([r["peak_score"] for r in tables[15].injections], list(SCORES[15]))
        texts = fis.paired(self.tables)
        self.assertEqual(texts["paired-forced.tsv"], bbs.paired(filled))
        self.assertEqual(texts["missing-forced.tsv"], bbs.missing(filled))
        self.assertNotEqual(texts["paired-forced.tsv"], bbs.paired(tables))

    def test_a_long_list_that_misses_a_retained_score_or_fills_from_inside_the_list_is_refused(self) -> None:
        tables = bbs.rule_sizes(self.tables)
        rows = self.rows()
        moved = [dict(r, forced="6.0010") if r["forced"] == "6.0004" else r for r in rows]
        with self.assertRaisesRegex(SystemExit, "where the retained table has 6.000"):
            fis.filled(tables, moved)
        for near in ("5.9994", "6.0006"):
            with self.assertRaisesRegex(SystemExit, "where the retained table has 6.000"):
                fis.filled(tables, [dict(r, forced=near) if r["forced"] == "6.0004" else r for r in rows])
        fis.filled(tables, [dict(r, forced="5.9995") if r["forced"] == "6.0004" else r for r in rows])
        gone = [dict(r, forced="nan", rank="") if r["forced"] == "6.0004" else r for r in rows]
        with self.assertRaisesRegex(SystemExit, "where the retained table has 6.000"):
            fis.filled(tables, gone)
        inside = [dict(r, rank="200") if r["rank"] == "240" else r for r in rows]
        with self.assertRaisesRegex(SystemExit, "inside the retained list"):
            fis.filled(tables, inside)

    def test_a_long_list_table_that_is_not_one_row_an_injection_owed_is_refused(self) -> None:
        tables = bbs.rule_sizes(self.tables)
        rows = self.rows()
        with self.assertRaisesRegex(SystemExit, "twice"):
            fis.filled(tables, [*rows, rows[0]])
        with self.assertRaisesRegex(SystemExit, "lacks 1 injections and holds 0 others"):
            fis.filled(tables, rows[1:])
        with self.assertRaisesRegex(SystemExit, "lacks 8 injections"):
            fis.filled(tables, [])
        other = [dict(r, retained="6.100") if r["retained"] == "6.000" else r for r in rows]
        with self.assertRaisesRegex(SystemExit, "another retained score"):
            fis.filled(tables, other)
        # A row that hides a retained score behind nan would let the long list overwrite it.
        hidden = [dict(r, retained="nan") if r["retained"] == "6.000" else r for r in rows]
        with self.assertRaisesRegex(SystemExit, "another retained score"):
            fis.filled(tables, hidden)

    def test_the_sources_name_each_core_file_read_by_its_digest_and_snr_rows(self) -> None:
        lines = fis.sources(bbs.rule_sizes(self.tables), self.outs).splitlines()
        self.assertEqual(lines[0].split("\t"), list(fis.SOURCE_COLUMNS))
        self.assertEqual(
            [tuple(r.split("\t")[:3]) for r in lines[1:]],
            [("7", "0,0", "3"), ("7", "1,0", "3"), ("15", "0,0", "3"), ("15", "1,0", "4")],
        )
        path = self.outs[15] / "search3-V4-grid7" / "core-0-0.tsv"
        self.assertEqual(lines[3].split("\t")[3], hashlib.sha256(path.read_bytes()).hexdigest())
        path.write_text(path.read_text().replace("6.0004", "6.0003"))
        self.assertNotEqual(fis.sources(bbs.rule_sizes(self.tables), self.outs).splitlines()[3], lines[3])

    def test_an_output_folder_without_core_files_is_refused(self) -> None:
        empty = Path(self.scratch.name) / "empty"
        (empty / "search3-V4-grid7").mkdir(parents=True)
        with self.assertRaisesRegex(SystemExit, "holds no core file"):
            fis.table(bbs.rule_sizes(self.tables), {15: empty})


@pytest.mark.audit
class RetainedLongLists(unittest.TestCase):
    def test_the_filled_tables_of_both_ccds_are_the_recomputation(self) -> None:
        for name, cells in (("tables", 180), ("tables-ccd4", 300)):
            folder = FOLDER / name
            self.assertEqual(len(bbs.read(folder / "forced-injections.tsv")), cells)
            cores = {(r["box_px"], r["core"]) for r in bbs.read(folder / "forced-injections.tsv")}
            named = [(r["box_px"], r["core"]) for r in bbs.read(folder / "forced-sources.tsv")]
            self.assertEqual((len(named), set(named)), (len(cores), cores))
            for table, text in fis.paired(folder).items():
                self.assertEqual((folder / table).read_text(), text, f"{name}/{table}")


if __name__ == "__main__":
    unittest.main()
