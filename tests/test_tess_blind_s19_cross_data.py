"""Seed-free test of the cross-sector family's neighbour rule: a partner within the radius on the masked bins counts."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model"))

import blind_s19_cross_data as cd  # noqa: E402

BINS = 12


def tracks_with_partners() -> tuple[list[np.ndarray], list[np.ndarray], np.ndarray]:
    """Four members in two pairs. Partners differ by 0.5 px on bins 0 to 10 and by 3 px on bin 11, which the members'
    masks leave out (the member is far off the cutout there)."""
    base = np.zeros((4, BINS, 2))
    base[2:] += 100.0
    base[:, :, 1] += np.arange(BINS)[None, :]
    track = base.copy()
    track[1, :, 0] += 0.5
    track[3, :, 0] += 0.5
    track[1, 11, 0] += 2.5
    track[3, 11, 0] += 2.5
    mask = np.ones((4, BINS), bool)
    mask[:, 11] = False
    return [track.astype(np.float32)], [mask], np.array([1, 0, 3, 2])


class NeighbourRuleTest(unittest.TestCase):
    def test_search_alone_misses_a_partner_that_drifts_on_an_unmasked_anchor_bin(self):
        xy, masks, _ = tracks_with_partners()
        anchors = [np.array([0, 5, 11])]
        self.assertFalse(cd.neighbour_ok(xy, masks, anchors).any())

    def test_partner_test_settles_it_on_the_masked_bins(self):
        xy, masks, partner = tracks_with_partners()
        anchors = [np.array([0, 5, 11])]
        self.assertTrue(cd.neighbour_ok(xy, masks, anchors, partner=partner).all())

    def test_partner_beyond_the_radius_on_a_masked_bin_fails(self):
        xy, masks, partner = tracks_with_partners()
        xy[0][1, 4, 0] += 2.0
        xy[0][3, 4, 0] += 2.0
        anchors = [np.array([0, 5, 11])]
        self.assertFalse(cd.neighbour_ok(xy, masks, anchors, partner=partner).any())

    def test_a_member_is_never_its_own_partner(self):
        xy, masks, _ = tracks_with_partners()
        anchors = [np.array([0, 5, 11])]
        self.assertFalse(cd.neighbour_ok(xy, masks, anchors, partner=np.arange(4)).any())


class PartnerPoolTest(unittest.TestCase):
    def test_chunked_partner_test_matches_one_chunk(self) -> None:
        rng = np.random.default_rng(7)
        xy = [rng.normal(0.0, 0.3, size=(9, 5, 2)).astype(np.float32) for _ in range(2)]
        masks = [np.ones((9, 5), bool) for _ in range(2)]
        partner = np.array([1, 0, 3, 2, 5, 4, 7, 6, 8])
        whole = cd.partner_ok(xy, masks, partner, chunk=9)
        np.testing.assert_array_equal(cd.partner_ok(xy, masks, partner, chunk=2), whole)
        self.assertFalse(whole[8])


if __name__ == "__main__":
    unittest.main()
