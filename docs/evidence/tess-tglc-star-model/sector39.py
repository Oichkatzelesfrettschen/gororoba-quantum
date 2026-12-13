"""Offline sector 39 replication on four Tesscut tiles, Gaia DR3 and Horizons.

Run in the raw input directory. Read only known input bytes and print results.
The stock comparison needs the reference environment separately.
"""

import datetime as dt
import hashlib
import json
import sys
import warnings
import zipfile
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.table import Table
from astropy.time import Time
from astropy.utils import iers
from astropy.wcs import WCS
from scipy.ndimage import binary_dilation, map_coordinates

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "gororoba_quantum"))
from tess.effective_psf import get_psf
from tess.star_source import source_from_arrays
from tess.star_subtract import fit_cube, subtract_star_model

INPUTS = {
    "266.57919069.zip": "704399a71f7b9ec6b424dd9624bcfdf51f8eb7a2dd59644070c802906fcaf628",
    "266.58753071.zip": "a3799d3e7b79fb4a3b04fd75ae26413194f1ab387b7078a4f01053b969096220",
    "267.07001513.zip": "f557510d208b297ced37ff2f3ef67f3dcbbb9f7dffa5b06a2ede8f9e418d9384",
    "267.08135735.zip": "0415b332ee637e7ebb1c06a6fafcf40f8388a2b381ff726695ac13974d11eb75",
    "gaia.csv": "aff4fd3ea4b8478b93f4d4ffaa5c47c8c1a8f6d45abba631d8a006cb2af75203",
    "ephem.json": "d8a3554db08dc467c5fcc910a850494a15a2f57f294ebd8bdbb0bcebf7f0a764",
}


def load_source():
    for name, digest in INPUTS.items():
        with open(name, "rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                raise ValueError(f"unexpected input digest for {name}")
    files = sorted(k for k in INPUTS if k.endswith(".zip"))
    if len(files) != 4:
        raise ValueError("sector 39 input or support check failed")
    for j, name in enumerate(files):
        with zipfile.ZipFile(name) as z, fits.open(z.open(z.namelist()[0])) as h:
            if not (h[0].header["CAMERA"] == 1 and h[0].header["CCD"] == 2):
                raise ValueError("sector 39 input or support check failed")
            d = h[1].data
            x, y = [int(h[1].header[f"{a}CRV5P"]) - b for a, b in [(1, 1259), (2, 1491)]]
            print(name, x, y, d["FLUX"].shape, np.nanmedian(d["FLUX_BKG"][0]))
            if j == 0:
                cube = np.full((len(d), 146, 146), np.nan, np.float32)
                w = WCS(h[2].header)
                w.wcs.crpix += [x - 3, y - 3]
                time = d["TIME"].copy()
                quality = d["QUALITY"].copy()
                cadence = d["CADENCENO"].copy()
            if not (np.array_equal(d["CADENCENO"], cadence) and np.array_equal(d["QUALITY"], quality)):
                raise ValueError("sector 39 input or support check failed")
            if not np.array_equal(time, d["TIME"], equal_nan=True):
                raise ValueError("inconsistent tile times")
            tile = cube[:, y : y + 84, x : x + 84]
            overlap = np.isfinite(tile)
            if not (np.array_equal(tile[overlap], d["FLUX"][overlap], equal_nan=True)):
                raise ValueError("sector 39 input or support check failed")
            tile[:] = d["FLUX"]
    cube = cube[:, 3:-3, 3:-3]
    ok = (quality == 0) & np.isfinite(time)
    print("raw", np.nanmin(cube[ok]), np.nanmedian(cube[ok]), np.nanmax(cube[ok]), ok.sum())
    if not (np.nanmedian(cube[ok]) > 0):
        raise ValueError("sector 39 input or support check failed")
    edges = np.floor((time - time[ok][0]) * 8)
    times = []
    images = []
    masks = []
    for i in np.unique(edges[ok]):
        g = (edges == i) & ok
        images.append(cube[g].mean(0))
        times.append(time[g].mean())
        masks.append((cube[g] >= 80000).any(0))

    mask = binary_dilation(np.array(masks), structure=np.ones((1, 15, 1)))
    print("bins", len(times), "bleed", mask.sum(), "saturation", np.sum(masks))
    cat = Table.read("gaia.csv", format="ascii.csv")
    cat.rename_column("designation", "DESIGNATION")
    if len(cat) != 480434:
        raise ValueError("sector 39 input or support check failed")
    src = source_from_arrays(cat, np.array(images), np.array(times), np.zeros(len(times), int), w, 39)
    src.pixel_mask = mask
    color = src.gaia["phot_bp_mean_mag"] - src.gaia["phot_rp_mean_mag"]
    print("BP-RP", np.nanmin(color), np.nanmax(color), np.isfinite(color).sum())
    print(
        "sources",
        len(src.gaia),
        "flux",
        np.isfinite(src.gaia["tess_flux_ratio"]).sum(),
        np.nanmin(src.gaia["tess_mag"]),
        np.nanmax(src.gaia["tess_mag"]),
    )
    if not np.isfinite(src.gaia["tess_flux_ratio"]).all():
        raise ValueError("sector 39 input or support check failed")
    return src


def matched_patch(a, t, index, path, i, j):
    """Subtract a local median with the same exclusion tube on every trial path."""
    dtimes = t - t[index]
    use = (abs(dtimes) >= 1.5) & (abs(dtimes) <= 3)
    left = dtimes[use] < 0
    if not left.any() or left.all():
        return None
    yy, xx = np.indices((11, 11))
    positions = path[use]
    around = a[use, j - 5 : j + 6, i - 5 : i + 6]
    around[(xx + i - 5 - positions[:, 0, None, None]) ** 2 + (yy + j - 5 - positions[:, 1, None, None]) ** 2 <= 9] = (
        np.nan
    )
    if not np.isfinite(around[left]).any(0).all() or not np.isfinite(around[~left]).any(0).all():
        return None
    return a[index, j - 5 : j + 6, i - 5 : i + 6] - np.nanmedian(around, axis=0)


def photometry(t, w, mask, residual, parameters, col, *, matched=False):
    iers.conf.auto_download = False
    h = json.loads(Path("ephem.json").read_text())["result"].split("$$SOE")[1].split("$$EOE")[0]
    path = [r.split(",") for r in h.strip().splitlines()]
    times = Time([dt.datetime.strptime(r[0].strip(), "%Y-%b-%d %H:%M") for r in path], scale="utc").tdb.jd - 2457000
    sky = np.array([[float(r[col]), float(r[col + 1])] for r in path])

    if not (times.min() <= t.min() and times.max() >= t.max()):
        raise ValueError("sector 39 input or support check failed")
    xy = w.all_world2pix(np.stack([np.interp(t, times, col) for col in sky.T], 1), 0)
    rev = w.all_world2pix(np.stack([np.interp(t[0] + t[-1] - t, times, axis) for axis in sky.T], 1), 0)
    if not (np.all(np.diff(times) > 0) and np.all(np.diff(t) > 0) and np.isfinite([xy, rev]).all()):
        raise ValueError("invalid ephemeris or WCS projection")
    if not np.isfinite(parameters).all() or len(parameters) != len(t):
        raise ValueError("failed fit in accepted bin")
    print("track", col, xy[[0, -1]], len(t))
    along = xy[-1] - xy[0]
    if np.linalg.norm(along) == 0:
        raise ValueError("stationary track")
    normal = np.array([-along[1], along[0]]) / np.linalg.norm(along)
    offsets = np.r_[0.0, np.linspace(-48, -8, 42), np.linspace(8, 48, 42)]
    a = residual.astype(float)
    a[mask] = np.nan
    grid = np.nanmedian(parameters[:, :529], axis=0).reshape(23, 23)
    y, x = np.indices((140, 140))
    bg = a.copy()
    for frame, (u, v) in zip(bg, xy, strict=True):
        frame[(x - u) ** 2 + (y - v) ** 2 <= 9] = np.nan

    clean = np.full_like(a, np.nan)
    for j, time in enumerate(t):
        dtimes = t - time
        b = (abs(dtimes) >= 1.5) & (abs(dtimes) <= 3)
        if not (np.any(b & (dtimes < 0)) and np.any(b & (dtimes > 0))):
            continue
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", message="All-NaN slice encountered")
            median = np.nanmedian(bg[b], axis=0)
        valid = np.isfinite(bg[b & (dtimes < 0)]).any(0) & np.isfinite(bg[b & (dtimes > 0)]).any(0)
        clean[j, valid] = a[j, valid] - median[valid]
    for tag, curve in [("forward", xy), ("reverse", rev), ("row_reverse", xy[::-1])]:
        means, medians = [], []
        counts = []
        for off in offsets:
            values = []
            pathxy = curve + off * normal
            for index, (u, v) in enumerate(pathxy):
                i, j = round(u), round(v)
                if not (5 <= i < 135 and 5 <= j < 135):
                    continue
                patch = (
                    matched_patch(a, t, index, pathxy, i, j) if matched else clean[index, j - 5 : j + 6, i - 5 : i + 6]
                )
                if patch is None or not np.isfinite(patch).all():
                    continue
                yy, xx = np.indices((11, 11))
                kernel = map_coordinates(grid, [11 + 2 * (yy + j - 5 - v), 11 + 2 * (xx + i - 5 - u)], order=1)
                kernel -= kernel.mean()
                norm = np.sum(kernel**2)
                if not np.isfinite(norm) or norm <= 0:
                    raise ValueError("degenerate ePSF")
                values.append(np.sum(kernel * patch) / norm)
            counts.append(len(values))
            medians.append(np.median(values) if len(values) >= 50 else np.nan)
            means.append(np.mean(values) if len(values) >= 50 else np.nan)
        for estimator, amps in [("mean", means), ("median", medians)]:
            controls = np.array(amps[1:])
            controls = controls[np.isfinite(controls)]
            if not (len(controls) >= 40 and np.isfinite(amps[0])):
                raise ValueError("sector 39 input or support check failed")
            center = np.median(controls)
            sigma = 1.4826 * np.median(abs(controls - center))
            if not (sigma > 0):
                raise ValueError("sector 39 input or support check failed")
            print(col, estimator, tag, counts[0], len(controls), amps[0], center, sigma, (amps[0] - center) / sigma)
            for shift, count, value in zip(offsets, counts, amps, strict=True):
                print(col, estimator, tag, shift, count, value)


def main():
    src = load_source()
    matrix, _, over, *_ = get_psf(src, factor=2, psf_size=11, edge_compression=1e-4)
    parameters = fit_cube(matrix, src, over, power=1.4, reject_flagged=True)
    residual, failed = subtract_star_model(src.flux, matrix, parameters, src.size)
    if failed.any():
        raise ValueError("rank failure in accepted bin")
    for matched in (False, True):
        print("matched path cleaning", matched)
        for col in (5, 3):
            photometry(src.time, src.wcs, src.pixel_mask, residual, parameters, col, matched=matched)


if __name__ == "__main__":
    main()
