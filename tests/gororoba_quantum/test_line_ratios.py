"""The readings of line_ratios.py on built fields whose answer is known."""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
from astropy.io import fits

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "docs" / "evidence" / "signed-field-control"))
import line_ratios as lr  # noqa: E402

RAMP = np.linspace(0.0, 1.0, 300)
# A second ramp in an order unrelated to the first: the golden-ratio sequence.
MIXED = np.modf(np.arange(300) * 0.6180339887498949)[0]


class ReadingTest(unittest.TestCase):
    def test_width_that_follows_the_ratio_rises_and_mixed_or_falling_width_does_not(self) -> None:
        self.assertEqual(lr.rising(RAMP + 0.5 * MIXED, RAMP, 20.0)["reading"], "rises")
        self.assertEqual(lr.rising(MIXED, RAMP, 20.0)["reading"], "does not rise")
        self.assertEqual(lr.rising(-RAMP, RAMP, 20.0)["reading"], "does not rise")
        self.assertEqual(lr.rising(np.zeros(300), RAMP, 20.0)["reading"], "does not rise")

    def test_the_errors_match_values_worked_by_hand(self) -> None:
        # 12 and 8 beams are 6 and 4 points: sqrt(11 / 288).
        self.assertAlmostEqual(lr.area_error((12.0, 8.0)), 0.195434, places=6)
        # 15 beams are 15 points for a correlation: atanh(rho) * sqrt(12).
        got = lr.rising(RAMP + MIXED, RAMP, 15.0)
        self.assertAlmostEqual(got["z"], np.sqrt(12.0) * np.arctanh(got["rho"]), places=9)

    def test_points_per_beam_follow_from_the_shared_noise(self) -> None:
        # Sums over a half-arcsec grid of the autocorrelation of beam-smoothed noise, and of its square.
        step, s = 0.5, lr.sf.REAL_BEAM_FWHM / 2.354820045
        x, y = np.meshgrid(np.arange(-40, 41) * step, np.arange(-40, 41) * step)
        shared = np.exp(-(x**2 + y**2) / (4.0 * s**2))
        per_spaxel = lr.beams_per_spaxel(-x, y)
        self.assertAlmostEqual(per_spaxel, 0.0353017, places=6)
        self.assertAlmostEqual(float(shared.sum()) * per_spaxel, lr.BEAMS_PER_POINT_REGIONS, places=5)
        self.assertAlmostEqual(float((shared**2).sum()) * per_spaxel, lr.BEAMS_PER_POINT_CORRELATION, places=5)

    def test_a_split_that_no_separation_could_pass_gives_no_reading(self) -> None:
        apart = np.arange(300) < 100
        wind = np.where(apart, 1.0, 0.0)
        got = lr.split({"width_kms": wind, "log_nii_ha": wind}, apart, 0.025)
        self.assertEqual(got["width_kms"]["area"], 1.0)
        self.assertEqual(got["reading"], "no separation could pass")

    def test_errors_count_beams_and_not_spaxels(self) -> None:
        weak = RAMP + 1.5 * MIXED
        self.assertEqual(lr.rising(weak, RAMP, 300.0)["reading"], "rises")
        self.assertEqual(lr.rising(weak, RAMP, 9.0)["reading"], "does not rise")
        self.assertEqual(lr.rising(RAMP, RAMP, 7.9)["reading"], "too few beams")

    def test_the_split_needs_both_quantities(self) -> None:
        apart = np.arange(300) < 100
        wind = np.where(apart, 1.0, 0.0) + 0.5 * MIXED
        both = {"width_kms": wind, "log_nii_ha": wind}
        self.assertEqual(lr.split(both, apart, 0.05)["reading"], "wider and higher")
        self.assertEqual(lr.split({**both, "log_nii_ha": MIXED}, apart, 0.05)["reading"], "not both")
        self.assertEqual(lr.split({**both, "width_kms": -wind}, apart, 0.05)["reading"], "not both")
        self.assertEqual(lr.split(both, apart, 0.019)["reading"], "too few beams")
        self.assertEqual(lr.split(both, np.zeros(300, dtype=bool), 0.05)["reading"], "too few beams")

    def test_the_diagram_places_known_points(self) -> None:
        # An H II region, a Seyfert nucleus, and a point between the two curves.
        got = lr.diagram(np.array([-0.6, 0.6, -0.1]), np.array([-0.3, 1.0, -0.1]))
        self.assertEqual([got["star_forming"], got["beyond_starburst"], got["between"]], [1 / 3, 1 / 3, 1 / 3])

    def test_the_curves_part_points_just_beside_them(self) -> None:
        # At [N II]/H-alpha of -0.5 the curves stand at 0.1909 and 0.5611 in log [O III]/H-beta.
        got = lr.diagram(np.full(4, -0.5), np.array([0.18, 0.20, 0.55, 0.57]))
        self.assertEqual([got["star_forming"], got["between"], got["beyond_starburst"]], [0.25, 0.5, 0.25])

    def test_a_masked_width_or_equivalent_width_is_no_reading_and_a_moved_channel_is_refused(self) -> None:
        for name in ("Ha-6564", "Hb-4862"):
            with tempfile.TemporaryDirectory() as place:
                flux = np.full((25, 2, 2), 5.0)
                masks = {
                    "FLUX": np.zeros(flux.shape, int),
                    "SIGMA": np.zeros(flux.shape, int),
                    "EW": np.zeros(flux.shape, int),
                }
                masks["SIGMA"][23, 0, 0] = masks["EW"][23, 0, 1] = masks["FLUX"][24, 1, 0] = 1
                head = fits.Header(
                    {"C15": "Hb-4862", "C17": "OIII-5008", "C21": "OI-6302", "C24": name, "C25": "NII-6585"}
                )
                parts = [
                    fits.ImageHDU(flux, head, "EMLINE_GFLUX"),
                    fits.ImageHDU(np.ones(flux.shape), None, "EMLINE_GFLUX_IVAR"),
                ]
                parts += [fits.ImageHDU(mask, None, f"EMLINE_G{key}_MASK") for key, mask in masks.items()]
                parts.append(fits.ImageHDU(flux, None, "EMLINE_GEW"))
                fits.HDUList([fits.PrimaryHDU(), *parts]).writeto(Path(place) / "a.fits")
                with mock.patch.object(lr.sf, "MAPS_ROOT", Path(place)):
                    if name == "Hb-4862":
                        self.assertRaises(ValueError, lr.read_lines, "a.fits")
                        continue
                    got = lr.read_lines("a.fits")
            self.assertEqual(got["Ha-6564"]["shape_ok"].tolist(), [[False, False], [True, True]])
            self.assertEqual(got["NII-6585"]["snr"].tolist(), [[5.0, 5.0], [0.0, 5.0]])

    def test_a_line_mean_keeps_negative_fluxes_and_counts_shared_noise(self) -> None:
        flux = np.array([1.0, -3.0, 5.0, np.nan])
        got = lr.mean_flux(flux, np.array([1.0, 1.0, 2.0, np.nan]), np.ones(4, dtype=bool), 0.5)
        self.assertEqual((got["spaxels"], got["mean"]), (3, 1.0))
        self.assertAlmostEqual(got["error"], 4.0 / 3.0)


class GalaxyTest(unittest.TestCase):
    def test_each_selection_keeps_its_own_spaxels(self) -> None:
        # Columns 0 to 9 of a 40 by 40 field move with the stars, 10 to 19 against them by 300 km/s, 20 to 29 have
        # H-alpha and no [N II], and 30 to 39 have no H-alpha.  Rows 0 to 3 have no stellar velocity.
        rows, cols = np.indices((40, 40))
        shape = rows.shape
        no_stars, no_halpha = rows < 4, cols >= 30
        against = (cols >= 10) & (cols < 20)
        stars = {"velocity": np.zeros(shape), "mask": no_stars, "dispersion": np.full(shape, 100.0)}
        gas = {
            "velocity": np.where(against, 300.0, 0.0),
            "mask": no_halpha,
            "mask_dap": np.zeros(shape, dtype=bool),
            "dispersion": np.where(against, 90.0, 50.0),
        }
        maps = {"east": -0.5 * cols, "north": 0.5 * rows, "stellar": stars, "gas": gas}

        def line(flux: np.ndarray, good: np.ndarray) -> dict[str, np.ndarray]:
            return {"flux": flux, "snr": np.where(good, 10.0, 0.0)}

        every = np.ones(shape, dtype=bool)
        lines = {
            "Ha-6564": line(np.where(against, 1.0, 4.0), ~no_halpha),
            "NII-6585": line(np.where(against, 1.0, 1.0), cols < 20),
            "Hb-4862": line(np.full(shape, 1.0), every),
            "OIII-5008": line(np.full(shape, 0.5), rows >= 8),
            "OI-6302": line(np.full(shape, 0.1), against),
        }
        lines["Ha-6564"].update(shape_ok=every, ew=np.where(against, 2.0, 20.0))
        sums = {name: (np.where(cols < 30, 2.0, -1.0), np.ones(shape)) for name in ("OI-6302", "Ha-6564")}
        with (
            mock.patch.object(lr.ka, "read_fields", return_value=maps),
            mock.patch.object(lr, "read_lines", return_value=lines),
            mock.patch.object(lr, "read_sums", return_value=sums),
        ):
            got = lr.galaxy(({"plateifu": "built", "file": "built"}, False))
        self.assertEqual((got["halpha_spaxels"], got["used_spaxels"]), (1200, 800))
        sides = got["sides"]
        self.assertEqual([sides[k]["spaxels"] for k in ("with_the_stars", "against_the_stars")], [360, 360])
        self.assertEqual([sides[k]["diagram"]["spaxels"] for k in ("with_the_stars", "against_the_stars")], [320, 320])
        self.assertEqual(sides["with_the_stars"]["diagram"]["star_forming"], 1.0)
        self.assertEqual(sides["against_the_stars"]["diagram"]["between"], 1.0)
        self.assertAlmostEqual(sides["against_the_stars"]["halpha_light"], 360 / 2000)
        self.assertEqual(sides["with_the_stars"]["log_oi_ha"]["spaxels"], 0)
        self.assertEqual(got["against_the_stars"]["width_kms"]["medians"], [90.0, 50.0])
        self.assertEqual(got["against_the_stars"]["reading"], "wider and higher")
        summed = got["summed_without_a_line_cut"]
        self.assertEqual(
            {k: v["OI-6302"]["spaxels"] for k, v in summed.items()},
            {
                "with_the_stars": 720,
                "against_the_stars": 360,
                "no_halpha": 360,
            },
        )
        self.assertEqual(summed["no_halpha"]["OI-6302"]["mean"], -1.0)


if __name__ == "__main__":
    unittest.main()
