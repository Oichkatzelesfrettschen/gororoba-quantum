"""Annulus residual of the GLS patches along the offset tracks of 2010 WD81, against PREDICTIONS-annulus-residual.md.

Each bin's patch is the array gls_track_amplitudes fits: star-subtracted flux less the per-pixel temporal median.
The GLS amplitude is linear in the patch, A = sum_i L_i p_i, and the fitted intercept gives sum_i L_i = 0. A level
common to all pixels therefore leaves A unchanged, and a pedestal b on the annulus (pixels farther than CORE_PX
from the track position) over an unchanged core shifts A by -h b, where h is the estimator's response to a unit
core indicator. The measurement reports, per track, the medians over bins of the annulus and core medians and of h,
and the inverse-variance S/N before and after each bin's annulus median leaves its annulus pixels (A + h b). No
random draw enters.

Subcommands:
  measure OUT SECTOR DEST  2010 WD81 in OUT/SECTOR (the tno2_forced_recovery.py layout); requires the recomputed
                           amplitudes to match OUT/SECTOR/gls-gap.npz and writes DEST/annulus-SECTOR.tsv
  --self-test              the two identities on a synthetic patch
"""

from __future__ import annotations

import sys
from functools import partial
from pathlib import Path

import numpy as np
from scipy.ndimage import map_coordinates

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "gororoba_quantum"))

import gls_forced_recovery as gfr  # noqa: E402

import parallel  # noqa: E402
from tess.dyadic_calibration import ivw_matched_amplitude  # noqa: E402
from tess.gls_photometry import gls_matched_patch, gls_patch_amplitude  # noqa: E402

# The exclusion radius of gls_track_amplitudes; pixels within it of the track position form the core.
CORE_PX = 3.0
# Largest relative difference admitted between a recomputed amplitude and the retained one.
REPLAY_RTOL = 1e-6
COLUMNS = (
    "track",
    "offset",
    "bins",
    "annulus_median",
    "core_median",
    "response_h",
    "amplitude",
    "snr",
    "amplitude_level_removed",
    "snr_level_removed",
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def bin_statistics(kernel, patch, pixel_var, core):
    """Amplitude, variance, annulus median, core median and core response of one bin; None without a fit."""
    fit = gls_patch_amplitude(kernel, patch, pixel_var)
    if fit is None:
        return None
    valid = np.isfinite(patch)
    require((valid & core).any() and (valid & ~core).any(), "a fitted patch lacks a core or an annulus pixel")
    response = gls_patch_amplitude(kernel, np.where(valid, core.astype(float), np.nan), pixel_var)
    require(response is not None, "the core indicator has no fit on a fitted patch")
    return (
        fit.amplitude,
        fit.variance,
        float(np.median(patch[valid & ~core])),
        float(np.median(patch[valid & core])),
        response.amplitude,
    )


def track(path, a, t, grid):
    """Per-bin statistics of one track, NaN marking a bin without support, as gls_track_amplitudes walks it."""
    out = np.full((len(t), 5), np.nan)
    yy, xx = np.indices((11, 11))
    for index, (u, v) in enumerate(path):
        i, j = round(float(u)), round(float(v))
        if not (5 <= i < a.shape[2] - 5 and 5 <= j < a.shape[1] - 5):
            continue
        cleaned = gls_matched_patch(a, t, index, path, i, j, t_max_days=gfr.T_MAX)
        if cleaned is None:
            continue
        patch, pixel_var = cleaned
        kernel = map_coordinates(grid, [11 + 2 * (yy + j - 5 - v), 11 + 2 * (xx + i - 5 - u)], order=1)
        response = float(kernel.sum())
        if not response > 0:
            continue
        core = (xx + i - 5 - u) ** 2 + (yy + j - 5 - v) ** 2 <= CORE_PX**2
        stats = bin_statistics(kernel / response, patch, pixel_var, core)
        if stats is not None:
            out[index] = stats
    return out


def summary(bins):
    """The row of one track: medians of annulus, core and response, and the IVW fit before and after removal."""
    ok = np.isfinite(bins[:, 0])
    require(ok.sum() >= 2, "a track has fewer than two fitted bins")
    amplitude, variance, annulus, core, response = bins[ok].T
    before = ivw_matched_amplitude(amplitude, variance)
    after = ivw_matched_amplitude(amplitude + response * annulus, variance)
    return [
        int(ok.sum()),
        float(np.median(annulus)),
        float(np.median(core)),
        float(np.median(response)),
        before.amplitude,
        before.snr,
        after.amplitude,
        after.snr,
    ]


def measure(out, n, dest):
    import tno2_forced_recovery as tf

    target = dest / f"annulus-{n}.tsv"
    require(not target.exists(), f"{target} exists")
    folder = out / str(n)
    src = tf.source(out, n)
    require(src is not None, f"sector {n}: square leaves the science pixels")
    times, pos = tf.ephemeris(folder / "ephem.json")
    t = src.time
    a, grid = gfr.residual(src)
    xy = src.wcs.all_world2pix(np.stack([np.interp(t, times, c) for c in pos.T], 1), 0)
    along = xy[-1] - xy[0]
    normal = np.array([-along[1], along[0]]) / np.linalg.norm(along)
    curves = [xy + o * normal for o in gfr.OFFSETS]
    tracks = parallel.ordered_map(partial(track, a=a, t=t, grid=grid), curves)
    with np.load(folder / "gls-gap.npz") as retained:
        for column, name in ((0, "amplitudes"), (1, "variances")):
            new = np.stack([b[:, column] for b in tracks])
            old = retained[name][: len(curves)]
            require(new.shape == old.shape, f"{name}: shape differs from the retained table")
            require(np.array_equal(np.isfinite(new), np.isfinite(old)), f"{name}: fitted bins differ")
            ok = np.isfinite(old)
            worst = float(np.max(np.abs(new[ok] - old[ok]) / np.maximum(np.abs(old[ok]), np.abs(old[ok]).mean())))
            require(worst <= REPLAY_RTOL, f"{name}: replay differs by {worst:.3g}")
            print(f"sector {n} replay {name}: largest relative difference {worst:.3g}")
    lines = ["\t".join(COLUMNS)]
    for index, (offset, bins) in enumerate(zip(gfr.OFFSETS, tracks, strict=True)):
        tag = "forward" if index == 0 else "offset"
        lines.append("\t".join(str(v) for v in [tag, offset, *summary(bins)]))
    target.write_text("\n".join(lines) + "\n")
    rows = np.array([[float(v) for v in line.split("\t")[2:]] for line in lines[2:]])
    print("\t".join(["sector", "statistic", *COLUMNS[2:]]))
    print("\t".join([str(n), "offset_median", *(f"{v:.5g}" for v in np.median(rows, axis=0))]))
    print("\t".join([str(n), "forward", *lines[1].split("\t")[2:]]))


def self_test():
    yy, xx = np.indices((11, 11)) - 5
    kernel = np.exp(-(xx**2 + yy**2) / 2.0)
    kernel /= kernel.sum()
    core = xx**2 + yy**2 <= CORE_PX**2
    var = 1.0 + 0.1 * (xx + 5)
    patch = 0.7 * kernel + 0.01 * yy
    base = bin_statistics(kernel, patch, var, core)
    level = bin_statistics(kernel, patch + 0.3, var, core)
    pedestal = bin_statistics(kernel, patch + 0.3 * ~core, var, core)
    require(abs(level[0] - base[0]) < 1e-12, "a uniform level moved the amplitude")
    require(base[4] > 1.0, "the core response of a compact kernel does not exceed one")
    require(abs(pedestal[0] - (base[0] - 0.3 * base[4])) < 1e-12, "a pedestal does not shift the amplitude by -h b")
    require(abs(pedestal[0] - base[0]) > 0.1, "control: the pedestal does not move the amplitude")
    require(abs((level[2] - base[2]) - 0.3) < 1e-12, "the annulus median misses a uniform level")
    print("self-test passed")


def main():
    command, *args = sys.argv[1:] or [""]
    if command == "--self-test" and not args:
        self_test()
    elif command == "measure" and len(args) == 3:
        measure(Path(args[0]).resolve(), int(args[1]), Path(args[2]).resolve())
    else:
        raise SystemExit("usage: annulus_residual.py measure OUT SECTOR DEST | --self-test")


if __name__ == "__main__":
    main()
