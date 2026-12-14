"""Count possible ED138 registration stars from digest-bound catalogs before photometry."""

import hashlib
import sys
import zipfile
from functools import partial
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.table import Table
from astropy.wcs import WCS
from paired_fields import verify_inputs
from sector39 import INPUTS

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "gororoba_quantum"))
import parallel
from tess.astrometry import propagate_catalog_positions
from tess.calibration import registration_counts
from tess.paired import tile_corner


def project(times, *, catalog, wcs):
    prop = propagate_catalog_positions(catalog, times)
    return wcs.all_world2pix(np.c_[prop["ra_epoch"], prop["dec_epoch"]], 0)


def count_variant(variant, *, g, motion, ids, size):
    label, xy, edge, sep = variant
    counts, train, check = registration_counts(xy, g, motion, ids, size, edge=edge, separation=sep)
    return label, *counts, ",".join(train), ",".join(check)


def census(n):
    if n == 39:
        for name, digest in INPUTS.items():
            with Path(name).open("rb") as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                    raise ValueError("sector 39 digest")
        catalog = "gaia.csv"
        files = sorted(k for k in INPUTS if k.endswith(".zip"))
    else:
        catalog = verify_inputs(n)
        files = [f"tile{i}.zip" for i in range(4)]
    corners = []
    for name in files:
        with zipfile.ZipFile(name) as z, z.open(z.namelist()[0]) as stream, fits.open(stream) as h:
            if h[0].header["SECTOR"] != n:
                raise ValueError("wrong sector")
            corners.append(tile_corner(h[1].header))
            if len(corners) == 1:
                w = WCS(h[2].header)
                a = h[1].header
                if (
                    a["TIMEREF"],
                    a["TIMESYS"],
                    a["TIMEPIXR"],
                    a["BJDREFI"],
                    a["BJDREFF"],
                    a["TIMEUNIT"],
                    a["TUNIT2"],
                ) != ("SOLARSYSTEM", "TDB", 0.5, 2457000, 0, "d", "d"):
                    raise ValueError("unknown clock")
                d = h[1].data
                good = (d["QUALITY"] == 0) & np.isfinite(d["TIME"])
                t = d["TIME"][good] - d["TIMECORR"][good]
                if not len(t) or not np.isfinite(t).all() or not (np.diff(t) > 0).all():
                    raise ValueError("invalid exposure times")
    size = 108 if n == 93 else 140
    crop = (np.ptp(corners, axis=0) + 84 - size) // 2
    if n == 93:
        crop[1] = 4
    origin = np.min(corners, axis=0) + crop
    w.wcs.crpix += corners[0] - origin
    cat = Table.read(catalog, format="ascii.csv")
    mag = np.ma.asarray(cat["phot_g_mean_mag"], dtype=float).filled(np.inf)
    cat = cat[mag <= 14]
    g = np.array(cat["phot_g_mean_mag"])
    motion = np.column_stack([np.ma.asarray(cat[k], dtype=float).filled(np.nan) for k in ("pmra", "pmdec")])
    ids = [str(x).removeprefix("Gaia DR3 ") for x in cat["designation"]]
    median, midpoint = parallel.ordered_map(
        partial(project, catalog=cat, wcs=w), [t, [(t[0] + t[-1]) / 2]], min_items=1
    )
    variants = [("center", median, 4, 4), ("physical", median, 3.5, 4), ("relaxed", midpoint, 3.5, 3.99)]
    worker = partial(count_variant, g=g, motion=motion, ids=ids, size=size)
    for row in parallel.ordered_map(worker, variants, min_items=1):
        print(n, *origin, size, *row, sep="\t", flush=True)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("sector", type=int, choices=(12, 39, 66, 93, 104))
    census(parser.parse_args().sector)
