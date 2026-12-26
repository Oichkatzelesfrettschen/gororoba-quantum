"""Fixed-track summary: quantiles, the band and the weight cut, the ring-median pairs, the level cost of a mean, and
the retained summaries against their tables."""

from __future__ import annotations

import math
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model/background-box-size"))
import fixed_track_reads as ftr  # noqa: E402

TABLES = ROOT / "docs/evidence/tess-tglc-star-model/background-box-size/tables"
INPUTS = ("fixed-tracks.tsv", "ring-median.tsv", "ring-median-windows.tsv", "track-masks.tsv", "own-track.tsv")


def track(
    kind: str, rho: float, n: int, *, weight: float = 1.0, typical: float = 1.0, gain: float = 1.0, snr: float = 6.0
) -> dict[str, str]:
    """One target with flux 2 at 15 by 15, so rho is its flux at 7 by 7 over 2; weight and typical are the 7 over
    15 ratios of its weight and of the typical weight; an injection has amplitude 4."""
    return {
        "kind": kind,
        "pass": "grid7" if kind == "injected" else "reverse" if kind == "reversed" else "forward",
        "core": "0,0",
        "column": str(n),
        "row": "5",
        "delta_au": "33",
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
    """41 injections with rho 0.80, 0.81 to 1.20, so the band runs from 0.81 to 1.19, and a few peaks about it."""
    rows = [track("injected", 0.80 + 0.01 * n, n) for n in range(41)]
    rows += [
        track("reversed", 0.50, 100, snr=7.0, weight=1.3, gain=1.2),
        track("reversed", 1.00, 101, snr=6.6, weight=1.3, typical=1.3, gain=1.1),
        track("reversed", 1.00, 102, snr=6.0, gain=1.0),
        track("forward", 1.30, 200, snr=7.2, weight=1.2),
        track("forward", 0.90, 201, snr=6.9),
        track("body", 0.95, 300, snr=9.0),
        track("new", 0.70, 400, snr=7.5, weight=1.6),
    ]
    return rows


def ring(name: str, column: int, box: int, hole: int, flux: float, weight: float, snr: float) -> dict[str, str]:
    return {
        "kind": "injected",
        "pass": name,
        "core": "3,0",
        "column": str(column),
        "row": "9",
        "box_px": str(box),
        "hole_px": str(hole),
        "injected_amplitude": "1",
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
        for values, q in (([], 0.5), ([1.0], 1.5)):
            with self.assertRaises(ValueError):
                ftr.quantile(values, q)

    def test_band_counts_and_maxima_of_a_hand_built_case(self) -> None:
        found = dict(ftr.track_summary(case()))
        self.assertEqual((found["band_low"], found["band_high"]), ("0.810", "1.190"))
        self.assertEqual(found["targets"], "48")
        self.assertEqual([found[f"targets_{k}"] for k in ftr.KINDS], ["41", "3", "2", "1", "1"])
        # 0.80 and 1.20 of the injections, 0.50 of the reversed, 1.30 of the forward and 0.70 of the new peak.
        self.assertEqual([found[f"outside_band_{k}"] for k in ftr.KINDS], ["2", "1", "1", "0", "1"])
        self.assertEqual((found["retention_median_b15"], found["retention_median_b7"]), ("0.500", "0.500"))
        self.assertEqual(found["rho_median_reversed"], "1.000")
        self.assertEqual((found["rho_body_300_5"], found["rho_new_400_5"]), ("0.950", "0.700"))
        self.assertEqual((found["omega_body_300_5"], found["omega_new_400_5"]), ("1.000", "1.600"))
        self.assertEqual((found["omega_min_injected"], found["omega_max_injected"]), ("1.000", "1.000"))
        self.assertEqual((found["omega_median_reversed"], found["omega_median_forward"]), ("1.000", "1.100"))
        # The injections of odd column peak at their injected place, 20 of the 41.
        self.assertEqual(found["injected_peak_at_injected_place"], "20")
        # The reversed peak whose typical weight rises as its own does has omega 1 and stays within the cut.
        self.assertEqual([found[f"above_weight_cut_{k}"] for k in ftr.KINDS], ["0", "1", "1", "0", "1"])
        self.assertEqual(found["weight_cut_from_injections"], "1.000")
        self.assertEqual((found["large_snr_reversed"], found["large_snr_inside_band_reversed"]), ("2", "1"))
        self.assertEqual(found["large_snr_above_weight_cut_reversed"], "1")
        self.assertEqual((found["large_snr_forward"], found["large_snr_above_weight_cut_forward"]), ("2", "1"))
        # The forward maximum keeps the new peak and leaves the body of snr 9 out.
        self.assertEqual((found["snr_max_forward"], found["snr_max_within_weight_cut_forward"]), ("7.5000", "6.9000"))
        self.assertEqual((found["snr_max_reversed"], found["snr_max_within_weight_cut_reversed"]), ("7.0000", "6.6000"))
        self.assertEqual(found["robust_gain_median_reversed"], "1.100")
        self.assertEqual(found["robust_gain_median_reversed_above_weight_cut"], "1.200")
        self.assertEqual(found["robust_gain_median_reversed_within_weight_cut"], "1.050")

    def test_a_table_without_every_kind_or_with_a_repeated_target_is_refused(self) -> None:
        rows = case()
        with self.assertRaises(ValueError):
            ftr.track_summary([r for r in rows if r["kind"] != "body"])
        with self.assertRaises(ValueError):
            ftr.track_summary([*rows, rows[0]])
        # An unknown kind would otherwise drop out of every count.
        with self.assertRaises(ValueError):
            ftr.track_summary([*rows, track("other", 1.0, 500)])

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
            {"pass": "grid7", "box_px": box, "hole_px": hole, "null_scale_median": value}
            for box, hole, values in (
                ("15", "0", ("1.4", "1.5")),
                ("7", "0", ("1.2", "1.3")),
                ("7", "5", ("1.3", "1.35")),
            )
            for value in values
        ]
        found = {(r["box_px"], r["hole_px"]): r for r in ftr.ring_summary(rows, windows)}
        hole = found[("7", "5")]
        self.assertEqual(
            (hole["targets"], hole["flux_over_b15_median"], hole["weight_over_b7_median"]), ("2", "1.050", "0.850")
        )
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
        self.assertEqual(len(ftr.ring_summary([*rows, *third, ring("grid7", 3, 7, 5, 4.0, 360.0, 40.0)], windows)), 3)
        for short in (windows[:-1], windows[:-2]):
            with self.assertRaises(ValueError):
                ftr.ring_summary(rows, short)

    def test_masks_and_own_track_rows(self) -> None:
        masks = [
            {"kind": "new", "column": "1", "row": "2", "weight_share_masked_box": "0.0100"},
            {"kind": "injected", "column": "3", "row": "4", "weight_share_masked_box": "0.0300"},
            {"kind": "injected", "column": "5", "row": "6", "weight_share_masked_box": "0.0000"},
            {"kind": "reversed", "column": "7", "row": "8", "weight_share_masked_box": "0.2500"},
        ]
        found = dict(ftr.mask_summary(masks))
        self.assertEqual(found["masked_box_weight_share_1_2"], "0.0100")
        self.assertEqual(found["masked_box_weight_share_median_injected"], "0.0150")
        self.assertEqual(
            (found["masked_box_weight_share_largest"], found["masked_box_weight_share_largest_at"]),
            ("0.2500", "reversed 7 8"),
        )
        own = [
            {"kind": "body", "column": "1", "row": "2", "box_px": "7", "own_track_spread": "1.5", "null_scale": "1.25"}
        ]
        self.assertEqual(ftr.own_track_summary(own), [("own_track_over_null_b7_body_1_2", "1.200")])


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
        self.assertEqual(len(ftr.level_table().splitlines()), 1 + len(ftr.LEVEL_WIDTHS) * len(ftr.LEVEL_SHAPES))


class Retained(unittest.TestCase):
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
            for name, column in (
                ("fixed-tracks.tsv", 13),
                ("ring-median.tsv", 13),
                ("ring-median-windows.tsv", 5),
                ("track-masks.tsv", 13),
                ("own-track.tsv", 12),
            ):
                kept = (copy / name).read_text()
                lines = kept.splitlines()
                cells = lines[1].split("\t")
                cells[column] = repr(3.0 * float(cells[column]) + 1.0)
                (copy / name).write_text("\n".join([lines[0], "\t".join(cells), *lines[2:]]) + "\n")
                with (
                    mock.patch.object(sys, "argv", ["fixed_track_reads.py", "score", folder, "--check"]),
                    mock.patch("builtins.print"),
                    self.assertRaises(SystemExit, msg=name),
                ):
                    ftr.main()
                (copy / name).write_text(kept)
            (copy / "ring-median-summary.tsv").write_text(
                (copy / "ring-median-summary.tsv").read_text().replace("-3.32", "-3.31")
            )
            with (
                mock.patch.object(sys, "argv", ["fixed_track_reads.py", "score", folder, "--check"]),
                mock.patch("builtins.print"),
                self.assertRaises(SystemExit),
            ):
                ftr.main()

    def test_score_writes_what_check_accepts_and_an_unknown_command_prints_the_usage(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            for name in INPUTS:
                shutil.copyfile(TABLES / name, Path(folder) / name)
            for extra in ([], ["--check"]):
                with (
                    mock.patch.object(sys, "argv", ["fixed_track_reads.py", "score", folder, *extra]),
                    mock.patch("builtins.print"),
                ):
                    ftr.main()
            self.assertEqual(
                (Path(folder) / "ring-median-summary.tsv").read_text(), (TABLES / "ring-median-summary.tsv").read_text()
            )
        for argv in (
            ["fixed_track_reads.py"],
            ["fixed_track_reads.py", "level", "extra"],
            ["fixed_track_reads.py", "score"],
        ):
            with mock.patch.object(sys, "argv", argv), self.assertRaises(SystemExit) as raised:
                ftr.main()
            self.assertEqual(raised.exception.code, ftr.__doc__)


if __name__ == "__main__":
    unittest.main()
