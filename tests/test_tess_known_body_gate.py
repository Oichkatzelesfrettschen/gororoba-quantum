"""The known-body gate and the score budget on planted bodies, each with a wrong input that must be refused."""

from __future__ import annotations

import contextlib
import csv
import gzip
import io
import itertools
import json
import math
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from typing import cast
from unittest import mock

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "docs/evidence/tess-tglc-star-model"
sys.path[:0] = [str(EVIDENCE), str(EVIDENCE / "known-body-gate")]

import break_even  # noqa: E402
import known_body_scores as kbs  # noqa: E402

from tess.blind_search import huber_kappa, matched_filter, score_images  # noqa: E402
from tess.known_body_gate import EXACT_BODIES, Forced, combined_z, controls_hold, judge, judge_set, sign_flip_p  # noqa: E402
from tess.score_budget import bin_noise, leading_loss, score_budget  # noqa: E402

NULL = np.linspace(-2.0, 2.0, 401)
V = {f"b{i}": 21.0 for i in range(6)} | {f"f{i}": 23.0 for i in range(6)}


def forced(shift: float) -> dict[str, Forced]:
    return {n: Forced(2.0 + 0.1 * int(n[1]) + shift, NULL) for n in V}


def noise(shape: tuple[int, ...]) -> np.ndarray:
    k = np.arange(math.prod(shape), dtype=np.float64)
    u = np.sin(k * 12.9898 + 78.233) * 43758.5453
    return ((u - np.floor(u)) - 0.5).reshape(shape) * math.sqrt(12.0)


def kernel() -> np.ndarray:
    a = np.arange(-2, 3, dtype=np.float64)
    k = np.exp(-(a[None] ** 2 + a[:, None] ** 2) / 1.28)
    return k / k.sum()


def budget(flux: float = 30.0, kept: float = 1.0, drop: int = 0, loud: float = 1.0):
    """A body on a slanted track in white noise, with a chosen loss of signal, of bins or of quiet."""
    k = kernel()
    plain = loud * noise((40, 32, 32))
    track = np.stack([6 + np.arange(40) // 3, 10 + np.arange(40) // 5], 1).astype(float)
    body = plain.copy()
    for t, (x, y) in enumerate(track.astype(int)):
        body[t, y - 2 : y + 3, x - 2 : x + 3] += flux * kept * k
    var = np.full(plain.shape, loud**2)
    var[:drop] = np.nan
    images = []
    for cube in (plain, body):
        f, w = matched_filter(cube, var, k)
        images.append((f, w, score_images(f, w)))
    white = np.full((32, 32), float((k**2).sum()))
    return score_budget(images[0], images[1], white, track, flux, 1.0), images, track


def readmit(ccd: int, folder: Path) -> dict[str, str]:
    """The tables admit_cmd derives from the retained V4 peak tables of one CCD: the tables are split back into the
    core files of the two search passes and admitted again."""
    import blind_search_ccd as engine

    with tempfile.TemporaryDirectory() as d:
        binned, out, made = Path(d) / "binned", Path(d) / "out", Path(d) / "made"
        binned.mkdir()
        (binned / "field.json").write_text(json.dumps({"sector": engine.SECTOR, "camera": engine.CAMERA, "ccd": ccd}))
        # Only the injection tables read the corner of the field, and no injection pass enters here.
        (binned / "bins.json").write_text(json.dumps({"columns": [0], "rows": [0]}))
        for mode in ("forward", "reverse"):
            search = out / f"{engine.search_prefix('stage3', 'V4')}-{mode}"
            search.mkdir(parents=True)
            for prefix, table in (("core", f"peaks-{mode}"), ("shells-core", f"peaks-shells-{mode}")):
                with gzip.open(folder / f"{table}.tsv.gz", "rt") as f:
                    header, *lines = f.read().splitlines()
                for i, j in itertools.product(range(kbs.CORES_PER_SIDE), repeat=2):
                    held = [line for line in lines if line.startswith(f"{i},{j}\t")]
                    (search / f"{prefix}-{i}-{j}.tsv").write_text("\n".join([header, *held]) + "\n")
        with mock.patch.object(engine, "CCD", ccd), contextlib.redirect_stdout(io.StringIO()):
            engine.admit_cmd(binned, out, made, "stage3", "V4")
        return {path.name: path.read_text() for path in made.glob("*.tsv")}


class Budget(unittest.TestCase):
    def test_product_is_the_directly_summed_score(self) -> None:
        b, ((_, _, u0), (_, w1, u1)), track = budget()
        x, y = track.astype(int).T
        t = np.arange(len(track))
        direct = (u1 - u0)[t, y, x].sum() / math.sqrt(huber_kappa() * w1[t, y, x].sum())
        product = b.white * b.coverage * b.variance * b.kept * b.clip / (b.null_width * math.sqrt(huber_kappa()))
        self.assertAlmostEqual(b.score, direct, places=10)
        self.assertAlmostEqual(product, direct, places=10)
        self.assertAlmostEqual(b.kept, 1.0, places=6)

    def test_increase_equals_the_response_only_at_unchanged_weights(self) -> None:
        same = budget()[0]
        self.assertAlmostEqual(same.increase, same.score, places=10)
        one = np.ones((1, 3, 3))
        plain, injected = (1.0 * one, 1.0 * one, 1.0 * one), (3.0 * one, 4.0 * one, 2.0 * one)
        b = score_budget(plain, injected, np.ones((3, 3)), np.array([[1.0, 1.0]]), 1.0, 1.0)
        self.assertAlmostEqual(b.increase, 0.0, places=12)
        self.assertGreater(b.score, 0.4)

    def test_each_planted_fault_is_named(self) -> None:
        good = budget()[0]
        for fault, name in (({"kept": 0.5}, "kept"), ({"drop": 20}, "coverage"), ({"loud": 2.0}, "variance")):
            with self.subTest(name):
                self.assertEqual(leading_loss(good, budget(**fault)[0])[0], name)

    def test_shares_sum_to_the_whole_loss(self) -> None:
        good, bad = budget()[0], budget(kept=0.6, drop=10)[0]
        self.assertAlmostEqual(sum(leading_loss(good, bad)[1].values()), math.log(bad.score / good.score), places=10)

    def test_track_outside_or_without_support_is_refused(self) -> None:
        _, images, track = budget()
        white = np.ones((32, 32))
        with self.assertRaises(ValueError):
            score_budget(images[0], images[1], white, track + 40, 30.0, 1.0)
        with self.assertRaises(ValueError):
            score_budget(images[0], images[0], white, track, 30.0, 1.0)

    def test_a_track_without_support_is_refused_before_any_division(self) -> None:
        _, images, track = budget()
        empty = tuple((f, np.zeros_like(w), u) for f, w, u in images)
        with self.assertRaises(ValueError):
            score_budget(empty[0], empty[1], np.ones((32, 32)), track, 30.0, 1.0)

    def test_bin_noise_ignores_slow_structure_and_empty_bins(self) -> None:
        cube = noise((400, 4, 4)) + np.linspace(0, 50, 400)[:, None, None]
        cube[7] = np.nan
        self.assertAlmostEqual(float(np.median(bin_noise(cube))), 1.0, delta=0.25)


class Gate(unittest.TestCase):
    def test_better_worse_and_undecided(self) -> None:
        base = forced(0.0)
        self.assertEqual(judge(base, forced(0.5), V, set(), set()).verdict, "better")
        self.assertEqual(judge(base, forced(-0.5), V, set(), set()).verdict, "worse")
        self.assertEqual(judge(base, base, V, set(), set()).verdict, "undecided")

    def test_a_louder_null_alone_is_worse(self) -> None:
        loud = {n: Forced(f.score, 2.0 * f.null) for n, f in forced(0.0).items()}
        self.assertEqual(judge(forced(0.0), loud, V, set(), set()).verdict, "worse")

    def test_a_lost_find_outweighs_higher_scores(self) -> None:
        result = judge(forced(0.0), forced(0.5), V, {"b1"}, {"b2"})
        self.assertEqual(result.verdict, "worse")
        self.assertIn("lost blind find: b1", result.reasons)

    def test_a_gain_for_bright_bodies_does_not_hide_a_loss_for_faint_ones(self) -> None:
        up, down = forced(2.0), forced(-0.3)
        after = {n: up[n] if n[0] == "b" else down[n] for n in V}
        self.assertEqual(judge(forced(0.0), after, V, set(), set()).verdict, "worse")

    def test_a_group_too_small_for_the_level_is_named(self) -> None:
        few = {n: f for n, f in forced(0.0).items() if n[0] == "b" or n in ("f0", "f1", "f2", "f3")}
        lower = {n: Forced(f.score - 0.5, NULL) for n, f in few.items()}
        result = judge(few, lower, V, set(), set())
        self.assertEqual(result.untested_groups, ("faint (4)",))
        self.assertEqual(result.verdict, "worse")

    def test_controls_reject_signal_where_no_body_is(self) -> None:
        quiet = [Forced(s, NULL) for s in (-1.0, 0.0, 1.0)]
        self.assertEqual(controls_hold(quiet, quiet), ())
        self.assertEqual(len(controls_hold([Forced(5.0, NULL)] * 3, quiet)), 2)
        self.assertEqual(len(controls_hold([], quiet)), 1)

    def test_one_strong_control_among_eight_is_rejected(self) -> None:
        quiet = [Forced(s, NULL) for s in (-1.0, 0.0, 1.0)]
        mixed = [Forced(5.0, NULL)] + [Forced(0.0, NULL)] * 7
        self.assertLess(abs(combined_z([f.p for f in mixed])), 3.0)
        self.assertEqual(
            controls_hold(mixed, quiet), ("control fails: 1 of the bodies without a usable position reach p 0.0063",)
        )

    def test_a_null_too_small_for_the_level_is_named(self) -> None:
        small = [Forced(0.0, NULL[140:260])] * 8
        self.assertTrue(any("cannot be tested" in reason for reason in controls_hold(small, small)))

    def test_a_new_blind_find_is_better_and_an_unknown_name_is_refused(self) -> None:
        base = forced(0.0)
        self.assertEqual(judge(base, base, V, set(), {"b1"}).verdict, "better")
        self.assertEqual(judge(base, base, V, {"b2"}, {"b1"}).verdict, "worse")
        with self.assertRaises(ValueError):
            judge(base, base, V, set(), {"ghost"})

    def test_sign_flip_counts_patterns(self) -> None:
        self.assertEqual(sign_flip_p([1.0, 2.0, 3.0]), 1 / 8)
        self.assertEqual(sign_flip_p([0.0, 0.0]), 1.0)
        self.assertAlmostEqual(combined_z([0.5, 0.5]), 0.0, places=12)

    def test_unusable_inputs_are_refused(self) -> None:
        with self.assertRaises(ValueError):
            Forced(math.nan, NULL)
        with self.assertRaises(ValueError):
            judge(forced(0.0), {}, V, set(), set())


def planted(gain: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """400 bodies in 10 groups, scattered by 5 percent about a change of gain; the scatter has mean zero."""
    scatter = 0.05 * noise((400,))
    z = 5.0 + noise((20, 20)).ravel()
    return z, z * gain * np.exp(scatter - scatter.mean()), np.arange(400) % 10


def jackknife_error(before: np.ndarray, after: np.ndarray, groups: np.ndarray) -> float:
    """The leave-one-group-out standard error of the mean log ratio, written out apart from paired_change."""
    ratios = [math.log(a / b) for a, b in zip(after, before, strict=True)]
    means = []
    for out in sorted(set(groups.tolist())):
        rest = [r for r, g in zip(ratios, groups, strict=True) if g != out]
        means.append(sum(rest) / len(rest))
    center = sum(means) / len(means)
    return math.sqrt((len(means) - 1) / len(means) * sum((m - center) ** 2 for m in means))


class SetGate(unittest.TestCase):
    def test_better_worse_and_undecided(self) -> None:
        before, after, groups = planted(1.03)
        better = judge_set(before, after, groups)
        self.assertEqual((better.verdict, better.bodies, better.groups), ("better", 400, 10))
        self.assertAlmostEqual(better.mean_log_ratio, math.log(1.03), places=12)
        error = jackknife_error(before, after, groups)
        self.assertAlmostEqual(better.standard_error, error, delta=1e-12)
        self.assertAlmostEqual(better.smallest_visible_ratio, math.exp(1.6448536269514722 * error), delta=1e-12)
        self.assertGreater(better.smallest_visible_ratio, 1.0)
        self.assertLess(better.smallest_visible_ratio, 1.03)
        self.assertEqual(judge_set(after, before, groups).verdict, "worse")
        before, after, groups = planted(1.0)
        none = judge_set(before, after, groups)
        self.assertEqual(none.verdict, "undecided")
        self.assertGreater(none.standard_error, 0.0)

    def test_the_bound_is_the_one_sided_point_of_the_error(self) -> None:
        """A mutant with another multiple of the standard error changes one of the two verdicts."""
        error = jackknife_error(*planted(1.0))
        for multiple, verdict in ((1.6, "undecided"), (1.7, "better")):
            self.assertEqual(judge_set(*planted(math.exp(multiple * error))).verdict, verdict, multiple)

    def test_the_refusals_of_the_paired_change_hold(self) -> None:
        before, after, groups = planted(1.03)
        for bad in (groups % 7, groups.astype(float)):
            with self.assertRaises(ValueError):
                judge_set(before, after, bad)
        with self.assertRaises(ValueError):
            judge_set(before, np.where(groups == 0, 0.0, after), groups)

    def table(
        self, folder: str, name: str, gain: float, extra: tuple[str, ...] = (), groups: int = 10, drop: int = 0
    ) -> Path:
        """A score table of planted bodies; each extra row is name, core, raw z and capped, star z and capped."""
        before, after, core = planted(gain)
        lines = ["name\tcore\traw_z\traw_capped\tstar_z\tstar_capped"]
        lines += [f"b{i}\t{core[i] % groups}\t{before[i]}\t0\t{after[i]}\t0" for i in range(drop, 400)]
        path = Path(folder) / f"{name}.tsv"
        path.write_text("\n".join([*lines, *extra]) + "\n")
        return path

    def run_set(self, before: Path, after: Path, columns: tuple[str, str] = ("star_z", "star_z")) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = kbs.judge_set_cmd(before, after, *columns)
        return code, out.getvalue()

    def test_exit_codes_and_columns(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            base, up = self.table(d, "base", 1.0), self.table(d, "up", 1.03)
            self.assertEqual(self.run_set(base, up)[0], 0)
            code, out = self.run_set(up, base)
            self.assertEqual(code, 1)
            self.assertIn("verdict: worse", out)
            self.assertEqual(self.run_set(base, base)[0], 3)
            self.assertEqual(self.run_set(up, up, ("raw_z", "star_z"))[0], 0)
            self.assertEqual(self.run_set(up, up, ("star_z", "raw_z"))[0], 1)
            code, out = self.run_set(base, up, ("star", "star"))
            self.assertEqual(code, 1)
            self.assertIn("no verdict", out)

    def test_the_command_line_takes_two_tables_or_two_columns(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            base, up = str(self.table(d, "base", 1.0)), str(self.table(d, "up", 1.03))
            for args, code in (([base, up, "--column", "star_z"], 0), ([up, "--columns", "star_z,raw_z"], 1)):
                with mock.patch.object(sys, "argv", ["known_body_scores.py", "judge-set", *args]):
                    with contextlib.redirect_stdout(io.StringIO()):
                        self.assertEqual(kbs.main(), code, args)
            for args in ([base], [base, up, "--columns", "raw_z,star_z"], [base, "--columns", "raw_z"]):
                with mock.patch.object(sys, "argv", ["known_body_scores.py", "judge-set", *args]):
                    with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as refused:
                        kbs.main()
                    self.assertEqual(refused.exception.code, 2, args)

    def scores(self, folder: str, name: str, rows: list[tuple[float, int]]) -> Path:
        """A table of one score column: row i is a star z and its capped flag, in core i modulo 8."""
        lines = [f"b{i}\t{i % 8}\t{z}\t{capped}" for i, (z, capped) in enumerate(rows)]
        path = Path(folder) / f"{name}.tsv"
        path.write_text("\n".join(["name\tcore\tstar_z\tstar_capped", *lines]) + "\n")
        return path

    def test_bodies_that_a_change_loses_read_worse(self) -> None:
        """72 bodies rise from 10 to 12 and one in each core falls to nothing: leaving the fallen out reads better."""
        rises = [(12.0 + 0.01 * (i % 7), 0) for i in range(72)]
        with tempfile.TemporaryDirectory() as d:
            base = self.scores(d, "base", [(10.0, 0)] * 80)
            code, out = self.run_set(base, self.scores(d, "zero", rises + [(0.0, 0)] * 8))
            self.assertEqual(code, 1, out)
            self.assertIn("verdict: worse", out)
            self.assertIn("8 at the floor of 0.1 times the before score (8 with a score not positive)", out)
            mean = out.split("mean ln ratio ")[1].split(",")[0]
            for fallen in (-3.0, 0.0001):
                other = self.run_set(base, self.scores(d, "other", rises + [(fallen, 0)] * 8))[1]
                self.assertEqual(other.split("mean ln ratio ")[1].split(",")[0], mean, fallen)

    def test_losers_that_turn_non_positive_outweigh_a_small_gain(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            base = self.table(d, "base", 1.0, tuple(f"c{i}\t{i % 10}\t9\t0\t9\t0" for i in range(40)))
            up = self.table(d, "up", 1.03, tuple(f"c{i}\t{i % 10}\t9\t0\t-1\t0" for i in range(40)))
            code, out = self.run_set(base, up)
            self.assertEqual(code, 1, out)
            self.assertIn("verdict: worse", out)

    def test_the_before_table_alone_chooses_the_bodies(self) -> None:
        """A body capped or not positive before is left out; one capped after stays with its score."""
        with tempfile.TemporaryDirectory() as d:
            rows = [(10.0, 0)] * 80
            base = self.scores(d, "base", [*rows, (9.0, 1), (0.0, 0)])
            up = self.scores(d, "up", [(10.5 + 0.01 * (i % 7), i % 2) for i in range(80)] + [(0.1, 0), (50.0, 0)])
            code, out = self.run_set(base, up)
            self.assertEqual(code, 0, out)
            self.assertIn("bodies kept 80; left out: 1 with a before score not positive, 1 capped before", out)
            self.assertIn("40 capped after", out)

    def test_tables_that_give_no_verdict(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            base, up = self.table(d, "base", 1.0), self.table(d, "up", 1.03)
            code, out = self.run_set(base, self.table(d, "less", 1.03, drop=1))
            self.assertEqual(code, 1)
            self.assertIn("in one table only 1", out)
            self.assertIn("no verdict", out)
            for wrong in (
                self.table(d, "cores", 1.03, groups=9),
                self.table(d, "twice", 1.03, ("b0\t0\t5\t0\t5\t0",)),
            ):
                code, out = self.run_set(base, wrong)
                self.assertEqual(code, 1, out)
                self.assertNotIn("better", out)
            few = self.table(d, "few", 1.0, groups=7)
            self.assertEqual(self.run_set(few, few)[0], 1)
            self.assertEqual(self.run_set(base, up)[0], 0)

    @pytest.mark.audit
    def test_the_star_model_reads_better_on_the_retained_asteroids(self) -> None:
        """Pins the measured verdicts between raw_z and star_z of asteroid-scores.tsv: the mean ln ratio, its standard
        error, the bodies kept and left out, and those at the floor."""
        table = EVIDENCE / "asteroid-calibration/asteroid-scores.tsv"
        pins = (
            (("raw_z", "star_z"), "better", 0.2990, 0.008766, (3588, 49, 520, 19)),
            (("star_z", "raw_z"), "worse", -0.3354, 0.008582, (3252, 51, 854, 19)),
        )
        for columns, verdict, mean, error, counts in pins:
            pairs = kbs.paired_bodies(table, table, *columns)
            result = judge_set(pairs.z_before, pairs.z_after, pairs.groups)
            self.assertEqual((result.verdict, pairs.one_table), (verdict, 0))
            self.assertEqual((result.bodies, pairs.not_positive, pairs.capped, pairs.floored), counts)
            self.assertAlmostEqual(result.mean_log_ratio, mean, delta=5e-5)
            self.assertAlmostEqual(result.standard_error, error, delta=5e-7)
            self.assertAlmostEqual(
                result.standard_error, jackknife_error(pairs.z_before, pairs.z_after, pairs.groups), delta=1e-12
            )


class BreakEven(unittest.TestCase):
    @pytest.mark.audit
    def test_injected_scores_come_from_the_retained_table(self) -> None:
        s19, s59, s73 = break_even.injected_scores()
        self.assertAlmostEqual(s19, 9.35, delta=0.02)
        self.assertAlmostEqual(s59, 5.90, delta=0.02)
        self.assertAlmostEqual(s73, 2.96, delta=0.02)
        members = break_even.independent_members(break_even.FAMILY_THRESHOLD, break_even.FAMILY_LEVEL)
        self.assertLess(break_even.net_depth(7.95, members, break_even.signal_gain((s19, s59, s73))), 0.0)

    def test_threshold_keeps_the_false_alarm_rate(self) -> None:
        high = break_even.joint_threshold(6.0, 1e7)
        self.assertAlmostEqual(1e7 * math.erfc(high / math.sqrt(2)) / math.erfc(6.0 / math.sqrt(2)), 1.0, places=6)
        self.assertAlmostEqual(break_even.joint_threshold(6.0, 1.0), 6.0, places=6)

    def test_depth_changes_sign_at_the_largest_family(self) -> None:
        gain = break_even.signal_gain(break_even.WD81)
        edge = break_even.largest_family(6.5, gain)
        self.assertAlmostEqual(break_even.net_depth(6.5, edge, gain), 0.0, places=6)
        self.assertGreater(break_even.net_depth(6.5, edge / 10, gain), 0.0)
        self.assertLess(break_even.net_depth(6.5, edge * 10, gain), 0.0)


class Command(unittest.TestCase):
    def store(self, folder: str, name: str, shift: float, lost: float = 0.0, ccd: int | None = None) -> Path:
        """A score file of every body in the table, the usable ones raised by shift and the lost ones by lost."""
        rows = {}
        for i, body in enumerate(kbs.read_bodies()):
            if ccd is not None and body["ccd"] != str(ccd):
                continue
            usable = body["class"] == "usable"
            value = 3.0 + 0.1 * i + shift if usable else lost
            rows[f"body|{body['name']}"] = np.concatenate([[value], NULL])
            if usable:
                rows[f"backward|{body['name']}"] = np.concatenate([[0.0], NULL])
        path = Path(folder) / f"{name}.npz"
        np.savez(path, allow_pickle=False, **rows)
        return path

    def verdict(self, before: Path, after: Path, lost: set[str] | None = None) -> int:
        with contextlib.redirect_stdout(io.StringIO()):
            return kbs.judge_cmd(before, after, lost or set(), set())

    def test_exit_codes(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            base = self.store(d, "base", 0.0)
            self.assertEqual(self.verdict(base, self.store(d, "up", 0.5)), 0)
            self.assertEqual(self.verdict(base, self.store(d, "down", -0.5)), 1)
            self.assertEqual(self.verdict(base, base), 3)
            self.assertEqual(self.verdict(base, base, {"470443 (2007 XV50)"}), 1)
            self.assertEqual(self.verdict(base, self.store(d, "leak", 0.5, lost=1.9)), 1)

    def test_table_classes_follow_the_position_error(self) -> None:
        rows = kbs.read_bodies()
        counts = {
            ccd: [sum(r["class"] == c for r in kbs.bodies_of(ccd)) for c in ("usable", "lost")] for ccd in kbs.CCDS
        }
        self.assertEqual(counts, {3: [10, 8], 4: [10, 2]})
        for r in rows:
            self.assertEqual(r["class"] == "usable", float(r["sigma3_arcsec"]) < 5.0, r["name"])

    def test_a_window_cut_by_the_edge_is_no_score(self) -> None:
        scores = np.zeros((60, 60))
        scores[20, 2] = 9.0
        self.assertTrue(math.isnan(kbs.window_at(scores, 0, 20)))
        self.assertEqual(kbs.window_at(scores, 1, 20), 9.0)
        self.assertEqual(kbs.window_at(scores, 4, 20), 0.0)
        self.assertTrue(math.isnan(kbs.window_at(scores, 60, 60)))
        self.assertTrue(math.isnan(kbs.window_at(np.full((60, 60), np.nan), 30, 30)))

    def partial(self, folder: str, source: Path, drop: str, name: str) -> Path:
        """A copy of a score file without the entries whose key starts with drop."""
        with np.load(source) as data:
            kept = {k: data[k] for k in data.files if not k.startswith(drop)}
        path = Path(folder) / f"{name}.npz"
        np.savez(path, allow_pickle=False, **kept)
        return path

    def test_runs_that_cover_other_bodies_or_controls_give_no_verdict(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            base, up = self.store(d, "base", 0.0), self.store(d, "up", 0.5)
            body = next(b["name"] for b in kbs.read_bodies() if b["class"] == "usable")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                dropped = kbs.judge_cmd(base, self.partial(d, up, f"body|{body}", "dropped"), set(), set())
            self.assertEqual(dropped, 1)
            self.assertIn(f"scored in one run only (usable): {body}", out.getvalue())
            self.assertIn("better", out.getvalue())
            self.assertEqual(self.verdict(self.partial(d, base, f"body|{body}", "less"), up), 1)
            self.assertEqual(self.verdict(self.partial(d, base, f"backward|{body}", "old"), up), 1)
            self.assertEqual(self.verdict(base, self.partial(d, up, f"backward|{body}", "new")), 1)
            self.assertEqual(self.verdict(base, up), 0)

    def test_a_blind_find_outside_the_scored_bodies_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            base, up = self.store(d, "base", 0.0), self.store(d, "up", 0.5)
            self.assertEqual(self.verdict(base, up, {"ghost"}), 1)
            self.assertEqual(self.verdict(base, up), 0)

    def test_failed_controls_of_the_before_run_stop_the_comparison(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(self.verdict(self.store(d, "leak", 0.0, lost=1.9), self.store(d, "up", 0.5)), 1)

    def test_each_skip_has_its_own_reason(self) -> None:
        self.assertEqual(kbs.skip_reason(math.nan, 500, 0, 20, 60), "the window crosses the edge of the core")
        self.assertEqual(kbs.skip_reason(math.nan, 50, 59, 20, 60), "the window crosses the edge of the core")
        self.assertEqual(kbs.skip_reason(math.nan, 500, 30, 30, 60), "no finite score in the window")
        self.assertEqual(kbs.skip_reason(1.0, 50, 30, 30, 60), "fewer than 100 null places")
        with self.assertRaises(ValueError):
            kbs.skip_reason(1.0, 500, 30, 30, 60)

    def test_peak_is_read_at_the_body_and_left_out_of_the_null(self) -> None:
        scores = np.zeros((60, 60))
        scores[21, 31] = 9.0
        peak, null = kbs.body_and_null(scores, 30, 20)
        self.assertEqual(peak, 9.0)
        self.assertEqual(float(null.max()), 0.0)
        self.assertEqual(kbs.body_and_null(scores, 10, 50)[0], 0.0)
        self.assertTrue(math.isnan(kbs.body_and_null(scores, 62, 20)[0]))


def peak_table(folder: str, name: str, rows: list[tuple[str, float, float, float]], statistic: str = "snr") -> Path:
    """A peak table of (core, value, column, row) rows on one statistic."""
    path = Path(folder) / f"{name}.tsv"
    text = "core\trank\tstatistic\tvalue\tcolumn\trow\n"
    text += "".join(f"{core}\t1\t{statistic}\t{value}\t{column}\t{row}\n" for core, value, column, row in rows)
    path.write_text(text)
    return path


class Peaks(unittest.TestCase):
    """Finds read from planted peak tables about the bright body of CCD 3, with a reversed maximum of 7."""

    NAME = "470443 (2007 XV50)"

    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name
        body = next(b for b in kbs.read_bodies() if b["name"] == self.NAME)
        self.column, self.row = float(body["column"]), float(body["row"])
        self.core = kbs.core_of(self.column, self.row)
        self.reverse = peak_table(self.folder, "reverse", [(self.core, 7.0, 1.0, 1.0)])

    def tables(self, name: str, value: float, offset: float, core: str | None = None) -> tuple[str, Path, Path]:
        core = core or self.core
        forward = peak_table(self.folder, name, [(core, value, self.column + offset, self.row)])
        reverse = peak_table(self.folder, f"{name}-reverse", [(core, 7.0, 1.0, 1.0)])
        return "3", forward, reverse

    def finds(self, value: float, offset: float) -> set[str]:
        _, forward, reverse = self.tables("forward", value, offset)
        return kbs.peak_finds(3, forward, reverse).found

    def test_a_find_needs_a_peak_above_the_threshold_within_two_pixels(self) -> None:
        self.assertEqual(self.finds(7.1, 1.9), {self.NAME})
        self.assertEqual(self.finds(7.1, 2.1), set())
        self.assertEqual(self.finds(7.0, 0.0), set())

    def test_the_radius_is_euclidean_and_closed_at_two_pixels(self) -> None:
        def found(dx: float, dy: float) -> set[str]:
            forward = peak_table(self.folder, "forward", [(self.core, 9.0, self.column + dx, self.row + dy)])
            return kbs.peak_finds(3, forward, self.reverse).found

        self.assertEqual(found(1.4, 1.4), {self.NAME})
        self.assertEqual(found(1.5, 1.5), set())
        self.assertEqual(math.hypot((self.column + 2.0) - self.column, 0.0), 2.0)
        self.assertEqual(found(2.0, 0.0), {self.NAME})
        self.assertEqual(found(2.000001, 0.0), set())

    def test_the_threshold_is_the_largest_reversed_value(self) -> None:
        for values in ((3.0, 7.0), (7.0, 3.0)):
            reverse = peak_table(self.folder, "reverse2", [(self.core, v, 1.0, 1.0) for v in values])
            for value, found in ((5.0, set()), (7.1, {self.NAME})):
                forward = peak_table(self.folder, "forward", [(self.core, value, self.column, self.row)])
                finds = kbs.peak_finds(3, forward, reverse)
                self.assertEqual((finds.threshold, finds.found), (7.0, found))

    def test_tables_of_the_robust_statistic_alone_are_read(self) -> None:
        forward = peak_table(self.folder, "forward", [(self.core, 9.0, self.column, self.row)], "robust")
        reverse = peak_table(self.folder, "reverse", [(self.core, 7.0, 1.0, 1.0)], "robust")
        finds = kbs.peak_finds(3, forward, reverse)
        self.assertEqual((finds.statistic, finds.threshold, finds.found), ("robust", 7.0, {self.NAME}))

    def test_exchanged_directions_find_nothing(self) -> None:
        _, forward, reverse = self.tables("forward", 9.0, 0.0)
        self.assertEqual(kbs.peak_finds(3, forward, reverse).found, {self.NAME})
        self.assertEqual(kbs.peak_finds(3, reverse, forward).found, set())

    def test_directions_that_cover_other_cores_are_refused(self) -> None:
        forward = peak_table(self.folder, "forward", [(self.core, 9.0, self.column, self.row), ("0,0", 3.0, 1.0, 1.0)])
        with self.assertRaises(ValueError):
            kbs.peak_finds(3, forward, self.reverse)

    def test_a_table_of_one_ccd_finds_no_body_of_the_other(self) -> None:
        _, forward, reverse = self.tables("forward", 9.0, 0.0)
        found = kbs.peak_finds(4, forward, reverse)
        self.assertNotIn(self.NAME, found.covered | found.found)

    def test_a_search_folder_reads_its_core_files_and_no_shell_file(self) -> None:
        search = Path(self.folder) / "search3-forward"
        search.mkdir()
        _, forward, _ = self.tables("forward", 9.0, 0.0)
        (search / "core-0-0.tsv").write_text(forward.read_text())
        (search / "shells-core-0-0.tsv").write_text("not a table\n")
        self.assertEqual(kbs.peak_finds(3, search, self.reverse).found, {self.NAME})

    def judge(self, before: tuple[str, Path, Path], after: tuple[str, Path, Path]) -> tuple[int, str]:
        command = Command()
        base, up = command.store(self.folder, "base", 0.0), command.store(self.folder, "up", 0.5)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            status = kbs.judge_cmd(base, up, set(), set(), [before], [after])
        return status, out.getvalue()

    def test_a_lost_find_is_worse(self) -> None:
        status, text = self.judge(self.tables("had", 9.0, 0.0), self.tables("lost", 9.0, 5.0))
        self.assertEqual(status, 1)
        self.assertIn(f"lost blind find: {self.NAME}", text)

    def test_a_find_of_both_runs_is_no_loss(self) -> None:
        status, text = self.judge(self.tables("had", 9.0, 0.0), self.tables("kept", 9.0, 1.0))
        self.assertEqual(status, 0)
        self.assertNotIn("lost blind find", text)
        self.assertIn(f"found in the after run: {self.NAME}", text)

    def test_an_uncovered_core_is_a_skip_and_never_a_miss(self) -> None:
        _, covered = self.judge(self.tables("had", 9.0, 0.0), self.tables("there", 9.0, 0.0))
        self.assertIn(f"found in the after run: {self.NAME}", covered)
        status, text = self.judge(self.tables("had", 9.0, 0.0), self.tables("elsewhere", 9.0, 0.0, core="0,0"))
        self.assertEqual(status, 0)
        self.assertNotIn("lost blind find", text)
        self.assertIn("skipped, core not covered by both runs:", text)
        self.assertIn(self.NAME, text.split("skipped, core not covered by both runs:")[1].splitlines()[0])

    def test_the_cores_are_those_of_the_search(self) -> None:
        import blind_search_ccd
        import known_bodies_ccd

        self.assertEqual(kbs.CORE, blind_search_ccd.CORE)
        self.assertEqual((kbs.FIRST_COLUMN, kbs.FIRST_ROW), (known_bodies_ccd.COLUMNS[0], known_bodies_ccd.ROWS[0]))

    def test_core_of_labels_a_place_as_the_search_does(self) -> None:
        import in_grid_forced_scores as fs
        import known_bodies_ccd

        (c0, c1), (r0, r1) = known_bodies_ccd.COLUMNS, known_bodies_ccd.ROWS
        nx, ny, size = c1 - c0 + 1, r1 - r0 + 1, kbs.CORE
        xs, ys = ([-1, 0, 1, size - 1, size, n - size - 1, n - size, n - 2, n - 1, n] for n in (nx, ny))
        for x, y in itertools.product(xs, ys):
            i, j = fs.core_of(x, y, nx, ny)
            self.assertEqual(kbs.core_of(x + c0, y + r0), f"{i},{j}", (x, y))

    @pytest.mark.audit
    def test_retained_tables_give_the_retained_recoveries(self) -> None:
        for ccd, folder in (
            (3, "blind-s19-ccd3/V4"),
            (3, "blind-s19-ccd3/V2k30"),
            (4, "blind-s19-ccd-stage3"),
            (4, "blind-s19-ccd4/V4"),
        ):
            tables = [EVIDENCE / folder / f"peaks-{d}.tsv.gz" for d in ("forward", "reverse")]
            found = kbs.peak_finds(ccd, *tables).found
            with (EVIDENCE / folder / "known-bodies-recovered.tsv").open(newline="") as f:
                retained = {r["name"] for r in csv.DictReader(f, delimiter="\t") if r["above_R"] == "True"}
            # 2018 PO175 was listed after these tables named their recoveries, and both searches of its CCD hold it.
            retained |= set(kbs.added_elements()) if ccd == 3 else set()
            self.assertEqual(found, retained & {b["name"] for b in kbs.bodies_of(ccd) if b["class"] == "usable"})
        for ccd, folder in ((3, "blind-s19-ccd3/V4"), (4, "blind-s19-ccd4/V4")):
            made = readmit(ccd, EVIDENCE / folder)
            for name in ("known-bodies-recovered.tsv", "thresholds.tsv", "admission.tsv"):
                with self.subTest(folder=folder, table=name):
                    self.assertEqual(made[name], (EVIDENCE / folder / name).read_text())


class Ccds(unittest.TestCase):
    def test_each_ccd_has_its_bodies_and_its_retained_seed(self) -> None:
        self.assertEqual(kbs.null_seed_name(3), "CCD3_NULL_TRACK_SEED")
        self.assertEqual(kbs.null_seed_name(4), "NULL_TRACK_SEED")
        with self.assertRaises(ValueError):
            kbs.null_seed_name(2)
        self.assertEqual(len(kbs.bodies_of(3)) + len(kbs.bodies_of(4)), len(kbs.read_bodies()))

    def scored(self, number: int) -> tuple[list[int], list[int], set[str]]:
        """score_cmd with a planted scorer: the CCD it selects, the seeds it passes and the bodies it stores."""
        import blind_search_ccd

        selected: list[int] = []
        seeds: list[int] = []
        engine = SimpleNamespace(
            set_ccd=selected.append,
            CORE=256,
            MARGIN_COLUMNS=0,
            MARGIN_ROWS=0,
            CCD3_NULL_TRACK_SEED=blind_search_ccd.CCD3_NULL_TRACK_SEED,
            NULL_TRACK_SEED=blind_search_ccd.NULL_TRACK_SEED,
        )

        class Scorer:
            def __init__(self, *args: object) -> None:
                seeds.append(cast(int, args[4]))

            def map(self, shifts: np.ndarray) -> np.ndarray:
                return np.sin(np.arange(256.0 * 256.0)).reshape(256, 256)

            def release(self) -> None:
                pass

        orbit = dict.fromkeys(kbs.ELEMENTS, 0.0)
        fake = SimpleNamespace(
            _ccd=lambda: engine,
            field=lambda workdir: {"nx": 2048, "ny": 2048, "c0": 45, "r0": 1},
            census=SimpleNamespace(load_bodies=lambda n: [{"name": b["name"], **orbit} for b in kbs.bodies_of(n)]),
            anchor_core=lambda *a: (0, 0),
            anchor_pixel=lambda *a: (100, 100),
            core_job=lambda job: {"bodies": {job[3][0][0]: {"exact": np.zeros((4, 2))}}, "shifts": None},
            CoreScorer=Scorer,
        )
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(sys.modules, {"in_grid_forced_scores": fake}):
            out = Path(d) / "scores.npz"
            with contextlib.redirect_stdout(io.StringIO()):
                kbs.score_cmd(Path(d), out, "V4", [], number=number)
            with np.load(out) as data:
                names = {key.split("|", 1)[1] for key in data.files}
        return selected, seeds, names

    def test_score_runs_the_named_ccd(self) -> None:
        import blind_search_ccd

        for number, seed in ((3, blind_search_ccd.CCD3_NULL_TRACK_SEED), (4, blind_search_ccd.NULL_TRACK_SEED)):
            selected, seeds, names = self.scored(number)
            self.assertEqual(selected, [number])
            self.assertEqual(set(seeds), {seed})
            self.assertEqual(names, {b["name"] for b in kbs.bodies_of(number)})

    def test_score_files_of_two_ccds_join_and_a_repeated_body_is_refused(self) -> None:
        command = Command()
        with tempfile.TemporaryDirectory() as d:
            base = [command.store(d, f"base{n}", 0.0, ccd=n) for n in kbs.CCDS]
            up = [command.store(d, f"up{n}", 0.5, ccd=n) for n in kbs.CCDS]
            self.assertEqual(
                sorted(kbs.load(*base)["usable"]),
                sorted(b["name"] for b in kbs.read_bodies() if b["class"] == "usable"),
            )
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(kbs.judge_cmd(base, up, set(), set()), 0)
                self.assertEqual(kbs.judge_cmd(base, up[:1], set(), set()), 1)
                self.assertEqual(kbs.judge_cmd([base[0], base[0]], up, set(), set()), 1)
            self.assertIn("scored in one run only (usable)", out.getvalue())
            self.assertIn("two score files of one run hold", out.getvalue())

    def test_a_body_split_over_two_score_files_is_refused(self) -> None:
        command = Command()
        name = "470443 (2007 XV50)"
        with tempfile.TemporaryDirectory() as d:
            whole = command.store(d, "whole", 0.0, ccd=3)
            with np.load(whole) as data:
                rows = {key: data[key] for key in data.files}
            first, second = Path(d) / "first.npz", Path(d) / "second.npz"
            np.savez(second, allow_pickle=False, **{f"backward|{name}": rows.pop(f"backward|{name}")})
            np.savez(first, allow_pickle=False, **rows)
            with self.assertRaisesRegex(ValueError, "two score files of one run hold"):
                kbs.load(first, second)

    def test_a_body_of_one_side_stays_out_of_the_printed_verdict(self) -> None:
        command = Command()
        name = "470443 (2007 XV50)"
        total = sum(b["class"] == "usable" for b in kbs.read_bodies())
        with tempfile.TemporaryDirectory() as d:
            base, up = command.store(d, "base", 0.0), command.store(d, "up", 0.5)
            partial = command.partial(d, up, f"body|{name}", "partial")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(kbs.judge_cmd(base, partial, set(), set()), 1)
            self.assertRegex(out.getvalue(), rf"mean change in z \(bodies\): all \S+ \({total - 1}\),")

    def test_the_sign_flip_test_equals_an_enumeration_of_the_signs(self) -> None:
        mixed = [3.0, -3.0, 0.0, 1.5, 1.5, -2.0, 5.0, -0.5, 4.0, 1.0]
        for n in range(1, 11):
            for d in (mixed[:n], [-x for x in mixed[:n]], [1.0] * n):
                patterns = itertools.product((1, -1), repeat=n)
                signed = [sum(s * x for s, x in zip(signs, d, strict=True)) for signs in patterns]
                self.assertEqual(sign_flip_p(d), sum(v >= sum(d) for v in signed) / 2**n, d)

    def test_the_sign_flip_test_is_exact_up_to_its_bound(self) -> None:
        self.assertEqual(EXACT_BODIES, 24)
        self.assertEqual(sign_flip_p(np.ones(18)), 2.0**-18)
        with self.assertRaises(ValueError):
            sign_flip_p(np.ones(25))

    def test_the_selection_rule_holds_each_cut(self) -> None:
        import make_bodies

        def body(name: str, **cut: str) -> dict[str, str]:
            row = {"name": name, "V": "21.9", "delta_au": "29.9", "on_science_pixels": "true"}
            return row | {"column": "100", "row": "200"} | cut

        rows = [
            body("inside"),
            body("faint", V="22.0"),
            body("far", delta_au="30.0"),
            body("off", on_science_pixels="false"),
            body("lost"),
            body("edge"),
            body("no ra"),
            body("no dec"),
            body("forced", V="25.0", delta_au="40.0", on_science_pixels="false"),
        ]
        errors = {r["name"]: ("1", "1") for r in rows}
        errors |= {"lost": ("1", "5.0"), "edge": ("4.99", "1"), "no ra": ("n.a.", "1"), "no dec": ("1", "n.a.")}
        forced = [{"name": "forced", "ccd": "3"}]
        text, left_out = make_bodies.select(forced, {3: {r["name"]: r for r in rows}}, errors)
        classes = [tuple(line.split("\t")[:2]) for line in text.splitlines()[1:]]
        self.assertEqual(classes, [("forced", "usable"), ("inside", "usable"), ("lost", "lost"), ("edge", "usable")])
        self.assertEqual(left_out, ["no ra", "no dec"])

    def test_a_second_source_classes_only_a_body_without_a_jpl_estimate(self) -> None:
        import make_bodies

        row = {"V": "21.9", "delta_au": "29.9", "on_science_pixels": "true", "column": "100", "row": "200"}
        rows = {name: row | {"name": name} for name in ("near", "limit", "jpl", "neither")}
        errors = {"near": ("n.a.", "n.a."), "limit": ("n.a.", "n.a."), "jpl": ("9", "9"), "neither": ("n.a.", "n.a.")}
        second = {"near": 4.99, "limit": 5.0, "jpl": 0.1}
        text, left_out = make_bodies.select([], {4: rows}, errors, second)
        classes = [tuple(line.split("\t")[:2]) for line in text.splitlines()[1:]]
        self.assertEqual(classes, [("near", "usable"), ("limit", "lost"), ("jpl", "lost")])
        self.assertEqual(left_out, ["neither"])

    def test_the_mpc_table_holds_the_largest_axis_of_the_sector(self) -> None:
        with (EVIDENCE / "known-body-gate/mpc-uncertainty.tsv").open(newline="") as f:
            (held,) = csv.DictReader(f, delimiter="\t")
        self.assertEqual(float(held["sigma3_arcsec"]), max(float(held[k]) for k in ("start", "middle", "end")))
        (body,) = (b for b in kbs.read_bodies() if b["name"] == held["name"])
        self.assertEqual(body["class"], "usable")

    @pytest.mark.audit
    def test_the_mpc_record_gives_the_stored_uncertainty(self) -> None:
        import mpc_uncertainty

        computed = mpc_uncertainty.table(*mpc_uncertainty.axes())
        self.assertTrue(mpc_uncertainty.agrees(mpc_uncertainty.RESULT.read_text(), computed), computed)
        self.assertFalse(mpc_uncertainty.agrees(computed.replace("0.394", "0.494"), computed))
        with self.assertRaisesRegex(ValueError, "from the Horizons place"):
            mpc_uncertainty.check_frame(mpc_uncertainty.RECORD, dict.fromkeys(mpc_uncertainty.EPOCHS, (0.0, 0.0)))
        _, orbit, state, sigma, covariance = mpc_uncertainty.read_record(mpc_uncertainty.RECORD)
        turn = np.kron(np.eye(2), mpc_uncertainty.to_ecliptic(orbit))
        for turned in (turn @ covariance @ turn.T, turn.T @ covariance @ turn):
            with self.assertRaisesRegex(ValueError, "times the listed ones"):
                mpc_uncertainty.check_covariance(orbit, state, sigma, turned)

    @pytest.mark.audit
    def test_the_body_table_follows_its_generator(self) -> None:
        import make_bodies

        text, left_out = make_bodies.body_table()
        self.assertEqual(text, kbs.BODIES.read_text())
        self.assertEqual(left_out, [])


if __name__ == "__main__":
    unittest.main()
