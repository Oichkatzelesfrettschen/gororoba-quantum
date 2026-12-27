"""The brightness of a body in the Pan-STARRS1 stack, each exposure scaled by what its stars read.

    ps1_star_calibration.py WORK BODY HOME OUT

HOME is the table of numerators and weights that the stack writes for its exposures. The stacks assume one round
Gaussian a filter. A star wider than it reads faint, and an injected body, made with the same Gaussian, cannot show
that. Exposure i reads q_i of the true flux, by its stars of 15.5 to 20.3 mag alone within 7 arcsec, and the flux is
sum(top q) / sum(weight q^2).
"""

from __future__ import annotations

import csv
import io
import math
import sys
import urllib.parse
import warnings
from pathlib import Path

import numpy as np
import po175_ps1_stack as ps1
from astropy.wcs import WCS

CATALOG = "https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv"
BRIGHT, FAINT, EXTENDED, ALONE, EDGE = 15.5, 20.3, 0.08, 28.0, 30
RADIUS, PRIOR = 1.6, 3.0


def stars(ra, dec):
    columns = ["raMean", "decMean", *(f"{b}Mean{k}Mag" for b in ps1.FILTERS for k in ("PSF", "Kron"))]
    query = {"ra": ra, "dec": dec, "radius": RADIUS / 60, "nDetections.gte": 8, "pagesize": 5000}
    query["columns"] = f"[{','.join(columns)}]"
    rows = list(csv.DictReader(io.StringIO(ps1.get(f"{CATALOG}?{urllib.parse.urlencode(query)}").decode())))
    return {c: np.array([float(r[c]) if r[c] else np.nan for r in rows]) for c in columns}


def matched(image, psf):
    """Flux of a point source at each pixel, by the filter of the stacks."""
    return ps1.fftconvolve(image, psf, mode="same") / (psf**2).sum()


def losses(store, row, table):
    """Measured less catalog magnitude of each star, read as the stack reads its track."""
    warp, deep = (ps1.read_image(store / name) for _, name in ps1.cutouts(row))
    data, header = warp
    band, psf = row["filter"], ps1.gaussian(ps1.FILTERS[row["filter"]][0])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        wcs = WCS(header)
        x, y = wcs.all_world2pix(table["raMean"], table["decMean"], 0)
    level, scatter = ps1.noise(deep[0])
    smooth = ps1.fftconvolve(np.nan_to_num(deep[0] - level), psf, mode="same")
    sky = ps1.noise(np.where(smooth > ps1.STATIC * scatter * math.sqrt((psf**2).sum()), np.nan, data))[0]
    filtered = matched(np.where(np.isfinite(data), data - sky, 0.0), psf)
    size, kron = table[f"{band}MeanPSFMag"], table[f"{band}MeanKronMag"]
    on = (size > BRIGHT) & (size < FAINT) & (np.abs(size - kron) < EXTENDED)
    on &= (x > EDGE) & (x < data.shape[1] - EDGE) & (y > EDGE) & (y < data.shape[0] - EDGE)
    ra, dec = float(row["ra"]), float(row["dec"])
    shrink, out = math.cos(math.radians(dec)), []
    for k in np.flatnonzero(on):
        i, j = round(float(y[k])), round(float(x[k]))
        near = np.sort(np.hypot(x - x[k], y - y[k]))
        if (len(near) > 1 and near[1] < ALONE) or not np.isfinite(data[i - 4 : i + 5, j - 4 : j + 5]).all():
            continue
        # the stack rounds its track to a grid of STEP arcsec about the exposure's place
        east = round((table["raMean"][k] - ra) * shrink * 3600 / ps1.STEP) * ps1.STEP
        north = round((table["decMean"][k] - dec) * 3600 / ps1.STEP) * ps1.STEP
        px, py = wcs.all_world2pix(ra + east / 3600 / shrink, dec + north / 3600, 0)
        flux = float(ps1.map_coordinates(filtered, [[py], [px]], order=1)[0])
        if flux > 0 and abs(loss := ps1.zero_point(header) - 2.5 * math.log10(flux) - size[k]) < 2:
            out.append(loss)
    return out


def shrunk(found):
    """The loss of each exposure, its own stars' median drawn to the median of the exposures by PRIOR stars."""
    pool = float(np.median([np.median(f) for f in found if f]))
    return [(len(f) * float(np.median(f)) + PRIOR * pool) / (len(f) + PRIOR) if f else pool for f in found]


def pool_error(found):
    """Standard error of the filter's loss, magnitudes, from the scatter of its exposures' medians."""
    medians = [np.median(f) for f in found if f]
    return 1.25 * float(np.std(medians, ddof=1)) / math.sqrt(len(medians)) if len(medians) > 1 else math.nan


def scaled(top, weight, loss):
    """Flux and its error when exposure i reads 10^(-0.4 loss_i) of the true flux."""
    q = 10.0 ** (-0.4 * np.asarray(loss))
    total = (np.asarray(weight) * q**2).sum()
    return float((np.asarray(top) * q).sum() / total), float(total**-0.5)


def main(work, body, home, out):
    with home.open() as f:
        rows = [r for r in csv.DictReader(f, delimiter="\t") if float(r["weight"]) > 0]
    places = {r["image"]: r for r in ps1.load_rows(work, body)}
    spread = float(rows[0]["spread"])
    found = [
        losses(work / "cutouts", r, stars(float(r["ra"]), float(r["dec"]))) for r in (places[h["image"]] for h in rows)
    ]
    lines, sizes, errors = ["image\tfilter\tstars\tloss_mag\ttop\tweight"], {}, {}
    print("filter\texposures\tstars\tas_read\tcalibrated\terror")
    for band, (_, color) in ps1.FILTERS.items():
        on = [i for i, r in enumerate(rows) if r["filter"] == band]
        if not any(found[i] for i in on):
            continue
        loss = shrunk([found[i] for i in on])
        top, weight = (np.array([float(rows[i][k]) for i in on]) for k in ("top", "weight"))
        flux, error = scaled(top, weight, loss)
        read, sizes[band] = (22.5 + color - 2.5 * math.log10(f) for f in (top.sum() / weight.sum(), flux))
        errors[band] = error = math.hypot(1.0857 * spread * error / flux, pool_error([found[i] for i in on]))
        print(f"{band}\t{len(on)}\t{sum(len(found[i]) for i in on)}\t{read:.2f}\t{sizes[band]:.2f}\t{error:.2f}")
        for i, c in zip(on, loss, strict=True):
            lines.append(f"{rows[i]['image']}\t{band}\t{len(found[i])}\t{c:.3f}\t{rows[i]['top']}\t{rows[i]['weight']}")
    print(f"g - r\t{sizes['g'] - sizes['r']:.2f}\t+-\t{math.hypot(errors['g'], errors['r']):.2f}")
    print(f"errors: the spread of S over the null offsets, {spread:.2f}, and the scatter of the exposures' star losses")
    out.write_text("\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])))
