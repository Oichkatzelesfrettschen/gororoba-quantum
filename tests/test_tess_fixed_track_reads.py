"""Fixed-track summary: quantiles, the band and the weight cut, the ring-median pairs, the level cost of a mean, and
the retained summaries against their tables."""

from __future__ import annotations

import io
import math
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model/background-box-size"))
import fixed_track_reads as ftr  # noqa: E402

TABLES = ROOT / "docs/evidence/tess-tglc-star-model/background-box-size/tables"
SECOND = ROOT / "docs/evidence/tess-tglc-star-model/background-box-size/tables-ccd4"
INPUTS = (
    "fixed-tracks.tsv",
    "ring-median.tsv",
    "ring-median-windows.tsv",
    "track-masks.tsv",
    "own-track.tsv",
    "thresholds-b7.tsv",
    "residual-masks.tsv",
    "trial-shells.tsv",
    "middle-median.tsv",
    "shell-null.tsv",
)
LIMIT = 6.5


def track(
    kind: str,
    rho: float,
    n: int,
    *,
    weight: float = 1.0,
    typical: float = 1.0,
    gain: float = 1.0,
    snr: float = 6.0,
    delta: float = 33.0,
) -> dict[str, str]:
    """One target with flux 2 at 15 by 15, so rho is its flux at 7 by 7 over 2; weight and typical are the 7 over
    15 ratios of its weight and of the typical weight; an injection has amplitude 4."""
    return {
        "kind": kind,
        "pass": "grid7" if kind == "injected" else "reverse" if kind == "reversed" else "forward",
        "core": "0,0",
        "column": str(n),
        "row": "5",
        "delta_au": repr(delta),
        "snr_b7": f"{snr:.4f}",
        "factor_of_0.91_e_s": "0.55" if kind == "injected" else "-",
        "name": "-",
        "injected_column": str(n if n % 2 else n + 1) if kind == "injected" else "-",
        "injected_row": "5" if kind == "injected" else "-",
        "injected_amplitude": "4" if kind == "injected" else "-",
        "flux_b15": "2",
        "flux_b7": repr(2.0 * rho),
        "weight_b15": "10",
        "weight_b7": repr(10.0 * weight),
        "typical_weight_b15": "5",
        "typical_weight_b7": repr(5.0 * typical),
        "robust_b15": "8",
        "robust_b7": repr(8.0 * gain),
    }


def case() -> list[dict[str, str]]:
    """41 injections with rho 0.8003, 0.8103 to 1.2003, so the band runs from 0.8103 to 1.1903, and a few peaks about
    it. The first injection sits at LIMIT and so is not recovered; it and the sixth carry more weight at 7 by 7; the
    fourth lies in the fourth shell. The fourth reversed peak has snr LARGE_SNR and omega WEIGHT_CUT to the bit."""
    rows = [
        track(
            "injected",
            0.8003 + 0.01 * n,
            n,
            snr=7.0 if n else LIMIT,
            weight=1.1 if n in (0, 5) else 1.0,
            delta=100.0 if n == 3 else 33.0,
        )
        for n in range(41)
    ]
    exact = {"weight_b7": repr(ftr.WEIGHT_CUT), "weight_b15": "1", "typical_weight_b7": "1", "typical_weight_b15": "1"}
    rows += [
        track("reversed", 0.50, 100, snr=7.0, weight=1.3, gain=1.2, delta=90.0),
        track("reversed", 1.00, 101, snr=6.6, weight=1.3, typical=1.3, gain=1.1),
        track("reversed", 1.00, 102, snr=6.0, gain=1.0, delta=80.0),
        {**track("reversed", 1.00, 150, snr=ftr.LARGE_SNR), **exact},
        # Six pixels from the reversed peak at 101 and seven from the one at 100.
        track("forward", 1.30, 107, snr=7.2, weight=1.2, delta=ftr.FAR_SHELL_AU),
        track("forward", 0.90, 201, snr=6.9),
        # A ratio of two negative fluxes, inside the band as a number.
        {**track("forward", 0.90, 250, snr=5.0), "flux_b15": "-2", "flux_b7": "-1.8"},
        # Inside the band rounded to three places and outside the band itself.
        track("body", 0.8102, 300, snr=9.0),
        track("new", 0.70, 400, snr=7.5, weight=1.6),
    ]
    return rows


def ring(
    name: str, column: int, box: int, hole: int, flux: float, weight: float, snr: float, amplitude: str = "1"
) -> dict[str, str]:
    """One target of the ring table, in core 3,1 on an odd column and 3,0 on an even one."""
    return {
        "kind": "injected",
        "pass": name,
        "core": f"3,{column % 2}",
        "column": str(column),
        "row": "9",
        "box_px": str(box),
        "hole_px": str(hole),
        "injected_amplitude": amplitude,
        "flux": repr(flux),
        "weight": repr(weight),
        "robust": repr(snr + 1.0),
        "null_mean": "0.5",
        "null_scale": "1.25",
        "snr": repr(snr),
    }


class Summary(unittest.TestCase):
    def test_quantile_interpolates_between_order_statistics(self) -> None:
        self.assertEqual(ftr.quantile([4.0, 1.0, 3.0, 2.0], 0.5), 2.5)
        self.assertAlmostEqual(ftr.quantile([1.0, 2.0, 3.0, 4.0], 0.025), 1.075)
        self.assertEqual(ftr.quantile([1.0, 2.0, 3.0, 4.0], 1.0), 4.0)
        self.assertEqual(ftr.quantile([7.0], 0.3), 7.0)
        for values, q in (([], 0.5), ([1.0], 1.5), ([1.0], -0.5)):
            with self.assertRaises(ValueError):
                ftr.quantile(values, q)

    def test_band_counts_and_maxima_of_a_hand_built_case(self) -> None:
        found = dict(ftr.track_summary(case(), LIMIT))
        self.assertEqual((found["band_low"], found["band_high"]), ("0.810", "1.190"))
        self.assertEqual(found["targets"], "50")
        self.assertEqual([found[f"targets_{k}"] for k in ftr.KINDS], ["41", "4", "3", "1", "1"])
        # 0.8003 and 1.2003 of the injections, 0.50 of the reversed, 1.30 and the negative fluxes of the forward, the
        # body and the new peak.
        self.assertEqual([found[f"outside_band_{k}"] for k in ftr.KINDS], ["2", "1", "2", "1", "1"])
        self.assertEqual([found[f"flux_not_positive_{k}"] for k in ftr.KINDS], ["0", "0", "1", "0", "0"])
        # The median of the forward ratios leaves the negative fluxes out: 0.90 and 1.30.
        self.assertEqual(found["rho_median_forward"], "1.100")
        self.assertEqual((found["retention_median_b15"], found["retention_median_b7"]), ("0.500", "0.500"))
        self.assertEqual(found["rho_median_reversed"], "1.000")
        self.assertEqual((found["rho_body_300_5"], found["rho_new_400_5"]), ("0.810", "0.700"))
        self.assertEqual((found["omega_body_300_5"], found["omega_new_400_5"]), ("1.000", "1.600"))
        self.assertEqual((found["omega_min_injected"], found["omega_max_injected"]), ("1.000", "1.100"))
        self.assertEqual((found["omega_median_reversed"], found["omega_median_forward"]), ("1.024", "1.000"))
        # The injections of odd column peak at their injected place, 20 of the 41.
        self.assertEqual(found["injected_peak_at_injected_place"], "20")
        # The reversed peak whose typical weight rises as its own does has omega 1, and the one at the cut to the
        # bit is not above it.
        self.assertEqual([found[f"above_weight_cut_{k}"] for k in ftr.KINDS], ["2", "1", "1", "0", "1"])
        self.assertEqual(found["weight_cut_from_injections"], "1.100")
        self.assertEqual((found["large_snr_reversed"], found["large_snr_inside_band_reversed"]), ("3", "2"))
        self.assertEqual(found["large_snr_above_weight_cut_reversed"], "1")
        self.assertEqual((found["large_snr_forward"], found["large_snr_above_weight_cut_forward"]), ("2", "1"))
        # The forward maximum keeps the new peak and leaves the body of snr 9 out.
        self.assertEqual((found["snr_max_forward"], found["snr_max_within_weight_cut_forward"]), ("7.5000", "6.9000"))
        self.assertEqual((found["snr_max_reversed"], found["snr_max_within_weight_cut_reversed"]), ("7.0000", "6.6000"))
        self.assertEqual(found["robust_gain_median_reversed"], "1.050")
        self.assertEqual(found["robust_gain_median_reversed_above_weight_cut"], "1.200")
        self.assertEqual(found["robust_gain_median_reversed_within_weight_cut"], "1.000")

    def test_reads_added_after_the_data_of_the_hand_built_case(self) -> None:
        found = dict(ftr.track_summary(case(), LIMIT))
        # The injection at LIMIT is not recovered; of the two with more weight at 7 by 7 one is.
        self.assertEqual((found["recovered_injections"], found["recovered_injections_above_weight_cut"]), ("40", "1"))
        self.assertEqual((found["recovered_band_low"], found["recovered_band_high"]), ("0.820", "1.191"))
        # 0.8003, 0.8103 and 1.2003 of the injections.
        self.assertEqual([found[f"outside_recovered_band_{k}"] for k in ftr.KINDS], ["3", "1", "2", "1", "1"])
        self.assertEqual([found[f"fourth_shell_{k}"] for k in ftr.KINDS[:3]], ["1", "2", "1"])
        self.assertEqual(
            (found["large_snr_fourth_shell_reversed"], found["large_snr_fourth_shell_forward"]), ("1", "1")
        )
        # Above the cut by shell: the fourth injection is far and within the cut, the first and sixth near and above.
        self.assertEqual(
            [found[f"above_weight_cut_fourth_shell_{k}"] for k in ftr.KINDS[:3]], ["0 of 1", "1 of 2", "1 of 1"]
        )
        self.assertEqual(
            [found[f"above_weight_cut_nearer_{k}"] for k in ftr.KINDS[:3]], ["2 of 40", "0 of 2", "0 of 2"]
        )
        # A far peak at LARGE_SNR to the bit counts as large.
        edge = [{**r, "snr_b7": repr(ftr.LARGE_SNR)} if r["column"] == "102" else r for r in case()]
        self.assertEqual(dict(ftr.track_summary(edge, LIMIT))["large_snr_fourth_shell_reversed"], "2")
        # The forward peak at 107 has the reversed peak at 102 five pixels off; the new peak and 201 have none.
        self.assertEqual(found["forward_above_weight_cut_near_reversed_peak"], "1 of 2")
        self.assertEqual(found["forward_within_weight_cut_near_reversed_peak"], "0 of 2")
        # One mark on four peaks falls on one of the two above the cut with probability one half.
        self.assertEqual(found["forward_near_reversed_peak_exact_one_sided"], "0.5000")
        self.assertEqual(found["reversed_near_forward_peak_exact_one_sided"], "1.0000")
        self.assertEqual(found["nearest_reversed_px_new_400_5"], "250.0")
        # The reversed peak at 100 lies seven pixels from it, the one at 101 six, the one at 150 forty-three.
        self.assertEqual(found["reversed_above_weight_cut_near_forward_peak"], "0 of 1")
        self.assertEqual(found["reversed_within_weight_cut_near_forward_peak"], "2 of 3")
        self.assertEqual(
            (found["weight_over_typical_b7_new_400_5"], found["weight_over_typical_b15_new_400_5"]),
            ("3.2000", "2.0000"),
        )
        self.assertEqual(
            (found["weight_over_typical_b7_min_reversed"], found["weight_over_typical_b15_min_reversed"]),
            ("1.0480", "1.0000"),
        )
        self.assertEqual(found["weight_over_typical_b7_min_injected"], "2.0000")
        self.assertEqual(
            (found["retention_median_b15_core_column_0"], found["rho_median_core_column_0"]), ("0.500", "1.000")
        )
        # All targets share one core: the bound is the smallest listed peak of each pass, 6.0 and 5.0.
        self.assertEqual(
            (found["largest_unlisted_bound_reversed"], found["largest_unlisted_bound_forward"]), ("6.0000", "5.0000")
        )
        split = [{**r, "core": "5,1"} if r["column"] in ("7", "102", "201") else r for r in case()]
        other = dict(ftr.track_summary(split, LIMIT))
        # The injection of rho 0.8703 alone in column 5; the reversed peaks of 7.0, 6.6 and 6.5 stay in core 0,0.
        self.assertEqual((other["rho_median_core_column_5"], other["rho_median_core_column_0"]), ("0.870", "1.005"))
        # Core 5,1 lists the forward peak of 6.9 alone, and core 0,0 lists one of 5.0.
        self.assertEqual(
            (other["largest_unlisted_bound_reversed"], other["largest_unlisted_bound_forward"]), ("6.5000", "6.9000")
        )

    def test_a_table_without_every_kind_or_with_a_repeated_target_is_refused(self) -> None:
        rows = case()
        with self.assertRaises(ValueError):
            ftr.track_summary([r for r in rows if r["kind"] != "body"], LIMIT)
        with self.assertRaises(ValueError):
            ftr.track_summary([*rows, rows[0]], LIMIT)
        # One place of one pass listed with another score is the same target.
        with self.assertRaises(ValueError):
            ftr.track_summary([*rows, {**rows[0], "snr_b7": "9.0000", "delta_au": "50"}], LIMIT)
        # An unknown kind would otherwise drop out of every count.
        with self.assertRaises(ValueError):
            ftr.track_summary([*rows, track("other", 1.0, 500)], LIMIT)
        with self.assertRaisesRegex(ValueError, "weight sum"):
            ftr.track_summary([{**r, "weight_b15": "0"} if r["column"] == "101" else r for r in rows], LIMIT)
        with self.assertRaisesRegex(ValueError, "positive flux"):
            ftr.track_summary([{**r, "flux_b7": "-1"} if r["kind"] == "body" else r for r in rows], LIMIT)
        with self.assertRaisesRegex(ValueError, "different cores"):
            ftr.track_summary([{**r, "core": "9,9"} if r["column"] == "201" else r for r in rows], LIMIT)

    def test_ratios_need_two_positive_fluxes_and_the_exact_test_counts_the_tail(self) -> None:
        self.assertTrue(ftr.measurable({"flux_b15": "2", "flux_b7": "1"}))
        self.assertFalse(ftr.measurable({"flux_b15": "2", "flux_b7": "-1"}))
        self.assertFalse(ftr.measurable({"flux_b15": "-2", "flux_b7": "1"}))
        self.assertFalse(ftr.measurable({"flux_b15": "0", "flux_b7": "1"}))
        self.assertTrue(ftr.outside({"flux_b15": "-2", "flux_b7": "-2"}, 0.5, 1.5))
        self.assertFalse(ftr.outside({"flux_b15": "2", "flux_b7": "2"}, 0.5, 1.5))
        # Two marks on four peaks fall both on the first two with probability 1 / 6, and at least one with 5 / 6.
        self.assertAlmostEqual(ftr.exact_excess(2, 2, 0, 2), 1.0 / 6.0, places=12)
        self.assertAlmostEqual(ftr.exact_excess(1, 2, 1, 2), 5.0 / 6.0, places=12)
        self.assertAlmostEqual(ftr.apart({"column": "0", "row": "0"}, [{"column": "6", "row": "2"}]), math.sqrt(40.0))

    def test_a_table_with_a_target_the_fixed_track_table_lacks_is_refused(self) -> None:
        tracks = [{"pass": "forward", "column": "1", "row": "2", "kind": "new"}]
        ftr.coherent(tracks, tracks, "same")
        for wrong in ({"column": "3"}, {"kind": "forward"}, {"pass": "reverse"}):
            with self.assertRaises(ValueError):
                ftr.coherent(tracks, [{**tracks[0], **wrong}], "other")
        with tempfile.TemporaryDirectory() as folder:
            for name in INPUTS:
                shutil.copyfile(TABLES / name, Path(folder) / name)
            masks = (Path(folder) / "track-masks.tsv").read_text().splitlines()
            cells = masks[1].split("\t")
            cells[masks[0].split("\t").index("column")] = "99999"
            (Path(folder) / "track-masks.tsv").write_text("\n".join([masks[0], "\t".join(cells), *masks[2:]]) + "\n")
            with self.assertRaisesRegex(ValueError, "track-masks.tsv"):
                ftr.summaries(Path(folder))

    def test_the_core_null_spread_is_a_median_over_cores(self) -> None:
        rows = [
            {**ring("grid7", column, box, 0, 1.0, 100.0, 10.0), "core": core}
            for column, core in ((1, "3,0"), (2, "3,1"), (3, "3,2"))
            for box in (15, 7)
        ]
        windows = [
            {"pass": "grid7", "core": core, "box_px": box, "hole_px": "0", "null_scale_median": value}
            for box in ("15", "7")
            for core, value in (("3,0", "1.30"), ("3,1", "1.35"), ("3,2", "1.90"))
        ]
        self.assertEqual({r["core_null_scale_median"] for r in ftr.ring_summary(rows, windows)}, {"1.3500"})

    def test_ring_rows_pair_each_target_with_the_reference_shapes(self) -> None:
        rows = [
            ring("grid7", 1, 15, 0, 1.00, 90.0, 9.0),
            ring("grid7", 2, 15, 0, 2.00, 180.0, 18.0),
            ring("grid7", 1, 7, 0, 0.80, 100.0, 10.0),
            ring("grid7", 2, 7, 0, 1.80, 200.0, 20.0),
            ring("grid7", 1, 7, 5, 1.10, 80.0, 9.0),
            ring("grid7", 2, 7, 5, 2.00, 180.0, 21.0),
        ]
        windows = [
            {"pass": "grid7", "core": core, "box_px": box, "hole_px": hole, "null_scale_median": value}
            for box, hole, values in (
                ("15", "0", ("1.4", "1.5")),
                ("7", "0", ("1.2", "1.3")),
                ("7", "5", ("1.3", "1.35")),
            )
            for core, value in zip(("3,1", "3,0"), values, strict=True)
        ]
        found = {(r["box_px"], r["hole_px"]): r for r in ftr.ring_summary(rows, windows)}
        hole = found[("7", "5")]
        self.assertEqual(
            (hole["targets"], hole["flux_over_b15_median"], hole["weight_over_b7_median"]), ("2", "1.050", "0.850")
        )
        # Fluxes of 1.10 over 0.80 and 2.00 over 1.80.
        self.assertEqual(hole["flux_over_b7_median"], "1.243")
        # snr changes of -10 and +5 percent: mean -2.5, spread 15 / sqrt(2), error 7.5.
        self.assertEqual((hole["snr_change_percent_mean"], hole["snr_change_percent_error"]), ("-2.50", "7.50"))
        self.assertEqual((hole["snr_median"], hole["snr_max"], hole["robust_median"]), ("15.000", "21.000", "16.000"))
        self.assertEqual(found[("7", "0")]["snr_change_percent_mean"], "+0.00")
        self.assertEqual(
            (hole["core_null_scale_median"], found[("7", "0")]["core_null_scale_median"]), ("1.3250", "1.2500")
        )
        self.assertEqual(found[("15", "0")]["flux_over_b15_median"], "1.000")
        with self.assertRaises(ValueError):
            ftr.ring_summary(rows[:-1], windows)
        with self.assertRaises(ValueError):
            ftr.ring_summary([*rows, rows[-1]], windows)
        # Three targets with the third missing under the hole: two pairs would still give a mean and an error.
        third = [ring("grid7", 3, 15, 0, 4.0, 360.0, 36.0), ring("grid7", 3, 7, 0, 3.6, 400.0, 40.0)]
        with self.assertRaises(ValueError):
            ftr.ring_summary([*rows, *third], windows)
        whole = ftr.ring_summary([*rows, *third, ring("grid7", 3, 7, 5, 4.0, 360.0, 40.0)], windows)
        self.assertEqual(len(whole), 3)
        # Changes of -10, +5 and 0 percent: the median and the mean differ.
        self.assertEqual(
            (whole[2]["snr_change_percent_median"], whole[2]["snr_change_percent_mean"]), ("+0.00", "-1.67")
        )
        # One place at two amplitudes is two targets.
        twice = [
            ring("grid7", 1, box, hole, 3.0, 300.0, 30.0, amplitude="2") for box, hole in ((15, 0), (7, 0), (7, 5))
        ]
        self.assertEqual({r["targets"] for r in ftr.ring_summary([*rows, *twice], windows)}, {"3"})
        other_core = [{**w, "core": "9,9"} if w["core"] == "3,0" else w for w in windows]
        for wrong in (windows[:-1], windows[:-2], [*windows, windows[0]], other_core):
            with self.assertRaises(ValueError):
                ftr.ring_summary(rows, wrong)

    def test_masks_and_own_track_rows(self) -> None:
        def mask(kind: str, column: int, weight: str, score: str) -> dict[str, str]:
            return {
                "kind": kind,
                "pass": "forward",
                "column": str(column),
                "row": "2",
                "weight_share_masked_box": weight,
                "score_share_mask_in_reach": score,
            }

        masks = [
            mask("new", 1, "0.0100", "0.1200"),
            mask("injected", 3, "0.0300", "0.0000"),
            mask("injected", 5, "0.0000", "0.2000"),
            # The largest share as a number and not as text.
            mask("reversed", 7, "0.0500", "0.6500"),
            mask("forward", 9, "5e-3", "7e-2"),
        ]
        found = dict(ftr.mask_summary(masks))
        self.assertEqual(found["masked_box_weight_share_1_2"], "0.0100")
        self.assertEqual(found["masked_box_weight_share_median_injected"], "0.0150")
        self.assertEqual(
            (found["masked_box_weight_share_largest"], found["masked_box_weight_share_largest_at"]),
            ("0.0500", "reversed 7 2"),
        )
        self.assertEqual(found["mask_in_reach_score_share_1_2"], "0.1200")
        self.assertEqual(found["mask_in_reach_score_share_median_injected"], "0.1000")
        self.assertEqual(
            (found["mask_in_reach_score_share_largest"], found["mask_in_reach_score_share_largest_at"]),
            ("0.6500", "reversed 7 2"),
        )
        for wrong in ([*masks, masks[0]], masks[1:], [masks[0], *masks[3:]]):
            with self.assertRaises(ValueError):
                ftr.mask_summary(wrong)
        own = [
            {
                "kind": "body",
                "pass": "forward",
                "column": "1",
                "row": "2",
                "box_px": box,
                "own_track_spread": spread,
                "null_scale": "1.25",
            }
            for box, spread in (("15", "1.25"), ("7", "1.5"))
        ]
        self.assertEqual(
            ftr.own_track_summary(own),
            [("own_track_over_null_b15_body_1_2", "1.000"), ("own_track_over_null_b7_body_1_2", "1.200")],
        )
        for wrong in ([], own[:1], [*own, own[0]], [*own, {**own[0], "box_px": "9"}]):
            with self.assertRaises(ValueError):
                ftr.own_track_summary(wrong)

    def test_shells_medians_and_residual_masks(self) -> None:
        edge = str(ftr.FAR_SHELL_AU)
        shells = [{"distance_au": d, "trial_tracks": n} for d, n in (("30.0", "40"), (edge, "7"), ("103.6", "3"))]
        self.assertEqual(ftr.shell_summary(shells), [("trial_tracks", "50"), ("trial_tracks_fourth_shell", "10")])
        for wrong_shells in ([], [*shells, shells[0]], [*shells, {"distance_au": "50", "trial_tracks": "0"}]):
            with self.assertRaises(ValueError):
                ftr.shell_summary(wrong_shells)

        def median(kind: str, column: int, box: str, name: str, snr: str) -> dict[str, str]:
            return {
                "kind": kind,
                "pass": "p",
                "column": str(column),
                "row": "2",
                "box_px": box,
                "median": name,
                "snr": snr,
            }

        rows = [
            median("reversed", 1, "7", "engine", "7.10"),
            median("reversed", 1, "7", "middle", "7.05"),
            median("reversed", 1, "5", "engine", "8.00"),
            median("reversed", 1, "5", "middle", "8.01"),
            median("new", 3, "7", "engine", "7.50"),
            median("new", 3, "7", "middle", "7.30"),
        ]
        self.assertEqual(
            ftr.median_summary(rows),
            [
                ("middle_median_snr_change_b7_reversed_1_2", "-0.050"),
                ("middle_median_snr_change_b5_reversed_1_2", "+0.010"),
                ("middle_median_snr_change_largest", "-0.200"),
                ("middle_median_snr_change_largest_at", "new 3 2 b7"),
            ],
        )
        for wrong_rows in ([], rows[:-1], [*rows, rows[0]], [*rows, median("new", 5, "7", "other", "1")]):
            with self.assertRaises(ValueError):
                ftr.median_summary(wrong_rows)

        def residual(core: str, raw: int, left: int, first: str, second: str) -> dict[str, str]:
            return {
                "pass": "forward",
                "core": core,
                "raw_masked_in_live_bins": str(raw),
                "residual_masked_in_live_bins": str(left),
                "score_share_mask_in_reach_raw": first,
                "score_share_mask_in_reach_residual": second,
            }

        cores = [residual("0,1", 100, 140, "0.6000", "0.6100"), residual("7,3", 50, 950, "0.1000", "0.0700")]
        self.assertEqual(
            ftr.residual_summary(cores),
            [("residual_mask_added_pixels_largest", "900"), ("residual_mask_score_share_change_largest", "0.0300")],
        )
        for wrong_cores in ([], [*cores, cores[0]], [residual("0,1", 100, 99, "0", "0")]):
            with self.assertRaises(ValueError):
                ftr.residual_summary(wrong_cores)

    def test_the_null_spread_by_shell_over_that_of_the_search(self) -> None:
        def null(core: str, box: str, tracks: str, spread: str) -> dict[str, str]:
            return {"pass": "reverse", "core": core, "box_px": box, "tracks": tracks, "null_scale_median": spread}

        values = {
            ("0,1", "7"): ("2.0", "1.9", "2.0", "2.2", "2.5"),
            ("7,3", "7"): ("1.0", "0.9", "1.1", "1.05", "1.3"),
            ("0,1", "15"): ("4.0", "4.0", "4.4", "4.8", "5.0"),
        }
        names = ("engine", "shell1", "shell2", "shell3", "shell4")
        rows = [
            null(core, box, n, v) for (core, box), found in values.items() for n, v in zip(names, found, strict=True)
        ]
        self.assertEqual(
            ftr.shell_null_summary(rows),
            [
                ("shell_null_cores_b7", "2"),
                ("shell_null_over_engine_b7_shell1", "0.900 to 0.950"),
                ("shell_null_over_engine_b7_shell2", "1.000 to 1.100"),
                ("shell_null_over_engine_b7_shell3", "1.050 to 1.100"),
                ("shell_null_over_engine_b7_shell4", "1.250 to 1.300"),
                # Core 7,3 falls from shell 2 to shell 3.
                ("shell_null_rising_cores_b7", "1"),
                ("shell_null_cores_b15", "1"),
                ("shell_null_over_engine_b15_shell1", "1.000 to 1.000"),
                ("shell_null_over_engine_b15_shell2", "1.100 to 1.100"),
                ("shell_null_over_engine_b15_shell3", "1.200 to 1.200"),
                ("shell_null_over_engine_b15_shell4", "1.250 to 1.250"),
                ("shell_null_rising_cores_b15", "1"),
            ],
        )
        for wrong in ([], rows[:-1], [*rows, rows[0]], [*rows, null("0,1", "7", "shell5", "1")]):
            with self.assertRaises(ValueError):
                ftr.shell_null_summary(wrong)


class Level(unittest.TestCase):
    def test_a_one_pixel_kernel_has_the_closed_form(self) -> None:
        # A kernel of one pixel: the mean of n pixels that holds it takes 1 / n of the signal and of the noise power;
        # a ring of m pixels leaves the signal and adds 1 / m to the noise power.
        signal, noise = ftr.level_cost(0.05, 7, 0)
        self.assertAlmostEqual(signal, 1.0 - 1.0 / 49.0, places=12)
        self.assertAlmostEqual(noise, math.sqrt(1.0 - 1.0 / 49.0), places=12)
        signal, noise = ftr.level_cost(0.05, 7, 3)
        self.assertAlmostEqual(signal, 1.0, places=12)
        self.assertAlmostEqual(noise, math.sqrt(1.0 + 1.0 / 40.0), places=12)
        signal, noise = ftr.level_cost(0.05, 9, 5)
        self.assertAlmostEqual(noise, math.sqrt(1.0 + 1.0 / 56.0), places=12)

    def test_a_hole_moves_the_cost_from_signal_to_noise(self) -> None:
        self.assertAlmostEqual(ftr.effective_pixels(0.69), 5.77, places=2)
        whole, small, large = (ftr.level_cost(0.69, 7, hole) for hole in (0, 3, 5))
        self.assertLess(whole[0], small[0])
        self.assertLess(small[0], large[0])
        self.assertLess(whole[1], 1.0)
        self.assertGreater(large[1], small[1])
        for signal, noise in (small, large):
            self.assertAlmostEqual(signal / noise, whole[0] / whole[1], delta=0.003)
        lines = ftr.level_table().splitlines()
        self.assertEqual(len(lines), 1 + len(ftr.LEVEL_WIDTHS) * len(ftr.LEVEL_SHAPES))
        self.assertEqual(lines[0].split("\t"), ["effective_pixels", "box_px", "hole_px", "signal", "noise", "snr"])
        self.assertEqual(
            [line.split("\t") for line in lines[1:]],
            [
                ["5.77", "15", "0", "0.974", "0.986", "0.988"],
                ["5.77", "9", "0", "0.929", "0.958", "0.969"],
                ["5.77", "7", "0", "0.882", "0.927", "0.951"],
                ["5.77", "7", "3", "0.970", "1.019", "0.952"],
                ["5.77", "7", "5", "0.997", "1.048", "0.951"],
                ["5.77", "9", "5", "0.999", "1.033", "0.967"],
                ["7.37", "15", "0", "0.967", "0.982", "0.985"],
                ["7.37", "9", "0", "0.909", "0.945", "0.962"],
                ["7.37", "7", "0", "0.850", "0.904", "0.940"],
                ["7.37", "7", "3", "0.948", "1.007", "0.942"],
                ["7.37", "7", "5", "0.990", "1.049", "0.944"],
                ["7.37", "9", "5", "0.996", "1.036", "0.961"],
            ],
        )
        for box, hole in ((8, 0), (7, 2), (7, 7), (7, 9)):
            with self.assertRaises(ValueError):
                ftr.level_cost(0.69, box, hole)

    def test_the_equal_cost_holds_for_the_narrow_kernel_and_fails_for_a_wide_one(self) -> None:
        # I - A is not a projection, so the quotient is not one number: with a kernel of 28 effective pixels the
        # hole of 5 keeps more than the whole box does.
        self.assertAlmostEqual(ftr.effective_pixels(1.5), 28.27, places=2)
        whole, large = (ftr.level_cost(1.5, 7, hole) for hole in (0, 5))
        self.assertAlmostEqual(whole[0] / whole[1], 0.8434, places=4)
        self.assertAlmostEqual(large[0] / large[1], 0.8622, places=4)


class Retained(unittest.TestCase):
    @pytest.mark.audit
    def test_retained_summaries_are_the_recomputation(self) -> None:
        for name, text in ftr.summaries(TABLES).items():
            self.assertEqual((TABLES / name).read_text(), text, name)

    def test_the_weight_cut_is_the_rounded_point_of_the_retained_injections(self) -> None:
        found = dict(line.split("\t") for line in (TABLES / "fixed-track-summary.tsv").read_text().splitlines())
        self.assertEqual(found["weight_cut_from_injections"], f"{ftr.WEIGHT_CUT:.3f}")

    def test_a_changed_input_or_summary_fails_the_check(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            copy = Path(folder)
            for name in (*INPUTS, "fixed-track-summary.tsv", "ring-median-summary.tsv"):
                shutil.copyfile(TABLES / name, copy / name)
            with (
                mock.patch.object(sys, "argv", ["fixed_track_reads.py", "score", folder, "--check"]),
                mock.patch("builtins.print"),
            ):
                ftr.main()
            for name, title in (
                ("fixed-tracks.tsv", "flux_b7"),
                ("fixed-tracks.tsv", "weight_b15"),
                ("ring-median.tsv", "snr"),
                ("ring-median-windows.tsv", "null_scale_median"),
                ("track-masks.tsv", "weight_share_masked_box"),
                ("track-masks.tsv", "score_share_mask_in_reach"),
                ("own-track.tsv", "own_track_spread"),
                ("own-track.tsv", "null_scale"),
                ("thresholds-b7.tsv", "R_s"),
                ("residual-masks.tsv", "score_share_mask_in_reach_residual"),
                ("trial-shells.tsv", "trial_tracks"),
                ("middle-median.tsv", "snr"),
                ("shell-null.tsv", "null_scale_median"),
            ):
                kept = (copy / name).read_text()
                lines = kept.splitlines()
                # The last row of the threshold table holds the limit over all shells.
                at = len(lines) - 1 if name == "thresholds-b7.tsv" else 1
                column = lines[0].split("\t").index(title)
                cells = lines[at].split("\t")
                changed_cell = 1.1 * float(cells[column]) + 1.0
                cells[column] = str(round(changed_cell)) if title == "trial_tracks" else repr(changed_cell)
                lines[at] = "\t".join(cells)
                (copy / name).write_text("\n".join(lines) + "\n")
                with (
                    mock.patch.object(sys, "argv", ["fixed_track_reads.py", "score", folder, "--check"]),
                    mock.patch("builtins.print"),
                    self.assertRaises(SystemExit, msg=f"{name} {title}"),
                ):
                    ftr.main()
                (copy / name).write_text(kept)
            changed = (copy / "ring-median-summary.tsv").read_text().replace("-3.32", "-3.31")
            self.assertNotEqual(changed, (copy / "ring-median-summary.tsv").read_text())
            (copy / "ring-median-summary.tsv").write_text(changed)
            with (
                mock.patch.object(sys, "argv", ["fixed_track_reads.py", "score", folder, "--check"]),
                mock.patch("builtins.print"),
                self.assertRaises(SystemExit),
            ):
                ftr.main()
            # A check compares and leaves the summary it read in place.
            self.assertEqual((copy / "ring-median-summary.tsv").read_text(), changed)

    @pytest.mark.audit
    def test_score_writes_the_retained_summaries_and_check_accepts_them(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            for name in INPUTS:
                shutil.copyfile(TABLES / name, Path(folder) / name)
            for extra in ([], ["--check"]):
                with (
                    mock.patch.object(sys, "argv", ["fixed_track_reads.py", "score", folder, *extra]),
                    mock.patch("builtins.print") as printed,
                ):
                    ftr.main()
                # Both forms print the two summaries.
                self.assertEqual(
                    [c.args[0] for c in printed.call_args_list],
                    [(TABLES / name).read_text() for name in ("fixed-track-summary.tsv", "ring-median-summary.tsv")],
                )
            self.assertEqual(
                (Path(folder) / "ring-median-summary.tsv").read_text(), (TABLES / "ring-median-summary.tsv").read_text()
            )

    def test_level_prints_its_table_and_an_unknown_command_prints_the_usage(self) -> None:
        with mock.patch.object(sys, "argv", ["fixed_track_reads.py", "level"]), mock.patch("builtins.print") as printed:
            ftr.main()
        printed.assert_called_once_with(ftr.level_table(), end="")
        for argv in (
            ["fixed_track_reads.py"],
            ["fixed_track_reads.py", "level", "extra"],
            ["fixed_track_reads.py", "score"],
        ):
            with mock.patch.object(sys, "argv", argv), self.assertRaises(SystemExit) as raised:
                ftr.main()
            self.assertEqual(raised.exception.code, ftr.__doc__)


def second_ccd() -> list[dict[str, str]]:
    """A table on which every line of record 12 holds. 100 injections of snr 8, three above the cut. Ten reversed
    peaks, one a core: five in the fourth shell with the largest of the pass, three above the cut, three outside the
    band, and one of the five nearer ones above the cut. Two forward peaks in shell 1, the larger above the cut, and
    a known body."""
    rows = [track("injected", 1.0, n, snr=8.0, weight=1.1 if n < 3 else 1.0) for n in range(100)]
    back = [
        track("reversed", 1.0, 200, snr=7.0, delta=90.0),
        track("reversed", 0.5, 201, snr=6.0, delta=90.0, weight=1.2),
        track("reversed", 0.5, 202, snr=6.0, delta=90.0, weight=1.2),
        track("reversed", 0.5, 203, snr=6.0, delta=90.0),
        track("reversed", 1.0, 204, snr=6.0, delta=90.0),
        track("reversed", 1.0, 205, snr=6.6, weight=1.2),
        track("reversed", 1.0, 206, snr=6.6),
        track("reversed", 1.0, 207, snr=6.6, delta=40.0),
        track("reversed", 1.0, 208, snr=6.6, delta=60.0),
        track("reversed", 1.0, 209, snr=5.6, delta=60.0),
    ]
    rows += [{**r, "core": f"{n},1"} for n, r in enumerate(back)]
    rows += [track("forward", 1.0, 300, snr=7.4, weight=1.3), track("forward", 1.0, 301, snr=6.8)]
    return [*rows, {**track("body", 1.0, 302, snr=9.0), "name": "1 (first)"}]


def changed(rows: list[dict[str, str]], columns: range | tuple[int, ...], **cells: str) -> list[dict[str, str]]:
    """The rows with the given cells replaced at the targets of the given columns."""
    names = {str(c) for c in columns}
    if not names <= {r["column"] for r in rows}:
        raise ValueError("a column without a target")
    return [{**r, **cells} if r["column"] in names else r for r in rows]


class NearestInjection(unittest.TestCase):
    """RESULT.md, the correction: the injection at (173, 473) read at its nearest peak."""

    def test_the_nearest_peak_moves_ten_summary_rows_and_no_line(self) -> None:
        tracks = ftr.read(TABLES / "fixed-tracks.tsv")
        (nearest,) = ftr.read(TABLES / "fixed-track-nearest-injection.tsv")
        at = [n for n, r in enumerate(tracks) if (r["pass"], r["column"], r["row"]) == ("grid7", "177", "473")]
        self.assertEqual(len(at), 1)
        self.assertEqual((tracks[at[0]]["injected_column"], tracks[at[0]]["injected_row"]), ("173", "473"))
        self.assertEqual((nearest["injected_column"], nearest["injected_row"], nearest["row"]), ("173", "473", "472"))
        self.assertEqual(nearest["injected_amplitude"], tracks[at[0]]["injected_amplitude"])
        replaced = [nearest if n == at[0] else r for n, r in enumerate(tracks)]
        limit = ftr.threshold(ftr.read(TABLES / "thresholds-b7.tsv"))
        before, after = dict(ftr.track_summary(tracks, limit)), dict(ftr.track_summary(replaced, limit))
        self.assertEqual(
            {name: (before[name], after[name]) for name in before if before[name] != after[name]},
            {
                "rho_median_injected": ("0.888", "0.887"),
                "retention_median_b7": ("0.732", "0.730"),
                "omega_max_injected": ("1.211", "1.191"),
                "robust_gain_median_injected": ("0.981", "0.979"),
                "outside_recovered_band_injected": ("26", "27"),
                "fourth_shell_injected": ("45", "44"),
                "above_weight_cut_fourth_shell_injected": ("1 of 45", "0 of 44"),
                "above_weight_cut_nearer_injected": ("6 of 209", "7 of 210"),
                "retention_median_b15_core_column_0": ("1.011", "0.979"),
                "rho_median_core_column_0": ("0.826", "0.814"),
            },
        )
        self.assertEqual(ftr.record_12(tracks), ftr.record_12(replaced))
        self.assertAlmostEqual(ftr.rho(nearest), 0.728, places=3)
        self.assertAlmostEqual(ftr.omega(nearest), 1.084, places=3)


class RecordTwelve(unittest.TestCase):
    @staticmethod
    def lines(rows: list[dict[str, str]]) -> dict[str, tuple[str, str]]:
        return {name: (value, verdict) for name, value, verdict in ftr.record_12(rows)}

    def test_every_line_holds_on_a_hand_built_table(self) -> None:
        found = self.lines(second_ccd())
        expected = {
            "targets": ("113", "reported"),
            "bodies_above_cut": ("0 of 1", "held"),
            "injections_above_cut": ("3 of 100", "3.0 percent: held"),
            "reversed_above_cut": ("3 of 10", "30.0 percent: held"),
            "R_before_cut": ("7.0000", "reported"),
            "F_before_cut": ("7.4000", "reported"),
            "R_after_cut": ("7.0000", "reported"),
            "F_after_cut": ("6.8000", "reported"),
            "F_within_margin_of_R_after_cut": ("-", "held"),
            "effectiveness_F_at_most_R_after_cut": ("-", "held"),
            "recovered_injections_before_cut": ("100", "reported"),
            "depth_after_cut": ("97 of 100", "97.0 percent: held"),
            "bodies_outside_band": ("0 of 1", "held"),
            "reversed_outside_band": ("3 of 10", "30.0 percent: held"),
            "recovered_injections_outside_band": ("0 of 100", "0.0 percent: held"),
            "reversed_in_fourth_shell": ("5 of 10", "50.0 percent: held"),
            "R_1_after_cut": ("6.6000", "reported"),
            "F_1_after_cut": ("6.8000", "reported"),
            "R_1_before_cut": ("6.6000", "reported"),
            "F_1_before_cut": ("7.4000", "reported"),
            "R_4_before_cut": ("7.0000", "reported"),
            "F_2_before_cut": ("under 5.5", "reported"),
            "F_4_after_cut": ("under 5.5", "reported"),
            "shells_with_F_within_margin_of_R_after_cut": ("4 of 4, 0 beyond", "held"),
            "reversed_of_shells_1_to_3_above_cut": ("1 of 5", "20.0 percent: held"),
            "all_reversed_above_cut": ("3 of 10", "reported"),
            "all_forward_outside_band": ("0 of 2", "reported"),
        }
        self.assertEqual({name: found[name] for name in expected}, expected)

    def test_each_line_that_counts_against_can_be_met(self) -> None:
        base = second_ccd()
        heavy, light, low = {"weight_b7": "12"}, {"weight_b7": "10"}, {"flux_b7": "1"}
        shell_two = track("forward", 1.0, 310, snr=7.0, delta=40.0)
        shell_three = track("forward", 1.0, 311, snr=7.0, delta=60.0)
        spread = [{**track("reversed", 1.0, 400 + n, snr=5.6), "core": f"{n},2"} for n in range(15)]
        cases = (
            (changed(base, (302,), **heavy), "bodies_above_cut", ("1 of 1", "counts against")),
            (changed(base, range(11), **heavy), "injections_above_cut", ("11 of 100", "11.0 percent: counts against")),
            (changed(base, range(8), **heavy), "injections_above_cut", ("8 of 100", "8.0 percent: failed")),
            (changed(base, range(7), **heavy), "injections_above_cut", ("7 of 100", "7.0 percent: failed")),
            (changed(base, range(10), **heavy), "injections_above_cut", ("10 of 100", "10.0 percent: failed")),
            (changed(base, (200,), **heavy), "R_after_cut", ("6.6000", "reported")),
            (changed(base, range(200, 210), **heavy), "recovered_injections", ("-", "not evaluable")),
            (changed(base, (302,), snr_b7="4.9000", **low), "bodies_outside_band", ("0 of 0", "not evaluable")),
            ([*base, *spread], "reversed_of_shells_1_to_3_above_cut", ("1 of 20", "5.0 percent: failed")),
            (changed(base, range(6), **heavy), "injections_above_cut", ("6 of 100", "6.0 percent: held")),
            (changed(base, (201, 202, 205), **light), "reversed_above_cut", ("0 of 10", "0.0 percent: counts against")),
            (changed(base, (201, 202), **light), "reversed_above_cut", ("1 of 10", "10.0 percent: failed")),
            (changed(base, (301,), snr_b7="7.4000"), "effectiveness_F_at_most_R_after_cut", ("-", "counts against")),
            (changed(base, (301,), snr_b7="7.4000"), "F_within_margin_of_R_after_cut", ("-", "failed")),
            (changed(base, (301,), snr_b7="7.2000"), "effectiveness_F_at_most_R_after_cut", ("-", "failed")),
            (changed(base, (301,), snr_b7="7.2000"), "F_within_margin_of_R_after_cut", ("-", "held")),
            (changed(base, (300,), snr_b7="7.0000"), "effectiveness_F_at_most_R_after_cut", ("-", "not evaluable")),
            (changed(base, range(6), **heavy), "depth_after_cut", ("94 of 100", "94.0 percent: counts against")),
            (changed(base, range(4), **heavy), "depth_after_cut", ("96 of 100", "96.0 percent: failed")),
            (changed(base, (302,), **low), "bodies_outside_band", ("1 of 1", "counts against")),
            (changed(base, (302,), flux_b15="-2", flux_b7="-2"), "bodies_outside_band", ("1 of 1", "counts against")),
            (changed(base, (302,), snr_b7="4.9000", **heavy), "bodies_above_cut", ("0 of 0", "not evaluable")),
            (changed(base, (302,), snr_b7="5.0000", **heavy), "bodies_above_cut", ("1 of 1", "counts against")),
            (
                changed(base, (201, 202), flux_b7="2"),
                "reversed_outside_band",
                ("1 of 10", "10.0 percent: counts against"),
            ),
            (
                changed(base, range(13), **low),
                "recovered_injections_outside_band",
                ("13 of 100", "13.0 percent: failed"),
            ),
            (changed(base, range(12), **low), "recovered_injections_outside_band", ("12 of 100", "12.0 percent: held")),
            (
                changed(base, range(201, 205), delta_au="60.0"),
                "reversed_in_fourth_shell",
                ("1 of 10", "10.0 percent: counts against"),
            ),
            (
                changed(base, (203, 204), delta_au="60.0"),
                "reversed_in_fourth_shell",
                ("3 of 10", "30.0 percent: failed"),
            ),
            (
                [*base, shell_two, shell_three],
                "shells_with_F_within_margin_of_R_after_cut",
                ("2 of 4, 2 beyond", "counts against"),
            ),
            ([*base, shell_two], "shells_with_F_within_margin_of_R_after_cut", ("3 of 4, 1 beyond", "held")),
            (
                changed(base, (205,), **light),
                "reversed_of_shells_1_to_3_above_cut",
                ("0 of 5", "0.0 percent: counts against"),
            ),
        )
        for rows, line, expected in cases:
            with self.subTest(line=line, expected=expected):
                self.assertEqual(self.lines(rows)[line], expected)

    def test_a_value_under_the_floor_is_reported_as_such(self) -> None:
        # Shells 2 and 3 without a reversed peak of 5.5, and a forward peak there that a margin of 0.3 cannot place.
        rows = changed(second_ccd(), (207, 208, 209), snr_b7="5.0000")
        rows += [track("forward", 1.0, 310, snr=5.6, delta=40.0), track("forward", 1.0, 311, snr=5.7, delta=60.0)]
        found = self.lines(rows)
        self.assertEqual(found["R_2_after_cut"], ("under 5.5", "reported"))
        self.assertEqual(found["shells_with_F_within_margin_of_R_after_cut"], ("2 of 4, 0 beyond", "not evaluable"))
        # A forward peak of 5.8 or more lies beyond a reversed maximum under 5.5 whatever that maximum is.
        beyond = self.lines(changed(rows, (310, 311), snr_b7="5.8000"))
        self.assertEqual(beyond["shells_with_F_within_margin_of_R_after_cut"], ("2 of 4, 2 beyond", "counts against"))
        # No reversed peak of 5.5 or more: the injections cannot be counted against R.
        low = self.lines(changed(second_ccd(), range(200, 210), snr_b7="5.4999"))
        self.assertEqual(low["R_before_cut"], ("under 5.5", "reported"))
        self.assertEqual(low["recovered_injections"], ("-", "not evaluable"))
        self.assertEqual(low["recovered_injections_outside_band"], ("-", "not evaluable"))
        self.assertEqual(low["effectiveness_F_at_most_R_after_cut"], ("-", "not evaluable"))
        self.assertEqual(low["F_within_margin_of_R_after_cut"], ("-", "failed"))
        self.assertNotIn("depth_after_cut", low)

    def test_comparison_under_the_floor_and_the_shells(self) -> None:
        self.assertIs(ftr.at_most(6.0, 5.7, 0.3), True)
        self.assertIs(ftr.at_most(6.1, 5.7, 0.3), False)
        self.assertIs(ftr.at_most(None, 5.7, 0.3), True)
        self.assertIs(ftr.at_most(5.8, None, 0.3), False)
        self.assertIsNone(ftr.at_most(5.79, None, 0.3))
        self.assertIsNone(ftr.at_most(None, None, 0.3))
        self.assertEqual(ftr.largest([{"snr_b7": "5.5"}, {"snr_b7": "5.2"}]), 5.5)
        self.assertIsNone(ftr.largest([{"snr_b7": "5.4999"}]))
        self.assertIsNone(ftr.largest([]))
        grid = [30.0 * 1.1**k for k in range(14)]
        self.assertEqual([ftr.shell({"delta_au": repr(d)}) for d in grid], [1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4])
        for edge, pair in zip(ftr.SHELL_EDGES_AU, ((1, 2), (5, 6), (9, 10)), strict=True):
            self.assertLess(grid[pair[0]], edge)
            self.assertLess(edge, grid[pair[1]])

    def test_the_three_largest_peaks_of_each_core_are_counted(self) -> None:
        rows = [{"core": core, "snr_b7": str(snr)} for core, snr in (("a", 1), ("a", 4), ("a", 3), ("a", 2), ("b", 9))]
        self.assertEqual(sorted(r["snr_b7"] for r in ftr.three_largest(rows)), ["2", "3", "4", "9"])
        # A fourth reversed peak of a core, above the cut, changes the count over all targets and not the line.
        fill = [{**track("reversed", 1.0, 250 + n, snr=6.9), "core": "0,1"} for n in range(2)]
        fourth = {**track("reversed", 1.0, 252, snr=5.6, weight=1.2), "core": "0,1"}
        found = self.lines([*second_ccd(), *fill, fourth])
        self.assertEqual(found["reversed_above_cut"][0], "3 of 12")
        self.assertEqual(found["all_reversed_above_cut"][0], "4 of 13")
        self.assertEqual(found["reversed_of_shells_1_to_3_above_cut"][0], "1 of 7")

    def test_a_peak_at_a_census_place_without_an_admit_peak_carries_no_line(self) -> None:
        heavy = {"weight_b7": "12", "flux_b7": "0.2"}
        census = {**track("forward", 1.0, 320, snr=9.9), "kind": "census", "name": "2 (faint)", **heavy}
        plain, found = self.lines(second_ccd()), self.lines([*second_ccd(), census])
        moved = {name for name in found if found[name] != plain.get(name)}
        self.assertEqual(moved, {"targets", "targets_census"})
        self.assertEqual((found["targets_census"], plain["targets_census"]), (("1", "reported"), ("0", "reported")))
        self.assertEqual(ftr.setting_peaks([*second_ccd(), census]), ftr.setting_peaks(second_ccd()))
        with self.assertRaisesRegex(ValueError, "no unknown kind"):
            ftr.record_12([*second_ccd(), {**census, "kind": "other"}])

    def test_two_size_statistics_count_against_their_own_reversed_maximum(self) -> None:
        def both(kind: str, n: int, wide: float, narrow: float) -> dict[str, str]:
            return {**track(kind, 1.0, n), "robust_b15": repr(wide), "robust_b7": repr(narrow)}

        rows = [
            # The reversed maximum is 9 at 7 by 7 and at 15 by 15, on two different peaks, and 6 under both.
            both("reversed", 1, 4.0, 9.0),
            both("reversed", 2, 9.0, 4.0),
            both("reversed", 3, 6.0, 6.0),
            both("injected", 4, 7.0, 7.0),
            both("injected", 6, 9.5, 5.0),
            both("injected", 8, -5.0, 9.5),
            both("forward", 10, 6.5, 8.0),
            {**both("forward", 11, 9.0, 9.0), "kind": "new"},
            {**both("forward", 12, 9.9, 9.9), "kind": "census", "name": "2 (faint)"},
            {**both("body", 13, 6.0, 6.5), "name": "1 (first)"},
        ]
        self.assertEqual(
            ftr.two_size(rows),
            [
                ("statistic", "reversed_max", "injected_above", "forward_above", "bodies_above"),
                ("robust_b7", "9.000", "1 of 3", "0 of 2", "0 of 1"),
                ("robust_b15_on_the_b7_track", "9.000", "1 of 3", "0 of 2", "0 of 1"),
                ("smaller_of_both", "6.000", "1 of 3", "2 of 2", "0 of 1"),
                ("geometric_mean", "6.000", "2 of 3", "2 of 2", "1 of 1"),
            ],
        )
        # The retained table of CCD 3, the reason of record 18.
        self.assertEqual(
            ftr.two_size(ftr.read(TABLES / "fixed-tracks.tsv"))[1:],
            [
                ("robust_b7", "9.733", "154 of 254", "3 of 189", "2 of 4"),
                ("robust_b15_on_the_b7_track", "9.720", "163 of 254", "3 of 189", "2 of 4"),
                ("smaller_of_both", "9.143", "176 of 254", "4 of 189", "2 of 4"),
                ("geometric_mean", "9.289", "180 of 254", "5 of 189", "2 of 4"),
            ],
        )
        with (
            mock.patch.object(sys, "argv", ["x", "twosize", "t.tsv"]),
            mock.patch.object(ftr, "read", return_value=rows),
        ):
            out = io.StringIO()
            with redirect_stdout(out):
                ftr.main()
        self.assertEqual(out.getvalue().splitlines()[3], "smaller_of_both\t6.000\t1 of 3\t2 of 2\t0 of 1")

    def test_a_body_is_read_at_its_largest_peak(self) -> None:
        heavy = {"weight_b7": "12"}
        second = {**track("body", 1.0, 303, snr=5.2), "name": "1 (first)", **heavy}
        other = {**track("body", 0.5, 304, snr=5.1), "name": "2 (second)"}
        found = self.lines([*second_ccd(), second, other])
        # The further peak of the first body lies above the cut and carries no line; the second body is its own.
        self.assertEqual(found["targets_body"], ("3", "reported"))
        self.assertEqual(found["bodies_above_cut"], ("0 of 2", "held"))
        self.assertEqual(found["bodies_outside_band"], ("1 of 2", "counts against"))
        larger = {**second, "snr_b7": "9.5000"}
        self.assertEqual(self.lines([*second_ccd(), larger])["bodies_above_cut"], ("1 of 1", "counts against"))
        level = {**second, "snr_b7": "9.0000"}
        self.assertEqual(self.lines([*second_ccd(), level])["bodies_above_cut"], ("0 of 1", "held"))
        with self.assertRaisesRegex(ValueError, "without the body's name"):
            ftr.record_12([*second_ccd(), track("body", 1.0, 305)])

    def test_a_peak_at_the_cut_to_the_bit_lies_within_it(self) -> None:
        exact = {
            "weight_b7": repr(ftr.WEIGHT_CUT),
            "weight_b15": "1",
            "typical_weight_b7": "1",
            "typical_weight_b15": "1",
        }
        found = self.lines([*second_ccd(), {**track("reversed", 1.0, 260, snr=7.2), "core": "9,9", **exact}])
        self.assertEqual(found["R_after_cut"], ("7.2000", "reported"))
        self.assertEqual(found["reversed_above_cut"][0], "3 of 11")

    def test_the_injections_are_counted_against_the_reversed_maximum_before_the_cut(self) -> None:
        # The largest reversed peak lies above the cut, and ten injections lie between the two maxima.
        rows = changed(changed(second_ccd(), (200,), weight_b7="12"), range(90, 100), snr_b7="6.8000")
        found = self.lines(rows)
        self.assertEqual((found["R_before_cut"][0], found["R_after_cut"][0]), ("7.0000", "6.6000"))
        self.assertEqual(found["recovered_injections_before_cut"], ("90", "reported"))
        # After the cut the ten count as well, less the three above it: 97 of 90.
        self.assertEqual(found["depth_after_cut"], ("97 of 90", "107.8 percent: held"))

    def test_a_table_without_both_passes_or_with_a_place_twice_is_refused(self) -> None:
        rows = second_ccd()
        for wrong in (
            [r for r in rows if r["kind"] != "reversed"],
            [*rows, track("other", 1.0, 500)],
            [*rows, rows[0]],
            changed(rows, (5,), weight_b15="0"),
        ):
            with self.assertRaises(ValueError):
                ftr.record_12(wrong)

    def test_the_retained_table_of_the_first_ccd_returns_its_known_counts(self) -> None:
        found = self.lines(ftr.read(TABLES / "fixed-tracks.tsv"))
        expected = {
            "bodies_above_cut": ("0 of 4", "held"),
            "injections_above_cut": ("7 of 254", "2.8 percent: held"),
            "reversed_above_cut": ("63 of 192", "32.8 percent: held"),
            "R_before_cut": ("7.0925", "reported"),
            "R_after_cut": ("7.0925", "reported"),
            "F_before_cut": ("7.5883", "reported"),
            "F_after_cut": ("7.0481", "reported"),
            "depth_after_cut": ("185 of 188", "98.4 percent: held"),
            "reversed_outside_band": ("57 of 192", "29.7 percent: held"),
            "reversed_in_fourth_shell": ("123 of 192", "64.1 percent: held"),
            "reversed_of_shells_1_to_3_above_cut": ("16 of 69", "23.2 percent: held"),
            "R_2_after_cut": ("6.4983", "reported"),
            "F_1_after_cut": ("6.0416", "reported"),
        }
        self.assertEqual({name: found[name] for name in expected}, expected)

    def test_the_peaks_that_set_a_forward_maximum(self) -> None:
        def places(rows: list[dict[str, str]]) -> list[str]:
            return [r["column"] for r in ftr.setting_peaks(rows)]

        base = second_ccd()
        # 300 sets F before the cut and lies above it; 301 sets F after it. Both lie in shell 1; the body sets none.
        self.assertEqual(places(base), ["300", "301"])
        third = track("forward", 1.0, 310, snr=5.6, delta=60.0)
        low = track("forward", 1.0, 311, snr=5.4, delta=80.0)
        self.assertEqual(places([*base, third, low]), ["300", "301", "310"])
        level = track("forward", 1.0, 312, snr=6.8)
        self.assertEqual(places([*base, level]), ["300", "301", "312"])
        heavy = {**track("forward", 1.0, 313, snr=6.9, delta=60.0), "weight_b7": "12"}
        self.assertEqual(places([*base, third, heavy]), ["300", "301", "313", "310"])
        at_floor = track("forward", 1.0, 314, snr=5.5, delta=80.0)
        self.assertEqual(places([*base, at_floor]), ["300", "301", "314"])
        as_new = {**track("forward", 1.0, 315, snr=8.0), "kind": "new"}
        self.assertEqual(places([*base, as_new]), ["315"])
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "tracks.tsv"
            rows = [*base, third]
            path.write_text("".join("\t".join(r) + "\n" for r in [list(rows[0]), *(list(r.values()) for r in rows)]))
            out = io.StringIO()
            with mock.patch.object(sys, "argv", ["fixed_track_reads.py", "setting", str(path)]), redirect_stdout(out):
                ftr.main()
        self.assertEqual(
            out.getvalue(),
            "core\tcolumn\trow\tdelta_au\tsnr_b7\n0,0\t300\t5\t33.0\t7.4000\n0,0\t301\t5\t33.0\t6.8000\n"
            "0,0\t310\t5\t60.0\t5.6000\n",
        )

    @pytest.mark.audit
    def test_the_retained_reads_of_the_second_ccd_are_the_recomputation(self) -> None:
        tracks = ftr.read(SECOND / "fixed-tracks.tsv")
        columns = ("core", "column", "row", "delta_au", "snr_b7")
        tables: dict[str, list[tuple[str, ...]]] = {
            "record-12.tsv": [("line", "value", "verdict"), *ftr.record_12(tracks)],
            "setting-peaks.tsv": [columns, *(tuple(row[c] for c in columns) for row in ftr.setting_peaks(tracks))],
            "two-size.tsv": [tuple(row) for row in ftr.two_size(tracks)],
        }
        for name, rows in tables.items():
            self.assertEqual((SECOND / name).read_text(), "".join("\t".join(row) + "\n" for row in rows), name)
        lines = {line: (value, verdict) for line, value, verdict in ftr.record_12(tracks)}
        self.assertEqual(lines["bodies_above_cut"], ("1 of 5", "counts against"))
        self.assertEqual(lines["bodies_outside_band"], ("1 of 5", "counts against"))

    def test_no_setting_peak_of_the_second_ccd_has_a_body_within_the_catalog_radius(self) -> None:
        checked = ftr.read(SECOND / "catalog-check.tsv")
        setting = {(row["column"], row["row"]) for row in ftr.setting_peaks(ftr.read(SECOND / "fixed-tracks.tsv"))}
        self.assertEqual(setting, {(row["column"], row["row"]) for row in checked if row["purpose"] == "setting"})
        for row in checked:
            self.assertEqual(row["within_60_arcsec"], str(row["purpose"] == "control"), row)
            if row["separation_arcsec"] != "-":
                self.assertEqual(float(row["separation_arcsec"]) <= 60.0, row["purpose"] == "control", row)
                # A slow body of record 12 moves under 12 arcsec an hour.
                self.assertLess(float(row["rate_arcsec_per_hour"]), 12.0, row)
        # The controls are the bodies of the fixed-track table with a peak of snr 5 or more, each at its largest peak.
        largest: dict[str, tuple[float, str, str]] = {}
        for track in ftr.read(SECOND / "fixed-tracks.tsv"):
            if track["kind"] == "body":
                found = (float(track["snr_b7"]), track["column"], track["row"])
                largest[track["name"]] = max(largest.get(track["name"], found), found)
        self.assertEqual(
            sorted((row["body"], row["column"], row["row"]) for row in checked if row["purpose"] == "control"),
            sorted((name, column, row) for name, (snr, column, row) in largest.items() if snr >= 5.0),
        )
        self.assertEqual(len(largest), 6)
        # The catalog names one body near a setting peak, beyond the radius; the names come from the catalog query.
        self.assertEqual(
            sorted((row["column"], row["row"], row["body"]) for row in checked if row["purpose"] == "setting"),
            [("1155", "1134", "-"), ("1629", "1859", "-"), ("609", "1562", "-"), ("731", "717", "84922 (2003 VS2)")],
        )

    def test_the_command_prints_one_row_a_line(self) -> None:
        with mock.patch.object(sys, "argv", ["fixed_track_reads.py", "record12", str(TABLES / "fixed-tracks.tsv")]):
            with mock.patch("builtins.print") as printed:
                ftr.main()
        text = printed.call_args.args[0]
        self.assertTrue(text.startswith("line\tvalue\tverdict\ntargets\t639\treported\n"))
        self.assertIn("injections_above_cut\t7 of 254\t2.8 percent: held\n", text)


if __name__ == "__main__":
    unittest.main()
