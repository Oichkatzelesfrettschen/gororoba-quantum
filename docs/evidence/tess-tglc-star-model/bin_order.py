"""Nulls that keep the order of the time bins, and the leading component of the offset tracks, on retained GLS arrays.

Every number comes from the inverse-variance share of a bin in the S/N of its track, c = a w / sqrt(sum w), whose sum
over the bins of a track is the S/N of that track. No random number enters: the sign null is enumerated, and the
exchange null is a convolution on a grid whose rounding bounds each tail probability from above.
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


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def shares(name: str) -> tuple[np.ndarray, np.ndarray]:
    """Share of each bin in the S/N of each track, and the bin times; bins that no offset track holds are dropped."""
    with np.load(BINS / f"{name}.npz") as data:
        amplitude, variance, time = data["amplitudes"], data["variances"], data["time"]
    require(amplitude.shape[0] == 86 and amplitude.shape == variance.shape, f"{name}: expected 86 tracks")
    require(bool(np.all(np.diff(time) > 0)), f"{name}: the bin times are not increasing")
    good = np.isfinite(amplitude) & np.isfinite(variance) & (variance > 0)
    held = good[OFFSETS].any(axis=0)
    amplitude, variance, good, time = amplitude[:, held], variance[:, held], good[:, held], time[held]
    weight = np.where(good, 1 / np.where(good, variance, 1), 0)
    total = weight.sum(axis=1, keepdims=True)
    require(bool(np.all(total > 0)), f"{name}: a track holds no bin")
    return np.where(good, amplitude, 0) * weight / np.sqrt(total), time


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
    return np.stack([share[:, part].sum(axis=1) for part in parts], axis=1)


def sign_tails(sums: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Exact upper and two-sided tail of each row's sum over all sign vectors of its blocks."""
    count = sums.shape[1]
    require(count <= 26, f"{count} blocks are too many to enumerate")
    low = min(count, LOW_BITS)
    grid = np.array(list(itertools.product((1.0, -1.0), repeat=low)))
    partial = grid @ sums[:, :low].T
    total = sums.sum(axis=1)
    slack = 1e-9 * np.abs(sums).sum(axis=1)
    upper = np.zeros(len(sums))
    two = np.zeros(len(sums))
    for rest in itertools.product((1.0, -1.0), repeat=count - low):
        value = partial + np.array(rest) @ sums[:, low:].T
        upper += (value >= total - slack).sum(axis=0)
        two += (np.abs(value) >= np.abs(total) - slack).sum(axis=0)
    return upper / 2.0**count, two / 2.0**count


def _tail(spectrum: np.ndarray, size: int, at: int, upper: bool) -> float:
    mass = np.clip(np.fft.irfft(spectrum, size), 0, None)
    return float(mass[at:].sum() if upper else mass[: at + 1].sum())


def exchange_tails(pool: np.ndarray, rows: np.ndarray, own: list[int | None]) -> list[dict[str, float]]:
    """Tails of each row's sum under composites that draw every block from a track of the pool, own track left out.

    A block value x is placed at the grid cell above it for the upper tail and below it for the lower tail, so the
    composite sum is bounded on the safe side and each reported tail is an upper bound of the true one.
    """
    tracks, count = pool.shape
    base = pool.min(axis=0)
    cells = (pool - base) / STEP
    size = 1 << int(np.ceil(np.log2(np.ceil(cells.max(axis=0)).sum() + count + 2)))
    frequency = -2j * np.pi * np.arange(size // 2 + 1) / size
    left = np.array([tracks if skip is None else tracks - 1 for skip in own])[:, None]
    tails = {}
    for name, index in (("upper", np.ceil(cells - 1e-9)), ("lower", np.floor(cells + 1e-9))):
        spectra = np.ones((len(rows), size // 2 + 1), complex)
        for block in range(count):
            phases = np.exp(np.outer(index[:, block], frequency))
            every = phases.sum(axis=0)
            for k, skip in enumerate(own):
                spectra[k] *= (every if skip is None else every - phases[skip]) / left[k]
        target = (rows.sum(axis=1) - base.sum()) / STEP
        at = np.ceil(target - 1e-9) if name == "upper" else np.floor(target + 1e-9)
        tails[name] = [
            max(_tail(spectrum, size, int(min(max(a, 0), size - 1)), name == "upper") if a >= 0 else 0.0, FLOOR)
            for spectrum, a in zip(spectra, at, strict=True)
        ]
    out = []
    for k, (row, skip) in enumerate(zip(rows, own, strict=True)):
        keep = np.ones(tracks, bool)
        if skip is not None:
            keep[skip] = False
        mean, spread = pool[keep].mean(axis=0).sum(), np.sqrt(pool[keep].var(axis=0).sum())
        out.append(
            {
                "z": float((row.sum() - mean) / spread),
                "upper": min(tails["upper"][k], 1.0),
                "two": min(2 * min(tails["upper"][k], tails["lower"][k]), 1.0),
            }
        )
    return out


def rounded(value: float, digits: int = 2) -> float:
    return round(float(value), digits)


def probability(value: float) -> float:
    return float(f"{float(value):.2g}")


def centered(share: np.ndarray) -> np.ndarray:
    """Each bin less the median of the offset tracks in that bin; an offset track is left out of its own median."""
    offsets = share[OFFSETS]
    out = share - np.median(offsets, axis=0)
    for k in range(len(offsets)):
        out[k + 1] = offsets[k] - np.median(np.delete(offsets, k, axis=0), axis=0)
    return out


def scatter_over_null(sums: np.ndarray) -> float:
    """Root mean square of the offset sums about their mean, over the root mean square null deviation of the signs."""
    total = sums[OFFSETS].sum(axis=1)
    return float(np.sqrt(np.mean((total - total.mean()) ** 2) / np.mean((sums[OFFSETS] ** 2).sum(axis=1))))


def calibrated(total: np.ndarray, track: float) -> float:
    middle = np.median(total)
    return float((track - middle) / (1.4826 * np.median(np.abs(total - middle))))


def nulls(share: np.ndarray, time: np.ndarray, length: int) -> dict[str, Any]:
    parts = blocks(time, length)
    plain, level = block_sums(share, parts), block_sums(centered(share), parts)
    upper, two = sign_tails(level)
    z = level.sum(axis=1) / np.sqrt((level**2).sum(axis=1))
    pool = plain[OFFSETS]
    exchange = exchange_tails(pool, np.vstack([plain[[FORWARD, REVERSE]], pool]), [None, None, *range(len(pool))])
    difference = np.vstack([plain[FORWARD] - plain[REVERSE], plain[1:43] - plain[43:85]])
    d_upper, d_two = sign_tails(difference)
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


def component(share: np.ndarray, time: np.ndarray) -> dict[str, Any]:
    """Leading singular component of the offset shares, and the scores after it is taken out of every track."""
    offsets = share[OFFSETS]
    _, singular, rows = np.linalg.svd(offsets, full_matrices=False)
    profile = rows[0]
    largest = np.sort(np.argsort(-np.abs(profile), kind="stable")[:WIDTH])
    near = edge_bins(time)
    rest = share - np.outer(share @ profile, profile)
    total, left = offsets.sum(axis=1), rest[OFFSETS].sum(axis=1)
    return {
        "share_of_squares": rounded(singular[0] ** 2 / (singular**2).sum(), 3),
        "largest_bins": [int(k) for k in largest],
        "largest_bins_near_an_edge": int(near[largest].sum()),
        "fraction_of_bins_near_an_edge": rounded(near.mean(), 3),
        "offset_median": [rounded(np.median(total)), rounded(np.median(left))],
        "offset_scatter": [
            rounded(1.4826 * np.median(np.abs(total - np.median(total)))),
            rounded(1.4826 * np.median(np.abs(left - np.median(left)))),
        ],
        "forward": [rounded(calibrated(total, share[FORWARD].sum())), rounded(calibrated(left, rest[FORWARD].sum()))],
        "reverse": [rounded(calibrated(total, share[REVERSE].sum())), rounded(calibrated(left, rest[REVERSE].sum()))],
    }


def windows(share: np.ndarray, time: np.ndarray) -> list[dict[str, Any]]:
    """Sum of the per-bin offset medians over the WIDTH bins after each gap, against windows that share no such bin."""
    level = np.median(share[OFFSETS], axis=0)
    after = [lo for lo, _ in segments(time)[1:]]
    clear = [k for k in range(len(time) - WIDTH + 1) if all(k + WIDTH <= gap or k >= gap + WIDTH for gap in after)]
    control = [float(level[k : k + WIDTH].sum()) for k in clear]
    out = []
    for gap in after:
        keep = np.ones(len(time), bool)
        keep[gap : gap + WIDTH] = False
        out.append(
            {
                "gap_days": rounded(time[gap] - time[gap - 1]),
                "common_part": rounded(level[gap : gap + WIDTH].sum()),
                "control_range": [rounded(min(control)), rounded(max(control))],
                "offset_median_without": rounded(np.median(share[OFFSETS][:, keep].sum(axis=1))),
            }
        )
    return out


def field(name: str) -> dict[str, Any]:
    share, time = shares(name)
    single = block_sums(centered(share), [np.array([k]) for k in range(len(time))])
    return {
        "bins": len(time),
        "segments": [hi - lo for lo, hi in segments(time)],
        "single_bin_scatter_over_null": rounded(scatter_over_null(single)),
        "nulls": {str(length): nulls(share, time, length) for length in LENGTHS},
        "component": component(share, time),
        "common_part": rounded(np.median(share[OFFSETS], axis=0).sum()),
        "windows": windows(share, time),
    }


def edges(name: str) -> dict[str, Any]:
    """Split of each track's S/N into the edge bins and the rest. Written after the held-out run; exploratory."""
    share, time = shares(name)
    near = edge_bins(time)
    offsets = share[OFFSETS]
    inside, outside = offsets[:, near].sum(axis=1), offsets[:, ~near].sum(axis=1)
    top = int(np.argmax(np.abs(share[FORWARD])))
    starts = np.array([lo for lo, _ in segments(time)])
    ends = np.array([hi - 1 for _, hi in segments(time)])
    return {
        "fraction_of_bins": rounded(near.mean(), 3),
        "offset_variance": {
            "edge": rounded(inside.var()),
            "rest": rounded(outside.var()),
            "all": rounded(offsets.sum(axis=1).var()),
        },
        "forward": {"edge": rounded(share[FORWARD, near].sum()), "rest": rounded(share[FORWARD, ~near].sum())},
        "reverse": {"edge": rounded(share[REVERSE, near].sum()), "rest": rounded(share[REVERSE, ~near].sum())},
        "largest_forward_bin": {
            "share": rounded(share[FORWARD, top]),
            "bins_from_an_edge": int(min(np.abs(starts - top).min(), np.abs(ends - top).min())),
        },
        "score_from_the_rest": {
            "offset_scatter": rounded(1.4826 * np.median(np.abs(outside - np.median(outside)))),
            "forward": rounded(calibrated(outside, share[FORWARD, ~near].sum())),
            "reverse": rounded(calibrated(outside, share[REVERSE, ~near].sum())),
        },
    }


def record(names: tuple[str, ...], item: Any = field) -> str:
    return json.dumps(dict(zip(names, ordered_map(item, list(names), min_items=1), strict=True)), indent=1) + "\n"


def pseudo(track: int, count: int) -> np.ndarray:
    """Deterministic stand-in for noise: 53 bits of a sha256 per bin, centered."""
    words = [hashlib.sha256(f"{track},{k}".encode()).digest()[:7] for k in range(count)]
    return np.array([int.from_bytes(w, "big") >> 3 for w in words]) / 2.0**53 - 0.5


def self_test() -> None:
    sums = np.array([[1.0, 1.0, 1.0], [0.5, -2.0, 0.25], [3.0, -1.0, 0.5]])
    upper, two = sign_tails(sums)
    for row, a, b in zip(sums, upper, two, strict=True):
        values = [float(np.dot(s, row)) for s in itertools.product((1, -1), repeat=3)]
        require(a == sum(v >= row.sum() for v in values) / 8, "sign tail differs from the listed sign vectors")
        require(b == sum(abs(v) >= abs(row.sum()) for v in values) / 8, "two-sided sign tail differs")
    require(upper[0] == 0.125 and two[0] == 0.25, "three equal blocks must give 1/8 and 1/4")
    wide = np.ones((1, LOW_BITS + 3))
    require(sign_tails(wide)[0][0] == 2.0 ** -(LOW_BITS + 3), "the split enumeration loses sign vectors")

    pool = np.array([[0.0, 1.0], [0.5, -1.0], [2.0, 0.25]])
    row = np.array([[2.0, 0.25]])
    listed = [pool[i, 0] + pool[j, 1] for i in range(3) for j in range(3)]
    tail = exchange_tails(pool, row, [None])[0]
    require(abs(tail["upper"] - sum(v >= 2.25 for v in listed) / 9) < 1e-9, "exchange tail differs from 9 composites")
    left = [pool[i, 0] + pool[j, 1] for i in range(2) for j in range(2)]
    tail = exchange_tails(pool, row, [2])[0]
    require(abs(tail["upper"] - sum(v >= 2.25 for v in left) / 4) < 1e-9 + FLOOR, "the own track is not left out")
    shifted = exchange_tails(pool + 0.0012, row + 0.0012, [None])[0]
    require(shifted["upper"] >= sum(v >= 2.25 for v in listed) / 9 - 1e-9, "an off-grid tail falls below the truth")

    time = np.r_[np.arange(40) * 0.125, 7 + np.arange(21) * 0.125, 12 + np.arange(5) * 0.125]
    for length in LENGTHS:
        parts = blocks(time, length)
        require(sorted(np.concatenate(parts).tolist()) == list(range(66)), "blocks do not cover each bin once")
        require(all(np.all(np.diff(time[p]) < GAP_DAYS) for p in parts), "a block straddles a gap")
        require(min(len(p) for p in parts) == 5, "the short segment is one block")
    require([lo for lo, _ in segments(time)] == [0, 40, 61], "the segments start elsewhere")

    # Known-bad and known-good: bins that are sums of 8 neighbors fool single-bin signs and not blocks of 8.
    count = 160
    noise = np.stack([np.convolve(pseudo(track, count + 7), np.ones(8), "valid") for track in range(86)])
    grid = np.arange(count) * 0.125
    single = scatter_over_null(block_sums(noise, [np.array([k]) for k in range(count)]))
    block = scatter_over_null(block_sums(noise, blocks(grid, 16)))
    require(single > 2.0, f"single-bin signs must understate correlated bins, ratio {single:.2f}")
    require(0.8 < block < 1.3, f"blocks of 16 must hold the scatter of correlated bins, ratio {block:.2f}")
    order = np.argsort(pseudo(999, count))
    require(np.allclose(noise[:, order].sum(axis=1), noise.sum(axis=1)), "a permutation of bins changed a track sum")
    spread = scatter_over_null(block_sums(noise[:, order], blocks(grid, 16)))
    require(spread > 1.5, f"blocks of shuffled bins must understate again, ratio {spread:.2f}")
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
        text = record((*SPENT, *HELDOUT), edges)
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
