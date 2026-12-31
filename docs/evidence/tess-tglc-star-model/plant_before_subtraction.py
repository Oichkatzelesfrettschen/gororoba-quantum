"""How much of a planted source does the star model take, and does that change the choice between the bin error rules?

The predictions are those of PREDICTIONS-plant-before-subtraction.md. A source of constant flux moves along each of the
84 offset tracks of the far field of sector 59. It enters the bin frames before the star model is fitted; the star
model, its mask and the ePSF grid are then made again from the planted frames. The published plant enters after the
subtraction. Four tracks 16 rows or more apart share a cube, so no 11 pixel patch holds two sources. No random draw
enters.

  plant FOLDER NPZ             per-bin amplitude and variance of the offset tracks: bare, planted before the star
                               model at each flux, and planted after it
  verdict NPZ [--out JSON | --check JSON]
                               refused if the control does not replay the retained tables
  control NPZ [--out JSON | --check JSON]
                               the departure from the retained tables alone, also for a file that fails
  leverage FOLDER NPZ          exploratory, after the verdict: how far the star model follows each pixel of one frame,
                               and the part of a source that its linear fit leaves at each place of a track
  tail NPZ LEVERAGE.npz [--out JSON | --check JSON]
                               exploratory: the source left in a bin against both
  --self-test
"""

from __future__ import annotations

import copy
import json
import sys
from functools import partial
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import rankdata

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "gororoba_quantum"))

import after_gap_frame_halves as fh  # noqa: E402
import bin_error_scaling as bs  # noqa: E402
import gls_forced_recovery as gfr  # noqa: E402
import strap_or_scatter as so  # noqa: E402

import parallel  # noqa: E402

SECTOR = 59
FLUXES = (0.91, 9.1)
RULES = ("none", "drop", "scaled")
SIDE, GROUPS = 42, 21
RETAINED = HERE / "strap-or-scatter" / "remedies-far1.npz"
# PB-0: the largest departure from the retained tables, in formal errors and as a part of the variance.
REPLAY = 0.01
LEVERAGE_EDGES = (0.0, 0.02, 0.1, 0.3, 1.0)
LEFT_EDGES = (0.0, 0.6, 0.8, 0.95, 1.5)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def group(number: int) -> list[int]:
    """Offset tracks (0 to 83) that share the cube of this number."""
    return [side * SIDE + number + step for side in (0, 1) for step in (0, GROUPS)]


def amplitudes(path: np.ndarray, a: np.ndarray, t: np.ndarray, grid: np.ndarray) -> np.ndarray:
    return np.stack(gfr.gls_track_amplitudes(a, t, path, grid, t_max_days=gfr.T_MAX), axis=-1)


def after(path: np.ndarray, a: np.ndarray, t: np.ndarray, grid: np.ndarray) -> np.ndarray:
    return amplitudes(path, so.with_source(a, path, grid, FLUXES[0]), t, grid)


def plant(folder: Path, target: Path) -> None:
    import tno2_forced_recovery as tf

    require(not target.exists(), f"{target} exists")
    src = tf.source(folder, SECTOR)
    require(src is not None, "the square leaves the science pixels")
    times, pos = tf.ephemeris(folder / str(SECTOR) / "ephem.json")
    t = np.asarray(src.time)
    xy = np.asarray(src.wcs.all_world2pix(np.stack([np.interp(t, times, c) for c in pos.T], 1), 0))
    paths = [xy + o * so.normal(xy) for o in so.OFFSETS]
    a, grid = gfr.residual(src)
    bare = np.stack(parallel.ordered_map(partial(amplitudes, a=a, t=t, grid=grid), paths, min_items=1))
    later = np.stack(parallel.ordered_map(partial(after, a=a, t=t, grid=grid), paths, min_items=1))
    before = np.full((len(FLUXES), *bare.shape), np.nan)
    for f, flux in enumerate(FLUXES):
        for number in range(GROUPS):
            tracks = group(number)
            frames = np.asarray(src.flux, float)
            for k in tracks:
                frames = so.with_source(frames, paths[k], grid, flux)
            made = copy.copy(src)
            made.flux = frames.astype(np.asarray(src.flux).dtype)
            cube, its_grid = gfr.residual(made)
            fits = parallel.ordered_map(
                partial(amplitudes, a=cube, t=t, grid=its_grid), [paths[k] for k in tracks], min_items=1
            )
            before[f, tracks] = np.stack(fits)
            print(flux, number, flush=True)
    np.savez_compressed(target, allow_pickle=False, bare=bare, before=before, after=later, time=t)


def factors(bare: np.ndarray, time: np.ndarray, rule: str) -> tuple[np.ndarray, np.ndarray]:
    """Per track and bin the factor on the variance, and the bins kept. A side takes the ratios of the other side."""
    keep = bs.after_gaps(time) if rule == "drop" else np.ones(len(time), bool)
    out = np.ones(bare.shape[:2])
    if rule == "scaled":
        sides = (slice(0, SIDE), slice(SIDE, 2 * SIDE))
        for own, other in (sides, sides[::-1]):
            out[own] = np.nan_to_num(so.error_ratios(bare[other]), nan=1.0) ** 2
    return out, keep


def scored(table: np.ndarray, bare: np.ndarray, time: np.ndarray, rule: str) -> tuple[np.ndarray, np.ndarray]:
    factor, keep = factors(bare, time, rule)
    snr, flux = so.score(table[..., 0], table[..., 1] * factor, keep)
    return np.asarray(snr), np.asarray(flux)


def contrast(planted: np.ndarray, bare: np.ndarray, tracks: np.ndarray) -> float:
    """The S/N that the source adds, over the offset scatter of the S/N without it."""
    return float(np.median(planted[tracks] - bare[tracks]) / so.spread(bare[tracks]))


def rows(planted: np.ndarray, bare: np.ndarray, time: np.ndarray, flux: float) -> dict[str, Any]:
    every = np.ones(len(bare), bool)
    held = {rule: (scored(planted, bare, time, rule), scored(bare, bare, time, rule)) for rule in RULES}
    out: dict[str, Any] = {}
    for rule, ((snr, got), (snr0, got0)) in held.items():
        part = (got - got0) / flux
        out[rule] = {
            "recovered_fraction": fh.number(float(np.median(part))),
            "recovered_fraction_error": fh.number(fh.jackknife(lambda k, p=part: float(np.median(p[k])), len(part))),
            "recovered_fraction_10_90": [fh.number(v) for v in np.quantile(part, [0.1, 0.9])],
            "flux": fh.number(float(np.median(got))),
            "flux_scatter": fh.number(float(so.spread(got))),
            "offset_scatter": fh.number(float(so.spread(snr0))),
            "snr_over_scatter": fh.number(contrast(snr, snr0, every)),
        }
    for first, second in (("scaled", "none"), ("scaled", "drop"), ("drop", "none")):

        def ratio(k: np.ndarray, a: str = first, b: str = second) -> float:
            return float(np.log(contrast(held[a][0][0], held[a][1][0], k) / contrast(held[b][0][0], held[b][1][0], k)))

        value, error = ratio(every), fh.jackknife(ratio, len(bare))
        out[f"{first}/{second}"] = {
            "log_ratio": fh.number(value),
            "error": fh.number(error),
            "reading": "wins" if value > 2 * error else "loses" if value < -2 * error else "tie",
        }
    return out


def control(bare: np.ndarray, later: np.ndarray) -> dict[str, Any]:
    """The largest departure from the retained tables: amplitudes in formal errors, variances as a part."""
    with np.load(RETAINED, allow_pickle=False) as data:
        old = data["tables"][1:85, 0]
    pairs = ((bare, old[:, 0]), (later, old[:, 1]))
    return {
        "departure_in_errors": fh.number(
            max(float(np.nanmax(np.abs(new - was)[..., 0] / np.sqrt(was[..., 1]))) for new, was in pairs)
        ),
        "departure_of_the_variances": fh.number(
            max(float(np.nanmax(np.abs(new - was)[..., 1] / was[..., 1])) for new, was in pairs)
        ),
        "same_bins": all(np.array_equal(np.isfinite(new), np.isfinite(was)) for new, was in pairs),
    }


def verdict(path: Path) -> dict[str, Any]:
    with np.load(path, allow_pickle=False) as data:
        bare, before, later, time = (data[k] for k in ("bare", "before", "after", "time"))
    replay = control(bare, later)
    require(
        replay["same_bins"] and max(replay["departure_in_errors"], replay["departure_of_the_variances"]) <= REPLAY,
        f"no verdict: the tables depart from the retained ones: {replay}",
    )
    held = np.isfinite(bare[..., 0]).any(axis=0)
    bare, before, later, time = bare[:, held], before[:, :, held], later[:, held], time[held]
    require(
        all(np.array_equal(np.isfinite(before[f]), np.isfinite(bare)) for f in range(len(FLUXES))),
        "a plant changes which bins have a fit",
    )
    record = {f"before_{flux}": rows(before[f], bare, time, flux) for f, flux in enumerate(FLUXES)}
    record["after_0.91"] = rows(later, bare, time, FLUXES[0])
    faint = record["before_0.91"]
    order = sorted(RULES, key=lambda r: -float(faint[r]["snr_over_scatter"]))
    best = all(faint[f"scaled/{other}"]["reading"] == "wins" for other in ("none", "drop"))
    return {
        "control": replay,
        "plants": record,
        "order": order,
        "verdict": "scaled is best" if best else f"undecided, {order[0]} leads",
    }


def predicted_track(
    offset: float, xy: np.ndarray, grid: np.ndarray, basis: np.ndarray, weight: np.ndarray, size: int
) -> np.ndarray:
    """The part of a source that the weighted linear fit leaves at each place of a track, at equal pixel weights."""
    from tess.primitives import sample_epsf_patch

    out = np.full(len(xy), np.nan)
    for b, (x, y) in enumerate(xy + offset * so.normal(xy)):
        i, j = round(float(x)), round(float(y))
        if not (5 <= i < size - 5 and 5 <= j < size - 5):
            continue
        rows, columns = np.mgrid[j - 5 : j + 6, i - 5 : i + 6]
        at = (rows * size + columns).ravel()
        if not (weight[at] > 0).all():
            continue
        kernel = np.asarray(sample_epsf_patch(grid, float(x), float(y), i, j), float).ravel()
        taken = basis[at] @ (basis[at].T @ (weight[at] * kernel)) / weight[at]
        flat = kernel - kernel.mean()
        out[b] = flat @ (kernel - taken) / (flat @ kernel)
    return out


def leverage(folder: Path, target: Path) -> None:
    """Diagonal of the hat matrix of the weighted star model fit of the middle frame, the path and the ePSF grid.

    fit_psf divides each pixel by its flux to the power 1.4, so a faint pixel in the wing of a bright star has a large
    weight beside a large model coefficient, and the model bends to a source there."""
    import tno2_forced_recovery as tf

    from tess.effective_psf import get_psf

    require(not target.exists(), f"{target} exists")
    src = tf.source(folder, SECTOR)
    require(src is not None, "the square leaves the science pixels")
    matrix, _, over, *_ = get_psf(src, factor=2, psf_size=11, edge_compression=1e-4)
    _, grid = gfr.residual(src)
    flux = np.asarray(src.flux, float)
    middle = len(flux) // 2
    pixels = flux[middle].ravel()
    used = ~np.asarray(src.pixel_mask)[middle].ravel()
    used &= pixels >= 0.8 * np.median(pixels[used])
    weight = 1 / np.abs(pixels[used]) ** 1.4
    stack = np.vstack([matrix[: len(pixels)][used] * weight[:, None], matrix[len(pixels) :]])
    u, s, _ = np.linalg.svd(stack, full_matrices=False)
    basis = np.zeros((len(pixels), int((s > s[0] * 1e-12).sum())))
    basis[used] = u[: int(used.sum()), : basis.shape[1]]
    held = np.where(used, (basis**2).sum(axis=1), np.nan)
    full = np.zeros(len(pixels))
    full[used] = weight
    times, pos = tf.ephemeris(folder / str(SECTOR) / "ephem.json")
    t = np.asarray(src.time)
    xy = np.asarray(src.wcs.all_world2pix(np.stack([np.interp(t, times, c) for c in pos.T], 1), 0))
    order = np.argsort(np.asarray(src.gaia["tess_mag"]), kind="stable")[:20]
    work = partial(predicted_track, xy=xy, grid=grid, basis=basis, weight=full, size=flux.shape[1])
    predicted = np.stack(parallel.ordered_map(work, list(so.OFFSETS), min_items=1))
    np.savez_compressed(
        target,
        allow_pickle=False,
        leverage=held.reshape(flux.shape[1:]).astype(np.float32),
        frame=middle,
        xy=xy,
        predicted=predicted.astype(np.float32),
        stars=np.stack([np.asarray(src.gaia[k], float)[order] for k in ("sector_59_x", "sector_59_y", "tess_mag")], 1),
    )


def tail(path: Path, lever: Path) -> dict[str, Any]:
    with np.load(path, allow_pickle=False) as data:
        bare, before, later, time = (data[k] for k in ("bare", "before", "after", "time"))
    with np.load(lever, allow_pickle=False) as data:
        held, xy, stars, linear = (data[k] for k in ("leverage", "xy", "stars", "predicted"))
    require(len(xy) == len(time), "the path has other bins")
    left = (before[0] - bare)[..., 0] / (later - bare)[..., 0]
    paths = np.stack([xy + o * so.normal(xy) for o in so.OFFSETS])
    near = np.full(left.shape, np.nan)
    for k, b in zip(*np.nonzero(np.isfinite(left)), strict=True):
        i, j = (round(float(v)) for v in paths[k, b])
        near[k, b] = np.nanmean(held[j - 1 : j + 2, i - 1 : i + 2])
    x, y = near[np.isfinite(near)], left[np.isfinite(near)]
    box = np.abs(paths - stars[0, :2]).max(axis=-1) <= 5.5
    table = []
    for low, high in zip(LEVERAGE_EDGES[:-1], LEVERAGE_EDGES[1:], strict=True):
        part = (x >= low) & (x < high)
        table.append({"from": low, "to": high, "fits": int(part.sum()), "left": fh.number(float(np.median(y[part])))})
    ok = np.isfinite(left)
    both = ok & np.isfinite(linear)
    steps = []
    for low, high in zip(LEFT_EDGES[:-1], LEFT_EDGES[1:], strict=True):
        part = both & (linear >= low) & (linear < high)
        steps.append(
            {
                "from": low,
                "to": high,
                "fits": int(part.sum()),
                "predicted": fh.number(float(np.median(linear[part]))),
                "left": fh.number(float(np.median(left[part]))),
            }
        )
    along = (xy[-1] - xy[0]) / np.linalg.norm(xy[-1] - xy[0])
    beside = [int(np.argmin(np.abs((xy - s[:2]) @ along))) for s in stars]
    offsets = [float((s[:2] - xy[b]) @ so.normal(xy)) for s, b in zip(stars, beside, strict=True)]
    lowest_by_rule = {}
    for rule in RULES:
        part = (scored(before[0], bare, time, rule)[1] - scored(bare, bare, time, rule)[1]) / FLUXES[0]
        lowest_by_rule[rule] = {
            "lowest": fh.number(float(part.min())),
            "offsets_under_0.9": [fh.number(float(v)) for v in so.OFFSETS[part < 0.9]],
        }
    whole = [scored(before[0], bare, time, "none")[1], scored(bare, bare, time, "none")[1]]
    fraction = (whole[0] - whole[1]) / FLUXES[0]
    lowest = [int(k) for k in np.argsort(fraction, kind="stable")[:9]]
    return {
        "source_left_by_leverage": table,
        "rank_correlation": fh.number(float(np.corrcoef(rankdata(x), rankdata(y))[0, 1])),
        "source_left_by_the_linear_prediction": steps,
        "rank_correlation_with_the_prediction": fh.number(
            float(np.corrcoef(rankdata(linear[both]), rankdata(left[both]))[0, 1])
        ),
        "tracks_under_0.9": lowest_by_rule,
        "stars": [
            {"tess_mag": fh.number(float(s[2])), "offset": fh.number(o)}
            for s, o in zip(stars[:8], offsets[:8], strict=True)
        ],
        "lowest_tracks": [
            {
                "offset": fh.number(float(so.OFFSETS[k])),
                "recovered_fraction": fh.number(float(fraction[k])),
                "bins_in_the_box_of_that_star": int((box[k] & ok[k]).sum()),
                "left_in_the_box": fh.number(float(np.median(left[k, box[k] & ok[k]])))
                if (box & ok)[k].any()
                else None,
                "left_outside": fh.number(float(np.median(left[k, ~box[k] & ok[k]]))),
            }
            for k in lowest
        ],
    }


def self_test() -> None:
    seen = sorted(k for number in range(GROUPS) for k in group(number))
    require(seen == list(range(2 * SIDE)), "the groups do not hold each track once")
    gaps = [abs(so.OFFSETS[i] - so.OFFSETS[j]) for n in range(GROUPS) for i in group(n) for j in group(n) if i < j]
    require(min(gaps) >= 16, f"two sources {min(gaps)} rows apart")
    time = np.r_[np.arange(20) * 0.125, 6 + np.arange(20) * 0.125]
    k, b = np.indices((2 * SIDE, 40), dtype=float)
    wave = np.sin(12.9898 * k + 78.233 * b + 0.37 * k * b)
    size = np.where((b >= 20) & (b < 26), 10.0, 1.0)
    bare = np.stack([wave * size, np.ones_like(wave)], axis=-1)
    planted = bare.copy()
    planted[..., 0] += 0.9 * 2.0
    found = rows(planted, bare, time, 2.0)
    for rule in RULES:
        require(abs(found[rule]["recovered_fraction"] - 0.9) < 1e-6, f"{rule} misses the planted loss")
    require(found["scaled/none"]["log_ratio"] > 0, f"scaling does not help beside loud bins: {found}")
    np.testing.assert_allclose(
        factors(bare, time, "scaled")[0][:, 30:], factors(bare, time, "scaled")[0][:, 30:].clip(1)
    )
    print("self-test passed")


def main() -> None:
    args = sys.argv[1:]
    if args == ["--self-test"]:
        self_test()
    elif args[:1] == ["plant"] and len(args) == 3:
        plant(Path(args[1]), Path(args[2]))
    elif args[:1] == ["leverage"] and len(args) == 3:
        leverage(Path(args[1]), Path(args[2]))
    elif args and len(args) - {"verdict": 2, "control": 2, "tail": 3}.get(args[0], 9) in (0, 2):
        if args[0] == "tail":
            found = tail(Path(args[1]), Path(args[2]))
        elif args[0] == "verdict":
            found = verdict(Path(args[1]))
        else:
            with np.load(args[1], allow_pickle=False) as data:
                found = control(data["bare"], data["after"])
        option, name = args[-2:] if len(args) > 3 else ("", "")
        text = json.dumps(found, indent=1, sort_keys=True) + "\n"
        if option == "--out":
            Path(name).write_text(text)
        elif option == "--check":
            require(Path(name).read_text() == text, "the record differs")
            print("reproduced")
        else:
            print(text, end="")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
