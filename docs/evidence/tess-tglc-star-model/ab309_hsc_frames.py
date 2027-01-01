"""(2015 AB309) in calibrated single exposures of Subaru's Hyper Suprime-Cam of 2016, in the frame that moves with it.

  ab309_hsc_frames.py score WORK [--open]   control boxes and planted bodies and, with --open, the two home boxes
  ab309_hsc_frames.py centers WORK         the fitted place and brightness in each exposure, read after the home boxes
  ab309_hsc_frames.py report [--check]      the text of the retained tables

WORK holds the CORR files of plan.tsv (HSC Legacy Archive, release HSCLA2020, an account of its own) and vectors/, the
Horizons answers, fetched when absent. Needs numpy, scipy and astropy.
"""

from __future__ import annotations

import argparse
import math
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
from scipy.ndimage import binary_dilation, map_coordinates
from scipy.optimize import least_squares
from scipy.signal import fftconvolve

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "gororoba_quantum")]
import ab309_ps1_warps as warps  # noqa: E402

import parallel  # noqa: E402

orbits = warps.orbits
OUT = HERE / "ab309-hsc-frames"
SPAN = {"START_TIME": "'2014-12-01'", "STOP_TIME": "'2017-02-01'", "STEP_SIZE": "'1d'"}
SUBARU = (-155.4761, 19.8255, 4163.0)
AU_M = 1.495978707e11
SCALE = 0.168
HALF = 800
GROUPS = ("Y 1006", "Y 1007", "z early", "z late")
# pixels flagged by the pipeline as bad, saturated, interpolated, struck, at the edge or without data
BAD = ("BAD", "SAT", "INTRP", "CR", "EDGE", "NO_DATA", "SUSPECT")
REACH, FINE = 1.5, 0.1
STEP, WIDE, CLEAR = 4.0, 56.0, 6.0
PLANTED = {"Y 1006": 22.4, "Y 1007": 22.4, "z early": 22.5, "z late": 22.5}
Row = dict[str, str]


def planets_of(work: Path) -> Any:
    def path(name: str) -> Path:
        place = work / "vectors" / name
        if not place.exists():
            place.parent.mkdir(parents=True, exist_ok=True)
            query = {**orbits.vector_query(name.removeprefix("vec-")), **SPAN}
            place.write_bytes(warps.get(warps.HORIZONS + urllib.parse.urlencode(query)))
        return place

    return orbits.Planets(path)


def places(work: Path, states: np.ndarray, mjd_utc: np.ndarray) -> np.ndarray:
    """RA and Dec (state, time, 2) as seen from Subaru, whose place on the Earth moves the body by up to 0.3 arcsec."""
    times = Time(mjd_utc, format="mjd", scale="utc")
    jd = np.asarray(times.tdb.jd)
    planets = planets_of(work)
    unit = planets.places_of(states, orbits.EPOCH, jd)
    far = np.zeros((len(states), len(jd)))
    for i, r, _ in planets.integrate(states, orbits.EPOCH, jd):
        far[:, i] = np.linalg.norm(r - planets.spline["399"](jd[i]), axis=-1)
    site = EarthLocation.from_geodetic(*SUBARU)
    here = np.asarray(site.get_gcrs_posvel(times)[0].xyz.to_value("m")).T / AU_M
    seen = unit * far[..., None] - here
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


def gaussian(width: float, x: float = 0.0, y: float = 0.0) -> np.ndarray:
    """A round star of this full width in pixels, of unit sum."""
    gy, gx = np.mgrid[-12:13, -12:13]
    out = np.exp(-((gx - x) ** 2 + (gy - y) ** 2) * 4 * math.log(2) / width**2)
    return np.asarray(out / out.sum())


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
        flags = np.asarray(hdus[2].data[c:d, a:b], int)
        poor = np.zeros(flags.shape, bool)
        for name in BAD:
            poor |= (flags >> hdus[2].header["MP_" + name]) & 1 == 1
        unit = scale_of(hdus) / 1000
        flux[where] = np.where(poor, np.nan, hdus[1].data[c:d, a:b] * unit)
        variance[where] = np.where(poor, np.nan, hdus[3].data[c:d, a:b] * unit**2)
    return flux, variance, wcs, (x0, y0)


def still_sources(task: tuple[Path, Row, np.ndarray]) -> tuple[np.ndarray, WCS, tuple[int, int]]:
    """Where an exposure shows a source above 4 sigma, grown by 3 pixels; NaN where it shows no sky."""
    path, row, sky = task
    flux, variance, wcs, corner = cut(path, sky)
    s, _ = matched(flux, variance, float(row["seeing"]) / SCALE)
    return np.where(np.isfinite(flux), binary_dilation(s > 4, iterations=3), np.nan), wcs, corner


def matched(flux: np.ndarray, variance: np.ndarray, width: float) -> tuple[np.ndarray, np.ndarray]:
    """Significance and weight of a star at each pixel."""
    good = np.isfinite(flux) & np.isfinite(variance) & (np.nan_to_num(variance) > 0)
    inverse = np.where(good, 1 / np.where(good, variance, 1), 0)
    shape = gaussian(width)
    top = fftconvolve(np.where(good, flux, 0) * inverse, shape, mode="same")
    weight = np.clip(fftconvolve(inverse, shape**2, mode="same"), 0, None)
    thin = weight < 0.5 * np.median(weight[weight > 0]) if (weight > 0).any() else weight <= 0
    top[thin] = weight[thin] = 0
    return np.where(weight > 0, top / np.sqrt(np.where(weight > 0, weight, 1)), 0), weight


def maps_of(task: tuple[Any, ...]) -> tuple[np.ndarray, np.ndarray]:
    """Numerator and weight of one exposure on the grid of offsets from the body's place. Sources that another group
    shows at the same sky are out; the body itself stands elsewhere there."""
    path, row, sky, others, planted, grid = task
    flux, variance, wcs, (x0, y0) = cut(path, sky)
    width = float(row["seeing"]) / SCALE
    for (east, north), micro in planted:
        place = moved(sky, east, north)
        x, y = (float(v) for v in wcs.all_world2pix(place[0], place[1], 0))
        i, j = round(y - y0), round(x - x0)
        if 13 <= i < 2 * HALF - 13 and 13 <= j < 2 * HALF - 13:
            flux[i - 12 : i + 13, j - 12 : j + 13] += micro * gaussian(width, x - x0 - j, y - y0 - i)
    coarse = np.arange(0, 2 * HALF, 2)
    gx, gy = np.meshgrid(coarse, coarse)
    ra, dec = wcs.all_pix2world(gx + x0, gy + y0, 0)
    seen, known = np.zeros(gx.shape), np.zeros(gx.shape)
    for still, its, (cx, cy) in others:
        x, y = its.all_world2pix(ra, dec, 0)
        value = map_coordinates(still, [y - cy, x - cx], order=0, cval=np.nan)
        seen += np.nan_to_num(value)
        known += np.isfinite(value)
    # a place that one other exposure or none covers cannot be told from a star
    out = binary_dilation((seen >= 2) | (known < 2), iterations=1)
    flux[np.kron(out, np.ones((2, 2), bool))] = np.nan
    s, weight = matched(flux, variance, width)
    spread = (
        max(float(np.diff(np.quantile(s[weight > 0], [0.05, 0.95]))[0]) / 3.2897, 1.0) if (weight > 0).any() else 1.0
    )
    place = moved(sky, grid[..., 0], grid[..., 1])
    x, y = wcs.all_world2pix(place[..., 0].ravel(), place[..., 1].ravel(), 0)
    where = [y - y0, x - x0]
    b = map_coordinates(weight / spread**2, where, order=1, cval=0.0)
    a = map_coordinates(s * np.sqrt(weight) / spread**2, where, order=1, cval=0.0)
    return a.reshape(grid.shape[:-1]), b.reshape(grid.shape[:-1])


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

    def summed(points: np.ndarray, planted: dict[str, list[Any]]) -> list[tuple[np.ndarray, np.ndarray]]:
        tasks = [
            (f, r, s, others[r["group"]], planted.get(r["group"], []), points)
            for f, r, s in zip(files, plan, sky[0], strict=True)
        ]
        return list(parallel.ordered_map(maps_of, tasks, min_items=2))

    plain = summed(grid, {})
    chosen = centers[:: max(1, len(centers) // 60)][:60]
    dust = {g: [(c, 10 ** (0.4 * (23.9 - m))) for c in chosen] for g, m in PLANTED.items()}
    full = summed(box_grid(chosen), dust)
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
        points = box_grid([(0.0, 0.0), (float(rival.mean(0)[0]), float(rival.mean(0)[1]))])
        home = summed(points, {})
        rows = []
        parts = {g: [k for k, r in enumerate(plan) if r["group"] == g] for g in GROUPS}
        for name, held in {**parts, **{r["exposure"]: [k] for k, r in enumerate(plan)}}.items():
            a, b = (np.sum([home[k][i] for k in held], 0) for i in (0, 1))
            s, best = read_boxes(a, b, floors[name] if name in floors else 0.0)
            for i, track in enumerate(("ZTF orbit", "catalogued orbit")):
                flux = a[i, best[i]] / b[i, best[i]] if b[i, best[i]] > 0 else math.nan
                east, north = points[i, best[i]]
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


def center_of(task: tuple[Path, Row, np.ndarray, list[Any]]) -> dict[str, Any]:
    """One exposure by itself, no source taken out: a round star and a flat sky fitted within 1.2 arcsec of the place,
    and the share of the star's light at pixels where the other group shows a source."""
    path, row, sky, others = task
    flux, variance, wcs, (x0, y0) = cut(path, sky)
    width = float(row["seeing"]) / SCALE
    x, y = (float(v) for v in wcs.all_world2pix(sky[0], sky[1], 0))
    i, j = round(y - y0), round(x - x0)
    gy, gx = np.mgrid[i - 7 : i + 8, j - 7 : j + 8]
    stamp, error = flux[i - 7 : i + 8, j - 7 : j + 8], np.sqrt(variance[i - 7 : i + 8, j - 7 : j + 8])
    good = np.isfinite(stamp) & np.isfinite(error)

    def rest(p: np.ndarray) -> np.ndarray:
        shape = np.exp(-4 * math.log(2) * ((gx + x0 - p[1]) ** 2 + (gy + y0 - p[2]) ** 2) / p[3] ** 2)
        return np.asarray(((p[0] * shape + p[4] - stamp) / error)[good])

    best = least_squares(rest, [np.nanmax(stamp), x, y, width, 0.0], x_scale=[1, 1, 1, 1, 0.1])
    spread = np.sqrt(np.diag(np.linalg.inv(best.jac.T @ best.jac)))
    place = np.array([float(v) for v in wcs.all_pix2world(best.x[1], best.x[2], 0)])
    east, north = offsets_of(place, sky)
    total = best.x[0] * math.pi * best.x[3] ** 2 / (4 * math.log(2))
    ra, dec = wcs.all_pix2world(gx + x0, gy + y0, 0)
    seen = np.zeros(gx.shape)
    for still, its, (cx, cy) in others:
        u, v = its.all_world2pix(ra, dec, 0)
        seen += np.nan_to_num(map_coordinates(still, [v - cy, u - cx], order=0, cval=np.nan))
    light = np.exp(-4 * math.log(2) * ((gx + x0 - x) ** 2 + (gy + y0 - y) ** 2) / width**2)
    return {
        "exposure": row["exposure"],
        "group": row["group"],
        "mjd_mid": row["mjd_mid"],
        "ra": f"{place[0]:.7f}",
        "dec": f"{place[1]:.7f}",
        "east": f"{east:.3f}",
        "north": f"{north:.3f}",
        "error": f"{math.hypot(spread[1], spread[2]) / math.sqrt(2) * SCALE:.3f}",
        "magnitude": f"{23.9 - 2.5 * math.log10(total):.3f}" if total > 0 else "-",
        "width": f"{abs(best.x[3]) * SCALE:.3f}",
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
        lines.append("{track}, {set}: S {S} at {east} east, {north} north, magnitude {magnitude}".format(**r))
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
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    sub = parser.add_subparsers(dest="stage", required=True)
    score = sub.add_parser("score")
    score.add_argument("work", type=Path)
    score.add_argument("--open", action="store_true")
    sub.add_parser("centers").add_argument("work", type=Path)
    sub.add_parser("report").add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    if args.stage == "score":
        score_stage(args.work, args.open)
        return 0
    if args.stage == "centers":
        centers_stage(args.work)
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
