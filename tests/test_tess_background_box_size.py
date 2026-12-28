"""Box-size recovery table: counts, the paired change, the sign test and the retained files against their inputs."""

from __future__ import annotations

import gzip
import json
import math
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model/background-box-size"))
import background_box_size as bbs  # noqa: E402

TABLES = ROOT / "docs/evidence/tess-tglc-star-model/background-box-size/tables"
RETAINED = ("recovery.tsv", "known-body-changes.tsv", "known-bodies.tsv", "new-peaks.tsv")


def injections(
    scores: list[float], limit: float, flags: dict[int, bool] | None = None, shell: tuple[int, ...] = ()
) -> list[dict[str, str]]:
    """One injection a score, at factor FAINT[n % 4]; the recovery flag is score > limit unless flags overrides it,
    and the places of shell carry the shell flag."""
    rows = []
    for n, score in enumerate(scores):
        flag = (flags or {}).get(n, score > limit)
        rows.append(
            {
                "column": str(10 * n),
                "row": "5",
                "factor_of_0.91_e_s": str(bbs.FAINT[n % 4]),
                "delta_au": "33.0",
                "shell": "1",
                "peak_score_shell": "6.500" if n in shell else "5.500",
                "peak_score": "nan" if math.isnan(score) else f"{score:.3f}",
                "recovered_shell": str(n in shell),
                "recovered_single": str(flag),
            }
        )
    return rows


def thresholds(limit: float) -> list[dict[str, str]]:
    return [{"shell": "1", "R_s": "6.0000"}, {"shell": "all", "R_s": f"{limit:.4f}"}]


def size(
    scores: list[float],
    limit: float,
    core: tuple[float, ...] = (6.0, 5.0, 7.0),
    reverse: tuple[float, ...] = (7.0, 6.0),
    shell: tuple[int, ...] = (),
) -> bbs.Size:
    """Tables of one size: per-core reversed maxima core and reversed peaks reverse beside the injections."""
    peaks = [{"pass": "reverse", "value": str(v)} for v in reverse] + [{"pass": "forward", "value": "99.0"}]
    cores = [{"core": f"0,{n}", "value": str(v)} for n, v in enumerate(core)]
    return bbs.Size(injections(scores, limit, shell=shell), thresholds(limit), peaks, cores)


def peak_file(path: Path, rows: list[tuple[str, float, int, int]]) -> None:
    """A gzipped peak table of (core, value, column, row) snr rows behind one row of another statistic."""
    lines = ["core\tstatistic\tvalue\tcolumn\trow\tdelta_au", "0,0\tplain\t99.0\t1\t1\t33.0"]
    lines += [f"{core}\tsnr\t{value}\t{column}\t{row}\t45.0" for core, value, column, row in rows]
    with gzip.open(path, "wt") as handle:
        handle.write("\n".join(lines) + "\n")


@mock.patch.object(bbs, "RANK", 2)
class RecoveryTable(unittest.TestCase):
    def test_counts_pairs_and_changes_of_a_hand_built_case(self) -> None:
        base = [6.0, 8.0, 5.0, 9.0, 7.5, float("nan"), 6.9, 10.0]
        small = [7.2, 8.8, 5.5, 9.9, 6.6, 7.4, float("nan"), 11.0]
        rows = bbs.summarize(
            {
                15: size(base, 7.0, shell=(1, 3)),
                9: size(small, 7.1, core=(6.6, 5.0, 9.0, 7.0), reverse=(9.0, 6.3, 5.0), shell=(0, 1, 3)),
            }
        )
        reference, other = rows
        self.assertEqual([r["box_px"] for r in rows], ["15", "9"])
        # At 15 px: 8.0, 9.0, 7.5 and 10.0 exceed 7.0. At 9 px: 7.2, 8.8, 9.9, 7.4 and 11.0 exceed 7.1.
        self.assertEqual((reference["recovered"], other["recovered"]), ("4", "5"))
        self.assertEqual((reference["no_peak"], other["no_peak"]), ("1", "1"))
        self.assertEqual((reference["recovered_by_shell"], other["recovered_by_shell"]), ("2", "3"))
        # Places 0 and 5 are gained, place 4 is lost.
        self.assertEqual((other["gained"], other["lost"]), ("2", "1"))
        self.assertEqual(other["sign_test_p"], "1")
        # Factor of place n is FAINT[n % 4]: recovered places 0, 1, 3, 5, 7 give 1, 2, 0, 2.
        self.assertEqual([other[f"recovered_{f}"] for f in bbs.FAINT], ["1", "2", "0", "2"])
        ratios = [7.2 / 6.0, 8.8 / 8.0, 5.5 / 5.0, 9.9 / 9.0, 6.6 / 7.5, 11.0 / 10.0]
        mean = sum(ratios) / 6 - 1
        spread = math.sqrt(sum((r - 1 - mean) ** 2 for r in ratios) / 5)
        self.assertEqual(other["pairs"], "6")
        self.assertEqual(other["mean_change_percent"], f"{100 * mean:.2f}")
        self.assertEqual(other["standard_error_percent"], f"{100 * spread / math.sqrt(6):.2f}")
        # The 9 px scores above the reference threshold 7.0 are five, and above the larger threshold 7.1 also five;
        # of the 15 px scores, 7.5 falls between the two.
        self.assertEqual(
            (other["recovered_at_reference_threshold"], other["recovered_at_largest_threshold"]), ("5", "5")
        )
        self.assertEqual(
            (reference["recovered_at_reference_threshold"], reference["recovered_at_largest_threshold"]), ("4", "4")
        )
        # Null scales: medians of the core maxima 6.0 and 6.8, second reversed peaks 6.0 and 6.3. The reference
        # threshold 7.0 scales to 7.0 * 6.8 / 6.0 = 7.933 (8.8, 9.9, 11.0 above) and 7.0 * 6.3 / 6.0 = 7.35 (four).
        self.assertEqual((reference["reverse_core_median"], other["reverse_core_median"]), ("6.0000", "6.8000"))
        self.assertEqual((reference["reverse_rank"], other["reverse_rank"]), ("6.0000", "6.3000"))
        self.assertEqual((other["recovered_at_core_median_scaled"], other["recovered_at_rank_scaled"]), ("3", "4"))
        self.assertEqual(
            (reference["recovered_at_core_median_scaled"], reference["recovered_at_rank_scaled"]), ("4", "4")
        )

    def test_a_printed_score_counts_as_above_only_beyond_the_rounding_window(self) -> None:
        found: dict[tuple[str, ...], float] = {
            ("a",): 7.167,
            ("b",): 7.168,
            ("c",): 7.1667,
            ("d",): math.nan,
            ("e",): 7.0,
        }
        # 7.167 printed against 7.1667 can be 7.1667 unrounded; 7.168 cannot.
        self.assertEqual(bbs.above(found, 7.1667), {("b",)})
        self.assertEqual(bbs.above({("a",): 7.0}, 7.0), set())

    def test_the_gumbel_fit_returns_the_law_of_its_own_quantiles_and_moves_with_a_shift(self) -> None:
        sample = [6.0 - 0.25 * math.log(-math.log((i + 0.5) / 64)) for i in range(64)]
        location, scale = bbs.gumbel_fit(sample)
        self.assertAlmostEqual(location, 6.0, delta=0.01)
        self.assertAlmostEqual(scale, 0.25, delta=0.01)
        weights = [math.exp(-x / scale) for x in sample]
        self.assertAlmostEqual(
            scale, sum(sample) / 64 - sum(x * w for x, w in zip(sample, weights, strict=True)) / sum(weights), places=9
        )
        self.assertAlmostEqual(location, -scale * math.log(sum(weights) / 64), places=9)
        moved = bbs.gumbel_fit([3.0 * x + 1000.0 for x in sample])
        self.assertAlmostEqual(moved[0], 3.0 * location + 1000.0, places=7)
        self.assertAlmostEqual(moved[1], 3.0 * scale, places=7)
        for values in ([], [7.0], [7.0, 7.0], [1.0, 2.0, math.nan], [1.0, 2.0, math.inf], [-math.inf, 1.0, 2.0]):
            with self.assertRaises(ValueError):
                bbs.gumbel_fit(values)

    def test_a_printed_score_within_rounding_of_the_median_threshold_is_not_counted_above_it(self) -> None:
        quantiles = [6.0 - 0.25 * math.log(-math.log((i + 0.5) / 64)) for i in range(64)]
        location, scale = bbs.gumbel_fit(quantiles)
        # The fit moves with a shift, so this shift puts T at 7.1297: 7.130 is printed 0.0003 above it, inside the
        # rounding window, and 7.131 lies 0.0013 above it, outside.
        shift = 7.1297 - (location + scale * math.log(64) - scale * math.log(math.log(2.0)))
        cores = [{"core": f"{i},0", "value": repr(x + shift)} for i, x in enumerate(quantiles)]
        table = bbs.Size(injections([7.0, 7.130, 7.131, 7.9], 7.3), thresholds(7.3), [], cores)
        header, row = (line.split("\t") for line in bbs.threshold_law({9: table}).splitlines())
        found = dict(zip(header, row, strict=True))
        self.assertEqual((found["T"], found["recovered_at_T"], found["recovered_at_R"]), ("7.130", "2", "1"))

    def test_the_law_of_the_largest_core_maximum_on_a_hand_built_size(self) -> None:
        cores = [
            {"core": f"{i},0", "value": f"{6.0 - 0.25 * math.log(-math.log((i + 0.5) / 64)):.4f}"} for i in range(64)
        ]
        table = bbs.Size(injections([6.9, 7.2, 7.4, 7.9], 7.3), thresholds(7.3), [], cores)
        header, row = (line.split("\t") for line in bbs.threshold_law({9: table}).splitlines())
        found = dict(zip(header, row, strict=True))
        self.assertEqual(header, list(bbs.LAW_COLUMNS))
        location, scale = bbs.gumbel_fit([float(c["value"]) for c in cores])
        largest = location + scale * math.log(64)
        self.assertEqual(found["T"], f"{largest - scale * math.log(math.log(2.0)):.3f}")
        self.assertEqual(found["mean_of_largest"], f"{largest + 0.5772156649015329 * scale:.3f}")
        self.assertEqual(found["sd_of_largest"], f"{scale * math.pi / math.sqrt(6.0):.3f}")
        self.assertAlmostEqual(float(found["T"]), 7.13, delta=0.03)
        self.assertEqual((found["box_px"], found["cores"], found["R"]), ("9", "64", "7.300"))
        self.assertEqual((found["recovered_at_T"], found["recovered_at_R"]), ("3", "2"))
        self.assertLess(float(found["R_in_sd_from_mean"]), 0.5)
        self.assertGreater(float(found["R_in_sd_from_mean"]), 0.0)

    @pytest.mark.audit
    def test_the_retained_tables_return_the_thresholds_fixed_before_the_second_ccd_was_read(self) -> None:
        rows = [line.split("\t") for line in bbs.threshold_law(bbs.load(TABLES)).splitlines()]
        found = {row[0]: dict(zip(rows[0], row, strict=True)) for row in rows[1:]}
        fixed = {"15": (7.174, 158), "11": (7.273, 163), "9": (7.238, 173), "7": (7.419, 170), "5": (7.518, 165)}
        self.assertEqual(list(found), ["15", "11", "9", "7", "5"])
        for size, (limit, count) in fixed.items():
            self.assertAlmostEqual(float(found[size]["T"]), limit, delta=0.002, msg=size)
            self.assertEqual(int(found[size]["recovered_at_T"]), count, size)
        self.assertEqual((TABLES / "threshold-law.tsv").read_text(), bbs.threshold_law(bbs.load(TABLES)))

    @pytest.mark.audit
    def test_the_law_of_the_second_ccd_is_the_recomputation_and_holds_its_control(self) -> None:
        second = TABLES.with_name("tables-ccd4")
        text = bbs.threshold_law(bbs.load(second))
        self.assertEqual((second / "threshold-law.tsv").read_text(), text)
        rows = [line.split("\t") for line in text.splitlines()]
        seven = dict(zip(rows[0], next(row for row in rows[1:] if row[0] == "7"), strict=True))
        self.assertEqual((seven["T"], seven["scale"]), ("7.447", "0.259"))

    @pytest.mark.audit
    def test_the_law_command_writes_what_its_check_accepts_and_refuses_a_changed_file(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            folder = Path(scratch) / "tables"
            folder.mkdir()
            for path in TABLES.glob("*-b*.tsv"):
                (folder / path.name).write_bytes(path.read_bytes())
            for extra in ([], ["--check"]):
                with mock.patch.object(sys, "argv", ["background_box_size.py", "law", str(folder), *extra]):
                    with mock.patch("builtins.print") as printed:
                        bbs.main()
                self.assertEqual(printed.call_args.args[0], (TABLES / "threshold-law.tsv").read_text())
            text = (folder / "threshold-law.tsv").read_text()
            (folder / "threshold-law.tsv").write_text(text.replace("7.419", "7.420"))
            with mock.patch.object(sys, "argv", ["background_box_size.py", "law", str(folder), "--check"]):
                with self.assertRaisesRegex(SystemExit, "threshold-law.tsv differs"):
                    bbs.main()

    def test_sign_test_is_the_exact_two_sided_binomial(self) -> None:
        self.assertEqual(bbs.sign_test(0, 0), 1.0)
        self.assertEqual(bbs.sign_test(3, 3), 1.0)
        self.assertAlmostEqual(bbs.sign_test(18, 1), 40 / 2**19, places=15)
        self.assertAlmostEqual(bbs.sign_test(1, 18), 40 / 2**19, places=15)
        self.assertAlmostEqual(bbs.sign_test(29, 0), 2 / 2**29, places=20)
        self.assertAlmostEqual(bbs.sign_test(12, 2), 2 * (1 + 14 + 91) / 2**14, places=15)
        self.assertAlmostEqual(bbs.sign_test(5, 3), 2 * (1 + 8 + 28 + 56) / 2**8, places=15)
        self.assertAlmostEqual(bbs.sign_test(4, 29), 2 * sum(math.comb(33, k) for k in range(5)) / 2**33, places=18)

    def test_a_flag_may_differ_from_the_printed_score_only_inside_the_rounding_window(self) -> None:
        # 7.175 printed against 7.1747: the unrounded score can lie on either side, so either flag stands.
        for flag in (True, False):
            rows = injections([7.175, 9.0], 7.1747, {0: flag})
            self.assertEqual(len(bbs.recovered(rows, 7.1747)), 1 + flag)
        # 7.176 and 7.174 lie 0.0013 and 0.0007 from the threshold, outside the window of 0.00055.
        for score, flag in ((7.176, False), (7.174, True), (7.3, False), (7.0, True), (float("nan"), True)):
            with self.assertRaises(ValueError, msg=score):
                bbs.recovered(injections([score, 9.0], 7.1747, {0: flag}), 7.1747)

    def test_a_shell_flag_is_held_to_the_shell_score_and_threshold(self) -> None:
        rows = injections([7.2, 8.8, 9.0], 7.0, shell=(0, 2))
        self.assertEqual(bbs.recovered_by_shell(rows, thresholds(7.0)), 2)
        # 6.0004 printed as 6.000 against 6.0000 can carry either flag; 5.500 flagged or 6.500 unflagged cannot.
        rows[1]["peak_score_shell"] = "6.000"
        for flag, count in (("True", 3), ("False", 2)):
            rows[1]["recovered_shell"] = flag
            self.assertEqual(bbs.recovered_by_shell(rows, thresholds(7.0)), count)
        for score, flag in (("5.500", "True"), ("6.500", "False"), ("nan", "True")):
            rows[1].update(peak_score_shell=score, recovered_shell=flag)
            with self.assertRaises(ValueError, msg=score):
                bbs.recovered_by_shell(rows, thresholds(7.0))

    def test_inputs_that_cannot_be_compared_are_refused(self) -> None:
        nine = size([7.2, 8.8], 7.1)
        with self.assertRaises(ValueError):
            bbs.summarize({9: nine})
        with self.assertRaises(ValueError):
            bbs.summarize({15: size([7.2, 8.8, 9.0], 7.0), 9: nine})
        with self.assertRaises(ValueError):
            bbs.threshold([{"shell": "1", "R_s": "6.0"}])
        with self.assertRaises(ValueError):
            bbs.threshold(thresholds(7.0) + [{"shell": "all", "R_s": "7.5"}])
        with self.assertRaises(ValueError):
            bbs.scores(injections([7.2], 7.0) * 2)
        with self.assertRaises(ValueError):
            bbs.paired_change({("a",): 7.0, ("b",): float("nan")}, {("a",): 6.0, ("b",): 6.0})
        with self.assertRaises(ValueError):
            bbs.core_median([{"core": "0,0", "value": "6.0"}, {"core": "0,0", "value": "7.0"}])
        with self.assertRaises(ValueError):
            bbs.core_median([])
        with self.assertRaises(ValueError):
            bbs.rank_value([{"pass": "reverse", "value": "7.0"}, {"pass": "forward", "value": "8.0"}])

    def test_null_scales_take_the_median_core_maximum_and_the_ranked_reversed_peak(self) -> None:
        cores = [{"core": f"0,{n}", "value": v} for n, v in enumerate(("6.0", "10.5", "7.0", "9.0"))]
        self.assertEqual(bbs.core_median(cores), 8.0)
        peaks = [{"pass": "reverse", "value": v} for v in ("6.5", "10.5", "9.0")] + [{"pass": "forward", "value": "99"}]
        self.assertEqual(bbs.rank_value(peaks), 9.0)

    def test_known_body_changes_are_means_against_the_reference_by_brightness(self) -> None:
        bodies = [
            {"body": "a", "V": "21.0", "z15": "8.00", "z9": "9.00", "z5": "11.00"},
            {"body": "b", "V": "21.99", "z15": "6.00", "z9": "6.50", "z5": "5.00"},
            {"body": "c", "V": "22.0", "z15": "2.00", "z9": "2.10", "z5": "1.90"},
        ]
        self.assertEqual(
            bbs.body_changes(bodies).splitlines(),
            [
                "set\tbodies\tmean_change_b9\tmean_change_b5",
                "all\t3\t+0.53\t+0.63",
                "bright\t2\t+0.75\t+1.00",
                "faint\t1\t+0.10\t-0.10",
            ],
        )
        gate = (ROOT / "gororoba_quantum/tess/known_body_gate.py").read_text()
        self.assertEqual([float(v) for v in re.findall(r"^BRIGHT_V = (\S+)$", gate, re.M)], [bbs.BRIGHT_V])


@pytest.mark.audit
class RetainedTables(unittest.TestCase):
    def copy(self, scratch: str) -> Path:
        for path in (*TABLES.glob("*-b*.tsv"), *(TABLES / name for name in RETAINED)):
            (Path(scratch) / path.name).write_text(path.read_text())
        return Path(scratch)

    def check(self, scratch: Path) -> None:
        with mock.patch.object(sys, "argv", ["x", "score", str(scratch), "--check"]), mock.patch("builtins.print"):
            bbs.main()

    def test_retained_tables_are_the_recomputation(self) -> None:
        tables = bbs.load(TABLES)
        self.assertEqual(sorted(tables), [5, 7, 9, 11, 15])
        for t in tables.values():
            self.assertEqual((len(t.injections), len(t.cores)), (256, 64))
            self.assertEqual([sum(r["pass"] == p for r in t.peaks) for p in ("forward", "reverse")], [bbs.PEAKS] * 2)
            # The largest reversed peak of the cores is the threshold of the size.
            self.assertEqual(max(float(r["value"]) for r in t.cores), bbs.threshold(t.thresholds))
        self.assertEqual((TABLES / "recovery.tsv").read_text(), bbs.render(bbs.summarize(tables)))
        self.assertEqual(
            (TABLES / "known-body-changes.tsv").read_text(), bbs.body_changes(bbs.read(TABLES / "known-bodies.tsv"))
        )
        with tempfile.TemporaryDirectory() as scratch:
            self.check(self.copy(scratch))

    def test_the_three_sizes_of_the_second_ccd_are_the_recomputation(self) -> None:
        second = TABLES.with_name("tables-ccd4")
        tables = bbs.load(second)
        self.assertEqual(sorted(tables), [7, 9, 15])
        self.assertEqual((second / "recovery.tsv").read_text(), bbs.render(bbs.summarize(tables)))
        rows = {row["box_px"]: row for row in bbs.read(second / "recovery.tsv")}
        self.assertEqual([rows[size]["recovered"] for size in ("15", "9", "7")], ["67", "61", "67"])
        # The control of the record: the reversed maximum at 15 by 15 is the 7.268 of the earlier search of this CCD.
        self.assertEqual([rows[size]["threshold"] for size in ("15", "9", "7")], ["7.2675", "7.6940", "7.6993"])
        self.assertTrue(bbs.trace_agrees((second / "new-peaks.tsv").read_text(), tables))
        recomputed, _ = bbs.retained_trace(tables)
        self.assertEqual(
            [line.split("\t")[:4] for line in recomputed.splitlines()[1:]], [["7", "1629", "1859", "85.594"]]
        )
        law = {row["box_px"]: row for row in bbs.read(second / "threshold-law.tsv")}
        self.assertEqual([law[size]["recovered_at_T"] for size in ("15", "9", "7")], ["63", "87", "82"])
        self.assertEqual(law["15"]["T"], "7.340")
        self.check(second)

    def test_the_sums_over_both_ccds_and_the_rule_of_record_17(self) -> None:
        folders = (TABLES, TABLES.with_name("tables-ccd4"))
        at_r = [{int(r["box_px"]): int(r["recovered"]) for r in bbs.read(f / "recovery.tsv")} for f in folders]
        at_t = [
            {int(r["box_px"]): int(r["recovered_at_T"]) for r in bbs.read(f / "threshold-law.tsv")} for f in folders
        ]

        def reading(counts: list[dict[int, int]]) -> tuple[list[int], int]:
            """Sums at 15, 9 and 7 px, and the size of record 17: the largest sum, a larger box within 11 preferred."""
            sums = {size: counts[0][size] + counts[1][size] for size in (15, 9, 7)}
            return list(sums.values()), max(size for size, total in sums.items() if max(sums.values()) - total <= 11)

        self.assertEqual(reading(at_r), ([226, 237, 255], 7))
        self.assertEqual(reading(at_t), ([221, 260, 252], 9))
        # On the second CCD alone the rule of record 5 prefers a larger box within 8 of the largest count.
        alone = {size: at_r[1][size] for size in (15, 9, 7)}
        self.assertEqual(max(size for size, n in alone.items() if max(alone.values()) - n <= 8), 15)

    def test_the_threshold_tables_of_both_ccds_agree_with_their_peak_tables(self) -> None:
        for folder in (TABLES, TABLES.with_name("tables-ccd4")):
            for size, t in bbs.load(folder).items():
                with self.subTest(folder=folder.name, size=size):
                    self.assertEqual((len(t.injections), len(t.cores)), (256, 64))
                    counts = [sum(r["pass"] == p for r in t.peaks) for p in ("forward", "reverse")]
                    self.assertEqual(counts, [bbs.PEAKS] * 2)
                    limits = {r["shell"]: float(r["R_s"]) for r in t.thresholds}
                    # The threshold of every shell is the largest of the four shell thresholds, of the listed
                    # reversed peaks and of the core maxima. The shell thresholds are maxima of the score by shell,
                    # which the peak tables do not list, so the flags of the injections alone hold them.
                    self.assertEqual(sorted(limits), ["1", "2", "3", "4", "all"])
                    self.assertEqual(limits["all"], max(limits[s] for s in "1234"))
                    self.assertEqual(limits["all"], max(float(r["value"]) for r in t.peaks if r["pass"] == "reverse"))
                    self.assertEqual(limits["all"], max(float(r["value"]) for r in t.cores))

    def test_a_changed_retained_file_or_input_fails_the_check(self) -> None:
        # Each change leaves every input readable and every flag consistent, so only the comparison can refuse it:
        # a retained count, a retained mean, a score far under every threshold, a core maximum, a body's score.
        def lowered(text: str, column: int, smallest: bool) -> str:
            """The table with one value of the column less 1.0: its smallest, or that of the first row."""
            lines = [line for line in text.splitlines()[1:] if line.split("\t")[column] != "nan"]
            line = min(lines, key=lambda row: float(row.split("\t")[column])) if smallest else lines[0]
            cells = line.split("\t")
            cells[column] = f"{float(cells[column]) - 1.0:.3f}"
            return text.replace(line, "\t".join(cells), 1)

        def last_reversed_peak(text: str) -> str:
            line = text.splitlines()[-1]
            cells = line.split("\t")
            self.assertEqual(cells[0], "reverse")
            return text.replace(line, "\t".join((cells[0], f"{float(cells[1]) - 0.01:.4f}", *cells[2:])))

        changes = {
            "recovery.tsv": lambda text: text.replace("\t188\t", "\t189\t"),
            "known-body-changes.tsv": lambda text: text.replace("+0.83", "+0.84"),
            "injections-grid7-b7.tsv": lambda text: lowered(text, 6, True),
            "reverse-core-maxima-b9.tsv": lambda text: lowered(text, 1, False),
            "known-bodies.tsv": lambda text: lowered(text, 2, False),
            # The threshold of every shell by one unit of its last decimal, inside the rounding window of each flag.
            "thresholds-b11.tsv": lambda text: text.replace("all\t7.1885", "all\t7.1886"),
            # The 50th reversed peak, which is the rank scale of the size.
            "peaks-b9.tsv": last_reversed_peak,
        }
        for name, change in changes.items():
            with tempfile.TemporaryDirectory() as scratch, self.subTest(name=name):
                path = self.copy(scratch) / name
                text = path.read_text()
                changed = change(text)
                self.assertEqual(sum(a != b for a, b in zip(text.splitlines(), changed.splitlines(), strict=True)), 1)
                path.write_text(changed)
                with self.assertRaises(SystemExit) as refusal:
                    self.check(Path(scratch))
                self.assertIn("differs from its recomputation", str(refusal.exception))

    def test_new_peaks_are_held_to_the_retained_peak_tables(self) -> None:
        tables = bbs.load(TABLES)
        text = (TABLES / "new-peaks.tsv").read_text()
        self.assertTrue(bbs.trace_agrees(text, tables))
        recomputed, floors = bbs.retained_trace(tables)
        self.assertEqual(
            [line.split("\t")[:4] for line in recomputed.splitlines()[1:]],
            [["7", "105", "271", "94.153"], ["7", "1844", "805", "64.308"], ["7", "154", "137", "33.000"]],
        )
        # 7.5883 is a retained peak, so another value fails; 5.6928 lies under the retained peaks of 15 by 15, so the
        # tables cannot hold it to more than their floor; a row less, or another place, fails.
        self.assertFalse(bbs.trace_agrees(text.replace("7.5883", "7.5884"), tables))
        self.assertTrue(bbs.trace_agrees(text.replace("5.6928", "5.7000"), tables))
        self.assertFalse(bbs.trace_agrees(text.replace("5.6928", f"{floors[15] + 0.01:.4f}"), tables))
        self.assertFalse(bbs.trace_agrees(text.replace("\t1844\t805\t", "\t1845\t805\t"), tables))
        self.assertFalse(bbs.trace_agrees("\n".join(text.splitlines()[:-1]) + "\n", tables))
        with tempfile.TemporaryDirectory() as scratch:
            (self.copy(scratch) / "new-peaks.tsv").write_text(text.replace("7.5883", "7.5884"))
            with self.assertRaises(SystemExit) as refusal:
                self.check(Path(scratch))
            self.assertIn("new-peaks.tsv differs", str(refusal.exception))
        with tempfile.TemporaryDirectory() as scratch:
            path = self.copy(scratch) / "injections-grid7-b7.tsv"
            flipped = path.read_text().replace("\tFalse\tFalse\n", "\tTrue\tFalse\n", 1)
            path.write_text(flipped)
            with self.assertRaises(ValueError):
                self.check(Path(scratch))

    def test_score_writes_what_check_accepts(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            folder = self.copy(scratch)
            for name in RETAINED[:2]:
                (folder / name).write_text("stale\n")
            with mock.patch.object(sys, "argv", ["x", "score", scratch]), mock.patch("builtins.print") as printed:
                bbs.main()
            for name in RETAINED[:2]:
                self.assertEqual((folder / name).read_text(), (TABLES / name).read_text())
            self.assertEqual(
                [call.args[0] for call in printed.call_args_list],
                [(TABLES / name).read_text() for name in RETAINED[:2]],
            )
            self.check(folder)
        with mock.patch.object(sys, "argv", ["x", "score"]), self.assertRaises(SystemExit):
            bbs.main()

    def test_tables_without_known_bodies_score_the_recovery_alone(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            folder = self.copy(scratch)
            (folder / "known-bodies.tsv").unlink()
            # The changes of the bodies cannot stand without the scores they are computed from.
            with self.assertRaisesRegex(SystemExit, "without known-bodies.tsv"):
                self.check(folder)
            (folder / "known-body-changes.tsv").unlink()
            (folder / "recovery.tsv").write_text("stale\n")
            with self.assertRaisesRegex(SystemExit, "recovery.tsv differs"):
                self.check(folder)
            with mock.patch.object(sys, "argv", ["x", "score", scratch]), mock.patch("builtins.print") as printed:
                bbs.main()
            self.assertEqual([call.args[0] for call in printed.call_args_list], [(TABLES / "recovery.tsv").read_text()])
            self.assertFalse((folder / "known-body-changes.tsv").exists())
            self.check(folder)


def place(column: int, row: int, score: str) -> dict[str, str]:
    return {
        "column": str(column),
        "row": str(row),
        "factor_of_0.91_e_s": "0.55",
        "delta_au": "33.0",
        "peak_score": score,
    }


class SizeRule(unittest.TestCase):
    def run_main(self, *args: str) -> None:
        with mock.patch.object(sys, "argv", ["x", *args]), mock.patch("builtins.print"):
            bbs.main()

    def test_the_net_gain_of_a_core_is_the_injection_change_less_the_change_of_its_reversed_maximum(self) -> None:
        small = bbs.Size(
            [place(45, 1, "8.000"), place(300, 256, "6.000"), place(301, 1, "nan"), place(301, 2, "9.000")],
            [],
            [],
            [{"core": "0,0", "value": "6.0"}, {"core": "1,0", "value": "5.0"}],
        )
        base = bbs.Size(
            [place(45, 1, "4.000"), place(300, 256, "3.000"), place(301, 1, "5.000"), place(301, 2, "3.000")],
            [],
            [],
            [{"core": "0,0", "value": "3.0"}, {"core": "1,0", "value": "5.0"}],
        )
        gains, count = bbs.core_gains(small, base)
        self.assertEqual((list(gains), count), (["0,0", "1,0"], 3))
        self.assertAlmostEqual(gains["0,0"], 0.0, places=12)
        self.assertAlmostEqual(gains["1,0"], math.log(3.0), places=12)
        unlisted = base._replace(cores=base.cores[:1])
        self.assertEqual(list(bbs.core_gains(small, unlisted)[0]), ["0,0"])

    @pytest.mark.audit
    def test_the_core_label_is_the_one_the_engine_prints(self) -> None:
        self.assertEqual(
            [bbs.core_of("45", "1"), bbs.core_of("300", "256"), bbs.core_of("301", "257")], ["0,0", "0,0", "1,1"]
        )
        for folder in (TABLES, TABLES.with_name("tables-ccd4")):
            rows = bbs.read(folder / "fixed-tracks.tsv")
            self.assertGreater(len(rows), 200)
            for row in rows:
                self.assertEqual(bbs.core_of(row["column"], row["row"]), row["core"], row)

    def test_the_rule_takes_the_largest_passing_gain_and_yields_to_a_larger_size_it_does_not_lead(self) -> None:
        two = {(7, 15): (0.04, 0.01), (9, 15): (0.03, 0.01), (7, 9): (0.01, 0.004)}
        self.assertEqual(bbs.choose(two), 7)
        self.assertEqual(bbs.choose({**two, (7, 9): (0.01, 0.006)}), 9)
        self.assertEqual(bbs.choose({(7, 15): (0.0229, 0.01), (9, 15): (0.01, 0.01), (7, 9): (0.01, 0.001)}), 15)
        self.assertEqual(bbs.choose({(7, 15): (0.0230, 0.01), (9, 15): (0.01, 0.01), (7, 9): (0.01, 0.001)}), 7)
        chain = {(7, 15): (0.05, 0.01), (9, 15): (0.045, 0.01), (11, 15): (0.04, 0.01)}
        chain |= {(7, 9): (0.005, 0.01), (7, 11): (0.01, 0.004), (9, 11): (0.005, 0.01)}
        self.assertEqual(bbs.choose(chain), 11)
        self.assertEqual(bbs.choose({**chain, (11, 15): (0.02, 0.01)}), 9)
        self.assertEqual(bbs.choose({**chain, (7, 9): (0.03, 0.01)}), 7)

    def test_the_rule_at_its_edges(self) -> None:
        two = {(7, 15): (0.04, 0.01), (9, 15): (0.03, 0.01)}
        # A lead of T_TIE errors exactly holds; a hair under it yields to the larger size.
        self.assertEqual(bbs.choose({**two, (7, 9): (0.008, 0.004)}), 7)
        self.assertEqual(bbs.choose({**two, (7, 9): (0.00799, 0.004)}), 9)
        # Equal gains start from the larger size, which then has no larger passing size to yield to.
        level = {(7, 15): (0.04, 0.01), (9, 15): (0.04, 0.01), (7, 9): (0.02, 0.004)}
        self.assertEqual(bbs.choose(level), 9)

    def test_a_pixel_outside_the_search_cores_is_refused(self) -> None:
        self.assertEqual(bbs.core_of("2092", "2048"), "7,7")
        for column, row in (("44", "1"), ("2093", "1"), ("45", "0"), ("45", "2049")):
            with self.assertRaisesRegex(ValueError, "outside"):
                bbs.core_of(column, row)

    def test_missing_injections_are_put_back_under_the_stated_conventions(self) -> None:
        small = bbs.Size(
            [place(45, 1, "8.000"), place(300, 256, "6.000"), place(301, 1, "nan"), place(301, 2, "9.000")],
            [],
            [],
            [{"core": "0,0", "value": "6.0"}, {"core": "1,0", "value": "5.0"}],
        )
        base = bbs.Size(
            [place(45, 1, "4.000"), place(300, 256, "3.000"), place(301, 1, "5.000"), place(301, 2, "3.000")],
            [],
            [],
            [{"core": "0,0", "value": "3.0"}, {"core": "1,0", "value": "5.0"}],
        )
        # Core 1,0 holds an injection the larger size alone scores: it takes the score given at the smaller.
        gains, counts = bbs.filled_gains(small, base, 2.5)
        self.assertEqual(counts, [0, 1, 0])
        self.assertAlmostEqual(gains[0], 0.0, places=12)
        self.assertAlmostEqual(gains[1], (math.log(2.5 / 5.0) + math.log(3.0)) / 2.0, places=12)
        # Read the other way the first size alone scores it, and it takes the smallest score of the second table, 6.
        gains, counts = bbs.filled_gains(base, small, 2.5)
        self.assertEqual(counts, [1, 0, 0])
        self.assertAlmostEqual(gains[1], (math.log(5.0 / 6.0) + math.log(3.0 / 9.0)) / 2.0, places=12)
        # An injection neither size scores counts as no net gain, whatever the reversed maxima of its core.
        blank = base._replace(injections=[place(45, 1, "4.000"), place(300, 256, "3.000"), place(301, 1, "nan")])
        gains, counts = bbs.filled_gains(small._replace(injections=small.injections[:3]), blank, 2.5)
        self.assertEqual((counts, gains[1]), ([0, 0, 1], 0.0))
        cells = dict(
            zip(bbs.MISSING_COLUMNS, bbs.missing({7: small, 15: base}).splitlines()[1].split("\t"), strict=True)
        )
        self.assertEqual(
            [cells[k] for k in ("box_px", "against_px", "bar", "only_box", "only_against", "neither", "tip_score")],
            ["7", "15", "2.30", "0", "1", "0", "none"],
        )
        self.assertEqual((cells["net_gain"], cells["t"]), (f"{math.log(3.0) / 2:+.4f}", "+1.00"))
        self.assertEqual(cells["gain_by_injection"], f"{math.log(3.0) / 3:+.4f}")
        self.assertEqual(cells["gain_floor"], f"{(math.log(6.0 / 5.0) + math.log(3.0)) / 4:+.4f}")
        self.assertEqual(cells["floor"], "6.000")
        # No tip, so no ratio for it; the scored injections change by ln 2, ln 2 and ln 3.
        self.assertEqual((cells["tip_ratio"], cells["lowest_ratio"]), ("", f"{math.log(2.0):+.4f}"))

    @pytest.mark.audit
    def test_the_retained_missing_tables_are_the_recomputation_and_the_tip_is_where_t_meets_the_bar(self) -> None:
        for folder, tips in (
            (TABLES, {("7", "15"): "under", ("7", "9"): "3.69"}),
            (TABLES.with_name("tables-ccd4"), {("7", "15"): "2.80", ("9", "15"): "3.00", ("7", "9"): "4.12"}),
        ):
            tables = bbs.load(folder)
            text = bbs.missing(tables)
            self.assertEqual((folder / "paired-missing.tsv").read_text(), text)
            rows = [dict(zip(bbs.MISSING_COLUMNS, line.split("\t"), strict=True)) for line in text.splitlines()[1:]]
            found = {(r["box_px"], r["against_px"]): r for r in rows}
            for pair, tip in tips.items():
                self.assertEqual(found[pair]["tip_score"], tip, pair)
                if tip == "under":
                    continue
                size, other, bar = int(pair[0]), int(pair[1]), float(found[pair]["bar"])
                under = bbs.student(*bbs.mean_error(bbs.filled_gains(tables[size], tables[other], float(tip))[0]))
                above = bbs.student(
                    *bbs.mean_error(bbs.filled_gains(tables[size], tables[other], float(tip) + 0.01)[0])
                )
                self.assertTrue(under < bar <= above, (pair, under, above))
                # The tip asks more of every injection it moves than any scored injection shows.
                self.assertLess(float(found[pair]["tip_ratio"]), float(found[pair]["lowest_ratio"]), pair)
            # The rule's choice stands with the missing injections at the floor: 7 passes and leads 9 on both CCDs.
            self.assertGreaterEqual(float(found["7", "15"]["t_floor"]), bbs.T_PASS)
            self.assertGreaterEqual(float(found["7", "9"]["t_floor"]), bbs.T_TIE)

    @pytest.mark.audit
    def test_a_size_outside_the_family_is_scored_and_never_taken(self) -> None:
        outside = {(5, 15): (0.09, 0.01), (7, 15): (0.04, 0.01), (5, 7): (0.05, 0.01)}
        self.assertEqual(bbs.choose(outside), 7)
        self.assertEqual(bbs.choose({(5, 15): (0.09, 0.01)}), 15)
        self.assertEqual(bbs.FAMILY, (7, 9, 11))
        rows = [line.split("\t") for line in bbs.paired(bbs.load(TABLES)).splitlines()]
        column = rows[0].index("in_family")
        self.assertEqual(
            {row[0]: row[column] for row in rows[1:]}, {"5": "False", "7": "True", "9": "True", "11": "True"}
        )

    def test_mean_error_and_the_ratio_at_their_edges(self) -> None:
        self.assertEqual(bbs.mean_error([1.0]), (1.0, math.inf))
        mean, error = bbs.mean_error([1.0, 3.0])
        self.assertEqual((mean, error), (2.0, 1.0))
        self.assertEqual(
            [bbs.student(0.01, 0.0), bbs.student(-0.01, 0.0), bbs.student(0.0, 0.0)], [math.inf, -math.inf, 0.0]
        )
        self.assertEqual(bbs.student(1.0, math.inf), 0.0)

    def test_the_pass_level_is_students_one_sided_point_at_one_part_in_eighty(self) -> None:
        from scipy import stats

        for freedom in (62, 63):
            point = float(stats.t.ppf(1.0 - 0.0125, freedom))
            self.assertTrue(point < bbs.T_PASS < point + 0.01, point)
        self.assertAlmostEqual(bbs.DETECTABLE, float(stats.norm.ppf(0.95) + stats.norm.ppf(0.8)), places=3)

    @pytest.mark.audit
    def test_the_retained_rule_tables_are_the_recomputation_and_take_seven_on_both_ccds(self) -> None:
        for folder, null_floor in ((TABLES, 0.95), (TABLES.with_name("tables-ccd4"), 0.95)):
            tables = bbs.load(folder)
            text = bbs.paired(tables)
            self.assertEqual((folder / "paired-core.tsv").read_text(), text)
            rows = [
                dict(zip(text.splitlines()[0].split("\t"), line.split("\t"), strict=True))
                for line in text.splitlines()[1:]
            ]
            self.assertEqual([r["box_px"] for r in rows if r["chosen"] == "True"], ["7"])
            self.assertTrue(all(r["passes"] == "True" for r in rows))
            shares = bbs.calibration(tables)
            self.assertEqual((folder / "rule-calibration.tsv").read_text(), shares)
            cells = {line.split("\t")[0]: line.split("\t") for line in shares.splitlines()}
            took = dict(zip(cells["world"], cells["observed"], strict=True))
            self.assertGreaterEqual(float(cells["null"][2]), null_floor)
            self.assertGreaterEqual(float(cells[bbs.SIGN_WORLD][2]), null_floor)
            self.assertGreater(float(took["took_7"]), 0.6)
            self.assertNotIn("took_5", took)
            self.assertEqual(float(cells["7 px raised 0.04"][cells["world"].index("took_7")]) > 0.98, True)

    @pytest.mark.audit
    def test_the_rule_commands_write_what_their_check_accepts_and_refuse_a_changed_file(self) -> None:
        second = TABLES.with_name("tables-ccd4")
        with tempfile.TemporaryDirectory() as scratch:
            for path in second.glob("*-b*.tsv"):
                (Path(scratch) / path.name).write_text(path.read_text())
            for command, name in (
                ("paired", "paired-core.tsv"),
                ("calibrate", "rule-calibration.tsv"),
                ("missing", "paired-missing.tsv"),
            ):
                self.run_main(command, scratch)
                self.assertEqual((Path(scratch) / name).read_text(), (second / name).read_text())
                self.run_main(command, scratch, "--check")
                (Path(scratch) / name).write_text((second / name).read_text().replace("0.0", "0.1", 1))
                with self.assertRaisesRegex(SystemExit, name):
                    self.run_main(command, scratch, "--check")

    @pytest.mark.audit
    def test_a_family_without_the_reference_or_the_lifted_size_is_refused(self) -> None:
        tables = bbs.load(TABLES.with_name("tables-ccd4"))
        with self.assertRaisesRegex(ValueError, "reference"):
            bbs.pair_gains({7: tables[7], 9: tables[9]})
        with self.assertRaisesRegex(ValueError, "lifted"):
            bbs.calibration({9: tables[9], 15: tables[15]})

    def test_the_seed_and_the_pilot_cores_are_the_values_of_the_draw(self) -> None:
        draw = json.loads((ROOT / "docs/evidence/anu_qrng/draw-2026-12-27T023728Z.json").read_text())["values"]
        self.assertEqual(bbs.CALIBRATION_SEED, draw[0])
        cores = [f"{i},{j}" for i in range(8) for j in range(8)]
        order = sorted(range(64), key=lambda n: (draw[1 + n], n))
        self.assertEqual(sorted(cores[n] for n in order[:16]), list(bbs.PILOT_CORES))


class Pilot(unittest.TestCase):
    HEADER = "core\trank\tstatistic\tvalue\tcolumn\trow\tdelta_au\n"

    def search(self, out: Path, variant: str, scale: float) -> None:
        """Core files of cores 0,0 and 1,0. The peak of the first injection lies at NEAR_IN pixels exactly, a larger
        snr peak a little beyond it, a smaller one on the place and a larger robust peak beside it; the reversed pass
        holds a larger robust peak too; shell files that no command may read."""
        peaks = {
            "grid7": {
                "0-0": [
                    ("snr", 6.0 * scale, 102, 50),
                    ("robust", 99.0, 100, 50),
                    ("snr", 9.0, 102, 51),
                    ("snr", 5.0, 100, 50),
                ],
                "1-0": [("snr", 7.0 * scale * scale, 400, 60)],
            },
            "reverse": {
                "0-0": [("snr", 5.0, 80, 80), ("snr", 5.5, 90, 90), ("robust", 99.0, 85, 85)],
                "1-0": [("snr", 6.5, 380, 80)],
            },
        }
        for mode, cores in peaks.items():
            folder = out / f"search3-{variant}-{mode}"
            folder.mkdir(parents=True)
            for core, rows in cores.items():
                label = core.replace("-", ",")
                lines = [
                    f"{label}\t1\t{kind}\t{value:.4f}\t{column}\t{row}\t33.000\n" for kind, value, column, row in rows
                ]
                (folder / f"core-{core}.tsv").write_text(self.HEADER + "".join(lines))
                (folder / f"shells-core-{core}.tsv").write_text("shell\tvalue\n1\t99.0\n")

    def reference(self, folder: Path) -> None:
        rows = [place(100, 50, "6.000"), place(400, 60, "7.000"), place(700, 60, "8.000")]
        text = "\t".join((*bbs.KEY, "peak_score")) + "\n" + "".join("\t".join(r.values()) + "\n" for r in rows)
        (folder / "injections-grid7-b15.tsv").write_text(text)
        (folder / "reverse-core-maxima-b15.tsv").write_text("core\tvalue\n0,0\t5.5000\n1,0\t6.5000\n2,0\t6.0000\n")
        for name in ("thresholds-b15.tsv", "peaks-b15.tsv"):
            (folder / name).write_text("shell\tR_s\n")

    def test_subset_and_pilot_score_a_search_of_some_cores_against_the_retained_reference(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            out, tables = Path(scratch) / "out", Path(scratch) / "tables"
            tables.mkdir()
            self.reference(tables)
            self.search(out, "V4b13", math.e)
            self.search(out, "V4", 1.0)
            with mock.patch("builtins.print"):
                for variant, size in (("V4b13", "13"), ("V4", "15")):
                    with mock.patch.object(sys, "argv", ["x", "subset", str(out), variant, str(tables), size]):
                        bbs.main()
                with mock.patch.object(sys, "argv", ["x", "pilot", str(tables)]):
                    bbs.main()
                with mock.patch.object(sys, "argv", ["x", "pilot", str(tables), "--check"]):
                    bbs.main()
            pilot = tables / "pilot"
            self.assertEqual(
                (pilot / "injections-grid7-b13.tsv").read_text().splitlines()[1:],
                ["100\t50\t0.55\t33.0\t16.310", "400\t60\t0.55\t33.0\t51.723"],
            )
            self.assertEqual(
                (pilot / "reverse-core-maxima-b13.tsv").read_text().splitlines()[1:],
                ["0,0\t5.5000\t90\t90\t33.000", "1,0\t6.5000\t380\t80\t33.000"],
            )
            gain = (pilot / "pilot-gain.tsv").read_text().splitlines()
            self.assertEqual(gain[0].split("\t"), list(bbs.PILOT_COLUMNS))
            self.assertEqual(gain[1:], ["13\t15\trun\t2\t2\t+1.5000\t0.5000\t+3.00\t1.2430"])
            self.assertEqual((pilot / "pilot-controls.tsv").read_text().splitlines()[1:], ["15\t2\t2\t2\t2"])
            (pilot / "injections-grid7-b15.tsv").write_text(
                (pilot / "injections-grid7-b15.tsv").read_text().replace("6.000", "6.001")
            )
            self.assertEqual(
                bbs.pilot(bbs.load(tables), bbs.pilot_sizes(pilot))["pilot-controls.tsv"].splitlines()[1],
                "15\t2\t2\t2\t1",
            )
            with (
                mock.patch.object(sys, "argv", ["x", "pilot", str(tables), "--check"]),
                self.assertRaisesRegex(SystemExit, "pilot-controls"),
            ):
                bbs.main()

    def test_a_retained_size_is_read_on_the_cores_of_the_run_alone(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            out, tables = Path(scratch) / "out", Path(scratch) / "tables"
            tables.mkdir()
            self.reference(tables)
            lifted = [f"{6 * math.e:.6f}", f"{7 * math.e**2:.6f}", f"{8 * math.e**3:.6f}"]
            rows = [place(100, 50, lifted[0]), place(400, 60, lifted[1]), place(700, 60, lifted[2])]
            text = "\t".join((*bbs.KEY, "peak_score")) + "\n" + "".join("\t".join(r.values()) + "\n" for r in rows)
            (tables / "injections-grid7-b7.tsv").write_text(text)
            (tables / "reverse-core-maxima-b7.tsv").write_text((tables / "reverse-core-maxima-b15.tsv").read_text())
            for name in ("thresholds-b7.tsv", "peaks-b7.tsv"):
                (tables / name).write_text("shell\tR_s\n")
            self.search(out, "V4b13", math.e)
            with mock.patch("builtins.print"):
                with mock.patch.object(sys, "argv", ["x", "subset", str(out), "V4b13", str(tables), "13"]):
                    bbs.main()
                # A run without a control size writes its tables and fails.
                with (
                    mock.patch.object(sys, "argv", ["x", "pilot", str(tables)]),
                    self.assertRaisesRegex(SystemExit, "no control size"),
                ):
                    bbs.main()
            gain = (tables / "pilot" / "pilot-gain.tsv").read_text().splitlines()[1:]
            # The run holds cores 0,0 and 1,0; the third core of the retained table, with a gain of 3, stays out.
            self.assertEqual(gain[-1], "7\t15\tretained\t2\t2\t+1.5000\t0.5000\t+3.00\t1.2430")
            self.assertEqual([line.split("\t")[:3] for line in gain[:-1]], [["13", "15", "run"], ["13", "7", "run"]])

    @pytest.mark.audit
    def test_the_retained_pilot_tables_are_the_recomputation_and_their_controls_hold(self) -> None:
        for folder in (TABLES, TABLES.with_name("tables-ccd4")):
            texts = bbs.pilot(bbs.load(folder), bbs.pilot_sizes(folder / "pilot"))
            for name, text in texts.items():
                self.assertEqual((folder / "pilot" / name).read_text(), text, f"{folder.name}/{name}")
            controls = [line.split("\t") for line in texts["pilot-controls.tsv"].splitlines()[1:]]
            self.assertEqual(bbs.failed_controls(texts["pilot-controls.tsv"]), [])
            for size, cores, maxima, injections, equal in controls:
                self.assertGreater(int(cores), 0, f"{folder.name} control at {size}")
                self.assertEqual((cores, injections), (maxima, equal), f"{folder.name} control at {size}")
            runs = [line.split("\t") for line in texts["pilot-gain.tsv"].splitlines()[1:]]
            self.assertEqual({row[3] for row in runs}, {"16"})
            # The line that would widen the family of the rule: a size above 11 with a gain of 0.020 at t of 2.
            wide = [
                r
                for r in runs
                if r[1:3] == ["15", "run"] and int(r[0]) > 11 and float(r[5]) >= 0.02 and float(r[7]) >= 2
            ]
            self.assertEqual(wide, [])

    def test_subset_with_places_writes_a_ccd_that_the_rule_commands_read_without_thresholds(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            out, held, fresh = Path(scratch) / "out", Path(scratch) / "held", Path(scratch) / "fresh"
            held.mkdir()
            self.reference(held)
            self.search(out, "V4b7", math.e)
            self.search(out, "V4", 1.0)
            places = str(held / "injections-grid7-b15.tsv")
            with mock.patch("builtins.print"):
                for variant, size in (("V4b7", "7"), ("V4", "15")):
                    with mock.patch.object(sys, "argv", ["x", "subset", str(out), variant, str(fresh), size, places]):
                        bbs.main()
                with mock.patch.object(sys, "argv", ["x", "paired", str(fresh)]):
                    bbs.main()
                with mock.patch.object(sys, "argv", ["x", "paired", str(fresh), "--check"]):
                    bbs.main()
            self.assertEqual(
                sorted(p.name for p in fresh.glob("*-b7.tsv")),
                ["injections-grid7-b7.tsv", "reverse-core-maxima-b7.tsv"],
            )
            self.assertFalse((fresh / "pilot").exists())
            row = (fresh / "paired-core.tsv").read_text().splitlines()[1].split("\t")
            # Scores rise by e and e squared on the two cores over unchanged reversed maxima: a gain of 1.5 +- 0.5.
            self.assertEqual(row[:6], ["7", "2", "2", "+1.5000", "0.5000", "+3.00"])

    def test_subset_refuses_an_output_without_a_pass(self) -> None:
        with tempfile.TemporaryDirectory() as scratch, self.assertRaisesRegex(ValueError, "grid7"):
            bbs.subset(Path(scratch), "V4b13", [])

    def test_subset_refuses_passes_that_hold_different_cores(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            self.search(Path(scratch), "V4b13", 1.0)
            (Path(scratch) / "search3-V4b13-reverse" / "core-1-0.tsv").unlink()
            with self.assertRaisesRegex(ValueError, "different cores"):
                bbs.subset(Path(scratch), "V4b13", [])

    def test_a_control_fails_where_a_value_differs_or_no_core_or_no_control_is_read(self) -> None:
        head = "\t".join(bbs.CONTROL_COLUMNS) + "\n"
        self.assertEqual(bbs.failed_controls(head + "15\t2\t2\t8\t8\n7\t1\t1\t4\t4\n"), [])
        self.assertEqual(bbs.failed_controls(head + "15\t2\t1\t8\t8\n7\t1\t1\t4\t3\n"), ["15", "7"])
        self.assertEqual(bbs.failed_controls(head + "15\t0\t0\t0\t0\n"), ["15"])
        self.assertEqual(bbs.failed_controls(head), ["no control size"])
        self.assertEqual(bbs.failed_controls(head + "15\t1\t1\t0\t0\n"), ["15"])

    def test_a_control_that_omits_or_adds_an_injection_does_not_hold(self) -> None:
        def injection(column: int, score: str) -> dict[str, str]:
            return dict(zip((*bbs.KEY, "peak_score"), (str(column), "20", "1.0", "33.0", score), strict=True))

        cores = [{"core": "0,0", "value": "6.000"}]
        retained = [injection(60 + 10 * k, f"{5 + k}.000") for k in range(4)]
        elsewhere = injection(60 + bbs.CORE_PX, "5.500")
        tables = {15: bbs.Size([*retained, elsewhere], [], [], [*cores, {"core": "1,0", "value": "6.100"}])}

        def control(injections: list[dict[str, str]]) -> list[str]:
            text = bbs.pilot(tables, {15: bbs.Size(injections, [], [], cores)})["pilot-controls.tsv"]
            self.assertEqual(text.splitlines()[1].split("\t")[:3], ["15", "1", "1"])
            return [*text.splitlines()[1].split("\t")[3:], *bbs.failed_controls(text)]

        self.assertEqual(control(retained), ["4", "4"])
        self.assertEqual(control(retained[:3]), ["4", "3", "15"])
        self.assertEqual(control([]), ["4", "0", "15"])
        self.assertEqual(control([*retained[:3], injection(90, "9.999")]), ["4", "3", "15"])
        self.assertEqual(control([*retained, injection(110, "5.000")]), ["5", "4", "15"])

    def test_the_rows_of_the_missing_table_are_those_of_the_serial_loop(self) -> None:
        def table(scale: float, top: float) -> bbs.Size:
            rows = [
                dict(
                    zip(
                        (*bbs.KEY, "peak_score"),
                        (str(60 + bbs.CORE_PX * i), str(20 + 9 * k), "1.0", "33.0", f"{scale * (5 + i + k):.3f}"),
                        strict=True,
                    )
                )
                for i in range(4)
                for k in range(3)
            ]
            return bbs.Size(rows, [], [], [{"core": f"{i},0", "value": f"{top + 0.1 * i:.3f}"} for i in range(4)])

        tables = {15: table(1.0, 6.0), 11: table(1.02, 6.02), 9: table(1.05, 6.05), 7: table(1.09, 6.1)}
        pairs = bbs.pair_gains(tables)
        text = bbs.missing(tables).splitlines()
        self.assertEqual(text[0].split("\t"), list(bbs.MISSING_COLUMNS))
        wanted = [(7, 15), (9, 15), (11, 15), (7, 9), (9, 11)]
        serial = [bbs.missing_pair((a, b, tables[a], tables[b], *pairs[a, b])) for a, b in wanted]
        self.assertEqual(text[1:], serial)
        with mock.patch.dict("os.environ", {"GOROROBA_WORKERS": "3"}):
            self.assertEqual(bbs.missing(tables).splitlines()[1:], serial)

    @pytest.mark.audit
    def test_pilot_sizes_that_hold_different_cores_are_refused(self) -> None:
        tables = bbs.load(TABLES)
        one = bbs.Size([], [], [], [{"core": "0,0", "value": "6.0"}])
        other = bbs.Size([], [], [], [{"core": "1,0", "value": "6.0"}])
        with self.assertRaisesRegex(ValueError, "different cores"):
            bbs.pilot(tables, {13: one, 17: other})


class KnownBodyCondition(unittest.TestCase):
    @staticmethod
    def body(name: str, column: float, row: float, on: str = "true", delta: str = "40.123") -> dict[str, str]:
        return {
            "name": name,
            "V": "21.0",
            "delta_au": delta,
            "column": f"{column}",
            "row": f"{row}",
            "on_science_pixels": on,
        }

    def test_a_body_is_read_at_the_reference_and_kept_where_a_peak_stands_within_the_radius(self) -> None:
        bodies = [
            self.body("A", 100.0, 50.0),
            self.body("B", 100.0, 50.0, "false"),
            self.body("C", 300.0, 300.0, delta="29.99"),
            self.body("D", 500.0, 9.0, delta="30.0"),
        ]
        peaks = {
            # A: 6.0 at 3.6 pixels and a larger peak at 5 pixels, outside; C: a peak under 5; D: none.
            15: [(6.0, 103.0, 52.0, "33"), (9.0, 100.0, 55.0, "33"), (4.9, 300.0, 301.0, "33")],
            # A keeps a peak at 4.0 pixels exactly; C has a strong one, which does not make it read.
            7: [(4.2, 100.0, 54.0, "33"), (8.0, 300.0, 300.0, "33")],
            9: [(7.0, 100.0, 54.1, "33")],
        }
        lines = [line.split("\t") for line in bbs.body_condition(bodies, peaks).splitlines()]
        head = [
            "name",
            "V",
            "delta_au",
            "column",
            "row",
            "snr_b15",
            "snr_b9",
            "snr_b7",
            "read",
            "kept_b9",
            "kept_b7",
        ]
        self.assertEqual(lines[0], head)
        self.assertEqual(
            lines[1], ["A", "21.0", "40.12", "100.0", "50.0", "6.0000", "", "4.2000", "True", "False", "True"]
        )
        self.assertEqual(lines[2], ["C", "21.0", "29.99", "300.0", "300.0", "4.9000", "", "8.0000", "False", "", ""])
        self.assertEqual(lines[3], ["D", "21.0", "30.00", "500.0", "9.0", "", "", "", "False", "", ""])
        with self.assertRaisesRegex(ValueError, "reference"):
            bbs.body_condition(bodies, {7: peaks[7]})

    def test_the_hashed_reader_equals_the_whole_list_at_the_radius_and_across_cells(self) -> None:
        # A fixed spread of 400 peaks: the fractional parts of three irrational multiples of the index.
        peaks = [
            (
                4.0 + 5.0 * (i * 0.6180339887 % 1.0),
                64.0 * (i * 0.7548776662 % 1.0),
                64.0 * (i * 0.5698402910 % 1.0),
                "33",
            )
            for i in range(1, 401)
        ]
        peaks += [(20.0, 36.0, 32.0, "33"), (30.0, 36.01, 32.0, "33")]
        read = bbs.nearest(peaks)
        for column, row in [(32.0, 32.0), (7.9, 8.1), (16.0, 8.0), (56.5, 16.0), (40.0, 39.9)]:
            whole = [p[0] for p in peaks if math.hypot(p[1] - column, p[2] - row) <= bbs.BODY_RADIUS]
            self.assertEqual(read(column, row), max(whole))
        self.assertEqual(read(32.0, 32.0), 20.0)
        self.assertTrue(math.isnan(read(500.0, 500.0)))

    def test_the_lattice_counts_the_places_read_and_those_that_keep_a_peak(self) -> None:
        first = (45 + bbs.CHANCE_STEP / 2, 1 + bbs.CHANCE_STEP / 2)
        peaks = {
            15: [
                (5.0, first[0] + 4.0, first[1], "33"),
                (6.0, first[0] + 32.0, first[1] + 1.0, "33"),
                (4.99, 1000.0, 1000.0, "33"),
            ],
            7: [(4.1, first[0] + 32.0, first[1] - 3.0, "33")],
            11: [],
        }
        lines = [line.split("\t") for line in bbs.chance_condition(peaks).splitlines()]
        self.assertEqual(lines[0], ["box_px", "places", "read", "share_read", "kept", "share_kept"])
        self.assertEqual(lines[1], ["11", "4096", "2", "0.0005", "0", "0.0000"])
        self.assertEqual(lines[2], ["7", "4096", "2", "0.0005", "1", "0.5000"])
        self.assertEqual(bbs.chance_condition({15: []}), "\t".join(lines[0]) + "\n")

    @pytest.mark.audit
    def test_the_retained_reads_fail_seven_on_one_body_nearer_than_the_search_and_hold_on_ccd_four(self) -> None:
        def rows(folder: Path) -> list[dict[str, str]]:
            return [r for r in bbs.read(folder / "known-body-condition.tsv") if r["read"] == "True"]

        third, fourth = rows(TABLES), rows(TABLES.with_name("tables-ccd4"))
        self.assertEqual(len(third), 3)
        failing = [r for r in third if r["kept_b7"] != "True"]
        self.assertEqual([(r["name"], r["delta_au"]) for r in failing], [("523746 (2014 UT114)", "14.96")])
        self.assertTrue(all(r["kept_b9"] == r["kept_b11"] == "True" for r in third))
        self.assertEqual(len(fourth), 5)
        self.assertTrue(all(r["kept_b7"] == r["kept_b9"] == "True" for r in fourth))

    @pytest.mark.audit
    def test_a_place_without_a_body_is_read_in_three_to_four_percent_and_then_fails_seven_in_a_third(self) -> None:
        for folder, read_places, kept in ((TABLES, "149", "93"), (TABLES.with_name("tables-ccd4"), "128", "88")):
            seven = next(r for r in bbs.read(folder / "known-body-chance.tsv") if r["box_px"] == "7")
            self.assertEqual((seven["places"], seven["read"], seven["kept"]), ("4096", read_places, kept))


@pytest.mark.audit
class ThirdCcd(unittest.TestCase):
    """Camera 3, CCD 2: the retained tables of records 21 and 22 against their inputs."""

    folder = TABLES.with_name("tables-cam3-ccd2")

    def test_the_rule_takes_seven_and_no_injection_lacks_a_score(self) -> None:
        tables = bbs.rule_sizes(self.folder)
        self.assertEqual((self.folder / "paired-core.tsv").read_text(), bbs.paired(tables))
        self.assertEqual((self.folder / "paired-missing.tsv").read_text(), bbs.missing(tables))
        rows = [line.split("\t") for line in bbs.paired(tables).splitlines()]
        named = {row[0]: dict(zip(rows[0], row, strict=True)) for row in rows[1:]}
        self.assertEqual([size for size, row in named.items() if row["chosen"] == "True"], ["7"])
        self.assertEqual([named[s]["net_gain"] for s in ("7", "9", "11")], ["+0.0298", "+0.0182", "+0.0105"])
        self.assertEqual((named["7"]["t"], named["7"]["t_over_larger"]), ("+3.72", "+2.28"))
        lacking = [line.split("\t")[3:6] for line in bbs.missing(tables).splitlines()[1:]]
        self.assertEqual(lacking, [["0", "0", "0"]] * 5)

    def test_the_census_names_no_body_and_the_lattice_keeps_three_in_four_at_seven(self) -> None:
        census = self.folder.parents[1] / "blind-s19-cam3-ccd2" / "known-bodies.tsv"
        self.assertEqual(len(census.read_text().splitlines()), 1)
        self.assertEqual(len((self.folder / "known-body-condition.tsv").read_text().splitlines()), 1)
        chance = [line.split("\t") for line in (self.folder / "known-body-chance.tsv").read_text().splitlines()[1:]]
        self.assertEqual(
            [(row[0], row[2], row[4]) for row in chance], [("11", "97", "91"), ("9", "97", "84"), ("7", "97", "73")]
        )

    def test_the_controls_of_the_run(self) -> None:
        tiles = [line.split("\t") for line in (self.folder / "star-model-tiles.tsv").read_text().splitlines()[1:]]
        self.assertEqual([row[0] for row in tiles], [str(k) for k in range(225)])
        self.assertEqual({(row[4], row[5]) for row in tiles}, {("0", "True")})
        self.assertEqual((self.folder / "pilot-controls.tsv").read_text().splitlines()[1], "15\t1\t1\t4\t4")
        for size, limit in ((15, 6.825), (11, 7.2022), (9, 7.1595), (7, 7.2025)):
            maxima = [
                line.split("\t") for line in (self.folder / f"reverse-core-maxima-b{size}.tsv").read_text().splitlines()
            ]
            column = maxima[0].index("value")
            self.assertEqual(max(float(row[column]) for row in maxima[1:]), limit)


class PeakTables(unittest.TestCase):
    def test_largest_peaks_and_core_maxima_order_values_as_numbers(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            peak_file(Path(scratch) / "f.gz", [("0,0", 5.0, 0, 0), ("0,1", 10.5, 1, 2), ("0,0", 7.25, 2, 4)])
            peak_file(Path(scratch) / "r.gz", [("0,1", 6.5, 0, 0), ("0,0", 6.0, 1, 2), ("0,1", 10.0, 2, 4)])
            passes = {"forward": bbs.snr_rows(Path(scratch) / "f.gz"), "reverse": bbs.snr_rows(Path(scratch) / "r.gz")}
        with mock.patch.object(bbs, "PEAKS", 2):
            text = bbs.largest_peaks(passes)
        self.assertEqual(
            text.splitlines(),
            [
                "pass\tvalue\tcolumn\trow\tdelta_au",
                "forward\t10.5\t1\t2\t45.0",
                "forward\t7.25\t2\t4\t45.0",
                "reverse\t10.0\t2\t4\t45.0",
                "reverse\t6.5\t0\t0\t45.0",
            ],
        )
        self.assertEqual(
            bbs.core_maxima(passes["reverse"]).splitlines(),
            ["core\tvalue\tcolumn\trow\tdelta_au", "0,0\t6.0\t1\t2\t45.0", "0,1\t10.0\t2\t4\t45.0"],
        )

    def test_tables_and_trace_run_from_an_admit_folder(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            out = Path(scratch) / "tables"
            for box, forward in ((15, [("0,0", 6.2, 10, 20)]), (7, [("0,0", 7.6, 12, 22), ("0,1", 5.0, 90, 90)])):
                admit = Path(scratch) / f"admit-{box}"
                admit.mkdir()
                peak_file(admit / "peaks-forward.tsv.gz", forward)
                peak_file(admit / "peaks-reverse.tsv.gz", [("0,0", 7.0, 3, 3), ("0,1", 6.0, 4, 4)])
                (admit / "injections-grid7.tsv").write_text(f"injections {box}\n")
                (admit / "thresholds.tsv").write_text("shell\tR_s\nall\t7.0000\n")
                with mock.patch.object(sys, "argv", ["x", "tables", str(admit), str(out), str(box)]):
                    bbs.main()
            self.assertEqual((out / "injections-grid7-b7.tsv").read_text(), "injections 7\n")
            self.assertEqual(bbs.threshold(bbs.read(out / "thresholds-b15.tsv")), 7.0)
            self.assertEqual(len(bbs.read(out / "peaks-b7.tsv")), 4)
            self.assertEqual(
                [(r["core"], r["value"], r["column"]) for r in bbs.read(out / "reverse-core-maxima-b7.tsv")],
                [("0,0", "7.0", "3"), ("0,1", "6.0", "4")],
            )
            argv = ["x", "trace", str(out), f"15={scratch}/admit-15", f"7={scratch}/admit-7"]
            with mock.patch.object(sys, "argv", argv), mock.patch("builtins.print"):
                bbs.main()
            self.assertEqual(
                (out / "new-peaks.tsv").read_text().splitlines(),
                ["box_px\tcolumn\trow\tdelta_au\tvalue_b15\tvalue_b7", "7\t12\t22\t45.0\t6.2000\t7.6000"],
            )

    def test_trace_lists_peaks_new_above_threshold_and_follows_them_across_sizes(self) -> None:
        peaks = {
            15: [(8.4, 100.0, 50.0, "48.3"), (6.2, 10.0, 20.0, "94.2"), (6.9, 300.0, 300.0, "33.0")],
            9: [(6.1, 13.0, 23.0, "94.2"), (7.0, 11.0, 21.0, "94.2"), (6.5, 300.0, 300.0, "33.0")],
            7: [(9.6, 101.0, 50.0, "48.3"), (7.6, 12.0, 22.0, "94.2"), (7.3, 500.0, 5.0, "64.3")],
        }
        text = bbs.trace(peaks, {15: 7.2, 9: 7.2, 7: 7.1})
        self.assertEqual(
            text.splitlines(),
            [
                "box_px\tcolumn\trow\tdelta_au\tvalue_b15\tvalue_b9\tvalue_b7",
                # (12, 22) is new at 7: (10, 20) at 15 lies 2.8 px away, under 7.2; at 9 two peaks lie within 4 px,
                # 6.1 listed first and 7.0 the larger.
                "7\t12\t22\t94.2\t6.2000\t7.0000\t7.6000",
                # (500, 5) has no peak within 4 px at 15 or 9. (101, 50) is the find, above 7.2 at 15, and is left out.
                "7\t500\t5\t64.3\tnone\tnone\t7.3000",
            ],
        )
        # At 9 only the find exceeds 7.2, so 9 contributes no row; a peak exactly at the threshold is not above it.
        self.assertEqual(
            len(bbs.trace({15: peaks[15], 9: [(7.2, 11.0, 21.0, "94.2")]}, {15: 7.2, 9: 7.2}).splitlines()), 1
        )
        # A peak exactly NEAR away is near, and a reference peak exactly at the reference threshold hides nothing.
        edge = {15: [(7.2, 10.0, 20.0, "94.2")], 7: [(7.6, 10.0, 20.0 + bbs.NEAR, "94.2")]}
        self.assertEqual(bbs.trace(edge, {15: 7.2, 7: 7.1}).splitlines()[1:], ["7\t10\t24\t94.2\t7.2000\t7.6000"])
        edge[15] = [(7.3, 10.0, 20.0, "94.2")]
        self.assertEqual(len(bbs.trace(edge, {15: 7.2, 7: 7.1}).splitlines()), 1)
        edge[7] = [(7.6, 10.0, 20.5 + bbs.NEAR, "94.2")]
        self.assertEqual(bbs.trace(edge, {15: 7.2, 7: 7.1}).splitlines()[1:], ["7\t10\t24.5\t94.2\tnone\t7.6000"])

    def test_faint_runs_the_engine_with_the_faint_factors(self) -> None:
        engine = mock.Mock(GRID7_FACTORS=(1.0, 1.5, 2.0, 3.0))
        with mock.patch.dict(sys.modules, {"blind_search_ccd": engine}), mock.patch.object(sys, "argv", ["x"]):
            bbs.faint(["search3", "B", "O", "grid7", "--variant", "V4b9"])
            self.assertEqual(sys.argv[1:], ["search3", "B", "O", "grid7", "--variant", "V4b9"])
            self.assertEqual(Path(sys.argv[0]), bbs.HERE.parent / "blind_search_ccd.py")
        self.assertEqual(engine.GRID7_FACTORS, bbs.FAINT)
        engine.main.assert_called_once_with()
        with mock.patch.dict(sys.modules, {"blind_search_ccd": mock.Mock(GRID7_FACTORS=(1.0, 2.0))}):
            with self.assertRaises(SystemExit):
                bbs.faint([])


if __name__ == "__main__":
    unittest.main()
