"""The overlap rule of the best-member follow-up against a count place by place."""

import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model/injections-moving-sun"
sys.path.insert(0, str(HERE))

import best_member_eight as eight  # noqa: E402
import best_member_follow_up as bm  # noqa: E402
import noise_rank  # noqa: E402


def line(start: tuple[int, int], step: tuple[float, float], bins: int = 12) -> np.ndarray:
    return np.rint(np.array(start) + np.arange(bins)[:, None] * np.array(step)).astype(np.int64)


def test_shared_bins_counts_each_place() -> None:
    tracks = np.array([line((10, 10), (1, 0)), line((12, 9), (1, 0.5)), line((3, 20), (0, -1))])
    best, reach = tracks[1], 9
    got = bm.shared_bins(tracks, best, reach)
    want = np.zeros_like(got)
    for dy in range(-reach, reach + 1):
        for dx in range(-reach, reach + 1):
            near = np.abs(tracks + [dx, dy] - best).max(axis=2) <= bm.NEAR_PX
            want[reach + dy, reach + dx] = near.sum(axis=1).max()
    inner = slice(bm.NEAR_PX, -bm.NEAR_PX)
    np.testing.assert_array_equal(got[inner, inner], want[inner, inner])


def test_a_group_moved_along_itself_still_meets_the_body() -> None:
    """Members side by side: moved by their spacing, the group puts a neighbor on the body, far outside a circle."""
    tracks = np.array([line((x, 0), (1, 1)) for x in range(0, 60, 5)])
    shared = bm.shared_bins(tracks, tracks[0], 40)
    if shared[40, 40 - 30] != 12 or shared[40 + 20, 40 + 20 - 1] >= 12:
        raise AssertionError((shared[40, 10], shared[60, 59]))


def test_members_near_a_peak_in_blocks_equal_the_cross_search() -> None:
    import blind_s19_cross_search as xs

    rng = np.random.default_rng(34408)
    times = np.linspace(0.0, 20.0, 30)
    slopes = np.array([1.0, 0.5]) + rng.normal(0, 0.02, (57, 1, 2))
    pixels = (rng.uniform(20, 23, (57, 1, 2)) + slopes * times[None, :, None]).astype(np.float32)
    pixels[5, 3] = np.nan
    for peak in ((32, 26), (31, 27), (200, 5)):
        want = xs.members_near_peak(pixels, times, 10.0, peak, 7)
        got = bm.members_near_peak(pixels, times, 10.0, peak, 7, block=10)
        if got != want:
            raise AssertionError((peak, got, want))


def test_shared_bins_on_the_card_equal_the_count_on_the_host() -> None:
    torch = pytest.importorskip("torch")
    tracks = np.array([line((x, 2 * x), (1, 0.3 * x)) for x in range(7)])
    got = eight.shared_bins(torch, "cpu", tracks, tracks[3], 40, block=3)
    np.testing.assert_array_equal(got.numpy(), bm.shared_bins(tracks, tracks[3], 40))


def test_the_eight_orientations_differ_and_keep_lengths() -> None:
    step = np.array([3, 1])
    seen = {tuple(step @ turn) for turn in eight.TURNS}
    if len(seen) != 8 or {x * x + y * y for x, y in seen} != {10}:
        raise AssertionError(seen)


def test_the_cut_is_the_largest_that_one_percent_pass() -> None:
    p = np.concatenate([np.full(10, 0.004), np.full(5, 0.0071), np.full(985, 0.5)])
    if (noise_rank.cut(p), noise_rank.cut(p[10:])) != (0.007, 0.01):
        raise AssertionError((noise_rank.cut(p), noise_rank.cut(p[10:])))
