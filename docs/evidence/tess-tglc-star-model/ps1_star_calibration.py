"""What the matched filter of the Pan-STARRS1 stacks reads for catalog stars, filter by filter.

    ps1_star_calibration.py WORK BODY

The stacks assume one round Gaussian a filter. A star wider than it reads faint, and an injected body, made with the
same Gaussian, cannot show that. The stars of each cutout, of 15.5 to 20.3 mag and alone within 7 arcsec, give the
correction.
"""

from __future__ import annotations

import collections
import csv
import io
import math
import sys
import urllib.parse
import warnings
from pathlib import Path

import numpy as np
import po175_ps1_stack as ps1
import sep
from astropy.wcs import WCS

CATALOG = "https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv"
BRIGHT, FAINT, EXTENDED, ALONE, EDGE = 15.5, 20.3, 0.08, 28.0, 30


def stars(ra, dec):
    columns = ["raMean", "decMean", *(f"{b}Mean{k}Mag" for b in ps1.FILTERS for k in ("PSF", "Kron"))]
    query = {"ra": ra, "dec": dec, "radius": 2.6 / 60, "nDetections.gte": 8, "pagesize": 5000}
    query["columns"] = f"[{','.join(columns)}]"
    rows = list(csv.DictReader(io.StringIO(ps1.get(f"{CATALOG}?{urllib.parse.urlencode(query)}").decode())))
    return {c: np.array([float(r[c]) if r[c] else np.nan for r in rows]) for c in columns}


def matched(image, psf):
    """Flux of a point source at each pixel, by the filter of the stacks."""
    return ps1.fftconvolve(image, psf, mode="same") / (psf**2).sum()


def measure(path, row, table):
    """Catalog less measured magnitude of each star: by the matched filter and in a 3 arcsec aperture."""
    data, header = ps1.read_image(path)
    if not np.isfinite(data).any():
        return []
    band = row["filter"]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        x, y = WCS(header).all_world2pix(table["raMean"], table["decMean"], 0)
    size, kron = table[f"{band}MeanPSFMag"], table[f"{band}MeanKronMag"]
    on = (size > BRIGHT) & (size < FAINT) & (np.abs(size - kron) < EXTENDED)
    on &= (x > EDGE) & (x < data.shape[1] - EDGE) & (y > EDGE) & (y < data.shape[0] - EDGE)
    image = np.where(np.isfinite(data), data, np.nanmedian(data))
    filtered = matched(image - np.nanmedian(image), ps1.gaussian(ps1.FILTERS[band][0]))
    zero, out = ps1.zero_point(header), []
    for a, b, m in zip(x[on], y[on], size[on], strict=True):
        near = np.sort(np.hypot(x - a, y - b))
        i, j = int(round(b)), int(round(a))
        if (len(near) > 1 and near[1] < ALONE) or not np.isfinite(data[i - 4 : i + 5, j - 4 : j + 5]).all():
            continue
        point = float(ps1.map_coordinates(filtered, [[b], [a]], order=3)[0])
        whole = float(sep.sum_circle(image, [a], [b], 12.0, bkgann=(16.0, 24.0))[0][0])
        if min(point, whole) > 0:
            pair = [m - (zero - 2.5 * math.log10(f)) for f in (point, whole)]
            if abs(pair[0]) < 2:
                out.append(pair)
    return out


def main(work, body):
    tables, found = {}, collections.defaultdict(list)
    for row in ps1.load_rows(work, body):
        path = work / "cutouts" / ps1.cutouts(row)[0][1]
        if not path.exists():
            continue
        ra, dec = float(row["ra"]), float(row["dec"])
        key = round(ra * 20), round(dec * 20)
        if key not in tables:
            tables[key] = stars(ra, dec)
        if tables[key]["raMean"].size and (pairs := measure(path, row, tables[key])):
            found[row["filter"]].append(np.median(pairs, 0))
    print("filter\texposures\tmatched_filter\terror\taperture\terror")
    for band in ps1.FILTERS:
        if len(values := np.array(found[band])) > 1:
            middle, error = np.median(values, 0), 1.25 * values.std(0) / math.sqrt(len(values))
            print(f"{band}\t{len(values)}\t{middle[0]:.3f}\t{error[0]:.3f}\t{middle[1]:.3f}\t{error[1]:.3f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1]), sys.argv[2]))
