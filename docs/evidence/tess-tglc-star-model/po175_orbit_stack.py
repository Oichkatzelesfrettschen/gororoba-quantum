"""Places and brightness of 2018 PO175 in Pan-STARRS1, season by season, with errors tested by injected bodies.

    po175_orbit_stack.py CUTOUTS WORK OUT

CUTOUTS holds the exposure lists and images of po175_ps1_stack.py and is only read; WORK holds the answers of
po175_orbit_data.py; OUT receives the tables. Each image is matched with a round Gaussian of the width of its own stars
and scaled by what those stars read, about the JPL place at the exposure's own time. A season's place is the largest S
of its stack within REACH of that track. Gaia DR3 stars, centroided through the same maps, give each season's
astrometric zero. The list's mjd is TAI; each season's place is stated at the weighted mean UTC time of its exposures,
against the JPL place at that time. The record is PREDICTIONS-po175-orbit.md.
"""

from __future__ import annotations

import csv
import functools
import json
import math
import sys
import warnings
from pathlib import Path

import numpy as np
from astropy.wcs import WCS, FITSFixedWarning
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import blind_s19_ccd3_ztf_stack as ztf  # noqa: E402
import po175_orbit_data as data_of  # noqa: E402
import po175_ps1_stack as ps1  # noqa: E402
import ps1_star_calibration as calibration  # noqa: E402

import parallel  # noqa: E402
import qrng_seeds  # noqa: E402

DRAW = "qrng:docs/evidence/anu_qrng/draw-2026-12-28T174545Z.json"
CALIBRATE, TEST, SPLIT = 0, 1, 2
REACH, PLANTED, BETA = 3.0, 1.5, 3.0
# the magnitudes of the injected bodies, fixed by the record
BODY = {"g": 23.15, "r": 22.12, "i": 21.82, "z": 21.39}


def seed(index):
    return qrng_seeds.resolve(f"{DRAW}#{index}", ROOT)[0]


def season(mjd):
    """The apparition's first year: apparitions split at 1 July."""
    return int(math.floor(2000.0 + (mjd - 51544.5) / 365.25 - 0.5))


def vertex(values):
    """Offset, in grid steps, of the top of the paraboloid through a 3 by 3 array (rows north, columns east)."""
    y, x = np.mgrid[-1:2, -1:2]
    design = np.stack([np.ones(9), x.ravel(), y.ravel(), x.ravel() ** 2, x.ravel() * y.ravel(), y.ravel() ** 2], 1)
    c = np.linalg.lstsq(design, np.asarray(values, float).ravel(), rcond=None)[0]
    curve = np.array([[2 * c[3], c[4]], [c[4], 2 * c[5]]])
    if curve[0, 0] >= 0 or np.linalg.det(curve) <= 0:
        return np.zeros(2)
    return np.clip(np.linalg.solve(curve, -c[1:3]), -1.0, 1.0)


def peak(top, weight, center, step=ps1.STEP, reach=REACH):
    """Largest S within reach of center (arcsec east, north) on a centered grid, refined below the grid."""
    half = top.shape[0] // 2
    s = np.where(weight > 0, top / np.sqrt(np.where(weight > 0, weight, 1.0)), 0.0)
    axis = (np.arange(top.shape[0]) - half) * step
    near = np.hypot(*np.meshgrid(axis - center[0], axis - center[1])) <= reach
    row, column = np.unravel_index(int(np.argmax(np.where(near, s, -np.inf))), s.shape)
    fine = np.zeros(2)
    if 0 < row < top.shape[0] - 1 and 0 < column < top.shape[1] - 1:
        fine = vertex(s[row - 1 : row + 2, column - 1 : column + 2])
    return float(s[row, column]), axis[column] + fine[0] * step, axis[row] + fine[1] * step, (int(row), int(column))


def error_scale(miss, unit):
    """The factor that makes unit the 0.6827 quantile of |miss|."""
    return float(np.quantile(np.abs(miss) / unit, 0.6827))


def coverage(miss, error):
    """The share of misses within their stated errors."""
    return float(np.mean(np.abs(miss) <= error))


def moffat(radius2, fwhm):
    """Flux in one pixel, per unit total, of a Moffat profile; lengths in pixels."""
    alpha2 = (fwhm / 2) ** 2 / (2 ** (1 / BETA) - 1)
    return (BETA - 1) / (math.pi * alpha2) * (1 + radius2 / alpha2) ** -BETA


def moffat_loss(fwhm):
    """What the Gaussian kernel of this width (arcsec) reads of a unit Moffat source of the same width."""
    y, x = np.mgrid[-12:13, -12:13]
    kernel = ps1.gaussian(fwhm)
    return float((moffat(x**2 + y**2, fwhm / ps1.SCALE) * kernel).sum() / (kernel**2).sum())


def sky_offset(ra, dec, ra0, dec0):
    """Arcsec east and north of (ra, dec) from (ra0, dec0), degrees."""
    return (ra - ra0) * math.cos(math.radians(dec0)) * 3600, (dec - dec0) * 3600


def header_wcs(header):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", FITSFixedWarning)
        return WCS(header)


def checked_start(mjd, start, exptime):
    """The exposure's start (TAI), after the list's time proves to be its middle to 0.01 s."""
    if abs((start - mjd) * 86400 + exptime / 2) > 0.01:
        raise ValueError("the list's time is not the middle of the exposure")
    return start


def exposure_times(store, row):
    """The header's start (TAI) and exposure time of the warp."""
    header = ps1.read_image(store / ps1.cutouts(row)[0][1])[1]
    start, exptime = float(header["MJD-OBS"]), float(header["EXPTIME"])
    return checked_start(float(row["mjd"]), start, exptime), exptime


def stars_of(task):
    """What the stars of one warp give: their width, their losses in the two halves, and their offsets from Gaia."""
    store, row, table, gaia, chosen = task
    warp, deep = (store / name for _, name in ps1.cutouts(row))
    if not warp.exists() or not stack_exists(deep):
        return None
    data, header = ps1.read_image(warp)
    wcs, band = header_wcs(header), row["filter"]
    table = {k: np.asarray(v, float) for k, v in table.items()}
    sky = ps1.noise(data)[0]
    if not math.isfinite(sky):
        return None
    x, y = wcs.all_world2pix(table["raMean"], table["decMean"], 0)
    size, kron = table[f"{band}MeanPSFMag"], table[f"{band}MeanKronMag"]
    on = (size > calibration.BRIGHT) & (size < 19.5) & (np.abs(size - kron) < calibration.EXTENDED)
    widths = []
    for k in np.flatnonzero(on):
        i, j = round(float(y[k])), round(float(x[k]))
        if not (10 <= i < data.shape[0] - 10 and 10 <= j < data.shape[1] - 10):
            continue
        stamp = data[i - 10 : i + 11, j - 10 : j + 11] - sky
        if np.isfinite(stamp).all() and stamp[7:14, 7:14].max() > 0:
            width = ztf.gaussian_width(stamp) * 2.3548 * ps1.SCALE
            if 0.6 < width < 3.0:
                widths.append(width)
    fwhm = float(np.median(widths)) if len(widths) >= 3 else None
    return {"fwhm": fwhm, "n_width": len(widths)} | (
        zero_and_astrometry(store, row, table, gaia, chosen, fwhm) if fwhm else {}
    )


def stack_exists(path):
    return path.exists()


def zero_and_astrometry(store, row, table, gaia, chosen, fwhm):
    """Star losses of the two halves and the offsets of the Gaia stars, with the kernel of this width."""
    band = row["filter"]
    held = ps1.FILTERS[band]
    ps1.FILTERS[band] = (fwhm, held[1])
    try:
        losses = []
        for half in (True, False):
            size = np.where(chosen == half, table[f"{band}MeanPSFMag"], np.nan)
            losses.append(calibration.losses(store, row, table | {f"{band}MeanPSFMag": size}))
    finally:
        ps1.FILTERS[band] = held
    return {"calibration": losses[0], "check": losses[1], "gaia": gaia_offsets(store, row, gaia, fwhm)}


def gaia_offsets(store, row, gaia, fwhm):
    """Measured less Gaia place, arcsec east and north, of the stars of one warp, by the maps' own resampling."""
    if not gaia:
        return []
    data, header = ps1.read_image(store / ps1.cutouts(row)[0][1])
    wcs = header_wcs(header)
    years = (float(row["mjd"]) - 57388.5) / 365.25  # from 2016.0, the Gaia DR3 epoch
    ra, dec, pmra, pmdec, g, ruwe = (
        np.array(gaia[k], float) for k in ("ra", "dec", "pmra", "pmdec", "phot_g_mean_mag", "ruwe")
    )
    now_ra = ra + pmra * years / 3.6e6 / np.cos(np.radians(dec))
    now_dec = dec + pmdec * years / 3.6e6
    sky = ps1.noise(data)[0]
    filtered = ps1.fftconvolve(np.where(np.isfinite(data), data - sky, 0.0), ps1.gaussian(fwhm), mode="same")
    x, y = wcs.all_world2pix(now_ra, now_dec, 0)
    ticks = np.arange(-4, 5) * ps1.STEP
    east, north = np.meshgrid(ticks, ticks)
    out = []
    for k in np.flatnonzero((g > 15.0) & (g < 19.5) & (ruwe < 1.4)):
        i, j = round(float(y[k])), round(float(x[k]))
        if not (30 <= i < data.shape[0] - 30 and 30 <= j < data.shape[1] - 30):
            continue
        near = np.hypot((now_ra - now_ra[k]) * math.cos(math.radians(now_dec[k])), now_dec - now_dec[k]) * 3600
        if (near < 5.0).sum() > 1 or not np.isfinite(data[i - 6 : i + 7, j - 6 : j + 7]).all():
            continue
        px, py = wcs.all_world2pix(
            now_ra[k] + east / 3600 / math.cos(math.radians(now_dec[k])), now_dec[k] + north / 3600, 0
        )
        values = ps1.map_coordinates(filtered, [py, px], order=1)
        a, b = np.unravel_index(int(values.argmax()), values.shape)
        if not (0 < a < 8 and 0 < b < 8) or values[a, b] <= 0:
            continue
        offset = np.array([ticks[b], ticks[a]]) + vertex(values[a - 1 : a + 2, b - 1 : b + 2]) * ps1.STEP
        if np.hypot(*offset) < 0.6:
            out.append([float(offset[0]), float(offset[1])])
    return out


def maps_of(task):
    """exposure_maps about the exact place with the exposure's own width, with any sources added to the warp first."""
    store, row, fwhm, sources = task
    band = row["filter"]
    held, read = ps1.FILTERS[band], ps1.read_image
    warp = store / ps1.cutouts(row)[0][1]

    def with_sources(path):
        data, header = read(path)
        if sources and path == warp:
            wcs = header_wcs(header)
            yy, xx = np.mgrid[-30:31, -30:31]
            ra, dec = float(row["ra"]), float(row["dec"])
            for east, north, flux in sources:
                cx, cy = wcs.all_world2pix(ra + east / 3600 / math.cos(math.radians(dec)), dec + north / 3600, 0)
                i, j = round(float(cy)), round(float(cx))
                ys, xs = yy + i, xx + j
                on = (ys >= 0) & (ys < data.shape[0]) & (xs >= 0) & (xs < data.shape[1])
                value = flux * moffat((xs - float(cx)) ** 2 + (ys - float(cy)) ** 2, fwhm / ps1.SCALE)
                np.add.at(data, (ys[on], xs[on]), value[on])
        return data, header

    ps1.FILTERS[band], ps1.read_image = (fwhm, held[1]), with_sources
    try:
        out = ps1.exposure_maps((store, row, []))
    finally:
        ps1.FILTERS[band], ps1.read_image = held, read
    return None if out is None else [m.astype(np.float32) for m in out]


def zero_point_of(store, row):
    return ps1.zero_point(ps1.read_image(store / ps1.cutouts(row)[0][1])[1])


def prepared(cutouts, work, body):
    """The exposures of a body that give a map: exact place, width, losses, Gaia offset, the fuller warp of each."""
    store = cutouts / "cutouts"
    rows = ps1.load_rows(cutouts, body)
    exact = json.loads((work / f"{body}-exact.json").read_text())
    tables = json.loads((work / f"{body}-ps1.json").read_text())
    gaia = json.loads((work / f"{body}-gaia.json").read_text())
    stars = sorted(
        {(round(a, 5), round(d, 5)) for t in tables.values() for a, d in zip(t["raMean"], t["decMean"], strict=True)}
    )
    half = dict(zip(stars, np.random.default_rng(seed(SPLIT)).random(len(stars)) < 0.5, strict=True))
    tasks, keys = [], []
    for r in rows:
        key = f"{float(r['ra']):.3f}_{float(r['dec']):.3f}"
        table = tables[key]
        chosen = np.array(
            [half[round(a, 5), round(d, 5)] for a, d in zip(table["raMean"], table["decMean"], strict=True)]
        )
        tasks.append((store, r, table, gaia[key], chosen))
        keys.append(data_of.jd(data_of.utc(r["mjd"])))
    found = parallel.ordered_map(stars_of, tasks, min_items=2)
    measured = [(r["filter"], f["fwhm"]) for r, f in zip(rows, found, strict=True) if f and f["fwhm"]]
    everywhere = [w for _, w in measured] or [ps1.FILTERS["r"][0]]
    fallback = {band: float(np.median([w for b, w in measured if b == band] or everywhere)) for band in ps1.FILTERS}
    out = []
    for r, f, key, task in zip(rows, found, keys, tasks, strict=True):
        if f is None:
            continue
        if not f["fwhm"]:
            f |= zero_and_astrometry(
                store, r, {k: np.asarray(v, float) for k, v in task[2].items()}, task[3], task[4], fallback[r["filter"]]
            )
            f["fwhm"], f["fallback"] = fallback[r["filter"]], True
        ra, dec, rate_e, rate_n = exact[key]
        spline = sky_offset(float(r["ra"]), float(r["dec"]), ra, dec)
        row = {**r, "ra": f"{ra:.9f}", "dec": f"{dec:.9f}", "placed": "1"}
        start, exptime = exposure_times(store, r)
        out.append(
            {
                "row": row,
                "mjd_utc": data_of.utc(r["mjd"]),
                "start_tai": start,
                "exptime": exptime,
                "stars": f,
                "rate": (rate_e, rate_n),
                "spline": spline,
                "season": season(float(r["mjd"])),
            }
        )
    maps = parallel.ordered_map(maps_of, [(store, e["row"], e["stars"]["fwhm"], []) for e in out], min_items=2)
    best: dict[tuple[str, str], int] = {}
    for i, m in enumerate(maps):
        key = (out[i]["row"]["mjd"], out[i]["row"]["filter"])
        if m is not None and (key not in best or m[1].sum() > maps[best[key]][1].sum()):
            best[key] = i
    held = sorted(best.values())
    out, maps = [out[i] for i in held], [maps[i] for i in held]
    if not all(np.isfinite(m[0]).all() and np.isfinite(m[1]).all() for m in maps):
        raise ValueError(f"{body}: a map is not finite")
    print(f"{body}: exposures {len(out)}, width of their filter for {sum('fallback' in e['stars'] for e in out)}")
    for band in ps1.FILTERS:
        on = [e for e in out if e["row"]["filter"] == band]
        if on and not any(e["stars"]["calibration"] for e in on):
            raise ValueError(f"{body}: no calibration star in {band}")
        for e, loss in zip(on, calibration.shrunk([e["stars"]["calibration"] for e in on]), strict=True):
            e["loss"] = loss
    for e in out:
        e["q"] = 10.0 ** (-0.4 * e["loss"])
        e["zero"] = zero_point_of(store, e["row"])
    return out, maps


def season_stack(entries, maps, chosen):
    top = sum(entries[i]["q"] * maps[i][0].astype(float) for i in chosen)
    weight = sum(entries[i]["q"] ** 2 * maps[i][1].astype(float) for i in chosen)
    return top, weight


def seasons_of(entries):
    return {y: [i for i, e in enumerate(entries) if e["season"] == y] for y in sorted({e["season"] for e in entries})}


def measure(entries, maps, chosen, center, stacked=None):
    """One season's peak about center, with each exposure's numerator and weight there."""
    top, weight = stacked or season_stack(entries, maps, chosen)
    s, east, north, at = peak(top, weight, center)
    tops = np.array([maps[i][0][at] for i in chosen], float)
    weights = np.array([maps[i][1][at] for i in chosen], float)
    share = weights * np.array([entries[i]["q"] ** 2 for i in chosen])
    sigma = (
        math.sqrt(sum(w * entries[i]["stars"]["fwhm"] ** 2 for w, i in zip(share, chosen, strict=True)) / share.sum())
        / 2.3548
    )
    return {"S": s, "east": east, "north": north, "tops": tops, "weights": weights, "share": share, "sigma": sigma}


def season_trials(task):
    """The peaks about every planted body's cell in one season's stack."""
    entries, maps, cells = task
    chosen = list(range(len(entries)))
    stacked = season_stack(entries, maps, chosen)
    return [measure(entries, maps, chosen, cell, stacked) for cell in cells]


def planted(entries, years, index):
    """One body in every null cell for every season: season to offsets (arcsec east, north) from the track."""
    rng = np.random.default_rng(seed(index))
    cells = [c for c in ps1.cells() if c != (0.0, 0.0)]
    out = {}
    for year in years:
        radius, angle = PLANTED * np.sqrt(rng.random(len(cells))), 2 * math.pi * rng.random(len(cells))
        out[year] = (np.array(cells), np.array(cells) + np.stack([radius * np.cos(angle), radius * np.sin(angle)], 1))
    return out


def injected_maps(store, entries, bodies):
    tasks = []
    for e in entries:
        flux = 10.0 ** (-0.4 * (BODY[e["row"]["filter"]] + e["loss"] - e["zero"])) / moffat_loss(e["stars"]["fwhm"])
        sources = [(float(x), float(y), flux) for x, y in bodies[e["season"]][1]]
        tasks.append((store, e["row"], e["stars"]["fwhm"], sources))
    return parallel.ordered_map(maps_of, tasks, min_items=2)


def magnitude(band, top, weight, loss):
    flux = calibration.scaled(top, weight, loss)[0]
    return 22.5 + ps1.FILTERS[band][1] - 2.5 * math.log10(flux) if flux > 0 else math.nan


def filter_parts(entries, found, years, band):
    """Numerators, weights and losses of one filter at the season places, and the night of each."""
    top, weight, loss, night = [], [], [], []
    for year, chosen in years.items():
        for k, i in enumerate(chosen):
            if entries[i]["row"]["filter"] == band and found[year]["weights"][k] > 0:
                top.append(found[year]["tops"][k])
                weight.append(found[year]["weights"][k])
                loss.append(entries[i]["loss"])
                night.append(int(float(entries[i]["row"]["mjd"])))
    return np.array(top), np.array(weight), np.array(loss), np.array(night)


def jackknife(band, top, weight, loss, night):
    values = np.array(
        [magnitude(band, top[night != n], weight[night != n], loss[night != n]) for n in np.unique(night)]
    )
    return float(math.sqrt((len(values) - 1) / len(values) * ((values - values.mean()) ** 2).sum()))


def write(path, rows):
    with path.open("w", newline="") as f:
        out = csv.DictWriter(f, list(rows[0]), delimiter="\t", lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def epoch_of(share, times):
    """The weighted mean time of a season; an exposure of no weight does not move it."""
    return float((share * times).sum() / share.sum())


def tie_of(share, stars):
    """A season's astrometric zero from each exposure's star offsets (rows of east, north) and the exposure's weight.

    Only an exposure of 3 stars or more and of positive weight enters. The error on each axis is the larger of the
    formal error of the stars' scatter within the exposures and the error from the scatter between their medians.
    """
    stars = [np.asarray(v, float).reshape(-1, 2) for v in stars]
    on = [i for i, v in enumerate(stars) if len(v) >= 3 and share[i] > 0]
    if not on:
        raise ValueError("no weight of the season has a tie")
    w = np.array([share[i] for i in on], float)
    middle = np.array([np.median(stars[i], 0) for i in on])
    error = np.array([1.25 * stars[i].std(0, ddof=1) / math.sqrt(len(stars[i])) for i in on])
    tie = (w[:, None] * middle).sum(0) / w.sum()
    formal = np.sqrt((w[:, None] ** 2 * error**2).sum(0)) / w.sum()
    between = np.zeros(2)
    if len(on) > 1:
        between = np.sqrt(len(on) / (len(on) - 1) * (w[:, None] ** 2 * (middle - tie) ** 2).sum(0)) / w.sum()
    return {
        "tie": tie,
        "formal": formal,
        "between": between,
        "error": np.maximum(formal, between),
        "exposures": len(on),
        "stars": sum(len(stars[i]) for i in on),
        "weight": float(w.sum() / np.sum(share)),
    }


def places_of(body, entries, maps, track_at):
    """The measured season places of a body, with the Gaia tie of each season.

    track_at(times) gives the JPL place (degrees) and rate at each UTC MJD.
    """
    years = seasons_of(entries)
    found, seasons = {}, []
    for year, chosen in years.items():
        m = found[year] = measure(entries, maps, chosen, (0.0, 0.0))
        if not (m["weights"] > 0).any():
            print(f"{body} {year}: no exposure holds data at the track")
            continue
        share = m["share"] / m["share"].sum()
        times = np.array([entries[i]["mjd_utc"] for i in chosen])
        seasons.append((year, chosen, m, share, epoch_of(share, times)))
    rows = []
    for (year, chosen, m, share, epoch), track in zip(seasons, track_at([x[4] for x in seasons]), strict=True):
        tie = tie_of(share, [entries[i]["stars"]["gaia"] for i in chosen])
        spline = (share[:, None] * np.array([entries[i]["spline"] for i in chosen])).sum(0)
        rate = (share[:, None] * np.array([entries[i]["rate"] for i in chosen])).sum(0)
        held = int((m["weights"] > 0).sum())
        print(f"{body} {year}: exposures {held} of {len(chosen)} S {m['S']:.2f} at {m['east']:.2f} {m['north']:.2f}")
        rows.append(
            {
                "body": body,
                "season": year,
                "exposures": held,
                "mjd": f"{epoch:.8f}",
                "S": f"{m['S']:.2f}",
                "sigma_psf": f"{m['sigma']:.3f}",
                "east": f"{m['east']:.3f}",
                "north": f"{m['north']:.3f}",
                "gaia_stars": tie["stars"],
                "gaia_east": f"{tie['tie'][0]:.3f}",
                "gaia_north": f"{tie['tie'][1]:.3f}",
                "gaia_east_error": f"{tie['error'][0]:.3f}",
                "gaia_north_error": f"{tie['error'][1]:.3f}",
                "gaia_east_formal": f"{tie['formal'][0]:.3f}",
                "gaia_north_formal": f"{tie['formal'][1]:.3f}",
                "gaia_east_between": f"{tie['between'][0]:.3f}",
                "gaia_north_between": f"{tie['between'][1]:.3f}",
                "tie_exposures": tie["exposures"],
                "weight_without_tie": f"{1.0 - tie['weight']:.3f}",
                "spline_east": f"{spline[0]:.3f}",
                "spline_north": f"{spline[1]:.3f}",
                "rate_east": f"{rate[0]:.3f}",
                "rate_north": f"{rate[1]:.3f}",
                "track_ra": f"{track[0]:.9f}",
                "track_dec": f"{track[1]:.9f}",
            }
        )
    return years, found, rows


def finish(rows, k):
    """The stated error of each season place and the place itself, Gaia tie subtracted."""
    for r in rows:
        # a season under S = 3 is no detection: it gets no error and enters no fit
        measured = k * math.sqrt(2) * float(r["sigma_psf"]) / float(r["S"]) if float(r["S"]) >= 3 else math.nan
        east = float(r["east"]) - float(r["gaia_east"])
        north = float(r["north"]) - float(r["gaia_north"])
        dec = float(r["track_dec"])
        r |= {
            "error_measure": f"{measured:.3f}",
            "offset_east": f"{east:.3f}",
            "offset_north": f"{north:.3f}",
            "sigma_east": f"{math.hypot(measured, float(r['gaia_east_error'])):.3f}",
            "sigma_north": f"{math.hypot(measured, float(r['gaia_north_error'])):.3f}",
            "ra": f"{float(r['track_ra']) + east / 3600 / math.cos(math.radians(dec)):.8f}",
            "dec": f"{dec + north / 3600:.8f}",
        }
    return rows


def carried(places, mjd):
    """Gaia places moved by their proper motion from 2016.0 to the date."""
    ra, dec, pmra, pmdec = (np.array(places[k], float) for k in ("ra", "dec", "pmra", "pmdec"))
    years = (mjd - 57388.5) / 365.25
    return ra + pmra * years / 3.6e6 / np.cos(np.radians(dec)), dec + pmdec * years / 3.6e6


def plate_row(task):
    """Stars of one warp and its stacked image fitted on their raw pixels, each less its Gaia place."""
    store, row, gaia = task
    yy, xx = np.mgrid[-7:8, -7:8].astype(float)
    ra, dec = carried(gaia, float(row["mjd"]))
    g = np.array(gaia["phot_g_mean_mag"], float)
    found: dict[str, list[tuple[tuple[str, float, float], tuple[float, float]]]] = {
        "warp pixels": [],
        "stack pixels": [],
    }
    for kind, (url, name) in zip(found, ps1.cutouts(row), strict=True):
        data, header = ps1.read_image(store / name)
        wcs = header_wcs(header)
        x, y = wcs.all_world2pix(ra, dec, 0)
        for k in np.flatnonzero((g > 15.5) & (g < 18.5)):
            i, j = round(float(y[k])), round(float(x[k]))
            if not (10 <= i < data.shape[0] - 10 and 10 <= j < data.shape[1] - 10):
                continue
            stamp = data[i - 7 : i + 8, j - 7 : j + 8]
            if not np.isfinite(stamp).all() or stamp[4:11, 4:11].max() <= np.median(stamp):
                continue

            def misfit(p, stamp=stamp):
                bell = p[0] * np.exp(-((xx - p[1]) ** 2 + (yy - p[2]) ** 2) / (2 * p[3] ** 2))
                return (p[4] + bell - stamp).ravel()

            start = (stamp.max() - np.median(stamp), x[k] - j, y[k] - i, 2.0, np.median(stamp))
            p = least_squares(misfit, start, x_scale="jac").x
            if abs(p[1] - start[1]) > 3 or abs(p[2] - start[2]) > 3 or not 0.8 < abs(p[3]) < 5:
                continue
            at_ra, at_dec = wcs.all_pix2world(j + p[1], i + p[2], 0)
            star = (url, float(gaia["ra"][k]), float(gaia["dec"][k]))
            found[kind].append((star, sky_offset(float(at_ra), float(at_dec), ra[k], dec[k])))
    return found


def once(parts):
    """One offset for each star of each image file, whichever cutouts of that file hold it."""
    held: dict[tuple[str, float, float], tuple[float, float]] = {}
    for star, offset in parts:
        held.setdefault(star, offset)
    return list(held.values())


def plate_check(cutouts, work, body):
    """After the opening: where the image offset lives. Stars on the raw pixels of warp and stacked image, and the
    Pan-STARRS1 DR2 catalog places, each less Gaia (arcsec)."""
    gaia = json.loads((work / f"{body}-gaia.json").read_text())
    tables = json.loads((work / f"{body}-ps1.json").read_text())
    tasks = [
        (cutouts / "cutouts", r, gaia[f"{float(r['ra']):.3f}_{float(r['dec']):.3f}"])
        for r in ps1.load_rows(cutouts, body)
    ]
    parts = parallel.ordered_map(plate_row, tasks, min_items=2)
    found = {kind: once([x for part in parts for x in part[kind]]) for kind in ("warp pixels", "stack pixels")}
    found["DR2 catalog"] = []
    seen: set[tuple[float, float]] = set()
    for key, table in tables.items():
        ra, dec = carried(gaia[key], 56000.0)  # about the middle of the survey
        for a, d in zip(table["raMean"], table["decMean"], strict=True):
            if (a, d) in seen or not len(ra):
                continue
            seen.add((a, d))
            apart = np.hypot((ra - a) * math.cos(math.radians(d)), dec - d) * 3600
            if apart.min() < 0.6:
                k = int(apart.argmin())
                found["DR2 catalog"].append(sky_offset(a, d, ra[k], dec[k]))
    return [
        {
            "body": body,
            "measure": kind,
            "stars": len(v),
            "median_east": f"{np.median(np.array(v), 0)[0]:.3f}",
            "median_north": f"{np.median(np.array(v), 0)[1]:.3f}",
        }
        for kind, v in found.items()
    ]


def main(cutouts, work, out):
    out.mkdir(parents=True, exist_ok=True)
    store = cutouts / "cutouts"
    bodies = {}
    for body in ("po175", "xv50"):
        entries, maps = prepared(cutouts, work, body)
        bodies[body] = (entries, *places_of(body, entries, maps, functools.partial(data_of.places_at, work, body)))
    entries, years, found, places = bodies["po175"]
    trials, sets = [], {}
    for name, index in (("calibrate", CALIBRATE), ("test", TEST)):
        planted_at = planted(entries, years, index)
        maps = injected_maps(store, entries, planted_at)
        tasks = [
            ([entries[i] for i in chosen], [maps[i] for i in chosen], planted_at[y][0]) for y, chosen in years.items()
        ]
        for year, found_in in zip(years, parallel.ordered_map(season_trials, tasks, min_items=2), strict=True):
            for k, (at, m) in enumerate(zip(planted_at[year][1], found_in, strict=True)):
                sets[name, year, k] = m
                trials.append(
                    {
                        "set": name,
                        "season": year,
                        "cell": k,
                        "S": f"{m['S']:.3f}",
                        "sigma_psf": f"{m['sigma']:.3f}",
                        "miss_east": f"{m['east'] - at[0]:.3f}",
                        "miss_north": f"{m['north'] - at[1]:.3f}",
                    }
                )
    miss = {
        n: np.array([[float(t["miss_east"]), float(t["miss_north"])] for t in trials if t["set"] == n])
        for n in ("calibrate", "test")
    }
    unit = {
        n: np.array([math.sqrt(2) * float(t["sigma_psf"]) / float(t["S"]) for t in trials if t["set"] == n])[:, None]
        for n in miss
    }
    k = error_scale(miss["calibrate"], unit["calibrate"])
    summary = {
        "error_factor": round(k, 3),
        "coverage_calibrate": round(coverage(miss["calibrate"], k * unit["calibrate"]), 3),
        "coverage_test": round(coverage(miss["test"], k * unit["test"]), 3),
        "coverage_test_east": round(coverage(miss["test"][:, 0], k * unit["test"][:, 0]), 3),
        "coverage_test_north": round(coverage(miss["test"][:, 1], k * unit["test"][:, 0]), 3),
        "trials_each_set": len(miss["test"]),
        "injected_median_S": {
            str(y): round(float(np.median([sets["test", y, c]["S"] for c in range(48)])), 2) for y in years
        },
    }
    rows = finish(places, k)
    for body in ("xv50",):
        rows += finish(bodies[body][3], k)
    write(out / "places.tsv", rows)
    write(out / "injections.tsv", trials)

    # brightness: the body at its season places, and the test-set bodies at theirs
    bands, checks = [], {}
    for band in ps1.FILTERS:
        on = [e for e in entries if e["row"]["filter"] == band]
        top, weight, loss, night = filter_parts(entries, found, years, band)
        size = magnitude(band, top, weight, loss)
        trial = np.array(
            [
                magnitude(band, *filter_parts(entries, {y: sets["test", y, c] for y in years}, years, band)[:3])
                for c in range(48)
            ]
        )
        lost = int((~np.isfinite(trial)).sum())
        trial = trial[np.isfinite(trial)]
        noise = float(np.subtract(*np.percentile(trial, [84.13, 15.87])) / 2)
        bias = float(np.median(trial) - BODY[band])
        zero = calibration.pool_error([e["stars"]["calibration"] for e in on])
        left = [loss_b - e["loss"] for e in on for loss_b in e["stars"]["check"]]
        checks[band] = (float(np.median(left)), len(left))
        bands.append(
            {
                "band": band,
                "exposures": len(top),
                "nights": len(set(night.tolist())),
                "magnitude": f"{size:.3f}",
                "noise": f"{noise:.3f}",
                "zero_point": f"{zero:.3f}",
                "error": f"{math.hypot(noise, zero):.3f}",
                "night_jackknife": f"{jackknife(band, top, weight, loss, night):.3f}",
                "injected_bias": f"{bias:.3f}",
                "injected_without_flux": lost,
                "calibration_stars": sum(len(e["stars"]["calibration"]) for e in on),
                "check_stars": len(left),
                "check_median": f"{checks[band][0]:.3f}",
            }
        )
    write(out / "photometry.tsv", bands)
    exposures = []
    for body, (entries, years, found, _) in bodies.items():
        for year, chosen in years.items():
            for k, i in enumerate(chosen):
                e = entries[i]
                gaia = np.array(e["stars"]["gaia"])
                share = found[year]["share"]
                exposures.append(
                    {
                        "body": body,
                        "image": e["row"]["image"],
                        "mjd_tai": e["row"]["mjd"],
                        "start_tai": f"{e['start_tai']:.9f}",
                        "exptime_s": f"{e['exptime']:g}",
                        "mjd_utc": f"{e['mjd_utc']:.9f}",
                        "filter": e["row"]["filter"],
                        "season": year,
                        "fwhm": f"{e['stars']['fwhm']:.3f}",
                        "width_stars": e["stars"]["n_width"],
                        "width_of_filter": int("fallback" in e["stars"]),
                        "loss": f"{e['loss']:.3f}",
                        "loss_stars": len(e["stars"]["calibration"]),
                        "gaia_stars": len(gaia),
                        "gaia_east": f"{np.median(gaia[:, 0]):.3f}" if len(gaia) else "",
                        "gaia_north": f"{np.median(gaia[:, 1]):.3f}" if len(gaia) else "",
                        "spline_east": f"{e['spline'][0]:.3f}",
                        "spline_north": f"{e['spline'][1]:.3f}",
                        "rate_east": f"{e['rate'][0]:.3f}",
                        "rate_north": f"{e['rate'][1]:.3f}",
                        "top": f"{found[year]['tops'][k]:.6g}",
                        "weight": f"{found[year]['weights'][k]:.6g}",
                        "share": f"{share[k] / share.sum():.6f}",
                        "jpl_ra": e["row"]["ra"],
                        "jpl_dec": e["row"]["dec"],
                    }
                )
    write(out / "exposures.tsv", exposures)
    write(out / "plate.tsv", [r for body in bodies for r in plate_check(cutouts, work, body)])
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary))
    for r in rows:
        print(
            r["body"],
            r["season"],
            "n",
            r["exposures"],
            "S",
            r["S"],
            "raw",
            r["east"],
            r["north"],
            "gaia",
            r["gaia_east"],
            r["gaia_north"],
            "off",
            r["offset_east"],
            r["offset_north"],
            "sig",
            r["sigma_east"],
            r["sigma_north"],
        )
    for b in bands:
        print(" ".join(f"{a} {v}" for a, v in b.items()))


if __name__ == "__main__":
    main(*(Path(a) for a in sys.argv[1:4]))
