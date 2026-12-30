"""The PO175 joint score and map reading: peak fit, rules, calibration and the retained records."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import numpy as np
import pytest

EVIDENCE = Path(__file__).resolve().parents[1] / "docs" / "evidence" / "tess-tglc-star-model"
sys.path.insert(0, str(EVIDENCE))
import po175_sector as ps  # noqa: E402

RETAINED = EVIDENCE / "blind-s19-ccd3" / "po175-sector"


def synthetic(offset: tuple[float, float]) -> tuple[ps.Sector, np.ndarray]:
    """A moving source of unit weight images, displaced from the registered track by offset."""
    bins, size = 40, 64
    track = np.stack([np.linspace(20.0, 40.0, bins), np.full(bins, 30.0)], 1)
    yy, xx = np.mgrid[:size, :size]
    images = np.zeros((bins, size, size, 2))
    images[..., 1] = 1.0
    for index, (x, y) in enumerate(track + offset):
        images[index, ..., 0] = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / 2)
    cube = images[..., 0]
    sector = ps.Sector(59, cube, np.arange(bins.__float__()), track, np.arange(bins), ps.OFFSETS, None)
    return sector, images


class MapTest(unittest.TestCase):
    def test_peak_of_a_displaced_source(self) -> None:
        sector, images = synthetic((1.5, -2.0))
        values, further, used = ps.map_scores(sector, images, np.zeros(2), 1.0, np.array([[1.5, -2.0]]))
        fit = ps.fit_peak(values)
        self.assertEqual(used, 40)
        np.testing.assert_allclose(fit["position"], [1.5, -2.0], atol=0.3)
        self.assertFalse(fit["edge"])
        self.assertAlmostEqual(float(further[0]), fit["zmax"], delta=0.2)

    def test_source_near_the_map_edge_is_flagged(self) -> None:
        sector, images = synthetic((4.75, 0.0))
        values, _, _ = ps.map_scores(sector, images, np.zeros(2), 1.0)
        self.assertTrue(ps.fit_peak(values)["edge"])
        # A peak on the limit itself is inside: the sector 59 peak was admitted by this side of the rule.
        sector, images = synthetic((ps.EDGE_LIMIT, 0.0))
        values, _, _ = ps.map_scores(sector, images, np.zeros(2), 1.0)
        self.assertFalse(ps.fit_peak(values)["edge"])

    def test_strength_rule_counts_displaced_maps(self) -> None:
        displaced = np.arange(64.0)
        self.assertTrue(ps.passes(False, ps.reached(60.5, displaced)))
        self.assertFalse(ps.passes(False, ps.reached(60.0, displaced)))
        self.assertFalse(ps.passes(True, 0))


class WeightTest(unittest.TestCase):
    def test_a_bin_without_weight_leaves_the_map(self) -> None:
        sector, images = synthetic((0.0, 0.0))
        images[0, ..., :] = 0.0
        sector.offsets = np.array([[2.0, -2.0]])
        self.assertEqual(
            ps.weight_requirement(sector, images, 1.0),
            {"footprint_bins": 40, "map_bins": 39, "max_score_change": 0.0},
        )


class CalibrationTest(unittest.TestCase):
    def rows(self, spread_b: float) -> list[dict]:
        rows = []
        for name, scale in (("A", 1.0), ("B", spread_b)):
            for k in range(50):
                miss = scale * (k + 1) / 50
                rows.append({"set": name, "passes": 1, "x": miss, "y": 0.0, "dx": 0.0, "dy": 0.0, "sigma": 1.0})
        return rows

    def test_like_sets_calibrate(self) -> None:
        fit = ps.calibrate(self.rows(1.0))
        self.assertTrue(fit["calibrated"])
        self.assertAlmostEqual(fit["coverage"], 0.68)

    def test_wider_errors_in_set_b_fail(self) -> None:
        self.assertFalse(ps.calibrate(self.rows(3.0))["calibrated"])

    def test_too_few_plants_fail(self) -> None:
        rows = [r | {"passes": int(i < 10)} for i, r in enumerate(self.rows(1.0))]
        self.assertFalse(ps.calibrate(rows)["calibrated"])


class PlantTest(unittest.TestCase):
    def test_placement_follows_the_registered_sequence(self) -> None:
        sequence = np.array([0.7548776662466927, 0.5698402909980532])
        for k, name in ((1, "A"), (64, "A"), (65, "B"), (128, "B")):
            number, shift = ps.placement(k)
            self.assertEqual((ps.plant_set(k), number), (name, (k - 1) % 64))
            np.testing.assert_allclose(shift, 6 * np.modf(k * sequence)[0] - 3, atol=1e-12)


class SkyMatrixTest(unittest.TestCase):
    def test_columns_are_pixel_steps_and_rows_are_east_and_north(self) -> None:
        from astropy.wcs import WCS

        wcs = WCS(naxis=2)
        wcs.wcs.ctype = ["RA---TAN", "DEC--TAN"]
        wcs.wcs.crval, wcs.wcs.crpix = [60.0, 40.0], [1.0, 1.0]
        # East per x is -20 arcsec (flipped), east per y 3, north per x 5 and north per y 21: a transpose or
        # a lost cos(dec) changes every one of them.
        cd = np.array([[-20.0, 3.0], [5.0, 21.0]]) / 3600
        wcs.wcs.cd = cd
        np.testing.assert_allclose(ps.sky_matrix(wcs, np.zeros(2)), 3600 * cd, rtol=1e-3)


class PlantMapTest(unittest.TestCase):
    def test_a_plant_is_found_at_its_shift_and_the_partial_filter_equals_the_full_one(self) -> None:
        # 3-hour bins and a source that crosses 45 px, so that the background clean does not remove it.
        bins, rows, columns = 128, 48, 80
        times = np.arange(float(bins)) / 8
        t, y, x = np.ogrid[:bins, :rows, :columns]
        cube = np.sin(12.9898 * x + 78.233 * y + 37.719 * t + 0.01 * x * y * t) + 0.3 * np.cos(2.1 * t + 0.7 * x)
        track = np.stack([17.6 + 0.35 * np.arange(bins), np.full(bins, 24.0)], 1)
        sector = ps.Sector(59, cube, times, track, np.arange(bins), ps.OFFSETS, None)
        filtered = ps.Filter(cube, times)
        work = ps.Plant(sector, filtered, np.zeros((64, 2)), 0.0, 1.0, np.zeros(64), 1.0)
        # Plant 9 lies near (1.8, -2.2) px, so a swapped or negated axis moves the source by pixels.
        row = work((20.0, 9))
        _, shift = ps.placement(9)
        np.testing.assert_allclose([row["x"], row["y"]], shift, atol=0.5)
        np.testing.assert_allclose([row["dx"], row["dy"]], shift)

        import blind_s19_cross_search as xs

        trial = xs.gaussian_inject(cube, (track + shift)[None], 20.0, ps.SIGMA_PSF)
        np.testing.assert_allclose(filtered(trial), ps.fields(trial, times), rtol=1e-4, atol=1e-4)


class FalseLocalizationTest(unittest.TestCase):
    def test_both_rules_and_the_overlap(self) -> None:
        rows: list[dict] = [{"zmax": i, "dx": 40 * i, "dy": 40, "edge": 0} for i in range(64)]
        self.assertEqual(ps.false_localization(rows)["pass_both"], 4)
        # The strongest map at the edge leaves three; a map near the target and its neighbor are counted.
        rows[63]["edge"] = 1
        rows[0].update(dx=8, dy=8)
        rows[1].update(dx=12, dy=8)
        found = ps.false_localization(rows)
        self.assertEqual(
            (found["pass_both"], found["edge"], found["overlap_target"], found["neighbors_max"]), (3, 1, 1, 1)
        )


class OrbitDistanceTest(unittest.TestCase):
    def test_hand_computed_distances_with_and_without_a_sky_matrix(self) -> None:
        localize = {
            "59": {"position": [1.0, 2.0], "radius_px": 0.5},
            "86": {"offset_px": 3.0, "radius_px": 0.5},
        }
        geometry = {"59": {"sky": [[2.0, 1.0], [0.0, 3.0]], "arcsec_per_px": 10.0}, "86": {"arcsec_per_px": 10.0}}
        epochs = {
            "59": {"fits": {"f": {"covariance": [[4.0, 1.0], [1.0, 2.0]], "jpl_less_orbit": [1.0, -1.0]}}},
            "86": {"fits": {"f": {"covariance": [[4.0, 0.0], [0.0, 1.0]], "jpl_less_orbit": [3.0, 4.0]}}},
        }
        found = ps.orbit_distances(localize, geometry, epochs)
        # sky @ position = (4, 6), plus the shift (5, 5); the inverse covariance is [[2, -1], [-1, 4]] / 7.
        one = found["59"]["fits"]["f"]
        np.testing.assert_allclose(one["offset_east_north"], [5.0, 5.0])
        np.testing.assert_allclose(
            [one["sigma"], one["offset_arcsec"], one["offset_in_position_radii"]],
            [np.sqrt(100 / 7), np.sqrt(50), np.sqrt(2)],
        )
        # 3 px at 10 arcsec, less a shift of 5, over the major axis of 2.
        two = found["86"]["fits"]["f"]
        np.testing.assert_allclose(
            [two["major_arcsec"], two["minor_arcsec"], two["sigma_at_least"], two["offset_in_position_radii"]],
            [2.0, 1.0, 12.5, 5.0],
        )


class JointTest(unittest.TestCase):
    def test_maximized_controls_shrink_the_margin(self) -> None:
        draws = np.arange(64 * 8, dtype=float).reshape(64, 8)
        noise = np.sin(draws)
        single, maximum = noise[:, 0], noise.max(1)
        c59, c73 = np.cos(draws[:, 1]), np.cos(1.7 * draws[:, 2])
        fair = ps.joint_row((3.0, 2.0, 2.0), c59, c73, maximum)["three"]
        unfair = ps.joint_row((3.0, 2.0, 2.0), c59, c73, single)["three"]
        self.assertGreater(fair["control_mean"], unfair["control_mean"])
        self.assertLess(fair["J"] - fair["control_mean"], unfair["J"] - unfair["control_mean"])

    def test_a_constant_control_pairs_once(self) -> None:
        c59, c73 = np.cos(np.arange(64.0)), np.cos(1.7 * np.arange(64.0))
        row = ps.joint_row((7.6, 2.0, 2.0), c59, c73, np.full(64, 7.0))
        self.assertEqual(row["all_pairings"]["controls"], 64)
        self.assertAlmostEqual(row["all_pairings"]["D"], row["three"]["D"])
        # Under a constant control the growth is the excess over that constant and nothing else.
        self.assertAlmostEqual(row["three"]["D"] - row["two"]["D"], 0.6 / np.std(c59 + c73, ddof=1))
        self.assertFalse(ps.joint_row((7.0, 2.0, 2.0), c59, c73, np.full(64, 7.0))["grows"])

    def test_the_growth_rule_accepts_noise(self) -> None:
        c59, c73 = np.cos(np.arange(64.0)), np.cos(1.7 * np.arange(64.0))
        maxima = 6.0 + 0.3 * np.sin(2.3 * np.arange(64.0))
        self.assertTrue(ps.joint_row((maxima.max(), 2.0, 2.0), c59, c73, maxima)["grows"])
        found = ps.noise_reading((7.6, 2.0, 2.0), c59, c73, maxima)
        self.assertEqual(found["core_maxima_that_grow"], int((maxima > found["z19_at_d2"]).sum()))
        self.assertTrue(16 < found["core_maxima_that_grow"] < 48)

    @pytest.mark.audit
    def test_core_maxima_match_the_admission_threshold(self) -> None:
        reverse = ps.core_maxima(EVIDENCE / "blind-s19-ccd3" / "V4" / "peaks-reverse.tsv.gz")
        summary = (EVIDENCE / "blind-s19-ccd3" / "V4" / "admit-summary.txt").read_text()
        self.assertIn(f"R = {max(reverse.values()):.3f}", summary)


@contextmanager
def records() -> Iterator[Path]:
    """A copy of the retained records."""
    with tempfile.TemporaryDirectory() as name:
        copy = Path(name) / "records"
        shutil.copytree(RETAINED, copy)
        yield copy


class OrbitStateTest(unittest.TestCase):
    def test_elements_give_a_state_and_back(self) -> None:
        # A new process: po175_sector's path holds a rebound.py that would shadow the installed package here.
        code = (
            "import po175_sector_orbit as o\n"
            "e = dict(a_au=41.4, e=0.11, i_deg=17.8, node_deg=325.9, peri_deg=190.3, anomaly_deg=289.3)\n"
            "s = o.state_of(e)\n"
            "swapped = o.orbit.elements(o.state_of(e | dict(node_deg=190.3, peri_deg=325.9)))\n"
            "assert abs(swapped[3] - 190.3) < 1e-6 and abs(o.orbit.elements(s)[3] - 325.9) < 1e-6\n"
        )
        # The probe reads the package as the fit does, without the rebound.py of gororoba_quantum on its path. A
        # package that is absent skips; one that is present and fails to load fails the test.
        probe = (
            "import sys\n"
            "from pathlib import Path\n"
            f"own = Path({str(EVIDENCE.parents[2] / 'gororoba_quantum')!r}).resolve()\n"
            "sys.path[:] = [p for p in sys.path if Path(p).resolve() != own]\n"
            "try:\n"
            "    import rebound\n"
            "except ModuleNotFoundError as error:\n"
            "    sys.exit(77 if error.name == 'rebound' else 1)\n"
            "sys.exit(0 if callable(getattr(rebound, 'Simulation', None)) else 77)\n"
        )
        found = subprocess.run([sys.executable, "-c", probe], check=False, cwd=EVIDENCE)
        if found.returncode == 77:
            self.skipTest("astronomy REBOUND is not installed")
        self.assertEqual(found.returncode, 0, "the installed rebound fails to load")
        subprocess.run([sys.executable, "-c", code], check=True, cwd=EVIDENCE)


class CompareTest(unittest.TestCase):
    def test_a_changed_missing_or_added_value_is_found(self) -> None:
        kept = {"a": [1.0, 2.0], "b": {"count": 3, "share": None}}
        ps.compare({"a": [1.0, 2.0 + 1e-10], "b": {"count": 3, "share": None}}, kept, "record")
        for again in (
            {"a": [1.0, 2.001], "b": {"count": 3, "share": None}},
            {"a": [1.0], "b": {"count": 3, "share": None}},
            {"a": [1.0, 2.0], "b": {"count": 4, "share": None}},
            {"a": [1.0, 2.0], "b": {"count": 3, "share": 0.5}},
            {"a": [1.0, 2.0]},
        ):
            with self.subTest(again=again), self.assertRaisesRegex(ValueError, "differ"):
                ps.compare(again, kept, "record")

    def test_a_sector_without_a_calibration_has_counts_and_no_coverage(self) -> None:
        row = {"flux": f"{ps.FLUXES[0]}", "set": "B", "passes": "1", "x": "1", "y": "0", "dx": "0", "dy": "0"}
        plants = [row | {"sigma": "2"}, row | {"sigma": "0.5"}]
        first, second = (f"{flux}" for flux in ps.FLUXES)
        self.assertIsNone(ps.calibrate(plants)["K"])
        self.assertEqual(ps.coverage_by_flux(plants, None)[first], {"count": 2, "coverage": None})
        self.assertEqual(ps.coverage_by_flux(plants, 1.0)[first], {"count": 2, "coverage": 0.5})
        self.assertEqual(ps.coverage_by_flux(plants, 1.0)[second], {"count": 0, "coverage": None})


@pytest.mark.audit
class RetainedTest(unittest.TestCase):
    def test_records_recompute(self) -> None:
        ps.check_cmd(RETAINED)

    def test_a_changed_record_fails(self) -> None:
        with records() as copy:
            record = json.loads((copy / "joint.json").read_text())
            record["versions"]["core"]["three"]["D"] += 1e-4
            (copy / "joint.json").write_text(json.dumps(record))
            with self.assertRaisesRegex(ValueError, "differs"):
                ps.check_cmd(copy)

    def test_every_recomputed_value_of_localize_is_compared(self) -> None:
        kept = (RETAINED / "localize.json").read_text()
        keys = ("zmax", "position", "sigma", "K", "coverage", "radius_px", "offset_px", "z_on_track", "bins")
        changes: list[tuple[str, ...]] = [
            ("59", key) for key in (*keys, "reached", "set_b", "offset_arcsec_east_north")
        ]
        changes += [("73", "displaced_maximum", "max"), ("86", "plants", "0.68", "q05")]
        changes += [("86", "plants", "1.36", "excluded_share")]
        with records() as copy:
            for sector, *parents, leaf in changes:
                record = json.loads(kept)
                node = record["sectors"][sector]
                for part in parents:
                    node = node[part]
                if isinstance(node[leaf], list):
                    node[leaf][0] += 1e-3
                else:
                    node[leaf] += 1 if isinstance(node[leaf], int) else 1e-3
                (copy / "localize.json").write_text(json.dumps(record))
                with self.subTest(key=leaf), self.assertRaisesRegex(ValueError, "differs"):
                    ps.check_localize(copy)
            record = json.loads(kept)
            del record["sectors"]["73"]
            (copy / "localize.json").write_text(json.dumps(record))
            with self.assertRaisesRegex(ValueError, "differs"):
                ps.check_localize(copy)

    def test_a_changed_displaced_peak_or_orbit_distance_fails(self) -> None:
        with records() as copy:
            table = (copy / "displaced-peaks.tsv").read_text().splitlines()
            flipped = [table[0], *(line[:-1] + ("0" if line.endswith("1") else "1") for line in table[1:])]
            (copy / "displaced-peaks.tsv").write_text("\n".join(flipped) + "\n")
            with self.assertRaisesRegex(ValueError, "displaced"):
                ps.check_cmd(copy)
        with records() as copy:
            record = json.loads((copy / "orbit-distance.json").read_text())
            record["epochs"]["59"]["fits"]["A ZTF"]["covariance"][0][0] *= 1.01
            (copy / "orbit-distance.json").write_text(json.dumps(record))
            with self.assertRaisesRegex(ValueError, "orbit"):
                ps.check_cmd(copy)

    def test_a_moved_plant_fails(self) -> None:
        with records() as copy:
            table = (copy / "plants.tsv").read_text()
            (copy / "plants.tsv").write_text(table.replace("59\tA\t64\t", "59\tB\t64\t", 1))
            with self.assertRaisesRegex(ValueError, "placement"):
                ps.check_cmd(copy)


if __name__ == "__main__":
    unittest.main()
