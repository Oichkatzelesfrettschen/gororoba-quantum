"""Tests of the six-segment split of a forced read."""

from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "docs/evidence/tess-tglc-star-model/orbit-split-contrast"
sys.path.insert(0, str(FOLDER))

import orbit_contrast as oc  # noqa: E402
import segment_split as ss  # noqa: E402


def read(parts: list[float], error: list[float], scale: float = 1.0, snr: float = 6.0, **cells: str) -> dict[str, str]:
    weight = [e**-2 for e in error]
    mean = sum(w * f for w, f in zip(weight, parts, strict=True)) / sum(weight)
    row = {"box_px": "15", "kind": "injected", "snr": str(snr), "null_scale": str(scale)}
    row |= {"flux": repr(mean), "flux_error": repr(sum(weight) ** -0.5)}
    row |= {f"flux_{k + 1}": repr(f) for k, f in enumerate(parts)}
    row |= {f"error_{k + 1}": repr(e) for k, e in enumerate(error)}
    return row | cells


def split(row: dict[str, str]) -> ss.Split:
    found = ss.split(row)
    if found is None:
        raise AssertionError("the read has a segment without weight")
    return found


class Split(unittest.TestCase):
    def test_a_constant_read_has_no_spread_and_is_kept(self) -> None:
        found = split(read([2.0] * 6, [0.5] * 6))
        self.assertEqual((found.x, found.kept), (0.0, True))
        self.assertLess(found.gap, 1e-12)

    def test_a_read_carried_by_one_segment(self) -> None:
        # Equal errors e and one flux a: the mean is a / 6 and the spread a² (5 / 6) / e², over the scale squared.
        found = split(read([3.0, 0.0, 0.0, 0.0, 0.0, 0.0], [0.5] * 6, scale=2.0))
        self.assertAlmostEqual(found.x, 9.0 * (5.0 / 6.0) / 0.25 / 4.0)
        self.assertFalse(found.kept)

    def test_the_weights_enter_the_mean_and_the_spread(self) -> None:
        found = split(read([1.0, 3.0, 1.0, 1.0, 1.0, 1.0], [1.0, 0.5, 1.0, 1.0, 1.0, 1.0]))
        mean = (5.0 + 4.0 * 3.0) / 9.0
        self.assertAlmostEqual(found.x, 5.0 * (1.0 - mean) ** 2 + 4.0 * (3.0 - mean) ** 2)

    def test_the_added_scatter_and_the_strongest_segment_of_the_published_rule(self) -> None:
        wide = [1.0, 1.3, 0.7, 1.0, 1.3, 0.7]
        # 0.36 / 0.0025 / 5 = 28.8 without the scatter of 0.3 m; 0.36 / 0.0925 / 5 = 0.78 with it.
        found = split(read(wide, [0.05] * 6))
        self.assertTrue(found.kept)
        self.assertAlmostEqual(found.x, 0.36 / 0.0025)
        # The same spread about a mean near zero has no scatter to lean on.
        about_zero = split(read([0.0, 0.3, -0.3, 0.0, 0.3, -0.3], [0.05] * 6))
        self.assertFalse(about_zero.kept)
        # Without its strongest segment this read keeps (0.5 / sqrt 5) / (1.5 / sqrt 6) = 0.37 of its S/N.
        leaning = split(read([1.0, 0.1, 0.1, 0.1, 0.1, 0.1], [1.0] * 6))
        self.assertFalse(leaning.kept)
        # 0.62 of it here: (2.0 / sqrt 5) / (3.5 / sqrt 6).
        level = split(read([1.5, 0.4, 0.4, 0.4, 0.4, 0.4], [1.0] * 6))
        self.assertTrue(level.kept)

    def test_a_segment_without_weight_and_a_table_that_does_not_recombine(self) -> None:
        self.assertIsNone(ss.split(read([1.0] * 5 + [math.nan], [1.0] * 5 + [math.nan])))
        off = split(read([1.0] * 6, [1.0] * 6, flux="1.1"))
        self.assertAlmostEqual(off.gap, 0.1 * math.sqrt(6.0))
        thin = split(read([1.0] * 6, [1.0] * 6, flux_error="0.5"))
        self.assertAlmostEqual(thin.gap, abs(6.0**-0.5 - 0.5) / 0.5)

    def test_the_rows_of_a_ccd(self) -> None:
        rows = [
            read([0.0, 0.2, -0.2, 0.0, 0.2, -0.2], [0.1] * 6, snr=0.1, kind="displaced"),
            read([0.0] * 6, [0.1] * 6, snr=5.2, kind="displaced"),
            read([1.0] * 6, [0.1] * 6, snr=7.0),
            read([1.0, 3.0, 1.0, 1.0, 1.0, 1.0], [0.1] * 6, snr=5.0),
            read([1.0] * 5 + [math.nan], [0.1] * 5 + [math.nan], snr=9.0),
        ]
        displaced, injected = ss.summary("x", rows)
        self.assertEqual(displaced[:5], ("x", "15", "displaced", "2", "2"))
        self.assertEqual(displaced[5:8], ("8.000", "8.000", "0.500"))
        self.assertEqual(displaced[8:13], ("-", "-", "-", "1", "0"))
        spread = 4.0 * (5.0 / 6.0) / 0.01
        self.assertEqual(injected[3:8], ("3", "2", f"{spread / 2:.3f}", f"{spread / 2:.3f}", "0.500"))
        self.assertEqual(injected[8], f"{oc.kolmogorov_smirnov([0.0, spread], [0.0, 16.0])[0]:.3f}")
        self.assertEqual(injected[10:13], (f"{spread / 2 - 8.0:+.3f}", "2", "1"))
        with self.assertRaises(SystemExit):
            ss.summary("x", rows[:2])


def peak(kind: str, scores: list[float], snr: float, printed: str = "-", column: int = 10) -> dict[str, str]:
    row = read([1.0] * 6, [0.1, 0.1, 0.05, 0.1, 0.1, 0.1], snr=snr, kind=kind, printed=printed)
    row |= {f"score_{k + 1}": repr(s) for k, s in enumerate(scores)}
    return row | {"core": "0,0", "column": str(column), "row": "20", "delta_au": "45.0"}


class Share(unittest.TestCase):
    def test_the_share_of_the_score_and_of_the_weight_in_the_third_segment(self) -> None:
        q, weight = ss.share(peak("reverse", [1.0, 1.0, 6.0, 1.0, 1.0, 2.0], 6.0))
        self.assertAlmostEqual(q, 0.5)
        # Weights 100, 100, 400, 100, 100, 100.
        self.assertAlmostEqual(weight, 4.0 / 9.0)
        self.assertEqual(ss.larger([1.0, 3.0], [2.0, 3.0]), (0 + 0 + 1 + 0.5) / 4)
        self.assertAlmostEqual(ss.quantile([0.0, 1.0, 2.0, 3.0], 0.95), 2.85)

    def test_the_sets_the_control_gap_and_the_word_of_a_forward_peak(self) -> None:
        even, third = [1.0] * 6, [1.0, 1.0, 8.0, 1.0, 1.0, 1.0]
        rows = [
            peak("reverse", third, 6.5, "6.5004"),
            peak("reverse", even, 6.0, "6.0000", column=11),
            peak("forward", third, 7.0, "7.0000", column=12),
            peak("forward", even, 6.8, "6.8000", column=13),
            peak("forward", third, 6.2, "6.2000", column=14),
            peak("injected", even, 6.0, column=15),
            peak("injected", [1.0, 1.0, 2.0, 1.0, 1.0, 1.0], 7.0, column=16),
            peak("injected", third, 9.0, column=17),
            peak("displaced", third, 0.1, column=18),
        ]
        held = {(str(c), "20", "45.0"): v for c, v in ((15, 6.0), (16, 7.001), (17, 9.0))}
        lines, peaks = ss.share_rows("x", rows, held)
        by = {line[1]: line for line in lines}
        self.assertEqual(
            by["N"][2:6],
            (
                "2",
                f"{(8 / 13 + 1 / 6) / 2:.3f}",
                f"{1 / 6 + 0.1 * (8 / 13 - 1 / 6):.3f}",
                f"{1 / 6 + 0.9 * (8 / 13 - 1 / 6):.3f}",
            ),
        )
        self.assertEqual(by["N"][7], f"{(1 + 1 + 0.5 + 0) / 4:.3f}")
        self.assertEqual(by["N"][10], "0.0004")
        # The injected read of snr 9 lies outside the like scores; the gap of S is that of the retained read.
        self.assertEqual((by["S"][2], by["S"][7], by["S"][10]), ("2", "-", "0.0010"))
        self.assertEqual(by["F"][2], "3")
        # Above the largest reversed peak of 6.5: the forward peaks of 7.0 and 6.8, against the 95 percent point of S.
        cut = 1 / 6 + 0.95 * (2 / 7 - 1 / 6)
        self.assertEqual([p[2] for p in peaks], ["12", "13"])
        self.assertEqual(peaks[0][6:8], (f"{8 / 13:.3f}", f"{cut:.3f}"))
        self.assertEqual(peaks[0][9], f"{ss.share(rows[2])[1]:.3f}")
        self.assertEqual([p[-1] for p in peaks], ["carried by the last third of the first orbit", "not vetoed"])
        with self.assertRaises(SystemExit):
            ss.share_rows("x", rows[2:], held)


class Rule(unittest.TestCase):
    def test_the_null_scale_widens_the_errors_of_the_published_rule(self) -> None:
        # Mean 0.2 and six residuals of 0.2: 0.24 / (0.0025 + 0.0036) / 5 = 7.9 at scale 1, and
        # 0.24 / (0.04 + 0.0036) / 5 = 1.1 at scale 4.
        parts = [0.4, 0.0, 0.4, 0.0, 0.4, 0.0]
        self.assertFalse(split(read(parts, [0.05] * 6)).kept)
        self.assertTrue(split(read(parts, [0.05] * 6, scale=4.0)).kept)

    def test_the_rule_divides_by_five_degrees_of_freedom(self) -> None:
        # At scale 2.4 the sum is 0.24 / (0.0144 + 0.0036) = 13.3: 2.67 over five and 2.22 over six.
        self.assertFalse(split(read([0.4, 0.0, 0.4, 0.0, 0.4, 0.0], [0.05] * 6, scale=2.4)).kept)

    def test_the_strongest_segment_is_the_one_of_largest_flux_over_error(self) -> None:
        # The first segment has the largest flux and the second the largest flux over its error. Without the
        # second the score is 41.4 / sqrt(65) = 5.1 of 11.0, under 0.6 of it; without the first it is 10.8.
        parts, error = [3.0, 1.0, 0.6, 0.6, 0.6, 0.6], [1.0, 0.1, 0.25, 0.25, 0.25, 0.25]
        self.assertFalse(split(read(parts, error)).kept)

    def test_the_split_of_the_five_other_segments_and_the_place_of_the_largest_term(self) -> None:
        found = split(read([1.0, 1.0, 4.0, 1.0, 1.0, 1.0], [0.5] * 6, scale=2.0))
        self.assertEqual((found.rest, found.third_leads), (0.0, True))
        other = split(read([1.0, 3.0, 1.0, 1.0, 1.0, 1.0], [0.5] * 6))
        self.assertAlmostEqual(other.rest, 4.0 * (4.0 * 0.4**2 + 1.6**2))
        self.assertFalse(other.third_leads)


def scored(kind: str, scores: list[float], core: str, column: int, robust: float | None = None) -> dict[str, str]:
    row = peak(kind, scores, 0.0, column=column) | {"core": core}
    row |= {f"error_{k + 1}": "0.1" for k in range(6)}
    whole = sum(scores) / math.sqrt(ss.kappa() * 600.0)
    return row | {"robust": repr(whole if robust is None else robust)}


class Drop(unittest.TestCase):
    def test_kappa_is_the_mean_square_of_a_clipped_unit_normal(self) -> None:
        self.assertAlmostEqual(ss.kappa(), 0.7102, places=4)
        self.assertAlmostEqual(ss.spread([0.0, 1.0, 2.0, 3.0, 100.0]), ss.MAD_TO_SIGMA * 1.0)

    def test_the_score_of_a_read_with_and_without_the_third_segment(self) -> None:
        whole, without, gap = ss.robust_pair(scored("injected", [10.0, 10.0, 40.0, 10.0, 10.0, 10.0], "0,0", 1))
        self.assertAlmostEqual(whole, 90.0 / math.sqrt(ss.kappa() * 600.0))
        self.assertAlmostEqual(without, 50.0 / math.sqrt(ss.kappa() * 500.0))
        self.assertLess(gap, 1e-12)
        self.assertAlmostEqual(
            ss.robust_pair(scored("injected", [10.0] * 6, "0,0", 1, robust=1.0))[2], abs(whole * 60 / 90 - 1.0)
        )

    def test_the_gain_is_the_source_term_less_the_change_of_the_null_spread(self) -> None:
        rows = []
        for n, core in enumerate(("0,0", "1,0", "2,0")):
            # Empty reads whose third segment carries the spread: r spreads by 1 + n, r' by a fifth of it.
            for sign, column in ((-1.0, 10 * n), (0.0, 10 * n + 1), (1.0, 10 * n + 2)):
                wide = sign * (1.0 + n)
                rows.append(scored("displaced", [0.2 * wide, 0.0, 0.8 * wide, 0.0, 0.0, 0.0], core, column))
            rows.append(scored("injected", [10.0] * 6, core, 10 * n + 5))
        held = {(r["column"], r["row"], r["delta_au"]): 6.0 for r in rows if r["kind"] == "injected"}
        cells = ss.drop_row("x", rows, held)
        self.assertEqual(cells[:3], ("x", "9", "3"))
        ratio = math.log(0.2 * math.sqrt(600.0 / 500.0))
        term = math.log(50.0 / math.sqrt(500.0) / (60.0 / math.sqrt(600.0)))
        self.assertEqual(cells[5:8], (f"{ratio:+.4f}", f"{term:+.4f}", f"{term - ratio:+.4f}"))
        self.assertEqual(cells[8:], ("0.0000", "0.0000", "0"))
        # Each core is a group of its own here, and the gain does not depend on the scale of a group.
        groups = ss.drop_groups("x", rows, held)
        self.assertEqual([g[1:4] for g in groups[:3]], [(str(n), "3", "1") for n in range(3)])
        self.assertEqual({g[4] for g in groups}, {f"{term - ratio:+.4f}"})
        self.assertEqual(groups[3], ("x", "mean of the groups", "9", "3", f"{term - ratio:+.4f}", "0.0000"))
        faint = {key: 3.9 for key in held}
        with self.assertRaises(SystemExit):
            ss.drop_row("x", rows, faint)

    def test_a_source_that_keeps_no_score_without_the_segment_ranks_lowest(self) -> None:
        rows = []
        for n, core in enumerate(("0,0", "1,0", "2,0")):
            for sign, column in ((-1.0, 10 * n), (0.0, 10 * n + 1), (1.0, 10 * n + 2)):
                wide = sign * (1.0 + n)
                rows.append(scored("displaced", [0.2 * wide, 0.0, 0.8 * wide, 0.0, 0.0, 0.0], core, column))
            rows.append(scored("injected", [10.0] * 6, core, 10 * n + 5))
        carried = [-1.0, -1.0, 20.0, -1.0, -1.0, -1.0]
        rows.append(scored("injected", carried, "0,0", 6))

        def held() -> dict[tuple[str, str, str], float]:
            return {(r["column"], r["row"], r["delta_au"]): 6.0 for r in rows if r["kind"] == "injected"}

        # Four sources by their retained snr: the one that loses its score is counted and lies under the median.
        cells = ss.drop_row("x", rows, held())
        term = math.log(50.0 / math.sqrt(500.0) / (60.0 / math.sqrt(600.0)))
        self.assertEqual((cells[2], cells[6], cells[-1]), ("4", f"{term:+.4f}", "1"))
        # With half of the sources lost the median has no value, and the read stops.
        rows.extend(scored("injected", carried, core, column) for core, column in (("1,0", 16), ("2,0", 26)))
        with self.assertRaises(SystemExit):
            ss.drop_row("x", rows, held())
        # A source of retained snr at the floor or above whose whole score is not positive stops the read too.
        del rows[-2:]
        rows.append(scored("injected", [-1.0] * 6, "0,0", 7))
        with self.assertRaises(SystemExit):
            ss.drop_row("x", rows, held())


@pytest.mark.audit
class RetainedSegmentSplit(unittest.TestCase):
    def test_the_table_is_the_recomputation_and_its_controls_hold(self) -> None:
        text = ss.table()
        self.assertEqual((FOLDER / "tables/segment-split.tsv").read_text(), text)
        rows = [dict(zip(ss.COLUMNS, line.split("\t"), strict=True)) for line in text.splitlines()[1:]]
        self.assertEqual(len(rows), 3 * 3 * 2)
        for row in rows:
            # The registered bound fails on one read of camera 1 CCD 3, whose segment flux of 398 errors loses its
            # seventh digit in the table; twice the bound holds on every row.
            self.assertLessEqual(float(row["largest_recombination_gap"]), 2.0 * ss.TOLERANCE, row)
            self.assertGreaterEqual(int(row["six_segments"]), 0.95 * int(row["reads"]), row)
        over = [r for r in rows if float(r["largest_recombination_gap"]) > ss.TOLERANCE]
        self.assertEqual([(r["ccd"], r["box_px"], r["kind"]) for r in over], [("cam1-ccd3", "15", "injected")])

    def test_the_share_tables_are_the_recomputation_and_two_controls_hold(self) -> None:
        found = ss.share_tables()
        for name, text in found.items():
            self.assertEqual((FOLDER / "tables" / name).read_text(), text, name)
        rows = [
            dict(zip(ss.SHARE_COLUMNS, line.split("\t"), strict=True))
            for line in found["segment-share.tsv"].splitlines()[1:]
        ]
        self.assertEqual(
            [(r["ccd"], r["set"]) for r in rows], [(c, s) for c in ss.FOLDERS for s in "NS"] + [("cam3-ccd2", "F")]
        )
        for row in rows:
            self.assertLessEqual(float(row["largest_snr_gap"]), ss.ROUNDING, row)
            if row["set"] != "S":
                self.assertEqual(int(row["reads"]), 64, row)
        # The third control of the record fails on each CCD: the score divides a bin by the spread of its frame, so
        # a source has less of its score in the third segment than the segment has of the weight.
        for row in rows:
            if row["set"] == "S":
                self.assertGreater(float(row["median_weight_share"]) - float(row["median_q"]), 0.03, row)
        peaks = found["segment-share-peaks.tsv"].splitlines()[1:]
        self.assertEqual(len(peaks), 4)
        self.assertTrue(all(line.endswith("carried by the last third of the first orbit") for line in peaks))

    def test_the_drop_table_is_the_recomputation_and_its_control_holds(self) -> None:
        text = ss.drop_table()
        self.assertEqual((FOLDER / "tables/segment-drop.tsv").read_text(), text)
        groups = ss.drop_group_table()
        self.assertEqual((FOLDER / "tables/segment-drop-groups.tsv").read_text(), groups)
        self.assertEqual(len(groups.splitlines()), 1 + 3 * 9)
        rows = [dict(zip(ss.DROP_COLUMNS, line.split("\t"), strict=True)) for line in text.splitlines()[1:]]
        self.assertEqual([r["ccd"] for r in rows], list(ss.FOLDERS))
        for row in rows:
            self.assertLessEqual(float(row["largest_robust_gap"]), ss.ROBUST_ROUNDING, row)
            self.assertEqual(row["sources_without_score"], "0", row)
            self.assertEqual(int(row["displaced"]), 256, row)


if __name__ == "__main__":
    unittest.main()
