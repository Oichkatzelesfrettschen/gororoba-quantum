"""Box-size recovery table: counts, the paired change, the sign test and the retained file against its inputs."""

from __future__ import annotations

import math
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model/background-box-size"))
import background_box_size as bbs  # noqa: E402

TABLES = ROOT / "docs/evidence/tess-tglc-star-model/background-box-size/tables"


def injections(scores: list[float], limit: float, flags: dict[int, bool] | None = None) -> list[dict[str, str]]:
    """One injection a score, at factor FAINT[n % 4]; the recovery flag is score > limit unless flags overrides it."""
    rows = []
    for n, score in enumerate(scores):
        flag = (flags or {}).get(n, score > limit)
        rows.append(
            {
                "column": str(10 * n),
                "row": "5",
                "factor_of_0.91_e_s": str(bbs.FAINT[n % 4]),
                "delta_au": "33.0",
                "peak_score": "nan" if math.isnan(score) else f"{score:.3f}",
                "recovered_single": str(flag),
            }
        )
    return rows


def thresholds(limit: float) -> list[dict[str, str]]:
    return [{"shell": "1", "R_s": "6.0000"}, {"shell": "all", "R_s": f"{limit:.4f}"}]


class RecoveryTable(unittest.TestCase):
    def test_counts_pairs_and_changes_of_a_hand_built_case(self) -> None:
        base = [6.0, 8.0, 5.0, 9.0, 7.5, float("nan"), 6.9, 10.0]
        small = [7.2, 8.8, 5.5, 9.9, 6.6, 7.4, float("nan"), 11.0]
        rows = bbs.summarize(
            {15: (injections(base, 7.0), thresholds(7.0)), 9: (injections(small, 7.1), thresholds(7.1))}
        )
        reference, other = rows
        self.assertEqual([r["box_px"] for r in rows], ["15", "9"])
        # At 15 px: 8.0, 9.0, 7.5 and 10.0 exceed 7.0. At 9 px: 7.2, 8.8, 9.9, 7.4 and 11.0 exceed 7.1.
        self.assertEqual((reference["recovered"], other["recovered"]), ("4", "5"))
        self.assertEqual((reference["no_peak"], other["no_peak"]), ("1", "1"))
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
        # Printed scores of the 9 px box above the reference threshold 7.0 and above the larger threshold 7.1.
        self.assertEqual(
            (other["recovered_at_reference_threshold"], other["recovered_at_largest_threshold"]), ("5", "5")
        )
        self.assertEqual(
            (reference["recovered_at_reference_threshold"], reference["recovered_at_largest_threshold"]), ("4", "4")
        )

    def test_sign_test_is_the_exact_two_sided_binomial(self) -> None:
        self.assertEqual(bbs.sign_test(0, 0), 1.0)
        self.assertEqual(bbs.sign_test(3, 3), 1.0)
        self.assertAlmostEqual(bbs.sign_test(18, 1), 40 / 2**19, places=15)
        self.assertAlmostEqual(bbs.sign_test(1, 18), 40 / 2**19, places=15)
        self.assertAlmostEqual(bbs.sign_test(29, 0), 2 / 2**29, places=20)
        self.assertAlmostEqual(bbs.sign_test(12, 2), 2 * (1 + 14 + 91) / 2**14, places=15)

    def test_a_flag_may_differ_from_the_printed_score_only_inside_the_rounding_window(self) -> None:
        # 7.175 printed against 7.1747: the unrounded score can lie on either side, so either flag stands.
        for flag in (True, False):
            rows = injections([7.175, 9.0], 7.1747, {0: flag})
            self.assertEqual(len(bbs.recovered(rows, 7.1747)), 1 + flag)
        with self.assertRaises(ValueError):
            bbs.recovered(injections([7.3, 9.0], 7.1747, {0: False}), 7.1747)
        with self.assertRaises(ValueError):
            bbs.recovered(injections([7.0, 9.0], 7.1747, {0: True}), 7.1747)
        with self.assertRaises(ValueError):
            bbs.recovered(injections([float("nan"), 9.0], 7.1747, {0: True}), 7.1747)

    def test_inputs_that_cannot_be_compared_are_refused(self) -> None:
        nine = (injections([7.2, 8.8], 7.1), thresholds(7.1))
        with self.assertRaises(ValueError):
            bbs.summarize({9: nine})
        with self.assertRaises(ValueError):
            bbs.summarize({15: (injections([7.2, 8.8, 9.0], 7.0), thresholds(7.0)), 9: nine})
        with self.assertRaises(ValueError):
            bbs.summarize({15: (injections([7.2, 8.8], 7.0), [{"shell": "1", "R_s": "6.0"}]), 9: nine})
        with self.assertRaises(ValueError):
            bbs.scores(injections([7.2], 7.0) * 2)
        with self.assertRaises(ValueError):
            bbs.paired_change({("a",): 7.0, ("b",): float("nan")}, {("a",): 6.0, ("b",): 6.0})

    def test_retained_table_is_the_recomputation_and_a_changed_input_fails_the_check(self) -> None:
        tables = bbs.load(TABLES)
        self.assertEqual(sorted(tables), [5, 7, 9, 11, 15])
        self.assertTrue(all(len(i) == 256 for i, _ in tables.values()))
        self.assertEqual((TABLES / "recovery.tsv").read_text(), bbs.render(bbs.summarize(tables)))
        with tempfile.TemporaryDirectory() as scratch:
            for path in TABLES.glob("*-b*.tsv"):
                (Path(scratch) / path.name).write_text(path.read_text())
            (Path(scratch) / "recovery.tsv").write_text((TABLES / "recovery.tsv").read_text())
            with mock.patch.object(sys, "argv", ["x", "score", scratch, "--check"]), mock.patch("builtins.print"):
                bbs.main()
            changed = Path(scratch) / "thresholds-b7.tsv"
            changed.write_text(changed.read_text().replace("7.0925", "7.5925"))
            with (
                mock.patch.object(sys, "argv", ["x", "score", scratch, "--check"]),
                self.assertRaises((SystemExit, ValueError)),
            ):
                bbs.main()

    def test_largest_peaks_keep_snr_rows_in_falling_order(self) -> None:
        import gzip

        with tempfile.TemporaryDirectory() as scratch:
            for name, values in (("forward", (5.0, 9.5, 7.25)), ("reverse", (6.5, 6.0, 7.0))):
                rows = ["statistic\tvalue\tcolumn\trow\tdelta_au", "plain\t99.0\t1\t1\t33.0"]
                rows += [f"snr\t{v}\t{n}\t{2 * n}\t45.0" for n, v in enumerate(values)]
                with gzip.open(Path(scratch) / f"peaks-{name}.tsv.gz", "wt") as handle:
                    handle.write("\n".join(rows) + "\n")
            with mock.patch.object(bbs, "PEAKS", 2):
                text = bbs.largest_peaks(Path(scratch))
        self.assertEqual(
            text.splitlines(),
            [
                "pass\tvalue\tcolumn\trow\tdelta_au",
                "forward\t9.5\t1\t2\t45.0",
                "forward\t7.25\t2\t4\t45.0",
                "reverse\t7.0\t2\t4\t45.0",
                "reverse\t6.5\t0\t0\t45.0",
            ],
        )

    def test_trace_lists_peaks_new_above_threshold_and_follows_them_across_sizes(self) -> None:
        peaks = {
            15: [(8.4, 100.0, 50.0, "48.3"), (6.2, 10.0, 20.0, "94.2"), (6.9, 300.0, 300.0, "33.0")],
            9: [(9.2, 100.0, 50.0, "48.3"), (7.0, 11.0, 21.0, "94.2"), (6.5, 300.0, 300.0, "33.0")],
            7: [(9.6, 101.0, 50.0, "48.3"), (7.6, 12.0, 22.0, "94.2"), (7.3, 500.0, 5.0, "64.3")],
        }
        text = bbs.trace(peaks, {15: 7.2, 9: 7.2, 7: 7.1})
        self.assertEqual(
            text.splitlines(),
            [
                "box_px\tcolumn\trow\tdelta_au\tvalue_b15\tvalue_b9\tvalue_b7",
                # (12, 22) is new at 7: (10, 20) at 15 lies 2.8 px away, under 7.2; (11, 21) at 9 lies 1.4 px away.
                "7\t12\t22\t94.2\t6.2000\t7.0000\t7.6000",
                # (500, 5) has no peak within 4 px at 15 or 9. (101, 50) is the find, above 7.2 at 15, and is left out.
                "7\t500\t5\t64.3\tnone\tnone\t7.3000",
            ],
        )
        # At 9 only the find exceeds 7.2, so 9 contributes no row; a peak exactly at the threshold is not above it.
        self.assertEqual(
            len(bbs.trace({15: peaks[15], 9: [(7.2, 11.0, 21.0, "94.2")]}, {15: 7.2, 9: 7.2}).splitlines()), 1
        )

    def test_faint_runs_the_engine_with_the_faint_factors(self) -> None:
        engine = mock.Mock(GRID7_FACTORS=(1.0, 1.5, 2.0, 3.0))
        with mock.patch.dict(sys.modules, {"blind_search_ccd": engine}), mock.patch.object(sys, "argv", ["x"]):
            bbs.faint(["search3", "B", "O", "grid7", "--variant", "V4b9"])
            self.assertEqual(sys.argv[1:], ["search3", "B", "O", "grid7", "--variant", "V4b9"])
        self.assertEqual(engine.GRID7_FACTORS, bbs.FAINT)
        engine.main.assert_called_once_with()
        with mock.patch.dict(sys.modules, {"blind_search_ccd": mock.Mock(GRID7_FACTORS=(1.0, 2.0))}):
            with self.assertRaises(SystemExit):
                bbs.faint([])


if __name__ == "__main__":
    unittest.main()
