"""TESS variability of the two Hephaistos candidates without a named contaminant, and WISE Rayleigh blind radii.

Usage, from an empty working directory:
    python hephaistos_tess.py fetch      # TESScut 11 x 11 cutouts of F and I, sha256 to stdout
    python hephaistos_tess.py measure    # tess-variability.tsv rows to stdout from the cutouts in the cwd
    python hephaistos_tess.py rayleigh   # rayleigh-blind-radius.tsv rows to stdout

Method and results: README.md in this directory.
"""

import argparse
import hashlib
import io
import sys
import zipfile
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.table import Table
from astropy.timeseries import LombScargle
from astropy.wcs import WCS
from scipy.ndimage import median_filter
from scipy.stats import norm

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "gororoba_quantum"))
import parallel
from tess.astrometry import propagate_catalog_positions

# Gaia DR3 (gaiadr3.gaia_source, queried 2026-12-17): source_id, ra, dec, pmra, pmdec, ref_epoch.
CANDIDATES = {
    "F": (2956570141274256512, 78.44380169002655, -25.18652500386801, 11.575421992829948, -20.61541765562589, 2016.0),
    "I": (3854090071297359616, 144.9763330266232, 7.007740979802217, -4.744241289289237, -14.760359727825168, 2016.0),
}
# TESScut sector lists returned for a zero-radius query on 2026-12-17.
SECTORS = {"F": (5, 32, 98, 106, 107, 108, 109), "I": (8, 35, 45, 46, 72)}
# Ren et al. 2026 (MNRAS, doi 10.1093/mnras/stag1558; arXiv:2607.03619v7) Table 10: control Rayleigh scale
# sigma_R in arcsec for W1..W4.
SIGMA_R = {
    "A": (0.17, 0.21, 1.50, 3.29),
    "B": (0.26, 0.28, 2.29, 2.80),
    "C": (0.33, 0.35, 2.59, 2.74),
    "D": (0.33, 0.35, 2.39, 3.30),
    "E": (0.23, 0.30, 2.57, 2.48),
    "F": (0.53, 0.46, 2.28, 2.99),
    "H": (0.56, 0.51, 3.54, 2.35),
    "I": (0.16, 0.16, 1.94, 2.53),
    "J": (0.29, 0.38, 1.49, 2.93),
}
OFFSETS = ((-4, -4), (-4, 0), (-4, 4), (0, -4), (0, 4), (4, -4), (4, 0), (4, 4))
BIN_DAYS = 2 / 24


def cutout_name(cand, sector):
    return f"{cand}_s{sector:04d}.zip"


def fetch():
    import requests

    for cand, row in CANDIDATES.items():
        for sector in SECTORS[cand]:
            path = Path(cutout_name(cand, sector))
            if not path.exists():
                response = requests.get(
                    "https://mast.stsci.edu/tesscut/api/v0.1/astrocut",
                    params={"ra": row[1], "dec": row[2], "x": 11, "y": 11, "sector": sector},
                    timeout=300,
                )
                response.raise_for_status()
                path.write_bytes(response.content)
            print(f"{path.name}\t{hashlib.sha256(path.read_bytes()).hexdigest()}")


def mad_sigma(values):
    values = values[np.isfinite(values)]
    return 1.4826 * np.median(np.abs(values - np.median(values)))


def bin_series(t, v):
    edges = np.arange(t.min(), t.max() + BIN_DAYS, BIN_DAYS)
    index = np.digitize(t, edges)
    need = 0.5 * BIN_DAYS / np.median(np.diff(t))
    times, values = [], []
    for k in np.unique(index):
        mask = index == k
        if mask.sum() >= need:
            times.append(t[mask].mean())
            values.append(np.median(v[mask]))
    return np.array(times), np.array(values)


def series_stats(t, v):
    tb, vb = bin_series(t, v)
    resid = vb - median_filter(vb, size=13, mode="nearest")
    sigma = mad_sigma(resid)
    run = np.convolve(resid, np.ones(3) / 3, mode="valid")
    periodogram = LombScargle(tb, vb)
    freq, power = periodogram.autopower(minimum_frequency=1 / 13, maximum_frequency=10, samples_per_peak=10)
    k = int(np.argmax(power))
    fap = periodogram.false_alarm_probability(power[k], minimum_frequency=1 / 13, maximum_frequency=10)
    cadence_resid = v - median_filter(v, size=181, mode="nearest")
    high = cadence_resid > 5 * mad_sigma(cadence_resid)
    return {
        "median": float(np.median(vb)),
        "resid_sigma": float(sigma),
        "dip": float(run.min() / (sigma / np.sqrt(3))),
        "period": float(1 / freq[k]),
        "power": float(power[k]),
        "fap": float(fap),
        "flare_pairs": int(np.sum(high[1:] & high[:-1])),
    }


def measure_sector(item):
    cand, sector = item
    with zipfile.ZipFile(cutout_name(cand, sector)) as archive:
        name = next(n for n in archive.namelist() if n.endswith(".fits"))
        hdul = fits.open(io.BytesIO(archive.read(name)))
    data = hdul[1].data
    wcs = WCS(hdul[2].header)
    t = np.asarray(data["TIME"], dtype=float)
    flux = np.asarray(data["FLUX"], dtype=float)
    row = CANDIDATES[cand]
    catalog = Table(rows=[row], names=("source_id", "ra", "dec", "pmra", "pmdec", "ref_epoch"))
    position = propagate_catalog_positions(catalog, t)
    x, y = (float(c[0]) for c in wcs.all_world2pix(position["ra_epoch"], position["dec_epoch"], 0))
    ny, nx = flux.shape[1:]
    yy, xx = np.indices((ny, nx))
    i0, j0 = round(x), round(y)
    good = (data["QUALITY"] == 0) & np.isfinite(t)
    good &= np.all(np.isfinite(flux[:, j0 - 1 : j0 + 2, i0 - 1 : i0 + 2]), axis=(1, 2))
    t, flux = t[good], flux[good]
    centers = [(i0 + dx, j0 + dy) for dx, dy in OFFSETS if 1 <= i0 + dx < nx - 1 and 1 <= j0 + dy < ny - 1]
    sky = np.hypot(xx - x, yy - y) > 3.0
    for ci, cj in centers:
        sky &= ~((abs(xx - ci) <= 1) & (abs(yy - cj) <= 1))
    background = np.nanmedian(flux[:, sky], axis=1)

    def aperture(ci, cj):
        return np.nansum(flux[:, cj - 1 : cj + 2, ci - 1 : ci + 2], axis=(1, 2)) - 9 * background

    target = series_stats(t, aperture(i0, j0))
    controls = [series_stats(t, aperture(ci, cj)) for ci, cj in centers]
    faint = [c["resid_sigma"] for c in controls if abs(c["median"]) < target["median"]]
    floor = float(np.median(faint)) if faint else float("nan")
    worst_dip = min(c["dip"] for c in controls)
    sigma, level = target["resid_sigma"], target["median"]
    return {
        "cand": cand,
        "sector": sector,
        "cadences": int(good.sum()),
        "flux_e_s": round(level, 1),
        "frac_2h_rms": round(sigma / level, 4),
        "excess_frac": round(float(np.sqrt(max(sigma**2 - floor**2, 0.0))) / level, 4),
        "dip_sigma": round(target["dip"], 2),
        "control_dip_min": round(worst_dip, 2),
        "dip6h_depth_limit": round(abs(worst_dip) * sigma / np.sqrt(3) / level, 4),
        "ls_period_d": round(target["period"], 3),
        "ls_power": round(target["power"], 3),
        "ls_fap": f"{target['fap']:.1e}",
        "control_ls_power_max": round(max(c["power"] for c in controls), 3),
        "flare_pairs": target["flare_pairs"],
        "control_flare_pairs_max": max(c["flare_pairs"] for c in controls),
        "controls": len(controls),
        "faint_controls": len(faint),
    }


def measure():
    items = [(cand, sector) for cand in CANDIDATES for sector in SECTORS[cand]]
    rows = parallel.ordered_map(measure_sector, items)
    print("\t".join(rows[0]))
    for row in rows:
        print("\t".join(str(v) for v in row.values()))


def rayleigh():
    factor = float(np.sqrt(-2 * np.log(norm.sf(3))))
    print("cand\tW1_r3sigma\tW2_r3sigma\tW3_r3sigma\tW4_r3sigma\tW3_sigma_of_1arcsec")
    for cand, scales in SIGMA_R.items():
        radii = "\t".join(f"{s * factor:.2f}" for s in scales)
        one = norm.isf(np.exp(-1 / (2 * scales[2] ** 2)))
        print(f"{cand}\t{radii}\t{one:.2f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("step", choices=("fetch", "measure", "rayleigh"))
    {"fetch": fetch, "measure": measure, "rayleigh": rayleigh}[parser.parse_args().step]()
