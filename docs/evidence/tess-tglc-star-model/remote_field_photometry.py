"""Stage runners of the remote-template field photometry (remote-field-photometry.md).

Usage: remote_field_photometry.py shakedown SECTOR | tiles-check SECTOR FRAMES | plan FRAMES | fetch PLAN OUT [ROWS]
shakedown and tiles-check run in a retained raw sector directory of tess-paired-inputs.tsv and read no pixel of a
selected field or crop. shakedown fits the frozen star model per three-hour bin on the spent target crop, times the
fit and the peak resident memory of its largest process, and calibrates the crop gate: the bin grids against
themselves must pass with both medians 1, and against the same grids moved by one pixel must fail. tiles-check
plans the four tiles of the retained target crop from its frame header (FRAMES is the frame folder of
remote_field_selection.py) and requires each retained tile corner within one pixel of its plan, and a crop moved by
two pixels to fail. plan prints the four TESScut tiles of each crop of the 16 selected fields; fetch downloads the
rows of a committed plan (ROWS, a comma list of row numbers, limits it) and checks each tile's detector and corner.
"""

import csv
import hashlib
import json
import os
import re
import resource
import sys
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
from astropy.io import fits

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "gororoba_quantum"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from paired_fields import read_source
from prf_gate_forecast import selected_fields
from remote_field_selection import read_frame

from tess.effective_psf import get_psf
from tess.paired import tile_corner
from tess.remote_template import EPSF_FACTOR, EPSF_OVER_SIZE, EPSF_SIZE, StabilityResult, epsf_patches, stability
from tess.star_subtract import fit_cube

FULL_APERTURE = np.ones((EPSF_SIZE, EPSF_SIZE), bool)
TILE = 84
MARGIN = 3
# A TESScut tile's one-based corner lies within one pixel of the zero-based requested center less 40.5 (tiles-check
# on the retained tiles of sectors 12, 66 and 104).
CENTER_FROM_CORNER = 40.5
TESSCUT = "https://mast.stsci.edu/tesscut/api/v0.1/astrocut"
PLAN_FIELDS = ("sector", "ccd", "field", "crop", "tile", "column", "row", "ra", "dec")


def tile_corners(left, bottom, width):
    """One-based corners of the four tiles whose mosaic holds the crop with a margin on every side, in the order
    (low, low), (low, high), (high, low), (high, high) of (column, row)."""
    step = width + 2 * MARGIN - TILE
    if not 0 < step <= TILE:
        raise ValueError("crop width outside the four-tile mosaic")
    return [(left - MARGIN + dx, bottom - MARGIN + dy) for dx in (0, step) for dy in (0, step)]


def tile_centers(wcs, corners):
    """Sky position of each tile's requested center under the frame WCS."""
    return wcs.all_pix2world(np.asarray(corners, float) + CENTER_FROM_CORNER, 0)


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


def retained_corners():
    corners = []
    for i in range(4):
        with zipfile.ZipFile(f"tile{i}.zip") as z, fits.open(z.open(z.namelist()[0])) as h:
            corners.append(tuple(int(v) for v in tile_corner(h[1].header)))
    return corners


def tiles_check(n, frames):
    """Plan the retained target crop's tiles and compare them with the retained corners."""
    _, _, _, ccd = json.loads(Path("coords.json").read_text())
    corners = retained_corners()
    low = np.min(corners, axis=0)
    span = np.max(corners, axis=0) + TILE - low
    width = 140
    origin = low + (span - width) // 2
    wcs, _ = read_frame(frames, n, ccd)
    print("sector", "ccd", "case", "max_corner_error", "passed", sep="\t")
    results = []
    for case, shift in (("retained", 0), ("moved_two_pixels", 2)):
        plan = np.array(tile_corners(int(origin[0]) + shift, int(origin[1]), width))
        error = int(np.abs(np.array(corners) - plan).max())
        center = tile_centers(wcs, plan)
        if not np.isfinite(center).all():
            raise ValueError("tile center off the frame WCS")
        results.append(error <= 1)
        print(n, ccd, case, error, error <= 1, sep="\t")
    if results != [True, False]:
        raise SystemExit("tile plan calibration failed")


def plan(frames):
    """The four tiles of each crop of the selected fields, from the committed frame headers."""
    print(*PLAN_FIELDS, sep="\t")
    for r in selected_fields():
        s, ccd, width = int(r["sector"]), int(r["ccd"]), int(r["width"])
        wcs, _ = read_frame(frames, s, ccd)
        field = f"{ccd}/{r['left']}/{r['bottom']}"
        for crop in (r["crop_low"], r["crop_high"]):
            left, bottom = (int(v) for v in crop.split("/"))
            corners = tile_corners(left, bottom, width)
            for i, ((column, row), (ra, dec)) in enumerate(zip(corners, tile_centers(wcs, corners), strict=True)):
                print(s, ccd, field, crop, i, column, row, f"{ra:.6f}", f"{dec:.6f}", sep="\t")


def fetch(plan_path, out, rows=None):
    """Download the planned tiles; each lands as OUT/SECTOR/CCD-LEFT-BOTTOM/tileI.zip with its sha256 printed."""
    with open(plan_path) as f:
        items = list(csv.DictReader(f, delimiter="\t"))
    print("sector", "crop", "tile", "column", "row", "sha256", sep="\t")
    for k, r in enumerate(items, 1):
        if rows is not None and k not in rows:
            continue
        query = urllib.parse.urlencode(
            {"ra": r["ra"], "dec": r["dec"], "x": TILE, "y": TILE, "units": "px", "sector": r["sector"]}
        )
        folder = out / r["sector"] / f"{r['ccd']}-{r['crop'].replace('/', '-')}"
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"tile{r['tile']}.zip"
        if not path.exists():
            with urllib.request.urlopen(f"{TESSCUT}?{query}", timeout=600) as response:  # noqa: S310
                data = response.read()
            partial = path.with_suffix(".partial")
            partial.write_bytes(data)
            os.replace(partial, path)
        with zipfile.ZipFile(path) as z:
            (name,) = z.namelist()
            if not re.fullmatch(rf"tess-s{int(r['sector']):04}-1-{r['ccd']}_.*_84x84_astrocut\.fits", name):
                raise ValueError(f"unexpected tile {name}")
            with fits.open(z.open(name)) as h:
                corner = tile_corner(h[1].header)
        if max(abs(corner[0] - int(r["column"])), abs(corner[1] - int(r["row"]))) > 1:
            raise ValueError(f"tile corner {corner} beyond one pixel of its plan")
        sha = hashlib.sha256(path.read_bytes()).hexdigest()
        print(r["sector"], f"{r['ccd']}/{r['crop']}", r["tile"], *corner, sha, sep="\t")


def main():
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    if command == "shakedown" and len(sys.argv) == 3:
        shakedown(int(sys.argv[2]))
    elif command == "tiles-check" and len(sys.argv) == 4:
        tiles_check(int(sys.argv[2]), Path(sys.argv[3]))
    elif command == "plan" and len(sys.argv) == 3:
        plan(Path(sys.argv[2]))
    elif command == "fetch" and len(sys.argv) in (4, 5):
        rows = {int(v) for v in sys.argv[4].split(",")} if len(sys.argv) == 5 else None
        fetch(Path(sys.argv[2]), Path(sys.argv[3]), rows)
    else:
        raise SystemExit(
            "usage: remote_field_photometry.py shakedown SECTOR | tiles-check SECTOR FRAMES | plan FRAMES"
            " | fetch PLAN OUT [ROWS]"
        )


if __name__ == "__main__":
    main()
