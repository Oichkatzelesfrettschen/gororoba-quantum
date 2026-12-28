"""Tests of the stamp-width reader and of the stamp tasks of another CCD."""

from __future__ import annotations

import gzip
import json
import sys
import tempfile
import unittest
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
STAR = ROOT / "docs/evidence/tess-tglc-star-model"
sys.path.insert(0, str(STAR))
sys.path.insert(0, str(STAR / "stamp-width"))

import blind_s19_ccd3_shape as probe  # noqa: E402
import stamp_width as sw  # noqa: E402

HEADER = "\t".join(
    (
        "group",
        "core",
        "cube",
        "column",
        "row",
        "distance_au",
        "peak_score",
        "sigma",
        "sigma_error",
        "epsf_chi2",
        "centroid_offset",
        "epsf_sigma",
        "bins",
        "factor",
        "recovered_shell",
        "epsf_amplitude",
    )
)


def stamp(group: str, sigma: float, score: float = 7.0, distance: float = 45.0, column: int = 10) -> str:
    cells = (group, "0,0", "forward", column, 20, distance, score, sigma, 0.01, 1.0, 0.1, 0.5, 190, 0.55, True, 1e-5)
    return "\t".join(map(str, cells))


class Reader(unittest.TestCase):
    def folder(self, candidates: list[str], injected_sigma: tuple[float, ...] = (0.5, 0.6)) -> Path:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        folder = Path(scratch.name)
        nulls = [
            stamp("null", 0.5 * w, distance=d)
            for w, d in zip((1.0, 1.6, 1.8, 2.0, 2.2, 2.4, 2.6, 2.8, 3.0, 3.2), (45.0, 80.0) * 5, strict=True)
        ]
        like = [stamp("recovered", 0.5 * w) for w in (0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7)]
        bright = [stamp("recovered", 0.45, score=12.0), stamp("recovered", float("nan"), score=7.0)]
        injected = [stamp("injection", sigma) for sigma in injected_sigma]
        (folder / "stamps-x.tsv").write_text("\n".join([HEADER, *injected, *nulls, *like, *bright, *candidates]) + "\n")
        return folder

    def test_the_sets_their_quantiles_and_the_share_of_pairs(self) -> None:
        folder = self.folder([stamp("candidate", 0.55)])
        text = sw.tables(folder)["width.tsv"].splitlines()
        self.assertEqual(text[0].split("\t"), list(sw.WIDTH_COLUMNS))
        cells = {line.split("\t")[1]: line.split("\t") for line in text[1:]}
        self.assertEqual(cells["null"][2:], ["10", "10", "2.300", "1.540", "3.020", "-"])
        self.assertEqual(cells["null far"][2:5], ["5", "5", "2.400"])
        self.assertEqual(cells["recovered"][2:4], ["12", "11"])
        self.assertEqual(cells["recovered like"][2:5], ["11", "10", "1.250"])
        # Of the 100 pairs, the null of width 1.0 loses to seven recovered and ties one, and the null of 1.6 loses
        # to one and ties one.
        self.assertEqual(cells["recovered like"][7], f"{(100 - 7.5 - 1.5) / 100:.3f}")
        self.assertAlmostEqual(sw.quantile([1.0, 2.0, 4.0], 0.75), 3.0)
        self.assertEqual(sw.auc([2.0, 2.0], [1.0, 2.0]), 0.75)

    def test_the_verdict_of_a_narrow_a_wide_and_a_middling_candidate(self) -> None:
        folder = self.folder(
            [
                stamp("candidate", 0.55, column=1),
                stamp("candidate", 1.3, column=2),
                stamp("candidate", 0.82, column=3),
                stamp("candidate", float("nan"), column=4),
            ]
        )
        rows = [line.split("\t") for line in sw.tables(folder)["candidates.tsv"].splitlines()[1:]]
        by = {r[2]: r for r in rows}
        self.assertEqual(by["1"][7:], ["1.100", "10", "0.100", "10", "0.700", "source-like"])
        self.assertEqual(by["2"][7:], ["2.600", "10", "0.700", "10", "0.000", "null-like"])
        # Wider than all but a tenth of the recovered and as narrow as two of ten nulls: between the sets.
        self.assertEqual(by["3"][7:], ["1.640", "10", "0.200", "10", "0.100", "undecided"])
        self.assertEqual(by["4"][7:], ["nan", "10", "", "10", "", "no fit"])
        self.assertEqual((sw.verdict(0.05, 0.05), sw.verdict(0.5, 0.5)), ("undecided", "undecided"))

    def test_a_candidate_gets_no_verdict_where_the_injected_width_control_fails(self) -> None:
        narrow = [stamp("candidate", 0.55, column=1), stamp("candidate", float("nan"), column=4)]
        for sigmas, word in (
            ((2.5, 2.5), "no verdict"),
            ((0.4, 0.4), "no verdict"),
            ((float("nan"),), "no verdict"),
            ((0.45, 0.45), "source-like"),
            ((0.7, 0.7), "source-like"),
        ):
            rows = sw.tables(self.folder(narrow, sigmas))["candidates.tsv"].splitlines()[1:]
            by = {r.split("\t")[2]: r.split("\t") for r in rows}
            # The shares stay in the table; the verdict alone is withheld.
            self.assertEqual(by["1"][7:], ["1.100", "10", "0.100", "10", "0.700", word], sigmas)
            self.assertEqual(by["4"][-1], "no fit")
        self.assertTrue(sw.control_holds([0.9]) and sw.control_holds([1.4, 1.4]))
        self.assertFalse(sw.control_holds([0.899]) or sw.control_holds([1.401]) or sw.control_holds([]))

    def test_the_verdict_at_the_share_and_the_last_quantile(self) -> None:
        # SHARE of the nulls as narrow still counts as source-like and does not count as null-like.
        self.assertEqual(sw.verdict(sw.SHARE, sw.SHARE), "source-like")
        self.assertEqual(sw.verdict(sw.SHARE, 0.05), "undecided")
        self.assertEqual(sw.verdict(0.11, 0.05), "null-like")
        self.assertEqual(sw.verdict(0.05, 0.0999), "undecided")
        self.assertEqual(sw.quantile([1.0, 2.0, 4.0], 1.0), 4.0)

    def test_a_table_without_two_fitted_nulls_is_refused(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        (Path(scratch.name) / "stamps-x.tsv").write_text(
            "\n".join([HEADER, stamp("null", 1.0), stamp("recovered", 0.5), stamp("recovered", 0.6)]) + "\n"
        )
        with self.assertRaisesRegex(SystemExit, "fewer than two fitted"):
            sw.tables(Path(scratch.name))


class OtherCcdTasks(unittest.TestCase):
    """tasks() for a CCD named by options: the five-column injections table, the setup and the recovered peaks."""

    C0, R0 = 45, 1

    def setUp(self) -> None:
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        root = Path(self.scratch.name)
        self.binned = root / "binned"
        self.binned.mkdir()
        (self.binned / "bins.json").write_text(json.dumps({"columns": [self.C0, 2092], "rows": [self.R0, 2048]}))
        self.admitted = root / "admit"
        self.admitted.mkdir()
        core = probe.b.CORE
        header = "core\trank\tstatistic\tvalue\tcolumn\trow\tdelta_au\tv_east_au_day\tv_north_au_day\n"
        reverse = "".join(
            f"{i},{j}\t1\tsnr\t5.0\t{self.C0 + core * i + 128}\t{self.R0 + core * j + 128}\t30.0\t0\t0\n"
            for j in range(8)
            for i in range(8)
        )
        with gzip.open(self.admitted / "peaks-reverse.tsv.gz", "wt") as handle:
            handle.write(header + reverse)
        (self.admitted / "admission.tsv").write_text(
            "core\tcolumn\trow\tscore\tplain\tdelta_au\tv_east\tv_north\n0,7\t213\t1966\t6.994\t9.8\t77.812\t-3e-4\t6e-4\n"
        )
        self.addCleanup(setattr, probe.b, "GRID7_FACTORS", probe.b.GRID7_FACTORS)
        probe.b.GRID7_FACTORS = probe.FAINT
        self.grid = probe.b.grid7_injections(self.C0, self.R0)
        self.listed = root / "injections.tsv"
        body = "".join(f"{c}\t{r}\t{f}\t{d}\t6.110\n" for c, r, f, d in self.grid)
        self.listed.write_text("column\trow\tfactor_of_0.91_e_s\tdelta_au\tpeak_score\n" + body)
        first, second = self.grid[0], self.grid[1]
        peaks = (
            f"0,0\t1\tsnr\t7.5\t{first[0] + 1}\t{first[1]}\t36.3\t1e-3\t2e-3\n"
            f"0,0\t2\tsnr\t6.5\t{first[0]}\t{first[1] + 2}\t39.9\t0\t0\n"
            f"0,0\t3\trobust\t9.5\t{second[0]}\t{second[1]}\t39.9\t0\t0\n"
            f"0,0\t4\tsnr\t6.0\t{second[0] + 3}\t{second[1]}\t39.9\t0\t0\n"
        )
        with gzip.open(self.admitted / "peaks-grid7.tsv.gz", "wt") as handle:
            handle.write(header + peaks)

    def test_the_setup_rides_on_every_task_and_the_recovered_peak_is_the_largest_within_reach(self) -> None:
        setup = (2, 3, probe.FAINT)
        work = probe.tasks(self.binned, self.binned, "V4", self.admitted, setup, self.listed, recovered=True)
        self.assertTrue(all(w[7:] == setup for w in work))
        self.assertEqual([w[3] for w in work].count("reverse"), 64)
        self.assertEqual(
            [(w[3], w[4], w[5], w[6][0][0], w[6][0][1], w[6][0][2]) for w in work[:1]],
            [("forward", 0, 7, "candidate", 213, 1966)],
        )
        grid7 = [item for w in work if w[3] == "grid7" for item in w[6]]
        self.assertEqual(sum(item[0] == "injection" for item in grid7), len(self.grid))
        first = self.grid[0]
        # The robust row and the snr row three pixels off give the second injection no recovered peak.
        self.assertEqual(
            [item for item in grid7 if item[0] == "recovered"],
            [("recovered", first[0] + 1, first[1], 36.3, 1e-3, 2e-3, 7.5, first[2], True)],
        )

    def test_without_the_option_the_tasks_are_those_of_the_first_form(self) -> None:
        work = probe.tasks(self.binned, self.binned, "V4", self.admitted, injections=self.listed)
        self.assertTrue(all(len(w) == 7 for w in work))
        self.assertFalse(any(item[0] == "recovered" for w in work if w[3] == "grid7" for item in w[6]))


@pytest.mark.audit
class RetainedWidths(unittest.TestCase):
    def test_the_retained_tables_are_the_recomputation(self) -> None:
        folder = STAR / "stamp-width" / "tables"
        for name, text in sw.tables(folder).items():
            self.assertEqual((folder / name).read_text(), text, name)


if __name__ == "__main__":
    unittest.main()
