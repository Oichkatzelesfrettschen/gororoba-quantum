"""Segment rule, stationary score and sb_ident parsing of the CCD 3 candidate vetting probe."""

import datetime
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "docs" / "evidence" / "tess-tglc-star-model"))
import blind_s19_ccd3_vet as vet  # noqa: E402


class SegmentTest(unittest.TestCase):
    def setUp(self) -> None:
        self.times = np.concatenate([np.arange(12.0), 20.0 + np.arange(12.0)])
        self.ranges = vet.segment_edges(self.times)
        self.u = np.zeros((24, 5, 5))
        self.w = np.ones((24, 5, 5))
        self.xs = np.full(24, 2)
        self.ys = np.full(24, 2)

    def test_six_segments_split_at_the_gap(self) -> None:
        self.assertEqual(self.ranges, [(0, 4), (4, 8), (8, 12), (12, 16), (16, 20), (20, 24)])

    def test_uniform_signal_is_consistent(self) -> None:
        self.u[:, 2, 2] = 1.0
        robust, segments = vet.segment_scores(self.u, self.w, self.xs, self.ys, self.ranges, 1.0)
        self.assertAlmostEqual(robust, 24.0 / np.sqrt(24.0))
        np.testing.assert_allclose(segments, 4.0 / 2.0)
        self.assertEqual(vet.verdict(segments), (6, 1.0 / 6.0, True))

    def test_one_segment_signal_is_not_consistent(self) -> None:
        self.u[4:8, 2, 2] = 3.0
        _robust, segments = vet.segment_scores(self.u, self.w, self.xs, self.ys, self.ranges, 1.0)
        count, share, consistent = vet.verdict(segments)
        self.assertEqual((count, share, consistent), (1, 1.0, False))

    def test_off_cube_bins_carry_no_weight(self) -> None:
        self.u[:, 2, 2] = 1.0
        xs = self.xs.copy()
        xs[:4] = 9
        _robust, segments = vet.segment_scores(self.u, self.w, xs, self.ys, self.ranges, 1.0)
        self.assertTrue(np.isnan(segments[0]))

    def test_stationary_score(self) -> None:
        self.u[:, 1, 3] = 2.0
        still = vet.stationary_scores(self.u, self.w, 4.0)
        self.assertAlmostEqual(still[1, 3], 48.0 / np.sqrt(96.0))
        self.assertEqual(still[0, 0], 0.0)


class SexagesimalTest(unittest.TestCase):
    def test_round_trip_of_sb_ident_forms(self) -> None:
        self.assertAlmostEqual(vet.parse_sexagesimal("04:11:14.07", True), 15.0 * (4 + 11 / 60 + 14.07 / 3600))
        self.assertAlmostEqual(vet.parse_sexagesimal("+27 59'26.4\"", False), 27 + 59 / 60 + 26.4 / 3600)
        self.assertAlmostEqual(vet.parse_sexagesimal("-00 05'00.0\"", False), -5 / 60)
        self.assertEqual(vet.sexagesimal(-5 / 60, True), "-00-05-00.0")


class ClosingTest(unittest.TestCase):
    def test_a_peak_closes_on_answers_of_its_closing_day(self) -> None:
        day = datetime.date(2026, 12, 26)
        vet.require_current([{"asked": "2026-12-26"}, {"asked": "2026-12-27"}], day)
        with self.assertRaisesRegex(SystemExit, "older than the closing day"):
            vet.require_current([{"asked": "2026-12-26"}, {"asked": "2026-12-21"}], day)
        for answers in ([{"asked": "2026-12-26"}, {}], [{"asked": ""}], []):
            with self.assertRaisesRegex(SystemExit, "names no day"):
                vet.require_current(answers, day)

    def test_an_option_counts_in_both_spellings_and_an_unknown_one_stops(self) -> None:
        names = ("--sb-ident", "--closing")
        for words in (["--closing", "2026-12-31"], ["--closing=2026-12-31"]):
            self.assertEqual(
                vet.split_options(["known", "d", *words], names), (["known", "d"], {"--closing": "2026-12-31"})
            )
        for words in (
            ["--closin=2026-12-31"],
            ["--closing"],
            ["--closing="],
            ["--sb-ident", "--closing", "2026-12-31"],
        ):
            with self.assertRaisesRegex(SystemExit, "no option"):
                vet.split_options(["known", "d", *words], names)


class HorizonsTest(unittest.TestCase):
    def test_command_of_sb_ident_names(self) -> None:
        self.assertEqual(vet.horizons_command("833016 (2010 GV78)"), ("833016;", "833016"))
        self.assertEqual(vet.horizons_command("(2023 QM43)"), ("DES=2023 QM43;", "2023 QM43"))
        self.assertEqual(vet.horizons_command("433 Eros (A898 PA)"), ("433;", "433"))
        self.assertEqual(vet.horizons_command("C/2019 L3 (ATLAS)"), ("DES=C/2019 L3;CAP;", "C/2019 L3"))
        self.assertEqual(vet.horizons_command("29P/Schwassmann-Wachmann 1"), ("DES=29P;CAP;", "29P"))
        with self.assertRaises(ValueError):
            vet.horizons_command("2010 GV78")

    def test_radec_rows_in_order(self) -> None:
        text = (
            "Target body name: 833016 (2010 GV78)\n$$SOE\n"
            " 2019-Nov-28 12:45, , ,70.41151,39.71493,\n 2019-Nov-28 13:45,*,m,70.40079,39.71693,\n$$EOE\n"
        )
        rows = [(70.41151, 39.71493), (70.40079, 39.71693)]
        self.assertEqual(vet.horizons_radec({"result": text}, "833016"), rows)
        with self.assertRaises(SystemExit):
            vet.horizons_radec({"result": text}, "2010 KX84")


if __name__ == "__main__":
    unittest.main()
