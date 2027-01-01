"""Stack ZTF difference images along the ground track of a TESS sector 19 peak on CCD 3 or CCD 4.

Usage: blind_s19_ccd3_ztf_stack.py STAGE FIELD WORK BINNED [options], with FIELD target (the CCD 3 core 5,7
peak), xv50 (2007 XV50, the control), ccd4 (the CCD 4 core 0,7 peak), far and far7 (two tracks of the CCD 4 core 6,7
peak) or cam3 (the camera 3 CCD 2 core 0,7 peak), WORK a scratch directory and BINNED the binned
field of that CCD (wcs.txt and time.npy). Stages:

frames   the metadata of the images that hold the reference orbit, forward and reversed; writes FIELD-frames.csv
fetch    their difference images and difference PSFs, with sizes and sha256 in FIELD-manifest.tsv
prepare  matched-filter maps of each night around the reference path; --reverse, --inject MAG
search   the largest S over the family at each position; --reverse, --inject MAG; the target cell is withheld
         without --unblind
verdict  thresholds, recovered injections and, once the target cell is open, the discovery standard's five tests

The records are PREDICTIONS-blind-s19-ccd3-ztf-stack.md and, for ccd4, PREDICTIONS-blind-s19-ccd4-ztf-stack.md.
Positions live in one gnomonic plane, in arcsec, about the
peak's direction from TESS at T0. A reversed path keeps position and rate at T0 and changes the sign of the rest of the
motion.
"""

import argparse
import concurrent.futures
import csv
import hashlib
import io
import json
import math
import sys
import time
import urllib.parse
import urllib.error
import urllib.request
import warnings
from pathlib import Path

import astropy.units as u
import numpy as np
from astropy.coordinates import EarthLocation, get_body_barycentric
from astropy.io import fits
from astropy.time import Time
from astropy.wcs import WCS, FITSFixedWarning
from scipy.ndimage import map_coordinates
from scipy.signal import fftconvolve

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import parallel  # noqa: E402
import qrng_seeds  # noqa: E402
from tess import reuse  # noqa: E402

T0 = 1828.6
GM = 2.9591220828559115e-04  # au^3 day^-2
AS = 180.0 * 3600.0 / math.pi
RADIUS, HALF_SPAN = 24.0, 12.5
RATE = RADIUS / HALF_SPAN
WINDOW = 50.0
D_REF, D_MAX, RESIDUAL = 39.0, 60.0, 10.5
CELL, CELLS = 72.0, 4
HALF = int(CELL * CELLS + RADIUS + 8)
RATE_STEP = 0.05
TOLERANCE = 1.2
GROUP_DAYS, GROUP_RATE = 6.0, 0.32
COARSE = 4
CLIP, BLOCK = 4.0, 32
USABLE = 33554432
G_MINUS_R = 0.65
SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-25T234530Z.json#0"
SEED_CCD4 = "qrng:docs/evidence/anu_qrng/draw-2026-12-26T190001Z.json#0"
SEED_FAR = "qrng:docs/evidence/anu_qrng/draw-2026-12-26T190001Z.json#7"
SEED_FAR7 = "qrng:docs/evidence/anu_qrng/draw-2026-12-26T190001Z.json#9"
SEED_CAM3 = "qrng:docs/evidence/anu_qrng/draw-2026-12-28T194132Z.json#9"
MAGNITUDES = (21.0, 21.4, 21.8, 22.2)
BODIES = 64
IRSA = "https://irsa.ipac.caltech.edu/ibe/"
HORIZONS = "https://ssd.jpl.nasa.gov/api/horizons.api"
# Rank-1 peaks, V4 on CCD 3 and stage 3 (V2k30) on CCD 4: raw column and row at the search's midpoint, distance (au),
# tangential velocity (au/day), core
FIELDS = {
    "target": ((1433.0, 1998.0), 36.3, (3.846817e-03, 2.959090e-04), (5, 7)),
    "xv50": ((1988.0, 713.0), 48.315, (1.575420e-03, 9.846373e-04), (7, 2)),
    "ccd4": ((117.0, 1901.0), 33.0, (3.498489e-03, 1.345573e-04), (0, 7)),
    "far": ((1629.0, 1859.0), 77.812, (2.220953e-03, -1.269116e-03), (6, 7)),
    "far7": ((1629.0, 1859.0), 85.594, (0.0, -6.980137e-04), (6, 7)),
    "cam3": ((213.0, 1966.0), 77.812, (-3.172789e-04, 6.345577e-04), (0, 7)),
}
# Trial distances of a family (least, largest, step) and the distance of its reference path, au
DISTANCES = {"far": (45.0, 130.0, 0.4, 78.0), "far7": (45.0, 130.0, 0.4, 85.0), "cam3": (45.0, 130.0, 0.4, 78.0)}
BLIND = ("target", "ccd4", "far", "far7", "cam3")
# Fields whose nights are weighted by the spread of S they show: 166 images of one night
# read a spread of 5.4 where the model says 1 (hypothesis: the noise of the reference image they share does not fall)
MEASURED = ("far", "far7", "cam3")
# Two tracks of one peak, which share their bars
PAIRED = ("far", "far7")


def get(url, timeout=300):
    with urllib.request.urlopen(url, timeout=timeout) as response:  # noqa: S310
        return response.read()


def asked(url, tries=5, wait=20):
    """One answer of a query service, asked again after a timeout or a dropped connection, not after a refusal."""
    for attempt in range(tries):
        try:
            return get(url)
        except urllib.error.HTTPError as error:
            if error.code < 500 or attempt == tries - 1:
                raise
        except OSError:
            if attempt == tries - 1:
                raise
        time.sleep(wait * (attempt + 1))
    raise OSError(url)


def unit(ra, dec):
    ra, dec = np.radians(ra), np.radians(dec)
    return np.stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)], -1)


def basis(n):
    east = np.cross([0.0, 0.0, 1.0], n)
    east /= np.linalg.norm(east)
    return east, np.cross(n, east)


def tess_table(work):
    path = work / "tess-vectors.json"
    if not path.exists():
        query = {"format": "json", "COMMAND": "'-95'", "OBJ_DATA": "NO", "MAKE_EPHEM": "YES", "EPHEM_TYPE": "VECTORS"}
        query |= {
            "CENTER": "'500@10'",
            "REF_PLANE": "FRAME",
            "VEC_TABLE": "1",
            "OUT_UNITS": "AU-D",
            "CSV_FORMAT": "YES",
        }
        query |= {"START_TIME": "'2019-11-20'", "STOP_TIME": "'2020-01-05'", "STEP_SIZE": "'2 h'"}
        path.write_bytes(get(f"{HORIZONS}?{urllib.parse.urlencode(query)}"))
    body = json.loads(path.read_text())["result"].split("$$SOE")[1].split("$$EOE")[0]
    rows = [r.split(",") for r in body.strip().splitlines()]
    return np.array([float(r[0]) - 2457000.0 for r in rows]), np.array([[float(v) for v in r[2:5]] for r in rows])


def palomar(times):
    """Heliocentric ICRF position of Palomar, au."""
    t = Time(np.asarray(times) + 2457000.0, format="jd", scale="utc")
    earth, sun = (get_body_barycentric(b, t).xyz.to_value(u.au).T for b in ("earth", "sun"))
    site = EarthLocation.from_geodetic(-116.8650 * u.deg, 33.3563 * u.deg, 1712 * u.m)
    return earth - sun + site.get_gcrs_posvel(t)[0].xyz.to_value(u.au).T


class Geometry:
    """The peak's track seen from TESS, and every orbit that follows it, in one tangent plane."""

    def __init__(self, field, work, binned):
        self.field, self.work, self.binned = field, work, binned
        (column, row), distance, velocity, core = FIELDS[field]
        self.table = tess_table(work)
        times = np.load(binned / "time.npy").astype(float)
        middle = 0.5 * (times[0] + times[-1])
        self.times = np.linspace(times[0], times[-1], 27)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", FITSFixedWarning)
            wcs = WCS(fits.Header.fromstring((binned / "wcs.txt").read_text()))
        # The search moves every pixel of a core by the shifts of a body at the core's center.
        center = np.array([45 + 256 * core[0] + 127.5, 1 + 256 * core[1] + 127.5])
        n = unit(*wcs.all_pix2world(center[None, :], 1)[0])
        east, north = basis(n)
        v = velocity[0] * east + velocity[1] * north
        start = self.tess(np.array([middle]))[0] + distance * n
        line = start + np.outer(self.times - middle, v) - self.tess(self.times)
        line /= np.linalg.norm(line, axis=1)[:, None]
        radec = np.degrees(np.stack([np.arctan2(line[:, 1], line[:, 0]) % (2 * math.pi), np.arcsin(line[:, 2])], 1))
        self.pixels = wcs.all_world2pix(radec, 1) - center + np.array([column, row])
        seen = unit(*wcs.all_pix2world(self.pixels, 1).T)
        self.n0 = np.array([np.interp(T0, self.times, seen[:, k]) for k in range(3)])
        self.n0 /= np.linalg.norm(self.n0)
        self.east, self.north = basis(self.n0)
        self.seen = self.plane(seen)
        self.tess0 = self.tess(np.array([T0]))[0]
        self.near, self.far, self.step, middle = DISTANCES.get(field, (20.0, D_MAX, 0.1, D_REF))
        self.reference = self.refit(middle, 0.0)[0]

    def tess(self, times):
        return np.stack([np.interp(times, self.table[0], self.table[1][:, k]) for k in range(3)], -1)

    def plane(self, lines):
        depth = lines @ self.n0
        return np.stack([lines @ self.east / depth, lines @ self.north / depth], -1) * AS

    def radec(self, xy):
        n = self.n0 + (xy[..., :1] * self.east + xy[..., 1:] * self.north) / AS
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        return np.degrees(np.arctan2(n[..., 1], n[..., 0])) % 360.0, np.degrees(np.arcsin(n[..., 2]))

    def path(self, state, times, observer):
        """Plane positions of the orbit (x, y, v_east, v_north, distance, v_radial) seen from observer positions."""
        x, y, ve, vn, d, vr = state
        n = self.n0 + (x * self.east + y * self.north) / AS
        n /= np.linalg.norm(n)
        r0 = self.tess0 + d * n
        dt = (np.asarray(times) - T0)[:, None]
        pull = -GM * r0 / np.linalg.norm(r0) ** 3
        return self.plane(r0 + (ve * self.east + vn * self.north + vr * n) * dt + 0.5 * pull * dt * dt - observer)

    def ground(self, state, times, reverse=False):
        out = self.path(state, times, palomar(times))
        if not reverse:
            return out
        near = np.array([T0 - 0.5, T0, T0 + 0.5])
        a, b, c = self.path(state, near, palomar(near))
        return 2.0 * (b + np.outer(np.asarray(times) - T0, c - a)) - out

    def refit(self, d, vr):
        """The orbit at this distance and radial velocity that follows the peak's track best, and its largest misfit."""
        p, step = np.array([0.0, 0.0, 3e-3, 3e-4]), np.array([1.0, 1.0, 1e-6, 1e-6])
        observer = self.tess(self.times)
        for _ in range(8):
            here = self.path([*p, d, vr], self.times, observer)
            jac = [
                (self.path([*(p + step * (np.arange(4) == k)), d, vr], self.times, observer) - here).ravel() / step[k]
                for k in range(4)
            ]
            p = p + np.linalg.lstsq(np.stack(jac, 1), (self.seen - here).ravel(), rcond=None)[0]
        miss = self.path([*p, d, vr], self.times, observer) - self.seen
        return [*p, d, vr], float(np.hypot(*miss.T).max())

    def radial_limit(self, state):
        """The largest bound radial velocity of the orbit, or None when its tangential velocity alone is unbound."""
        r = np.linalg.norm(self.tess0 + state[4] * self.n0)
        spare = 2 * GM / r - state[2] ** 2 - state[3] ** 2
        return math.sqrt(spare) if spare > 0 else None

    def member(self, d, fraction):
        """The refit at distance d and this fraction of the bound radial velocity, or None outside the family."""
        state, _ = self.refit(d, 0.0)
        limit = self.radial_limit(state)
        if limit is None:
            return None
        state, miss = self.refit(d, fraction * limit)
        limit = self.radial_limit(state)
        return state if limit is not None and abs(state[5]) <= limit and miss <= RESIDUAL else None

    def family(self, times, reverse=False):
        """Refits that cover the family: any other lies within TOLERANCE of one of them after a small shift and rate."""
        tasks = [(self, d) for d in np.arange(self.near, self.far + 0.01, self.step)]
        states = [s for row in parallel.ordered_map(members_at, tasks, min_items=2) for s in row]
        dt = times - T0
        design = np.stack([np.ones_like(dt), dt], 1)
        solve = np.linalg.pinv(design)
        kept, paths = [], np.zeros((0, len(times), 2))
        for state in states:
            path = self.ground(state, times, reverse)
            gap = path - paths
            fit = np.einsum("pt,ntk->npk", solve, gap)
            rest = np.abs(gap - np.einsum("tp,npk->ntk", design, fit)).max((1, 2))
            near = (np.abs(fit[:, 0]).max(1) <= 1.0) & (np.abs(fit[:, 1]).max(1) * WINDOW <= 4.0)
            if not (near & (rest <= TOLERANCE)).any():
                kept.append(state)
                paths = np.concatenate([paths, path[None]])
        return states, kept, paths


def members_at(task):
    geo, d = task
    return [s for f in np.linspace(-0.99, 0.99, 9) if (s := geo.member(d, f)) is not None]


def inside(x, y, row):
    """Whether the point lies in the quadrant's sky polygon."""
    v = [(float(row[f"ra{k}"]), float(row[f"dec{k}"])) for k in (1, 2, 3, 4)]
    s = [(b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]) for a, b in zip(v, v[1:] + v[:1], strict=True)]
    return all(z > 0 for z in s) or all(z < 0 for z in s)


COLUMNS = "obsjd,field,ccdid,qid,filtercode,maglimit,seeing,infobits,filefracday,imgtypecode,exptime"
CORNERS = ",".join(f"ra{k},dec{k}" for k in (1, 2, 3, 4))


def frames_stage(geo):
    rows, seen = [], set()
    # one query for each ten days, about the reference path of either sense
    for reverse in (False, True):
        for center in np.arange(T0 - WINDOW + 5, T0 + WINDOW, 10.0):
            ra, dec = geo.radec(geo.ground(geo.reference, np.array([center]), reverse))
            where = f"obsjd>={2457000 + center - 5} AND obsjd<{2457000 + center + 5}"
            query = {"POS": f"{ra[0]:.6f},{dec[0]:.6f}", "SIZE": "0.6", "WHERE": where, "ct": "csv"}
            query["COLUMNS"] = f"{COLUMNS},{CORNERS}"
            body = asked(f"{IRSA}search/ztf/products/sci?{urllib.parse.urlencode(query)}").decode()
            new = [r for r in csv.DictReader(io.StringIO(body)) if (r["filefracday"], r["ccdid"], r["qid"]) not in seen]
            new = [r for r in new if int(r["infobits"]) < USABLE and r["filtercode"] in ("zg", "zr")]
            if not new:
                continue
            times = np.array([float(r["obsjd"]) - 2457000.0 + 0.5 * float(r["exptime"]) / 86400.0 for r in new])
            places = [geo.radec(geo.ground(geo.reference, times, sense)) for sense in (False, True)]
            for k, r in enumerate(new):
                seen.add((r["filefracday"], r["ccdid"], r["qid"]))
                held = [inside(float(p[0][k]), float(p[1][k]), r) for p in places]
                if any(held):
                    rows.append({**r, "btjd": f"{times[k]:.6f}", "forward": int(held[0]), "reversed": int(held[1])})
    rows.sort(key=lambda r: (float(r["btjd"]), r["field"], r["ccdid"], r["qid"]))
    with (geo.work / f"{geo.field}-frames.csv").open("w", newline="") as f:
        out = csv.DictWriter(f, list(rows[0]))
        out.writeheader()
        out.writerows(rows)
    for sense in ("forward", "reversed"):
        kept = [r for r in rows if r[sense]]
        print(sense, "images", len(kept), "nights", len({int(float(r["btjd"])) for r in kept}))


def names(row):
    f = row["filefracday"]
    stem = f"ztf_{f}_{int(row['field']):06d}_{row['filtercode']}_c{int(row['ccdid']):02d}"
    stem += f"_{row['imgtypecode']}_q{row['qid']}_"
    folder = f"{IRSA}data/ztf/products/sci/{f[:4]}/{f[4:8]}/{f[8:]}/"
    return folder, [stem + "scimrefdiffimg.fits.fz", stem + "diffimgpsf.fits"]


def load_rows(geo, sense=None):
    with (geo.work / f"{geo.field}-frames.csv").open() as f:
        return [r for r in csv.DictReader(f) if sense is None or r[sense] == "1"]


def fetch_one(task):
    """Size and sha256 of one file, fetched when absent; a file the archive does not hold is recorded, not an error."""
    url, path = task
    reason = ""
    for attempt in range(8):
        if path.exists():
            break
        try:
            body = get(url, timeout=90)
        except urllib.error.HTTPError as error:
            if error.code == 404:
                return url, None, "absent"
            reason = f"HTTP {error.code}"
        except OSError as error:
            reason = repr(error)
        else:
            path.with_suffix(".part").write_bytes(body)
            path.with_suffix(".part").rename(path)
            break
        time.sleep(15 * (attempt + 1))
    if not path.exists():
        raise OSError(f"{url} did not arrive: {reason}")
    body = path.read_bytes()
    return url, len(body), hashlib.sha256(body).hexdigest()


def fetch_stage(geo):
    store = geo.work / "frames"
    store.mkdir(exist_ok=True)
    tasks = [(folder + n, store / n) for folder, both in map(names, load_rows(geo)) for n in both]
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        done = list(pool.map(fetch_one, tasks))
    lines = ["url\tbytes\tsha256"] + ["\t".join(str(v) for v in d) for d in done]
    (geo.work / f"{geo.field}-manifest.tsv").write_text("\n".join(lines) + "\n")
    print("files", len(done), "absent", sum(d[1] is None for d in done), "bytes", sum(d[1] or 0 for d in done))


def noise_map(data):
    """Local median and robust scatter in blocks, spread back to pixels."""
    ny, nx = (s // BLOCK * BLOCK for s in data.shape)
    blocks = (
        data[:ny, :nx]
        .reshape(ny // BLOCK, BLOCK, nx // BLOCK, BLOCK)
        .swapaxes(1, 2)
        .reshape(ny // BLOCK, nx // BLOCK, -1)
    )
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        middle = np.nanmedian(blocks, 2)
        scatter = 1.4826 * np.nanmedian(np.abs(blocks - middle[..., None]), 2)
    # a block at an image's edge with few pixels underestimates its noise
    scatter[~np.isfinite(scatter) | (scatter <= 0) | (np.isfinite(blocks).mean(2) < 0.5)] = np.inf
    middle[~np.isfinite(middle)] = 0.0
    y = np.minimum(np.arange(data.shape[0]) // BLOCK, ny // BLOCK - 1)
    x = np.minimum(np.arange(data.shape[1]) // BLOCK, nx // BLOCK - 1)
    return middle[np.ix_(y, x)], scatter[np.ix_(y, x)]


def frame_maps(task):
    """Numerator and weight of the matched filter for r = 22.5, on a 1 arcsec grid about the reference path."""
    store, row, center, half, corner, bodies = task
    _, (image, psf_name) = names(row)
    if not (store / image).exists() or not (store / psf_name).exists():
        return None
    with warnings.catch_warnings(), fits.open(store / image) as hdus:
        warnings.simplefilter("ignore", FITSFixedWarning)
        hdu = next(h for h in hdus if h.data is not None and h.data.ndim == 2)
        data, header = hdu.data.astype(np.float64), hdu.header
        wcs = WCS(header)
    psf = fits.getdata(store / psf_name).astype(np.float64)
    psf = np.clip(psf, 0.0, None)
    psf /= psf.sum()
    zero = float(header["MAGZP"])
    color = G_MINUS_R if row["filtercode"] == "zg" else 0.0
    scale = 10.0 ** (-0.4 * (22.5 + color - zero))
    # the plane's grid in detector pixels, exact on a coarse lattice
    axis = np.arange(-half, half + 1.0)
    knots = np.linspace(-half, half, 2 * half // 32 + 1)
    gy, gx = np.meshgrid(knots, knots, indexing="ij")
    ra, dec = plane_radec(corner, np.stack([gx + center[0], gy + center[1]], -1))
    px, py = wcs.all_world2pix(ra.ravel(), dec.ravel(), 0)
    place = np.stack(np.meshgrid(*(2 * [(axis + half) / (knots[1] - knots[0])]), indexing="ij"))
    px, py = (map_coordinates(p.reshape(gx.shape), place, order=1) for p in (px, py))
    x0, x1 = max(int(px.min()) - 40, 0), min(int(px.max()) + 41, data.shape[1])
    y0, y1 = max(int(py.min()) - 40, 0), min(int(py.max()) + 41, data.shape[0])
    if x1 - x0 < 3 * BLOCK or y1 - y0 < 3 * BLOCK:
        return None
    data = data[y0:y1, x0:x1]
    for (bx, by), magnitude in bodies:
        r, d = plane_radec(corner, np.array([[bx, by]]))
        cx, cy = (float(v[0]) for v in wcs.all_world2pix(r, d, 0))
        add_source(data, psf, cx - x0, cy - y0, 10.0 ** (-0.4 * (magnitude + color - zero)))
    middle, scatter = noise_map(data)
    clean = data - middle
    good = np.isfinite(clean) & np.isfinite(scatter) & (np.abs(np.nan_to_num(clean)) <= CLIP * scatter)
    inverse = np.where(good, 1.0 / scatter**2, 0.0)
    top = fftconvolve(np.where(good, clean, 0.0) * inverse, psf[::-1, ::-1], mode="same") * scale
    weight = np.clip(fftconvolve(inverse, psf[::-1, ::-1] ** 2, mode="same"), 0.0, None) * scale**2
    where = np.stack([py - y0, px - x0])
    # linear resampling of the numerator loses 15 percent of a source that falls between pixels
    out = [map_coordinates(m, where, order=k, cval=0.0).astype(np.float32) for m, k in ((top, 3), (weight, 1))]
    # the transform leaves rounding dust where the image holds no data
    finite = scatter[np.isfinite(scatter)]
    typical = np.median(finite) if finite.size else np.inf
    empty = out[1] <= 1e-3 * scale**2 * (psf**2).sum() / typical**2
    for m in out:
        m[empty] = 0.0
    return out[0], out[1], float(out[1].mean())


def map_files(task):
    """The files frame_maps reads for a task."""
    return [task[0] / name for name in names(task[1])[1]]


def all_maps(tasks):
    """frame_maps of every task, taken from the store of tess.reuse when GOROROBA_MAP_STORE names one."""
    return reuse.maps(frame_maps, tasks, map_files)


def plane_radec(corner, xy):
    n0, east, north = corner
    n = n0 + (xy[..., :1] * east + xy[..., 1:] * north) / AS
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return np.degrees(np.arctan2(n[..., 1], n[..., 0])) % 360.0, np.degrees(np.arcsin(n[..., 2]))


def add_source(data, psf, x, y, flux):
    """Add the PSF, moved by a fraction of a pixel, at zero-based (x, y); a source off the crop adds what overlaps."""
    h = psf.shape[0] // 2
    ix, iy = round(x), round(y)
    grid = np.mgrid[-h - 1 : h + 2, -h - 1 : h + 2].astype(float)
    stamp = map_coordinates(psf, [grid[0] + h - (y - iy), grid[1] + h - (x - ix)], order=3, cval=0.0)
    ys, xs = np.arange(iy - h - 1, iy + h + 2), np.arange(ix - h - 1, ix + h + 2)
    ky, kx = (ys >= 0) & (ys < data.shape[0]), (xs >= 0) & (xs < data.shape[1])
    if ky.any() and kx.any():
        data[np.ix_(ys[ky], xs[kx])] += flux * stamp[np.ix_(ky, kx)]


def cells():
    ticks = np.arange(-CELLS, CELLS + 1)
    return [(CELL * i, CELL * j) for j in ticks for i in ticks]


def bodies_for(geo, magnitude):
    """64 random orbits of the family, one in each of 64 null cells: cell, offset at T0, rate offset, state."""
    index = MAGNITUDES.index(magnitude)
    seed = {"ccd4": SEED_CCD4, "far": SEED_FAR, "far7": SEED_FAR7, "cam3": SEED_CAM3}.get(geo.field, SEED)
    rng = np.random.default_rng([qrng_seeds.resolve(seed, ROOT)[0], index])
    chosen = rng.permutation([k for k, c in enumerate(cells()) if c != (0.0, 0.0)])[:BODIES]
    out = []
    for k in chosen:
        while (state := geo.member(rng.uniform(geo.near, geo.far), rng.uniform(-0.99, 0.99))) is None:
            pass
        while math.hypot(*(offset := rng.uniform(-RADIUS, RADIUS, 2))) > RADIUS:
            pass
        out.append((cells()[k], offset, rng.uniform(-RATE, RATE, 2), state))
    return out


def tag(geo, args):
    return f"{geo.field}{'-reversed' if args.reverse else ''}{f'-inject{args.inject}' if args.inject else ''}"


def nights_of(rows):
    groups: list[list[int]] = []
    for i, r in enumerate(rows):
        if groups and float(r["btjd"]) - float(rows[groups[-1][0]]["btjd"]) < 0.5:
            groups[-1].append(i)
        else:
            groups.append([i])
    return groups


def spread_of(top, weight):
    """Standard deviation of S over one map, by the middle 90 percent, so that a few bright residuals do not count."""
    s = top[weight > 0] / np.sqrt(weight[weight > 0])
    return float(np.subtract(*np.percentile(s, [95, 5])) / 3.29) if s.size else math.inf


def prepare_stage(geo, args):
    rows = load_rows(geo, "reversed" if args.reverse else "forward")
    times = np.array([float(r["btjd"]) for r in rows])
    centers = geo.ground(geo.reference, times, args.reverse)
    spread = np.abs(geo.family(times, args.reverse)[2] - centers).max()
    half = int(HALF + RATE * WINDOW + spread + 12)
    tracks = []
    if args.inject:
        for cell, offset, rate, state in bodies_for(geo, args.inject):
            tracks.append(geo.ground(state, times, args.reverse) + np.array(cell) + offset + np.outer(times - T0, rate))
    corner = (geo.n0, geo.east, geo.north)
    tasks = [
        (geo.work / "frames", r, centers[i], half, corner, [(t[i], args.inject) for t in tracks])
        for i, r in enumerate(rows)
    ]
    maps = all_maps(tasks)
    tops, weights, middles, kept = [], [], [], []
    for group in nights_of(rows):
        have = [i for i in group if maps[i] is not None and maps[i][2] > 0]
        if not have:
            continue
        w = np.array([maps[i][2] for i in have])
        middles.append(float((w * times[have]).sum() / w.sum()))
        # frames of one night move with the reference path between exposures
        top, weight = (sum(maps[i][k] for i in have) for k in (0, 1))
        if geo.field in MEASURED:
            excess = max(spread_of(top, weight), 1.0) ** 2
            top, weight = top / excess, weight / excess
        tops.append(top)
        weights.append(weight)
        kept.append((len(have), float(w.sum())))
    top, weight = np.stack(tops), np.stack(weights)
    np.savez(geo.work / f"{tag(geo, args)}-maps.npz", top=top, weight=weight, times=np.array(middles))
    center = np.s_[half - 60 : half + 61, half - 60 : half + 61]
    total = float(np.median(sum(w[center] for w in weights)))
    print(f"{tag(geo, args)}: nights {len(kept)} images {sum(k[0] for k in kept)} of {len(rows)} half {half} arcsec")
    for m in MAGNITUDES:
        print(f"  expected S at r {m}: {math.sqrt(total) * 10 ** (-0.4 * (m - 22.5)):.1f}")


def search_stage(geo, args):
    store = np.load(geo.work / f"{tag(geo, args)}-maps.npz")
    times = store["times"]
    states, kept, paths = geo.family(times, args.reverse)
    offsets = paths - geo.ground(geo.reference, times, args.reverse)
    print(f"{tag(geo, args)}: refits {len(states)} kept {len(kept)}", flush=True)
    best, argument = scan(store["top"], store["weight"], times, offsets, rate_axis())
    report(geo, args, best, argument, kept, rate_axis())


def rate_axis():
    steps = round(RATE / RATE_STEP)
    return np.arange(-steps, steps + 1) * RATE_STEP


def scan(top, weight, times, offsets, rates):
    """The largest S at each position within HALF of the reference path, and which orbit and rate gave it.

    offsets[c, k] is orbit c's position at times[k] relative to the reference path the maps are centered on. Nights
    within GROUP_DAYS are summed first on a coarse rate grid. The code of a trial is (c * R + i_north) * R + i_east,
    with R rates on each axis.
    """
    import torch

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    half = top.shape[1] // 2
    top, weight = (torch.as_tensor(m, device=device) for m in (top, weight))
    size, reach = 2 * HALF, int(np.abs(rates).max() * WINDOW) + 4
    groups: list[list[int]] = []
    for k, t in enumerate(times):
        if groups and t - times[groups[-1][0]] <= GROUP_DAYS:
            groups[-1].append(k)
        else:
            groups.append([k])
    middle = [float(times[g].mean()) for g in groups]
    span = math.ceil(np.abs(rates).max() / GROUP_RATE)
    ticks = np.arange(-span, span + 1)
    n = len(ticks)
    wide, small = size + 2 * reach, (size + 2 * reach) // COARSE
    # The weight varies over noise blocks of 32 pixels, so it is summed on a grid of 4 arcsec with its own rounding. It
    # can sit up to 6 arcsec from the numerator, which matters only beside a masked star or an image's edge.
    pooled = torch.nn.functional.avg_pool2d(weight[:, None, : 2 * half, : 2 * half], COARSE)[:, 0]
    floor = 0.25 * float(weight[:, half - 60 : half + 61, half - 60 : half + 61].mean((1, 2)).sum())
    best = torch.full((size, size), -torch.inf, device=device)
    argument = torch.full((size, size), -1, device=device, dtype=torch.int64)
    row_of = [slice(a * n, a * n + n) for a in range(n)]
    east = torch.tensor([round(ux / GROUP_RATE) + span for ux in rates], device=device)
    began = time.time()
    for c in range(len(offsets)):
        tables, shades = [], []
        for g, t0 in zip(groups, middle, strict=True):
            table = torch.zeros((n * n, wide, wide), device=device)
            shade = torch.zeros((n * n, small, small), device=device)
            for a, uy in enumerate(ticks):
                for b, ux in enumerate(ticks):
                    for k in g:
                        sx = offsets[c, k, 0] + ux * GROUP_RATE * (times[k] - t0) + half - HALF - reach
                        sy = offsets[c, k, 1] + uy * GROUP_RATE * (times[k] - t0) + half - HALF - reach
                        ix, iy, jx, jy = round(sx), round(sy), round(sx / COARSE), round(sy / COARSE)
                        table[a * n + b] += top[k, iy : iy + wide, ix : ix + wide]
                        shade[a * n + b] += pooled[k, jy : jy + small, jx : jx + small]
            tables.append(table)
            shades.append(shade)
        # one launch takes every east rate: the last axis of a strided view starts at each rate's column
        views = [t.unfold(2, size, 1) for t in tables]
        dims = [s.unfold(2, size // COARSE, 1) for s in shades]
        for iy, uy in enumerate(rates):
            a = round(uy / GROUP_RATE) + span
            total = torch.zeros((len(rates), size, size), device=device)
            heavy = torch.zeros((len(rates), size // COARSE, size // COARSE), device=device)
            for view, dim, t0 in zip(views, dims, middle, strict=True):
                sy = reach + uy * (t0 - T0)
                y, q = round(sy), round(sy / COARSE)
                sx = [reach + ux * (t0 - T0) for ux in rates]
                x = torch.tensor([round(s) for s in sx], device=device)
                p = torch.tensor([round(s / COARSE) for s in sx], device=device)
                total += view[row_of[a], y : y + size][east, :, x]
                heavy += dim[row_of[a], q : q + size // COARSE][east, :, p]
            root = torch.where(heavy > floor, heavy.rsqrt(), 0.0)
            root = root.repeat_interleave(COARSE, 1).repeat_interleave(COARSE, 2)
            value, ix = torch.where(root > 0, total * root, -torch.inf).max(0)
            argument = torch.where(value > best, (c * len(rates) + iy) * len(rates) + ix, argument)
            best = torch.maximum(best, value)
        # the views hold this orbit's tables, which the card cannot keep beside the next orbit's
        del tables, shades, views, dims, table, shade, view, dim
        if c % 20 == 0:
            print(f"  {c + 1}/{len(offsets)} {time.time() - began:.0f} s", flush=True)
    return best.cpu().numpy(), argument.cpu().numpy()


def report(geo, args, best, argument, kept, rates):
    axis = np.arange(2 * HALF) - HALF
    x, y = np.meshgrid(axis, axis)
    discs = [np.hypot(x - cx, y - cy) <= RADIUS for cx, cy in cells()]
    home = cells().index((0.0, 0.0))
    withheld = geo.field in BLIND and not args.reverse and not args.unblind
    if withheld:
        near = np.hypot(x, y) <= RADIUS + 12
        best, argument = np.where(near, -np.inf, best), np.where(near, -1, argument)
    lines = ["cell_x\tcell_y\tlargest_S\tx\ty\tdistance_au\tradial_au_day\trate_east\trate_north"]
    values = []
    for k, (cell, disc) in enumerate(zip(cells(), discs, strict=True)):
        if k == home and withheld:
            lines.append("0\t0\twithheld" + 6 * "\t-")
            continue
        inside_disc = disc & np.isfinite(best)
        at = np.argmax(np.where(inside_disc, best, -np.inf))
        if not inside_disc.flat[at]:
            lines.append(f"{cell[0]:.0f}\t{cell[1]:.0f}\tuncovered" + 6 * "\t-")
            continue
        code = int(argument.flat[at])
        c, iy, ix = code // len(rates) ** 2, code // len(rates) % len(rates), code % len(rates)
        s = kept[c]
        values.append((k, float(best.flat[at])))
        lines.append(
            f"{cell[0]:.0f}\t{cell[1]:.0f}\t{best.flat[at]:.3f}\t{x.flat[at]}\t{y.flat[at]}\t{s[4]:.2f}\t{s[5]:.6f}\t{rates[ix]:.2f}\t{rates[iy]:.2f}"
        )
    # a reversed path follows no body, so its home cell is a null cell too
    null = np.array([v for k, v in values if args.reverse or k != home])
    if not null.size:
        raise ValueError("no null cell is covered")
    if not withheld and not args.reverse and home not in dict(values):
        raise ValueError("the images do not cover the home cell")
    name = tag(geo, args)
    (geo.work / f"{name}-cells.tsv").write_text("\n".join(lines) + "\n")
    np.savez_compressed(geo.work / f"{name}-best.npz", best=best.astype(np.float32), argument=argument)
    print(f"{name}: null cells {len(null)} median {np.median(null):.2f} largest {null.max():.2f}", end="")
    print("; home cell withheld" if withheld else f"; home cell {dict(values).get(home, math.nan):.2f}")
    if args.inject:
        found = []
        for cell, offset, _, state in bodies_for(geo, args.inject):
            at = np.array(cell) + offset
            found.append((*at, state[4], float(best[np.hypot(x - at[0], y - at[1]) <= 3.0].max())))
        body = ["x\ty\tdistance_au\tlargest_S"] + ["\t".join(f"{v:.3f}" for v in f) for f in found]
        (geo.work / f"{name}-bodies.tsv").write_text("\n".join(body) + "\n")
        s = np.array([f[3] for f in found])
        print(
            f"  bodies {len(s)} median S {np.median(s):.2f}",
            f"quartiles {np.quantile(s, 0.25):.2f}, {np.quantile(s, 0.75):.2f}",
        )


def read_cells(path):
    """Cell center to its largest S and best trial (x, y, distance, radial velocity, two rates).

    A withheld cell reads as None; a cell the images do not cover is left out, so it counts as no null observation.
    """
    with path.open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    keys = ("x", "y", "distance_au", "radial_au_day", "rate_east", "rate_north")
    out: dict[tuple[float, float], tuple[float, list[float]] | None] = {}
    for r in rows:
        cell = float(r["cell_x"]), float(r["cell_y"])
        if r["largest_S"] == "withheld":
            out[cell] = None
        elif r["largest_S"] != "uncovered":
            out[cell] = float(r["largest_S"]), [float(r[k]) for k in keys]
    return out


def tail_probability(null, value):
    """Chance that one noise cell reaches value: half times an exponential with the mean excess of the upper half."""
    null = np.sort(np.asarray(null))
    middle = np.median(null)
    return 0.5 * math.exp(-(value - middle) / float((null[null > middle] - middle).mean()))


def gaussian_width(stamp):
    """Sigma in pixels of a round Gaussian with a free center and floor fitted to a square stamp."""
    from scipy.optimize import least_squares

    h = stamp.shape[0] // 2
    y, x = np.mgrid[-h : h + 1, -h : h + 1].astype(float)

    def misfit(p):
        amplitude, x0, y0, sigma, base = p
        return (base + amplitude * np.exp(-((x - x0) ** 2 + (y - y0) ** 2) / (2 * sigma**2)) - stamp).ravel()

    return abs(float(least_squares(misfit, (stamp.max(), 0.0, 0.0, 1.5, 0.0), x_scale="jac").x[3]))


def along(geo, trial, store):
    """S of the nights before and after T0 on one trial, and the stacked filter map about it."""
    x, y, distance, radial, east, north = trial
    times, top, weight = store["times"], store["top"], store["weight"]
    path = geo.ground([*geo.refit(distance, radial)[0]], times) - geo.ground(geo.reference, times)
    path = path + [x, y] + np.outer(times - T0, [east, north])
    half, h = top.shape[1] // 2, 8
    dy, dx = np.mgrid[-h : h + 1, -h : h + 1].astype(float)
    cut = []
    for k, p in enumerate(path):
        where = [dy + p[1] + half, dx + p[0] + half]
        cut.append([map_coordinates(m[k], where, order=o) for m, o in ((top, 3), (weight, 1))])
    tops, weights = (np.array([c[i] for c in cut]) for i in (0, 1))
    parts = [tops[s, h, h].sum() / math.sqrt(weights[s, h, h].sum()) for s in (times < T0, times >= T0)]
    return parts, tops.sum(0)


def as_stacked(weights, nights, held):
    """The images' weights with each night's sum brought to the weight the stack gives that night."""
    out = np.array(weights, float)
    for group, share in zip(nights, held, strict=True):
        total = out[group].sum()
        out[group] *= share / total if total > 0 else 0.0
    return out


def image_weights(geo, rows, trial):
    """Each image's own weight on one trial's track, zero where the image gives no map."""
    x, y, distance, radial, east, north = trial
    times = np.array([float(r["btjd"]) for r in rows])
    path = geo.ground(geo.refit(distance, radial)[0], times) + [x, y] + np.outer(times - T0, [east, north])
    corner = (geo.n0, geo.east, geo.north)
    tasks = [(geo.work / "frames", r, path[i], 60, corner, []) for i, r in enumerate(rows)]
    maps = all_maps(tasks)
    weights = np.array([0.0 if m is None else float(m[1][60, 60]) for m in maps])
    if geo.field in MEASURED:
        # the spread of each night's whole map, as prepare_stage divides by its square
        full = [np.array([i for i in g if weights[i] > 0], int) for g in nights_of(rows)]
        store = np.load(geo.work / f"{geo.field}-maps.npz")
        half = store["weight"].shape[1] // 2
        held = []
        for group in full:
            if not len(group):
                held.append(0.0)
                continue
            k = int(np.argmin(np.abs(store["times"] - times[group].mean())))
            place = path[group].mean(0) - geo.ground(geo.reference, store["times"][k : k + 1])[0]
            i, j = (int(round(float(v))) + half for v in place[::-1])
            held.append(float(store["weight"][k, i, j]))
        weights = as_stacked(weights, full, held)
    return weights


def point_stamp(geo, rows, weights):
    """The stacked filter map of a point source: each image's PSF correlated with itself, at that image's own weight."""
    dy, dx = np.mgrid[-8:9, -8:9].astype(float) / 1.01
    out = np.zeros((17, 17))
    for row, weight in zip(rows, weights, strict=True):
        if not weight > 0:
            continue
        psf = np.clip(fits.getdata(geo.work / "frames" / names(row)[1][1]).astype(float), 0.0, None)
        psf = np.pad(psf / psf.sum(), 12)
        own = fftconvolve(psf, psf[::-1, ::-1], mode="same")
        middle = own.shape[0] // 2
        out += weight / (psf**2).sum() * map_coordinates(own, [dy + middle, dx + middle], order=3)
    if not out.any():
        raise ValueError("no image holds the track, so the point source has no width")
    return out


def verdict_stage(geo, args):
    ahead = read_cells(geo.work / f"{geo.field}-cells.tsv")
    home = ahead.pop((0.0, 0.0))
    null = np.array([v[0] for v in ahead.values()])
    bar = float(null.max())
    print(f"offset cells {len(null)} quartiles {np.quantile(null, [0.25, 0.5, 0.75]).round(2)} largest {bar:.3f}")
    distance = [math.hypot(*c) for c in ahead]
    print(f"correlation of a cell's largest S with its offset {np.corrcoef(distance, null)[0, 1]:.2f}")
    back = geo.work / f"{geo.field}-reversed-cells.tsv"
    if back.exists():
        turned = np.array([v[0] for v in read_cells(back).values()])
        quarters = np.quantile(turned, [0.25, 0.5, 0.75]).round(2)
        print(f"reversed cells {len(turned)} quartiles {quarters} largest {turned.max():.3f}")
        bar_turned = float(turned.max())
    else:
        print("reversed cells not run")
        bar_turned = None
    limit = 1e-3
    if geo.field in PAIRED:
        # two tracks of one peak: the larger bar of both, and half the tail probability
        limit /= len(PAIRED)
        for other in set(PAIRED) - {geo.field}:
            cells = read_cells(geo.work / f"{other}-cells.tsv")
            bar = max(bar, *(v[0] for c, v in cells.items() if c != (0.0, 0.0)))
            turned = read_cells(geo.work / f"{other}-reversed-cells.tsv").values()
            bar_turned = max(bar_turned, *(v[0] for v in turned))
        print(f"bars of both tracks: offset {bar:.3f}, reversed {bar_turned:.3f}")
    for m in MAGNITUDES:
        path = geo.work / f"{geo.field}-inject{m}-bodies.tsv"
        if path.exists():
            s = np.loadtxt(path, skiprows=1)[:, 3]
            print(f"r {m}: recovered {(s > bar).sum()} of {len(s)}, median S {np.median(s):.2f}, least {s.min():.2f}")
    if home is None:
        print("target cell withheld")
        return
    value, trial = home
    store = np.load(geo.work / f"{geo.field}-maps.npz")
    parts, stamp = along(geo, trial, store)
    rows = load_rows(geo, "forward")
    wide, point = gaussian_width(stamp), gaussian_width(point_stamp(geo, rows, image_weights(geo, rows, trial)))
    chance = tail_probability(null, value)
    print(f"home cell S {value:.3f} at {trial}; tail p {chance:.2e}; halves {parts[0]:.2f} and {parts[1]:.2f}")
    print(f"width of the stacked source {wide:.2f} arcsec, of a point source {point:.2f}, ratio {wide / point:.2f}")
    tests = {
        "above every offset cell": value > bar,
        "above every reversed cell": None if bar_turned is None else value > bar_turned,
        f"tail p at or below {limit:g}": chance <= limit,
        "both halves at 2.5": min(parts) >= 2.5,
        "point source": abs(wide / point - 1.0) <= 0.25,
    }
    print("; ".join(f"{k}: {'not run' if v is None else 'yes' if v else 'no'}" for k, v in tests.items()))
    print("reading:", reading(tests))


def reading(tests):
    """The registered reading of the tests; a test that was not run is None and leaves the discovery standard open."""
    offset = tests["above every offset cell"]
    if offset is None:
        raise ValueError("the offset null always runs")
    if not offset:
        return "noise"
    if not all(v for v in tests.values() if v is not None):
        return "follow-up target"
    if any(v is None for v in tests.values()):
        return "above every offset cell; discovery standard not evaluated"
    return "discovery standard met"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("stage", choices=("frames", "fetch", "prepare", "search", "verdict"))
    parser.add_argument("field", choices=sorted(FIELDS))
    parser.add_argument("work", type=Path)
    parser.add_argument("binned", type=Path)
    parser.add_argument("--reverse", action="store_true")
    parser.add_argument("--inject", type=float, choices=MAGNITUDES)
    parser.add_argument("--unblind", action="store_true")
    args = parser.parse_args(argv)
    geo = Geometry(args.field, args.work, args.binned)
    if args.stage in ("frames", "fetch"):
        {"frames": frames_stage, "fetch": fetch_stage}[args.stage](geo)
    else:
        {"prepare": prepare_stage, "search": search_stage, "verdict": verdict_stage}[args.stage](geo, args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
