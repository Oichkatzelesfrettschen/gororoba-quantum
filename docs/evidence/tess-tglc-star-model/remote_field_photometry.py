"""Stage runners of the remote-template field photometry (remote-field-photometry.md).

Usage: remote_field_photometry.py shakedown SECTOR | field-shakedown SECTOR | tiles-check SECTOR FRAMES
       | plan FRAMES | fetch PLAN OUT [ROWS] | catalogs FRAMES OUT ROLES | catalog-check OUT
shakedown and tiles-check run in a retained raw sector directory of tess-paired-inputs.tsv and read no pixel of a
selected field or crop. shakedown fits the frozen star model per three-hour bin on the spent target crop, times the
fit and the peak resident memory of its largest process, and calibrates the crop gate: the bin grids against
themselves must pass with both medians 1, and against the same grids moved by one pixel must fail. tiles-check
plans the four tiles of the retained target crop from its frame header (FRAMES is the frame folder of
remote_field_selection.py) and requires each retained tile corner within one pixel of its plan, and a crop moved by
two pixels to fail. plan prints the four TESScut tiles of each crop of the 16 selected fields; fetch downloads the
rows of a committed plan (ROWS, a comma list of row numbers, limits it) and checks each tile's detector and corner.
catalogs queries the Gaia DR3 cone (0.67 degrees) and its row count for each square whose role (low, high or
field) ROLES lists; catalog-check repeats the retained target cone of a raw sector directory and requires the same
count and designations. field-shakedown runs stage 3 on the spent target crop as its own field: with the crop's
own grids as the lower crop the field gate must pass, and with those grids moved one pixel it must fail.
injection-shakedown SECTOR OFFSET FLUX runs stage 4 once on the spent target crop with its own grids as the lower
crop and prints the measured response, its controls and the injection-only response.
"""

import copy
import csv
import hashlib
import json
import os
import re
import resource
import shutil
import sys
import time
import urllib.parse
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from pathlib import Path

import numpy as np
from astropy.coordinates import SkyCoord
from astropy.io import fits
from astropy.table import Table

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "gororoba_quantum"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from paired_fields import ephemeris, read_source
from prf_gate_forecast import selected_fields
from remote_field_selection import read_frame, tap
from scipy.ndimage import map_coordinates

import parallel
from tess.calibration import background, contrast, fit_patch, measure
from tess.effective_psf import get_psf
from tess.field_reader import bin_edges, read_field, tile_member
from tess.gaia_calibration import forward_normal, register_gaia
from tess.paired import tile_corner
from tess.recovery import paired_fit, response
from tess.remote_template import (
    EPSF_FACTOR,
    EPSF_OVER_SIZE,
    EPSF_SIZE,
    StabilityResult,
    cross_responses,
    epsf_patches,
    inject_remote_template,
    stability,
)
from tess.star_source import source_from_arrays
from tess.star_subtract import fit_cube, subtract_star_model

FULL_APERTURE = np.ones((EPSF_SIZE, EPSF_SIZE), bool)
TILE = 84
MARGIN = 3
# A TESScut tile's one-based corner lies within one pixel of the zero-based requested center less 40.5 (tiles-check
# on the retained tiles of sectors 12, 66 and 104).
CENTER_FROM_CORNER = 40.5
TESSCUT = "https://mast.stsci.edu/tesscut/api/v0.1/astrocut"
PLAN_FIELDS = ("sector", "ccd", "field", "role", "crop", "tile", "column", "row", "ra", "dec")
CONE_DEG = 0.67
MIN_ADMITTED_BINS = 50
MIN_FREE_BYTES = 100 << 30
# A TESScut request waits on the server cutting the sector's whole cube, not on the link; eight requests in flight
# keep the link busy while each waits. ESA's synchronous TAP answers four cones at once.
FETCH_WORKERS = 8
# Sector 39 keeps no 140-pixel target crop; its path comes from a frame header (remote-field-photometry.md, "Sector 39
# target path"): target CCD 2, the crop's first pixel at physical (1262, 1494), the crop sector39.py cuts.
FRAME_PATH_CROPS = {39: (2, (1262, 1494))}
FRAME_PATH_SPANS = {39: ("2021-04-01", "2021-08-01")}
HORIZONS = "https://ssd.jpl.nasa.gov/api/horizons.api"
CALIBRATION_SECTORS = (12, 66, 104)
PATH_BOUND = 1.0
CONE_WORKERS = 4
THINNED_BIN = 37
CATALOG_COLUMNS = "designation,ra,dec,pmra,pmdec,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag"


def cone_where(ra, dec):
    return f"WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra:.9f},{dec:.9f},{CONE_DEG}))"


def box_rows(out, name, where, box, depth=0):
    """Rows of the cone inside one RA/Dec box, each checked against the box's own count. The synchronous service
    truncates a large response without an error (2026-12-18: a whole cone returned 517,027 of 668,392 rows, one
    quadrant 106,497 to 114,689 of 156,517 on three requests), so a short box splits into four, to depth three."""
    ra0, ra1, dec0, dec1 = box
    clause = f"{where} AND ra >= {ra0:.9f} AND ra < {ra1:.9f} AND dec >= {dec0:.9f} AND dec < {dec1:.9f}"
    tap((out, f"{name}-count", f"SELECT COUNT(*) AS count_all FROM gaiadr3.gaia_source {clause}"))
    expected = int((out / "queries" / f"{name}-count.csv").read_text().splitlines()[1])
    tap((out, name, f"SELECT {CATALOG_COLUMNS} FROM gaiadr3.gaia_source {clause}"))
    text = (out / "queries" / f"{name}.csv").read_text().splitlines()
    if text[0] != CATALOG_COLUMNS:
        raise ValueError(f"unexpected header in {name}")
    if len(text) - 1 == expected:
        return text[1:]
    if depth == 3:
        raise ValueError(f"box {name} stays short of its count {expected}")
    ram, decm = (ra0 + ra1) / 2, (dec0 + dec1) / 2
    rows = []
    for k, sub in enumerate(
        ((ra0, ram, dec0, decm), (ra0, ram, decm, dec1), (ram, ra1, dec0, decm), (ram, ra1, decm, dec1))
    ):
        rows += box_rows(out, f"{name}{k}", where, sub, depth + 1)
    return rows


def cone_box(ra, dec):
    """The box (ra0, ra1, dec0, dec1) that holds the cone of CONE_DEG about (ra, dec) with 0.01 degree to spare.

    Below a reach of 89 degrees of declination the half-width in right ascension is the radius over the cosine of
    the reach. From there to the pole that bound diverges, and the half-width is the cone's own,
    arcsin(sin(radius) / cos(dec)), which stays finite while the cone leaves the pole outside.
    """
    reach = abs(dec) + CONE_DEG
    if reach >= 90:
        raise ValueError("cone crosses the right-ascension origin or a pole")
    if reach < 89:
        span = CONE_DEG / np.cos(np.deg2rad(reach)) + 0.01
    else:
        span = float(np.rad2deg(np.arcsin(np.sin(np.deg2rad(CONE_DEG)) / np.cos(np.deg2rad(dec))))) + 0.01
    if ra - span < 0 or ra + span >= 360:
        raise ValueError("cone crosses the right-ascension origin or a pole")
    return ra - span, ra + span, dec - CONE_DEG - 0.01, dec + CONE_DEG + 0.01


def assemble_cone(out, name, ra, dec):
    """Join the cone's boxes into OUT/NAME-full.csv and require its rows to equal the whole cone's count."""
    where = cone_where(ra, dec)
    tap((out, f"{name}-count", f"SELECT COUNT(*) AS count_all FROM gaiadr3.gaia_source {where}"))
    count = int((out / "queries" / f"{name}-count.csv").read_text().splitlines()[1])
    rows = box_rows(out, f"{name}-box", where, cone_box(ra, dec))
    if len(rows) != count or len(set(rows)) != count:
        raise ValueError(f"cone {name} returned {len(rows)} rows for a count of {count}")
    path = out / f"{name}-full.csv"
    partial = path.with_suffix(".partial")
    partial.write_text("\n".join([CATALOG_COLUMNS, *rows]) + "\n")
    os.replace(partial, path)
    return count, hashlib.sha256(path.read_bytes()).hexdigest(), None


def tile_corners(left, bottom, width):
    """One-based corners of the four tiles whose mosaic holds the crop with a margin on every side, in the order
    (low, low), (low, high), (high, low), (high, high) of (column, row)."""
    step = width + 2 * MARGIN - TILE
    # Opposite one-pixel displacements of adjacent tiles open a gap unless they overlap by two pixels.
    if not 0 < step <= TILE - 2:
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


def _b1_mask(index, *, cube, times, track):
    x, y = round(track[index][0]), round(track[index][1])
    if not (5 <= x < cube.shape[2] - 5 and 5 <= y < cube.shape[1] - 5):
        return np.zeros((EPSF_SIZE, EPSF_SIZE), bool)
    patch, noise = background(cube, times, track, index, x, y)
    return np.isfinite(patch) & np.isfinite(noise) & (noise > 0)


def b1_masks(cube, times, track):
    """Per-bin pixels the common-support fit admits at the rounded track position: finite background-subtracted
    value and positive finite noise scale, outside radius three of the track at the background times."""
    run = partial(_b1_mask, cube=cube, times=times, track=track)
    return np.array(parallel.ordered_map(run, range(len(times))))


def field_stage(src, sector, track, lower_grids):
    """Stage 3 on one field: star fit, Gaia registration, field gate, template term and both null directions."""
    matrix, _, over, *_ = get_psf(src, factor=EPSF_FACTOR, psf_size=EPSF_SIZE, edge_compression=1e-4)
    params = fit_cube(matrix, src, over, power=1.4, reject_flagged=True)
    residual, failed = subtract_star_model(src.flux, matrix, params, src.size)
    if failed.any():
        raise ValueError("rank failure in accepted bin")
    grids = params[:, : over * over].reshape(-1, over, over)
    g = src.gaia
    registration = register_gaia(
        src.flux,
        src.pixel_mask,
        np.c_[g[f"sector_{sector}_x"], g[f"sector_{sector}_y"]],
        np.asarray(g["phot_g_mean_mag"], float),
        np.isfinite(np.asarray(g["pmra"], float)) & np.isfinite(np.asarray(g["pmdec"], float)),
        [str(d).split()[-1] for d in g["DESIGNATION"]],
        track,
        track[::-1],
    )
    # A failed registration withholds acceptance and shifts nothing; the field is still measured and recorded.
    shifted = track + (registration.translation if registration.passed else 0.0)
    phases = bin_phases(shifted)
    normal = forward_normal(shifted)
    masks = b1_masks(np.where(src.pixel_mask, np.nan, residual), np.asarray(src.time, float), shifted)
    field_kernels, _ = epsf_patches(grids, phases, floor=False)
    lower_kernels, _ = epsf_patches(lower_grids, phases, floor=False)
    injected_kernels, injected_valid = epsf_patches(lower_grids, phases, floor=True)
    gate = stability(field_kernels, lower_kernels, masks)
    usable = np.isfinite(field_kernels).all((1, 2)) & injected_valid
    template = cross_responses(field_kernels[usable], injected_kernels[usable], masks[usable])
    nulls, support, fits = {}, {}, {}
    for direction, path in (("forward", shifted), ("reverse", shifted[::-1])):
        fits[direction] = measure(np.asarray(src.time, float), residual, src.pixel_mask, params, path, normal)
        c = contrast(fits[direction].amplitude, fits[direction].variance)
        nulls[direction], support[direction] = c["scores"], int(c["keep"].sum())
    # Bins the B1 fit admits on the center track; a nonfinite lower-crop kernel among them fails stability.
    admitted = np.isfinite(fits["forward"].amplitude[0, :, 1])
    if admitted.sum() < MIN_ADMITTED_BINS:
        nan = (float("nan"), float("nan"))
        admitted_gate = StabilityResult(False, ("too_few_admitted_bins",), nan, nan, nan, int(admitted.sum()))
    else:
        admitted_gate = stability(field_kernels[admitted], lower_kernels[admitted], masks[admitted])
    return dict(
        matrix=matrix,
        params=params,
        residual=residual,
        grids=grids,
        registration=registration,
        gate=gate,
        admitted_gate=admitted_gate,
        admitted_bins=int(admitted.sum()),
        support=support,
        template=float(np.nanmedian(template)),
        template_finite=int(np.isfinite(template).sum()),
        nulls=nulls,
    )


def effective_bins(before, after, center_variance):
    """Bins and effective bin count of the inverse-variance weights that recovery.response applies."""
    keep = np.isfinite([before, after]).all(axis=(0, 2)) & np.isfinite(center_variance) & (center_variance > 0)
    if not keep.any():
        return 0, 0.0
    weights = center_variance[keep].min() / center_variance[keep]
    weights /= weights.sum()
    return int(keep.sum()), float(1 / (weights @ weights))


class InjectionGateFailure(ValueError):
    """An injected copy that fails a predecessor injection gate; the design records it as a failed gate."""


def injection_stage(read, eph_times, eph_xy, translation, lower_times, lower_grids, base, offset, flux):
    """Stage 4 for one injected copy.

    read(inject) rereads the field's exposures through read_field's hook; base is the stage 3 fit of the
    unmodified field (src, matrix, params, residual). Each exposure takes the grid of the lower-crop bin with its
    three-hour label, both crops' bin times labeled from the field's first accepted exposure, and samples it at its
    own phase; exposures of bins the field dropped stay unchanged. Returns the measured B1 response at the track
    and at -8 and +8 pixels per unit flux, the leakage, and the injection-only response: binned
    injected-minus-original images fitted with the original grids.
    """
    src, matrix, params, residual = base
    times = np.asarray(src.time, float)
    track = track_at(times, eph_times, eph_xy) + translation
    normal = forward_normal(track)
    path = track + offset * normal

    def inject(cube, t, cadences, ok):
        start = t[ok][0]
        field_labels = np.floor((times - start) * 8)
        lower_labels = np.floor((np.asarray(lower_times, float) - start) * 8)
        if not np.isin(field_labels, lower_labels).all():
            raise ValueError("lower crop lacks a field bin")
        if len(np.unique(field_labels)) != len(times) or not np.isin(field_labels, bin_edges(t, ok)[ok]).all():
            raise ValueError("field bin times do not reproduce their exposure labels")
        use = ok & np.isin(bin_edges(t, ok), field_labels)
        index = np.searchsorted(lower_labels, bin_edges(t, ok)[use])
        images = cube[use].astype(float)
        rows = np.flatnonzero(use).astype(np.int64)
        result = inject_remote_template(
            images,
            ~np.isfinite(images),
            track_at(t[use], eph_times, eph_xy) + translation,
            offset,
            flux,
            lower_grids[index],
            # TESScut sets CADENCENO to 0 on every sector 12 exposure; the tile row names each exposure, and the
            # cross-crop join is the bin-label match above.
            cadences=rows,
            grid_cadences=rows,
        )
        if not result.valid or result.images is None:
            raise InjectionGateFailure("injection rejected: " + ",".join(result.failure_reasons))
        out = cube.copy()
        out[use] = result.images
        return out

    data = read(inject)
    injected = copy.copy(src)
    injected.flux = data["flux"]
    new_params = fit_cube(matrix, injected, EPSF_OVER_SIZE, power=1.4, reject_flagged=True)
    new_residual, failed = subtract_star_model(data["flux"], matrix, new_params, src.size)
    if failed.any():
        raise InjectionGateFailure("rank failure in injected bin")
    tracks = np.stack([path + d * normal for d in (0, -8, 8)])
    cubes = np.stack([np.where(src.pixel_mask, np.nan, residual), np.where(src.pixel_mask, np.nan, new_residual)])
    grid_pair = np.stack([params[:, : EPSF_OVER_SIZE**2], new_params[:, : EPSF_OVER_SIZE**2]]).reshape(
        2, len(times), EPSF_OVER_SIZE, EPSF_OVER_SIZE
    )
    run = partial(_paired_bin, cubes=cubes, times=times, grids=grid_pair, tracks=tracks)
    items = [(k, index) for k in range(3) for index in range(len(times))]
    paired = np.array(parallel.ordered_map(run, items)).reshape(3, len(times), 3)
    b1_before, b1_after = paired[:, :, 0].T, paired[:, :, 1].T
    variance = paired[0, :, 2]
    try:
        measured, leak, _, _ = response(b1_before, b1_after, variance, flux)
    except ValueError as error:
        kept, effective = effective_bins(b1_before, b1_after, variance)
        finite = variance[np.isfinite(variance) & (variance > 0)]
        spread = f"{finite.min():.4g}/{np.median(finite):.4g}" if finite.size else "-"
        raise InjectionGateFailure(f"{error}\t{kept}\t{effective:.2f}\t{spread}") from error
    difference = np.where(src.pixel_mask, np.nan, data["flux"] - src.flux)
    original = np.where(src.pixel_mask, np.nan, residual)
    run_only = partial(_only_bin, difference=difference, original=original, times=times, params=params, tracks=tracks)
    only_amplitude = np.array(parallel.ordered_map(run_only, items)).reshape(3, len(times)).T
    try:
        only, _, _, _ = response(np.zeros_like(b1_before), only_amplitude, variance, flux)
    except ValueError as error:
        raise InjectionGateFailure(f"injection-only {error}") from error
    return measured, leak, only


def _kernels(grids, median, index, u, v):
    yy, xx = np.indices((EPSF_SIZE, EPSF_SIZE))
    x, y = round(u), round(v)
    coords = [11 + 2 * (yy + y - 5 - v), 11 + 2 * (xx + x - 5 - u)]
    return np.stack([map_coordinates(g, coords, order=1) for g in (median, grids[index])])


def _paired_bin(item, *, cubes, times, grids, tracks):
    """B1 of the original and injected copies at one bin and track, fitted on their common valid pixels, and the
    original's B1 variance."""
    k, index = item
    u, v = tracks[k][index]
    x, y = round(u), round(v)
    if not (5 <= x < cubes.shape[3] - 5 and 5 <= y < cubes.shape[2] - 5):
        return np.nan, np.nan, np.nan
    pairs = [background(cube, times, tracks[k], index, x, y) for cube in cubes]
    patches, noise = np.stack([p for p, _ in pairs]), np.stack([n for _, n in pairs])
    kernels = np.stack([_kernels(g, np.median(g, axis=0), index, u, v) for g in grids])
    before, after = paired_fit(kernels, patches, noise)
    if before is None or after is None:
        return np.nan, np.nan, np.nan
    return before[0][1], after[0][1], before[2][1]


def _only_bin(item, *, difference, original, times, params, tracks):
    """B1 of the binned injected-minus-original images at one bin and track, with the original pixel admission and
    noise scale: the difference holds no sky noise, so its own scale would admit no pixel."""
    k, index = item
    u, v = tracks[k][index]
    x, y = round(u), round(v)
    if not (5 <= x < original.shape[2] - 5 and 5 <= y < original.shape[1] - 5):
        return np.nan
    grids = params[:, : EPSF_OVER_SIZE**2].reshape(-1, EPSF_OVER_SIZE, EPSF_OVER_SIZE)
    _, noise = background(original, times, tracks[k], index, x, y)
    patch, _ = background(difference, times, tracks[k], index, x, y)
    fit = fit_patch(_kernels(grids, np.median(grids, axis=0), index, u, v), patch, noise, np.ones(noise.shape, bool))
    return np.nan if fit is None else fit[0][1]


def align_grids(times, other_times, grids):
    """Grids of another crop at each bin of this one. Crops on one CCD share their accepted exposures, so a bin's
    mean time repeats exactly; a bin without its exact match stops the run."""
    other = np.asarray(other_times, float)
    times = np.asarray(times, float)
    if len(other) < 2 or not (np.diff(other) > 0).all():
        raise ValueError("invalid crop clock")
    j = np.clip(np.searchsorted(other, times), 1, len(other) - 1)
    j = np.where(np.abs(other[j - 1] - times) <= np.abs(other[j] - times), j - 1, j)
    if (np.abs(other[j] - times) > 1e-9).any() or len(np.unique(j)) != len(times):
        raise ValueError("lower crop lacks a field bin")
    return grids[j]


def square_source(workdir, sector, ccd, square, width, camera=1):
    """Star-model source of one planned square from its fetched tiles (WORKDIR/tiles) and its Gaia cone
    (WORKDIR/cones), placed at its planned one-based origin."""
    left, bottom = (int(v) for v in square.split("/"))
    folder = workdir / "tiles" / str(sector) / f"{ccd}-{left}-{bottom}"
    field = read_field(
        [folder / f"tile{i}.zip" for i in range(4)], sector, camera, ccd, size=width, crop_origin=(left, bottom)
    )
    if field is None:
        raise ValueError(f"square {square} leaves the science pixels")
    data, wcs = field
    name = f"s{sector:04}-{ccd}-{left}-{bottom}"
    count = int((workdir / "cones" / "queries" / f"{name}-count.csv").read_text().splitlines()[1])
    catalog = Table.read(workdir / "cones" / f"{name}-full.csv", format="ascii.csv")
    catalog.rename_column("designation", "DESIGNATION")
    if not len(catalog) == count == len(set(catalog["DESIGNATION"])):
        raise ValueError(f"cone {name} disagrees with its count")
    adql = (workdir / "cones" / "queries" / f"{name}-count.adql").read_text()
    ((ra, dec, radius),) = re.findall(r"CIRCLE\('ICRS',([-0-9.]+),([-0-9.]+),([0-9.]+)\)", adql)
    corners = wcs.all_pix2world([[-5, -5], [width + 4, width + 4], [-5, width + 4], [width + 4, -5]], 0)
    reach = SkyCoord(float(ra), float(dec), unit="deg").separation(SkyCoord(corners, unit="deg")).deg.max()
    if not reach < float(radius):
        raise ValueError(f"cone {name} misses the square's corners")
    return built_source(catalog, data, wcs, sector)


def built_source(catalog, data, wcs, sector):
    src = source_from_arrays(catalog, data["flux"], data["time"], np.zeros(len(data["time"]), int), wcs, sector)
    src.pixel_mask = data["mask"]
    if not np.isfinite(src.gaia["tess_flux_ratio"]).all():
        raise ValueError("nonfinite model flux ratio")
    return src


def read_horizons(path):
    """Times (TDB less 2457000) and ICRF positions of a sexagesimal Horizons table, as paired_fields.ephemeris reads
    sectors 12 to 104."""
    here = Path.cwd()
    os.chdir(Path(path).parent)
    try:
        # Any sector other than 39 selects the sexagesimal branch; the file is read from the working directory.
        return ephemeris(0)
    finally:
        os.chdir(here)


def frame_path(frames, sector, ccd, first, ephem):
    """Ephemeris times and the path in a 140-pixel crop whose first pixel is the one-based physical FIRST, projected
    through the frame header's WCS."""
    wcs, _ = read_frame(frames, sector, ccd)
    times, pos = read_horizons(ephem)
    return times, wcs.all_world2pix(pos, 0) - (np.asarray(first, float) - 1)


def target_path(raw, n):
    """Ephemeris times and the uncorrected detector path of the target in its own 140-pixel crop, read from the
    retained raw sector directory; a field takes this path in its own pixels. A sector of FRAME_PATH_CROPS has no
    retained crop: RAW holds its Horizons table (ephem.json) and frame header (frames/), and the frame path
    stands in."""
    if n in FRAME_PATH_CROPS:
        ccd, first = FRAME_PATH_CROPS[n]
        return frame_path(raw, n, ccd, first, raw / "ephem.json")
    here = Path.cwd()
    os.chdir(raw)
    try:
        source = read_source(n, 140)
    finally:
        os.chdir(here)
    if source is None:
        raise ValueError("sector excluded")
    src, times, pos = source
    window = (times >= src.time.min() - 0.2) & (times <= src.time.max() + 0.2)
    return times[window], src.wcs.all_world2pix(pos[window], 0)


def retained_crop_first(raw):
    """One-based physical first pixel of the centered 140-pixel crop read_field cuts from the retained tiles."""
    _, _, camera, ccd = json.loads((raw / "coords.json").read_text())
    n = int(raw.name)
    corners = []
    for i in range(4):
        archive = raw / f"tile{i}.zip"
        with zipfile.ZipFile(archive) as z, fits.open(z.open(tile_member(archive, n, camera, ccd))) as h:
            corners.append(tile_corner(h[1].header))
    low = np.min(corners, axis=0)
    width, height = np.max(np.array(corners) - low, axis=0) + 84
    return ccd, (int(low[0] + (width - 140) // 2), int(low[1] + (height - 140) // 2))


def path_check(frames, raw_root):
    """Calibrate the frame path on the retained target crops: each sector's frame path against target_path."""
    print("sector", "ccd", "first", "points", "max_abs_px", "mean_dx", "mean_dy", "sd_dx", "sd_dy", "pass", sep="\t")
    passed = True
    for n in CALIBRATION_SECTORS:
        raw = raw_root / str(n)
        times, xy = target_path(raw, n)
        ccd, first = retained_crop_first(raw)
        here = Path.cwd()
        os.chdir(raw)
        try:
            reference_times, reference_pos = ephemeris(n)
        finally:
            os.chdir(here)
        frame_times, frame_xy = frame_path(frames, n, ccd, first, raw / "ephem.json")
        if not (np.array_equal(frame_times, reference_times) and len(frame_times) == len(reference_pos)):
            raise ValueError("read_horizons differs from paired_fields.ephemeris")
        window = (frame_times >= times[0]) & (frame_times <= times[-1])
        if not np.array_equal(frame_times[window], times):
            raise ValueError("frame path times differ from the target window")
        d = frame_xy[window] - xy
        worst = float(np.abs(d).max())
        passed &= worst <= PATH_BOUND
        mean, sd = d.mean(0), d.std(0)
        print(
            n,
            ccd,
            f"{first[0]}/{first[1]}",
            len(d),
            f"{worst:.4f}",
            *(f"{v:.4f}" for v in (*mean, *sd)),
            worst <= PATH_BOUND,
            sep="\t",
            flush=True,
        )
    print("path_check", passed, sep="\t")
    return passed


def horizons(sector, out):
    """Fetch the hourly Horizons table of a FRAME_PATH_CROPS sector in the retained tables' query form."""
    start, stop = FRAME_PATH_SPANS[sector]
    query = urllib.parse.urlencode(
        {
            "format": "json",
            "COMMAND": "'DES=2026 ED138;'",
            "OBJ_DATA": "NO",
            "MAKE_EPHEM": "YES",
            "EPHEM_TYPE": "OBSERVER",
            "CENTER": "'500@-95'",
            "START_TIME": f"'{start}'",
            "STOP_TIME": f"'{stop}'",
            "STEP_SIZE": "'60 min'",
            "QUANTITIES": "'1,2'",
            "CSV_FORMAT": "YES",
        }
    )
    with urllib.request.urlopen(f"{HORIZONS}?{query}", timeout=300) as response:  # noqa: S310
        body = response.read()
    result = json.loads(body)["result"]
    if "Target body name: (2026 ED138)" not in result or "Center body name: TESS (spacecraft) (-95)" not in result:
        raise ValueError("Horizons answered for another target or center")
    out.parent.mkdir(parents=True, exist_ok=True)
    partial = out.with_suffix(".partial")
    partial.write_bytes(body)
    os.replace(partial, out)
    print(sector, out, hashlib.sha256(body).hexdigest(), sep="\t")


def crop_stage(workdir, raw, row):
    """Stage 2 of one selected field: both crop fits and the crop gate, read before any field flux."""
    sector, ccd, square = int(row["sector"]), int(row["ccd"]), f"{row['left']}/{row['bottom']}"
    width = int(row["width"])
    eph_times, eph_xy = target_path(raw, sector)
    squares = {role: row[key] for role, key in (("low", "crop_low"), ("high", "crop_high"))} | {"field": square}
    corners = {role: np.array([int(v) for v in s.split("/")]) for role, s in squares.items()}
    for role in ("low", "high"):
        if (np.abs(corners[role] - corners["field"]) < width).all():
            raise ValueError(f"{role} crop shares pixels with the field")
    low = square_source(workdir, sector, ccd, row["crop_low"], width)
    high = square_source(workdir, sector, ccd, row["crop_high"], width)
    low_grids, high_grids = fit_grids(low), fit_grids(high)
    low_times = np.asarray(low.time, float)
    track = track_at(low_times, eph_times, eph_xy)
    if sector in FRAME_PATH_CROPS and not ((track > 5) & (track < 134)).all():
        raise ValueError("frame path leaves the crop margin read_source requires")
    phases = bin_phases(track)
    # The crop gate reads every bin before any field flux; a nonfinite kernel in either crop fails it.
    gate = crop_gate(low_grids, align_grids(low_times, np.asarray(high.time, float), high_grids), phases)
    # The verdict is fixed here, before field flux; a failed gate fails the field, whose nulls are still measured
    # as the design requires on every unmodified field.
    print("crop_gate", sector, ccd, square, gate.passed, *(f"{v:.6f}" for v in gate.medians), sep="\t", flush=True)
    return {"eph": (eph_times, eph_xy), "low": low, "high": high, "low_grids": low_grids, "gate": gate}


def crops(workdir, raw_root, rows=None):
    """Stage 2 over every selected field whose sector has a retained raw directory for the target path."""
    for row in chosen_fields(rows):
        raw = raw_root / str(int(row["sector"]))
        if not raw.is_dir():
            print(
                "crop_gate",
                row["sector"],
                row["ccd"],
                f"{row['left']}/{row['bottom']}",
                "skip",
                "no_retained_target_crop",
                sep="\t",
                flush=True,
            )
            continue
        crop_stage(workdir, raw, row)


def run_field(workdir, raw, sector, ccd, square, levels, rows=None):
    """Stages 2 to 4 of one selected field: crop fits and crop gate, field stage, and the injected copies."""
    (row,) = [
        r
        for r in chosen_fields(rows)
        if (int(r["sector"]), int(r["ccd"]), f"{r['left']}/{r['bottom']}") == (sector, ccd, square)
    ]
    width = int(row["width"])
    crop = crop_stage(workdir, raw, row)
    eph_times, eph_xy = crop["eph"]
    low, high, low_grids = crop["low"], crop["high"], crop["low_grids"]
    low_times = np.asarray(low.time, float)
    field = square_source(workdir, sector, ccd, square, width)
    ids = {role: set(np.asarray(s.gaia["DESIGNATION"]).astype(str)) for role, s in (("low", low), ("high", high))}
    shared = {role: len(ids[role] & set(np.asarray(field.gaia["DESIGNATION"]).astype(str))) for role in ids}
    print("shared_sources", shared["low"], shared["high"], sep="\t", flush=True)
    if any(shared.values()):
        raise ValueError("a crop shares contributing sources with the field")
    times = np.asarray(field.time, float)
    track = track_at(times, eph_times, eph_xy)
    stage = field_stage(field, sector, track, align_grids(times, low_times, low_grids))
    registration = stage["registration"]
    translation = registration.translation if registration.passed else np.zeros(2)
    print("registration", registration.passed, ",".join(registration.failure_reasons) or "-", sep="\t", flush=True)
    print(
        "field_stage",
        stage["gate"].passed,
        stage["admitted_bins"],
        stage["admitted_gate"].passed,
        *(f"{v:.6f}" for v in stage["admitted_gate"].medians),
        f"{stage['template']:.6f}",
        stage["registration"].passed,
        *(f"{float(np.asarray(stage['nulls'][d])[3]):.5f}" for d in ("forward", "reverse")),
        sep="\t",
        flush=True,
    )
    left, bottom = (int(v) for v in square.split("/"))
    folder = workdir / "tiles" / str(sector) / f"{ccd}-{left}-{bottom}"

    def read(inject):
        data, _ = read_field(
            [folder / f"tile{i}.zip" for i in range(4)],
            sector,
            1,
            ccd,
            size=width,
            crop_origin=(left, bottom),
            inject=inject,
        )
        return data

    base = (field, stage["matrix"], stage["params"], stage["residual"])
    for flux in levels:
        for offset in (-24.0, -12.0, 0.0, 12.0, 24.0):
            # The design withholds the method on a failed injection gate and still records every other copy.
            try:
                measured, leak, only = injection_stage(
                    read, eph_times, eph_xy, translation, low_times, low_grids, base, offset, flux
                )
            except InjectionGateFailure as failure:
                print("injection_gate_failed", offset, flux, failure, sep="\t", flush=True)
                continue
            print("injection", offset, flux, *(f"{v:.5f}" for v in (*measured, leak, only[0])), sep="\t", flush=True)


def driver_shakedown(n, workdir):
    """The spent target crop through the driver's layout must give the grids of the retained reader, and the bin
    alignment must refuse a missing bin and ignore an extra one."""
    _, _, cam, ccd = json.loads(Path("coords.json").read_text())
    origin = []
    for i in range(4):
        member = tile_member(Path(f"tile{i}.zip"), n, cam, ccd)
        with zipfile.ZipFile(f"tile{i}.zip") as z, fits.open(z.open(member)) as h:
            origin.append(tile_corner(h[1].header))
    low = np.min(origin, axis=0)
    span = np.max(origin, axis=0) + TILE - low
    left, bottom = (int(v) for v in low + (span - 140) // 2)
    folder = workdir / "tiles" / str(n) / f"{ccd}-{left}-{bottom}"
    folder.mkdir(parents=True, exist_ok=True)
    (workdir / "cones" / "queries").mkdir(parents=True, exist_ok=True)
    name = f"s{n:04}-{ccd}-{left}-{bottom}"
    for i in range(4):
        (folder / f"tile{i}.zip").write_bytes(Path(f"tile{i}.zip").read_bytes())
    (workdir / "cones" / "queries" / f"{name}-count.csv").write_bytes(Path("count.csv").read_bytes())
    a, b, _, _ = json.loads(Path("coords.json").read_text())
    count_query = f"SELECT COUNT(*) AS count_all FROM gaiadr3.gaia_source {cone_where(a, b)}"
    (workdir / "cones" / "queries" / f"{name}-count.adql").write_text(count_query)
    (workdir / "cones" / f"{name}-full.csv").write_bytes(
        next(p for p in (Path("full.csv"), Path("gaia.csv")) if p.exists()).read_bytes()
    )
    source = read_source(n, 140)
    if source is None:
        raise ValueError("sector excluded")
    retained = fit_grids(source[0])
    planned_src = square_source(workdir, n, ccd, f"{left}/{bottom}", 140, cam)
    planned = fit_grids(planned_src)
    times = np.asarray(planned_src.time, float)
    same = np.array_equal(retained, planned, equal_nan=True)
    extra = align_grids(times, np.r_[times[0] - 0.125, times], np.concatenate([planned[:1] * np.nan, planned]))
    try:
        align_grids(times, np.delete(times, 10), np.delete(planned, 10, axis=0))
        dropped = "accepted"
    except ValueError:
        dropped = "refused"
    print("origin", "grids_equal", "extra_bin_equal", "dropped_bin", sep="\t")
    print(f"{left}/{bottom}", same, np.array_equal(extra, planned, equal_nan=True), dropped, sep="\t")
    if not same or dropped != "refused" or not np.array_equal(extra, planned, equal_nan=True):
        raise SystemExit("driver shakedown failed")


def injection_shakedown(n, offset, flux):
    """Stage 4 on the spent target crop with its own grids as the lower crop, at one offset and level."""
    source = read_source(n, 140)
    if source is None:
        raise ValueError("sector excluded")
    src, eph_times, pos = source
    window = (eph_times >= src.time.min() - 0.2) & (eph_times <= src.time.max() + 0.2)
    eph_times, eph_xy = eph_times[window], src.wcs.all_world2pix(pos[window], 0)
    _, _, cam, ccd = json.loads(Path("coords.json").read_text())
    start = time.perf_counter()
    matrix, _, over, *_ = get_psf(src, factor=EPSF_FACTOR, psf_size=EPSF_SIZE, edge_compression=1e-4)
    params = fit_cube(matrix, src, over, power=1.4, reject_flagged=True)
    residual, failed = subtract_star_model(src.flux, matrix, params, src.size)
    if failed.any():
        raise ValueError("rank failure in accepted bin")
    grids = params[:, : over * over].reshape(-1, over, over)

    def read(inject):
        data, _ = read_field([Path(f"tile{i}.zip") for i in range(4)], n, cam, ccd, size=140, inject=inject)
        return data

    measured, leak, only = injection_stage(
        read,
        eph_times,
        eph_xy,
        np.zeros(2),
        np.asarray(src.time, float),
        grids,
        (src, matrix, params, residual),
        offset,
        flux,
    )
    print("offset", "flux", "response", "minus8", "plus8", "leakage", "injection_only", "ratio", "seconds", sep="\t")
    print(
        offset,
        flux,
        *(f"{v:.5f}" for v in (*measured, leak, only[0], measured[0] / only[0])),
        f"{time.perf_counter() - start:.0f}",
        sep="\t",
    )


def field_shakedown(n):
    """Stage 3 on the spent target crop, with its own grids as the lower crop and the same grids moved one pixel."""
    source = read_source(n, 140)
    if source is None:
        raise ValueError("sector excluded")
    src, times, pos = source
    window = (times >= src.time.min() - 0.05) & (times <= src.time.max() + 0.05)
    track = track_at(np.asarray(src.time, float), times[window], src.wcs.all_world2pix(pos[window], 0))
    start = time.perf_counter()
    matrix, _, over, *_ = get_psf(src, factor=EPSF_FACTOR, psf_size=EPSF_SIZE, edge_compression=1e-4)
    own = fit_cube(matrix, src, over, power=1.4, reject_flagged=True)[:, : over * over].reshape(-1, over, over)
    print(
        "lower",
        "passed",
        "median_ab",
        "median_ba",
        "admitted_bins",
        "admitted_passed",
        "admitted_ab",
        "admitted_ba",
        "template",
        "registered",
        "reasons",
        "translation",
        "forward_B1",
        "reverse_B1",
        "forward_pairs",
        "reverse_pairs",
        "seconds",
        sep="\t",
    )
    # A bin the B1 fit drops (an 11 by 7 block masked at the track leaves 44 of the 60 pixels it needs) leaves the
    # admitted set and the gate's verdict alike.
    thinned = copy.copy(src)
    thinned.pixel_mask = np.array(src.pixel_mask, copy=True)
    x, y = (round(v) for v in track[THINNED_BIN])
    thinned.pixel_mask[THINNED_BIN, y - 5 : y + 2, x - 5 : x + 6] = True
    results, admitted = [], []
    cases = (
        ("own_grids", src, own),
        ("moved_one_pixel", src, np.roll(own, EPSF_FACTOR, axis=2)),
        ("thinned_bin", thinned, own),
    )
    for name, case, lower in cases:
        out = field_stage(case, n, track, lower)
        admitted.append(out["admitted_bins"])
        r = out["registration"]
        results.append(out["admitted_gate"].passed)
        a = out["admitted_gate"]
        print(
            name,
            out["gate"].passed,
            *(f"{m:.6f}" for m in out["gate"].medians),
            out["admitted_bins"],
            a.passed,
            *(f"{m:.6f}" for m in a.medians),
            f"{out['template']:.6f}",
            r.passed,
            ",".join(r.failure_reasons) or "-",
            "/".join(f"{v:.3f}" for v in r.translation),
            f"{out['nulls']['forward'][3]:.5f}",
            f"{out['nulls']['reverse'][3]:.5f}",
            out["support"]["forward"],
            out["support"]["reverse"],
            f"{time.perf_counter() - start:.0f}",
            sep="\t",
        )
    if results != [True, False, True] or admitted[2] != admitted[0] - 1:
        raise SystemExit("field gate calibration failed")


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


def retained_corners(n):
    _, _, cam, ccd = json.loads(Path("coords.json").read_text())
    corners = []
    for i in range(4):
        member = tile_member(Path(f"tile{i}.zip"), n, cam, ccd)
        with zipfile.ZipFile(f"tile{i}.zip") as z, fits.open(z.open(member)) as h:
            corners.append(tuple(int(v) for v in tile_corner(h[1].header)))
    return corners


def tiles_check(n, frames):
    """Plan the retained target crop's tiles and compare them with the retained corners."""
    _, _, _, ccd = json.loads(Path("coords.json").read_text())
    corners = retained_corners(n)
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


def chosen_fields(rows=None):
    """The 16 selected fields, or the rows of a table with the candidate columns for a run on other squares."""
    if rows is None:
        return selected_fields()
    with open(rows) as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def plan(frames, rows=None):
    """The four tiles of each crop of the selected fields, from the committed frame headers."""
    print(*PLAN_FIELDS, sep="\t")
    for r in chosen_fields(rows):
        s, ccd, width = int(r["sector"]), int(r["ccd"]), int(r["width"])
        wcs, _ = read_frame(frames, s, ccd)
        field = f"{ccd}/{r['left']}/{r['bottom']}"
        squares = (("low", r["crop_low"]), ("high", r["crop_high"]), ("field", f"{r['left']}/{r['bottom']}"))
        for role, crop in squares:
            left, bottom = (int(v) for v in crop.split("/"))
            corners = tile_corners(left, bottom, width)
            for i, ((column, row), (ra, dec)) in enumerate(zip(corners, tile_centers(wcs, corners), strict=True)):
                print(s, ccd, field, role, crop, i, column, row, f"{ra:.6f}", f"{dec:.6f}", sep="\t")


def catalogs(frames, out, roles, rows=None):
    """Gaia cone and count of each planned square whose role is listed, centered on the square under its frame
    WCS; responses and receipts land under OUT/queries by the selector's receipt rule."""
    cones = []
    for r in chosen_fields(rows):
        s, ccd, width = int(r["sector"]), int(r["ccd"]), int(r["width"])
        wcs, _ = read_frame(frames, s, ccd)
        squares = (("low", r["crop_low"]), ("high", r["crop_high"]), ("field", f"{r['left']}/{r['bottom']}"))
        for role, square in squares:
            if role not in roles:
                continue
            left, bottom = (int(v) for v in square.split("/"))
            ((ra, dec),) = wcs.all_pix2world([[left - 1 + (width - 1) / 2, bottom - 1 + (width - 1) / 2]], 0)
            cones.append((s, ccd, role, square, f"s{s:04}-{ccd}-{left}-{bottom}", ra, dec))

    def one(cone):
        s, ccd, role, square, name, ra, dec = cone
        count, sha, _ = assemble_cone(out, name, ra, dec)
        return s, ccd, role, square, count, sha

    print("sector", "ccd", "role", "square", "count", "catalog_sha256", sep="\t", flush=True)
    with ThreadPoolExecutor(CONE_WORKERS) as pool:
        for line in pool.map(one, cones):
            print(*line, sep="\t", flush=True)


def catalog_check(out):
    """Repeat the retained target cone of a raw sector directory and compare count and designations."""
    a, b, _, _ = json.loads(Path("coords.json").read_text())
    (out / "queries").mkdir(parents=True, exist_ok=True)
    count, _, _ = assemble_cone(out, "check", a, b)
    retained = int(Path("count.csv").read_text().splitlines()[1])
    with (out / "check-full.csv").open() as f:
        fresh = {row["designation"] for row in csv.DictReader(f)}
    catalog = next(p for p in (Path("full.csv"), Path("gaia.csv")) if p.exists())
    with catalog.open() as f:
        kept = {row["designation"] for row in csv.DictReader(f)}
    print("count", count, "retained", retained, "rows", len(fresh), "same_designations", fresh == kept, sep="\t")
    if count != retained or fresh != kept:
        raise SystemExit("cone does not reproduce the retained catalog")


def _fetch_tile(job):
    """Download one planned tile unless it is present, check its CCD member and corner, and return its row."""
    r, out = job
    query = urllib.parse.urlencode(
        {"ra": r["ra"], "dec": r["dec"], "x": TILE, "y": TILE, "units": "px", "sector": r["sector"]}
    )
    folder = out / r["sector"] / f"{r['ccd']}-{r['crop'].replace('/', '-')}"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"tile{r['tile']}.zip"
    if not path.exists():
        # A tile holds every exposure of the sector, about 1 GB (12 tiles of sector 104 took 18 GB); the volume
        # is shared, so a download stops while the free space is under the floor.
        if shutil.disk_usage(folder).free < MIN_FREE_BYTES:
            raise SystemExit(f"free space under {MIN_FREE_BYTES >> 30} GiB at {folder}; tile {path} not fetched")
        partial = path.with_suffix(".partial")
        # Streamed to disk: eight tiles held in memory would take about 13 GB.
        with urllib.request.urlopen(f"{TESSCUT}?{query}", timeout=900) as response, open(partial, "wb") as f:  # noqa: S310
            shutil.copyfileobj(response, f, 1 << 24)
        os.replace(partial, path)
    with zipfile.ZipFile(path) as z:
        # A cutout that crosses a CCD edge holds one member per CCD it touches.
        pattern = rf"tess-s{int(r['sector']):04}-1-{r['ccd']}_.*_84x84_astrocut\.fits"
        names = [name for name in z.namelist() if re.fullmatch(pattern, name)]
        if len(names) != 1:
            raise ValueError(f"tile members {z.namelist()} hold no single CCD {r['ccd']} cutout")
        with fits.open(z.open(names[0])) as h:
            corner = tile_corner(h[1].header)
    if max(abs(corner[0] - int(r["column"])), abs(corner[1] - int(r["row"]))) > 1:
        raise ValueError(f"tile corner {corner} beyond one pixel of its plan")
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    return r["sector"], f"{r['ccd']}/{r['crop']}", r["tile"], *corner, sha


def fetch(plan_path, out, rows=None):
    """Download the planned tiles; each lands as OUT/SECTOR/CCD-LEFT-BOTTOM/tileI.zip with its sha256 printed in
    plan order."""
    with open(plan_path) as f:
        items = list(csv.DictReader(f, delimiter="\t"))
    jobs = [(r, out) for k, r in enumerate(items, 1) if rows is None or k in rows]
    print("sector", "crop", "tile", "column", "row", "sha256", sep="\t", flush=True)
    with ThreadPoolExecutor(FETCH_WORKERS) as pool:
        for line in pool.map(_fetch_tile, jobs):
            print(*line, sep="\t", flush=True)


def main():
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    if command == "shakedown" and len(sys.argv) == 3:
        shakedown(int(sys.argv[2]))
    elif command == "injection-shakedown" and len(sys.argv) == 5:
        injection_shakedown(int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]))
    elif command == "driver-shakedown" and len(sys.argv) == 4:
        driver_shakedown(int(sys.argv[2]), Path(sys.argv[3]))
    elif command == "field" and len(sys.argv) in (8, 9):
        run_field(
            Path(sys.argv[2]),
            Path(sys.argv[3]),
            int(sys.argv[4]),
            int(sys.argv[5]),
            sys.argv[6],
            [float(v) for v in sys.argv[7].split(",")],
            sys.argv[8] if len(sys.argv) == 9 else None,
        )
    elif command == "crops" and len(sys.argv) in (4, 5):
        crops(Path(sys.argv[2]), Path(sys.argv[3]), (sys.argv[4:] or [None])[0])
    elif command == "field-shakedown" and len(sys.argv) == 3:
        field_shakedown(int(sys.argv[2]))
    elif command == "tiles-check" and len(sys.argv) == 4:
        tiles_check(int(sys.argv[2]), Path(sys.argv[3]))
    elif command == "catalogs" and len(sys.argv) in (5, 6):
        (Path(sys.argv[3]) / "queries").mkdir(parents=True, exist_ok=True)
        catalogs(Path(sys.argv[2]), Path(sys.argv[3]), set(sys.argv[4].split(",")), (sys.argv[5:] or [None])[0])
    elif command == "catalog-check" and len(sys.argv) == 3:
        catalog_check(Path(sys.argv[2]))
    elif command == "plan" and len(sys.argv) in (3, 4):
        plan(Path(sys.argv[2]), (sys.argv[3:] or [None])[0])
    elif command == "path-check" and len(sys.argv) == 4:
        raise SystemExit(0 if path_check(Path(sys.argv[2]), Path(sys.argv[3])) else 1)
    elif command == "horizons" and len(sys.argv) == 4:
        horizons(int(sys.argv[2]), Path(sys.argv[3]))
    elif command == "fetch" and len(sys.argv) in (4, 5):
        rows = {int(v) for v in sys.argv[4].split(",")} if len(sys.argv) == 5 else None
        fetch(Path(sys.argv[2]), Path(sys.argv[3]), rows)
    else:
        raise SystemExit(
            "usage: remote_field_photometry.py shakedown SECTOR | tiles-check SECTOR FRAMES | plan FRAMES [FIELDS]"
            " | fetch PLAN OUT [ROWS] | field-shakedown SECTOR | catalogs FRAMES OUT ROLES [FIELDS] | catalog-check OUT"
            " | injection-shakedown SECTOR OFFSET FLUX | driver-shakedown SECTOR WORKDIR"
            " | field WORKDIR RAW SECTOR CCD LEFT/BOTTOM LEVELS [FIELDS] | crops WORKDIR RAW_ROOT [FIELDS]"
            " | path-check FRAMES RAW_ROOT | horizons SECTOR OUT"
        )


if __name__ == "__main__":
    main()
