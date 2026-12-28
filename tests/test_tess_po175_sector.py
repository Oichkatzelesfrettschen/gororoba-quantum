"""The PO175 joint score and map reading: peak fit, rules, calibration and the retained records."""

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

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

    def test_core_maxima_match_the_admission_threshold(self) -> None:
        reverse = ps.core_maxima(EVIDENCE / "blind-s19-ccd3" / "V4" / "peaks-reverse.tsv.gz")
        summary = (EVIDENCE / "blind-s19-ccd3" / "V4" / "admit-summary.txt").read_text()
        self.assertIn(f"R = {max(reverse.values()):.3f}", summary)


class RetainedTest(unittest.TestCase):
    def test_records_recompute(self) -> None:
        ps.check_cmd(RETAINED)

    def test_a_changed_record_fails(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            copy = Path(name) / "records"
            shutil.copytree(RETAINED, copy)
            record = json.loads((copy / "joint.json").read_text())
            record["versions"]["core"]["three"]["D"] += 1e-4
            (copy / "joint.json").write_text(json.dumps(record))
            with self.assertRaisesRegex(ValueError, "differs"):
                ps.check_cmd(copy)

    def test_a_moved_plant_fails(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            copy = Path(name) / "records"
            shutil.copytree(RETAINED, copy)
            table = (copy / "plants.tsv").read_text()
            (copy / "plants.tsv").write_text(table.replace("59\tA\t64\t", "59\tB\t64\t", 1))
            with self.assertRaisesRegex(ValueError, "placement"):
                ps.check_cmd(copy)


if __name__ == "__main__":
    unittest.main()
