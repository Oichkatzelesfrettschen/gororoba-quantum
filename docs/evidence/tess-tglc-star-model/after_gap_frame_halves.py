"""Structure or noise: the after-gap scatter of the offset tracks of TESS sector 59, from halves of the frames of a bin.

The predictions are those of PREDICTIONS-after-gap-frame-halves.md. A bin is the mean of the accepted cadences of three
hours, taken in tess.field_reader.read_field before the star model and the temporal background. This script splits the
cadences of every bin into two halves, by their rank in the bin (even and odd) and by time (first and second), builds a
cube per half and runs the star model and the fits on each cube alone. The background samples of half A are then the
half A means of the bins 1.5 to 5 days away, so no cadence enters both halves. Both halves keep the bin times, the path
and the pixel mask of the full cube. Over the 84 offset tracks of a bin, the covariance of the halves is the shared part
and the variance of their difference is noise. No random draw enters the measurement.

The halves share four inputs taken from the full bins: data["mask"] (the union of the saturation and bleed masks of the
bins), full.mask, the median ePSF grid, and the raw frames of the background bins (each half takes its own cadences of
them, within the same hours).

  measure FOLDER NPZ           amplitude and variance per split, half, offset track, reading and bin, and the raw level
  verdict NPZ NPZ [--out JSON | --check JSON]
                               the statistics of the read square and of the far field, in that order, and the verdict
  stars FOLDER [--out JSON | --check JSON]
                               the brightest Gaia rows beside offsets -19 to -11 along the columns of the window
  window READ.npz FAR1.npz [--out JSON | --check JSON]
                               exploratory: the fit on bins 0 to 9 alone, the tracks with every fit on the path and
                               parked readings, the far column moves, and two checks of the retained arrays
  weights FOLDER NPZ           GLS and equal-weight amplitudes on the path, bins 0 to 9, per split, half and track
  weigh FAR1.npz F02.npz [--out JSON | --check JSON]
                               the equal-weight shared variance over the GLS one, and the full-bin scans
  --self-test
"""

from __future__ import annotations

import json
import sys
from functools import partial
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "gororoba_quantum"))

import gls_forced_recovery as gfr  # noqa: E402
import post_gap_fresh_fields as ff  # noqa: E402
import strap_distance as sd  # noqa: E402
import strap_or_scatter as ss  # noqa: E402

import parallel  # noqa: E402

SECTOR = 59
OFFSETS = ss.OFFSETS
SPLITS = ("interleaved", "time")
# Bins counted from the gap: the ten after it, then the baseline.
WINDOW, BASE = tuple(range(10)), tuple(range(*ss.QUIET))
BINS = WINDOW + BASE
# Readings: the path, the path moved by whole columns, and the path held on the columns of the first bin after the gap.
MOVES = (-25, -15, -5, -2, 2, 5, 15, 25)
# Moves of FAR_MOVE columns or more: the 11 column patches of the two readings share no pixel.
FAR_MOVE = 11
READS = ("path", *(f"move{m:+d}" for m in MOVES), "parked")
BLOCK = 12
# A share is the structure share S/(S+N). The thresholds are those of the predictions.
STRUCTURE, NOISE, ENOUGH = 0.8, 0.2, 8
FOLLOWS, CONSTANT, NEITHER = 0.8, 0.2, 0.5
ROW, PIXEL = 0.5, 0.2
DOMINATED = 0.2
# The nine offsets of field 2 and the rows and columns beyond them that the star search adds.
NINE, REACH = (-19.0, -11.0), 5.0
# The weight test: the equal-weight shared variance over the GLS one, per bin of the window.
MAKE, KEEP, ALIKE = 0.25, 0.5, 0.5
SCANS = ("01", "02", "03")
QUIET_BINS = len(BASE)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def cadence_groups(t: np.ndarray, ok: np.ndarray) -> list[np.ndarray]:
    """The accepted cadences of each bin, in the order of the bins of read_field."""
    from tess.field_reader import bin_edges

    edges = bin_edges(t, ok)
    return [np.flatnonzero((edges == i) & ok) for i in np.unique(edges[ok])]


def split_cadences(group: np.ndarray, split: str) -> tuple[np.ndarray, np.ndarray]:
    if split == "interleaved":
        return group[0::2], group[1::2]
    return group[: len(group) // 2], group[len(group) // 2 :]


def bin_halves(images: np.ndarray) -> np.ndarray:
    """The mean of each half of the cadence images of one bin, (split, half, row, column)."""
    group = np.arange(len(images))
    pairs = [(group, group) if len(group) < 2 else split_cadences(group, split) for split in SPLITS]
    return np.array([[images[part].mean(0) for part in pair] for pair in pairs], np.float32)


def halve(cube: np.ndarray, groups: list[np.ndarray]) -> tuple[np.ndarray, np.ndarray]:
    """Bin means of each half of the cadences, (split, half, bin, row, column), and the bins that cannot be halved.

    A bin of one cadence takes the full mean in both halves, so the star model has a finite frame, and is marked thin;
    the residuals of a thin bin are blanked before any fit.
    """
    means = parallel.ordered_map(bin_halves, [cube[group] for group in groups])
    return np.stack(means, axis=2), np.array([len(g) < 2 for g in groups])


def read_path(xy: np.ndarray, read: str, index: int, gap: int) -> np.ndarray:
    """The path of one reading of one bin: the whole path shifted, so the background exclusion follows it."""
    if read == "path":
        return xy
    if read == "parked":
        return np.asarray(xy + np.round(xy[gap] - xy[index]))
    return np.asarray(xy + (int(read[4:]), 0))


def track_fits(
    offset: float,
    cubes: np.ndarray,
    t: np.ndarray,
    xy: np.ndarray,
    grid: np.ndarray,
    reads: tuple[str, ...],
    bins: tuple[int, ...],
) -> np.ndarray:
    """(split, half, reading, bin, amplitude and variance) of one offset track; cubes is (split, half, bin, y, x)."""
    gap = int(np.argmax(np.diff(t))) + 1
    shift = offset * ss.normal(xy)
    out = np.empty((*cubes.shape[:2], len(reads), len(bins), 2))
    for r, read in enumerate(reads):
        for k, bin_ in enumerate(bins):
            path = read_path(xy, read, gap + bin_, gap) + shift
            for s in range(cubes.shape[0]):
                for half in range(2):
                    out[s, half, r, k] = ss.bin_fit(cubes[s, half], t, gap + bin_, path, grid)[:2]
    return out


def measured(
    cubes: np.ndarray,
    t: np.ndarray,
    xy: np.ndarray,
    grid: np.ndarray,
    reads: tuple[str, ...] = READS,
    bins: tuple[int, ...] = BINS,
) -> np.ndarray:
    """(split, half, offset track, reading, bin, 2)."""
    gap = int(np.argmax(np.diff(t))) + 1
    require(gap + max(bins) < len(t), "the bins leave the sector")
    work = partial(track_fits, cubes=cubes, t=t, xy=xy, grid=grid, reads=reads, bins=bins)
    return np.moveaxis(np.stack(parallel.ordered_map(work, list(OFFSETS), min_items=1)), 0, 2)


def cadences(folder: Path) -> tuple[np.ndarray, dict[str, Any], Any]:
    """The accepted cadence cube of a folder's square, its groups by bin, and the source of the full cube."""
    import remote_field_photometry as rfp
    import tno2_forced_recovery as tf
    from astropy.table import Table

    from tess.field_reader import read_field

    record = json.loads((folder / str(SECTOR) / "plan.json").read_text())
    held: dict[str, Any] = {}

    def grab(cube: np.ndarray, t: np.ndarray, _cadences: np.ndarray, ok: np.ndarray) -> np.ndarray:
        held.update(cube=cube, groups=cadence_groups(t, ok))
        return cube

    found = read_field(
        [folder / str(SECTOR) / f"tile{k}.zip" for k in range(4)],
        SECTOR,
        1,
        record["ccd"],
        size=tf.SIZE,
        crop_origin=tuple(record["square"]),
        inject=grab,
    )
    if found is None:
        raise ValueError("the square leaves the science pixels")
    data, wcs = found
    # The catalog and its checks are those of tno2_forced_recovery.source.
    name = f"tno2-s{SECTOR:04}"
    count = int((folder / "cones" / "queries" / f"{name}-count.csv").read_text().splitlines()[1])
    catalog = Table.read(folder / "cones" / f"{name}-full.csv", format="ascii.csv")
    catalog.rename_column("designation", "DESIGNATION")
    require(len(catalog) == count == len(set(catalog["DESIGNATION"])), "cone disagrees with its count")
    source = rfp.built_source(catalog, data, wcs, SECTOR)
    return held["cube"], {"groups": held["groups"], "catalog": catalog, "data": data, "wcs": wcs}, source


def half_residuals(folder: Path) -> tuple[np.ndarray, dict[str, Any]]:
    """The star model residuals of each half, (split, half, bin, y, x), and the path, grid, level and cadences."""
    import remote_field_photometry as rfp
    import tno2_forced_recovery as tf

    cube, held, full = cadences(folder)
    groups, data = held["groups"], held["data"]
    require(len(groups) == len(data["time"]), "the groups and the bins differ")
    require(
        all(np.allclose(cube[g].mean(0), data["flux"][i], rtol=1e-5, atol=0) for i, g in enumerate(groups)),
        "the groups do not reproduce the bin means",
    )
    halves, thin = halve(cube, groups)
    del cube
    _, grid = gfr.residual(full)
    times, pos = tf.ephemeris(folder / str(SECTOR) / "ephem.json")
    t = np.asarray(full.time)
    xy = np.asarray(full.wcs.all_world2pix(np.stack([np.interp(t, times, c) for c in pos.T], 1), 0))
    cubes = np.empty(halves.shape)
    level = np.empty((len(SPLITS), 2, len(t)))
    for s in range(len(SPLITS)):
        for half in range(2):
            flux = halves[s, half]
            level[s, half] = np.median(flux.reshape(len(t), -1), axis=1)
            source = rfp.built_source(held["catalog"], {**data, "flux": flux}, held["wcs"], SECTOR)
            source.mask = full.mask
            cubes[s, half], _ = gfr.residual(source)
    cubes[:, :, thin] = np.nan
    counts = np.array([len(g) for g in groups])
    return cubes, {"t": t, "xy": xy, "grid": grid, "level": level, "cadences": counts}


def retain(target: Path, fits: np.ndarray, held: dict[str, Any], bins: tuple[int, ...]) -> None:
    index = [int(np.argmax(np.diff(held["t"]))) + 1 + b for b in bins]
    np.savez_compressed(
        target,
        allow_pickle=False,
        fits=fits,
        level=held["level"][:, :, index],
        time=held["t"][index],
        cadences=held["cadences"][index],
    )


def measure(folder: Path, target: Path) -> None:
    require(not target.exists(), f"{target} exists")
    cubes, held = half_residuals(folder)
    retain(target, measured(cubes, held["t"], held["xy"], held["grid"]), held, BINS)


def weight_track(offset: float, cubes: np.ndarray, t: np.ndarray, xy: np.ndarray, grid: np.ndarray) -> np.ndarray:
    """(split, half, window bin, GLS amplitude, variance and equal-weight amplitude) of one offset track."""
    gap = int(np.argmax(np.diff(t))) + 1
    path = xy + offset * ss.normal(xy)
    return np.array([[[ss.bin_fit(half, t, gap + b, path, grid) for b in WINDOW] for half in split] for split in cubes])


def weighed(cubes: np.ndarray, t: np.ndarray, xy: np.ndarray, grid: np.ndarray) -> np.ndarray:
    """(split, half, offset track, window bin, 3)."""
    work = partial(weight_track, cubes=cubes, t=t, xy=xy, grid=grid)
    return np.moveaxis(np.stack(parallel.ordered_map(work, list(OFFSETS), min_items=1)), 0, 2)


def weights(folder: Path, target: Path) -> None:
    require(not target.exists(), f"{target} exists")
    cubes, held = half_residuals(folder)
    retain(target, weighed(cubes, held["t"], held["xy"], held["grid"]), held, WINDOW)


def weight_split(fits: np.ndarray) -> dict[str, Any]:
    """fits is (half, track, window bin, 3) of one split."""
    live = np.isfinite(fits[..., [0, 2]]).any(axis=(0, 1, 3))
    track = np.isfinite(fits[:, :, live][..., [0, 2]]).all(axis=(0, 2, 3))
    require(int(track.sum()) * 2 >= fits.shape[1] and bool(live.any()), "under half of the tracks have a fit")
    used = fits[:, track][:, :, live]
    gls, equal = (np.stack([pattern(used[half, ..., k]) for half in range(2)]) for k in (0, 2))

    def pooled(p: np.ndarray, keep: np.ndarray) -> tuple[float, float]:
        pairs = [shared(p[0, keep, b], p[1, keep, b]) for b in range(p.shape[2])]
        return sum(v[0] for v in pairs), sum(v[1] for v in pairs)

    def ratio(keep: np.ndarray) -> float:
        below = pooled(gls, keep)[0]
        return pooled(equal, keep)[0] / below if below > 0 else float("nan")

    every = np.ones(gls.shape[1], bool)
    s_gls = [shared(gls[0, :, b], gls[1, :, b])[0] for b in range(gls.shape[2])]
    s_equal = [shared(equal[0, :, b], equal[1, :, b])[0] for b in range(gls.shape[2])]
    each = [e / g if g > 0 else float("nan") for e, g in zip(s_equal, s_gls, strict=True)]
    share_gls, share_equal = share_of(*pooled(gls, every)), share_of(*pooled(equal, every))
    alike = moved_correlation(gls, equal)
    if sum(v <= MAKE for v in each) >= ENOUGH:
        found = "the weights make the scatter"
    elif sum(v >= KEEP for v in each) >= ENOUGH and share_equal >= STRUCTURE and alike >= ALIKE:
        found = "the weights do not"
    else:
        found = "undecided"
    return {
        "tracks": int(track.sum()),
        "bins": [int(b) for b in np.flatnonzero(live)],
        "shared_gls": [number(v) for v in s_gls],
        "shared_equal": [number(v) for v in s_equal],
        "ratio": [number(v) for v in each],
        "pooled_ratio": number(ratio(every)),
        "pooled_ratio_error": number(jackknife(ratio, gls.shape[1])),
        "pooled_share_gls": number(share_gls),
        "pooled_share_equal": number(share_equal),
        "correlation_of_the_two_patterns": number(alike),
        "verdict": found,
    }


def scan_ratio(path: Path) -> dict[str, Any]:
    """The same ratio from full bins: the scan of strap_or_scatter.py at move 0 holds both amplitudes."""
    with np.load(path) as data:
        fits = data["fits"][list(data["shifts"]).index(0)][:, : len(WINDOW)].astype(float)
    track = np.isfinite(fits).all(axis=(1, 2))
    gls, equal = (pattern(fits[track, :, k]) for k in (0, 2))
    each = [(spread(equal[:, b]) / spread(gls[:, b])) ** 2 for b in range(len(WINDOW))]
    return {
        "tracks": int(track.sum()),
        "ratio": [number(v) for v in each],
        "median_ratio": number(float(np.median(each))),
        "bins_at_or_under_make": sum(v <= MAKE for v in each),
        "bins_at_or_over_keep": sum(v >= KEEP for v in each),
    }


def weigh(far: Path, second: Path) -> dict[str, Any]:
    out: dict[str, Any] = {"fields": {}, "full_bin_scans": {}}
    for name, path in (("far1", far), ("f02", second)):
        with np.load(path) as data:
            record = {split: weight_split(data["fits"][s]) for s, split in enumerate(SPLITS)}
        found = {record[split]["verdict"] for split in SPLITS}
        out["fields"][name] = {**record, "verdict": found.pop() if len(found) == 1 else "undecided"}
    # Exploratory: field 2 without the offsets beside its two bright stars.
    with np.load(second) as data:
        away = (OFFSETS < NINE[0] - REACH) | (OFFSETS > NINE[1] + REACH)
        out["f02_away_from_the_two_stars"] = {
            split: weight_split(data["fits"][s][:, away]) for s, split in enumerate(SPLITS)
        }
    # The control of the rerun: its GLS path amplitudes and variances against those measure retained.
    with np.load(far) as data, np.load(far.parent / "halves-far1.npz") as before:
        retained = before["fits"][:, :, :, READS.index("path"), : len(WINDOW)]
        again = data["fits"][..., :2]
        require(bool(np.array_equal(np.isfinite(again), np.isfinite(retained))), "the rerun misses other fits")
        largest = float(np.nanmax(np.abs(again - retained)))
        require(largest <= 1e-6 * float(np.nanstd(retained[..., 0])), f"the rerun differs from the halves by {largest}")
        out["far1_largest_difference_from_halves"] = number(largest)
    for field in SCANS:
        out["full_bin_scans"][field] = scan_ratio(HERE / "strap-or-scatter" / f"scan-{field}.npz")
    found = {v["verdict"] for v in out["fields"].values()}
    out["verdict"] = found.pop() if len(found) == 1 else "undecided"
    return out


def window_fit(first: np.ndarray, second: np.ndarray, level: np.ndarray) -> dict[str, Any]:
    """Exploratory: level_fit on the window bins alone, a constant alone there, and sqrt(S) against the level."""
    bins = range(first.shape[1])
    rest = (first - first.mean(1, keepdims=True), second - second.mean(1, keepdims=True))
    whole = [shared(first[:, t], second[:, t])[0] for t in bins]
    left = float(np.mean([shared(rest[0][:, t], rest[1][:, t])[0] for t in bins]))
    amplitude = np.sqrt(np.maximum(whole, 0))
    return {
        "fit": level_fit(first, second, level, first.shape[1]),
        "residual_share_of_a_constant": number(left / float(np.mean(whole)) if np.mean(whole) > 0 else float("nan")),
        "correlation_of_the_amplitude_with_the_level": number(
            float(np.corrcoef(amplitude, level.mean(0))[0, 1]) if np.ptp(amplitude) > 0 else float("nan")
        ),
    }


def exploratory(fits: np.ndarray, level: np.ndarray, counts: np.ndarray) -> dict[str, Any]:
    """The retained arrays of one square, as measure writes them."""
    pair = [READS.index(r) for r in ("path", "parked")]
    held = statistics(fits[:, :, :, pair], level, reads=("path", "parked"))
    registered = statistics(fits, level)
    out: dict[str, Any] = {}
    width = len(WINDOW)
    for s, split in enumerate(SPLITS):
        amplitude = fits[s, ..., 0]
        live = np.isfinite(amplitude).any(axis=(0, 1, 2))
        record: dict[str, Any] = {}
        for name, read in zip(("path", "parked"), pair, strict=True):
            track = np.isfinite(amplitude[..., live]).all(axis=(0, 2, 3))
            p = np.stack([pattern(amplitude[half][track][:, read][:, live]) for half in range(2)])
            record[f"window_{name}"] = window_fit(p[0, :, :width], p[1, :, :width], level[s][:, live][:, :width])
        every = np.flatnonzero(np.isfinite(amplitude[:, :, pair][..., live]).all(axis=(0, 2, 3)))
        kept = np.flatnonzero(np.isfinite(amplitude[..., live]).all(axis=(0, 2, 3)))
        record["every_track_of_the_two_readings"] = {
            "tracks": int(every.size),
            "window": held[split]["window"],
            "bin_0_noise_over_formal": number(
                held[split]["bins"]["0"]["noise_of_a_half"] / held[split]["bins"]["0"]["formal_variance"]
            ),
        }
        record["jackknife_blocks"] = {
            "tracks_dropped": [int(i) for i in np.setdiff1d(np.arange(amplitude.shape[1]), kept)],
            "first_and_last_track_and_size": [
                [int(b[0]), int(b[-1]), int(b.size)] for b in (kept[i : i + BLOCK] for i in range(0, kept.size, BLOCK))
            ],
        }
        # The far column moves as one statistic, on the registered tracks.
        reads = [READS.index(r) for r in ("path", *(f"move{m:+d}" for m in MOVES if abs(m) >= FAR_MOVE))]
        p = np.stack([pattern(amplitude[half][kept][..., live]) for half in range(2)])[..., :width]

        def far(keep: np.ndarray, p: np.ndarray = p, reads: list[int] = reads) -> float:
            zero = p[:, keep, reads[0]]
            return float(np.mean([moved_correlation(zero, p[:, keep, r]) for r in reads[1:]]))

        record["far_move_correlation"] = {
            "mean": number(far(np.ones(kept.size, bool))),
            "error": number(jackknife(far, int(kept.size))),
        }
        # Hypothesis 2: the constant term is -b times the level of the background samples, here the baseline median.
        used = level[s][:, live]
        design = [np.stack([np.ones(used.shape[1]), used[h]], axis=1) for h in range(2)]
        ground = np.median(used[:, width:], axis=1)
        record["constant_term"] = {"baseline_level": [number(v) for v in ground]}
        for name, read in zip(("path", "parked"), pair, strict=True):
            p = np.stack([pattern(amplitude[half][kept][:, read][:, live]) for half in range(2)])
            a, b = zip(*(np.linalg.lstsq(design[h], p[h].T, rcond=None)[0] for h in range(2)), strict=True)
            record["constant_term"][name] = {
                "shared_a": number(shared(a[0], a[1])[0]),
                "shared_a_plus_b_times_the_baseline_level": number(
                    shared(a[0] + b[0] * ground[0], a[1] + b[1] * ground[1])[0]
                ),
            }
        # Hypothesis 3: the noise of a half against the level over its cadences, over the window bins.
        rows = registered[split]["bins"]
        noise = [rows[str(k)]["noise_of_a_half"] for k in WINDOW]
        predicted = used.mean(0)[:width] / (counts[:width] / 2)
        record["noise_against_level_over_cadences"] = number(float(np.corrcoef(noise, predicted)[0, 1]))
        out[split] = record
    return out


def window(read: Path, far: Path) -> dict[str, Any]:
    out = {}
    for name, path in (("read", read), ("far1", far)):
        with np.load(path) as data:
            out[name] = exploratory(data["fits"], data["level"], data["cadences"])
    return out


def spread(values: np.ndarray) -> float:
    return float(1.4826 * np.median(np.abs(values - np.median(values))))


def shared(a: np.ndarray, b: np.ndarray) -> tuple[float, float]:
    """Shared variance of two readings of the tracks and the noise variance of one, robust to single tracks.

    S = (s(a+b)^2 - s(a-b)^2) / 4 and N = s(a-b)^2 / 2, with s = 1.4826 MAD; with variances in place of s^2 these are
    cov(a, b) and (var a + var b) / 2 - cov(a, b) for readings of equal mean.
    """
    up, down = spread(a + b) ** 2, spread(a - b) ** 2
    return (up - down) / 4, down / 2


def share_of(s: float, n: float) -> float:
    return s / (s + n) if s + n > 0 else float("nan")


def jackknife(statistic: Any, tracks: int) -> float:
    """Standard error from leaving out one block of BLOCK adjacent tracks at a time."""
    values = []
    for first in range(0, tracks, BLOCK):
        keep = np.ones(tracks, bool)
        keep[first : first + BLOCK] = False
        values.append(statistic(keep))
    got = np.array(values)
    n = len(got)
    return float(np.sqrt((n - 1) / n * np.sum((got - got.mean()) ** 2)))


def number(value: float) -> float | None:
    return float(sd.rounded(float(value))) if np.isfinite(value) else None


def pattern(amplitude: np.ndarray) -> np.ndarray:
    """(track, ...) amplitudes less the track median of each entry."""
    return np.asarray(amplitude - np.median(amplitude, axis=0))


def bin_row(a: np.ndarray, b: np.ndarray, formal: float) -> dict[str, Any]:
    s, n = shared(a, b)
    total = a + b - np.median(a + b)
    cov = float(np.cov(a, b)[0, 1])
    plain = (float(np.var(a, ddof=1)) + float(np.var(b, ddof=1))) / 2
    largest = float(np.max(total**2) / np.sum(total**2)) if np.any(total) else 0.0
    return {
        "shared": number(s),
        "noise_of_a_half": number(n),
        "share": number(share_of(s, n)),
        "share_error": number(jackknife(lambda k: share_of(*shared(a[k], b[k])), len(a))),
        "share_of_a_full_bin": number(share_of(s, n / 2)),
        "share_classical": number(cov / plain if plain > 0 else float("nan")),
        "formal_variance": number(formal),
        "excess_over_formal": number(s - formal),
        "shared_over_formal": number(s / formal),
        "one_track_dominates": largest >= DOMINATED,
    }


def level_fit(first: np.ndarray, second: np.ndarray, level: np.ndarray, window: int) -> dict[str, Any]:
    """P = a(track) + b(track) B(t) in each half; first and second are (track, bin), level (half, bin).

    The level part and the constant part are shared variances across the halves, the level part at the window bins.
    """

    def fit(p: np.ndarray, b: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        design = np.stack([np.ones_like(b), b], axis=1)
        coefficient = np.linalg.lstsq(design, p.T, rcond=None)[0]
        return coefficient[0], coefficient[1], p - (design @ coefficient).T

    (a0, b0, r0), (a1, b1, r1) = fit(first, level[0]), fit(second, level[1])

    def parts(keep: np.ndarray) -> tuple[float, float, float]:
        constant = max(shared(a0[keep], a1[keep])[0], 0.0)
        grows = np.mean([shared(b0[keep] * level[0, t], b1[keep] * level[1, t])[0] for t in range(window)])
        rest = np.mean([shared(r0[keep, t], r1[keep, t])[0] for t in range(window)])
        whole = np.mean([shared(first[keep, t], second[keep, t])[0] for t in range(window)])
        risen = max(float(grows), 0.0)
        of_level = risen / (risen + constant) if risen + constant > 0 else float("nan")
        return of_level, float(rest / whole) if whole > 0 else float("nan"), constant

    every = np.ones(len(a0), bool)
    of_level, left, constant = parts(every)
    if not np.isfinite(of_level + left):
        verdict = "no shared pattern"
    elif left > NEITHER:
        verdict = "neither"
    elif of_level >= FOLLOWS:
        verdict = "follows the level"
    else:
        verdict = "constant" if of_level <= CONSTANT else "both terms"
    return {
        "level_share": number(of_level),
        "level_share_error": number(jackknife(lambda k: parts(k)[0], len(a0))),
        "residual_share": number(left),
        "shared_constant_term": number(constant),
        "verdict": verdict,
    }


def moved_correlation(zero: np.ndarray, moved: np.ndarray) -> float:
    """zero and moved are (half, track, bin): the shared pattern at two readings, each half against the other."""
    bins = range(zero.shape[2])
    cross = sum(shared(zero[0, :, t], moved[1, :, t])[0] + shared(moved[0, :, t], zero[1, :, t])[0] for t in bins) / 2
    one = sum(shared(zero[0, :, t], zero[1, :, t])[0] for t in bins)
    two = sum(shared(moved[0, :, t], moved[1, :, t])[0] for t in bins)
    return float(cross / np.sqrt(one * two)) if one > 0 and two > 0 else float("nan")


def statistics(
    fits: np.ndarray, level: np.ndarray, reads: tuple[str, ...] = READS, bins: tuple[int, ...] = BINS
) -> dict[str, Any]:
    """fits is (split, half, track, reading, bin, 2), level (split, half, bin)."""
    out: dict[str, Any] = {}
    window = [k for k, b in enumerate(bins) if b in WINDOW]
    for s, split in enumerate(SPLITS):
        amplitude, variance = fits[s, ..., 0], fits[s, ..., 1]
        # A bin thin in the cadences has no fit on any track; it leaves every statistic.
        live = np.isfinite(amplitude).any(axis=(0, 1, 2))
        track = np.isfinite(amplitude[..., live]).all(axis=(0, 2, 3))
        require(int(track.sum()) * 2 >= amplitude.shape[1], "under half of the tracks have a fit in every bin")
        at = [k for k in range(len(bins)) if live[k]]
        wide = [i for i, k in enumerate(at) if k in window]
        require(wide == list(range(len(wide))) and len(wide) > 0, "the window bins do not lead")
        # (half, track, reading, live bin)
        p = np.stack([pattern(amplitude[half][track][..., at]) for half in range(2)])
        formal = np.median(variance[:, track][..., at].mean(axis=0), axis=0)
        rows = {str(bins[k]): bin_row(p[0, :, 0, i], p[1, :, 0, i], float(formal[0, i])) for i, k in enumerate(at)}

        def pooled(chosen: list[int], keep: np.ndarray, p: np.ndarray = p) -> float:
            pairs = [shared(p[0, keep, 0, i], p[1, keep, 0, i]) for i in chosen]
            return share_of(sum(v[0] for v in pairs), sum(v[1] for v in pairs))

        base = [i for i in range(len(at)) if i not in wide]
        record: dict[str, Any] = {"bins": rows, "tracks": int(track.sum())}
        for name, chosen in (("window", wide), ("baseline", base)):
            if not chosen:
                continue
            values = [rows[str(bins[at[i]])]["share"] for i in chosen]
            record[name] = {
                "bins": len(chosen),
                "at_least_structure": sum(v is not None and v >= STRUCTURE for v in values),
                "at_most_noise": sum(v is not None and v <= NOISE for v in values),
                "median_share": number(float(np.median([v for v in values if v is not None]))),
                "pooled_share": number(pooled(chosen, np.ones(p.shape[1], bool))),
                "pooled_share_error": number(jackknife(partial(pooled, chosen), p.shape[1])),
            }
        parked = [r for r in ("path", "parked") if r in reads]
        if base:
            used = level[s][:, at]
            record["level"] = {
                r: level_fit(p[0, :, reads.index(r)], p[1, :, reads.index(r)], used, len(wide)) for r in parked
            }
        zero = p[:, :, reads.index("path")][:, :, wide]
        record["column_move"] = {}
        for r in reads:
            if not r.startswith("move"):
                continue
            moved = p[:, :, reads.index(r)][:, :, wide]
            record["column_move"][r] = {
                "correlation": number(moved_correlation(zero, moved)),
                "error": number(jackknife(lambda k, m=moved, z=zero: moved_correlation(z[:, k], m[:, k]), p.shape[1])),
            }
        far = [v["correlation"] for r, v in record["column_move"].items() if abs(int(r[4:])) >= FAR_MOVE]
        if far and all(v is not None for v in far):
            value = float(np.mean(far))
            record["columns"] = "row pattern" if value >= ROW else "tied to pixels" if value <= PIXEL else "both"
        out[split] = record
    return out


def verdict(squares: dict[str, Any]) -> dict[str, str]:
    """Per split, "structure" or "noise" when ENOUGH window bins say so on every square, else "both"."""
    each = {}
    for split in SPLITS:
        windows = [square[split]["window"] for square in squares.values()]
        if all(w["at_least_structure"] >= ENOUGH for w in windows):
            each[split] = "structure"
        else:
            each[split] = "noise" if all(w["at_most_noise"] >= ENOUGH for w in windows) else "both"
    values = set(each.values())
    return {**each, "overall": values.pop() if len(values) == 1 else "both"}


def star_rows(source: Any, xy: np.ndarray, gap: int) -> dict[str, Any]:
    """The five brightest model rows within REACH of the nine offsets and of the columns of the window."""
    along = xy[-1] - xy[0]
    along = along / np.linalg.norm(along)
    across = ss.normal(xy)
    window = xy[[gap + k for k in WINDOW]] - xy[gap]
    span = (float((window @ along).min()) - REACH, float((window @ along).max()) + REACH)
    gaia = source.gaia
    offset_xy = (
        np.stack([np.asarray(gaia[f"sector_{SECTOR}_x"]), np.asarray(gaia[f"sector_{SECTOR}_y"])], axis=1) - xy[gap]
    )
    d, u = offset_xy @ across, offset_xy @ along
    chosen = np.flatnonzero((d >= NINE[0] - REACH) & (d <= NINE[1] + REACH) & (u >= span[0]) & (u <= span[1]))
    magnitude = np.asarray(gaia["phot_g_mean_mag"], float)
    brightest = chosen[np.argsort(magnitude[chosen], kind="stable")][:5]
    r = sd.rounded
    return {
        "searched": {
            "offsets": [NINE[0] - REACH, NINE[1] + REACH],
            "along_the_path_from_the_first_window_bin": [r(span[0]), r(span[1])],
            "model_rows_searched": int(chosen.size),
        },
        "brightest": [
            {
                "designation": str(gaia["DESIGNATION"][i]),
                "g": r(float(magnitude[i])),
                "tess_mag": r(float(gaia["tess_mag"][i])),
                "offset_from_the_path": r(float(d[i])),
                "rows_outside_the_nine_tracks": r(float(max(0.0, NINE[0] - d[i], d[i] - NINE[1]))),
                "along": r(float(u[i])),
            }
            for i in brightest
        ],
    }


def stars(folder: Path) -> dict[str, Any]:
    import tno2_forced_recovery as tf

    source = tf.source(folder, SECTOR)
    if source is None:
        raise ValueError("the square leaves the science pixels")
    times, pos = tf.ephemeris(folder / str(SECTOR) / "ephem.json")
    t = np.asarray(source.time)
    xy = np.asarray(source.wcs.all_world2pix(np.stack([np.interp(t, times, c) for c in pos.T], 1), 0))
    return star_rows(source, xy, int(np.argmax(np.diff(t))) + 1)


# docs/evidence/anu_qrng/draw-2026-12-28T174219Z.json, index 3; each synthetic cube is its own stream of it.
SEED = 24115
# Synthetic cubes of the self-test: cadences per bin, bins before and after the gap, rows and columns.
EACH, BEFORE, AFTER, SHAPE = 8, 40, 60, (120, 100)


def synthetic(kind: str, stream: int = 0) -> tuple[np.ndarray, list[np.ndarray], np.ndarray, np.ndarray, np.ndarray]:
    """A cadence cube with a level that decays after one gap, and one planted cause.

    "pixels" and "rows" plant a fixed pattern times the level (shared structure); "noise" plants cadence noise in the
    window bins alone, which the background samples do not hold; "background" plants cadence noise in every bin but the
    window bins, so the error of a window bin is that of its background samples.
    """
    from scipy.ndimage import gaussian_filter

    rng = np.random.default_rng([SEED, stream])
    count = BEFORE + AFTER
    t = np.r_[np.arange(BEFORE) * 0.125, BEFORE * 0.125 + 1.4 + np.arange(AFTER) * 0.125]
    level = np.where(np.arange(count) >= BEFORE, 1000 * np.exp(-(np.arange(count) - BEFORE) / 6.0), 0.0) + 10
    spread_of_pixels = np.ones(SHAPE)
    if kind == "strap" or kind.startswith("smooth"):
        # Star-like blobs of noise, so the temporal variance and with it the GLS weights differ between pixels.
        blobs = gaussian_filter((rng.random(SHAPE) < 0.02).astype(float), 1.0)
        spread_of_pixels += 30 * blobs / blobs.max()
    cube = 0.01 * spread_of_pixels * rng.standard_normal((count, EACH, *SHAPE))
    window = [BEFORE + k for k in WINDOW]
    if kind in ("pixels", "rows"):
        noise = rng.standard_normal(SHAPE if kind == "pixels" else (SHAPE[0], 1))
        fixed = np.broadcast_to(gaussian_filter(noise, 0.8 if kind == "pixels" else (0.8, 0)), SHAPE)
        cube += fixed[None, None] * (level / 100)[:, None, None, None]
    elif kind == "strap":
        columns = gaussian_filter(rng.standard_normal((1, SHAPE[1])), (0, 0.8))
        cube += np.broadcast_to(columns, SHAPE)[None, None] * (level / 100)[:, None, None, None]
    elif kind.startswith("smooth"):
        # A background smooth over the number of pixels after the word, of one standard deviation at every scale.
        field = gaussian_filter(rng.standard_normal(SHAPE), float(kind.removeprefix("smooth")))
        cube += (0.3 * field / field.std())[None, None] * (level / 100)[:, None, None, None]
    elif kind == "noise":
        cube[window] += 1.0 * rng.standard_normal((len(window), EACH, *SHAPE))
    else:
        rest = [i for i in range(count) if i not in window]
        cube[rest] += 1.0 * rng.standard_normal((len(rest), EACH, *SHAPE))
    groups = [np.arange(EACH) + EACH * i for i in range(count)]
    path = np.stack([50.3 - 0.33 * (np.arange(count) - BEFORE), np.full(count, 59.8)], axis=1)
    return cube.reshape(count * EACH, *SHAPE).astype(np.float32), groups, t, path, level


def synthetic_grid() -> np.ndarray:
    return np.asarray(np.exp(-0.5 * ((np.indices((23, 23)) - 11) ** 2).sum(axis=0) / 9.0))


def study(kind: str, reads: tuple[str, ...], bins: tuple[int, ...], stream: int = 0) -> dict[str, Any]:
    cube, groups, t, path, level = synthetic(kind, stream)
    halves, _ = halve(cube, groups)
    fits = measured(halves.astype(float), t, path, synthetic_grid(), reads, bins)
    gap = BEFORE
    at = [gap + b for b in bins]
    return statistics(fits, np.broadcast_to(level[at], (len(SPLITS), 2, len(at))), reads, bins)


def weight_study(kind: str) -> dict[str, Any]:
    """The weight test on one synthetic cube, per split."""
    cube, groups, t, path, _ = synthetic(kind)
    halves, _ = halve(cube, groups)
    fits = weighed(halves.astype(float), t, path, synthetic_grid())
    return {split: weight_split(fits[s]) for s, split in enumerate(SPLITS)}


def mutant(kind: str) -> dict[str, Any]:
    """window_fit of a made-up shared pattern: "level" follows it, "step" is constant and "ramp" rises as it falls."""
    rng = np.random.default_rng([SEED, 200])
    bright = 1000 * np.exp(-np.arange(len(WINDOW)) / 6.0) + 10
    shape = {
        "level": bright,
        "step": np.full(bright.shape, 500.0),
        "ramp": 500.0 * np.arange(1, len(WINDOW) + 1) / len(WINDOW),
    }[kind]
    common = np.outer(rng.standard_normal(84), shape / 100)
    first, second = common + 0.05 * rng.standard_normal((2, *common.shape))
    # The registered fit sees 30 quiet bins beside the window, at the level of the baseline and with no pattern.
    quiet = np.zeros((84, QUIET_BINS))
    whole = np.stack([np.r_[bright + 220, np.full(QUIET_BINS, 230.0)]] * 2)
    wide = level_fit(np.hstack([first, quiet]), np.hstack([second, quiet]), whole, len(WINDOW))
    return {**window_fit(first, second, np.stack([bright, bright])), "registered_fit": wide}


def shared_background() -> float:
    """The control of the split: halves of the window bins against one background of full bins reads as structure."""
    cube, groups, t, path, _ = synthetic("background")
    halves, _ = halve(cube, groups)
    full = np.stack([cube[g].mean(0) for g in groups]).astype(float)
    grid, p = synthetic_grid(), np.empty((2, len(OFFSETS), len(WINDOW)))
    for k, b in enumerate(WINDOW):
        index = BEFORE + b
        kept = full[index].copy()
        for half in range(2):
            full[index] = halves[0, half, index]
            for j, offset in enumerate(OFFSETS):
                p[half, j, k] = ss.bin_fit(full, t, index, path + offset * ss.normal(path), grid)[0]
        full[index] = kept
    pairs = [shared(*(p[half, :, k] - np.median(p[half, :, k]) for half in (0, 1))) for k in range(len(WINDOW))]
    return share_of(sum(v[0] for v in pairs), sum(v[1] for v in pairs))


def self_test() -> None:
    group = np.arange(10, 17)
    for split, want in (("interleaved", ([10, 12, 14, 16], [11, 13, 15])), ("time", ([10, 11, 12], [13, 14, 15, 16]))):
        two = split_cadences(group, split)
        require([list(v) for v in two] == [list(v) for v in want], f"{split} split {two}")
        require(not set(two[0]) & set(two[1]), "a cadence enters both halves")
    cube = np.arange(4 * 3 * 2, dtype=np.float32).reshape(4, 3, 2) ** 2
    halves, thin = halve(cube, [np.array([0, 1, 2]), np.array([3])])
    require(thin.tolist() == [False, True], "a bin of one cadence is not thin")
    require(bool(np.array_equal(halves[0, 0, 0], cube[[0, 2]].mean(0))), "the interleaved half")
    require(bool(np.array_equal(halves[1, 1, 0], cube[[1, 2]].mean(0))), "the second half")

    got = {kind: mutant(kind) for kind in ("level", "step", "ramp")}
    name, share = "correlation_of_the_amplitude_with_the_level", "residual_share_of_a_constant"
    require(got["level"][name] >= 0.9 and got["level"][share] >= 0.1, f"a pattern times the level: {got['level']}")
    require(got["step"][share] <= 0.05, f"a constant step is not left by a constant: {got['step']}")
    require(got["ramp"][name] <= -0.9, f"a rising ramp correlates with the level: {got['ramp']}")
    wide = {kind: got[kind]["registered_fit"] for kind in got}
    require(wide["step"]["verdict"] == "follows the level", f"the registered fit of a step: {wide['step']}")
    require(wide["ramp"]["level_share"] >= FOLLOWS, f"the registered fit of a ramp: {wide['ramp']}")
    require(wide["ramp"]["verdict"] == "neither", f"the registered fit of a ramp: {wide['ramp']}")
    fits = {kind: got[kind]["fit"]["verdict"] for kind in got}
    require(fits == {"level": "follows the level", "step": "constant", "ramp": "both terms"}, f"window fits {fits}")

    # The weight test: a column pattern scatters the tracks through uneven weights alone; a pixel pattern survives.
    for split, record in weight_study("strap").items():
        require(record["verdict"] == "the weights make the scatter", f"{split}: a column pattern reads {record}")
    for split, record in weight_study("pixels").items():
        require(record["verdict"] == "the weights do not", f"{split}: a pixel pattern reads {record}")
    # A background smooth over 16 pixels or more is lost at equal weights. A finer one keeps some scatter of its own.
    lost, kept = "the weights make the scatter", "the weights do not"
    for scale, reads_as in ((3, kept), (6, "undecided"), (12, "undecided"), (16, lost), (24, lost)):
        for split, record in weight_study(f"smooth{scale}").items():
            require(record["verdict"] == reads_as, f"{split}: a background of {scale} pixels reads {record}")

    a, b = np.arange(84.0), np.arange(84.0)
    require(shared(a, b)[1] == 0 and share_of(*shared(a, b)) == 1, "equal readings hold noise")

    # Shared structure that follows the level and is tied to pixels, on both splits.
    reads = ("path", "move-25", "move-15", "move+15", "move+25", "parked")
    got = study("pixels", reads, BINS)
    for split in SPLITS:
        window = got[split]["window"]
        require(window["at_least_structure"] == 10, f"{split}: shared structure reads {window}")
        fit = got[split]["level"]["parked"]
        require(fit["verdict"] == "follows the level", f"{split}: a pattern times the level reads {fit}")
        require(got[split]["columns"] == "tied to pixels", f"{split}: pixels read {got[split]['column_move']}")
    require(verdict({"a": got})["overall"] == "structure", "structure has another verdict")
    rows = study("rows", reads, BINS)["interleaved"]
    require(rows["columns"] == "row pattern", f"rows read {rows['column_move']}")

    # Independent noise that the formal error misses.
    got = study("noise", ("path",), WINDOW)
    for split in SPLITS:
        window = got[split]["window"]
        require(window["pooled_share"] <= NOISE and window["at_least_structure"] == 0, f"noise {split}: {window}")
        first = got[split]["bins"]["0"]
        require(first["noise_of_a_half"] >= 10 * first["formal_variance"], f"the formal error holds the noise: {first}")

    # An error through the background samples. The window bins share most background samples, so one cube spreads the
    # pooled share by 0.14 to 0.19 (36 seeds); the bound holds for the mean over four cubes and both splits.
    shares = []
    for stream in range(4):
        got = study("background", ("path",), WINDOW, stream)
        for split in SPLITS:
            window = got[split]["window"]
            require(window["at_least_structure"] == 0, f"a shared error reads as structure: cube {stream} {window}")
            shares.append(window["pooled_share"])
    require(float(np.mean(shares)) <= NOISE, f"disjoint backgrounds read {shares}")
    control = shared_background()
    require(control >= STRUCTURE, f"a shared background reads {control:.3f}; the plant does not test the split")
    print("self-test passed")


def main() -> None:
    command, *args = sys.argv[1:] or [""]
    paths = [Path(p).resolve() for p in args if not p.startswith("--")]
    if command == "--self-test" and not args:
        self_test()
    elif command == "measure" and len(args) == 2:
        measure(*paths)
    elif command == "weights" and len(args) == 2:
        weights(*paths)
    elif command in ("window", "weigh") and len(args) in (2, 4) and (len(args) == 2 or args[2] in ("--out", "--check")):
        run = window if command == "window" else weigh
        ff.emit(run(paths[0], paths[1]), args[2:])
    elif command == "stars" and len(args) in (1, 3) and (len(args) == 1 or args[1] in ("--out", "--check")):
        ff.emit(stars(paths[0]), args[1:])
    elif command == "verdict" and len(args) in (2, 4) and (len(args) == 2 or args[2] in ("--out", "--check")):
        squares = {}
        for name, path in zip(("read", "far1"), paths, strict=False):
            with np.load(path) as data:
                squares[name] = statistics(data["fits"], data["level"])
                squares[name]["level_of_the_window"] = [sd.rounded(float(v)) for v in data["level"][0, 0, :10]]
                squares[name]["fewest_cadences"] = int(data["cadences"].min())
        ff.emit({"squares": squares, "verdict": verdict({k: v for k, v in squares.items()})}, args[2:])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
