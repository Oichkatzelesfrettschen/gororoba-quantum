"""Stage runners of the remote-template field photometry (remote-field-photometry.md).

Usage: remote_field_photometry.py shakedown SECTOR
Run in a retained raw sector directory of tess-paired-inputs.tsv. shakedown fits the frozen star model per
three-hour bin on the spent target crop, times the fit and its peak resident memory, and calibrates the crop
gate: the bin grids against themselves must pass with both medians 1, and against the same grids moved by one
pixel must fail. It prints one TSV block and reads no pixel of a selected field or crop.
"""

import resource
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "gororoba_quantum"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from paired_fields import read_source

from tess.effective_psf import get_psf
from tess.remote_template import EPSF_FACTOR, EPSF_OVER_SIZE, EPSF_SIZE, StabilityResult, epsf_patches, stability
from tess.star_subtract import fit_cube

FULL_APERTURE = np.ones((EPSF_SIZE, EPSF_SIZE), bool)


def fit_grids(src):
    """Per-bin oversampled ePSF grids of the frozen star model; a failed or flagged bin keeps NaN nodes."""
    matrix, _, over, *_ = get_psf(src, factor=EPSF_FACTOR, psf_size=EPSF_SIZE, edge_compression=1e-4)
    if over != EPSF_OVER_SIZE:
        raise ValueError("unexpected ePSF oversampling")
    params = fit_cube(matrix, src, over, power=1.4, reject_flagged=True)
    return params[:, : over * over].reshape(-1, over, over)


def track_at(bin_times, times, xy):
    """Detector (column, row) of the track at each bin time, linear between ephemeris samples."""
    if not (np.diff(times) > 0).all() or bin_times.min() < times[0] or bin_times.max() > times[-1]:
        raise ValueError("bins outside the ephemeris")
    return np.c_[np.interp(bin_times, times, xy[:, 0]), np.interp(bin_times, times, xy[:, 1])]


def bin_phases(track):
    """Fractional pixel part of each bin's track position, in [-0.5, 0.5]."""
    return track - np.round(track)


def crop_gate(grids_a, grids_b, phases) -> StabilityResult:
    """Signed kernels of two crops per bin at the bin phases, compared on the full 11 by 11 aperture."""
    kernels_a, _ = epsf_patches(grids_a, phases, floor=False)
    kernels_b, _ = epsf_patches(grids_b, phases, floor=False)
    return stability(kernels_a, kernels_b, FULL_APERTURE)


def shakedown(n):
    source = read_source(n, 140)
    if source is None:
        raise ValueError("sector excluded")
    src, times, pos = source
    start = time.perf_counter()
    grids = fit_grids(src)
    seconds = time.perf_counter() - start
    peak_mb = (
        max(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
        / 1024
    )
    window = (times >= src.time.min() - 0.05) & (times <= src.time.max() + 0.05)
    xy = src.wcs.all_world2pix(pos[window], 0)
    phases = bin_phases(track_at(np.asarray(src.time, float), times[window], xy))
    usable = np.isfinite(grids).all((1, 2))
    same = crop_gate(grids[usable], grids[usable], phases[usable])
    moved = crop_gate(grids[usable], np.roll(grids[usable], EPSF_FACTOR, axis=2), phases[usable])
    print("sector", "bins", "usable", "fit_seconds", "peak_mb", "gate", "passed", "median_ab", "median_ba", sep="\t")
    for name, result in (("same", same), ("moved_one_pixel", moved)):
        print(
            n,
            len(grids),
            int(usable.sum()),
            f"{seconds:.1f}",
            f"{peak_mb:.0f}",
            name,
            result.passed,
            *(f"{m:.6f}" for m in result.medians),
            sep="\t",
        )
    if not same.passed or moved.passed:
        raise SystemExit("crop gate calibration failed")


def main():
    if len(sys.argv) != 3 or sys.argv[1] != "shakedown":
        raise SystemExit("usage: remote_field_photometry.py shakedown SECTOR")
    shakedown(int(sys.argv[2]))


if __name__ == "__main__":
    main()
