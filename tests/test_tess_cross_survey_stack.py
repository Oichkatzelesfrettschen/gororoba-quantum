"""Cross-survey stack: the joint sums, consistency, Bayes factor, level, gather, retained tables and --check."""

from __future__ import annotations

import io
import math
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import numpy as np
from scipy.integrate import quad

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model/cross-survey-stack"))
import cross_survey_stack as css  # noqa: E402

TABLES = css.HERE / "tables"
COMMANDS = {
    "controls.tsv": ("controls", "{dir}"),
    "ab309.tsv": ("combine", "{dir}/ab309-inputs.tsv", "{dir}/ab309.tsv"),
    "ab309-tess.tsv": ("combine", "{dir}/ab309-tess-inputs.tsv", "{dir}/ab309-tess.tsv"),
    "need.tsv": ("need", "{dir}"),
}
# Two surveys by hand: N, D and scale.
N = (6.0, 8.0)
D = (4.0, 16.0)
C = (1.0, 0.5)


def run(directory: Path, name: str, *flags: str) -> int:
    args = [a.format(dir=directory) for a in COMMANDS[name]]
    with redirect_stdout(io.StringIO()):
        return css.main([*args, *flags])


class Joint(unittest.TestCase):
    def test_sums_by_hand(self) -> None:
        found = css.joint(N, D, C)
        self.assertAlmostEqual(float(found.n), 6 + 0.5 * 8)
        self.assertAlmostEqual(float(found.d), 4 + 0.25 * 16)
        self.assertAlmostEqual(float(found.z), 10 / math.sqrt(8))
        self.assertAlmostEqual(float(found.flux), 10 / 8)
        self.assertAlmostEqual(float(found.flux_error), 1 / math.sqrt(8))

    def test_q_is_the_split_of_the_evidence_and_the_weighted_residual(self) -> None:
        q, dof, p = css.consistency(N, D, C)
        total = css.joint(N, D, C)
        own = sum(n**2 / d for n, d in zip(N, D, strict=True))
        residual = sum((n / d - c * float(total.flux)) ** 2 * d for n, d, c in zip(N, D, C, strict=True))
        self.assertAlmostEqual(float(q), own - float(total.z) ** 2)
        self.assertAlmostEqual(float(q), residual)
        self.assertEqual(int(dof), 1)
        self.assertAlmostEqual(float(p), math.erfc(math.sqrt(float(q) / 2)))

    def test_consistent_fluxes_give_zero(self) -> None:
        flux, scales, d = 0.7, (1.0, 0.4, 2.0), (3.0, 11.0, 0.5)
        n = [c * flux * di for c, di in zip(scales, d, strict=True)]
        q, dof, p = css.consistency(n, d, scales)
        self.assertAlmostEqual(float(q), 0.0, places=12)
        self.assertEqual(int(dof), 2)
        self.assertAlmostEqual(float(p), 1.0, places=5)

    def test_an_empty_survey_carries_no_degree_of_freedom(self) -> None:
        q, dof, _ = css.consistency((*N, 0.0), (*D, 0.0), (*C, 1.0))
        self.assertEqual(int(dof), 1)
        self.assertAlmostEqual(float(q), float(css.consistency(N, D, C)[0]))
        _, dof, p = css.consistency((3.0,), (1.0,), (1.0,))
        self.assertEqual((int(dof), float(p)), (0, 1.0))

    def test_a_family_broadcasts_one_survey_over_members(self) -> None:
        sharp_n, sharp_d = np.array([1.0, 8.0, -2.0]), np.array([16.0, 16.0, 9.0])
        found = css.joint((6.0, sharp_n), (4.0, sharp_d), C)
        q = css.consistency((6.0, sharp_n), (4.0, sharp_d), C)[0]
        for k in range(3):
            one = css.joint((6.0, sharp_n[k]), (4.0, sharp_d[k]), C)
            self.assertAlmostEqual(float(found.z[k]), float(one.z))
            self.assertAlmostEqual(float(q[k]), float(css.consistency((6.0, sharp_n[k]), (4.0, sharp_d[k]), C)[0]))

    def test_mismatched_counts_are_refused(self) -> None:
        with self.assertRaises(ValueError):
            css.joint(N, D, (1.0,))
        with self.assertRaises(ValueError):
            css.joint(N, (*D, 1.0), C)


class Bayes(unittest.TestCase):
    def test_against_the_integral_over_the_prior(self) -> None:
        for n, d, tau in ((10.0, 8.0, 1.25), (-3.0, 5.0, 0.4), (30.0, 40.0, 2.0), (0.2, 0.1, 5.0)):

            def integrand(f: float, n: float = n, d: float = d, tau: float = tau) -> float:
                prior = 2 / (tau * math.sqrt(2 * math.pi)) * math.exp(-(f**2) / (2 * tau**2))
                return prior * math.exp(f * n - f**2 * d / 2)

            value, _ = quad(integrand, 0, math.inf, epsabs=0, epsrel=1e-10)
            self.assertAlmostEqual(math.exp(float(css.ln_bayes(n, d, tau))) / value, 1.0, delta=1e-6)

    def test_a_prior_without_width_is_refused(self) -> None:
        with self.assertRaises(ValueError):
            css.ln_bayes(1.0, 1.0, 0.0)


class Scan(unittest.TestCase):
    def test_the_bound_is_met_by_proportional_scales(self) -> None:
        n, d = (6.0, 8.0), (4.0, 16.0)
        family = [(1.0, 0.0), (1.5, 0.5), (1.0, 1.0)]
        best, k, bound = css.scale_scan(n, d, family)
        self.assertEqual(k, 1)
        self.assertAlmostEqual(bound, math.sqrt(9 + 4))
        self.assertAlmostEqual(best, bound)
        best, k, bound = css.scale_scan(n, d, [(1.0, 0.0), (0.0, 1.0)])
        self.assertEqual(k, 0)
        self.assertLess(best, bound)


class Level(unittest.TestCase):
    def test_counts_every_pairing_and_returns_the_bound(self) -> None:
        first = (np.array([0.0, 2.0, 4.0]), 4.0)
        second = (np.array([1.0, 3.0]), np.array([1.0, 1.0]))
        scales = (1.0, 2.0)
        values = [
            (a + 2 * b) / math.sqrt(4 + 4 * 1) for a in (0.0, 2.0, 4.0) for b in (1.0, 3.0)
        ]  # six pairings, sorted: 2, 4, 6, 6, 8, 10 over sqrt 8
        observed = sorted(values)[2]
        found, bound = css.level(observed, (first, second), scales)
        self.assertAlmostEqual(found, (4 + 1) / (6 + 1))
        self.assertEqual(bound, 3)
        self.assertAlmostEqual(css.level(100.0, (first, second), scales)[0], 1 / 7)
        with self.assertRaises(ValueError):
            css.level(1.0, (first,), scales)

    def test_family_maxima_of_paired_translates(self) -> None:
        n, d = (2.0, np.array([0.0, 6.0])), (4.0, 4.0)
        control_n = (np.array([[0.0], [2.0], [9.0]]), np.array([[0.0, 1.0], [1.0, 6.0], [0.0, 0.0]]))
        control_d = (4.0, 4.0)
        observed, found = css.family_level(n, d, control_n, control_d, (1.0, 1.0))
        self.assertAlmostEqual(observed, 8 / math.sqrt(8))
        # The maxima of the three translates are 1, 8 and 9 over sqrt 8; the tie with the observed value counts.
        self.assertAlmostEqual(found, (2 + 1) / (3 + 1))


def track(time: float) -> tuple[float, float]:
    return 10.0 + 3.0 * time, 20.0 - 2.0 * time


def noiseless_frame(flux: float, time: float, variance: float | np.ndarray, shift: float = 0.0) -> css.Frame:
    matrix = np.array([[0.4, 0.1], [-0.05, 0.5]])
    offset = np.array([4.2 + shift, 3.6])
    x, y = matrix @ np.asarray(track(time)) + offset
    rows, cols = np.mgrid[:24, :24]
    psf = np.exp(-((cols - x) ** 2 + (rows - y) ** 2) / (2 * 0.9**2)) / (2 * math.pi * 0.9**2)
    return css.Frame(flux * psf, variance, matrix, offset, 0.9, time)


class Gather(unittest.TestCase):
    def test_the_stamp_is_the_disk_of_three_sigma(self) -> None:
        found = css.stamp((20, 20), (10.0, 8.0), 1.0)
        if found is None:
            self.fail("a stamp inside the image is None")
        rows, cols, w = found
        self.assertEqual(len(w), 29)
        self.assertEqual((int(cols.min()), int(cols.max()), int(rows.min()), int(rows.max())), (7, 13, 5, 11))
        self.assertAlmostEqual(float(w.max()), 1 / (2 * math.pi))
        self.assertAlmostEqual(float(w.min()), math.exp(-4.5) / (2 * math.pi))

    def test_returns_the_injected_flux_on_noiseless_frames(self) -> None:
        ramp = 0.5 + np.arange(576.0).reshape(24, 24) / 100
        frames = [noiseless_frame(2.5, 0.0, 1.0), noiseless_frame(2.5, 1.0, ramp)]
        n, d = css.gather(frames, track)
        self.assertAlmostEqual(n / d, 2.5, places=12)
        alone = css.gather(frames[:1], track)
        both = css.gather([frames[0], noiseless_frame(2.5, 1.0, 4.0)], track)
        later = css.gather([noiseless_frame(2.5, 1.0, 1.0)], track)
        self.assertAlmostEqual(both[1], alone[1] + later[1] / 4)

    def test_a_stamp_off_the_image_gives_nothing(self) -> None:
        for shift in (-9.0, -40.0, 40.0):
            self.assertEqual(css.gather([noiseless_frame(2.5, 0.0, 1.0, shift)], track), (0.0, 0.0))
        # One pixel past each edge; the same stamps one pixel inward lie on the image.
        for center in ((2.0, 10.0), (17.0, 10.0), (10.0, 2.0), (10.0, 17.0)):
            self.assertIsNone(css.stamp((20, 20), center, 1.0))
        for center in ((3.0, 10.0), (16.0, 10.0), (10.0, 3.0), (10.0, 16.0)):
            self.assertIsNotNone(css.stamp((20, 20), center, 1.0))

    def test_the_matrix_product_of_the_world_equals_gather(self) -> None:
        a, _ = css.surveys(np.random.SeedSequence(css.null_seed()))
        survey = a._replace(times=a.times[:5])
        stamps = css.world_stamps(survey)
        weights = np.concatenate([s[2] for s in stamps])
        noise = np.sin(np.arange(len(weights), dtype=np.float64))
        flux, variance = 0.3, 0.25
        frames, start = [], 0
        for time, (rows, cols, w) in zip(survey.times, stamps, strict=True):
            image = np.zeros((survey.window, survey.window))
            image[rows, cols] = flux * w + math.sqrt(variance) * noise[start : start + len(w)]
            start += len(w)
            frames.append(css.world_frame(survey, float(time), image, variance))
        n, d = css.gather(frames, css.linear_track)
        found_n, found_d = css.draw(noise[None, :], weights, flux, variance)
        self.assertAlmostEqual(d, found_d)
        self.assertAlmostEqual(n, float(found_n[0]))


class Retained(unittest.TestCase):
    def test_every_table_equals_its_recomputation_and_check_sees_a_changed_cell(self) -> None:
        for name in COMMANDS:
            with self.subTest(name), tempfile.TemporaryDirectory() as temporary:
                copy = Path(temporary) / "tables"
                shutil.copytree(TABLES, copy)
                self.assertEqual(run(copy, name, "--check"), 0)
                text = (copy / name).read_text()
                head, last = text.rstrip("\n").rsplit("\t", 1)
                (copy / name).write_text(f"{head}\t{last}1\n")
                self.assertEqual(run(copy, name, "--check"), 1)
                self.assertEqual((copy / name).read_text(), f"{head}\t{last}1\n")
                (copy / name).unlink()
                self.assertEqual(run(copy, name, "--check"), 1)
                self.assertEqual(run(copy, name), 0)
                self.assertEqual((copy / name).read_text(), text)

    def test_no_registered_prediction_fails(self) -> None:
        lines = (TABLES / "controls.tsv").read_text().splitlines()[1:]
        outcomes = [line.split("\t")[-1] for line in lines]
        self.assertEqual((outcomes.count("holds"), outcomes.count("fails")), (10, 0))

    def test_rows_of_n_and_d_equal_rows_of_flux_and_sigma(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            a, b = Path(temporary) / "a.tsv", Path(temporary) / "b.tsv"
            a.write_text("survey\tflux\tsigma\tscale\nx\t1.5\t0.5\t1\ny\t0.5\t0.25\t0.5\n")
            b.write_text("survey\tN\tD\tscale\nx\t6\t4\t1\ny\t8\t16\t0.5\n")
            self.assertEqual(css.combine_table(a), css.combine_table(b))
            table = dict(line.split("\t") for line in css.combine_table(b).splitlines()[1:])
            self.assertEqual((table["tau"], table["z_joint"], table["z y"]), ("1.5", "3.53553", "2"))
            a.write_text("survey\tflux\tsigma\tscale\nx\t1.5\t0\t1\n")
            with self.assertRaises(ValueError):
                css.combine_table(a)

    def test_need_rows_by_hand(self) -> None:
        rows = {tuple(line.split("\t")[:2]): line.split("\t")[2:] for line in css.need_table().splitlines()[1:]}
        self.assertEqual(len(rows), 12)
        root2 = math.sqrt(2)
        hand = [4.0, 4 * root2, 6 * root2 - 4, 7 * root2 - 4]
        self.assertEqual(rows["4", "1"], [f"{v:.6g}" for v in hand])
        root = math.sqrt(1.25)
        hand = [3.0, 7.5 / root, (6 * root - 6) / 0.5, (7 * root - 6) / 0.5]
        self.assertEqual(rows["6", "0.25"], [f"{v:.6g}" for v in hand])


if __name__ == "__main__":
    unittest.main()
