"""Replay paired ED138 fields with an optional detector-bounded support refit."""

import argparse
import csv
import datetime as dt
import hashlib
import json
import sys
from itertools import islice
from pathlib import Path

import numpy as np
from astropy import units as u
from astropy.coordinates import SkyCoord
from astropy.table import Table
from astropy.time import Time
from astropy.utils import iers

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "gororoba_quantum"))
from tess.effective_psf import get_psf
from tess.field_reader import read_field
from tess.paired import paired_contrast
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


def prepare(n, size=140):
    _, _, cam, ccd = json.loads(Path("coords.json").read_text())
    return read_field(
        [Path(f"tile{i}.zip") for i in range(4)],
        n,
        cam,
        ccd,
        size=size,
        row_offset=4 if n == 93 and size == 108 else None,
    )


def read_source(n, size):
    file = verify_inputs(n)
    field = prepare(n, size)
    if field is None:
        print(n, "excluded: detector pixels outside science area")
        return
    data, w = field
    a, b, cam, ccd = json.loads(Path("coords.json").read_text())
    times, pos = ephemeris(n)
    uxy = w.all_world2pix(pos[(times >= data["time"].min() - 0.05) & (times <= data["time"].max() + 0.05)], 0)
    require(len(uxy) > 0 and np.isfinite(uxy).all(), "missing track coverage")
    print("trajectory", uxy.min(0), uxy.max(0))
    require(np.all((uxy > 5) & (uxy < size - 6)), "invalid data or fit support")
    corners = w.all_pix2world([[-5, -5], [size + 4, size + 4], [-5, size + 4], [size + 4, -5]], 0)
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
    return src, times, pos


def ephemeris(n):
    rows = [
        r.split(",")
        for r in json.loads(Path("ephem.json").read_text())["result"]
        .split("$$SOE")[1]
        .split("$$EOE")[0]
        .strip()
        .splitlines()
    ]
    times = Time([dt.datetime.strptime(r[0].strip(), "%Y-%b-%d %H:%M") for r in rows], scale="utc").tdb.jd - 2457000
    if n == 39:
        return times, np.array([[float(r[3]), float(r[4])] for r in rows])
    sky = SkyCoord([r[3] for r in rows], [r[4] for r in rows], unit=(u.hourangle, u.deg))
    pos = np.c_[sky.ra.deg, sky.dec.deg]
    return times, pos


def run(n, *, refit=False):
    size = 108 if refit and n == 93 else 140
    if n == 39 and refit:
        from sector39 import load_source

        src = load_source()
        times, pos = ephemeris(n)
    else:
        source = read_source(n, size)
        if source is None:
            if refit:
                raise ValueError("refit exceeds science pixels")
            return
        src, times, pos = source
    w = src.wcs
    matrix, _, over, *_ = get_psf(src, factor=2, psf_size=11, edge_compression=1e-4)
    params = fit_cube(matrix, src, over, power=1.4, reject_flagged=True)
    res, failed = subtract_star_model(src.flux, matrix, params, src.size)
    require(not failed.any() and np.isfinite(params).all() and np.isfinite(res).all(), "invalid data or fit support")

    offsets = np.r_[0.0, np.linspace(-48, -8, 42), np.linspace(8, 48, 42)]

    for partial_support in (False, True) if refit else (False,):
        tracks = islice(
            track_amplitudes(
                src.time,
                w,
                src.pixel_mask,
                res,
                params,
                times,
                pos,
                offsets,
                matched=True,
                allow_partial=partial_support,
            ),
            2,
        )
        for expected, (tag, values) in zip(("forward", "reverse"), tracks, strict=True):
            require(tag == expected, "unexpected path order")
            counts, means, score = paired_contrast(values)
            if refit:
                print("support", "partial" if partial_support else "full", "target", np.isfinite(values[0]).sum())
                keep = np.isfinite(means)
                both = keep & keep[::-1]
                matched_rows = np.vstack([values[0], values[1:][both]])
                symmetric = paired_contrast(matched_rows)[2] if both.sum() >= 40 else None
                print("sides", keep[:42].sum(), keep[42:].sum(), "symmetric", both.sum(), symmetric)
            print(n, tag, "score", score, "usable", np.isfinite(means).sum())
            for off, count, mean in zip(offsets[1:], counts, means, strict=True):
                print(n, tag, off, count, mean)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--refit", type=int, choices=(12, 39, 66, 93, 104))
    args = parser.parse_args()
    if args.refit is None:
        run(int(Path.cwd().name))
    else:
        run(args.refit, refit=True)
