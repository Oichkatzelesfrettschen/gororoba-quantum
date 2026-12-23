"""Compare the largest maxima of the joint fit with the light curves of their pixels and with listed variable stars.

Usage: python vet_maxima.py BINNED STAGE2 VSX_TSV GAIA_TSV TABLES OUT

Two tests per maximum of the masked joint fit (one scale per core). Power: the largest u'Gu / (n - 1) within REACH
pixels of the maximum, u the matched-filter series of a pixel and G the inverse time covariance off the constant, about
1 in noise; chance is the share of all starts of the core with an equal or larger value in reach. Variable: the nearest
entry of the two variable-star lists; near is the share of a uniform grid of detector positions at that distance or
closer. Pixel: the detector column and row of the most variable pixel in reach, and to_star its distance from that
entry. Course: the mean series of that pixel over fourteen equal parts of the sector, in units of
the noise of one bin. A maximum is a twin when the other pass of the core has its own within 15 columns and 7 rows.
"""

import csv
import json
import sys
from functools import partial
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import joint_fit  # noqa: E402

REACH = 3
TWIN = (15, 7)


def disc_maximum(power, reach=REACH):
    """Largest value within reach pixels of every pixel."""
    from scipy.ndimage import maximum_filter

    y, x = np.mgrid[-reach : reach + 1, -reach : reach + 1]
    return maximum_filter(power, footprint=np.hypot(x, y) <= reach, mode="nearest")


def excess_power(images, g):
    """u'Gu / (n - 1) per pixel of a stack of images."""
    flat = images.reshape(len(images), -1)
    return ((flat * (g @ flat)).sum(0) / (len(images) - 1)).reshape(images.shape[1:])


def course(images, power, x, y, parts=14):
    """Column and row of the most variable pixel within REACH of (x, y), and its mean series over equal parts."""
    rows, columns = np.indices(power.shape)
    near = np.where(np.hypot(rows - y, columns - x) <= REACH, power, -np.inf)
    row, column = np.unravel_index(near.argmax(), near.shape)
    return int(column), int(row), [part.mean() for part in np.array_split(images[:, row, column], parts)]


def variables(binned, vsx, gaia):
    from astropy.io import fits

    from tess.ffi_field import frame_wcs

    found = []
    for path, keys in (
        (vsx, ("RAJ2000", "DEJ2000", "Name", "Type", "max")),
        (gaia, ("RA_ICRS", "DE_ICRS", "Source", "", "Gmagmean")),
    ):
        for r in joint_fit.catalog_rows(path):
            ra, dec, name, kind, mag = (r.get(k, "") for k in keys)
            if ra and dec:
                found.append(
                    (float(ra), float(dec), name if kind else f"Gaia DR3 {name}", kind or "Gaia variable", mag)
                )
    wcs = frame_wcs(fits.Header.fromstring((Path(binned) / "wcs.txt").read_text()))
    return found, wcs.all_world2pix(np.array([f[:2] for f in found]), 1, quiet=True)


def core_rows(path, binned, stage2, listed, place, typical):
    """One table row for the forward and one for the reversed maximum of the core of a maxima table."""
    import blind_search_ccd as ccd
    from track_scale import geometry

    from tess.blind_search import centre_kernel

    record = json.loads((Path(binned) / "bins.json").read_text())
    (c0, c1), (r0, r1) = record["columns"], record["rows"]
    with path.open() as handle:
        top = [
            r
            for r in csv.DictReader(handle, delimiter="\t")
            if (r["mask"], r["score"], r["norm"]) == ("star", "joint", "pool")
        ]
    i, j = map(int, top[0]["core"].split(","))
    geo = geometry(binned, stage2, i, j)
    y0, y1, x0, x1 = geo["window"]
    inside = (slice(y0, y1), slice(x0, x1))
    cube, _ = ccd._core_cube(Path(binned), Path(stage2), i, j)
    kernel = centre_kernel(np.load(Path(stage2) / "grids.npy")[geo["tile"]])
    images, _, covariance = joint_fit.joint_images(cube, kernel, inside)
    images = images[(slice(None), *inside)]
    power = excess_power(images, joint_fit.precision(covariance))
    reached = disc_maximum(power)
    spots = [(int(r["x"]), int(r["y"])) for r in top]
    twin = abs(spots[0][0] - spots[1][0]) <= TWIN[0] and abs(spots[0][1] - spots[1][1]) <= TWIN[1]
    left, bottom, *_ = ccd.core_geometry(i, j, c1 - c0 + 1, r1 - r0 + 1)
    lines = []
    for r, (x, y) in zip(top, spots, strict=True):
        column, row = left + c0 + x, bottom + r0 + y
        distance = np.hypot(*(place - (column, row)).T)
        k = int(distance.argmin())
        px, py, series = course(images, power, x, y)
        px, py = px + left + c0, py + bottom + r0
        lines.append(
            f"{i},{j}\t{r['pass']}\t{r['value']}\t{column}\t{row}\t{'yes' if twin else 'no'}\t{reached[y, x]:.2f}\t"
            f"{(reached >= reached[y, x]).mean():.4f}\t{listed[k][2]}\t{listed[k][3]}\t{listed[k][4]}\t"
            f"{distance[k]:.1f}\t{(typical <= distance[k]).mean():.3f}\t{px},{py}\t"
            + f"{np.hypot(*(place[k] - (px, py))):.1f}\t"
            + " ".join(f"{v:.1f}" for v in series)
        )
    return lines


def main():
    from scipy.spatial import cKDTree

    from parallel import ordered_map

    binned, stage2, vsx, gaia, tables, out = sys.argv[1:]
    record = json.loads((Path(binned) / "bins.json").read_text())
    (c0, c1), (r0, r1) = record["columns"], record["rows"]
    listed, place = variables(binned, vsx, gaia)
    steps = np.arange(1, 2001)
    grid = np.column_stack(
        [c0 + (steps * 0.7548776662466927 % 1) * (c1 - c0), r0 + (steps * 0.5698402909980532 % 1) * (r1 - r0)]
    )
    typical = cKDTree(place).query(grid)[0]
    lines = [
        "core\tpass\tvalue\tcolumn\trow\ttwin\tpower\tchance\tvariable\ttype\tmag\tdistance_px\tnear\tpixel\tto_star\tcourse"
    ]
    rows = partial(core_rows, binned=binned, stage2=stage2, listed=listed, place=place, typical=typical)
    for found in ordered_map(rows, sorted(Path(tables).glob("maxima-*.tsv")), min_items=2):
        lines += found
    Path(out).write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
