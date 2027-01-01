"""Read (2015 AB309) at the places its ZTF orbit had in 2010 to 2014, in public Pan-STARRS single exposures.

  ab309_ps1_warps.py family WORK CLONES GEOM VECTORS   the orbits within 3 arcsec of the best ZTF track (family.tsv.gz)
  ab309_ps1_warps.py plan WORK      the warps that hold the body, and the other nights that serve as their references
  ab309_ps1_warps.py fetch WORK     those warps, with size and sha256
  ab309_ps1_warps.py score WORK [--open]   control cells, planted bodies and, with --open, the home cell
  ab309_ps1_warps.py nights WORK    the early home cell with each night left out, and the stacked profile
  ab309_ps1_warps.py stars WORK     the share of a real star's light that the Gaussian filter keeps
  ab309_ps1_warps.py report [--check]      the text of the retained tables

WORK is a scratch directory. The record is PREDICTIONS-ab309-ps1-warps.md. A warp is one exposure resampled to 0.25
arcsec on the sky cell that all exposures of a place share, so a reference from other nights needs no second resampling.
Places are geocentric, which is off by at most 0.23 arcsec at 38 au.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import csv
import gzip
import hashlib
import io
import math
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import warnings
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS, FITSFixedWarning
from scipy.ndimage import binary_dilation, map_coordinates, maximum_filter
from scipy.optimize import least_squares
from scipy.signal import fftconvolve

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "gororoba_quantum")]
import ab309_ztf_family as orbits  # noqa: E402

import parallel  # noqa: E402

OUT = HERE / "ab309-ps1-warps"
ARCHIVE = "https://ps1images.stsci.edu"
LISTING = f"{ARCHIVE}/cgi-bin/ps1filenames.py"
HORIZONS = "https://ssd.jpl.nasa.gov/api/horizons.api?"
AGENT = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:146.0) Gecko/20100101 Firefox/146.0"}
SPAN = {"START_TIME": "'2009-05-01'", "STOP_TIME": "'2015-09-01'", "STEP_SIZE": "'1d'"}
BEST = 15909
REACH = 3.0
JD0 = 2400000.5
# Before this date the ZTF orbit and the catalogued orbit lie 7 to 89 arcsec apart; after it they agree within 5.
SPLIT = 56700.0
FILTERS = ("g", "r", "i")
# r minus the filter's magnitude: g - r as the ZTF stack measured it, r - i of a neutral to red surface assumed
COLOR = {"g": -0.42, "r": 0.0, "i": 0.20}
REFERENCES = 4
APART = 30.0
STEP, CELLS = 30.0, 6
HALF = 860
SCALE = 0.25
BLOCK, CLIP = 32, 5.0
MAGNITUDES = (22.27, 22.8, 23.3)
LIMIT_BYTES = 8 * 10**9
HALVES = ("first eight", "last eight")

Row = dict[str, str]


def get(url: str, data: bytes | None = None, kind: str = "") -> bytes:
    """One answer of a public service; a name the archive does not hold ends the run."""
    reason = ""
    for attempt in range(6):
        head = {**AGENT, **({"Content-Type": kind} if kind else {})}
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=head), timeout=180) as answer:  # noqa: S310
                return bytes(answer.read())
        except urllib.error.HTTPError as error:
            if error.code in (400, 404):
                raise
            reason = f"HTTP {error.code}"
        except OSError as error:
            reason = repr(error)
        time.sleep(5 * (attempt + 1))
    raise OSError(f"{url}: {reason}")


def write_rows(path: Path, rows: list[dict[str, Any]]) -> None:
    text = io.StringIO()
    out = csv.DictWriter(text, list(rows[0]), delimiter="\t", lineterminator="\n")
    out.writeheader()
    out.writerows(rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.getvalue())


def read_rows(path: Path) -> list[Row]:
    with path.open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def family_stage(clones: Path, geom: Path, vectors: Path) -> None:
    """Orbits of the ZTF clone set whose whole track stays within REACH of the best one, as states at the epoch."""
    z, g = np.load(clones)["z"], np.load(geom)
    planets = orbits.Planets(lambda name: vectors / name / "data")
    times = g["t"][np.linspace(0, len(g["t"]) - 1, 24).astype(int)]
    states = g["state0"] + z @ g["J"]
    track = np.concatenate([planets.places_of(s, orbits.EPOCH, times) for s in np.array_split(states, 32)])
    far = np.linalg.norm(track - track[BEST], axis=-1).max(1) * orbits.ARCSEC_PER_RADIAN
    keep = np.nonzero(far <= REACH)[0]
    order = [BEST, *(int(k) for k in keep if k != BEST)]
    lines = ["clone\tx\ty\tz\tvx\tvy\tvz"]
    lines += ["\t".join([str(k), *(repr(float(v)) for v in states[k])]) for k in order]
    lines.append("\t".join(["nominal", *(repr(float(v)) for v in g["state0"])]))
    OUT.mkdir(exist_ok=True)
    with gzip.GzipFile(OUT / "family.tsv.gz", "wb", mtime=0) as f:
        f.write(("\n".join(lines) + "\n").encode())
    print("orbits", len(order))


def family() -> tuple[np.ndarray, np.ndarray]:
    """States of the family, the best orbit first, and the state of the catalogued orbit."""
    with gzip.open(OUT / "family.tsv.gz", "rt") as f:
        rows = [line.split("\t") for line in f.read().splitlines()[1:]]
    return np.array([r[1:] for r in rows[:-1]], float), np.array(rows[-1][1:], float)


def planets_of(work: Path) -> orbits.Planets:
    def path(name: str) -> Path:
        place = work / "vectors" / name
        if not place.exists():
            place.parent.mkdir(parents=True, exist_ok=True)
            query = {**orbits.vector_query(name.removeprefix("vec-")), **SPAN}
            place.write_bytes(get(HORIZONS + urllib.parse.urlencode(query)))
        return place

    return orbits.Planets(path)


def listing(sky: np.ndarray) -> list[Row]:
    """Every warp of the three filters whose sky cell holds one of the places."""
    rows: list[Row] = []
    mark = "warp-places"
    for part in np.array_split(sky, math.ceil(len(sky) / 100)):
        fields = {"filters": "".join(FILTERS), "type": "warp"}
        body = "".join(
            f'--{mark}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n' for k, v in fields.items()
        )
        body += f'--{mark}\r\nContent-Disposition: form-data; name="file"; filename="places.txt"\r\n'
        body += "Content-Type: text/plain\r\n\r\n" + "".join(f"{a:.6f} {d:.6f}\n" for a, d in part)
        text = get(LISTING, f"{body}\r\n--{mark}--\r\n".encode(), f"multipart/form-data; boundary={mark}").decode()
        rows += csv.DictReader(io.StringIO(text), delimiter=" ")
    return rows


def spread_out(times: np.ndarray, own: float) -> list[int]:
    """Up to REFERENCES exposures of different nights, each APART days or more from the exposure itself."""
    nights: dict[int, int] = {}
    for k in np.argsort(times):
        if abs(times[k] - own) >= APART:
            nights.setdefault(int(times[k]), int(k))
    held = list(nights.values())
    if len(held) <= REFERENCES:
        return held
    return [held[round(i)] for i in np.linspace(0, len(held) - 1, REFERENCES)]


def plan_stage(work: Path) -> None:
    states, _ = family()
    planets = planets_of(work)
    grid = np.arange(JD0 + 55000, JD0 + 57035, 2.0)
    sky = orbits.radec_of(planets.places_of(states[:1], orbits.EPOCH, grid)[0])
    cells: dict[tuple[str, str, str], dict[str, float]] = defaultdict(dict)
    near: dict[str, tuple[str, str, str]] = {}
    for r in listing(sky):
        key = r["projcell"], r["subcell"], r["filter"]
        cells[key][r["filename"]] = float(r["mjd"])
        k = int(np.argmin(np.abs(sky - [float(r["ra"]), float(r["dec"])]).sum(1)))
        if abs(float(r["mjd"]) + JD0 - grid[k]) <= 1.01:
            near[r["filename"]] = key
    rows = []
    for name in sorted(near, key=lambda n: (cells[near[n]][n], n)):
        held = cells[near[name]]
        names = sorted(held)
        others = [names[k] for k in spread_out(np.array([held[n] for n in names]), held[name])]
        rows.append({"filter": near[name][2], "mjd": held[name], "warp": name, "references": ",".join(others)})
    write_rows(OUT / "plan.tsv", rows)
    files = {r["warp"] for r in rows} | {n for r in rows for n in str(r["references"]).split(",") if n}
    print("exposures", len(rows), "files", len(files))


def local(work: Path, name: str) -> Path:
    short = name.rsplit("/", 1)[-1]
    if not short.startswith("rings.v3.skycell.") or not short.endswith(".fits"):
        raise ValueError(f"unexpected archive name {name}")
    return work / "warps" / short


def size_of(url: str) -> int:
    """The size that the archive states for a file, without its bytes."""
    with urllib.request.urlopen(urllib.request.Request(url, method="HEAD", headers=AGENT), timeout=60) as answer:  # noqa: S310
        return int(answer.headers["Content-Length"])


def fetch_stage(work: Path) -> None:
    """Every warp of the plan; a file's stated size is taken from the limit before its first byte is asked for."""
    plan = read_rows(OUT / "plan.tsv")
    files = sorted({r["warp"] for r in plan} | {n for r in plan for n in r["references"].split(",") if n})
    (work / "warps").mkdir(parents=True, exist_ok=True)
    spent = sum(p.stat().st_size for p in (work / "warps").glob("*.fits"))
    turn = threading.Lock()

    def one(name: str) -> dict[str, Any]:
        nonlocal spent
        path = local(work, name)
        if not path.exists():
            size = size_of(ARCHIVE + name)
            with turn:
                if spent + size > LIMIT_BYTES:
                    raise RuntimeError("the byte limit of the record is reached")
                spent += size
            body = get(ARCHIVE + name)
            if len(body) != size:
                raise OSError(f"{name}: {len(body)} bytes, {size} stated")
            path.with_suffix(".part").write_bytes(body)
            path.with_suffix(".part").rename(path)
        body = path.read_bytes()
        return {"warp": name, "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()}

    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        rows = list(pool.map(one, files))
    write_rows(OUT / "manifest.tsv", rows)
    print("files", len(rows), "bytes", sum(r["bytes"] for r in rows))


def cut(path: Path, sky: np.ndarray, corner: tuple[int, int] | None = None) -> tuple[np.ndarray, Any, tuple[int, int]]:
    """The square of 2 HALF pixels about a place, in flux at zero point 25, NaN outside the exposure."""
    with warnings.catch_warnings(), fits.open(path) as hdus:
        warnings.simplefilter("ignore", FITSFixedWarning)
        hdu = next(h for h in hdus if h.header.get("NAXIS") == 2)
        header = hdu.header
        wcs = WCS(header)
        if corner is None:
            x, y = wcs.all_world2pix(sky[0], sky[1], 0)
            corner = round(float(x)) - HALF, round(float(y)) - HALF
        data = np.full((2 * HALF, 2 * HALF), np.nan)
        x0, y0 = corner
        ny, nx = hdu.data.shape
        a, b, c, d = max(x0, 0), min(x0 + 2 * HALF, nx), max(y0, 0), min(y0 + 2 * HALF, ny)
        if a < b and c < d:
            data[c - y0 : d - y0, a - x0 : b - x0] = hdu.data[c:d, a:b]
    zero = float(header["FPA.ZP"]) + 2.5 * math.log10(float(header["EXPTIME"]))
    return data * 10 ** (0.4 * (25.0 - zero)), (wcs, header), corner


def star(width: float, x: float = 0.0, y: float = 0.0) -> np.ndarray:
    """A round Gaussian star of this width at half maximum, in pixels, with unit sum."""
    gy, gx = np.mgrid[-10:11, -10:11]
    out = np.exp(-((gx - x) ** 2 + (gy - y) ** 2) * 4 * math.log(2) / width**2)
    return np.asarray(out / out.sum())


def noise(data: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Median and robust scatter of blocks of BLOCK pixels, spread back to the pixels; infinite where few are finite."""
    n = 2 * HALF // BLOCK * BLOCK
    blocks = (
        data[:n, :n].reshape(n // BLOCK, BLOCK, n // BLOCK, BLOCK).swapaxes(1, 2).reshape(n // BLOCK, n // BLOCK, -1)
    )
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        middle = np.nanmedian(blocks, 2)
        scatter = 1.4826 * np.nanmedian(np.abs(blocks - middle[..., None]), 2)
    scatter[~np.isfinite(scatter) | (scatter <= 0) | (np.isfinite(blocks).mean(2) < 0.5)] = np.inf
    k = np.minimum(np.arange(2 * HALF) // BLOCK, n // BLOCK - 1)
    return np.nan_to_num(middle)[np.ix_(k, k)], scatter[np.ix_(k, k)]


def exposure(task: tuple[Path, Row, np.ndarray, list[tuple[np.ndarray, float]]]) -> tuple[Any, ...] | None:
    """Numerator and weight of the matched filter for r = 22.5 in one exposure less the median of its references, its
    transformation and corner. Pixels where the reference shows a star are out."""
    work, row, sky, planted = task
    data, (wcs, header), corner = cut(local(work, row["warp"]), sky)
    if not np.isfinite(data).any():
        return None
    width = float(header["CHIP.SEEING"])
    for place, magnitude in planted:
        x, y = (float(v) for v in wcs.all_world2pix(place[0], place[1], 0))
        x, y = x - corner[0], y - corner[1]
        i, j = round(y), round(x)
        if 12 <= i < 2 * HALF - 12 and 12 <= j < 2 * HALF - 12:
            flux = 10 ** (0.4 * (25.0 - magnitude + COLOR[row["filter"]]))
            data[i - 10 : i + 11, j - 10 : j + 11] += flux * star(width, x - j, y - i)
    others = []
    for name in row["references"].split(","):
        if name:
            other, _, _ = cut(local(work, name), sky, corner)
            others.append(other - noise(other)[0])
    if len(others) < 2:
        return None
    stack = np.stack(others)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        still = np.where(np.isfinite(stack).sum(0) >= 2, np.nanmedian(stack, 0), np.nan)
    level, scatter = noise(still)
    starry = binary_dilation(
        np.nan_to_num(still - level) > 6 * np.where(np.isfinite(scatter), scatter, np.inf), iterations=4
    )
    left = data - noise(data)[0] - still
    middle, scatter = noise(left)
    left = left - middle
    good = np.isfinite(left) & np.isfinite(scatter) & ~starry & (np.abs(np.nan_to_num(left)) <= CLIP * scatter)
    if not good.any():
        return None
    inverse = np.where(good, 1.0 / scatter**2, 0.0)
    matched = star(width)
    scale = 10 ** (0.4 * (2.5 + COLOR[row["filter"]]))
    top = fftconvolve(np.where(good, left, 0.0) * inverse, matched, mode="same") * scale
    weight = np.clip(fftconvolve(inverse, matched**2, mode="same"), 0.0, None) * scale**2
    full = scale**2 * (matched**2).sum() / np.median(scatter[np.isfinite(scatter)]) ** 2
    bare = weight < 0.3 * full
    top[bare] = weight[bare] = 0.0
    s = top[~bare] / np.sqrt(weight[~bare])
    if s.size < 1000:
        return None
    low, high = np.quantile(s[:: max(1, s.size // 200000)], [0.05, 0.95])
    wide = max((high - low) / 3.2897, 1.0) ** 2
    return (top / wide).astype(np.float32), (weight / wide).astype(np.float32), wcs, corner, math.sqrt(wide)


def cells() -> list[tuple[float, float]]:
    """Control offsets in arcsec; the ring next to the home cell is left out, since the family spreads over a step."""
    ticks = range(-CELLS, CELLS + 1)
    return [(STEP * i, STEP * j) for j in ticks for i in ticks if max(abs(i), abs(j)) >= 2]


def moved(sky: np.ndarray, offset: tuple[float, float]) -> np.ndarray:
    """Places moved by arcsec east and north."""
    out = np.array(sky, float)
    out[..., 1] += offset[1] / 3600
    out[..., 0] += offset[0] / 3600 / np.cos(np.radians(out[..., 1]))
    return out


def sampled(maps: tuple[Any, ...], sky: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Numerator and weight at sky places (..., 2)."""
    top, weight, wcs, corner, _ = maps
    flat = sky.reshape(-1, 2)
    x, y = wcs.wcs_world2pix(flat[:, 0], flat[:, 1], 0)
    where = [y - corner[1], x - corner[0]]
    a = map_coordinates(top, where, order=1, cval=0.0)
    b = map_coordinates(weight, where, order=1, cval=0.0)
    return a.reshape(sky.shape[:-1]), b.reshape(sky.shape[:-1])


def cell_sums(maps: list[Any], tracks: np.ndarray, offsets: list[tuple[float, float]]) -> tuple[np.ndarray, np.ndarray]:
    """Sums of numerator and weight over exposures, (offset, orbit); tracks is (orbit, exposure, 2)."""
    a, b = np.zeros((2, len(offsets), len(tracks)))
    for k, one in enumerate(maps):
        if one is not None:
            places = np.stack([moved(tracks[:, k], o) for o in offsets])
            top, weight = sampled(one, places)
            a, b = a + top, b + weight
    return a, b


def scores(a: np.ndarray, b: np.ndarray, floor: float) -> np.ndarray:
    return np.where(b > floor, a / np.sqrt(np.maximum(b, 1e-30)), -np.inf)


def score_stage(work: Path, unblind: bool) -> None:
    states, nominal = family()
    plan = read_rows(OUT / "plan.tsv")
    planets = planets_of(work)
    jd = np.array([float(r["mjd"]) for r in plan]) + JD0
    tracks = orbits.radec_of(planets.places_of(np.concatenate([states, nominal[None]]), orbits.EPOCH, jd))
    listed, tracks = tracks[-1:], tracks[:-1]
    offsets = cells()
    eras = {"early": [k for k, r in enumerate(plan) if float(r["mjd"]) < SPLIT]}
    eras["late"] = [k for k in range(len(plan)) if k not in eras["early"]]
    plain = parallel.ordered_map(exposure, [(work, r, tracks[0, k], []) for k, r in enumerate(plan)], min_items=2)
    rows, floors = [], {}
    used = [
        {"filter": r["filter"], "mjd": r["mjd"], "used": int(m is not None)} for r, m in zip(plan, plain, strict=True)
    ]
    for row, m in zip(used, plain, strict=True):
        row["spread"] = "-" if m is None else f"{m[4]:.3f}"
    write_rows(OUT / "exposures.tsv", used)
    for era, held in eras.items():
        a, b = cell_sums([plain[k] for k in held], tracks[:, held], offsets)
        floors[era] = 0.25 * float(np.median(b))
        s = scores(a, b, floors[era])
        rows += [
            {"era": era, "east": o[0], "north": o[1], "largest_S": f"{s[i].max():.3f}", "weight": f"{b[i].max():.3f}"}
            for i, o in enumerate(offsets)
        ]
    write_rows(OUT / "cells.tsv", rows)
    bodies = []
    # the orbit that is planted is left out of the search, so a gap between the orbits counts against recovery
    chosen = [offsets[k] for k in range(0, len(offsets), 2)]
    who = np.linspace(1, len(tracks) - 1, len(chosen)).astype(int)
    for magnitude in MAGNITUDES:
        tasks = [
            (work, r, tracks[0, k], [(moved(tracks[w, k], o), magnitude) for w, o in zip(who, chosen, strict=True)])
            for k, r in enumerate(plan)
        ]
        full = parallel.ordered_map(exposure, tasks, min_items=2)
        for era, held in eras.items():
            a, b = cell_sums([full[k] for k in held], tracks[:, held], chosen)
            s = scores(a, b, floors[era])
            for i, w in enumerate(who):
                rest = np.delete(s[i], w)
                bodies.append({"era": era, "r": magnitude, "orbit": int(w), "largest_S": f"{rest.max():.3f}"})
    write_rows(OUT / "bodies.tsv", bodies)
    if unblind:
        home = []
        for name, set_of in (("ZTF orbit", tracks), ("catalogued orbit", listed)):
            for era, held in eras.items():
                parts = {"all": held, **{f: [k for k in held if plan[k]["filter"] == f] for f in FILTERS}}
                middle = np.median([float(plan[k]["mjd"]) for k in held])
                parts["first half"] = [k for k in held if float(plan[k]["mjd"]) <= middle]
                parts["second half"] = [k for k in held if float(plan[k]["mjd"]) > middle]
                pick = None
                for part, some in parts.items():
                    a, b = cell_sums([plain[k] for k in some], set_of[:, some], [(0.0, 0.0)])
                    # the whole era meets the floor of its control cells; the parts are read on the orbit it picks
                    s = scores(a, b, floors[era] if pick is None else 0.0)[0]
                    pick = int(np.argmax(s)) if pick is None else pick
                    flux = a[0, pick] / b[0, pick] if b[0, pick] > 0 else math.nan
                    light = f"{22.5 - 2.5 * math.log10(flux):.2f}" if flux > 0 else "-"
                    home.append(
                        {"track": name, "era": era, "part": part, "orbit": pick, "S": f"{s[pick]:.3f}", "r": light}
                    )
                    home[-1]["weight"] = f"{b[0, pick]:.3f}"
        write_rows(OUT / "home.tsv", home)
    print(report_text())


def profile_width(flux: np.ndarray, grid: np.ndarray) -> tuple[float, float, float]:
    """Full width at half maximum and center of a round Gaussian fitted to a square map of flux."""
    gx, gy = np.meshgrid(grid, grid)

    def rest(p: np.ndarray) -> np.ndarray:
        shape = np.exp(-4 * math.log(2) * ((gx - p[1]) ** 2 + (gy - p[2]) ** 2) / p[3] ** 2)
        return np.asarray((p[0] * shape - flux).ravel())

    best = least_squares(rest, [float(flux.max()), 0.0, 0.0, 1.5]).x
    return abs(float(best[3])), float(best[1]), float(best[2])


def nights_stage(work: Path) -> None:
    """The early home and control cells with each night left out, and the stacked profile of the picked orbit."""
    states, _ = family()
    plan, used = read_rows(OUT / "plan.tsv"), read_rows(OUT / "exposures.tsv")
    pick = next(int(r["orbit"]) for r in read_rows(OUT / "home.tsv") if r["era"] == "early")
    held = [r for r, u in zip(plan, used, strict=True) if u["used"] == "1" and float(r["mjd"]) < SPLIT]
    jd = np.array([float(r["mjd"]) for r in held]) + JD0
    tracks = orbits.radec_of(planets_of(work).places_of(states, orbits.EPOCH, jd))
    maps = parallel.ordered_map(exposure, [(work, r, tracks[0, k], []) for k, r in enumerate(held)], min_items=2)
    night = np.array([int(float(r["mjd"])) for r in held])
    days = sorted(set(night.tolist()))
    offsets = [(0.0, 0.0), *cells()]
    sums = []
    for day in days:
        some = np.nonzero(night == day)[0]
        sums.append(cell_sums([maps[k] for k in some], tracks[:, some], offsets))
    a, b = np.array([s[0] for s in sums]), np.array([s[1] for s in sums])

    def row(name: str, keep: np.ndarray) -> dict[str, Any]:
        top, weight = a[keep].sum(0), b[keep].sum(0)
        s = scores(top, weight, 0.25 * float(np.median(weight[1:])))
        own = scores(top[0], weight[0], 0.0)[pick]
        return {
            "nights": name,
            "exposures": int(np.isin(night, np.array(days)[keep]).sum()),
            "home_S": f"{s[0].max():.3f}",
            "largest_control": f"{s[1:].max():.3f}",
            "picked_S": f"{own:.3f}",
            "picked_weight": f"{weight[0, pick]:.3f}",
        }

    # each night takes the offset of another control cell, so what stands still about the orbit cannot add up
    mixed = [1 + (np.arange(len(offsets) - 1) + 37 * n) % (len(offsets) - 1) for n in range(len(days))]
    top, weight = (np.sum([x[n][m] for n, m in enumerate(mixed)], axis=0) for x in (a, b))
    s = scores(top, weight, 0.25 * float(np.median(weight)))
    write_rows(OUT / "mixed.tsv", [{"cell": k, "largest_S": f"{v:.3f}"} for k, v in enumerate(s.max(1))])
    order = np.arange(len(days))
    rows = [row("all", order >= 0)]
    rows += [row(f"without {day}", order != k) for k, day in enumerate(days)]
    rows += [row(f"only {day}", order == k) for k, day in enumerate(days)]
    rows += [row("first eight", order < 8), row("last eight", order >= 8)]
    write_rows(OUT / "nights.tsv", rows)
    grid = np.arange(-12, 13) * 0.25
    top, weight = cell_sums(maps, tracks[pick : pick + 1], [(x, y) for y in grid for x in grid])
    seen = (top / weight).reshape(len(grid), len(grid))
    gx, gy = np.meshgrid(grid, grid)
    size = [float(cut(local(work, r["warp"]), tracks[0, k])[1][1]["CHIP.SEEING"]) * SCALE for k, r in enumerate(held)]
    share = np.array([sampled(m, tracks[pick : pick + 1, k])[1][0] for k, m in enumerate(maps)])
    lines = [{"filter": r["filter"], "mjd": r["mjd"], "weight": f"{w:.3f}"} for r, w in zip(held, share, strict=True)]
    write_rows(OUT / "at-place.tsv", lines)
    # a Gaussian star seen through its own matched filter is a Gaussian of twice the variance
    model = sum(w * np.exp(-2 * math.log(2) * (gx**2 + gy**2) / s**2) for w, s in zip(share, size, strict=True))
    rows = []
    for name, one in (("stack", seen), ("star", model / share.sum())):
        wide, east, north = profile_width(one, grid)
        rows.append({"profile": name, "width": f"{wide:.3f}", "east": f"{east:.3f}", "north": f"{north:.3f}"})
    write_rows(OUT / "profile.tsv", rows)
    print(report_text())


def apart_stage(work: Path) -> None:
    """Arcsec from ZTF's best orbit: the picked orbit, the family's median and largest, the catalogued orbit."""
    states, nominal = family()
    pick = next(int(r["orbit"]) for r in read_rows(OUT / "home.tsv") if r["era"] == "early")
    used = [float(r["mjd"]) for r in read_rows(OUT / "exposures.tsv") if r["used"] == "1" and float(r["mjd"]) < SPLIT]
    dates = [used[0], next(t for t in used if int(t) == 55895), used[-1]]
    places = planets_of(work).places_of(np.concatenate([states, nominal[None]]), orbits.EPOCH, np.array(dates) + JD0)
    far = np.linalg.norm(places - places[0], axis=-1) * orbits.ARCSEC_PER_RADIAN
    near = (far[:-1] <= far[pick]).all(1).sum()
    rows = [
        {
            "mjd": f"{t:.5f}",
            "picked": f"{far[pick, k]:.3f}",
            "family_median": f"{np.median(far[:-1, k]):.3f}",
            "family_largest": f"{far[:-1, k].max():.3f}",
            "catalogued": f"{far[-1, k]:.3f}",
            "as_near_on_all_dates": int(near),
        }
        for k, t in enumerate(dates)
    ]
    write_rows(OUT / "apart.tsv", rows)


def star_ratio(task: tuple[Path, Row, np.ndarray]) -> dict[str, Any] | None:
    """The matched filter's flux of the bright stars of one exposure over their flux within 3 arcsec, by its median."""
    work, r, sky = task
    gy, gx = np.mgrid[-30:31, -30:31]
    reach = np.hypot(gx, gy)
    inner, ring = reach <= 12, (reach > 20) & (reach <= 29)
    data, (_, header), _ = cut(local(work, r["warp"]), sky)
    data = data - noise(data)[0]
    shape = star(float(header["CHIP.SEEING"]))
    seen = np.isfinite(data)
    flux = fftconvolve(np.where(seen, data, 0.0), shape, mode="same") / (shape**2).sum()
    filled = np.where(seen, data, -np.inf)
    bright = (flux > 10 ** (0.4 * (25 - 19.5))) & (flux < 10 ** (0.4 * (25 - 16.5)))
    ratio = []
    for i, j in np.argwhere(bright & (filled == maximum_filter(filled, 61))):
        if not (31 < i < 2 * HALF - 31 and 31 < j < 2 * HALF - 31):
            continue
        stamp = data[i - 30 : i + 31, j - 30 : j + 31]
        if not np.isfinite(stamp).all():
            continue
        floor = np.median(stamp[ring])
        # a neighbor in the ring would spoil the sky
        if np.std(stamp[ring]) > 1.6 * 1.4826 * np.median(np.abs(stamp[ring] - floor)):
            continue
        whole = (stamp[inner] - floor).sum()
        if whole > 0:
            # the same sky is taken from both, as the filter sees it
            under = floor / (shape**2).sum()
            ratio.append((flux[i - 1 : i + 2, j - 1 : j + 2].max() - under) / whole)
    if not ratio:
        return None
    return {"filter": r["filter"], "mjd": r["mjd"], "stars": len(ratio), "ratio": f"{np.median(ratio):.3f}"}


def stars_stage(work: Path) -> None:
    """The share of a real star's light that the filter keeps, in the exposures that were used."""
    states, _ = family()
    plan, used = read_rows(OUT / "plan.tsv"), read_rows(OUT / "exposures.tsv")
    held = [r for r, u in zip(plan, used, strict=True) if u["used"] == "1"]
    jd = np.array([float(r["mjd"]) for r in held]) + JD0
    sky = orbits.radec_of(planets_of(work).places_of(states[:1], orbits.EPOCH, jd))[0]
    rows = parallel.ordered_map(star_ratio, [(work, r, sky[k]) for k, r in enumerate(held)], min_items=2)
    write_rows(OUT / "stars.tsv", [r for r in rows if r is not None])


def report_text() -> str:
    used = read_rows(OUT / "exposures.tsv")
    lines = []
    cell, body = read_rows(OUT / "cells.tsv"), read_rows(OUT / "bodies.tsv")
    for era in ("early", "late"):
        some = [r for r in used if (float(r["mjd"]) < SPLIT) == (era == "early")]
        held = [r for r in some if r["used"] == "1"]
        nights = len({int(float(r["mjd"])) for r in held})
        null = np.array([float(r["largest_S"]) for r in cell if r["era"] == era])
        null = null[np.isfinite(null)]
        lines.append(f"{era}: {len(held)} of {len(some)} exposures used, {nights} nights; {len(null)} control cells, ")
        lines[-1] += f"median {np.median(null):.2f}, largest {null.max():.3f}"
        for m in MAGNITUDES:
            s = np.array([float(r["largest_S"]) for r in body if r["era"] == era and float(r["r"]) == m])
            lines.append(
                f"  r {m}: {(s > null.max()).sum()} of {len(s)} planted bodies above, median S {np.median(s):.2f}"
            )
    if (OUT / "home.tsv").exists():
        for r in read_rows(OUT / "home.tsv"):
            lines.append(f"{r['track']}, {r['era']}, {r['part']}: S {r['S']}, r {r['r']}, orbit {r['orbit']}")
    else:
        lines.append("home cell withheld")
    if (OUT / "nights.tsv").exists():
        rows = {r["nights"]: r for r in read_rows(OUT / "nights.tsv")}
        drop = [r for n, r in rows.items() if n.startswith("without")]
        least = min(drop, key=lambda r: float(r["home_S"]) - float(r["largest_control"]))
        above = sum(float(r["home_S"]) > float(r["largest_control"]) for r in drop)
        lines.append(f"one night left out: home cell above every control cell {above} of {len(drop)} times; closest ")
        lines[-1] += f"{least['nights']}, {least['home_S']} against {least['largest_control']}"
        lines.append(
            "picked orbit: first eight nights S {}, last eight {}".format(*(rows[n]["picked_S"] for n in HALVES))
        )
        alone = [float(r["picked_S"]) for n, r in rows.items() if n.startswith("only")]
        lines.append(
            f"  single nights: {sum(s > 0 for s in alone)} of {len(alone)} above zero, largest {max(alone):.2f}"
        )
        reach = [float(r["weight"]) for r in read_rows(OUT / "at-place.tsv")]
        lines[-1] += f"; {sum(w > 0 for w in reach)} of {len(reach)} used exposures reach the orbit"
        lit = [r for n, r in rows.items() if n.startswith("only") and float(r["picked_weight"]) > 0]
        weight = np.array([float(r["picked_weight"]) for r in lit])
        flux = np.array([float(r["picked_S"]) for r in lit]) / np.sqrt(weight)
        mean = float((weight * flux).sum() / weight.sum())
        top = int(np.argmax(flux * np.sqrt(weight)))
        lines.append(f"  one flux for {len(lit)} nights: chi-square {(weight * (flux - mean) ** 2).sum():.1f}; night ")
        bright = lit[top]["nights"].removeprefix("only ")
        lines[-1] += f"{bright} reads {lit[top]['picked_S']}, {mean * math.sqrt(weight[top]):.2f} at the mean flux"
        mixed = [float(r["largest_S"]) for r in read_rows(OUT / "mixed.tsv")]
        lines.append(f"mixed offsets by night: {len(mixed)} cells, largest {max(mixed):.3f}")
        for r in read_rows(OUT / "profile.tsv"):
            lines.append("  {profile}: width {width} arcsec, center {east} east, {north} north".format(**r))
    if (OUT / "stars.tsv").exists():
        some = [r for r in read_rows(OUT / "stars.tsv") if float(r["mjd"]) < SPLIT]
        ratio = np.median([float(r["ratio"]) for r in some])
        lines.append(
            f"stars in {len(some)} early exposures: the filter keeps {ratio:.3f} of the flux within 3 arcsec, "
        )
        lines[-1] += f"{-2.5 * math.log10(ratio):.2f} mag"
    return "\n".join(lines) + "\n"


def report_stage(check: bool) -> int:
    text, path = report_text(), OUT / "report.txt"
    if check:
        same = path.read_text() == text
        print("the retained text" if same else "the text differs")
        return 0 if same else 1
    path.write_text(text)
    print(text, end="")
    return 0


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    sub = parser.add_subparsers(dest="stage", required=True)
    for name in ("family", "plan", "fetch", "score", "nights", "apart", "stars"):
        sub.add_parser(name).add_argument("work", type=Path)
    for name in ("clones", "geom", "vectors"):
        sub.choices["family"].add_argument(name, type=Path)
    sub.choices["score"].add_argument("--open", action="store_true")
    sub.add_parser("report").add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    if args.stage == "report":
        return report_stage(args.check)
    if args.stage == "family":
        family_stage(args.clones, args.geom, args.vectors)
    elif args.stage == "score":
        score_stage(args.work, args.open)
    else:
        {"plan": plan_stage, "fetch": fetch_stage, "stars": stars_stage, "nights": nights_stage, "apart": apart_stage}[
            args.stage
        ](args.work)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
