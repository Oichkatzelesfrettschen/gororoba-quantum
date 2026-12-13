"""Offline sector 39 replication on four Tesscut tiles, Gaia DR3 and Horizons.

Run in the raw input directory. Read only known input bytes and print results.
The stock comparison needs the reference environment separately.
"""

import datetime as dt
import hashlib
import json
import sys
import zipfile
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.table import Table
from astropy.time import Time
from astropy.utils import iers
from astropy.wcs import WCS
from scipy.ndimage import binary_dilation

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "gororoba_quantum"))
from tess.effective_psf import get_psf
from tess.path_photometry import contrasts, track_amplitudes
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


def photometry(t, w, mask, residual, parameters, col, *, matched=False):
    iers.conf.auto_download = False
    h = json.loads(Path("ephem.json").read_text())["result"].split("$$SOE")[1].split("$$EOE")[0]
    path = [r.split(",") for r in h.strip().splitlines()]
    times = Time([dt.datetime.strptime(r[0].strip(), "%Y-%b-%d %H:%M") for r in path], scale="utc").tdb.jd - 2457000
    sky = np.array([[float(r[col]), float(r[col + 1])] for r in path])

    offsets = np.r_[0.0, np.linspace(-48, -8, 42), np.linspace(8, 48, 42)]
    for tag, rows in track_amplitudes(t, w, mask, residual, parameters, times, sky, offsets, matched=matched):
        for estimator, amps, counts, n, center, sigma in contrasts(rows):
            print(col, estimator, tag, counts[0], n, amps[0], center, sigma, (amps[0] - center) / sigma)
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
