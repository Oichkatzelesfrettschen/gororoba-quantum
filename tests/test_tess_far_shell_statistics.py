"""Joint fit, track noise scale and half-pixel phases of the sector 19 search: the identities their results rest on."""

from __future__ import annotations

import contextlib
import importlib.util
import io
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

EVIDENCE = Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model"
for folder in ("half-pixel", "track-scale", "joint-fit"):
    sys.path.insert(0, str(EVIDENCE / folder))
import half_pixel_forced as half  # noqa: E402
import joint_fit as joint  # noqa: E402
import track_scale as scale  # noqa: E402
import vet_maxima as vet  # noqa: E402

TORCH = importlib.util.find_spec("torch") is not None
SIGMA = 0.85


def gaussian_grid() -> np.ndarray:
    axis = (np.arange(23) - 11) / 2
    return np.exp(-(axis[:, None] ** 2 + axis[None] ** 2) / (2 * SIGMA**2))


def correlated(n: int, r: float) -> np.ndarray:
    return r ** np.abs(np.subtract.outer(np.arange(n), np.arange(n)))


class JointFit(unittest.TestCase):
    def test_precision_ignores_a_constant_and_inverts_the_rest(self) -> None:
        covariance = correlated(30, 0.6) + 0.1
        g = joint.precision(covariance)
        project = np.eye(30) - 1 / 30
        np.testing.assert_allclose(g @ np.ones(30), 0, atol=1e-9)
        np.testing.assert_allclose(g @ (project @ covariance @ project), project, atol=1e-9)

    def test_score_has_unit_variance_and_the_norm_as_signal(self) -> None:
        """For u = a s + b 1 + n with cov n = C, s'Gu / sqrt(s'Gs) has mean a sqrt(s'Gs) and variance 1."""
        covariance = correlated(40, 0.7)
        g = joint.precision(covariance)
        s = np.exp(-0.5 * ((np.arange(40) - 13) / 4.0) ** 2)
        norm = s @ g @ s
        weights = g @ s / np.sqrt(norm)
        self.assertAlmostEqual(float(weights @ covariance @ weights), 1.0)
        self.assertAlmostEqual(float(weights @ (3.0 * s + 5.0)), 3.0 * float(np.sqrt(norm)))

    def test_autocorrelation_of_a_gaussian(self) -> None:
        d = np.array([[0.0, 0.0], [1.0, 0.0], [0.0, -1.0], [2.0, 1.0], [40.0, 0.0]])
        found = joint.autocorrelation(gaussian_grid())(d)
        np.testing.assert_allclose(found, np.exp(-(d**2).sum(1) / (4 * SIGMA**2)), atol=0.02)
        self.assertAlmostEqual(float(found[0]), 1.0)

    def test_autocorrelation_takes_the_column_lag_first(self) -> None:
        axis = (np.arange(23) - 11) / 2
        grid = np.exp(-(axis[:, None] ** 2) / (2 * 0.7**2) - axis[None] ** 2 / (2 * 1.1**2))
        d = np.array([[1.0, 0.0], [0.0, 1.0], [1.0, -1.0]])
        expected = np.exp(-(d[:, 0] ** 2) / (4 * 1.1**2) - d[:, 1] ** 2 / (4 * 0.7**2))
        np.testing.assert_allclose(joint.autocorrelation(grid)(d), expected, atol=0.03)

    @unittest.skipUnless(TORCH, "torch is not installed")
    def test_stack_sums_along_a_column_and_row_track(self) -> None:
        cube = np.arange(3 * 12 * 14, dtype=float).reshape(3, 12, 14)
        shift = np.array([[-2, 1], [0, 0], [3, -1]])
        window = (4, 7, 5, 9)
        found = joint.Stack([cube, 2 * cube], window, 3, device="cpu").sums(shift).numpy()
        rows, columns = np.mgrid[4:7, 5:9]
        expected = sum(cube[t, rows + dy, columns + dx] for t, (dx, dy) in enumerate(shift))
        np.testing.assert_allclose(found, np.stack([expected, 2 * expected]))

    def test_star_mask_covers_two_pixels_about_a_star(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            table = Path(folder) / "stars.tsv"
            table.write_text("name\tkind\tmag\tcolumn\trow\na\tgaia\t10.0\t110.2\t207.9\nb\tgaia\t10.0\t500.0\t500.0\n")
            mask = joint.star_mask(table, 100, 200, (20, 30))
        yy, xx = np.mgrid[:20, :30]
        np.testing.assert_array_equal(mask, np.hypot(yy - 8, xx - 10) <= 2)

    def test_norm_is_the_variance_of_the_summed_score(self) -> None:
        """White noise in space with time covariance C, filtered by the kernel: var sum_t (G u)_t(x_t) = track_norm."""
        g = joint.precision(correlated(12, 0.5))
        shift = np.stack([np.arange(12) // 3, np.zeros(12, int)], 1)
        rho = joint.autocorrelation(gaussian_grid())
        overlap = rho((shift[None] - shift[:, None]).astype(float))
        # cov(u_s(x_s), u_t(x_t)) = C_st rho(x_s - x_t), so the summed score has variance sum (G C G)_st rho.
        variance = ((g @ correlated(12, 0.5) @ g) * overlap).sum()
        self.assertAlmostEqual(joint.track_norm(g, rho, shift), float(variance))

    def test_sign_flip_counts_both_tails(self) -> None:
        self.assertEqual(joint.sign_flip(np.array([1.0, 2.0, 4.0])), 2 / 8)
        self.assertEqual(joint.sign_flip(np.array([1.0, -1.0])), 1.0)

    def test_mirrored_times_follow_the_reversed_stack(self) -> None:
        """Bin k of the reversed stack is bin n - 1 - k of the cube, as far after t0 as that bin lies before it."""
        times = np.array([0.0, 1.0, 1.5, 4.0])
        found = joint.mirrored(times, 2.0)
        self.assertEqual(found.tolist(), [0.0, 2.5, 3.0, 4.0])
        np.testing.assert_allclose(found - 2.0, -(times[::-1] - 2.0))

    def test_norm_of_the_reversed_pass(self) -> None:
        g = joint.precision(correlated(12, 0.5) * np.outer(1 + np.arange(12) / 6, 1 + np.arange(12) / 6))
        shift = np.stack([np.arange(12) ** 2 // 20, np.zeros(12, int)], 1)
        rho = joint.autocorrelation(gaussian_grid())
        forward = joint.track_norm(g, rho, shift)
        self.assertAlmostEqual(joint.track_norm(g[::-1, ::-1], rho, shift[::-1]), forward)
        self.assertGreater(abs(joint.track_norm(g, rho, shift[::-1]) / forward - 1), 1e-3)

    @unittest.skipUnless(TORCH, "torch is not installed")
    def test_both_scores_drop_the_same_starts(self) -> None:
        import torch

        clipped = torch.tensor([[2.0, 2.0, 2.0]])
        weight = torch.tensor([[4.0, 4.0, 0.0]])
        count = torch.tensor([[9.0, 3.0, 9.0]])
        whitened = torch.tensor([[6.0, 6.0, 6.0]])
        v4, whole = joint.track_scores((clipped, weight, count, whitened), 9.0, 1.0, 5.0)
        np.testing.assert_allclose(v4.numpy(), [[1.0, np.nan, np.nan]])
        np.testing.assert_allclose(whole.numpy(), [[2.0, np.nan, np.nan]])

    @unittest.skipUnless(TORCH, "torch is not installed")
    def test_best_maps_measure_the_null_on_covered_starts_only(self) -> None:
        import torch

        # A sine table stands in for noise: mean 0, spread 1 / sqrt(2), no seed.
        tracks, side = 48, 40
        phase = np.arange(tracks * side * side, dtype=float).reshape(tracks, side, side)
        raw = 5.0 + 3.0 * np.sqrt(2) * np.sin(0.7548776662466927 * 2 * np.pi * phase)
        raw[::2, :, :10] = np.nan
        raw[7, 20, 30] = 5.0 + 3.0 * 8.0
        found = joint.best_maps(torch.from_numpy(raw.astype(np.float32)))
        self.assertAlmostEqual(float(found["pool"][20, 30]), 8.0, delta=0.15)
        self.assertTrue(np.all(found["pool"][:, :10] == -99.0))
        self.assertAlmostEqual(float(np.median(found["pool"][:, 10:])), np.sqrt(2), delta=0.05)

    @unittest.skipUnless(TORCH, "torch is not installed")
    def test_dropped_starts_leave_every_map_alone(self) -> None:
        import torch

        tracks, side = 48, 130
        phase = np.arange(tracks * side * side, dtype=float).reshape(tracks, side, side)
        raw = np.sin(0.7548776662466927 * 2 * np.pi * phase)
        # The left strip is covered by 20 of 48 tracks, so its starts are dropped although some scores are finite.
        raw[20:, :, :60] = np.nan
        # Track 3 crosses the strip and holds the best score of one valid start.
        raw[3, 60, 100] = 6.0
        loud = raw.copy()
        loud[:20, :, :60] = 40.0
        plain, other = (joint.best_maps(torch.from_numpy(v.astype(np.float32))) for v in (raw, loud))
        for name in joint.NORMS:
            np.testing.assert_array_equal(plain[name], other[name])
            self.assertTrue(np.all(plain[name][:, :60] == -99.0))

    def test_bank_norms_read_the_whole_pixel_lags(self) -> None:
        g = joint.precision(correlated(12, 0.5))
        axis = (np.arange(23) - 11) / 2
        rho = joint.autocorrelation(np.exp(-(axis[:, None] ** 2) - axis[None] ** 2 / 4))
        bank = np.stack([np.stack([k * np.arange(12) // 3, np.arange(12) // 5 - k], 1) for k in range(4)])
        expected = [joint.track_norm(g, rho, s) for s in bank]
        np.testing.assert_array_equal(joint.bank_norms(g, rho, bank), expected)

    def test_score_counts_against_the_own_reversed_maximum(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            # Bodies score 5 in V4 and 7 in the joint fit. Reversed maxima 6 and 8, forward ones 7.5 and 5.
            for core, limit, ahead in (("0,1", 6.0, 7.5), ("0,4", 8.0, 5.0)):
                name = core.replace(",", "-")
                lines = ["core\tmask\tpass\tscore\tnorm\tvalue\tx\ty"]
                body = ["core\tdelta_au\tbody\tmask\tV4_pool\tV4_track\tjoint_pool\tjoint_track\tjoint_flux\tv4_flux"]
                for mask in joint.MASKS:
                    for score in ("V4", "joint"):
                        for norm in joint.NORMS:
                            high = limit * (1.125 if score == "joint" and mask == "star" else 1.0)
                            lines.append(f"{core}\t{mask}\treverse\t{score}\t{norm}\t{high}\t0\t0")
                            lines.append(f"{core}\t{mask}\tforward\t{score}\t{norm}\t{ahead}\t0\t0")
                    for delta in ("150", "250", "400"):
                        body.append(f"{core}\t{delta}\t0\t{mask}\t5\t5\t7\t7\t1\t1")
                (Path(folder) / f"maxima-{name}.tsv").write_text("\n".join(lines) + "\n")
                (Path(folder) / f"joint-{name}.tsv").write_text("\n".join(body) + "\n")
            said = io.StringIO()
            with contextlib.redirect_stdout(said):
                joint.score(folder)
        line = "maximum V4 0, joint 1 of 2; above the larger of both passes 0, 0; above the largest of all cores 0, 0"
        self.assertEqual(said.getvalue().count(line), 12)
        self.assertEqual(said.getvalue().count("V4 -0.75 2.25 (1 of 2 positive, sign flip 1.000), joint -0.75"), 2)
        self.assertEqual([said.getvalue().count(f"median ratio {v}") for v in ("1.000", "1.125")], [2, 2])


class VetMaxima(unittest.TestCase):
    def test_excess_power_is_one_in_the_noise_it_describes(self) -> None:
        g = joint.precision(correlated(20, 0.5))
        half = np.linalg.cholesky(correlated(20, 0.5)) * np.sqrt(20)
        power = vet.excess_power(half.reshape(20, 4, 5), g)
        self.assertAlmostEqual(float(power.mean()), 1.0)

    def test_course_follows_the_most_variable_pixel_in_reach(self) -> None:
        images = np.zeros((28, 12, 12))
        images[:, 5, 6] = np.arange(28.0)
        images[:, 11, 11] = 100.0
        power = images.var(0)
        column, row, series = vet.course(images, power, 5, 4)
        self.assertEqual((column, row), (6, 5))
        self.assertEqual([float(v) for v in series], [2 * k + 0.5 for k in range(14)])

    def test_disc_maximum_reaches_three_pixels(self) -> None:
        power = np.zeros((15, 15))
        power[7, 7] = 5.0
        rows, columns = np.indices(power.shape)
        np.testing.assert_array_equal(vet.disc_maximum(power) == 5.0, np.hypot(rows - 7, columns - 7) <= 3)


class TrackScale(unittest.TestCase):
    def test_partial_rank_names_the_driver_of_two_linked_quantities(self) -> None:
        length = np.arange(200.0)
        distance = -length + 40 * np.sin(length)
        spread = -length + 8 * np.cos(7 * length)
        self.assertLess(scale.partial_rank(spread, length, distance), -0.9)
        self.assertLess(abs(scale.partial_rank(spread, distance, length)), 0.2)

    def test_separate_prints_length_before_distance(self) -> None:
        length = np.arange(200.0)
        distance = -length + 40 * np.sin(length)
        spread = -length + 8 * np.cos(7 * length)
        with tempfile.TemporaryDirectory() as folder:
            lines = [f"{d}\t{v}\t{s}" for d, v, s in zip(distance, length, spread, strict=True)]
            (Path(folder) / "scale-0-1.tsv").write_text("\n".join(["delta_au\tlength_px\tspread", *lines]) + "\n")
            said = io.StringIO()
            with contextlib.redirect_stdout(said):
                scale.separate(folder)
        by_length, by_distance = (float(part.split()[-1]) for part in said.getvalue().split(","))
        self.assertLess(by_length, -0.9)
        self.assertLess(abs(by_distance), 0.2)

    def test_rescaled_divides_by_the_curve(self) -> None:
        found = scale.rescaled(np.array([6.0, 6.0]), np.array([1.0, 4.0]), np.array([-0.25, 2.0]))
        np.testing.assert_allclose(found, [6.0 / 1.75, 6.0])

    def test_margin_uses_the_threshold_of_the_shell_of_the_peak(self) -> None:
        rows = [
            {"column": "10", "row": "10", "shell": "1"},
            {"column": "11", "row": "10", "shell": "4"},
            {"column": "50", "row": "50", "shell": "4"},
        ]
        bodies = [(10, 10, 1.0, 33.0), (90, 90, 1.0, 33.0)]
        found = scale.margins(rows, np.array([6.6, 7.0, 9.0]), np.array([6.0, 6.0, 6.0, 7.0]), bodies)
        np.testing.assert_allclose(found, [1.1, 0.0])


class HalfPixel(unittest.TestCase):
    def test_phases_sample_the_displaced_kernel(self) -> None:
        rows, columns = np.indices((11, 11)) - 5
        for a, b in half.PHASES:
            exact = np.exp(-((rows - a / 2) ** 2 + (columns - b / 2) ** 2) / (2 * SIGMA**2))
            np.testing.assert_allclose(half.phase_kernel(gaussian_grid(), a, b), exact)

    def test_variants_step_by_a_whole_and_a_half_pixel(self) -> None:
        self.assertEqual(half.VARIANTS, (("whole", 1.0), ("half", 0.5)))

    def test_positions_split_into_pixel_and_phase(self) -> None:
        whole, phase = half.split_half(np.array([3.0, 3.5, -0.5]))
        self.assertEqual(whole.tolist(), [3, 3, -1])
        self.assertEqual(phase.tolist(), [0, 1, 1])


if __name__ == "__main__":
    unittest.main()
