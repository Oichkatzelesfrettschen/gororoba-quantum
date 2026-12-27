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
import pytest
from scipy.integrate import quad

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model/cross-survey-stack"))
import cross_survey_stack as css  # noqa: E402

TABLES = css.HERE / "tables"
COMMANDS = {
    "controls.tsv": ("controls", "{dir}"),
    "controls-reused-seed.tsv": ("controls", "{dir}", "--reused-seed"),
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


class Degrees(unittest.TestCase):
    def test_a_survey_with_data_and_zero_scale_counts(self) -> None:
        q, dof, p = css.consistency((6.0, 8.0), (4.0, 16.0), (1.0, 0.0))
        self.assertAlmostEqual(float(q), 4.0)
        self.assertEqual(int(dof), 1)
        self.assertAlmostEqual(float(p), math.erfc(math.sqrt(2.0)))
        q, dof, _ = css.consistency((6.0, 8.0, 40.0), (4.0, 16.0, 16.0), (1.0, 0.5, 0.0))
        self.assertAlmostEqual(float(q), 100.5)
        self.assertEqual(int(dof), 2)

    def test_without_a_common_flux_every_survey_counts(self) -> None:
        q, dof, _ = css.consistency((6.0, 8.0), (4.0, 16.0), (0.0, 0.0))
        self.assertAlmostEqual(float(q), 9.0 + 4.0)
        self.assertEqual(int(dof), 2)

    def test_q_is_never_negative_for_consistent_fluxes(self) -> None:
        d = np.linspace(0.3, 7.0, 400)
        for flux in (0.1, 1.7, 1234.5):
            n = (flux * d, 0.4 * flux * d[::-1], 2.0 * flux * 3.3 * d)
            q = css.consistency(n, (d, d[::-1], 3.3 * d), (1.0, 0.4, 2.0))[0]
            self.assertGreaterEqual(float(q.min()), 0.0)

    def test_q_keeps_its_value_at_a_large_joint_z(self) -> None:
        for size in (1e8, 1e9):
            q = css.consistency((size, size + 4.0), (1.0, 1.0), (1.0, 1.0))[0]
            self.assertAlmostEqual(float(q) / 8.0, 1.0, delta=1e-6)


class Inputs(unittest.TestCase):
    def test_bad_sums_are_refused_by_every_statistic(self) -> None:
        bad = (
            ((6.0, 10.0), (4.0, 0.0)),
            ((6.0, 2.0), (4.0, -1.0)),
            ((6.0, math.nan), (4.0, 1.0)),
            ((6.0, 2.0), (4.0, math.inf)),
        )
        for n, d in bad:
            with self.subTest(n=n, d=d):
                calls = (
                    lambda n=n, d=d: css.joint(n, d, (1.0, 1.0)),
                    lambda n=n, d=d: css.consistency(n, d, (1.0, 1.0)),
                    lambda n=n, d=d: css.level(1.0, list(zip(n, d, strict=True)), (1.0, 1.0)),
                    lambda n=n, d=d: css.family_level(n, d, [np.zeros((3, 1))] * 2, (1.0, 1.0), (1.0, 1.0)),
                    lambda n=n, d=d: css.family_level(
                        (0.0, 0.0),
                        (1.0, 1.0),
                        [np.full((3, 1), v) for v in n],
                        [np.full((3, 1), v) for v in d],
                        (1.0, 1.0),
                    ),
                )
                for call in calls:
                    with self.assertRaises(ValueError):
                        call()

    def test_rows_of_n_and_d_are_checked(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "a.tsv"
            for cells in ("1\t0", "1\t-2", "nan\t2"):
                path.write_text(f"survey\tN\tD\tscale\nx\t{cells}\t1\n")
                with self.assertRaises(ValueError):
                    css.read_rows(path)

    def test_no_flux_where_no_information(self) -> None:
        found = css.joint((0.0, 0.0), (0.0, 0.0), (1.0, 1.0))
        self.assertTrue(math.isnan(float(found.flux)))
        self.assertTrue(math.isnan(float(found.flux_error)))
        self.assertEqual(float(found.z), 0.0)


class Prior(unittest.TestCase):
    def table(self, *rows: tuple[str, float, float, float]) -> dict[str, str]:
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "a.tsv"
            body = "".join(f"{s}\t{f!r}\t{e!r}\t{c!r}\n" for s, f, e, c in rows)
            path.write_text("survey\tflux\tsigma\tscale\n" + body)
            return dict(line.split("\t") for line in css.combine_table(path).splitlines()[1:])

    def test_tau_is_in_reference_flux(self) -> None:
        plain = self.table(("x", 1.0, 0.5, 1.0), ("y", 1.2, 0.5, 1.0))
        scaled = self.table(("x", 1.0, 0.5, 1.0), ("y", 1200.0, 500.0, 1000.0))
        for key in ("flux", "z_joint", "Q", "tau", "ln_B"):
            self.assertAlmostEqual(float(scaled[key]), float(plain[key]), delta=1e-9 * abs(float(plain[key])))
        self.assertEqual(plain["tau"], "1.2")

    def test_negative_fluxes_return_a_table(self) -> None:
        self.assertEqual(self.table(("x", -0.5, 0.5, 1.0), ("y", -0.2, 0.5, 1.0))["tau"], "0.5")

    def test_rows_without_a_flux_scale_are_refused(self) -> None:
        for rows in ((("x", 0.0, 0.5, 1.0),), (("x", 1.0, 0.5, 0.0),)):
            with self.assertRaisesRegex(ValueError, "no flux scale"):
                self.table(*rows)


class Variance(unittest.TestCase):
    def test_the_noise_of_survey_b_divides_by_the_scale_of_a(self) -> None:
        self.assertAlmostEqual(css.noise_variance_b(10.0, 100.0, 2.0, 0.4), 0.004)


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


class Sign(unittest.TestCase):
    def test_the_scan_takes_the_largest_z_and_not_the_largest_size(self) -> None:
        best, k, _ = css.scale_scan((6.0, -40.0), (4.0, 16.0), [(1.0, 0.0), (0.0, 1.0)])
        self.assertEqual((best, k), (3.0, 0))


class Level(unittest.TestCase):
    def test_counts_every_pairing_and_returns_the_bound(self) -> None:
        first = (np.array([0.0, 2.0, 4.0]), 4.0)
        second = (np.array([1.0, 3.0]), np.array([1.0, 1.0]))
        scales = (1.0, 2.0)
        values = [
            (a + 2 * b) / math.sqrt(4 + 4 * 1) for a in (0.0, 2.0, 4.0) for b in (1.0, 3.0)
        ]  # six pairings, sorted: 2, 4, 6, 6, 8, 10 over sqrt 8
        observed = sorted(values)[2]
        found, share, count = css.level(observed, (first, second), scales)
        # Matched by index: (0 + 2 * 1) and (2 + 2 * 3) over sqrt 8, one of them at or above the observed 6.
        self.assertAlmostEqual(found, (1 + 1) / (2 + 1))
        self.assertAlmostEqual(share, 4 / 6)
        self.assertEqual(count, 2)
        self.assertEqual(css.level(100.0, (first, second), scales), (1 / 3, 0.0, 2))
        # A matched control equal to the observed value counts: 8 over sqrt 8 is the second matched value.
        self.assertAlmostEqual(css.level(8 / math.sqrt(8), (first, second), scales)[0], (1 + 1) / (2 + 1))
        # The smaller control count first.
        self.assertEqual(css.level(100.0, (second, first), scales[::-1]), (1 / 3, 0.0, 2))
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

    def test_control_information_and_unequal_scales_reach_the_maxima(self) -> None:
        n, d, scales = (2.0, 2.0), (4.0, 4.0), (1.0, 0.5)
        control_n = (np.array([[3.0], [1.0], [0.0]]), np.array([[0.0], [4.0], [1.0]]))
        control_d = (16.0, np.array([[1.0], [1.0], [4.0]]))
        observed = 3 / math.sqrt(5)
        maxima = [3 / math.sqrt(16.25), 3 / math.sqrt(16.25), 0.5 / math.sqrt(17)]
        found = css.family_level(n, d, control_n, control_d, scales)
        self.assertAlmostEqual(found[0], observed)
        self.assertAlmostEqual(found[1], (sum(m >= observed for m in maxima) + 1) / 4)
        # The observed D or unit scales in their place give a different count.
        self.assertAlmostEqual(found[1], 1 / 4)
        self.assertAlmostEqual(css.family_level(n, d, control_n, d, scales)[1], 3 / 4)
        self.assertAlmostEqual(css.family_level(n, d, control_n, control_d, (1.0, 1.0))[1], 1 / 4)

    def test_the_member_axis_is_not_read_as_translates(self) -> None:
        n, d = (2.0, np.array([0.0, 6.0, 1.0])), (4.0, 4.0)
        sharp = np.array([[0.0, 1.0, 0.0], [1.0, 6.0, 0.0], [0.0, 0.0, 0.0]])
        wide = np.array([0.0, 2.0, 9.0])
        with self.assertRaisesRegex(ValueError, "survey 0.*\\(3,\\)"):
            css.family_level(n, d, (wide, sharp), (4.0, 4.0), (1.0, 1.0))
        self.assertAlmostEqual(css.family_level(n, d, (wide[:, None], sharp), (4.0, 4.0), (1.0, 1.0))[1], 3 / 4)

    def test_wrong_shapes_name_the_survey(self) -> None:
        good = np.zeros((2, 2))
        n, d = (0.0, np.zeros(2)), (1.0, 1.0)
        for survey, control_n, control_d in (
            (0, (np.zeros(2), good), (1.0, 1.0)),
            (1, (good, np.zeros((2, 3, 2))), (1.0, 1.0)),
            (1, (good, np.zeros((3, 2))), (1.0, 1.0)),
            (1, (good, np.zeros((2, 3))), (1.0, 1.0)),
            (1, (good, good), (1.0, np.ones((1, 2)))),
            (0, (good, good), (np.ones(3), 1.0)),
        ):
            with self.subTest(control_n=[c.shape for c in control_n]):
                with self.assertRaisesRegex(ValueError, f"survey {survey}"):
                    css.family_level(n, d, control_n, control_d, (1.0, 1.0))
        with self.assertRaises(ValueError):
            css.family_level((np.zeros((2, 2)), 0.0), d, (good, good), (1.0, 1.0), (1.0, 1.0))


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

    def test_a_non_square_image_at_each_edge(self) -> None:
        shape = (20, 40)  # 20 rows, 40 columns
        for center in ((3.0, 10.0), (36.0, 10.0), (20.0, 3.0), (20.0, 16.0), (30.0, 16.0)):
            self.assertIsNotNone(css.stamp(shape, center, 1.0), center)
        for center in ((2.0, 10.0), (37.0, 10.0), (20.0, 2.0), (20.0, 17.0), (10.0, 17.0)):
            self.assertIsNone(css.stamp(shape, center, 1.0), center)

    def test_a_sigma_without_width_is_refused(self) -> None:
        for sigma in (0.0, -1.0, math.nan, math.inf):
            with self.assertRaises(ValueError):
                css.stamp((20, 20), (10.0, 10.0), sigma)

    def test_masked_pixels_leave_both_sums(self) -> None:
        frame = noiseless_frame(2.5, 0.0, 1.0)
        whole = css.gather([frame], track)
        center = frame.matrix @ np.asarray(track(0.0)) + frame.offset
        col, row = (round(float(v)) for v in center)
        holed = frame.image.copy()
        holed[row, col] = math.nan
        n, d = css.gather([frame._replace(image=holed)], track)
        self.assertTrue(math.isfinite(n) and math.isfinite(d))
        self.assertLess(d, whole[1])
        self.assertAlmostEqual(n / d, 2.5, places=12)
        for bad in (0.0, -1.0, math.nan, math.inf):
            variance = np.ones((24, 24))
            variance[row, col] = bad
            self.assertEqual(css.gather([frame._replace(variance=variance)], track), (n, d))
        self.assertEqual(css.gather([frame._replace(variance=0.0)], track), (0.0, 0.0))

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


class NullShares(unittest.TestCase):
    def test_the_array_form_equals_level_trial_by_trial(self) -> None:
        stream = np.random.SeedSequence(css.STACK_WORLD_SEED).spawn(5)[4]
        trials = 300
        normals = np.random.default_rng(stream).standard_normal((trials, 2, css.NULL_CONTROLS + 1))
        floor = 1 / (css.NULL_CONTROLS + 1)
        counts = []
        for scales in ((1.0, 1.0), (1.0, 0.1)):
            matched = paired = 0
            for row in normals:
                observed = float(css.joint(list(row[:, 0]), (1.0, 1.0), scales).z)
                value, share, count = css.level(observed, [(own[1:], 1.0) for own in row], scales)
                self.assertEqual(count, css.NULL_CONTROLS)
                matched += value <= floor
                paired += share == 0
            counts.append((matched / trials, paired / trials))
        self.assertEqual(css.null_shares(stream, trials), (counts[0][0], counts[0][1], counts[1][1]))

    def test_the_shares_of_the_reused_seed_that_the_result_discloses(self) -> None:
        stream = np.random.SeedSequence(css.null_seed()).spawn(5)[4]
        self.assertEqual(css.null_shares(stream, css.NULL_TRIALS), (0.09135, 0.0286, 0.07105))


class Unread(unittest.TestCase):
    def test_controls_without_data_are_refused_by_the_level(self) -> None:
        with self.assertRaisesRegex(ValueError, "99 of 99 matched controls hold no data"):
            css.level(1.0, [(np.zeros(99), np.zeros(99))], [1.0])
        partial = [(np.array([1.0, 0.0]), np.array([4.0, 0.0])), (np.array([0.0, 2.0]), np.array([0.0, 1.0]))]
        self.assertEqual(css.level(9.0, partial, [1.0, 1.0], pairings=False)[0], 1 / 3)
        with self.assertRaisesRegex(ValueError, "pairing of controls holds no data"):
            css.level(9.0, partial, [1.0, 1.0])

    def test_the_tail_share_is_bounded_and_the_level_stands_without_it(self) -> None:
        side = math.isqrt(css.PAIRING_LIMIT) + 1
        controls = [(np.linspace(-1.0, 1.0, side), np.ones(side))] * 2
        with self.assertRaisesRegex(ValueError, "pairings exceed"):
            css.level(0.5, controls, [1.0, 1.0])
        found, share, count = css.level(0.5, controls, [1.0, 1.0], pairings=False)
        self.assertTrue(math.isnan(share))
        small = [(n[:64], d[:64]) for n, d in controls]
        self.assertEqual(css.level(0.5, small, [1.0, 1.0], pairings=False)[0], css.level(0.5, small, [1.0, 1.0])[0])
        self.assertEqual(count, side)
        self.assertGreater(found, 0.0)

    def test_an_unread_member_stays_out_of_the_family_maximum(self) -> None:
        observed, found = css.family_level([[-1.0, 0.0]], [[1.0, 0.0]], [[[-2.0, 0.0]]], [[[1.0, 0.0]]], [1.0])
        self.assertEqual((observed, found), (-1.0, 0.5))
        with self.assertRaisesRegex(ValueError, "no observed member"):
            css.family_level([[0.0, 0.0]], [[0.0, 0.0]], [[[-2.0, 0.0]]], [[[1.0, 0.0]]], [1.0])
        with self.assertRaisesRegex(ValueError, "1 of 2 control translates hold no data"):
            css.family_level([[1.0, 0.0]], [[1.0, 0.0]], [[[-2.0, 0.0], [0.0, 0.0]]], [[[1.0, 0.0], [0.0, 0.0]]], [1.0])


class Check(unittest.TestCase):
    def test_check_sees_a_changed_and_a_missing_table_of_two_rows_by_hand(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            (folder / "ab309-inputs.tsv").write_text("survey\tN\tD\tscale\nx\t6\t4\t1\ny\t8\t16\t0.5\n")
            self.assertEqual(run(folder, "ab309.tsv"), 0)
            text = (folder / "ab309.tsv").read_text()
            self.assertEqual(run(folder, "ab309.tsv", "--check"), 0)
            head, last = text.rstrip("\n").rsplit("\t", 1)
            (folder / "ab309.tsv").write_text(f"{head}\t{last}1\n")
            self.assertEqual(run(folder, "ab309.tsv", "--check"), 1)
            self.assertEqual((folder / "ab309.tsv").read_text(), f"{head}\t{last}1\n")
            (folder / "ab309.tsv").unlink()
            self.assertEqual(run(folder, "ab309.tsv", "--check"), 1)


class Retained(unittest.TestCase):
    @pytest.mark.audit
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
        for name, holding in (("controls.tsv", 13), ("controls-reused-seed.tsv", 10)):
            lines = (TABLES / name).read_text().splitlines()[1:]
            outcomes = [line.split("\t")[-1] for line in lines]
            self.assertEqual((outcomes.count("holds"), outcomes.count("fails")), (holding, 0))

    def test_the_reused_seed_is_for_controls_alone(self) -> None:
        with self.assertRaises(SystemExit):
            css.main(["need", str(TABLES), "--reused-seed", "--check"])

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
