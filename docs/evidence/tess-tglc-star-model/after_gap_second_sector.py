"""Does the after-gap pattern of sector 59 return at the same detector pixels in another sector, under other stars?

The predictions are those of PREDICTIONS-after-gap-second-sector.md. Per square of 140 pixels and per half of the
cadences, the star model residual of every pixel is fitted as a + b B over the bins 0 to 9 and 20 to 49 after the orbit
gap, with B the median raw flux of the square in the bin. The map of b passes through the zero-sum matched filter that
the equal-weight amplitude of a track applies to a patch. A response error of the pixels is a fraction of the light on
them, so its map is the same in both sectors and the correlation of the two maps peaks at zero shift. The other shifts
give the null. No random draw enters.

A folder holds SECTOR/ and cones/ in the layout of tno2_forced_recovery.py.

  place FOLDER SECTOR SQUARE   the plan of the four tiles for the square "read" or "far", from the header of one frame
  fetch FOLDER SECTOR          its tiles and its Gaia cone
  maps FOLDER SECTOR NPZ [SHIFT]
                               slope maps per split and half, star model flux and level; with SHIFT a fixed response
                               pattern of 1 percent, moved by SHIFT columns, multiplies the cadences first
  track FOLDER59 SQUARE NPZ    the detector path of the retained track of sector 59 against the time after the gap
  parked FOLDER SECTOR PATH.npz NPZ
                               fits of the 84 offset tracks parked at the detector places of sector 59
  verdict READ59 READ2 FAR59 FAR2 [--tracks READ2.npz FAR2.npz] [--out JSON | --check JSON]
  explore READ59 READ2 FAR59 FAR2 [--out JSON | --check JSON]
                               exploratory, written after the verdict: the width of the returning part beside patterns
                               of known width laid into the same residuals, its share of each sector and its size by
                               star light
  margins READ59 READ2 FAR59 FAR2 PLANT59READ MOVED2READ PLANT59FAR MOVED2FAR [--out JSON | --check JSON]
                               exploratory: the null without the planted peak, at wider shifts and along columns
  weights READ.npz [--out JSON | --check JSON]
                               the equal-weight rule of the first study on the read square, after its rerun control
  --self-test
"""

from __future__ import annotations

import json
import sys
import warnings
from functools import partial
from pathlib import Path
from typing import Any

import numpy as np
from scipy.signal import fftconvolve
from scipy.stats import rankdata

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "gororoba_quantum"))

import after_gap_frame_halves as fh  # noqa: E402
import gls_forced_recovery as gfr  # noqa: E402
import strap_distance as sd  # noqa: E402

import parallel  # noqa: E402

FIRST, SECOND = 59, 67
CCD = 4
SQUARES = {"read": (943, 1362), "far": (1103, 1342)}
SIZE = 140
HALF = 5
# Shifts of one map against the other, and the least shift that counts for the null: a patch is 11 pixels wide.
REACH, APART = 20, 11
STRAP_MARGIN = 8.0
POWER, RETURNS, TRACE = 0.3, 0.5, 0.1
SIGMA_IN, SIGMA_OUT = 5.0, 3.0
LEVEL = 300.0
PLANT = 0.01
NEAR_RATIO = 2.0


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def slopes(cube: np.ndarray, level: np.ndarray) -> np.ndarray:
    """b of residual = a + b level, per pixel; cube is (bin, y, x). A pixel without a value in some bin is NaN."""
    x = level - level.mean()
    return np.asarray(np.tensordot(x, cube, axes=(0, 0)) / (x @ x))


def matched(slope: np.ndarray, kernel: np.ndarray) -> np.ndarray:
    """The equal-weight amplitude of every full patch: the fit of kernel plus a constant, NaN where a pixel lacks."""
    zero = kernel - kernel.mean()
    weight = zero / (zero * kernel).sum()
    bad = ~np.isfinite(slope)
    filled = np.where(bad, 0.0, slope)
    out = fftconvolve(filled, weight[::-1, ::-1], mode="same")
    touched = fftconvolve(bad.astype(float), np.ones_like(weight), mode="same") > 0.5
    out[touched] = np.nan
    out[:HALF] = out[-HALF:] = np.nan
    out[:, :HALF] = out[:, -HALF:] = np.nan
    return np.asarray(out)


def correlation(a: np.ndarray, b: np.ndarray) -> float:
    """Rank correlation over the places where both have a value."""
    keep = np.isfinite(a) & np.isfinite(b)
    require(int(keep.sum()) >= 50, "too few common places")
    return float(np.corrcoef(rankdata(a[keep]), rankdata(b[keep]))[0, 1])


def shifted(lag: tuple[int, int], a: np.ndarray, b: np.ndarray) -> float:
    dy, dx = lag
    h, w = a.shape
    one = a[max(dy, 0) : h + min(dy, 0), max(dx, 0) : w + min(dx, 0)]
    two = b[max(-dy, 0) : h + min(-dy, 0), max(-dx, 0) : w + min(-dx, 0)]
    return correlation(one, two)


def compare(first: np.ndarray, second: np.ndarray) -> dict[str, Any]:
    """first and second are (half, y, x) matched maps of the two sectors on the same detector pixels."""
    lags = [(dy, dx) for dy in range(-REACH, REACH + 1) for dx in range(-REACH, REACH + 1)]
    a, b = first.mean(axis=0), second.mean(axis=0)
    values = np.array(parallel.ordered_map(partial(shifted, a=a, b=b), lags))
    zero = lags.index((0, 0))
    null = values[[max(abs(dy), abs(dx)) >= APART for dy, dx in lags]]
    # The correlation of two halves is the reliability of one; the mean of both has 2 r / (1 + r).
    half = [correlation(m[0], m[1]) for m in (first, second)]
    full = [2 * r / (1 + r) if r > 0 else 0.0 for r in half]
    ceiling = float(np.sqrt(full[0] * full[1]))
    spread = float(np.sqrt(np.mean(null**2)))
    found = {
        "places": int((np.isfinite(a) & np.isfinite(b)).sum()),
        "at_zero": fh.number(values[zero]),
        "null_rms": fh.number(spread),
        "null_largest": fh.number(float(np.abs(null).max())),
        "sigma": fh.number(values[zero] / spread),
        "peak": list(lags[int(np.argmax(values))]),
        "half_correlation": [fh.number(r) for r in half],
        "shared_fraction": fh.number(values[zero] / ceiling) if ceiling > 0 else None,
        "shared_fraction_error": fh.number(spread / ceiling) if ceiling > 0 else None,
    }
    return {**found, "verdict": read(found)}


def read(found: dict[str, Any]) -> str:
    if min(found["half_correlation"]) < POWER:
        return "no power"
    fraction, sigma = found["shared_fraction"], found["sigma"]
    near = max(abs(v) for v in found["peak"]) <= 1
    if sigma >= SIGMA_IN and near:
        return "returns" if fraction >= RETURNS else "part of it returns" if fraction >= TRACE else "a trace returns"
    if sigma <= SIGMA_OUT and fraction + 2 * found["shared_fraction_error"] < RETURNS:
        return "does not return"
    return "undecided"


def star_ratio(maps: np.ndarray, model: np.ndarray, kernel: np.ndarray) -> float:
    """Scatter of the map in the quarter of places with the most star model light over that with the least."""
    light = fftconvolve(np.nan_to_num(model), np.ones_like(kernel), mode="same")
    a = maps.mean(axis=0)
    keep = np.isfinite(a)
    low, high = np.quantile(light[keep], [0.25, 0.75])
    return float(fh.spread(a[keep & (light >= high)]) / fh.spread(a[keep & (light <= low)]))


def load(path: Path) -> dict[str, np.ndarray]:
    with np.load(path, allow_pickle=False) as held:
        return {k: held[k] for k in held.files}


def far_from_straps(left: int) -> np.ndarray:
    columns = [sd.science_column(left, u) for u in range(SIZE)]
    return np.array([sd.strap_distance(c)[0] >= STRAP_MARGIN for c in columns])


def square_record(name: str, first: dict[str, np.ndarray], second: dict[str, np.ndarray]) -> dict[str, Any]:
    kernel = first["kernel"]
    clear = far_from_straps(SQUARES[name][0])
    out: dict[str, Any] = {
        "level_above_quiet": [
            fh.number(float(d["level"][0].mean(axis=0)[0] - np.median(d["level"][0].mean(axis=0)[10:])))
            for d in (first, second)
        ]
    }
    enough = min(v for v in out["level_above_quiet"]) >= LEVEL
    for s, split in enumerate(fh.SPLITS):
        maps = []
        for d in (first, second):
            m = np.stack([matched(d["slopes"][s, half], kernel) for half in range(2)])
            m[:, :, ~clear] = np.nan
            maps.append(m)
        row = compare(*maps)
        if not enough:
            row["verdict"] = "no power"
        row["star_light_ratio"] = [
            fh.number(star_ratio(m, d["model"], kernel)) for m, d in zip(maps, (first, second), strict=True)
        ]
        out[split] = row
    return out


def track_record(first: np.ndarray, level: np.ndarray, second: dict[str, np.ndarray]) -> dict[str, Any]:
    """The slopes of the 84 parked tracks in both sectors; fits are (split, half, track, bin)."""
    out = {}
    for s, split in enumerate(fh.SPLITS):
        b = []
        for fits, lev in ((first, level), (second["fits"][..., 0, :, 0], second["level"])):
            b.append(np.array([slopes(fits[s, half].T[:, None, :], lev[s, half])[0] for half in range(2)]))
        keep = np.isfinite(b[0]).all(axis=0) & np.isfinite(b[1]).all(axis=0)
        one, two = (v[:, keep].mean(axis=0) for v in b)
        out[split] = {
            "tracks": int(keep.sum()),
            "correlation": fh.number(correlation(one, two)),
            "error": fh.number(fh.jackknife(lambda k, p=one, q=two: correlation(p[k], q[k]), int(keep.sum()))),
            "half_correlation": [fh.number(correlation(v[0, keep], v[1, keep])) for v in b],
        }
    return out


def verdict(paths: list[Path], tracks: list[Path]) -> dict[str, Any]:
    record: dict[str, Any] = {"sectors": [FIRST, SECOND], "squares": {}}
    held = parallel.ordered_map(load, paths, min_items=8)
    for k, name in enumerate(SQUARES):
        record["squares"][name] = square_record(name, held[2 * k], held[2 * k + 1])
        if tracks:
            old = load(HERE / "after-gap-frame-halves" / ("halves-read.npz" if name == "read" else "halves-far1.npz"))
            parked = old["fits"][:, :, :, fh.READS.index("parked"), :, 0]
            record["squares"][name]["tracks"] = track_record(parked, old["level"], load(tracks[k]))
    found = [record["squares"][n][s]["verdict"] for n in SQUARES for s in fh.SPLITS]
    record["verdict"] = found[0] if len(set(found)) == 1 else "mixed: " + "; ".join(found)
    return record


RINGS = {
    "0": ((0, 0),),
    "1": ((0, 1), (0, -1), (1, 0), (-1, 0)),
    "2": ((0, 2), (0, -2), (2, 0), (-2, 0)),
    "3": ((0, 3), (0, -3), (3, 0), (-3, 0)),
}
WIDTHS = (0.0, 0.5, 1.0, 2.0, 4.0)
# Shifts that part the two residuals before a known pattern enters both; the share of the smoothest one in a mixture.
PARTED = [(dy * k, dx * k) for k in (15, 25, 35, 45) for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1))]
SMOOTH_SHARE = 0.1


def rings(a: np.ndarray, b: np.ndarray) -> list[float | None]:
    """Mean correlation of two maps at each distance of RINGS, over that at zero shift."""
    found = [np.mean([shifted(lag, a, b) for lag in lags]) for lags in RINGS.values()]
    return [fh.number(float(v / found[0])) for v in found]


def laid_in(job: tuple[int, tuple[int, int]], a: np.ndarray, b: np.ndarray, kernel: np.ndarray, kind: str) -> list[Any]:
    """rings of a known pattern in the residuals of the two sectors, one moved so that nothing real returns.

    The pattern is scaled until the correlation at zero shift is that of the data, so its width is read under the same
    noise and the same ranks."""
    from scipy.ndimage import gaussian_filter

    number, lag = job
    y, x = np.indices((SIZE, SIZE), dtype=float)

    def smooth(width: float, k: int) -> np.ndarray:
        field = waves(x, y, k)
        out = matched(gaussian_filter(field, width) if width else field, kernel)
        return out / np.nanstd(out)

    if kind == "mixed":
        parts = (smooth(0.0, 3 + number), smooth(WIDTHS[-1], 40 + number))
        known = np.sqrt(1 - SMOOTH_SHARE) * parts[0] + np.sqrt(SMOOTH_SHARE) * parts[1]
    else:
        known = smooth(float(kind), 3 + number)
    goal, moved = shifted((0, 0), a, b), np.roll(b, lag, axis=(0, 1))
    low, high = 0.0, 4.0
    for _ in range(12):
        scale = (low + high) / 2
        one, two = (
            a + scale * fh.spread(a[np.isfinite(a)]) * known,
            moved + scale * fh.spread(b[np.isfinite(b)]) * known,
        )
        low, high = (scale, high) if shifted((0, 0), one, two) < goal else (low, scale)
    return rings(one, two)


def widths(a: np.ndarray, b: np.ndarray, kernel: np.ndarray) -> dict[str, Any]:
    out = {}
    for kind in (*(f"{w}" for w in WIDTHS), "mixed"):
        work = partial(laid_in, a=a, b=b, kernel=kernel, kind=kind)
        found = np.array(parallel.ordered_map(work, list(enumerate(PARTED)), min_items=2), dtype=float)
        out[kind] = {
            "mean": [fh.number(float(v)) for v in found.mean(axis=0)],
            "scatter": [fh.number(float(v)) for v in found.std(axis=0, ddof=1)],
        }
    return out


def lagged(first: np.ndarray, second: np.ndarray, lags: list[tuple[int, int]]) -> dict[str, Any]:
    a, b = first.mean(axis=0), second.mean(axis=0)
    null = np.array(parallel.ordered_map(partial(shifted, a=a, b=b), lags))
    zero, rms = shifted((0, 0), a, b), float(np.sqrt(np.mean(null**2)))
    return {
        "rms": fh.number(rms),
        "largest": fh.number(float(np.abs(null).max())),
        "sigma_at_zero": fh.number(zero / rms),
    }


def margins(paths: list[Path]) -> dict[str, Any]:
    held = parallel.ordered_map(load, paths, min_items=8)
    near = [(dy, dx) for dy in range(-REACH, REACH + 1) for dx in range(-REACH, REACH + 1)]
    near = [lag for lag in near if max(map(abs, lag)) >= APART]
    wide = [(dy, dx) for dy in range(-35, 36, 2) for dx in range(-35, 36, 2) if max(abs(dy), abs(dx)) >= 25]
    out: dict[str, Any] = {}
    for k, name in enumerate(SQUARES):
        clear = far_from_straps(SQUARES[name][0])

        def filtered(d: dict[str, np.ndarray], kernel: np.ndarray, clear: np.ndarray = clear) -> np.ndarray:
            m = np.stack([matched(d["slopes"][0, half], kernel) for half in range(2)])
            m[:, :, ~clear] = np.nan
            return m

        real = [filtered(d, held[2 * k]["kernel"]) for d in held[2 * k : 2 * k + 2]]
        moved = [filtered(d, held[4 + 2 * k]["kernel"]) for d in held[4 + 2 * k : 6 + 2 * k]]
        out[name] = {
            "shifts_25_to_35": lagged(real[0], real[1], wide),
            "same_columns_shifted_rows_11_to_20": lagged(real[0], real[1], [lag for lag in near if lag[1] == 0]),
            "moved_control_without_its_peak": lagged(
                moved[0], moved[1], [(dy, dx) for dy, dx in near if max(abs(dy), abs(dx - 15)) > 5]
            ),
        }
    return out


def without_block(corner: tuple[int, int], a: np.ndarray, b: np.ndarray, side: int) -> list[float]:
    top, left = corner
    part = a.copy()
    part[top : top + side, left : left + side] = np.nan
    return [np.nan if v is None else v for v in rings(part, b)]


def ring_errors(a: np.ndarray, b: np.ndarray, side: int = 35) -> list[float | None]:
    """Jackknife errors of rings over square blocks, wider than a patch and the largest distance together."""
    corners = [(top, left) for top in range(0, SIZE, side) for left in range(0, SIZE, side)]
    corners = [(y, x) for y, x in corners if np.isfinite(a[y : y + side, x : x + side]).any()]
    held = np.array(parallel.ordered_map(partial(without_block, a=a, b=b, side=side), corners, min_items=2))
    n = len(held)
    return [fh.number(float(v)) for v in np.sqrt((n - 1) / n * ((held - held.mean(axis=0)) ** 2).sum(axis=0))]


def shares(a: np.ndarray, b: np.ndarray, clip: float = 3.0) -> dict[str, Any]:
    """The part of the variance of each map that one pattern of the same size in both would hold.

    Two estimates: the rank correlation times the ratio of the robust scatters, and the covariance over the variance
    with values cut at CLIP scatters. A response error is a fraction of the light, so it has one size in both."""
    keep = np.isfinite(a) & np.isfinite(b)
    one, two = a[keep], b[keep]
    size = [fh.spread(one), fh.spread(two)]
    r = correlation(a, b)
    cut = [np.clip(v - np.median(v), -clip * s, clip * s) for v, s in zip((one, two), size, strict=True)]
    common = float(np.cov(cut[0], cut[1])[0, 1])
    return {
        "scatter": [fh.number(float(s)) for s in size],
        "from_ranks": [fh.number(r * size[1] / size[0]), fh.number(r * size[0] / size[1])],
        "from_covariance": [fh.number(common / float(v.var(ddof=1))) for v in cut],
    }


def without_lines(values: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The values less their row medians and then their column medians, and those column medians."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        left = values - np.nanmedian(values, axis=1, keepdims=True)
        columns = np.nanmedian(left, axis=0)
    return left - columns, columns


def by_light(a: np.ndarray, b: np.ndarray, lights: list[np.ndarray]) -> list[float]:
    """Correlation in the quarters of the places by the larger of their two ranks in star model light."""
    keep = np.isfinite(a) & np.isfinite(b)
    rank = np.max([rankdata(light[keep]) for light in lights], axis=0)
    edge = np.quantile(rank, np.linspace(0, 1, 5))
    parts = [(rank >= low) & (rank <= high) for low, high in zip(edge[:-1], edge[1:], strict=True)]
    return [float(np.corrcoef(rankdata(a[keep][p]), rankdata(b[keep][p]))[0, 1]) for p in parts]


def explore(paths: list[Path]) -> dict[str, Any]:
    record: dict[str, Any] = {"distances": list(RINGS)}
    held = parallel.ordered_map(load, paths, min_items=8)
    for k, name in enumerate(SQUARES):
        pair = held[2 * k : 2 * k + 2]
        clear = far_from_straps(SQUARES[name][0])

        def through(patterns: list[np.ndarray], pair: Any = pair, clear: np.ndarray = clear) -> list[np.ndarray]:
            out = [matched(p, d["kernel"]) for p, d in zip(patterns, pair, strict=True)]
            for m in out:
                m[:, ~clear] = np.nan
            return out

        lights = [fftconvolve(np.nan_to_num(d["model"]), np.ones((11, 11)), mode="same") for d in pair]
        row: dict[str, Any] = {}
        for s, split in enumerate(fh.SPLITS):
            slope = [d["slopes"][s].mean(axis=0) for d in pair]
            a, b = through(slope)
            if s == 0:
                row["width_of_known_patterns"] = widths(a, b, pair[0]["kernel"])
            dark = np.logical_and.reduce([d["model"] < np.nanmedian(d["model"]) for d in pair]) & clear[None, :]
            dark &= np.isfinite(slope[0]) & np.isfinite(slope[1])
            pixels, columns = zip(*(without_lines(np.where(dark, v, np.nan)) for v in slope), strict=True)
            place_of = np.arange(SIZE, dtype=float)
            bent = []
            for v in columns:
                ok = np.isfinite(v)
                bent.append(v - np.polyval(np.polyfit(place_of[ok], v[ok], 2), place_of))
            row[split] = {
                "share_of_each_sector": shares(a, b),
                "width": rings(a, b),
                "width_error": ring_errors(a, b),
                "correlation_by_star_light": [fh.number(v) for v in by_light(a, b, lights)],
                "dark_pixels": int(dark.sum()),
                "dark_pixel_correlation": fh.number(correlation(*pixels)),
                "dark_pixel_scatter": [fh.number(float(fh.spread(v[dark]))) for v in pixels],
                "dark_column_correlation": fh.number(correlation(*columns)),
                "dark_column_correlation_less_a_parabola": fh.number(correlation(*bent)),
                "dark_column_scatter": [fh.number(float(fh.spread(v[np.isfinite(v)]))) for v in columns],
            }
        record[name] = row
    return record


def weights(path: Path) -> dict[str, Any]:
    """The rule of after_gap_frame_halves.py weigh for one field: the GLS amplitudes must first equal the retained."""
    fits = load(path)["fits"]
    old = load(HERE / "after-gap-frame-halves" / "halves-read.npz")["fits"]
    retained = old[:, :, :, fh.READS.index("path"), : len(fh.WINDOW)]
    require(np.array_equal(np.isfinite(fits[..., :2]), np.isfinite(retained)), "the rerun misses other fits")
    off = np.abs(fits[..., :2] - retained)
    largest = float(np.nanmax(off[..., 0]))
    variance = float(np.nanmax(off[..., 1] / retained[..., 1]))
    require(largest <= 1e-6 * float(np.nanstd(retained[..., 0])), f"the rerun differs from the halves by {largest}")
    require(variance <= 1e-5, f"the variances of the rerun differ from the halves by a part of {variance}")
    record: dict[str, Any] = {split: fh.weight_split(fits[s]) for s, split in enumerate(fh.SPLITS)}
    found = {record[split]["verdict"] for split in fh.SPLITS}
    return {
        **record,
        "largest_difference_from_halves": fh.number(largest),
        "largest_part_of_a_variance": fh.number(variance),
        "verdict": "; ".join(sorted(found)),
    }


def place(folder: Path, sector: int, name: str) -> None:
    import remote_field_photometry as rfp
    import tess_ffi_strips as strips
    from astropy.wcs import WCS

    keys = strips.list_keys(sector, 1, CCD)
    key = keys[len(keys) // 2]
    header, _ = strips.header_of(f"{strips.BUCKET}/{key}")
    wcs = WCS(header)
    left, bottom = SQUARES[name]
    corners = rfp.tile_corners(left, bottom, SIZE)
    sky = rfp.tile_centers(wcs, corners)
    center = wcs.all_pix2world([[left - 1 + SIZE / 2 - 0.5, bottom - 1 + SIZE / 2 - 0.5]], 0)[0]
    record = {
        "sector": sector,
        "ccd": CCD,
        "square": [left, bottom],
        "frame": key,
        "center": center.tolist(),
        "tiles": [
            {"corner": list(c), "ra": float(s[0]), "dec": float(s[1])} for c, s in zip(corners, sky, strict=True)
        ],
    }
    target = folder / str(sector)
    target.mkdir(parents=True, exist_ok=True)
    (target / "plan.json").write_text(json.dumps(record, indent=1) + "\n")


def fetch(folder: Path, sector: int) -> None:
    import tno2_forced_recovery as tf

    tf.SECTORS = {sector: (CCD, "", "")}
    tf.fetch(folder, [sector])
    tf.cone(folder, [sector])


def planted(shift: int) -> np.ndarray:
    """A fixed response pattern of the detector, one part in a hundred, moved by SHIFT columns."""
    y, x = np.indices((SIZE, SIZE + 40), dtype=float)
    return 1.0 + PLANT * waves(x, y, 1)[:, 20 + shift : 20 + shift + SIZE]


def residual_halves(folder: Path, sector: int, plant: int | None = None) -> tuple[np.ndarray, dict[str, Any]]:
    """As half_residuals of the first study, without a path: residual cubes, bin times, level, grid and model flux."""
    import remote_field_photometry as rfp

    fh.SECTOR = sector
    cube, held, full = fh.cadences(folder)
    data = held["data"]
    if plant is not None:
        cube = cube * planted(plant).astype(np.float32)
    halves, thin = fh.halve(cube, held["groups"])
    del cube
    residual, grid = gfr.residual(full)
    model = np.nanmedian(np.asarray(full.flux, float) - residual, axis=0)
    t = np.asarray(full.time)
    cubes = np.empty(halves.shape)
    level = np.empty((*halves.shape[:2], len(t)))
    for s in range(halves.shape[0]):
        for half in range(2):
            flux = halves[s, half]
            level[s, half] = np.median(flux.reshape(len(t), -1), axis=1)
            source = rfp.built_source(held["catalog"], {**data, "flux": flux}, held["wcs"], sector)
            source.mask = full.mask
            cubes[s, half], _ = gfr.residual(source)
    cubes[:, :, thin] = np.nan
    return cubes, {"t": t, "level": level, "grid": grid, "model": model, "wcs": full.wcs}


def gap_index(t: np.ndarray) -> int:
    """First bin after the longest pause between bins at least 4 days from either end."""
    wait = np.where((t[:-1] > t[0] + 4) & (t[1:] < t[-1] - 4), np.diff(t), 0.0)
    return int(np.argmax(wait)) + 1


def window_bins(t: np.ndarray, cubes: np.ndarray) -> np.ndarray:
    index = gap_index(t) + np.array(fh.BINS)
    require(int(index.max()) < len(t), "the bins leave the sector")
    return index[np.isfinite(cubes[:, :, index]).any(axis=(0, 1, 3, 4))]


def maps(folder: Path, sector: int, target: Path, plant: int | None = None) -> None:
    from tess.primitives import sample_epsf_patch

    require(not target.exists(), f"{target} exists")
    cubes, held = residual_halves(folder, sector, plant)
    index = window_bins(held["t"], cubes)
    level = held["level"][:, :, index]
    found = np.array([[slopes(cubes[s, h][index], level[s, h]) for h in range(2)] for s in range(2)])
    kernel = np.asarray(sample_epsf_patch(held["grid"], 70.0, 70.0, 70, 70), float)
    np.savez_compressed(
        target,
        allow_pickle=False,
        slopes=found.astype(np.float32),
        level=level,
        time=held["t"][index],
        model=held["model"].astype(np.float32),
        kernel=kernel / kernel.sum(),
    )


def track(folder: Path, name: str, target: Path) -> None:
    """Zero-based pixels of the square against hours after the first bin behind the gap of sector 59."""
    import tno2_forced_recovery as tf
    from astropy.io import fits
    from astropy.wcs import WCS

    require(not target.exists(), f"{target} exists")
    import zipfile

    from tess.field_reader import tile_member
    from tess.paired import tile_corner

    archive = folder / str(FIRST) / "tile0.zip"
    with zipfile.ZipFile(archive) as z, fits.open(z.open(tile_member(archive, FIRST, 1, CCD))) as h:
        corner, wcs = np.asarray(tile_corner(h[1].header), float), WCS(h[2].header)
    old = load(HERE / "after-gap-frame-halves" / ("halves-read.npz" if name == "read" else "halves-far1.npz"))
    times, pos = tf.ephemeris(folder / str(FIRST) / "ephem.json")
    xy = wcs.all_world2pix(pos, 0) + corner - np.asarray(SQUARES[name], float)
    np.savez_compressed(target, allow_pickle=False, days=times - old["time"][0], xy=xy)


def parked(folder: Path, sector: int, path: Path, target: Path) -> None:
    require(not target.exists(), f"{target} exists")
    cubes, held = residual_halves(folder, sector)
    t, line = held["t"], load(path)
    gap = gap_index(t)
    xy = np.stack([np.interp(t - t[gap], line["days"], c) for c in line["xy"].T], axis=1)
    index = window_bins(t, cubes)
    cut = np.diff(t)
    require(int(np.argmax(cut)) + 1 == gap, "the longest pause is not the orbit gap")
    fits = fh.measured(cubes, t, xy, held["grid"], reads=("parked",), bins=tuple(int(v) for v in index - gap))
    np.savez_compressed(target, allow_pickle=False, fits=fits, level=held["level"][:, :, index], time=t[index])


def waves(x: np.ndarray, y: np.ndarray, k: int) -> np.ndarray:
    """A fixed pattern of unit variance without a correlation between pixels."""
    raw = np.sin(12.9898 * (x + 1.3 * k) + 78.233 * (y + 2.1 * k) + 0.37 * x * y) * 43758.5453
    return np.asarray((raw - np.floor(raw) - 0.5) * np.sqrt(12))


def synthetic(shift: int, share: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Slope maps of two sectors: a detector pattern moved by SHIFT columns in the second, of variance SHARE, and a
    pattern of the sector's own, both fixed sums of waves, with a little noise per half."""
    y, x = np.indices((SIZE, SIZE + 40), dtype=float)

    noise = partial(waves, x, y)
    fixed = noise(1)
    out = np.empty((2, 2, SIZE, SIZE))
    for sector in range(2):
        moved = fixed[:, 20 + sector * shift : 20 + sector * shift + SIZE]
        own = noise(2 + sector)[:, :SIZE]
        for half in range(2):
            out[sector, half] = (
                np.sqrt(share) * moved + np.sqrt(1 - share) * own + 0.3 * noise(5 + 2 * sector + half)[:, :SIZE]
            )
    r = np.hypot(*(np.indices((11, 11)) - 5.0))
    kernel = np.exp(-(r**2) / 2.0)
    return out[0], out[1], kernel / kernel.sum()


def self_test() -> None:
    for shift, share, expected in (
        (0, 1.0, "returns"),
        (0, 0.3, "part of it returns"),
        (15, 1.0, "does not return"),
        (0, 0.0, "does not return"),
    ):
        one, two, kernel = synthetic(shift, share)
        row = compare(*(np.stack([matched(m, kernel) for m in part]) for part in (one, two)))
        require(row["verdict"] == expected, f"shift {shift}, share {share}: {row}")
        if expected == "part of it returns":
            require(abs(row["shared_fraction"] - share) < 0.1, f"the planted share: {row}")
    level = np.linspace(900.0, 200.0, 12)
    cube = 3.0 + level[:, None, None] * np.arange(12.0).reshape(1, 3, 4) * 1e-3
    np.testing.assert_allclose(slopes(cube, level), np.arange(12.0).reshape(3, 4) * 1e-3, atol=1e-12)
    # The filter returns the amplitude of a source and nothing of a tilted plane.
    y, x = np.indices((31, 31), dtype=float)
    flat = np.zeros((31, 31))
    flat[10:21, 10:21] = 4.0 * kernel
    require(abs(matched(flat, kernel)[15, 15] - 4.0) < 1e-9, "the filter misses a source")
    require(abs(matched(2.0 + 0.5 * x - 0.2 * y, kernel)[15, 15]) < 1e-9, "the filter sees a plane")
    # One pattern of the same size under residuals of 3 and 1 times its variance: shares of 1/4 and 1/2.
    y0, x0 = np.indices((SIZE, SIZE), dtype=float)
    same = waves(x0, y0, 1)
    parts = shares(same + np.sqrt(3) * waves(x0, y0, 2), same + waves(x0, y0, 3))
    require(np.allclose(parts["from_covariance"], [0.25, 0.5], atol=0.05), f"the shares: {parts}")
    # A pattern of single pixels keeps under half of its correlation one pixel away; a smooth one keeps most of it.
    from scipy.ndimage import gaussian_filter

    rows, columns = np.indices((SIZE, SIZE), dtype=float)
    white = waves(columns, rows, 1)
    fine, smooth = (rings(m, m)[1] for m in (matched(white, kernel), matched(gaussian_filter(white, 1.0), kernel)))
    require(fine is not None and smooth is not None and fine < 0.75 < smooth, f"the widths {fine} and {smooth}")
    noisy = dict(half_correlation=[0.9, 0.1], shared_fraction=0.9, sigma=9.0, peak=[0, 0], shared_fraction_error=0.1)
    require(read(noisy) == "no power", "a map without its own pattern decides")
    t = np.r_[np.arange(60) * 0.125, 10 + np.arange(80) * 0.125]
    require(gap_index(t) == 60, "the gap lies elsewhere")
    print("self-test passed")


def main() -> None:
    args = sys.argv[1:]
    if args == ["--self-test"]:
        self_test()
        return
    command, rest = args[0], args[1:]
    if command == "place":
        place(Path(rest[0]), int(rest[1]), rest[2])
    elif command == "fetch":
        fetch(Path(rest[0]), int(rest[1]))
    elif command == "maps":
        maps(Path(rest[0]), int(rest[1]), Path(rest[2]), int(rest[3]) if rest[3:] else None)
    elif command == "track":
        track(Path(rest[0]), rest[1], Path(rest[2]))
    elif command == "parked":
        parked(Path(rest[0]), int(rest[1]), Path(rest[2]), Path(rest[3]))
    elif command in ("verdict", "explore", "weights", "margins"):
        tracks = [Path(p) for p in rest[5:7]] if rest[4:5] == ["--tracks"] else []
        maps_of = [Path(p) for p in rest[:4]]
        if command == "weights":
            found = weights(maps_of[0])
        elif command == "margins":
            found = margins([Path(p) for p in rest[:8]])
        else:
            found = verdict(maps_of, tracks) if command == "verdict" else explore(maps_of)
        text = json.dumps(found, indent=1, sort_keys=True) + "\n"
        if "--out" in rest:
            Path(rest[rest.index("--out") + 1]).write_text(text)
        elif "--check" in rest:
            require(Path(rest[rest.index("--check") + 1]).read_text() == text, "the record differs")
            print("reproduced")
        else:
            print(text, end="")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
