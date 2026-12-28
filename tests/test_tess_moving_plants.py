"""Bounded oracles for the pre-background moving source search."""

import unittest

import numpy as np

from tess import moving_plants as mp


class TestMovingPlants(unittest.TestCase):
    def test_scheduled_positions_are_disjoint_from_calibration(self):
        self.assertEqual((len(mp.SITES), len(mp.HELD)), (40, 8))
        self.assertEqual(len(set(mp.SITES)), 40)
        self.assertEqual(len(mp.MOTIONS) * len(mp.OFFSETS), 150)
        self.assertEqual(len(mp.HELD) * len(mp.MOTIONS) * len(mp.FACTORS), 144)
        self.assertEqual(mp.BOX, 15)

    def test_finite_footprint_conserves_flux_on_a_fresh_copy(self):
        cube = np.full((3, 20, 20), 7.0)
        xy = np.array([[8, 9], [10, 9.5], [11.3, 10.2]])
        delta = mp.plant(cube, xy, 1.2) - cube
        np.testing.assert_allclose(delta.sum((1, 2)), 1.2, rtol=0, atol=1e-13)
        np.testing.assert_array_equal(mp.plant(cube, xy, 0.0), cube)
        self.assertTrue(np.all(cube == 7.0))
        self.assertEqual(np.unravel_index(delta[0].argmax(), delta[0].shape), (9, 8))
        with self.assertRaises(ValueError):
            mp.plant(cube, xy - 5, 1.2)

    def test_selection_finds_displaced_path_without_a_truth_argument(self):
        scores = np.zeros((4, 27, 27))
        paths = np.array([[[10, 12], [10, 12], [10, 12], [10, 12]], [[9, 12], [11, 12], [13, 12], [15, 12]]])
        scores[np.arange(4), 11, [10, 12, 14, 16]] = 3
        peak, mode, offset = mp.select(scores, np.ones_like(scores), paths)
        self.assertEqual((peak, mode, offset), (6.0, 1, [1, -1]))
        scores[:, 12, 10] = 4
        self.assertEqual(mp.select(scores, np.ones_like(scores), paths)[1], 0)
        with self.assertRaises(ValueError):
            mp.select(scores, np.zeros_like(scores), paths)

    def test_rank_ties_paired_alarms_and_localization(self):
        controls = list(range(19))
        self.assertEqual(mp.tail(19, controls), 0.05)
        self.assertEqual(mp.tail(18, controls), 0.1)
        null = {"site": 2, "bins": [1, 2], "score": 10, "available": True}
        row = dict(null, score=19, max_error_px=1.5)
        self.assertEqual(mp.classify(row, null, controls), "recovered")
        self.assertEqual(mp.classify(dict(row, max_error_px=1.51), null, controls), "wrong_path")
        self.assertEqual(mp.classify(dict(row, score=18), null, controls), "below_threshold")
        self.assertEqual(mp.classify(row, dict(null, score=20), controls), "unplanted_alarm")
        self.assertEqual(mp.classify(row, null, controls[:-1]), "uncalibrated")
        self.assertEqual(mp.classify(row, dict(null, available=False), controls), "unavailable")
        with self.assertRaises(ValueError):
            mp.classify(row, dict(null, bins=[2]), controls)
        with self.assertRaises(ValueError):
            mp.tail(19, controls[:-1])

    def test_clipped_tie_changes_location_without_replacing_the_detection_score(self):
        paths = np.full((1, 4, 2), 12.0)
        f = np.zeros((4, 25, 25))
        f[:, 12, 11] = 3.0
        f[:, 12, 13] = 20.0
        w = np.ones_like(f)
        clipped = np.minimum(f, mp.HUBER_C)
        peak = mp.select(clipped, w, paths)
        fit = mp.local_fit(clipped, f, w, paths)
        self.assertEqual(peak, (2 * mp.HUBER_C, 0, [-1, 0]))
        self.assertEqual(fit["offset"], [1, 0])
        self.assertEqual((fit["huber_ties"], fit["raw_ties"]), (2, 1))
        self.assertEqual((fit["winner_clipped_bins"], fit["fully_clipped_tracks"]), (4, 2))
        self.assertEqual(fit["huber_cap"], peak[0])
        self.assertEqual(fit["raw_score"], 40.0)
        self.assertEqual(mp.select(clipped, w, paths), peak)

    def test_short_series_has_no_measurement(self):
        result = mp.search(np.ones((6, 57, 57)), np.arange(6) / 8, np.full((6, 6, 2), 28.0))
        self.assertFalse(result["available"])
        self.assertNotIn("score", result)

    def test_supplement_rejects_changed_pixels_or_zero_flux_maxima(self):
        nulls = [{"site": i, "score": 1.5} for i in range(len(mp.SITES))]
        zero = [dict(nulls[i], factor=0.0, truth=0) for i in mp.HELD]
        original = {"inputs": {"used": 335}, "nulls": nulls}
        mp.validate_controls(nulls, zero, original, original["inputs"])
        with self.assertRaises(ValueError):
            mp.validate_controls(nulls, zero, original, {"used": 334})
        with self.assertRaises(ValueError):
            mp.validate_controls(nulls, zero[1:], original, original["inputs"])
        zero[0]["score"] = 1.51
        with self.assertRaises(ValueError):
            mp.validate_controls(nulls, zero, original, original["inputs"])
