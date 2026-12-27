"""Producer of the fixed-track table: the target rules on a small search output, and the reduction of stacked sums
to the table that the evaluator of record 12 reads. The card read itself needs the cubes and is not run here."""

from __future__ import annotations

import io
import json
import math
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model/background-box-size"))
import fixed_track_reads as ftr  # noqa: E402
import fixed_track_stack as fts  # noqa: E402

NAMES = "core rank statistic value column row delta_au v_east_au_day v_north_au_day other orbit1 orbit2 share1"
HEAD = "\t".join(NAMES.split()) + "\n"
TRACK = "1.5e-03\t-2.5e-04"
KAPPA = 0.64


def core_table(folder: Path, core: str, peaks: list[tuple[float, int, int]], delta: float = 33.0) -> None:
    """A core table with the given (snr, column, row) peaks, a robust row and a closing peak at row 999, of snr 4.1
    in the forward pass and 4 in the others."""
    folder.mkdir(parents=True, exist_ok=True)
    lines = [HEAD]
    i, j = (int(x) for x in core.split(","))
    closing = 4.1 if folder.name.endswith("forward") else 4.0
    for rank, (snr, column, row) in enumerate([*peaks, (closing, 900 + 10 * i + j, 999)], 1):
        lines.append(
            f"{core}\t{rank}\tsnr\t{snr:.4f}\t{column}\t{row}\t{delta:.3f}\t{TRACK}\t{snr + 2:.4f}\t1\t1\t0.5\n"
        )
    lines.append(f"{core}\t1\trobust\t99.0\t1\t1\t{delta:.3f}\t{TRACK}\t9.0\t1\t1\t0.5\n")
    (folder / f"core-{core.replace(',', '-')}.tsv").write_text("".join(lines))
    (folder / f"shells-core-{core.replace(',', '-')}.tsv").write_text(HEAD)


def search(root: Path) -> tuple[Path, Path]:
    """A run of two cores and its admit tables: a body at (100, 100) and four injections."""
    run, admit = root / "run", root / "admit"
    core_table(
        run / "search3-V4b7-forward",
        "0,0",
        [(7.0, 10, 10), (5.5, 20, 20), (5.4, 30, 30), (4.5, 100, 104), (6.0, 40, 40), (5.8, 50, 10)],
    )
    core_table(run / "search3-V4b7-forward", "0,1", [(6.0, 103, 100), (6.2, 100, 105)])
    core_table(run / "search3-V4b7-reverse", "0,0", [(6.5, 11, 11), (5.49, 21, 21), (5.2, 31, 31), (6.0, 41, 41)])
    core_table(run / "search3-V4b7-reverse", "0,1", [(5.6, 12, 12)])
    # (50, 50): a peak two pixels off and a larger one three off. (60, 60): two peaks one pixel off. (70, 70): none
    # within four pixels. (80, 80): one at four pixels.
    core_table(
        run / "search3-V4b7-grid7",
        "0,0",
        [(6.0, 52, 50), (9.0, 50, 53), (5.0, 60, 61), (5.2, 61, 60), (8.0, 70, 75), (5.1, 80, 84)],
    )
    core_table(run / "search3-V4b7-grid7", "0,1", [(4.2, 500, 500)])
    admit.mkdir()
    (admit / "known-bodies-recovered.tsv").write_text(
        "name\tV\tcolumn\trow\tpeak_score\n1 (body)\t20.0\t100.0\t100.0\t6.000\n2 (faint)\t23.0\t40.0\t43.0\tnan\n"
    )
    (admit / "injections-grid7.tsv").write_text(
        "column\trow\tfactor_of_0.91_e_s\tdelta_au\n50\t50\t0.55\t33.0\n60\t60\t0.65\t33.0\n70\t70\t0.75\t33.0\n"
        "80\t80\t0.85\t33.0\n"
    )
    return run, admit


def sums(robust: float, flux: float = 2.0, weight: float = 4.0, typical: float = 8.0) -> dict[str, float | int | bool]:
    """Stacked sums that give the robust score and the flux at the weight."""
    return {
        "trial_matches": 1,
        "ok": True,
        "U": robust * math.sqrt(KAPPA * weight),
        "F": flux * weight,
        "W": weight,
        "kappa": KAPPA,
        "window_median_W": typical,
        "injected_amplitude": 3.0,
    }


class Targets(unittest.TestCase):
    def test_the_target_rules_on_a_small_search(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            listed, missing = fts.targets(*search(Path(folder)), "V4b7")
        found = sorted((t["kind"], t["mode"], t["column"], t["row"]) for t in listed)
        self.assertEqual(
            found,
            [
                # Every forward peak within 4 pixels of the body, whatever its snr; (100, 105) lies 5 off.
                ("body", "forward", 100, 104),
                ("body", "forward", 103, 100),
                # A peak at the place of a body without an admit peak.
                ("census", "forward", 40, 40),
                ("forward", "forward", 10, 10),
                # A peak at the floor is read as the fourth of its core; the fifth, at 5.4, is not.
                ("forward", "forward", 20, 20),
                ("forward", "forward", 50, 10),
                ("forward", "forward", 100, 105),
                # The three largest of a core are read under the floor too: the closing 4.0 of core 0,1.
                ("forward", "forward", 901, 999),
                # The nearest peak of an injection, the larger of two at one distance, and one at four pixels.
                ("injected", "grid7", 52, 50),
                ("injected", "grid7", 61, 60),
                ("injected", "grid7", 80, 84),
                # Core 0,0 lists five reversed peaks: its third, at 5.49, is read, and 5.2 and the closing 4.0 are not.
                ("reversed", "reverse", 11, 11),
                ("reversed", "reverse", 12, 12),
                ("reversed", "reverse", 21, 21),
                ("reversed", "reverse", 41, 41),
                ("reversed", "reverse", 901, 999),
            ],
        )
        self.assertEqual(missing, 1)
        body = next(t for t in listed if (t["column"], t["row"]) == (103, 100))
        self.assertEqual(
            (body["name"], body["i"], body["j"], body["snr"], body["robust"]), ("1 (body)", 0, 1, 6.0, 8.0)
        )
        first = next(t for t in listed if t["kind"] == "injected" and t["column"] == 52)
        self.assertEqual((first["factor"], first["injected_column"], first["injected_row"]), (0.55, 50, 50))
        self.assertEqual((first["delta"], first["ve"], first["vn"]), (33.0, 1.5e-03, -2.5e-04))

    def test_a_pass_without_one_of_its_cores_is_refused(self) -> None:
        for mode, core, message in (
            ("reverse", "0-1", "the reverse pass holds 1 cores and the forward pass 2"),
            ("grid7", "0-0", "the grid7 pass lacks the table of core 0, 0"),
            ("forward", "0-0", "the forward pass lacks the table of core 0, 0"),
        ):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as folder:
                run, admit = search(Path(folder))
                (run / f"search3-V4b7-{mode}" / f"core-{core}.tsv").unlink()
                with self.assertRaisesRegex(ValueError, message):
                    fts.targets(run, admit, "V4b7")
        # A pass with one core more than the forward pass is refused too.
        with tempfile.TemporaryDirectory() as folder:
            run, admit = search(Path(folder))
            core_table(run / "search3-V4b7-reverse", "0,2", [(5.0, 13, 13)])
            with self.assertRaisesRegex(ValueError, "the reverse pass holds 3 cores and the forward pass 2"):
                fts.targets(run, admit, "V4b7")

    def test_the_cells_give_each_injection_the_peak_of_the_whole_list(self) -> None:
        # A lattice of grid7 peaks around injections on and off cell borders, among them equal distances with equal
        # snr, where the earlier peak of the tables is taken.
        places = [(c, r) for c in range(36, 61, 3) for r in range(37, 62, 2)]
        lattice = [(4.2 + ((7 * c + 3 * r) % 5) / 10, c, r) for c, r in places]
        injections = [(40, 40), (44, 48), (47.5, 52.0), (36, 37), (60, 61), (52, 44), (30, 30), (64, 61)]
        with tempfile.TemporaryDirectory() as folder:
            run, admit = search(Path(folder))
            core_table(run / "search3-V4b7-grid7", "0,0", lattice)
            core_table(run / "search3-V4b7-grid7", "0,1", [(4.3, 48, 52), (4.3, 47, 52)])
            (admit / "injections-grid7.tsv").write_text(
                "column\trow\tfactor_of_0.91_e_s\tdelta_au\n"
                + "".join(f"{int(c)}\t{int(r)}\t0.55\t33.0\n" for c, r in injections)
            )
            listed, missing = fts.targets(run, admit, "V4b7")
            whole = fts.peaks(run, "V4b7", "grid7")
        expected = []
        for c, r in ((int(c), int(r)) for c, r in injections):
            close = [p for p in whole if math.hypot(p["column"] - c, p["row"] - r) <= fts.NEAR]
            if close:
                best = min(close, key=lambda p: (math.hypot(p["column"] - c, p["row"] - r), -p["snr"]))
                expected.append((c, r, best["column"], best["row"], best["i"], best["j"]))
        found = [
            (t["injected_column"], t["injected_row"], t["column"], t["row"], t["i"], t["j"])
            for t in listed
            if t["kind"] == "injected"
        ]
        self.assertEqual(found, expected)
        self.assertEqual((len(found), missing), (7, 1))

    def test_a_body_of_the_catalog_check_takes_its_forward_peaks(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            run, admit = search(Path(folder))
            checked = Path(folder) / "checked.tsv"
            checked.write_text("name\tcolumn\trow\n(checked)\t22.0\t22.0\n")
            # A body without an admit peak lies as near to the same peak; the body with lines takes it.
            with (admit / "known-bodies-recovered.tsv").open("a") as handle:
                handle.write("3 (other)\t23.0\t20.0\t23.0\tnan\n")
            listed, _ = fts.targets(run, admit, "V4b7", checked)
            out, err = io.StringIO(), io.StringIO()
            with mock.patch.object(sys, "argv", ["x", "targets", str(run), str(admit), "V4b7", str(checked)]):
                with redirect_stdout(out), redirect_stderr(err):
                    fts.main()
        named = sorted((t["name"], t["column"], t["row"]) for t in listed if t["kind"] == "body")
        self.assertEqual(named, [("(checked)", 20, 20), ("1 (body)", 100, 104), ("1 (body)", 103, 100)])
        self.assertEqual(sum(t["kind"] == "forward" for t in listed), 4)
        self.assertEqual([(t["name"], t["column"]) for t in listed if t["kind"] == "census"], [("2 (faint)", 40)])
        self.assertEqual(json.loads(out.getvalue()), listed)

    def test_a_core_table_that_ends_above_the_floor_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            run, admit = search(Path(folder))
            table = run / "search3-V4b7-reverse" / "core-0-1.tsv"
            table.write_text(table.read_text().replace("\tsnr\t4.0000\t", "\tsnr\t5.5000\t"))
            with self.assertRaisesRegex(ValueError, "core-0-1.tsv of the reverse pass"):
                fts.targets(run, admit, "V4b7")
            with self.assertRaisesRegex(ValueError, "no core table"):
                fts.targets(run, admit, "V4b9")


class Table(unittest.TestCase):
    def setUp(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            self.listed, _ = fts.targets(*search(Path(folder)), "V4b7")
        self.results = {}
        for t in self.listed:
            self.results[fts.key(t, "V4")] = sums(t["robust"] - 1.0)
            self.results[fts.key(t, "V4b7")] = sums(t["robust"], flux=1.5, weight=6.0, typical=9.0)

    def at(self, n: int, variant: str) -> str:
        return fts.key(self.listed[n], variant)

    def test_the_table_holds_flux_weight_and_robust_at_both_sizes(self) -> None:
        text = fts.table(self.listed, self.results, "V4b7")
        lines = [line.split("\t") for line in text.splitlines()]
        self.assertEqual(tuple(lines[0]), fts.COLUMNS)
        self.assertEqual(len(lines), 1 + len(self.listed))
        rows = {(r[0], r[3], r[4]): r for r in lines[1:]}
        self.assertEqual(
            rows[("injected", "52", "50")],
            [
                "injected",
                "grid7",
                "0,0",
                "52",
                "50",
                "33",
                "6.0000",
                "0.55",
                "-",
                "50",
                "50",
                "3",
                "2",
                "1.5",
                "4",
                "6",
                "8",
                "9",
                "7",
                "8",
            ],
        )
        self.assertEqual(
            rows[("body", "103", "100")][:9], ["body", "forward", "0,1", "103", "100", "33", "6.0000", "-", "1 (body)"]
        )
        self.assertEqual(rows[("reversed", "11", "11")][7:12], ["-", "-", "-", "-", "-"])
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "tracks.tsv"
            path.write_text(text)
            found = {name: value for name, value, _ in ftr.record_12(ftr.read(path))}
        self.assertEqual((found["targets"], found["R_before_cut"], found["F_before_cut"]), ("16", "6.5000", "7.0000"))
        # omega is (6 / 4) / (9 / 8) at every target.
        self.assertEqual(found["injections_above_cut"], "3 of 3")

    def test_a_relabeled_target_keeps_its_sums(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            run, admit = search(Path(folder))
            checked = Path(folder) / "checked.tsv"
            checked.write_text("name\tcolumn\trow\n(checked)\t22.0\t22.0\n")
            relabeled, _ = fts.targets(run, admit, "V4b7", checked)
        before = [line.split("\t") for line in fts.table(self.listed, self.results, "V4b7").splitlines()]
        after = [line.split("\t") for line in fts.table(relabeled, self.results, "V4b7").splitlines()]
        moved = [(a, b) for a, b in zip(before, after, strict=True) if a != b]
        self.assertEqual(len(moved), 1)
        old, new = moved[0]
        self.assertEqual((old[0], old[3], old[4], old[8]), ("forward", "20", "20", "-"))
        self.assertEqual((new[0], new[8]), ("body", "(checked)"))
        self.assertEqual((old[1:8], old[9:]), (new[1:8], new[9:]))

    def test_a_target_without_one_trial_a_weight_or_the_robust_of_the_search_is_refused(self) -> None:
        for key, cell, value, message in (
            (self.at(0, "V4"), "trial_matches", 0, "trial tracks"),
            (self.at(0, "V4b7"), "trial_matches", 2, "trial tracks"),
            (self.at(1, "V4"), "W", 0.0, "not positive"),
            (self.at(1, "V4b7"), "window_median_W", 0.0, "not positive"),
            (self.at(4, "V4b7"), "W", 0.0, "not positive"),
            (self.at(4, "V4"), "window_median_W", 0.0, "not positive"),
            (self.at(3, "V4"), "ok", False, "outside the coverage"),
            (self.at(3, "V4b7"), "ok", False, "outside the coverage"),
            # A NaN passes every comparison, so the sums are held to finite values before they are compared.
            (self.at(2, "V4b7"), "U", math.nan, "not finite"),
            (self.at(2, "V4"), "U", math.nan, "not finite"),
            (self.at(1, "V4"), "F", math.nan, "not finite"),
            (self.at(1, "V4b7"), "W", math.inf, "not finite"),
            (self.at(4, "V4"), "window_median_W", math.inf, "not finite"),
            (self.at(4, "V4b7"), "kappa", math.nan, "not finite"),
            (
                self.at(2, "V4b7"),
                "U",
                self.results[self.at(2, "V4b7")]["U"] + 0.0011 * math.sqrt(KAPPA * 6.0),
                "reads robust",
            ),
        ):
            wrong = {**self.results, key: {**self.results[key], cell: value}}
            with self.subTest(key=key, cell=cell), self.assertRaisesRegex(ValueError, message):
                fts.table(self.listed, wrong, "V4b7")
        near = {
            **self.results,
            self.at(2, "V4b7"): {
                **self.results[self.at(2, "V4b7")],
                "U": self.results[self.at(2, "V4b7")]["U"] + 0.0009 * math.sqrt(KAPPA * 6.0),
            },
        }
        self.assertIn("\n", fts.table(self.listed, near, "V4b7"))

    def test_the_commands_write_the_targets_and_the_table(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            run, admit = search(Path(folder))
            out, err = io.StringIO(), io.StringIO()
            with mock.patch.object(sys, "argv", ["x", "targets", str(run), str(admit), "V4b7"]):
                with redirect_stdout(out), redirect_stderr(err):
                    fts.main()
            self.assertEqual(json.loads(out.getvalue()), self.listed)
            self.assertEqual(err.getvalue(), "16 targets; 1 injections without a peak within 4.0 pixels\n")
            listed, first, second = (Path(folder) / name for name in ("targets.json", "a.json", "b.json"))
            listed.write_text(out.getvalue())
            keys = sorted(self.results)
            first.write_text(json.dumps({k: self.results[k] for k in keys[:7]}))
            second.write_text(json.dumps({k: self.results[k] for k in keys[7:]}))
            out = io.StringIO()
            with mock.patch.object(sys, "argv", ["x", "table", str(listed), "V4b7", str(first), str(second)]):
                with redirect_stdout(out):
                    fts.main()
            self.assertEqual(out.getvalue(), fts.table(self.listed, self.results, "V4b7"))
        for wrong in (
            [],
            ["targets", "a"],
            ["read", "a", "b", "c", "d", "0", "V4b7"],
            ["read", "a", "b", "c", "d", "0", "1", "V4b7"],
            ["table", "a", "V4b7"],
            ["targets", "a", "b", "c", "--ccd", "4"],
        ):
            with mock.patch.object(sys, "argv", ["x", *wrong]), self.assertRaises(SystemExit):
                fts.main()


if __name__ == "__main__":
    unittest.main()
