"""Nulls that keep the order of the time bins, and the leading component of the offset tracks, on retained GLS arrays.

Every number comes from the inverse-variance share of a bin in the S/N of its track, c = a w / sqrt(sum w), whose sum
over the bins of a track is the S/N of that track. No random number enters: the sign null is enumerated, and the
exchange null is a convolution on a grid whose rounding bounds each tail probability from above.

A bin that a track does not hold has share 0 and stays out of every median over tracks.
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
from parallel import ordered_map  # noqa: E402

BINS = HERE / "gls-bins"
OUT = HERE / "bin-order"
VARIANTS = (
    "tno2-19-gls-gap",
    "tno2-59-gls-gap",
    "tno2-73-gls-gap",
    "ed138-39-gls-gap",
    "ed138-66-gls-gap",
    "tno2-19-gls-tmax3",
    "tno2-59-gls-tmax3",
    "tno2-73-gls-tmax3",
    "ed138-39-gls-tmax3",
    "ed138-66-gls-tmax3",
)
SPENT = ("tno2-19-gls", "tno2-59-gls", "tno2-73-gls", "ed138-39-gls", "ed138-66-gls")
HELDOUT = ("ed138-12-gls", "ed138-104-gls")
OFFSETS = slice(1, 85)
FORWARD, REVERSE = 0, 85
GAP_DAYS, WIDTH, EDGE = 0.5, 10, 12
LENGTHS = (8, 16)
LEVEL = 0.05
STEP = 0.005
FLOOR = 1e-12
LOW_BITS = 16
FUZZ = 1e-9
LAGS = (1.5, 5.0)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def shares_of(
    amplitude: np.ndarray, variance: np.ndarray, time: np.ndarray, name: str
) -> tuple[np.ndarray, np.ndarray]:
    """Share of each bin in the S/N of each track (NaN where the track holds no bin), and the times of the kept bins."""
    require(amplitude.shape[0] == 86 and amplitude.shape == variance.shape, f"{name}: expected 86 tracks")
    require(len(time) > 0 and bool(np.all(np.diff(time) > 0)), f"{name}: the bin times are not increasing")
    good = np.isfinite(amplitude) & np.isfinite(variance) & (variance > 0)
    held = good[OFFSETS].any(axis=0)
    amplitude, variance, good, time = amplitude[:, held], variance[:, held], good[:, held], time[held]
    weight = np.where(good, 1 / np.where(good, variance, 1), 0)
    total = weight.sum(axis=1, keepdims=True)
    require(bool(np.all(total > 0)), f"{name}: a track holds no bin")
    return np.where(good, np.where(good, amplitude, 0) * weight / np.sqrt(total), np.nan), time


def shares(name: str) -> tuple[np.ndarray, np.ndarray]:
    with np.load(BINS / f"{name}.npz") as data:
        return shares_of(data["amplitudes"], data["variances"], data["time"], name)


def filled(share: np.ndarray) -> np.ndarray:
    return np.nan_to_num(share, nan=0.0)


def level(share: np.ndarray) -> np.ndarray:
    """Median of the offset tracks that hold each bin."""
    return np.nanmedian(share[OFFSETS], axis=0)


def segments(time: np.ndarray) -> list[tuple[int, int]]:
    """Runs of bins between gaps longer than GAP_DAYS, as half-open index ranges."""
    cuts = [0, *(int(k) + 1 for k in np.flatnonzero(np.diff(time) > GAP_DAYS)), len(time)]
    return list(itertools.pairwise(cuts))


def blocks(time: np.ndarray, length: int) -> list[np.ndarray]:
    """Blocks of consecutive bins inside one segment: n // length blocks of nearly equal size, at least one."""
    out: list[np.ndarray] = []
    for lo, hi in segments(time):
        out += np.array_split(np.arange(lo, hi), max(1, (hi - lo) // length))
    return out


def block_sums(share: np.ndarray, parts: list[np.ndarray]) -> np.ndarray:
    return np.stack([filled(share)[:, part].sum(axis=1) for part in parts], axis=1)


def sign_tails(sums: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Upper and two-sided tail of each row's sum over all sign vectors of its blocks.

    Every sign vector is listed; a sum within 1e-12 of the L1 norm of the track's sum counts as reaching it.
    """
    count = sums.shape[1]
    require(count <= 26, f"{count} blocks are too many to enumerate")
    low = min(count, LOW_BITS)
    grid = np.array(list(itertools.product((1.0, -1.0), repeat=low)))
    partial = grid @ sums[:, :low].T
    # The first sign vector is all plus, so the track's own sum takes the rounding of every other one.
    total = partial[0] + np.ones(count - low) @ sums[:, low:].T
    slack = 1e-12 * np.abs(sums).sum(axis=1)
    upper = np.zeros(len(sums))
    two = np.zeros(len(sums))
    for rest in itertools.product((1.0, -1.0), repeat=count - low):
        value = partial + np.array(rest) @ sums[:, low:].T
        upper += (value >= total - slack).sum(axis=0)
        two += (np.abs(value) >= np.abs(total) - slack).sum(axis=0)
    return upper / 2.0**count, two / 2.0**count


def exchange_tails(pool: np.ndarray, rows: np.ndarray, own: list[int | None]) -> list[dict[str, float]]:
    """Tails of each row's sum under composites that draw every block from a track of the pool, own track left out.

    A block value x is placed at the grid cell above it for the upper tail and below it for the lower tail, so the
    composite sum is bounded on the safe side and each reported tail is an upper bound of the true one.
    """
    tracks, count = pool.shape
    base = pool.min(axis=0)
    cells = (pool - base) / STEP
    aim = (rows - base) / STEP
    size = 1 << int(np.ceil(np.log2(np.ceil(cells.max(axis=0) + 1).sum() + count + 2)))
    frequency = -2j * np.pi * np.arange(size // 2 + 1) / size
    left = np.array([tracks if skip is None else tracks - 1 for skip in own])
    require(bool(np.all(left > 0)), "the pool is empty once the own track is left out")
    # FUZZ moves a value that floating point puts on a cell boundary toward the tail, never away from it.
    sides = {
        "upper": (np.ceil(cells + FUZZ), np.floor(aim - FUZZ).sum(axis=1)),
        "lower": (np.floor(cells - FUZZ) + 1, np.ceil(aim + FUZZ).sum(axis=1) + count),
    }
    tails: dict[str, list[float]] = {}
    for name, (index, at) in sides.items():
        spectra = np.ones((len(rows), size // 2 + 1), complex)
        for block in range(count):
            phases = np.exp(np.outer(index[:, block], frequency))
            every = phases.sum(axis=0)
            for k, skip in enumerate(own):
                spectra[k] *= (every if skip is None else every - phases[skip]) / left[k]
        tails[name] = []
        for spectrum, a in zip(spectra, at, strict=True):
            mass = np.clip(np.fft.irfft(spectrum, size), 0, None)
            cut = int(min(max(a, -1), size))
            tail = mass[max(cut, 0) :].sum() if name == "upper" else mass[: cut + 1].sum()
            tails[name].append(min(max(float(tail), FLOOR), 1.0))
    out = []
    for k, (row, skip) in enumerate(zip(rows, own, strict=True)):
        keep = np.ones(tracks, bool)
        if skip is not None:
            keep[skip] = False
        mean, spread = pool[keep].mean(axis=0).sum(), np.sqrt(pool[keep].var(axis=0).sum())
        require(spread > 0, "the pool has no spread")
        out.append(
            {
                "z": float((row.sum() - mean) / spread),
                "upper": tails["upper"][k],
                "lower": tails["lower"][k],
                "two": min(2 * min(tails["upper"][k], tails["lower"][k]), 1.0),
            }
        )
    return out


def rounded(value: float, digits: int = 2) -> float:
    return round(float(value), digits) + 0.0


def probability(value: float) -> float:
    return float(f"{float(value):.2g}")


def centered(share: np.ndarray) -> np.ndarray:
    """Each held bin less the median of the offset tracks that hold it; an offset track is left out of its own."""
    offsets = share[OFFSETS]
    out = share - level(share)
    for k in range(len(offsets)):
        out[k + 1] = offsets[k] - np.nanmedian(np.delete(offsets, k, axis=0), axis=0)
    return out


def scatter_over_null(sums: np.ndarray) -> float:
    """Root mean square of the offset sums about their mean, over the root mean square null deviation of the signs."""
    total = sums[OFFSETS].sum(axis=1)
    return float(np.sqrt(np.mean((total - total.mean()) ** 2) / np.mean((sums[OFFSETS] ** 2).sum(axis=1))))


def scatter(total: np.ndarray) -> float:
    return float(1.4826 * np.median(np.abs(total - np.median(total))))


def calibrated(total: np.ndarray, track: float) -> float:
    spread = scatter(total)
    require(spread > 0, "the offset sums have no spread to calibrate against")
    return float((track - np.median(total)) / spread)


def nulls(share: np.ndarray, time: np.ndarray, length: int) -> dict[str, Any]:
    parts = blocks(time, length)
    plain, level = block_sums(share, parts), block_sums(centered(share), parts)
    upper, two = sign_tails(level)
    require(bool(np.all((level**2).sum(axis=1) > 0)), "a track has no block sum to flip")
    z = level.sum(axis=1) / np.sqrt((level**2).sum(axis=1))
    pool = plain[OFFSETS]
    exchange = exchange_tails(pool, np.vstack([plain[[FORWARD, REVERSE]], pool]), [None, None, *range(len(pool))])
    difference = np.vstack([plain[FORWARD] - plain[REVERSE], plain[1:43] - plain[43:85]])
    d_upper, d_two = sign_tails(difference)
    require(bool(np.all((difference**2).sum(axis=1) > 0)), "a pair of tracks has no difference to flip")
    d_z = difference.sum(axis=1) / np.sqrt((difference**2).sum(axis=1))
    return {
        "blocks": len(parts),
        "sign": {
            "scatter_over_null": rounded(scatter_over_null(level)),
            "scatter_over_null_uncentered": rounded(scatter_over_null(plain)),
            "offsets_below_level": int((two[OFFSETS] <= LEVEL).sum()),
            "forward": {"z": rounded(z[FORWARD]), "p": probability(upper[FORWARD])},
            "reverse": {"z": rounded(z[REVERSE]), "p": probability(upper[REVERSE])},
        },
        "exchange": {
            "offsets_below_level": sum(entry["two"] <= LEVEL for entry in exchange[2:]),
            "forward": {"z": rounded(exchange[0]["z"]), "p": probability(exchange[0]["upper"])},
            "reverse": {"z": rounded(exchange[1]["z"]), "p": probability(exchange[1]["upper"])},
        },
        "contrast": {
            "z": rounded(d_z[0]),
            "p": probability(d_upper[0]),
            "pairs_below_level": int((d_two[1:] <= LEVEL).sum()),
        },
    }


def edge_bins(time: np.ndarray) -> np.ndarray:
    """Bins within EDGE bins of the start or the end of a segment."""
    near = np.zeros(len(time), bool)
    for lo, hi in segments(time):
        near[lo : min(lo + EDGE, hi)] = True
        near[max(hi - EDGE, lo) : hi] = True
    return near


def leading(share: np.ndarray) -> tuple[np.ndarray, float]:
    """First right singular vector of the offset shares, its largest entry positive, and its share of the squares."""
    _, singular, rows = np.linalg.svd(filled(share)[OFFSETS], full_matrices=False)
    profile = rows[0] * np.sign(rows[0][np.argmax(np.abs(rows[0]))])
    return profile, float(singular[0] ** 2 / (singular**2).sum())


def component(share: np.ndarray, time: np.ndarray) -> dict[str, Any]:
    """Leading singular component of the offset shares, and the scores after it is taken out of every track."""
    full = filled(share)
    profile, part = leading(share)
    largest = np.sort(np.argsort(-np.abs(profile), kind="stable")[:WIDTH])
    near = edge_bins(time)
    rest = full - np.outer(full @ profile, profile)
    total, left = full[OFFSETS].sum(axis=1), rest[OFFSETS].sum(axis=1)
    return {
        "share_of_squares": rounded(part, 3),
        "largest_bins": [int(k) for k in largest],
        "largest_bins_near_an_edge": int(near[largest].sum()),
        "fraction_of_bins_near_an_edge": rounded(near.mean(), 3),
        "offset_median": [rounded(np.median(total)), rounded(np.median(left))],
        "offset_scatter": [rounded(scatter(total)), rounded(scatter(left))],
        "forward": [rounded(calibrated(total, full[FORWARD].sum())), rounded(calibrated(left, rest[FORWARD].sum()))],
        "reverse": [rounded(calibrated(total, full[REVERSE].sum())), rounded(calibrated(left, rest[REVERSE].sum()))],
    }


def windows(share: np.ndarray, time: np.ndarray) -> list[dict[str, Any]]:
    """Sum of the per-bin offset medians over the WIDTH bins after each gap, against windows that share no such bin.

    A segment shorter than WIDTH lets the window run into the next one, so the part inside the segment is given too.
    """
    middle, full = level(share), filled(share)
    parts = segments(time)
    after = [lo for lo, _ in parts[1:]]
    clear = [k for k in range(len(time) - WIDTH + 1) if all(k + WIDTH <= gap or k >= gap + WIDTH for gap in after)]
    require(bool(clear) or not after, "no control window is clear of the gaps")
    control = [float(middle[k : k + WIDTH].sum()) for k in clear]
    out = []
    for gap, end in parts[1:]:
        keep = np.ones(len(time), bool)
        keep[gap : gap + WIDTH] = False
        inside = slice(gap, min(gap + WIDTH, end))
        out.append(
            {
                "gap_days": rounded(time[gap] - time[gap - 1]),
                "common_part": rounded(middle[gap : gap + WIDTH].sum()),
                "bins_inside_the_segment": inside.stop - inside.start,
                "common_part_inside_the_segment": rounded(middle[inside].sum()),
                "control_range": [rounded(min(control)), rounded(max(control))],
                "offset_median_without": rounded(np.median(full[OFFSETS][:, keep].sum(axis=1))),
            }
        )
    return out


def single_bin(share: np.ndarray) -> float:
    return scatter_over_null(block_sums(centered(share), [np.array([k]) for k in range(share.shape[1])]))


def field(name: str) -> dict[str, Any]:
    share, time = shares(name)
    return {
        "bins": len(time),
        "segments": [hi - lo for lo, hi in segments(time)],
        "single_bin_scatter_over_null": rounded(single_bin(share)),
        "nulls": {str(length): nulls(share, time, length) for length in LENGTHS},
        "component": component(share, time),
        "common_part": rounded(level(share).sum()),
        "windows": windows(share, time),
    }


def split(track: np.ndarray, near: np.ndarray) -> dict[str, float]:
    return {"edge": rounded(track[near].sum()), "rest": rounded(track[~near].sum()), "all": rounded(track.sum())}


def bin_reading(name: str, at: float) -> dict[str, Any]:
    """S/N of one bin on each track, and the bin times of the run inside the background lags on either side."""
    with np.load(BINS / f"{name}.npz") as data:
        amplitude, variance, time = data["amplitudes"], data["variances"], data["time"]
    column = int(np.flatnonzero(time == at)[0])
    ratio = amplitude[:, column] / np.sqrt(variance[:, column])
    lag = time - at
    return {
        "bin_snr": {
            "forward": rounded(ratio[FORWARD], 1),
            "offset_largest": rounded(np.nanmax(np.abs(ratio[OFFSETS])), 1),
            "offset_median": rounded(np.nanmedian(np.abs(ratio[OFFSETS])), 1),
        },
        "bin_times_in_the_lags": [
            int(((lag >= -LAGS[1]) & (lag <= -LAGS[0])).sum()),
            int(((lag >= LAGS[0]) & (lag <= LAGS[1])).sum()),
        ],
    }


def from_an_edge(time: np.ndarray, k: int) -> int:
    return int(min(min(abs(lo - k), abs(hi - 1 - k)) for lo, hi in segments(time)))


def edges(name: str) -> dict[str, Any]:
    """Split of each track's S/N into the edge bins and the rest. Written after the held-out run; exploratory."""
    share, time = shares(name)
    full, near = filled(share), edge_bins(time)
    offsets = full[OFFSETS]
    inside, outside = offsets[:, near].sum(axis=1), offsets[:, ~near].sum(axis=1)
    profile, _ = leading(share)
    loading = full @ profile
    squares = (offsets**2).sum(axis=0)
    top, heavy = int(np.argmax(np.abs(full[FORWARD]))), int(np.argmax(squares))
    runs = [int(near[k : k + WIDTH].sum()) for lo, hi in segments(time) for k in range(lo, hi - WIDTH + 1)]
    require(bool(runs), f"{name}: no segment holds a run of {WIDTH} bins")
    without = full - np.outer(loading, profile)
    kept = np.arange(len(time)) != heavy
    fewer = nulls(share[:, kept], time[kept], LENGTHS[0])
    return {
        "fraction_of_bins": rounded(near.mean(), 3),
        "runs_with_seven_edge_bins": rounded(float(np.mean([r >= 7 for r in runs])), 3),
        "component_squares_in_edge_bins": rounded((profile[near] ** 2).sum(), 3),
        "loading": {
            "forward": rounded(loading[FORWARD]),
            "offset_mean": rounded(loading[OFFSETS].mean()),
            "offset_spread": rounded(loading[OFFSETS].std()),
        },
        "offset_variance": {
            "edge": rounded(inside.var()),
            "rest": rounded(outside.var()),
            "all": rounded(offsets.sum(axis=1).var()),
            "edge_without_the_component": rounded(without[OFFSETS][:, near].sum(axis=1).var()),
            "all_without_the_component": rounded(without[OFFSETS].sum(axis=1).var()),
        },
        "forward": split(full[FORWARD], near),
        "reverse": split(full[REVERSE], near),
        "largest_forward_bin": {"share": rounded(full[FORWARD, top]), "bins_from_an_edge": from_an_edge(time, top)},
        "heaviest_offset_bin": {
            "share_of_offset_squares": rounded(squares[heavy] / squares.sum(), 3),
            "share_of_component_squares": rounded(profile[heavy] ** 2, 3),
            **bin_reading(name, float(time[heavy])),
            "bins_from_an_edge": from_an_edge(time, heavy),
            "forward_share": rounded(full[FORWARD, heavy]),
            "without_it": {
                "single_bin_scatter_over_null": rounded(single_bin(share[:, kept])),
                "sign_forward_z": fewer["sign"]["forward"]["z"],
                "contrast_z": fewer["contrast"]["z"],
                "pairs_below_level": fewer["contrast"]["pairs_below_level"],
            },
        },
        "score_from_the_rest": {
            "offset_scatter": rounded(scatter(outside)),
            "forward": rounded(calibrated(outside, full[FORWARD, ~near].sum())),
            "reverse": rounded(calibrated(outside, full[REVERSE, ~near].sum())),
        },
    }


def record(names: tuple[str, ...], item: Any = field) -> str:
    return json.dumps(dict(zip(names, ordered_map(item, list(names), min_items=1), strict=True)), indent=1) + "\n"


def pseudo(track: int, count: int) -> np.ndarray:
    """Deterministic stand-in for noise: 53 bits of a sha256 per bin, centered."""
    words = [hashlib.sha256(f"{track},{k}".encode()).digest()[:7] for k in range(count)]
    return np.array([int.from_bytes(w, "big") >> 3 for w in words]) / 2.0**53 - 0.5


def listed_tails(pool: np.ndarray, row: np.ndarray, slack: float) -> tuple[float, float]:
    """Upper and lower tail of a row's sum over every composite of a small pool, the threshold moved by slack."""
    sums = np.array(
        [
            sum(pool[i, b] for b, i in enumerate(pick))
            for pick in itertools.product(range(len(pool)), repeat=pool.shape[1])
        ]
    )
    return float(np.mean(sums >= row.sum() - slack)), float(np.mean(sums <= row.sum() + slack))


def self_test() -> None:
    sums = np.array([[1.0, 1.0, 1.0], [0.5, -2.0, 0.25], [3.0, -1.0, 0.5], [1.0, 1.0, 1e-11]])
    upper, two = sign_tails(sums)
    for row, a, b in zip(sums, upper, two, strict=True):
        values = [float(np.dot(s, row)) for s in itertools.product((1, -1), repeat=3)]
        require(a == sum(v >= row.sum() for v in values) / 8, "sign tail differs from the listed sign vectors")
        require(b == sum(abs(v) >= abs(row.sum()) for v in values) / 8, "two-sided sign tail differs")
    require(upper[0] == 0.125 and two[0] == 0.25, "three equal blocks must give 1/8 and 1/4")
    require(upper[3] == 0.125 and two[3] == 0.25, "a block of 1e-11 beside two of 1 is no tie")
    wide = np.vstack([np.ones(LOW_BITS + 2), pseudo(7, LOW_BITS + 2), np.abs(pseudo(8, LOW_BITS + 2))])
    upper, two = sign_tails(wide)
    every = np.array(list(itertools.product((1.0, -1.0), repeat=LOW_BITS + 2))) @ wide.T
    require(upper[0] == 2.0 ** -(LOW_BITS + 2), "the split enumeration loses sign vectors")
    for k in (1, 2):
        total = np.sort(every[:, k])
        gaps = np.diff(total)
        require(gaps[gaps > 0].min() > 1e-9, "the pseudo rows hold a near tie, so they test nothing")
        require(upper[k] == np.mean(every[:, k] >= wide[k].sum() - 1e-12), "the split sign tail differs from the list")
        require(
            two[k] == np.mean(np.abs(every[:, k]) >= abs(wide[k].sum()) - 1e-12), "the split two-sided tail differs"
        )

    pool = np.stack([pseudo(20 + track, 3) * 4 for track in range(4)])
    rows = np.vstack([pool[1], pool.min(axis=0) - 1.0, pool.max(axis=0) + 1.0, pool[2] * 0.3])
    for row, own in ((0, None), (0, 1), (3, None), (3, 2)):
        tail = exchange_tails(pool, rows[[row]], [own])[0]
        rest = pool if own is None else np.delete(pool, own, axis=0)
        exact = listed_tails(rest, rows[row], 0.0)
        loose = listed_tails(rest, rows[row], (2 * pool.shape[1] + 2) * STEP)
        require(
            exact[0] <= tail["upper"] + 1e-13 and tail["upper"] <= loose[0] + 1e-9,
            "the upper exchange tail leaves its bracket",
        )
        require(
            exact[1] <= tail["lower"] + 1e-13 and tail["lower"] <= loose[1] + 1e-9,
            "the lower exchange tail leaves its bracket",
        )
        require(
            tail["two"] == min(2 * min(tail["upper"], tail["lower"]), 1.0),
            "the two-sided tail is not twice the smaller",
        )
        spread = np.sqrt(rest.var(axis=0).sum())
        require(abs(tail["z"] - (rows[row].sum() - rest.mean(axis=0).sum()) / spread) < 1e-12, "the exchange z differs")
    below, above = exchange_tails(pool, rows[[1, 2]], [None, None])
    require(
        below["upper"] == 1.0 and below["lower"] == FLOOR, "a row below every composite must have an upper tail of 1"
    )
    require(
        above["upper"] == FLOOR and above["lower"] == 1.0, "a row above every composite must have a lower tail of 1"
    )
    tiny = 0.6e-9 * STEP
    near = np.array([[0.0, 0.0], [tiny, tiny], [tiny, tiny]])
    require(
        exchange_tails(near, near[[1]], [None])[0]["upper"] >= 4 / 9 - 1e-9, "values beside a cell boundary fall below"
    )
    grid = np.array([[0.0, 1.0], [0.5, -1.0], [2.0, 0.25]])
    tail = exchange_tails(grid, grid[[2]], [2])[0]
    require(tail["upper"] == FLOOR, "the own track is not left out")
    require(exchange_tails(grid, grid[[2]], [None])[0]["upper"] >= 1 / 9 - 1e-9, "the own composite is lost")

    time = np.r_[np.arange(40) * 0.125, 7 + np.arange(21) * 0.125, 12 + np.arange(5) * 0.125]
    for length in LENGTHS:
        parts = blocks(time, length)
        require(sorted(np.concatenate(parts).tolist()) == list(range(66)), "blocks do not cover each bin once")
        require(all(np.all(np.diff(time[p]) <= GAP_DAYS) for p in parts), "a block straddles a gap")
        require(min(len(p) for p in parts) == 5, "the short segment is one block")
        require(max(len(p) for p in parts) < 2 * length, "a block holds two lengths")
        for lo, hi in segments(time):
            sizes = [len(p) for p in parts if lo <= p[0] < hi]
            require(max(sizes) - min(sizes) <= 1, "the blocks of a segment differ by more than one bin")
    require(segments(time) == [(0, 40), (40, 61), (61, 66)], "the segments start or end elsewhere")
    expected = np.r_[np.arange(12), np.arange(28, 66)]
    require(
        np.flatnonzero(edge_bins(time)).tolist() == expected.tolist(), "the edge bins of three segments are misplaced"
    )
    hand = np.zeros((86, 2))
    hand[1:3] = [[3.0, 1.0], [-1.0, -1.0]]
    # Two tracks with sums 4 and -2 among 84: mean 2/84, squares 20 and 4 - (2/84)^2 per track.
    wanted = np.sqrt((20 / 84 - (2 / 84) ** 2) / (12 / 84))
    require(abs(scatter_over_null(hand) - wanted) < 1e-12, "the scatter over null differs from its hand value")
    for refused in (
        lambda: sign_tails(np.ones((1, 27))),
        lambda: calibrated(np.ones(84), 1.0),
        lambda: exchange_tails(np.ones((3, 2)), np.ones((1, 2)), [None]),
    ):
        try:
            refused()
        except ValueError:
            continue
        raise ValueError("an input without spread or beyond the enumeration is accepted")

    # Known-bad and known-good: bins that are sums of 8 neighbors fool single-bin signs and not blocks of 16.
    count = 160
    noise = np.stack([np.convolve(pseudo(track, count + 7), np.ones(8), "valid") for track in range(86)])
    noise[[FORWARD, REVERSE]] += 50.0
    grid = np.arange(count) * 0.125
    single = scatter_over_null(block_sums(noise, [np.array([k]) for k in range(count)]))
    block = scatter_over_null(block_sums(noise, blocks(grid, 16)))
    require(single > 2.0, f"single-bin signs must understate correlated bins, ratio {single:.2f}")
    require(0.8 < block < 1.3, f"blocks of 16 must hold the scatter of correlated bins, ratio {block:.2f}")
    order = np.argsort(pseudo(999, count))
    require(np.allclose(noise[:, order].sum(axis=1), noise.sum(axis=1)), "a permutation of bins changed a track sum")
    spread = scatter_over_null(block_sums(noise[:, order], blocks(grid, 16)))
    require(spread > 1.5, f"blocks of shuffled bins must understate again, ratio {spread:.2f}")

    # A bin that a track lacks has no share and enters no median; a bin that no offset track holds is dropped.
    amplitude = np.stack([pseudo(300 + track, 30) for track in range(86)]) + 3.0
    variance = 1.0 + np.abs(np.stack([pseudo(500 + track, 30) for track in range(86)]))
    variance[5, 4] = np.nan
    variance[OFFSETS, 9] = np.nan
    share, kept = shares_of(amplitude, variance, np.arange(30) * 0.125, "self-test")
    require(share.shape == (86, 29) and len(kept) == 29, "the bin that no offset track holds stays")
    require(bool(np.isnan(share[5, 4])) and int(np.isnan(share).sum()) == 1, "the missing bin is not marked")
    require(level(share)[4] == np.median(np.delete(share[OFFSETS, 4], 4)), "the missing bin enters the median")
    weight = 1 / np.delete(variance[0], 9)
    direct = np.delete(amplitude[0], 9) * weight / np.sqrt(weight.sum())
    require(np.allclose(share[0], direct, rtol=1e-13, atol=0), "a share is not a w / sqrt(sum w)")
    require(
        abs(share[0].sum() - (np.delete(amplitude[0], 9) * weight).sum() / np.sqrt(weight.sum())) < 1e-12,
        "the shares miss the S/N",
    )
    require(block_sums(centered(share), [np.array([4])])[5, 0] == 0.0, "the missing bin gains a centered value")
    planted = share.copy()
    planted[OFFSETS, :10] -= np.outer(np.abs(pseudo(77, 84)) * 40 + 5, np.linspace(1.0, 0.1, 10))
    found = component(planted, kept)
    require(found["largest_bins"] == list(range(10)), "the planted edge component is not found")
    require(found["share_of_squares"] > 0.9 and found["largest_bins_near_an_edge"] == 10, "the planted share is lost")
    require(found["offset_scatter"][1] < 0.5 * found["offset_scatter"][0], "removing the planted component keeps it")
    profile, _ = leading(planted)
    require(int(np.argmax(np.abs(profile))) == 0 and profile[0] > 0, "the profile's largest entry is not positive")
    require(float((filled(planted)[OFFSETS] @ profile).mean()) < 0, "the planted negative loadings changed sign")
    print("bin_order self-test: passed")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fields", nargs="?", choices=("spent", "heldout", "edges"))
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    require(args.fields is not None, "name spent, heldout or edges")
    path = OUT / f"{args.fields}.json"
    if args.fields == "edges":
        text = record((*SPENT, *HELDOUT, *VARIANTS), edges)
    else:
        text = record(SPENT if args.fields == "spent" else HELDOUT)
    if args.check:
        if path.read_text() != text:
            sys.exit(f"{path.name} differs from the replay")
        print(f"{path.name} reproduced")
    else:
        require(not path.exists(), f"{path.name} exists; replay it with --check")
        OUT.mkdir(exist_ok=True)
        path.write_text(text)
        print(text, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
