"""Path-stack diagnostic of the ED138 forced photometry: where the stacked residual peaks, and how much patch support
the masks leave along the path.

Usage, from a retained sector directory holding the paired inputs (tess-paired-inputs.tsv):
    ed138_stack_diagnostic.py SECTOR OUT

For SECTOR it rebuilds the binned field, the Gaia star model and the residual as paired_fields.py does (the
108-pixel square with row offset 4 in sector 93), cleans each pixel with the median of the bins 1.5 to 3 days
away on both sides, stacks a 21-pixel box about the forward path and about the time-reversed path, and reports
the forward peak, its offset from the predicted position, its ratio to the robust scatter of the stack outside
a radius of 4 pixels, the reversed-path peak, and the share of path bins whose 11-pixel patch the pixel mask
leaves whole. OUT receives stack-SECTOR.npz and summary-SECTOR.tsv.
"""

import sys
import warnings
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from paired_fields import read_source  # noqa: E402

from tess.effective_psf import get_psf  # noqa: E402
from tess.star_subtract import fit_cube, subtract_star_model  # noqa: E402

HALF = 10


def cleaned(t, residual, mask):
    a = residual.astype(float)
    a[mask] = np.nan
    out = np.full_like(a, np.nan)
    for j, time in enumerate(t):
        dt = t - time
        near = (abs(dt) >= 1.5) & (abs(dt) <= 3)
        if not ((near & (dt < 0)).any() and (near & (dt > 0)).any()):
            continue
        with warnings.catch_warnings():
            # A pixel masked in every neighboring bin has no background; it stays NaN.
            warnings.filterwarnings("ignore", message="All-NaN slice encountered")
            out[j] = a[j] - np.nanmedian(a[near], axis=0)
    return out


def path_stack(clean, xy):
    boxes = []
    for frame, (u, v) in zip(clean, xy, strict=True):
        i, j = round(u), round(v)
        if HALF <= i < clean.shape[2] - HALF and HALF <= j < clean.shape[1] - HALF:
            boxes.append(frame[j - HALF : j + HALF + 1, i - HALF : i + HALF + 1])
    if not boxes:
        raise ValueError("path leaves the square in every bin")
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="Mean of empty slice")
        return np.nanmean(np.array(boxes), axis=0), len(boxes)


def peak(image):
    yy, xx = np.indices(image.shape) - HALF
    outer = image[(xx**2 + yy**2) > 16]
    outer = outer[np.isfinite(outer)]
    scatter = 1.4826 * np.median(abs(outer - np.median(outer))) if outer.size else np.nan
    if not (scatter > 0) or not np.isfinite(image).any():
        raise ValueError("stack has no finite scatter outside radius 4")
    k = np.unravel_index(np.nanargmax(image), image.shape)
    return int(k[1]) - HALF, int(k[0]) - HALF, float(image[k] / scatter), float(image[HALF, HALF] / scatter)


def whole_patches(mask, xy):
    whole = []
    for frame, (u, v) in zip(mask, xy, strict=True):
        i, j = round(u), round(v)
        if 5 <= i < mask.shape[2] - 5 and 5 <= j < mask.shape[1] - 5:
            whole.append(not frame[j - 5 : j + 6, i - 5 : i + 6].any())
    return float(np.mean(whole)) if whole else float("nan"), len(whole)


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: ed138_stack_diagnostic.py SECTOR OUT")
    sector, out = int(sys.argv[1]), Path(sys.argv[2])
    size = 108 if sector == 93 else 140
    source = read_source(sector, size)
    if source is None:
        raise SystemExit(f"sector {sector} square leaves the science pixels")
    src, times, pos = source
    matrix, _, over, *_ = get_psf(src, factor=2, psf_size=11, edge_compression=1e-4)
    params = fit_cube(matrix, src, over, power=1.4, reject_flagged=True)
    res, failed = subtract_star_model(src.flux, matrix, params, src.size)
    if failed.any() or not np.isfinite(res).all():
        raise ValueError("star model failed")
    t = src.time
    forward = src.wcs.all_world2pix(np.stack([np.interp(t, times, c) for c in pos.T], 1), 0)
    reverse = src.wcs.all_world2pix(np.stack([np.interp(t[0] + t[-1] - t, times, c) for c in pos.T], 1), 0)
    clean = cleaned(t, res, src.pixel_mask)
    fwd, n_fwd = path_stack(clean, forward)
    rev, n_rev = path_stack(clean, reverse)
    fx, fy, fpeak, fcenter = peak(fwd)
    rx, ry, rpeak, rcenter = peak(rev)
    share, n_patch = whole_patches(src.pixel_mask, forward)
    out.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out / f"stack-{sector}.npz", forward=fwd, reverse=rev, path=forward)
    header = "sector\tbins\tpeak_dx\tpeak_dy\tpeak_over_scatter\tcenter_over_scatter"
    header += "\treverse_peak_dx\treverse_peak_dy\treverse_peak_over_scatter\treverse_center_over_scatter"
    header += "\twhole_patch_share\tpatch_bins"
    row = [sector, n_fwd, fx, fy, round(fpeak, 3), round(fcenter, 3), rx, ry, round(rpeak, 3), round(rcenter, 3)]
    row += [round(share, 4), n_patch]
    text = header + "\n" + "\t".join(str(v) for v in row) + "\n"
    (out / f"summary-{sector}.tsv").write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()
