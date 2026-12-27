"""Offline checks of the forced reads at the sector 19 candidates of Rice and Laughlin 2020."""

from __future__ import annotations

import json
import math
import shutil
import sys
import tempfile
import unittest
import zipfile
from collections.abc import Callable
from fractions import Fraction
from io import BytesIO
from pathlib import Path
from typing import Any

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model/rice-laughlin-2020"))

import rice_laughlin_forced as rl  # noqa: E402

from tess.blind_search import huber_kappa, matched_filter, score_images, shift_sum  # noqa: E402


def noise(shape: tuple[int, ...]) -> np.ndarray:
    """A fixed near-Gaussian field: Box-Muller on the fractional parts of two irrational sequences."""
    index = np.arange(1, math.prod(shape) + 1, dtype=np.float64)
    a = np.modf(np.sin(index * 12.9898) * 43758.5453)[0] % 1.0
    b = np.modf(np.sin(index * 78.233) * 23421.6312)[0] % 1.0
    return (np.sqrt(-2.0 * np.log(np.clip(a, 1e-12, 1.0))) * np.cos(2.0 * np.pi * b)).reshape(shape)


class Rules(unittest.TestCase):
    def test_level_counts_controls_at_or_above_the_score(self) -> None:
        self.assertEqual(rl.level(5.0, [1.0, 2.0, 3.0, 4.0]), (0, Fraction(1, 5)))
        self.assertEqual(rl.level(3.0, [1.0, 2.0, 3.0, 4.0]), (2, Fraction(3, 5)))
        for bad in ([], [1.0, float("nan")]):
            with self.assertRaises(ValueError):
                rl.level(5.0, bad)

    def test_verdict_rule(self) -> None:
        controls = [1.0, 2.0, 3.0, 4.0]
        self.assertEqual(rl.verdict(5.0, controls, 0.5), "confirms")
        self.assertEqual(rl.verdict(5.0, controls, 0.49), "cannot reach")
        self.assertEqual(rl.verdict(1.5, controls, 0.8), "contradicts")
        self.assertEqual(rl.verdict(1.5, controls, 0.79), "undecided")
        self.assertEqual(rl.verdict(2.5, controls, 1.0), "undecided")
        self.assertEqual(rl.verdict(4.0, controls, 1.0), "undecided")
        self.assertEqual(rl.verdict(5.0, controls, None), "cannot reach")
        self.assertEqual(rl.verdict(5.0, [], 1.0), "cannot reach")

    def test_midrank_and_its_exact_law(self) -> None:
        self.assertEqual(rl.midrank(5.0, [1.0, 2.0, 3.0]), Fraction(7, 8))
        self.assertEqual(rl.midrank(2.0, [1.0, 2.0, 3.0]), Fraction(1, 2))
        # One candidate, three controls: the four ranks are equally likely, and the two extreme ones give p 1/2.
        self.assertEqual(rl.permutation_p([Fraction(7, 8)], [3]), (Fraction(7, 8), Fraction(1, 2)))
        # Two candidates at the top of one control each: only (top, top) and (bottom, bottom) reach that mean.
        self.assertEqual(rl.permutation_p([Fraction(3, 4)] * 2, [1, 1]), (Fraction(3, 4), Fraction(1, 2)))

    def test_flux_scale(self) -> None:
        self.assertAlmostEqual(rl.flux_e_s(21.27), 0.91)
        self.assertAlmostEqual(rl.flux_e_s(21.27 + 2.5), 0.091)

    def test_bracket_distances(self) -> None:
        low, high = rl.bracket_distances(106.7)
        self.assertTrue(low <= 106.7 < high)
        self.assertAlmostEqual(high / low, 1.1)
        self.assertAlmostEqual(rl.bracket_distances(201.7)[1], 30.0 * 1.1**20)

    def test_translates_keep_every_stacked_pixel_inside_the_edge(self) -> None:
        pixels = np.array([[30, 42], [31, 42]])
        shifts = np.stack([np.stack([np.arange(20), np.zeros(20, int)], 1)])
        found = rl.translate_offsets(pixels, shifts, np.array([19.0, 0.0]))
        self.assertEqual(sorted(found), [(0, dy) for dy in (-24, -16, -8, 8, 16, 24)])
        for dx, dy in found:
            stacked = pixels[:, None, :] + np.array([dx, dy]) + shifts[0][None]
            self.assertTrue((stacked >= 12).all() and (stacked <= 71).all())
        # A track that leaves no room along itself has no translate.
        self.assertEqual(rl.translate_offsets(np.array([[60, 42]]), shifts, np.array([19.0, 0.0])), [])

    def test_translate_edge_is_twelve_pixels_and_not_eleven(self) -> None:
        shifts = np.stack([np.stack([np.arange(20), np.zeros(20, int)], 1)])
        along = np.array([19.0, 0.0])
        for row, offset, inside in (
            (35, (0, -24), False),
            (36, (0, -24), True),
            (47, (0, 24), True),
            (48, (0, 24), False),
        ):
            found = rl.translate_offsets(np.array([[30, row]]), shifts, along)
            self.assertEqual(offset in found, inside, (row, offset))

    def test_family_snr_subtracts_the_null_mean_and_divides_by_the_scale(self) -> None:
        w = np.ones((4, 10, 10))
        u = np.full((4, 10, 10), 3.0)
        null = (np.full((10, 10), 5.0), np.full((10, 10), 2.0))
        shifts = np.zeros((1, 4, 2), int)
        found = rl.family_snr(u, w, null, shifts, np.array([[4, 4]]), 1.0)
        self.assertAlmostEqual(found[0, 0], (12.0 / 2.0 - 5.0) / 2.0)

    def test_null_maps_return_the_mean_and_the_standard_deviation(self) -> None:
        u = 3.0 * noise((4, 20, 20)) + 1.0
        w = np.ones_like(u)
        pool = np.zeros((1, 4, 2), int)
        mean, scale = rl.null_maps(u, w, pool, 1, 1.0)
        robust = u.sum(0) / 2.0
        boxes = np.pad(robust, rl.NULL_RADIUS, mode="edge")
        size = 2 * rl.NULL_RADIUS + 1
        for y, x in ((0, 0), (10, 7)):
            box = boxes[y : y + size, x : x + size]
            self.assertAlmostEqual(mean[y, x], box.mean())
            self.assertAlmostEqual(scale[y, x], box.std())

    def test_reversal_guard_refuses_a_slow_spacecraft(self) -> None:
        hours = np.arange(rl.VECTOR_SPAN[0], rl.VECTOR_SPAN[1], 1.0 / 24.0)
        n0 = np.array([0.0, 0.0, 1.0])
        east = np.array([1.0, 0.0, 0.0])
        self.assertGreater(rl.reversal_guard((hours, np.outer(hours, 0.0165 * east)), rl.EPOCH - 5.0, n0), 0.01)
        with self.assertRaises(ValueError):
            rl.reversal_guard((hours, np.outer(hours, 1e-5 * east)), rl.EPOCH - 5.0, n0)

    def test_stack_at_is_shift_sum_at_the_pixels(self) -> None:
        cube = noise((6, 20, 24))
        shifts = np.array([[[t, -t] for t in range(6)], [[-3 * t, t] for t in range(6)]])
        pixels = np.array([[0, 0], [23, 19], [10, 7]])
        (found,) = rl.stack_at((cube,), shifts, pixels)
        for track, row in zip(shifts, found, strict=True):
            full = shift_sum(cube, track[:, 0], track[:, 1])
            np.testing.assert_allclose(row, full[pixels[:, 1], pixels[:, 0]])


class PlantedSource(unittest.TestCase):
    """A source moving on the reference track of a synthetic tile, read by the scoring path of run."""

    def scene(self, amplitude: float, distance: float = 90.0, column: float = 58.0, sign: int = 1) -> dict[str, Any]:
        times = np.linspace(rl.FIRST_TIME, rl.EPOCH, 48)
        wcs = WCS(naxis=2)
        wcs.wcs.ctype = ["RA---TAN", "DEC--TAN"]
        wcs.wcs.crval = [90.0, 40.0]
        wcs.wcs.crpix = [42.5, 42.5]
        wcs.wcs.cdelt = [-21.0 / 3600.0, 21.0 / 3600.0]
        hours = np.arange(rl.VECTOR_SPAN[0], rl.VECTOR_SPAN[1], 1.0 / 24.0)
        east = np.array([-1.0, 0.0, 0.0])
        table = (hours, np.outer((hours - rl.EPOCH) * 0.0165, east))
        ra, dec = wcs.all_pix2world([[column, 42.0]], 0)[0]
        row = {"ra_deg": str(ra), "dec_deg": str(dec), "distance_au": str(distance), "shift_x": "0", "shift_y": "0"}
        geometry = rl.Geometry(wcs, times, table, row)
        backwards = rl.Geometry(wcs, times[0] + times[-1] - times[::-1], table, row)
        still = geometry.positions(distance, np.zeros((1, 3)), times, geometry.tess)[0]
        row["shift_x"], row["shift_y"] = (f"{sign * v:.0f}" for v in still[-1] - still[0])
        yy, xx = np.indices((rl.TILE, rl.TILE))
        residual = noise((len(times), rl.TILE, rl.TILE))
        for t, (x, y) in enumerate(still):
            residual[t] += amplitude * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / 2.0)
        kernel = np.exp(-(np.arange(-5, 6)[:, None] ** 2 + np.arange(-5, 6)[None] ** 2) / 2.0)
        # The engine's own seed of the null's track sample.
        from blind_search_ccd import NULL_TRACK_SEED

        pool = geometry.shifts([distance, 1.1 * distance])[0]
        images, nulls = [], []
        for cube in (residual, residual[::-1].copy()):
            f, w = matched_filter(cube, np.ones_like(cube), kernel)
            images.append((score_images(f, w), w, f))
            nulls.append(rl.null_maps(images[-1][0], w, pool, NULL_TRACK_SEED, huber_kappa()))
        return rl.read_row(row, (geometry, backwards), (images[0], images[1]), (nulls[0], nulls[1]), huber_kappa())[0]

    def test_the_source_stands_above_every_control(self) -> None:
        found = self.scene(1.0)
        controls = rl.controls_of(found)
        self.assertGreaterEqual(len(controls), 4)
        self.assertEqual(rl.level(found["score"], controls)[0], 0)
        self.assertGreater(found["score"], max(controls) + 3.0)
        self.assertLess(found["published_shift_misfit_px"], 1.5)

    def test_both_time_axes_give_controls_and_the_sign_is_read(self) -> None:
        found = self.scene(1.0, sign=-1)
        self.assertEqual(found["published_shift_sign"], -1)
        names = [c["direction"] for c in found["controls"]]
        self.assertEqual(names.count("reverse"), names.count("forward") + 1)
        self.assertEqual(found["translate_rule"], "reference")

    def test_a_small_family_takes_the_family_translate_rule(self) -> None:
        self.assertEqual(self.scene(0.0, distance=200.0, column=52.0)["translate_rule"], "family")

    def test_without_the_source_the_score_does_not_stand_out(self) -> None:
        found = self.scene(0.0)
        self.assertLess(found["score"], 6.0)


class RetainedTables(unittest.TestCase):
    def test_every_table_recomputes_from_the_score_files(self) -> None:
        out = rl.HERE / "tables"
        self.assertEqual(len(list((out / "scores").glob("*.json"))), 11)
        for name, text in rl.tables(out).items():
            self.assertEqual((out / name).read_text(), text, name)


class Reach(unittest.TestCase):
    def test_the_forward_control_at_the_same_translate_is_left_out(self) -> None:
        controls = [
            {"direction": "forward", "offset": [0, 8], "score": 9.0},
            {"direction": "reverse", "offset": [0, 8], "score": 2.0},
        ]
        result: dict[str, Any] = {"primary": {"controls": controls}, "injected": [{"offset": [0, 8], "score": 5.0}]}
        self.assertEqual(rl.reach_of(result)[0], 1.0)
        result["injected"][0]["score"] = 1.0
        self.assertEqual(rl.reach_of(result)[0], 0.0)

    def test_a_missing_score_is_not_recovered_and_a_tie_is_not_above(self) -> None:
        controls = [{"direction": "reverse", "offset": [0, 0], "score": 2.0}]
        injected = [{"offset": [0, 8], "score": 5.0}, {"offset": [0, -8], "score": None}]
        self.assertEqual(rl.reach_of({"primary": {"controls": controls}, "injected": injected})[0], 0.5)
        injected = [{"offset": [0, 8], "score": 2.0}]
        self.assertEqual(rl.reach_of({"primary": {"controls": controls}, "injected": injected})[0], 0.0)


class Inputs(unittest.TestCase):
    """table --check refuses a copy of the retained tables whose score files or plan break a property."""

    def tampered(self, change: Callable[[Path, dict[str, Any]], None] | None) -> None:
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "tables"
            shutil.copytree(rl.HERE / "tables", out, ignore=shutil.ignore_patterns("second"))
            if change is not None:
                path = out / "scores" / "07.json"
                result = json.loads(path.read_text())
                change(out, result)
                if path.exists():
                    path.write_text(json.dumps(result, indent=1) + "\n")
            rl.table(out, check=True)

    def test_the_untouched_copy_passes(self) -> None:
        self.tampered(None)

    def test_every_tampered_copy_fails(self) -> None:
        def missing(out: Path, result: dict[str, Any]) -> None:
            (out / "scores" / "07.json").unlink()

        def flux(out: Path, result: dict[str, Any]) -> None:
            result["flux_e_s"] *= 1.0 + 1e-9

        def difference(out: Path, result: dict[str, Any]) -> None:
            result["null_check"][0]["largest_difference"] = 2.0 * rl.NULL_BOUND

        def mask(out: Path, result: dict[str, Any]) -> None:
            result["null_check"][1]["mask_differs"] = 1

        def science(out: Path, result: dict[str, Any]) -> None:
            result["tile"]["pixels_off_science"] = 1

        def placed(out: Path, result: dict[str, Any]) -> None:
            result["injected"][0]["bins_placed"] = 0

        def uncovered(out: Path, result: dict[str, Any]) -> None:
            result["primary"]["members_uncovered"] = [0, 1]

        def vectors(out: Path, result: dict[str, Any]) -> None:
            result["vectors_sha256"] = "0" * 64

        def score(out: Path, result: dict[str, Any]) -> None:
            result["primary"]["score"] += 1.0

        changes = {
            "differs from its recomputation": score,
            "score files cover": missing,
            "flux_e_s": flux,
            "null maps": difference,
            "null maps differ": mask,
            "science": science,
            "placed no bin": placed,
            "without coverage": uncovered,
            "vectors": vectors,
        }
        for message, change in changes.items():
            with self.subTest(message), self.assertRaisesRegex(SystemExit, message):
                self.tampered(change)


class Tile(unittest.TestCase):
    """read_tile refuses a tile that holds nothing to read."""

    def write(self, folder: str, flux: float, column: int, quality: int = 0) -> Path:
        primary = fits.PrimaryHDU()
        primary.header.update({"SECTOR": 19, "CAMERA": 3, "CCD": 2})
        n = 48
        cube = np.full((n, rl.TILE, rl.TILE), flux, np.float32)
        table = fits.BinTableHDU.from_columns(
            [
                fits.Column("TIME", "D", array=np.linspace(1816.0, 1822.0, n)),
                fits.Column("QUALITY", "J", array=np.full(n, quality)),
                fits.Column("FLUX", f"{rl.TILE**2}E", dim=f"({rl.TILE},{rl.TILE})", array=cube),
            ]
        )
        for axis, value in ((1, column), (2, 100)):
            table.header.update({f"{axis}CDL5P": 1.0, f"{axis}CRV5P": value, f"{axis}CRP5P": 1})
        aperture = fits.ImageHDU(np.zeros((rl.TILE, rl.TILE), np.int32))
        buffer = BytesIO()
        fits.HDUList([primary, table, aperture]).writeto(buffer)
        path = Path(folder) / "tile.zip"
        with zipfile.ZipFile(path, "w") as z:
            z.writestr("tile.fits", buffer.getvalue())
        return path

    def test_the_tile_that_reads_and_the_three_that_are_refused(self) -> None:
        cases = (
            (100.0, 1000, 0, None),
            (90000.0, 1000, 0, "no unmasked pixel"),
            (100.0, 2100, 0, "no science pixel"),
            (100.0, 1000, 1, "no usable frame"),
        )
        for flux, column, quality, refusal in cases:
            with self.subTest(refusal=refusal), tempfile.TemporaryDirectory() as folder:
                path = self.write(folder, flux, column, quality)
                if refusal is None:
                    self.assertEqual(rl.read_tile(path, 3, 2)[2]["pixels_off_science"], 0)
                else:
                    with self.assertRaisesRegex(ValueError, refusal):
                        rl.read_tile(path, 3, 2)


if __name__ == "__main__":
    unittest.main()
