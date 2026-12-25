"""The known-body gate and the score budget on planted bodies, each with a wrong input that must be refused."""

from __future__ import annotations

import contextlib
import io
import math
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "docs/evidence/tess-tglc-star-model"
sys.path[:0] = [str(EVIDENCE), str(EVIDENCE / "known-body-gate")]

import break_even  # noqa: E402
import known_body_scores as kbs  # noqa: E402

from tess.blind_search import huber_kappa, matched_filter, score_images  # noqa: E402
from tess.known_body_gate import Forced, combined_z, controls_hold, judge, sign_flip_p  # noqa: E402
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


class BreakEven(unittest.TestCase):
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
    def store(self, folder: str, name: str, shift: float, lost: float = 0.0) -> Path:
        """A score file of every body in the table, the usable ones raised by shift and the lost ones by lost."""
        rows = {}
        for i, body in enumerate(kbs.read_bodies()):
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
        self.assertEqual([sum(r["class"] == c for r in rows) for c in ("usable", "lost")], [9, 8])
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


if __name__ == "__main__":
    unittest.main()
