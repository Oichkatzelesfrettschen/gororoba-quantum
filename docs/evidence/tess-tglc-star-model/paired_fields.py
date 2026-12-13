"""Replay the four ED138 fields from a directory named by its sector number."""

import csv
import datetime as dt
import hashlib
import json
import sys
import zipfile
from itertools import islice
from pathlib import Path

import numpy as np
from astropy import units as u
from astropy.coordinates import SkyCoord
from astropy.io import fits
from astropy.table import Table
from astropy.time import Time
from astropy.utils import iers
from astropy.wcs import WCS
from scipy.ndimage import binary_dilation

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "gororoba_quantum"))
from tess.effective_psf import get_psf
from tess.paired import on_science_pixels, paired_contrast, tile_corner
from tess.path_photometry import track_amplitudes
from tess.star_source import source_from_arrays
from tess.star_subtract import fit_cube, subtract_star_model

iers.conf.auto_download = False


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def verify_inputs(n):
    root = Path.cwd()
    path = Path(__file__).with_name("tess-paired-inputs.tsv")
    require(
        hashlib.sha256(path.read_bytes()).hexdigest()
        == "bf7bec0c8490cacf25407af1d3ed147f1f8a84655f95f9426bae7c6a3116a74c",
        "changed manifest",
    )
    with path.open() as stream:
        records = [r for r in csv.DictReader(stream, delimiter="\t") if int(r["sector"]) == n]
    expected = {"coords.json", "ephem.json", "count.csv", "tile0.zip", "tile1.zip", "tile2.zip", "tile3.zip"}
    cats = {r["item"] for r in records} & {"gaia.csv", "full.csv"}
    require(
        len(records) == 8 and len(cats) == 1 and {r["item"] for r in records} == expected | cats,
        "invalid sector or inputs",
    )
    for r in records:
        item = (root / r["item"]).resolve(strict=True)
        require(item.parent == root and item.is_file(), "unexpected input path")
        with item.open("rb") as stream:
            require(hashlib.file_digest(stream, "sha256").hexdigest() == r["sha256"], "unexpected " + item.name)
    return Path(cats.pop())


def prepare(n):
    a, b, cam, ccd = json.loads(Path("coords.json").read_text())
    origin = []
    for i in range(4):
        with zipfile.ZipFile(f"tile{i}.zip") as z, fits.open(z.open(z.namelist()[0])) as h:
            require(
                [h[0].header[k] for k in ("SECTOR", "CAMERA", "CCD")] == [n, cam, ccd], "invalid data or fit support"
            )
            origin.append(tile_corner(h[1].header))
    offsets = np.array(origin) - np.min(origin, axis=0)
    width, height = offsets.max(0) + 84
    require(min(width, height) >= 140, "invalid data or fit support")
    x0, y0 = (width - 140) // 2, (height - 140) // 2
    bottom = np.min(origin, axis=0)[1] + y0
    left = np.min(origin, axis=0)[0] + x0
    if not on_science_pixels(int(left), int(bottom), 140):
        return None
    cover = np.zeros((height, width), bool)
    for j, (x, y) in enumerate(offsets):
        with zipfile.ZipFile(f"tile{j}.zip") as z, fits.open(z.open(z.namelist()[0])) as h:
            d = h[1].data
            if j == 0:
                w = WCS(h[2].header)
                w.wcs.crpix += [x - x0, y - y0]
                t = d["TIME"].copy()
                quality = d["QUALITY"].copy()
                cad = d["CADENCENO"].copy()
                cube = np.full((len(t), height, width), np.nan, np.float32)
            require(
                np.array_equal(t, d["TIME"], equal_nan=True)
                and np.array_equal(quality, d["QUALITY"])
                and np.array_equal(cad, d["CADENCENO"]),
                "invalid data or fit support",
            )
            tile = cube[:, y : y + 84, x : x + 84]
            mask = cover[y : y + 84, x : x + 84]
            require(np.array_equal(tile[:, mask], d["FLUX"][:, mask], equal_nan=True), "invalid tile alignment")
            tile[:] = d["FLUX"]
            mask[:] = True
    require(cover[y0 : y0 + 140, x0 : x0 + 140].all() and w.has_celestial, "invalid data or fit support")
    cube = cube[:, y0 : y0 + 140, x0 : x0 + 140]
    ok = (quality == 0) & np.isfinite(t)
    median = np.nanmedian(cube[ok])
    require(median > 0, "nonpositive flux median")
    edges = np.floor((t - t[ok][0]) * 8)
    times = []
    images = []
    masks = []
    for i in np.unique(edges[ok]):
        g = (edges == i) & ok
        images.append(cube[g].mean(0))
        times.append(t[g].mean())
        masks.append((cube[g] >= 80000).any(0))
    print("support", len(t), ok.sum(), len(times), median, origin)
    mask = binary_dilation(np.array(masks), structure=np.ones((1, 15, 1)))
    require(np.isfinite(images).all() and not np.all(np.asarray(images) == 0, axis=0).any(), "invalid detector support")
    return dict(time=np.asarray(times), flux=np.asarray(images), mask=mask), w


def run(n):
    file = verify_inputs(n)
    field = prepare(n)
    if field is None:
        print(n, "excluded: detector pixels outside science area")
        return
    data, w = field
    a, b, cam, ccd = json.loads(Path("coords.json").read_text())
    rows = [
        r.split(",")
        for r in json.loads(Path("ephem.json").read_text())["result"]
        .split("$$SOE")[1]
        .split("$$EOE")[0]
        .strip()
        .splitlines()
    ]
    times = Time([dt.datetime.strptime(r[0].strip(), "%Y-%b-%d %H:%M") for r in rows], scale="utc").tdb.jd - 2457000
    sky = SkyCoord([r[3] for r in rows], [r[4] for r in rows], unit=(u.hourangle, u.deg))
    pos = np.c_[sky.ra.deg, sky.dec.deg]
    uxy = w.all_world2pix(pos[(times >= data["time"].min() - 0.05) & (times <= data["time"].max() + 0.05)], 0)
    require(len(uxy) > 0 and np.isfinite(uxy).all(), "missing track coverage")
    print("trajectory", uxy.min(0), uxy.max(0))
    require(np.all((uxy > 5) & (uxy < 134)), "invalid data or fit support")
    corners = w.all_pix2world([[-5, -5], [144, 144], [-5, 144], [144, -5]], 0)
    require(
        SkyCoord(a, b, unit="deg").separation(SkyCoord(corners, unit="deg")).deg.max() < 0.67,
        "invalid data or fit support",
    )
    catalog_count = int(Path("count.csv").read_text().splitlines()[1])
    cat = Table.read(file, format="ascii.csv")
    cat.rename_column("designation", "DESIGNATION")
    require(len(cat) == catalog_count == len(set(cat["DESIGNATION"])), "invalid data or fit support")
    print("catalog", len(cat))
    src = source_from_arrays(cat, data["flux"], data["time"], np.zeros(len(data["time"]), int), w, n)
    src.pixel_mask = data["mask"]
    require(np.isfinite(src.gaia["tess_flux_ratio"]).all(), "invalid data or fit support")
    print("stars", len(src.gaia))
    matrix, _, over, *_ = get_psf(src, factor=2, psf_size=11, edge_compression=1e-4)
    params = fit_cube(matrix, src, over, power=1.4, reject_flagged=True)
    res, failed = subtract_star_model(src.flux, matrix, params, src.size)
    require(not failed.any() and np.isfinite(params).all() and np.isfinite(res).all(), "invalid data or fit support")

    offsets = np.r_[0.0, np.linspace(-48, -8, 42), np.linspace(8, 48, 42)]

    tracks = islice(track_amplitudes(src.time, w, src.pixel_mask, res, params, times, pos, offsets, matched=True), 2)
    for expected, (tag, values) in zip(("forward", "reverse"), tracks, strict=True):
        require(tag == expected, "unexpected path order")
        counts, means, score = paired_contrast(values)
        print(n, tag, "score", score, "usable", np.isfinite(means).sum())
        for off, count, mean in zip(offsets[1:], counts, means, strict=True):
            print(n, tag, off, count, mean)


if __name__ == "__main__":
    run(int(Path.cwd().name))
