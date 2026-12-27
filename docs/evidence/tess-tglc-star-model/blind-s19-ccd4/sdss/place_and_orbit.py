"""After the SDSS opening: whether a fixed source sits at the place, where the peak lies, and the orbit with it.

place_and_orbit.py CUTOUTS_WORK SDSS_WORK
"""

import math
import sys
from pathlib import Path

import numpy as np
from astropy.time import Time
from astropy.wcs import WCS
from scipy.ndimage import map_coordinates

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import blind_s19_ccd4_sdss as d  # noqa: E402

KEEP = 2.5


def free_peak(work, spots):
    """The peak within KEEP arcsec of the best place, r and g on one grid about their own places."""
    ticks = np.arange(-KEEP, KEEP + 0.05, 0.1)
    dx, dy = np.meshgrid(ticks, ticks)
    dec = spots[0, 1]
    top = weight = 0.0
    for k, band in enumerate("rg"):
        held = d.maps_of(work, band)
        a, w = d.layers(held)
        ra = spots[k, 0] + dx / 3600 / math.cos(math.radians(dec))
        px, py = held[5].all_world2pix(ra, spots[k, 1] + dy / 3600, 0)
        top = top + map_coordinates(a, [py, px], order=3)
        weight = weight + map_coordinates(w, [py, px], order=1)
    s = np.where(
        (weight > 0.1 * weight.max()) & (np.hypot(dx, dy) <= KEEP), top / np.sqrt(np.maximum(weight, 1e-9)), -9
    )
    y, x = np.unravel_index(int(np.argmax(s)), s.shape)
    flux = top[y, x] / weight[y, x]
    return float(s[y, x]), float(ticks[x]), float(ticks[y]), float(flux)


def fixed_source(work, ra, dec):
    for band in "gr":
        deep, header = d.z.ps1.read_image(work / f"ps1-{band}.fits")
        wcs = WCS(header)
        sky, grain = d.robust(deep)
        axis = np.arange(-6, 7)
        psf = np.exp(-(axis**2 + axis[:, None] ** 2) / 2 / 2.1**2)
        psf /= psf.sum()
        x, y = (int(round(float(v))) for v in wcs.all_world2pix(ra, dec, 0))
        best, unit = -9.0, 10 ** (-0.4 * (d.MAGNITUDE[band] - d.z.ps1.zero_point(header)))
        for j in range(-4, 5):
            for i in range(-4, 5):
                box = deep[y + j - 6 : y + j + 7, x + i - 6 : x + i + 7] - sky
                best = max(best, float((box * psf).sum() / math.sqrt((psf**2).sum()) / grain))
        full = unit * math.sqrt((psf**2).sum()) / grain
        print(
            f"Pan-STARRS1 stack {band}: largest S within 1 arcsec {best:.1f};",
            f"a fixed source of the body's flux {full:.1f}",
        )


def main(cutouts, work):
    spots = np.loadtxt(Path(__file__).parent / "sdss-places.tsv", skiprows=1)
    s, dx, dy, flux = free_peak(work, spots)
    ra, dec = spots[0, 0] + dx / 3600 / math.cos(math.radians(spots[0, 1])), spots[0, 1] + dy / 3600
    error = math.hypot(0.6 * math.sqrt(2) / s, d.FLOOR)
    print(f"free peak: S {s:.2f} at {dx:.2f} {dy:.2f} arcsec, flux {flux:.2f} of the body's, place error {error:.2f}")
    fixed_source(work, ra, dec)
    ztf, days, site = d.h.places(d.FIT_OUTPUT)
    pan = d.pan_places(cutouts)
    when = Time(pan[:, 0] + 2457000.0, format="jd", scale="utc")
    sdss = Time([d.STAMPS["r"]], format="mjd", scale="tai")
    row = [sdss.utc.jd[0] - 2457000.0, ra, dec, error, error]
    for name, use in (("ZTF and Pan-STARRS1", False), ("with SDSS", True)):
        table = np.vstack([ztf, pan, [row]] if use else [ztf, pan])
        then = [days, (when.tdb - d.fit.START).to_value("day")]
        where = [site, d.site_of(when, "haleakala")]
        if use:
            then.append((sdss.tdb - d.fit.START).to_value("day"))
            where.append(d.site_of(sdss, "apache"))
        found, best, drawn = d.orbit(table, np.concatenate(then), np.vstack(where))
        a = [float(d.z.seasons.elements(v)[0]) for v in (best, *drawn)]
        e = [float(d.z.seasons.elements(v)[1]) for v in (best, *drawn)]
        print(
            f"{name}: chi-square {2 * found.cost:.1f} on {2 * len(table) - 6}, a {a[0]:.4f} +- {np.std(a[1:]):.4f} au,",
            end=" ",
        )
        print(f"e {e[0]:.5f} +- {np.std(e[1:]):.5f}")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
