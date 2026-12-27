"""Tests of the forced scores of the injections on their own tracks."""

from __future__ import annotations

import json
import math
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "docs/evidence/tess-tglc-star-model/background-box-size"
sys.path.insert(0, str(FOLDER))

import background_box_size as bbs  # noqa: E402
import forced_track_scores as fts  # noqa: E402

# Two injections in each of the cores 0,0 and 1,0.
PLACES = ((109, 65), (237, 65), (365, 65), (493, 65))
MAXIMA = {15: "core\tvalue\n0,0\t6.0000\n1,0\t6.0000\n", 7: "core\tvalue\n0,0\t6.6000\n1,0\t6.0000\n"}
RETAINED = {15: ("6.000", "nan", "5.500", "nan"), 7: ("6.300", "5.900", "nan", "nan")}
FORCED = {15: (5.0, 4.0, 5.0, 1.0), 7: (6.0, 4.4, 5.5, 2.0)}


def record(size: int, core: str, rows: list[dict[str, object]], control: dict[str, object] | None) -> str:
    return json.dumps({"size": size, "core": core, "rows": rows, "control": control, "seconds": 1.0})


def read_row(place: tuple[int, int], kind: str, snr: float) -> dict[str, object]:
    return {
        "column": str(place[0]),
        "row": str(place[1]),
        "factor_of_0.91_e_s": "0.55",
        "delta_au": "45.0",
        "kind": kind,
        "read_column": place[0] + (64 if kind == "displaced" else 0),
        "read_row": place[1] + (64 if kind == "displaced" else 0),
        "covered": True,
        "snr": snr,
        "robust": snr + 2.0,
        "null_mean": 2.0,
        "null_scale": 1.0,
        "flux": 0.5,
        "flux_error": 0.1,
        "segment_flux": [0.5] * fts.SEGMENTS,
        "segment_error": [0.25] * fts.SEGMENTS,
    }


class Sums(unittest.TestCase):
    def test_the_segments_are_the_thirds_of_each_orbit(self) -> None:
        parts = fts.segments(14, 6)
        self.assertEqual([p.tolist() for p in parts], [[0, 1], [2, 3], [4, 5], [6, 7, 8], [9, 10, 11], [12, 13]])

    def test_a_track_sum_reads_the_shifted_pixel_of_each_bin_and_nothing_outside_the_frame(self) -> None:
        image = np.arange(12 * 5 * 7, dtype=float).reshape(12, 5, 7)
        broken = image.copy()
        broken[3, 2, 4] = np.nan
        shifts = np.zeros((12, 2), dtype=int)
        shifts[:, 0] = [0, 1, 2, 3, 3, 3, 0, 0, 0, 0, 0, 9]
        shifts[:, 1] = [0, 0, 0, 0, -1, 1, 0, 0, 0, 0, -5, 0]
        sums = fts.track_sums((image, broken), shifts, 2, 1, 6)
        expected = [image[t, 2 + dy, 1 + dx] for t, (dx, dy) in enumerate(shifts[:10])] + [0.0, 0.0]
        self.assertEqual(sums.shape, (2, fts.SEGMENTS))
        self.assertEqual(sums[0].tolist(), [sum(expected[a : a + 2]) for a in range(0, 12, 2)])
        # The bin whose pixel is not finite adds nothing, as nan_to_num of the card's stack.
        self.assertEqual(sums[0, 1] - sums[1, 1], image[3, 2, 4])
        # The x shift is the first column of the shifts and the y shift the second.
        self.assertEqual(expected[4], image[4, 1, 4])

    def test_a_score_is_the_sum_of_u_over_the_root_of_kappa_w_on_the_scale_of_the_null(self) -> None:
        sums = np.array([[1.0, 2.0, 3.0, 4.0, 5.0, 6.0], [2.0] * 6, [4.0] * 6, [10.0] * 6])
        cells = fts.score(sums, 0.5, 60.0, (1.0, 2.0))
        self.assertAlmostEqual(cells["robust"], 21.0 / math.sqrt(0.5 * 24.0))
        self.assertAlmostEqual(cells["snr"], (cells["robust"] - 1.0) / 2.0)
        self.assertEqual((cells["covered"], cells["flux"], cells["segment_flux"][0]), (True, 0.5, 0.5))
        self.assertAlmostEqual(cells["flux_error"], 24.0**-0.5)
        self.assertEqual(cells["segment_error"], [0.5] * 6)
        self.assertEqual(cells["segment_score"], [float(v) for v in sums[0]])
        short = fts.score(sums, 0.5, 60.5, (1.0, 2.0))
        self.assertTrue(not short["covered"] and math.isnan(short["snr"]) and not math.isnan(short["robust"]))
        empty = fts.score(np.zeros((4, 6)), 0.5, 0.0, (1.0, 2.0))
        self.assertTrue(math.isnan(empty["robust"]) and math.isnan(empty["segment_flux"][2]))

    def test_the_displaced_pixel_is_the_first_in_the_window_and_clear_of_every_injection(self) -> None:
        window = (0, 256, 44, 300)
        self.assertEqual(fts.displaced((109, 65), [(109, 65)], window), (173, 129))
        # An injection 30 px from the first candidate sends the read to the next one inside the window.
        self.assertEqual(fts.displaced((109, 65), [(109, 65), (173, 159)], window), (45, 129))
        self.assertEqual(fts.displaced((260, 200), [(260, 200)], window), (196, 136))
        with self.assertRaisesRegex(SystemExit, "no displaced pixel"):
            fts.displaced((109, 65), [(109, 65)], (60, 70, 100, 120))


class Tables(unittest.TestCase):
    def setUp(self) -> None:
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.folder = Path(self.scratch.name)
        lines = []
        for size in (15, 7):
            rows = ["\t".join((*bbs.KEY, "peak_score"))]
            rows += [f"{c}\t{r}\t0.55\t45.0\t{s}" for (c, r), s in zip(PLACES, RETAINED[size], strict=True)]
            (self.folder / f"injections-grid7-b{size}.tsv").write_text("\n".join(rows) + "\n")
            (self.folder / f"reverse-core-maxima-b{size}.tsv").write_text(MAXIMA[size])
            for n, core in enumerate(("0,0", "1,0")):
                reads = []
                for place, snr in zip(PLACES[2 * n : 2 * n + 2], FORCED[size][2 * n : 2 * n + 2], strict=True):
                    reads += [read_row(place, "injected", snr), read_row(place, "displaced", 0.5 if n else -0.5)]
                control = {"column": "110", "row": "66", "printed": "6.0004", "read": 6.0002} if n == 0 else None
                lines.append(record(size, core, reads, control))
        self.result = self.folder / "result.jsonl"
        self.result.write_text("\n".join(reversed(lines)) + "\n")
        for name, text in fts.table(self.result).items():
            (self.folder / name).write_text(text)

    def test_the_table_holds_one_row_a_read_and_the_control_of_each_core_that_has_one(self) -> None:
        rows = bbs.read(self.folder / "forced-tracks.tsv")
        self.assertEqual(len(rows), 16)
        self.assertEqual([r["box_px"] for r in rows[:8]], ["7"] * 8)
        first = rows[0]
        cells = (first["core"], first["kind"], first["snr"], first["read_column"], first["flux_6"], first["error_1"])
        self.assertEqual(cells, ("0,0", "injected", "6.0000", "109", "5.000000e-01", "2.500000e-01"))
        # A flux of the size the prepared images give keeps its digits, and the other cells keep four decimals.
        self.assertEqual((fts.cell(1.9638567e-06, True), fts.cell(1.9638567e-06)), ("1.963857e-06", "0.0000"))
        self.assertEqual((fts.cell(math.nan, True), fts.cell(True, True), fts.cell(7, True)), ("nan", "True", "7"))
        controls = bbs.read(self.folder / "forced-track-controls.tsv")
        self.assertEqual(
            [(r["box_px"], r["core"], r["difference"]) for r in controls],
            [("7", "0,0", "-0.0002"), ("15", "0,0", "-0.0002")],
        )

    def test_a_core_and_size_read_twice_is_refused(self) -> None:
        self.result.write_text(self.result.read_text() + self.result.read_text().splitlines()[0] + "\n")
        with self.assertRaisesRegex(SystemExit, "read twice"):
            fts.table(self.result)

    def test_the_gain_is_the_log_ratio_less_the_null_term_over_the_pairs_at_the_floor(self) -> None:
        found = fts.gain(self.folder)
        row = dict(zip(fts.GAIN_COLUMNS, found["forced-track-gain.tsv"].splitlines()[1].split("\t"), strict=True))
        # Core 0,0: two pairs, the null term ln(6.6 / 6). Core 1,0: the pair of 1.0 and 2.0 averages under the floor.
        first = 0.5 * (math.log(6.0 / 5.0) + math.log(4.4 / 4.0)) - math.log(6.6 / 6.0)
        second = math.log(5.5 / 5.0)
        mean = 0.5 * (first + second)
        error = abs(first - second) / 2.0
        self.assertEqual((row["box_px"], row["against_px"], row["cores"], row["injections"]), ("7", "15", "2", "3"))
        self.assertEqual(
            (row["net_gain"], row["error"], row["t"]), (f"{mean:+.4f}", f"{error:.4f}", f"{mean / error:+.2f}")
        )
        line = (
            0.5 * (6.0 / 6.6 - 5.0 / 6.0 + 4.4 / 6.6 - 4.0 / 6.0),
            0.5 * (5.5 / 6.0 - 5.0 / 6.0 + 2.0 / 6.0 - 1.0 / 6.0),
        )
        self.assertEqual(row["linear_gain"], f"{0.5 * (line[0] + line[1]):+.4f}")

    def test_the_summary_counts_the_cells_with_and_without_a_retained_score(self) -> None:
        rows = bbs.read(self.folder / "forced-tracks.tsv")
        self.assertEqual(sorted(fts.forced(rows, 15, "displaced").values()), [-0.5, -0.5, 0.5, 0.5])
        found = fts.gain(self.folder)["forced-track-summary.tsv"].splitlines()[1:]
        cells = {tuple(line.split("\t")[:2]): line.split("\t")[2] for line in found}
        self.assertEqual(cells["15", "injections read"], "4")
        self.assertEqual(cells["15", "displaced mean snr"], "+0.0000")
        self.assertEqual(cells["15", "cells with a retained score"], "2")
        self.assertEqual(cells["15", "of them, forced under retained"], "2")
        self.assertEqual(cells["15", "median retained less forced"], "+0.7500")
        self.assertEqual(cells["15", "cells without a retained score"], "2")
        self.assertEqual(cells["7", "of them, forced at 5.5 and more"], "1")
        self.assertEqual(cells["7", "median forced of them"], "3.7500")
        self.assertEqual(cells["7", "largest control difference"], "0.0002")

    def test_the_terms_of_the_snr_recombine_to_the_net_gain(self) -> None:
        tables = fts.gain(self.folder)
        gain = [r.split("\t") for r in tables["forced-track-gain.tsv"].splitlines()[1:]]
        rows = [r.split("\t") for r in tables["forced-track-terms.tsv"].splitlines()[1:]]
        found: dict[tuple[str, ...], float] = {(r[0], r[1], r[2]): float(r[4]) for r in rows}
        self.assertEqual({r[2] for r in rows}, {*fts.SNR_TERMS, fts.REVERSED, fts.LISTED})
        for row in gain:
            pair = (row[0], row[1])
            self.assertAlmostEqual(found[*pair, "snr"] - found[*pair, fts.REVERSED], float(row[4]), places=3)
            # The fixture holds one null mean and scale at each size, so the null scale adds nothing.
            self.assertEqual(found[*pair, "null scale"], 0.0)
        # One cell has a listed peak at the two sizes: (109, 65), 6.3 over 6.0 against a forced 6.0 over 5.0.
        self.assertAlmostEqual(found["7", "15", fts.LISTED], math.log(6.3 / 6.0) - math.log(6.0 / 5.0), places=4)

    def test_two_sizes_that_read_other_injections_are_refused(self) -> None:
        with self.assertRaisesRegex(SystemExit, "other injections"):
            fts.gains({("109", "65", "0.55", "45.0"): 5.0}, {}, {"0,0": 6.0}, {"0,0": 6.0})
        with self.assertRaisesRegex(SystemExit, "no injected read at 9"):
            fts.forced(bbs.read(self.folder / "forced-tracks.tsv"), 9, "injected")


class Peaks(unittest.TestCase):
    def test_a_row_of_a_core_file_names_one_trial_track(self) -> None:
        east, north = np.array([1.0, 0.0]), np.array([0.0, 1.0])
        tracks = [
            (40.0, np.array([1e-3, 2e-3]), np.array([[1, 0]])),
            (40.0, np.array([1e-3, -2e-3]), np.array([[2, 0]])),
            (60.0, np.array([1e-3, 2e-3]), np.array([[3, 0]])),
        ]
        prep = SimpleNamespace(trials=tracks, east=east, north=north)
        printed = {"delta_au": "40.000", "v_east_au_day": "1.000000e-03", "v_north_au_day": "-2.000000e-03"}
        self.assertEqual(fts.trial_of(prep, printed, "0,0").tolist(), [[2, 0]])
        with self.assertRaises(SystemExit):
            fts.trial_of(prep, printed | {"delta_au": "50.000"}, "0,0")
        with self.assertRaises(SystemExit):
            fts.trial_of(SimpleNamespace(trials=[*tracks, tracks[1]], east=east, north=north), printed, "0,0")

    def test_a_reversed_read_has_its_segments_put_back_in_time_order(self) -> None:
        cells = {"snr": 6.0, "segment_flux": [1, 2, 3, 4, 5, 6], "segment_error": [6, 5, 4, 3, 2, 1]}
        cells["segment_score"] = [0, 1, 0, 0, 0, 0]
        turned = fts.in_time_order(cells, "reverse")
        self.assertEqual(turned["segment_flux"], [6, 5, 4, 3, 2, 1])
        self.assertEqual(turned["segment_error"], [1, 2, 3, 4, 5, 6])
        self.assertEqual((turned["segment_score"], turned["snr"]), ([0, 0, 0, 0, 1, 0], 6.0))
        self.assertIs(fts.in_time_order(cells, "forward"), cells)

    def test_the_segment_table_holds_the_peaks_and_the_reads_of_the_reference_size(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        peak = read_row((40, 50), "reverse", 6.0) | {"delta_au": "70.738", "printed": "6.0001"}
        peak["segment_score"] = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]
        mine = read_row((109, 65), "injected", 5.0) | {"segment_score": [0.5] * 6}
        lines = [
            {"size": 15, "core": "0,0", "rows": [mine], "control": None},
            {"size": 7, "core": "0,0", "rows": [mine], "control": None},
            {"mode": "reverse", "core": "1,0", "rows": [peak]},
        ]
        result = Path(scratch.name) / "lines.jsonl"
        result.write_text("".join(json.dumps(line) + "\n" for line in lines))
        text = fts.segment_table([result]).splitlines()
        self.assertEqual(text[0].split("\t"), list(fts.SEGMENT_COLUMNS))
        first, second = (dict(zip(fts.SEGMENT_COLUMNS, line.split("\t"), strict=True)) for line in text[1:])
        self.assertEqual(
            (first["kind"], first["core"], first["printed"], first["snr"]), ("reverse", "1,0", "6.0001", "6.0000")
        )
        self.assertEqual(
            (first["score_3"], first["score_6"], first["flux_1"]), ("3.000000e+00", "6.000000e+00", "5.000000e-01")
        )
        self.assertEqual((second["kind"], second["printed"], second["score_1"]), ("injected", "-", "5.000000e-01"))
        result.write_text("".join(json.dumps(line) + "\n" for line in [lines[0], lines[0]]))
        with self.assertRaises(SystemExit):
            fts.segment_table([result])


class Bounds(unittest.TestCase):
    def test_a_track_sum_holds_the_first_row_and_column_of_the_frame(self) -> None:
        image = 1.0 + np.arange(4 * 5 * 7, dtype=float).reshape(4, 5, 7)
        shifts = np.zeros((4, 2), dtype=int)
        shifts[0] = (-1, -2)
        sums = fts.track_sums((image,), shifts, 2, 1, 2)
        self.assertEqual(sums[0, 0], image[0, 0, 0])

    def test_a_null_scale_of_zero_or_less_gives_no_snr(self) -> None:
        sums = np.array([[1.0] * 6, [2.0] * 6, [4.0] * 6, [10.0] * 6])
        self.assertFalse(math.isnan(fts.score(sums, 0.5, 60.0, (1.0, 2.0))["snr"]))
        for scale in (0.0, -2.0):
            self.assertTrue(math.isnan(fts.score(sums, 0.5, 60.0, (1.0, scale))["snr"]), scale)

    def test_the_floor_of_the_net_gain_reads_the_mean_of_a_pair_and_needs_two_positive_scores(self) -> None:
        keys: list[tuple[str, ...]] = [(str(c), str(r), "0.55", "45.0") for c, r in PLACES]
        # One pair straddles the floor each way and passes on its mean; one holds a score under zero.
        a = dict(zip(keys, (2.5, -1.0, 3.7, 2.0), strict=True))
        b = dict(zip(keys, (3.7, 8.0, 2.5, 2.0), strict=True))
        one = {"0,0": 1.0, "1,0": 1.0}
        nets, count, linear = fts.gains(a, b, one, one)
        self.assertEqual(count, 2)
        self.assertAlmostEqual(nets[0], math.log(2.5 / 3.7))
        self.assertAlmostEqual(nets[1], math.log(3.7 / 2.5))
        self.assertAlmostEqual(linear[0], 0.5 * ((2.5 - 3.7) + (-1.0 - 8.0)))


class Tracks(unittest.TestCase):
    def test_the_shifts_of_an_injection_are_its_track_less_its_pixel_in_the_frame_of_the_core(self) -> None:
        drift = np.array([[0.0, 0.0], [1.4, -0.6], [2.6, -1.6]])
        seen: dict[str, object] = {}

        class Wcs:
            def all_pix2world(self, pixels: np.ndarray, origin: int) -> np.ndarray:
                seen["pixel"] = (pixels[0].tolist(), origin)
                return np.array([[10.0, 20.0]])

        def apparent(
            times: object, tess: object, t0: float, tess0: object, n: object, delta: float, v: np.ndarray
        ) -> str:
            seen["track"] = (n, delta, v.tolist())
            return "radec"

        def pixels(wcs: object, radec: str) -> np.ndarray:
            seen["radec"] = radec
            return np.array([7.0, 3.0]) + drift

        engine = SimpleNamespace(
            _unit=lambda ra, dec: ("unit", ra, dec), apparent_radec=apparent, s19=SimpleNamespace(track_pixels=pixels)
        )
        frame = fts.Frame(Wcs(), np.arange(3.0), 1.0, np.zeros((3, 3)), np.zeros(3), 100, 60)
        shifts = fts.injected_shifts(engine, frame, 107, 63, 45.0)
        self.assertEqual(shifts.tolist(), [[0, 0], [1, -1], [3, -2]])
        self.assertEqual(seen["pixel"], ([7.0, 3.0], 0))
        self.assertEqual(seen["track"], (("unit", 10.0, 20.0), 45.0, [0.0, 0.0, 0.0]))
        self.assertEqual(seen["radec"], "radec")

    def test_the_frame_of_a_core_is_the_slice_of_the_ccd_frame_that_prepare_core_takes(self) -> None:
        cut: list[tuple[slice, slice]] = []

        class Whole:
            def slice(self, slices: tuple[slice, slice]) -> str:
                cut.append(slices)
                return "core frame"

        times = np.array([10.0, 11.0, 14.0])
        engine = SimpleNamespace(
            SECTOR=19,
            core_geometry=lambda i, j, width, height: (
                (i, j, 240, 528, 496, 784) if (width, height) == (2048, 2048) else None
            ),
            frame_wcs=lambda header: Whole() if header["NAXIS"] == 2 else None,
            s19=SimpleNamespace(tess_positions=lambda out, sector, at: np.asarray(at)[:, None] * np.ones(3)),
        )
        with tempfile.TemporaryDirectory() as folder:
            binned = Path(folder)
            (binned / "bins.json").write_text(json.dumps({"columns": [45, 2092], "rows": [1, 2048]}))
            np.save(binned / "time.npy", times)
            (binned / "wcs.txt").write_text("NAXIS   =                    2".ljust(80) + "END".ljust(80))
            frame = fts.frame_of(engine, binned, binned, 1, 2)
        # A raw column c is the array index c - 1 of the frame the header describes, and the frame of the core
        # starts at the first column and row of its padded window.
        self.assertEqual(cut, [(slice(496, 784), slice(284, 572))])
        self.assertEqual((frame.wcs, frame.left, frame.bottom, frame.t0), ("core frame", 285, 497, 12.0))
        self.assertEqual(frame.tess0.tolist(), [12.0, 12.0, 12.0])


class Terms(unittest.TestCase):
    def test_the_excess_of_a_listed_peak_and_the_displaced_reads_by_slot(self) -> None:
        keys: list[tuple[str, ...]] = [(str(c), str(r), "0.55", "45.0") for c, r in PLACES]
        mine = dict(zip(keys, (5.0, 6.0, 6.2, 12.0), strict=True))
        held = dict(zip(keys, (5.5, 6.3, math.nan, 12.1), strict=True))
        lines = fts.excess(mine, held, 15)
        self.assertEqual(lines[0], ("15", "4", "5.5", "1", "nan", "nan", "nan"))
        self.assertEqual(lines[1][:4], ("15", "5.5", "6.5", "1"))
        both = fts.excess(mine | {keys[2]: 5.2}, held | {keys[2]: 5.9}, 15)
        self.assertEqual(both[0], ("15", "4", "5.5", "2", "5.100", "+0.600", "6.12"))
        rows = [
            {"kind": "displaced", "box_px": "15", "column": "109", "row": "65", "read_column": "205", "read_row": "65"},
            {"kind": "displaced", "box_px": "15", "column": "365", "row": "65", "read_column": "461", "read_row": "65"},
            {
                "kind": "displaced",
                "box_px": "15",
                "column": "237",
                "row": "65",
                "read_column": "237",
                "read_row": "161",
            },
            {"kind": "injected", "box_px": "15", "column": "109", "row": "65", "read_column": "109", "read_row": "65"},
        ]
        for row, snr in zip(rows, ("1.0", "3.0", "nan", "9.0"), strict=True):
            row["snr"] = snr
        self.assertEqual(fts.slots(rows, 15), [("15", "96", "0", "64", "64", "2", "+2.0000", "1.0000")])


@pytest.mark.audit
class RetainedForcedTracks(unittest.TestCase):
    def test_the_gain_tables_of_three_ccds_are_the_recomputation_and_hold_every_injection(self) -> None:
        for name in ("tables", "tables-ccd4", "tables-cam3-ccd2"):
            folder = FOLDER / name
            rows = bbs.read(folder / "forced-tracks.tsv")
            for size in (15, 9, 7):
                listed = {tuple(r[k] for k in bbs.KEY) for r in bbs.rule_sizes(folder)[size].injections}
                for kind in ("injected", "displaced"):
                    self.assertEqual(set(fts.forced(rows, size, kind)), listed, f"{name} {size} {kind}")
            for table, text in fts.gain(folder).items():
                self.assertEqual((folder / table).read_text(), text, f"{name}/{table}")
            gaps = [abs(float(r["difference"])) for r in bbs.read(folder / "forced-track-controls.tsv")]
            self.assertLessEqual(max(gaps), bbs.ROUNDING, name)


if __name__ == "__main__":
    unittest.main()
