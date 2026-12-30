"""TESS variability of the two Hephaistos candidates without a named contaminant, and WISE Rayleigh blind radii.

Usage, from an empty working directory:
    python hephaistos_tess.py fetch      # TESScut 11 x 11 cutouts of F and I, sha256 to stdout
    python hephaistos_tess.py measure    # tess-variability.tsv rows to stdout from the cutouts in the cwd
    python hephaistos_tess.py planefit   # tess-variability-planefit.tsv rows: sky plane, windows in time
    python hephaistos_tess.py diagnose   # tess-diagnostics.tsv rows: peaks, dip windows and flare pairs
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
from tess.aperture_variability import (
    apertures,
    bin_series,
    bright_pixels,
    is_moving,
    mad_sigma,
    measure_cube,
    sky_plane_residual,
    timed_stats,
)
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


def first_pass_high(v):
    """Cadences above 5 sigma of a running median over 181 samples."""
    resid = v - median_filter(v, size=181, mode="nearest")
    return resid > 5 * mad_sigma(resid)


def series_stats(t, v):
    tb, vb = bin_series(t, v)
    resid = vb - median_filter(vb, size=13, mode="nearest")
    sigma = mad_sigma(resid)
    run = np.convolve(resid, np.ones(3) / 3, mode="valid")
    periodogram = LombScargle(tb, vb)
    freq, power = periodogram.autopower(minimum_frequency=1 / 13, maximum_frequency=10, samples_per_peak=10)
    k = int(np.argmax(power))
    fap = periodogram.false_alarm_probability(power[k], minimum_frequency=1 / 13, maximum_frequency=10)
    high = first_pass_high(v)
    return {
        "median": float(np.median(vb)),
        "resid_sigma": float(sigma),
        "dip": float(run.min() / (sigma / np.sqrt(3))),
        "period": float(1 / freq[k]),
        "power": float(power[k]),
        "fap": float(fap),
        "flare_pairs": int(np.sum(high[1:] & high[:-1])),
    }


def load_cutout(cand, sector):
    """Times, flux cube and star pixel of the good cadences with a finite target aperture."""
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
    i0, j0 = round(x), round(y)
    good = (data["QUALITY"] == 0) & np.isfinite(t)
    good &= np.all(np.isfinite(flux[:, j0 - 1 : j0 + 2, i0 - 1 : i0 + 2]), axis=(1, 2))
    return t[good], flux[good], x, y


def flat_aperture(flux, background, ci, cj):
    """3 x 3 sum less nine times the flat sky median."""
    return np.nansum(flux[:, cj - 1 : cj + 2, ci - 1 : ci + 2], axis=(1, 2)) - 9 * background


def measure_sector(item):
    cand, sector = item
    t, flux, x, y = load_cutout(cand, sector)
    i0, j0 = round(x), round(y)
    centers, sky = apertures(flux.shape[1:], x, y)
    background = np.nanmedian(flux[:, sky], axis=1)

    target = series_stats(t, flat_aperture(flux, background, i0, j0))
    controls = [series_stats(t, flat_aperture(flux, background, ci, cj)) for ci, cj in centers]
    faint = [c["resid_sigma"] for c in controls if abs(c["median"]) < target["median"]]
    floor = float(np.median(faint)) if faint else float("nan")
    worst_dip = min(c["dip"] for c in controls)
    sigma, level = target["resid_sigma"], target["median"]
    return {
        "cand": cand,
        "sector": sector,
        "cadences": len(t),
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


def planefit_sector(item):
    return {"cand": item[0], "sector": item[1], **measure_cube(*load_cutout(*item))}


def diagnose_sector(item):
    """(cand, sector, quantity, value) rows behind the per-pair and per-cadence statements of README.md."""
    cand, sector = item
    t, flux, x, y = load_cutout(cand, sector)
    i0, j0 = round(x), round(y)
    centers, sky = apertures(flux.shape[1:], x, y)
    background = np.nanmedian(flux[:, sky], axis=1)
    resid = sky_plane_residual(flux, sky)

    def series(ci, cj):
        return np.sum(resid[:, cj - 1 : cj + 2, ci - 1 : ci + 2], axis=(1, 2))

    target = timed_stats(t, series(i0, j0))
    controls = [timed_stats(t, series(ci, cj)) for ci, cj in centers]
    eligible = [c for c in controls if abs(c["median"]) < target["median"]]
    rows = []

    def add(quantity, value, digits=1):
        rows.append((cand, sector, quantity, f"{value:.{digits}f}"))

    add("below_12.5d_period_d", target["inner_period"], 3)
    add("below_12.5d_power", target["inner_power"], 3)
    rows.append((cand, sector, "below_12.5d_fap", f"{target['inner_fap']:.1e}"))
    add("control_power_max", max(c["power"] for c in eligible), 3)
    add("dip_tjd", target["dip_time"], 3)
    add("dip_6h_mean_e_s", target["dip_e_s"])
    add("star_e_s", target["median"])
    window = np.abs(t - target["dip_time"]) <= 3 / 24
    add("dip_window_sky", np.median(background[window]))
    add("sector_sky_p99", np.percentile(background, 99))
    gap = np.flatnonzero(np.diff(t) > 0.3)
    edges = np.r_[t[0], t[gap], t[gap + 1], t[-1]]
    add("dip_edge_distance_d", np.min(np.abs(edges - target["dip_time"])), 3)
    for ci, cj in centers:
        v = series(ci, cj)
        add(f"dip_window_shift_control_{ci - i0:+d}_{cj - j0:+d}", np.median(v[window]) - np.median(v))

    excess, bright = bright_pixels(resid)
    adjacent = np.diff(t) < 1.5 * np.median(np.diff(t))
    high = target["high"]
    plane = np.flatnonzero(high[1:] & high[:-1] & adjacent)
    moving = [n for n in plane if is_moving(t, excess, bright, (n, n + 1), i0, j0, adjacent)]
    for n in plane:
        if len(plane) <= 6:
            add(f"plane_pair_{n}_tjd", t[n], 4)
            add(f"plane_pair_{n}_moving", n in moving, 0)
            add(f"plane_pair_{n}_target_max_e_s", series(i0, j0)[n : n + 2].max())
    if len(moving):
        add("plane_moving_first_tjd", t[moving[0]], 4)
        add("plane_moving_last_tjd", t[moving[-1]], 4)

    flat = flat_aperture(flux, background, i0, j0)
    flat_high = first_pass_high(flat)
    first = np.flatnonzero(flat_high[1:] & flat_high[:-1])
    add("first_pass_pairs", len(first), 0)
    add("first_pass_pairs_moving", sum(is_moving(t, excess, bright, (n, n + 1), i0, j0, adjacent) for n in first), 0)
    if (cand, sector) == ("I", 45):
        cadences = np.unique(np.r_[first, first + 1])
        add("first_pass_cadences", len(cadences), 0)
        add("first_pass_first_tjd", t[cadences[0]], 3)
        add("first_pass_last_tjd", t[cadences[-1]], 3)
        add("first_pass_sky_min", background[cadences].min())
        add("first_pass_sky_max", background[cadences].max())
        add("sector_sky_median", np.median(background))
        eleven = slice(cadences[0], cadences[0] + 11)
        add("eleven_cadence_last_tjd", t[eleven][-1], 3)
        for name, (ci, cj) in [("target", (i0, j0))] + [
            (f"control_{a - i0:+d}_{b - j0:+d}", (a, b)) for a, b in centers
        ]:
            v = flat_aperture(flux, background, ci, cj)
            add(f"sector_median_{name}", np.median(v))
            add(f"eleven_median_{name}", np.median(v[eleven]))
    if (cand, sector) == ("F", 98):
        inside = (t >= 3991.0) & (t <= 3991.3)
        add("tjd_3991.0_3991.3_sky_min", background[inside].min())
        add("tjd_3991.0_3991.3_sky_max", background[inside].max())
    return rows


def diagnose():
    items = [(cand, sector) for cand in CANDIDATES for sector in SECTORS[cand]]
    print("cand\tsector\tquantity\tvalue")
    for rows in parallel.ordered_map(diagnose_sector, items, min_items=1):
        for row in rows:
            print("\t".join(str(v) for v in row))


def measure(sector_row=measure_sector):
    items = [(cand, sector) for cand in CANDIDATES for sector in SECTORS[cand]]
    rows = parallel.ordered_map(sector_row, items, min_items=1)
    print("\t".join(rows[0]))
    for row in rows:
        print("\t".join(str(v) for v in row.values()))


def planefit():
    measure(planefit_sector)


def rayleigh():
    factor = float(np.sqrt(-2 * np.log(norm.sf(3))))
    print("cand\tW1_r3sigma\tW2_r3sigma\tW3_r3sigma\tW4_r3sigma\tW3_sigma_of_1arcsec")
    for cand, scales in SIGMA_R.items():
        radii = "\t".join(f"{s * factor:.2f}" for s in scales)
        one = norm.isf(np.exp(-1 / (2 * scales[2] ** 2)))
        print(f"{cand}\t{radii}\t{one:.2f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    steps = {"fetch": fetch, "measure": measure, "planefit": planefit, "diagnose": diagnose, "rayleigh": rayleigh}
    parser.add_argument("step", choices=tuple(steps))
    steps[parser.parse_args().step]()
