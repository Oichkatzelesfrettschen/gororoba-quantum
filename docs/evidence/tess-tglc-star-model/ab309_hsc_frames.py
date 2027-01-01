"""(2015 AB309) in calibrated single exposures of Subaru's Hyper Suprime-Cam of 2016, in the frame that moves with it.

  ab309_hsc_frames.py score WORK [--open]   control boxes and planted bodies and, with --open, the two home boxes
  ab309_hsc_frames.py centers WORK          the fitted place and brightness in each exposure, read after the home boxes
  ab309_hsc_frames.py orbit WORK            one orbit through the published places and those of centers.tsv
  ab309_hsc_frames.py plates WORK           the plate of each exposure against stars of Gaia DR3
  ab309_hsc_frames.py report [--check]      the text of the retained tables

WORK holds the CORR files of plan.tsv (HSC Legacy Archive, release HSCLA2020, an account of its own) and vectors/, the
Horizons answers, fetched when absent. Needs numpy, scipy and astropy.
"""

from __future__ import annotations

import argparse
import functools
import math
import os
import sys
import urllib.parse
import warnings
from pathlib import Path
from typing import Any

import numpy as np
from astropy.coordinates import EarthLocation
from astropy.io import fits
from astropy.time import Time
from astropy.wcs import WCS
from numpy.polynomial.polynomial import polyvander, polyvander2d
from scipy.ndimage import binary_dilation, correlate1d, map_coordinates
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "gororoba_quantum")]
import ab309_ps1_warps as warps  # noqa: E402

import parallel  # noqa: E402

orbits = warps.orbits
OUT = HERE / "ab309-hsc-frames"
SPAN = {"START_TIME": "'2014-12-01'", "STOP_TIME": "'2017-02-01'", "STEP_SIZE": "'1d'"}
LONG = {"START_TIME": "'2009-11-01'", "STOP_TIME": "'2020-06-01'", "STEP_SIZE": "'1d'"}
SUBARU = (-155.4761, 19.8255, 4163.0)
# observatory F51, Pan-STARRS 1 on Haleakala, which took every published position
HALEAKALA = (-156.2559, 20.7072, 3067.7)
# one-axis errors of the fit in arcsec: published places are rounded to 0.15 and 0.1, Subaru ones differ by night
PUBLISHED, FRAMES = 0.2, 0.05
# the ZTF orbit, which both stacks follow, at the middle night of each, for a fit made after the others
BOTH, STACKS = "with Subaru and two places of the ZTF orbit", 0.3
# a star is placed where its height is this many times its own error
DETECTED = 5
AU_M = 1.495978707e11
GAIA = "https://gea.esac.esa.int/tap-server/tap/sync"
SCALE = 0.168
HALF = 800
GROUPS = ("Y 1006", "Y 1007", "z early", "z late")
# pixels flagged by the pipeline as bad, saturated, interpolated, struck, at the edge or without data
BAD = ("BAD", "SAT", "INTRP", "CR", "EDGE", "NO_DATA", "SUSPECT")
REACH, FINE = 1.5, 0.1
STEP, WIDE, CLEAR = 4.0, 56.0, 6.0
PLANTED = {"Y 1006": 22.4, "Y 1007": 22.4, "z early": 22.5, "z late": 22.5}
# a worker keeps freed arrays of 20 MB instead of handing them to the kernel and faulting each page in again
KEEP_MEMORY = {"MALLOC_MMAP_THRESHOLD_": "33554432", "MALLOC_TRIM_THRESHOLD_": "4294967296"}
Row = dict[str, str]


@functools.cache
def planets_of(work: Path, long: bool = False) -> Any:
    """The planets' splines, parsed once a process: the answers hold 4 MB of text."""

    def path(name: str) -> Path:
        place = work / ("vectors-2009-11" if long else "vectors") / name
        if not place.exists():
            place.parent.mkdir(parents=True, exist_ok=True)
            query = {**orbits.vector_query(name.removeprefix("vec-")), **(LONG if long else SPAN)}
            place.write_bytes(warps.get(warps.HORIZONS + urllib.parse.urlencode(query)))
        return place

    return orbits.Planets(path)


def places(
    work: Path,
    states: np.ndarray,
    mjd_utc: np.ndarray,
    site: tuple[float, float, float] = SUBARU,
    long: bool = False,
) -> np.ndarray:
    """RA and Dec (state, time, 2) as seen from a place on the Earth, which moves the body by up to 0.3 arcsec."""
    times = Time(mjd_utc, format="mjd", scale="utc")
    jd = np.asarray(times.tdb.jd)
    planets = planets_of(work, long)
    held = planets.spline["399"].x
    if not held[0] <= jd.min() <= jd.max() <= held[-1]:
        raise ValueError("a date lies outside the planets' tables, where a spline only extrapolates")
    here = np.asarray(EarthLocation.from_geodetic(*site).get_gcrs_posvel(times)[0].xyz.to_value("m")).T / AU_M
    seen = np.zeros((len(states), len(jd), 3))
    for i, r, v in planets.integrate(states, orbits.EPOCH, jd):
        far = np.linalg.norm(r - planets.spline["399"](jd[i]), axis=-1, keepdims=True)
        seen[:, i] = planets.astrometric(r, v, jd[i]) * far - here[i]
    return np.asarray(orbits.radec_of(seen / np.linalg.norm(seen, axis=-1, keepdims=True)))


def offsets_of(sky: np.ndarray, about: np.ndarray) -> np.ndarray:
    """East and north of a place, in arcsec."""
    east = (sky[..., 0] - about[..., 0]) * np.cos(np.radians(about[..., 1]))
    return np.stack([east, sky[..., 1] - about[..., 1]], -1) * 3600


def scale_of(hdus: Any) -> float:
    """Nanojansky per count, from the calibration that the pipeline stores in the file."""
    for hdu in hdus[4:]:
        if hdu.header.get("AR_NAME") == "PhotoCalib":
            return float(hdu.data["calibrationMean"][0])
    raise ValueError("the file holds no flux calibration")


def profile(width: float) -> np.ndarray:
    """A star of this full width in pixels along one axis, of unit sum; a round star is its product with itself."""
    line = np.exp(-(np.arange(-12.0, 13.0) ** 2) * 4 * math.log(2) / width**2)
    return np.asarray(line / line.sum())


def gaussian(width: float, x: float = 0.0, y: float = 0.0) -> np.ndarray:
    """A round star of this full width in pixels, of unit sum."""
    gy, gx = np.mgrid[-12:13, -12:13]
    out = np.exp(-((gx - x) ** 2 + (gy - y) ** 2) * 4 * math.log(2) / width**2)
    return np.asarray(out / out.sum())


def smeared(data: np.ndarray, line: np.ndarray) -> np.ndarray:
    """The data through a round kernel, one axis after the other; zero beyond the edge."""
    return np.asarray(correlate1d(correlate1d(data, line, axis=0, mode="constant"), line, axis=1, mode="constant"))


def eased(exact: Any, u: np.ndarray, v: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """exact(u, v) -> (x, y) on the mesh of two axes, one row for each v, from a polynomial of degree 5 in each axis
    through 25 by 25 places: two small matrix products in place of a solver that iterates at each point. A fit that
    misses those places by a thousandth of a pixel is refused."""
    low, high = np.array([[w.min(), w.max()] for w in (u, v)]).T
    line = np.linspace(-1, 1, 25)
    ku, kv = (w.ravel() for w in np.meshgrid(line, line))
    half = (high - low) / 2
    want = np.stack(exact(low[0] + half[0] * (ku + 1), low[1] + half[1] * (kv + 1)), -1)
    terms = polyvander2d(ku, kv, [5, 5])
    c = np.linalg.lstsq(terms, want, rcond=None)[0]
    if not np.abs(terms @ c - want).max() < 1e-3:
        raise ValueError("the plate is not smooth to a thousandth of a pixel")
    left, right = (polyvander((w - a) / h - 1, 5) for w, a, h in zip((u, v), low, half, strict=True))
    return right @ c[:, 0].reshape(6, 6).T @ left.T, right @ c[:, 1].reshape(6, 6).T @ left.T


def cut(path: Path, sky: np.ndarray) -> tuple[np.ndarray, np.ndarray, WCS, tuple[int, int]]:
    """Flux and variance in microjansky of the square of 2 HALF pixels about a place, NaN where a pixel is no use."""
    with warnings.catch_warnings(), fits.open(path) as hdus:
        warnings.simplefilter("ignore")
        wcs = WCS(hdus[1].header)
        x, y = wcs.all_world2pix(sky[0], sky[1], 0)
        x0, y0 = round(float(x)) - HALF, round(float(y)) - HALF
        ny, nx = hdus[1].shape
        a, b, c, d = max(x0, 0), min(x0 + 2 * HALF, nx), max(y0, 0), min(y0 + 2 * HALF, ny)
        flux, variance = np.full((2, 2 * HALF, 2 * HALF), np.nan)
        where = (slice(c - y0, d - y0), slice(a - x0, b - x0))
        # a section unpacks the rows it needs; .data unpacks the whole CCD
        flags = np.asarray(hdus[2].section[c:d, a:b], int)
        poor = np.zeros(flags.shape, bool)
        for name in BAD:
            poor |= (flags >> hdus[2].header["MP_" + name]) & 1 == 1
        unit = scale_of(hdus) / 1000
        flux[where] = np.where(poor, np.nan, hdus[1].section[c:d, a:b] * unit)
        variance[where] = np.where(poor, np.nan, hdus[3].section[c:d, a:b] * unit**2)
    return flux, variance, wcs, (x0, y0)


def still_sources(task: tuple[Path, Row, np.ndarray]) -> tuple[np.ndarray, WCS, tuple[int, int]]:
    """Where an exposure shows a source above 4 sigma, grown by 3 pixels: 1, 0 for bare sky, -1 where it shows none."""
    path, row, sky = task
    flux, variance, wcs, corner = cut(path, sky)
    s, _ = matched(flux, variance, float(row["seeing"]) / SCALE)
    return np.where(np.isfinite(flux), binary_dilation(s > 4, iterations=3), -1).astype(np.int8), wcs, corner


def matched(flux: np.ndarray, variance: np.ndarray, width: float) -> tuple[np.ndarray, np.ndarray]:
    """Significance and weight of a star at each pixel."""
    good = np.isfinite(flux) & np.isfinite(variance) & (np.nan_to_num(variance) > 0)
    inverse = np.where(good, 1 / np.where(good, variance, 1), 0)
    line = profile(width)
    top = smeared(np.where(good, flux, 0) * inverse, line)
    weight = smeared(inverse, line**2)
    thin = weight < 0.5 * np.median(weight[weight > 0]) if (weight > 0).any() else weight <= 0
    top[thin] = weight[thin] = 0
    return np.where(weight > 0, top / np.sqrt(np.where(weight > 0, weight, 1)), 0), weight


def maps_of(task: tuple[Any, ...]) -> list[tuple[np.ndarray, np.ndarray]]:
    """Numerator and weight of one exposure on grids of offsets from the body's place, a pair for each job of planted
    bodies and grid. Sources that another group shows at the same sky are out; the body stands elsewhere there."""
    path, row, sky, others, jobs = task
    bare, variance, wcs, (x0, y0) = cut(path, sky)
    width = float(row["seeing"]) / SCALE
    coarse = np.arange(0.0, 2 * HALF, 2)
    seen, known = np.zeros((2, HALF, HALF), np.int8)
    for still, its, (cx, cy) in others:

        def there(u: np.ndarray, v: np.ndarray, its: WCS = its) -> Any:
            return its.all_world2pix(*wcs.all_pix2world(u + x0, v + y0, 0), 0)

        x, y = eased(there, coarse, coarse)
        value = map_coordinates(still, [y - cy, x - cx], order=0, cval=-1)
        seen += value == 1
        known += value >= 0
    # a place that one other exposure or none covers cannot be told from a star
    out = np.kron(binary_dilation((seen >= 2) | (known < 2), iterations=1), np.ones((2, 2), bool))

    def filtered(planted: list[Any]) -> tuple[np.ndarray, np.ndarray, float]:
        flux = bare.copy()
        for (east, north), micro in planted:
            place = moved(sky, east, north)
            px, py = (float(v) for v in wcs.all_world2pix(place[0], place[1], 0))
            i, j = round(py - y0), round(px - x0)
            if 13 <= i < 2 * HALF - 13 and 13 <= j < 2 * HALF - 13:
                flux[i - 12 : i + 13, j - 12 : j + 13] += micro * gaussian(width, px - x0 - j, py - y0 - i)
        flux[out] = np.nan
        s, weight = matched(flux, variance, width)
        spread = 1.0
        if (weight > 0).any():
            spread = max(float(np.diff(np.quantile(s[weight > 0], [0.05, 0.95]))[0]) / 3.2897, 1.0)
        return s, weight, spread

    plain = filtered([])
    maps = []
    for planted, grid in jobs:
        s, weight, spread = filtered(planted) if planted else plain
        place = moved(sky, grid[..., 0], grid[..., 1])
        x, y = wcs.all_world2pix(place[..., 0], place[..., 1], 0)
        where = [y - y0, x - x0]
        b = map_coordinates(weight / spread**2, where, order=1, cval=0.0)
        maps.append((map_coordinates(s * np.sqrt(weight) / spread**2, where, order=1, cval=0.0), b))
    return maps


def moved(sky: np.ndarray, east: Any, north: Any) -> np.ndarray:
    dec = sky[1] + np.asarray(north) / 3600
    return np.stack([sky[0] + np.asarray(east) / 3600 / np.cos(np.radians(dec)), dec], -1)


def boxes(rival: np.ndarray) -> list[tuple[float, float]]:
    """Centers of the control boxes: a lattice clear of both home boxes."""
    ticks = np.arange(-WIDE, WIDE + 1, STEP)
    return [
        (float(x), float(y))
        for y in ticks
        for x in ticks
        if min(math.hypot(x, y), math.hypot(x - rival[0], y - rival[1])) > CLEAR
    ]


def box_grid(centers: list[tuple[float, float]]) -> np.ndarray:
    ticks = np.arange(-REACH, REACH + FINE / 2, FINE)
    gx, gy = np.meshgrid(ticks, ticks)
    keep = np.hypot(gx, gy) <= REACH + 1e-9
    return np.array([np.stack([gx[keep] + x, gy[keep] + y], -1) for x, y in centers])


def read_boxes(a: np.ndarray, b: np.ndarray, floor: float) -> tuple[np.ndarray, np.ndarray]:
    """The largest significance of each box and where it stands; a box thinner than the floor reads minus infinity."""
    s = np.where(b > floor, a / np.sqrt(np.maximum(b, 1e-30)), -np.inf)
    k = s.argmax(1)
    return s[np.arange(len(s)), k], k


def score_stage(work: Path, unblind: bool) -> None:
    states, nominal = warps.family()
    plan = warps.read_rows(OUT / "plan.tsv")
    mjd = np.array([float(r["mjd_mid"]) for r in plan])
    sky = places(work, np.concatenate([states[:1], nominal[None]]), mjd)
    rival = offsets_of(sky[1], sky[0])
    print("catalogued orbit, arcsec east and north of the ZTF orbit:", rival.min(0).round(2), rival.max(0).round(2))
    files = [work / r["file"] for r in plan]
    still = parallel.ordered_map(
        still_sources, [(f, r, s) for f, r, s in zip(files, plan, sky[0], strict=True)], min_items=2
    )
    centers = boxes(rival.mean(0))
    grid = box_grid(centers)
    others = {g: [still[k] for k, r in enumerate(plan) if r["group"][0] == g[0] and r["group"] != g] for g in GROUPS}

    # one task reads a file once for the controls, the planted bodies and, when they are opened, the home boxes
    chosen = centers[:: max(1, len(centers) // 60)][:60]
    dust = {g: [(c, 10 ** (0.4 * (23.9 - m))) for c in chosen] for g, m in PLANTED.items()}
    # the box of the catalogued orbit follows that orbit from night to night
    here = box_grid([(0.0, 0.0)])[0]
    points = [np.stack([here, here + r]) for r in rival]
    tasks = [
        (
            f,
            r,
            s,
            others[r["group"]],
            [([], grid), (dust[r["group"]], box_grid(chosen)), *([([], p)] if unblind else [])],
        )
        for f, r, s, p in zip(files, plan, sky[0], points, strict=True)
    ]
    every = parallel.ordered_map(maps_of, tasks, min_items=2)
    plain, full = [m[0] for m in every], [m[1] for m in every]
    controls, bodies, floors = [], [], {}
    for g in GROUPS:
        held = [k for k, r in enumerate(plan) if r["group"] == g]
        a, b = (np.sum([plain[k][i] for k in held], 0) for i in (0, 1))
        floors[g] = 0.25 * float(np.median(b))
        s, _ = read_boxes(a, b, floors[g])
        controls += [{"group": g, "east": x, "north": y, "S": f"{v:.3f}"} for (x, y), v in zip(centers, s, strict=True)]
        a, b = (np.sum([full[k][i] for k in held], 0) for i in (0, 1))
        s, _ = read_boxes(a, b, floors[g])
        bodies += [{"group": g, "magnitude": PLANTED[g], "S": f"{v:.3f}"} for v in s]
    warps.write_rows(OUT / "controls.tsv", controls)
    warps.write_rows(OUT / "bodies.tsv", bodies)
    if unblind:
        home = [m[2] for m in every]
        rows = []
        parts = {g: [k for k, r in enumerate(plan) if r["group"] == g] for g in GROUPS}
        for name, held in {**parts, **{r["exposure"]: [k] for k, r in enumerate(plan)}}.items():
            a, b = (np.sum([home[k][i] for k in held], 0) for i in (0, 1))
            floor = floors[name] if name in floors else 0.25 * float(np.median(plain[held[0]][1]))
            s, best = read_boxes(a, b, floor)
            for i, track in enumerate(("ZTF orbit", "catalogued orbit")):
                seen = bool(np.isfinite(s[i]))
                flux = a[i, best[i]] / b[i, best[i]] if seen else math.nan
                east, north = here[best[i]] if seen else (math.nan, math.nan)
                rows.append(
                    {
                        "track": track,
                        "set": name,
                        "S": f"{s[i]:.3f}",
                        "east": f"{east:.2f}",
                        "north": f"{north:.2f}",
                        "magnitude": f"{23.9 - 2.5 * math.log10(flux):.2f}" if flux > 0 else "-",
                    }
                )
        warps.write_rows(OUT / "home.tsv", rows)
    print(report_text())


def star_fit(flux: np.ndarray, variance: np.ndarray, x: float, y: float, width: float) -> tuple[np.ndarray, np.ndarray]:
    """Height, x, y, width and sky of a round star within 7 pixels of a pixel place, and their errors, scaled up where
    the fit scatters by more than the noise and infinite where the pixels hold no star to place."""
    i, j = round(y), round(x)
    gy, gx = np.mgrid[i - 7 : i + 8, j - 7 : j + 8]
    stamp, error = flux[i - 7 : i + 8, j - 7 : j + 8], np.sqrt(np.maximum(variance[i - 7 : i + 8, j - 7 : j + 8], 0))
    good = np.isfinite(stamp) & np.isfinite(error) & (error > 0)

    def rest(p: np.ndarray) -> np.ndarray:
        shape = np.exp(-4 * math.log(2) * ((gx - p[1]) ** 2 + (gy - p[2]) ** 2) / p[3] ** 2)
        return np.asarray(((p[0] * shape + p[4] - stamp) / error)[good])

    best = least_squares(rest, [np.nanmax(stamp), x, y, width, 0.0], x_scale=[1, 1, 1, 1, 0.1])
    square = best.jac.T @ best.jac
    if good.sum() < 20 or np.linalg.matrix_rank(square) < 5:
        return best.x, np.full(5, np.inf)
    return best.x, np.sqrt(np.diag(np.linalg.inv(square)) * max(2 * best.cost / (good.sum() - 5), 1))


def plate_of(task: tuple[Path, Row, np.ndarray, np.ndarray]) -> dict[str, Any]:
    """Median offset of the fitted places of Gaia stars near the body, each moved to the date of the exposure."""
    path, row, sky, stars = task
    flux, variance, wcs, (x0, y0) = cut(path, sky)
    width = float(row["seeing"]) / SCALE
    years = (float(row["mjd_mid"]) - 57388.5) / 365.25
    now = np.stack([stars[:, 0] + stars[:, 2] * years / 3.6e6 / np.cos(np.radians(stars[:, 1]))], -1)
    now = np.concatenate([now, stars[:, 1:2] + stars[:, 3:4] * years / 3.6e6], 1)
    x, y = wcs.all_world2pix(now[:, 0], now[:, 1], 0, quiet=True)
    off = []
    for place, px, py in zip(now, x - x0, y - y0, strict=True):
        i, j = (round(float(v)) if np.isfinite(v) else -1 for v in (py, px))
        if not (8 <= i < 2 * HALF - 8 and 8 <= j < 2 * HALF - 8) or np.isnan(flux[i - 7 : i + 8, j - 7 : j + 8]).any():
            continue
        best, error = star_fit(flux, variance, float(px), float(py), width)
        if best[0] > DETECTED * error[0] and 0.7 < best[3] / width < 1.4 and math.hypot(best[1] - px, best[2] - py) < 3:
            off.append(offsets_of(np.array(wcs.all_pix2world(best[1] + x0, best[2] + y0, 0), float), place))
    held = np.array(off).reshape(-1, 2)
    mid = np.median(held, 0) if len(held) else np.full(2, np.nan)
    wide = 1.4826 * np.median(np.abs(held - mid), 0) if len(held) else np.full(2, np.nan)
    return {
        "exposure": row["exposure"],
        "group": row["group"],
        "stars": len(held),
        "east": f"{mid[0]:+.3f}",
        "north": f"{mid[1]:+.3f}",
        "scatter_east": f"{wide[0]:.3f}",
        "scatter_north": f"{wide[1]:.3f}",
    }


def plates_stage(work: Path) -> None:
    """The plates of the exposures against Gaia DR3, by stars of G 18 to 21 within 2.5 arcmin of the body."""
    states, _ = warps.family()
    plan = warps.read_rows(OUT / "plan.tsv")
    sky = places(work, states[:1], np.array([float(r["mjd_mid"]) for r in plan]))[0]
    stars = {}
    for night, k in {r["group"].split()[1] if r["group"][0] == "Y" else "1124": k for k, r in enumerate(plan)}.items():
        place = work / f"gaia-{night}.csv"
        if not place.exists():
            query = (
                "select ra, dec, pmra, pmdec from gaiadr3.gaia_source where phot_g_mean_mag between 18 and 21"
                " and pmra is not null and 1 = contains(point('ICRS', ra, dec), "
                f"circle('ICRS', {sky[k][0]:.5f}, {sky[k][1]:.5f}, 0.042))"
            )
            form = {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": query}
            place.write_bytes(warps.get(GAIA, urllib.parse.urlencode(form).encode()))
        stars[night] = np.loadtxt(place, delimiter=",", skiprows=1, ndmin=2)
    tasks = [
        (work / r["file"], r, s, stars[r["group"].split()[1] if r["group"][0] == "Y" else "1124"])
        for r, s in zip(plan, sky, strict=True)
    ]
    warps.write_rows(OUT / "plates.tsv", parallel.ordered_map(plate_of, tasks, min_items=2))


def center_of(task: tuple[Path, Row, np.ndarray, list[Any]]) -> dict[str, Any]:
    """One exposure by itself, no source taken out: a round star and a flat sky fitted within 1.2 arcsec of the place,
    and the share of the star's light at pixels where the other group shows a source."""
    path, row, sky, others = task
    flux, variance, wcs, (x0, y0) = cut(path, sky)
    width = float(row["seeing"]) / SCALE
    x, y = (float(v) for v in wcs.all_world2pix(sky[0], sky[1], 0))
    i, j = round(y - y0), round(x - x0)
    gy, gx = np.mgrid[i - 7 : i + 8, j - 7 : j + 8]
    best, spread = star_fit(flux, variance, x - x0, y - y0, width)
    if not best[0] > DETECTED * spread[0]:
        raise ValueError(f"exposure {row['exposure']} shows no star at the place, so it measures none")
    place = np.array([float(v) for v in wcs.all_pix2world(best[1] + x0, best[2] + y0, 0)])
    east, north = offsets_of(place, sky)
    total = best[0] * math.pi * best[3] ** 2 / (4 * math.log(2))
    ra, dec = wcs.all_pix2world(gx + x0, gy + y0, 0)
    seen = np.zeros(gx.shape)
    for still, its, (cx, cy) in others:
        u, v = its.all_world2pix(ra, dec, 0)
        seen += map_coordinates(still, [v - cy, u - cx], order=0, cval=-1) == 1
    light = np.exp(-4 * math.log(2) * ((gx + x0 - x) ** 2 + (gy + y0 - y) ** 2) / width**2)
    return {
        "exposure": row["exposure"],
        "group": row["group"],
        "mjd_mid": row["mjd_mid"],
        "ra": f"{place[0]:.7f}",
        "dec": f"{place[1]:.7f}",
        "east": f"{east:.3f}",
        "north": f"{north:.3f}",
        "axis_error": f"{math.hypot(spread[1], spread[2]) / math.sqrt(2) * SCALE:.3f}",
        "magnitude": f"{23.9 - 2.5 * math.log10(total):.3f}" if total > 0 else "-",
        "width": f"{abs(best[3]) * SCALE:.3f}",
        "seeing": row["seeing"],
        "under_a_source": f"{float((light * (seen >= 2)).sum() / light.sum()):.3f}",
    }


def centers_stage(work: Path) -> None:
    states, _ = warps.family()
    plan = warps.read_rows(OUT / "plan.tsv")
    sky = places(work, states[:1], np.array([float(r["mjd_mid"]) for r in plan]))[0]
    files = [work / r["file"] for r in plan]
    tasks = [(f, r, s) for f, r, s in zip(files, plan, sky, strict=True)]
    still = parallel.ordered_map(still_sources, tasks, min_items=2)
    rest = [
        [still[k] for k, o in enumerate(plan) if o["group"][0] == r["group"][0] and o["group"] != r["group"]]
        for r in plan
    ]
    rows = parallel.ordered_map(center_of, [(*t, o) for t, o in zip(tasks, rest, strict=True)], min_items=2)
    warps.write_rows(OUT / "centers.tsv", rows)


def fitted(
    work: Path, start: np.ndarray, sets: list[tuple[Any, ...]]
) -> tuple[np.ndarray, np.ndarray, list[np.ndarray]]:
    """State, covariance and residuals in arcsec of the orbit through sets of (times, places, site, one-axis error)."""
    step = np.array([1e-5, 1e-5, 1e-5, 1e-8, 1e-8, 1e-8])

    def rest(states: np.ndarray) -> list[np.ndarray]:
        return [offsets_of(places(work, states, mjd, site, True), sky) for mjd, sky, site, _ in sets]

    def whole(off: list[np.ndarray]) -> np.ndarray:
        return np.concatenate([(o / s[3]).reshape(len(o), -1) for o, s in zip(off, sets, strict=True)], 1)

    state = start.copy()
    for _ in range(8):
        r = whole(rest(np.concatenate([state[None], state + np.diag(step), state - np.diag(step)])))
        slope = ((r[1:7] - r[7:13]) / 2).T
        move = np.linalg.lstsq(slope, -r[0], rcond=1e-14)[0]
        state = state + move * step
        if np.abs(slope @ move).max() < 1e-3:
            break
    else:
        raise ValueError("the fit does not settle")
    cov = np.linalg.inv(slope.T @ slope) * np.outer(step, step)
    return state, cov, [-o[0] for o in rest(state[None])]


def spread_of(state: np.ndarray, cov: np.ndarray) -> np.ndarray:
    """Six states one error away along the axes of the covariance; their offsets add in squares."""
    scale = np.sqrt(np.diag(cov))
    w, v = np.linalg.eigh(cov / np.outer(scale, scale))
    return np.asarray(state + (scale[:, None] * v * np.sqrt(np.clip(w, 0, None))).T)


def one_fit(task: tuple[Any, ...]) -> tuple[Row, list[np.ndarray]]:
    """A named fit, its distance from the ZTF orbit over the nights of each span, and its residuals."""
    work, name, sets, spans = task
    states, nominal = warps.family()
    state, cov, off = fitted(work, nominal, sets)
    row = {
        "fit": name,
        "chi2": f"{sum(((o / s[3]) ** 2).sum() for o, s in zip(off, sets, strict=True)):.1f}",
        "terms": str(2 * sum(len(o) for o in off) - 6),
        "published_rms": f"{np.sqrt((off[0] ** 2).mean()):.3f}",
        "subaru_rms": f"{np.sqrt((off[1] ** 2).mean()):.3f}" if len(off) > 1 else "-",
    }
    for label, days in spans.items():
        track = places(work, np.concatenate([state[None], states[:1], spread_of(state, cov)]), days, HALEAKALA, True)
        far = offsets_of(track, track[0])
        row[f"{label}: from the ZTF orbit"] = f"{np.hypot(*far[1].T).max():.3f}"
        row[f"{label}: one sigma"] = f"{np.sqrt((far[2:] ** 2).sum((0, 2))).max():.3f}"
    return row, off


def month_left_out(task: tuple[Any, ...]) -> Row:
    """An orbit that has not seen a month against each place of that month."""
    work, name, sets, mjd, sky = task
    _, nominal = warps.family()
    state, cov, _ = fitted(work, nominal, sets)
    track = places(work, np.concatenate([state[None], nominal[None], spread_of(state, cov)]), mjd, SUBARU, True)
    each, arms = offsets_of(sky, track[0]), offsets_of(track[2:], track[0])

    def gap(miss: np.ndarray, arm: np.ndarray) -> float:
        return float(np.sqrt(miss @ np.linalg.solve(arm.T @ arm + np.eye(2) * FRAMES**2, miss)))

    miss, arm = np.median(each, 0), arms.mean(1)
    return {
        "month_left_out": name,
        "east": f"{miss[0]:+.3f}",
        "north": f"{miss[1]:+.3f}",
        "error_east": f"{np.sqrt((arm[:, 0] ** 2).sum()):.3f}",
        "error_north": f"{np.sqrt((arm[:, 1] ** 2).sum()):.3f}",
        "gap_in_errors": f"{gap(miss, arm):.2f}",
        "largest_miss_of_one_exposure": f"{np.hypot(*each.T).max():.3f}",
        "largest_gap_of_one_exposure": f"{max(gap(e, arms[:, i]) for i, e in enumerate(each)):.2f}",
        "from_the_catalogued_orbit": f"{math.hypot(*np.median(offsets_of(sky, track[1]), 0)):.2f}",
    }


def orbit_stage(work: Path) -> None:
    """One orbit through the published places and the Subaru places, from the catalogued orbit as the start."""
    states, _ = warps.family()

    def table(name: str) -> tuple[np.ndarray, np.ndarray]:
        rows = warps.read_rows(OUT / name)
        return np.array([float(r["mjd_mid"]) for r in rows]), np.array(
            [[float(r["ra"]), float(r["dec"])] for r in rows]
        )

    old = (*table("published.tsv"), HALEAKALA, PUBLISHED)
    mjd, sky = table("centers.tsv")
    late = mjd > 57700
    warp_days = np.array(sorted({math.floor(float(r["mjd"])) for r in warps.read_rows(warps.OUT / "plan.tsv")}), float)
    spans = {"Pan-STARRS 2009 to 2013": warp_days, "ZTF 2018 to 2019": np.arange(58340.0, 58860.0, 30.0)}
    # the first call fetches the planets' tables, before several workers would
    middles = np.array([days[len(days) // 2] for days in spans.values()])
    stacks = [
        (middles[[k]], place[None], HALEAKALA, STACKS)
        for k, place in enumerate(places(work, states[:1], middles, HALEAKALA, True)[0])
    ]
    fits = [("published alone", [old])]
    for name, side in {"": (0, 0), "east": (1, 0), "west": (-1, 0), "north": (0, 1), "south": (0, -1)}.items():
        there = sky.copy()
        there[late] = [moved(p, *side) for p in there[late]]
        fits.append((f"with Subaru moved {name}" if name else "with Subaru", [old, (mjd, there, SUBARU, FRAMES)]))
    fits.append((BOTH, [old, (mjd, sky, SUBARU, FRAMES), *stacks]))
    done = parallel.ordered_map(one_fit, [(work, name, sets, spans) for name, sets in fits], min_items=2)
    warps.write_rows(OUT / "orbit-fits.tsv", [row for row, _ in done])
    off = done[1][1]
    kept = [("published", m, o) for m, o in zip(old[0], off[0], strict=True)]
    kept += [("Subaru", m, o) for m, o in zip(mjd, off[1], strict=True)]
    lines = [{"set": a, "mjd_mid": f"{m:.6f}", "east": f"{o[0]:+.3f}", "north": f"{o[1]:+.3f}"} for a, m, o in kept]
    warps.write_rows(OUT / "orbit-residuals.tsv", lines)
    months = [
        (work, name, [old, (mjd[~out], sky[~out], SUBARU, FRAMES)], mjd[out], sky[out])
        for name, out in {"2016-10": ~late, "2016-11": late}.items()
    ]
    warps.write_rows(OUT / "left-out.tsv", parallel.ordered_map(month_left_out, months, min_items=2))


def report_text() -> str:
    plan = warps.read_rows(OUT / "plan.tsv")
    controls, bodies = warps.read_rows(OUT / "controls.tsv"), warps.read_rows(OUT / "bodies.tsv")
    home = warps.read_rows(OUT / "home.tsv") if (OUT / "home.tsv").exists() else []
    lines = []
    for g in GROUPS:
        s = np.array([float(r["S"]) for r in controls if r["group"] == g])
        used = s[np.isfinite(s)]
        planted = np.array([float(r["S"]) for r in bodies if r["group"] == g])
        lines.append(f"{g}: {sum(r['group'] == g for r in plan)} exposures, {len(used)} of {len(s)} control boxes, ")
        lines[-1] += f"median {np.median(used):.2f}, largest {used.max():.2f}; planted {PLANTED[g]}: "
        lines[-1] += f"{(planted > used.max()).sum()} of {len(planted)} above, median S {np.median(planted):.1f}"
    for r in home:
        lines.append("{track}, {set}: S {S} at {east} east, {north} north of it, magnitude {magnitude}".format(**r))
    if not home:
        lines.append("home boxes withheld")
    if (OUT / "centers.tsv").exists():
        rows = warps.read_rows(OUT / "centers.tsv")
        far = [math.hypot(float(r["east"]), float(r["north"])) for r in rows]
        lines.append(f"fitted one by one: {len(rows)} exposures, farthest {max(far):.3f} arcsec from the ZTF orbit")
        for g in GROUPS:
            some = [r for r in rows if r["group"] == g]
            east, north, light = (np.median([float(r[k]) for r in some]) for k in ("east", "north", "magnitude"))
            share = [float(r["under_a_source"]) for r in some]
            lines.append(f"  {g}: median {east:+.3f} east, {north:+.3f} north, magnitude {light:.2f}, ")
            lines[-1] += f"{min(share):.2f} to {max(share):.2f} of its light under a source of the other group"
    if (OUT / "orbit-fits.tsv").exists():
        for r in warps.read_rows(OUT / "orbit-fits.tsv"):
            lines.append("orbit, " + "; ".join(f"{k} {v}" for k, v in r.items()).removeprefix("fit "))
    for name in ("left-out", "plates"):
        if (OUT / f"{name}.tsv").exists():
            lines += [
                f"{name}: " + "; ".join(f"{k} {v}" for k, v in r.items()) for r in warps.read_rows(OUT / f"{name}.tsv")
            ]
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    sub = parser.add_subparsers(dest="stage", required=True)
    score = sub.add_parser("score")
    score.add_argument("work", type=Path)
    score.add_argument("--open", action="store_true")
    sub.add_parser("centers").add_argument("work", type=Path)
    sub.add_parser("orbit").add_argument("work", type=Path)
    sub.add_parser("plates").add_argument("work", type=Path)
    sub.add_parser("report").add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    # glibc reads these when a process starts, so they reach the workers and not this process
    os.environ.update({k: os.environ.get(k, v) for k, v in KEEP_MEMORY.items()})
    if args.stage == "score":
        score_stage(args.work, args.open)
        return 0
    stages = {"centers": centers_stage, "orbit": orbit_stage, "plates": plates_stage}
    if args.stage in stages:
        stages[args.stage](args.work)
        return 0
    text, place = report_text(), OUT / "report.txt"
    if args.check:
        same = place.read_text() == text
        print("the retained text" if same else "the text differs from the retained one")
        return 0 if same else 1
    place.write_text(text)
    print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
