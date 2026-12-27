"""Stack Pan-STARRS1 single exposures along the JPL track of a known body.

Usage: po175_ps1_stack.py STAGE BODY WORK [--unblind], with BODY po175 (2018 PO175, the target) or xv50 (2007 XV50, the
control) and WORK a scratch directory. Stages:

frames   the exposures the Solar System Object Image Search lists and the JPL track; writes BODY-exposures.tsv
fetch    cutouts of each warp and of the stacked image of its filter, sizes and sha256 in BODY-manifest.tsv
search   the largest S of every cell, and the injected bodies; the target's home cell is withheld without --unblind

The record is PREDICTIONS-po175-ps1-stack.md. Offsets are in arcsec east and north of the track.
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
import urllib.error
import urllib.parse
import urllib.request
import warnings
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS, FITSFixedWarning
from scipy.interpolate import CubicSpline
from scipy.ndimage import map_coordinates
from scipy.signal import fftconvolve

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import parallel  # noqa: E402
import qrng_seeds  # noqa: E402

BODIES = {
    "po175": ("2018 PO175", "DES=2018 PO175;", "(2018 PO175)"),
    "xv50": ("2007 XV50", "470443;", "470443 (2007 XV50)"),
}
SSOIS = "https://www.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/cadcbin/ssos/ssosclf.pl"
HORIZONS = "https://ssd.jpl.nasa.gov/api/horizons.api"
ARCHIVE = "https://ps1images.stsci.edu"
# FWHM in arcsec, and the magnitude in the filter less that in r, of the assumed colors
FILTERS = {"g": (1.31, 0.65), "r": (1.19, 0.0), "i": (1.11, -0.25), "z": (1.07, -0.35)}
ERROR_YEARS, ERROR = (2010.0, 2011.1, 2012.0, 2013.0, 2014.0, 2015.1), (2.49, 2.10, 1.74, 1.40, 1.11, 0.86)
RADIUS, STEP = 7.5, 0.25
CELL, CELLS = 16.0, 3
PIXELS, SCALE = 480, 0.25
CLIP, STATIC = 5.0, 4.0
MAGNITUDES = (21.9, 22.4, 22.9)
SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-26T190001Z.json#1"


def get(url, timeout=180):
    with urllib.request.urlopen(url, timeout=timeout) as response:  # noqa: S310
        return response.read()


def shape(mjd):
    """The track's error at a date over its error at 2010.0."""
    year = 2000.0 + (np.asarray(mjd, float) - 51544.5) / 365.25
    return np.interp(year, ERROR_YEARS, ERROR) / ERROR[0]


def track(work, body):
    path = work / f"{body}-horizons.json"
    _, command, title = BODIES[body]
    if not path.exists():
        query = {"format": "json", "COMMAND": f"'{command}'", "OBJ_DATA": "NO", "MAKE_EPHEM": "YES"}
        query |= {"EPHEM_TYPE": "OBSERVER", "CENTER": "'F51'", "START_TIME": "'2009-12-01'"}
        query |= {"STOP_TIME": "'2015-04-01'", "STEP_SIZE": "'1 d'", "QUANTITIES": "'1'", "ANG_FORMAT": "DEG"}
        query |= {"CSV_FORMAT": "YES", "CAL_FORMAT": "JD", "EXTRA_PREC": "YES"}
        path.write_bytes(get(f"{HORIZONS}?{urllib.parse.urlencode(query)}"))
    result = json.loads(path.read_text())["result"]
    if f"Target body name: {title}" not in result:
        raise ValueError("Horizons answered for another body")
    rows = [r.split(",") for r in result.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()]
    table = np.array([[float(r[0]) - 2400000.5, float(r[3]), float(r[4])] for r in rows])
    return CubicSpline(table[:, 0], table[:, 1:])


def frames_stage(work, body):
    query = {"lang": "en", "object": BODIES[body][0], "search": "bynameHorizons", "epoch1": "2009 12 01"}
    query |= {"epoch2": "2015 04 01", "eunits": "bern", "extres": "no", "xyres": "no", "format": "tsv"}
    answer = get(f"{SSOIS}?{urllib.parse.urlencode(query)}").decode("utf8", "replace")
    listed = list(csv.DictReader(io.StringIO(answer), delimiter="\t"))
    where, lines = track(work, body), ["image\tmjd\tfilter\tra\tdec"]
    for r in listed:
        if "Pan-STARRS1" in (r["Telescope/Instrument"] or "") and r["Filter"] in FILTERS:
            ra, dec = where(float(r["MJD"]))
            gap = math.hypot((ra - float(r["Object_RA"])) * math.cos(math.radians(dec)), dec - float(r["Object_Dec"]))
            if gap * 3600 > 5.0:
                raise ValueError(f"{r['Image']}: the image search and Horizons differ by {gap * 3600:.1f} arcsec")
            lines.append(f"{r['Image']}\t{r['MJD']}\t{r['Filter']}\t{ra:.7f}\t{dec:.7f}")
    if len(lines) == 1:
        raise ValueError("the image search lists no exposure")
    (work / f"{body}-exposures.tsv").write_text("\n".join(lines) + "\n")
    print(body, "exposures", len(lines) - 1)


def load_rows(work, body):
    with (work / f"{body}-exposures.tsv").open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def cutouts(row):
    """URL and cutout name of the warp and of the stacked image of its sky cell and filter."""
    parts = row["image"].split(".")  # rings.v3.skycell.PROJ.CELL.wrp.FILTER.MJD_EXP
    folder = f"{ARCHIVE}/rings.v3.skycell/{parts[3]}/{parts[4]}/"
    images = (row["image"] + ".fits", ".".join([*parts[:5], "stk", row["filter"], "unconv", "fits"]))
    tag = row["image"].replace("rings.v3.skycell.", "")
    return [(folder + n, f"{tag}.{kind}.fits") for n, kind in zip(images, ("warp", "stack"), strict=True)]


def cut(answer, places):
    """The square of PIXELS about each (path, ra, dec) of one archive image, written with its own world coordinates."""
    with warnings.catch_warnings(), fits.open(io.BytesIO(answer)) as hdus:
        warnings.simplefilter("ignore")
        hdu = next(h for h in hdus if h.data is not None)
        data, header = hdu.data, hdu.header
        wcs = WCS(header)
        for path, ra, dec in places:
            x, y = (round(float(v)) - PIXELS // 2 for v in wcs.all_world2pix(ra, dec, 0))
            out = np.full((PIXELS, PIXELS), np.nan, np.float32)
            y0, y1, x0, x1 = max(y, 0), min(y + PIXELS, data.shape[0]), max(x, 0), min(x + PIXELS, data.shape[1])
            if y1 > y0 and x1 > x0:
                out[y0 - y : y1 - y, x0 - x : x1 - x] = data[y0:y1, x0:x1]
            card = wcs.to_header()
            card["CRPIX1"], card["CRPIX2"] = card["CRPIX1"] - x, card["CRPIX2"] - y
            for key in ("FPA.ZP", "EXPTIME", "BSOFTEN", "BOFFSET"):
                if key in header:
                    card[f"HIERARCH {key}" if "." in key else key] = header[key]
            fits.PrimaryHDU(out, card).writeto(path, overwrite=True)


def fetch_one(task):
    """Size and sha256 of one archive image, of which only the cutouts are kept; a missing file is recorded."""
    url, places = task
    for attempt in range(6):
        try:
            answer = get(url)
        except urllib.error.HTTPError as error:
            if error.code == 404:
                return url, None, "absent"
        except OSError:
            pass
        else:
            cut(answer, places)
            return url, len(answer), hashlib.sha256(answer).hexdigest()
        time.sleep(5 * (attempt + 1))
    return url, None, "failed"


def fetch_stage(work, body):
    store = work / "cutouts"
    store.mkdir(exist_ok=True)
    wanted = {}
    for row in load_rows(work, body):
        for url, name in cutouts(row):
            wanted.setdefault(url, []).append((store / name, float(row["ra"]), float(row["dec"])))
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        done = list(pool.map(fetch_one, wanted.items()))
    lines = ["url\tbytes\tsha256"] + ["\t".join(str(v) for v in d) for d in done]
    (work / f"{body}-manifest.tsv").write_text("\n".join(lines) + "\n")
    absent, failed = (sum(d[2] == w for d in done) for w in ("absent", "failed"))
    print(body, "files", len(done), "absent", absent, "failed", failed, "bytes", sum(d[1] or 0 for d in done))


def noise(image):
    good = image[np.isfinite(image)]
    if good.size < image.size // 4:
        return math.nan, math.nan
    middle = np.median(good)
    scatter = 1.4826 * np.median(np.abs(good - middle))
    return float(middle), float(scatter)


def gaussian(fwhm):
    sigma = fwhm / 2.3548 / SCALE
    y, x = np.mgrid[-12:13, -12:13]
    k = np.exp(-(x**2 + y**2) / (2 * sigma**2))
    return k / k.sum()


def linear(data, header):
    """Counts of an image that may be stored on the survey's asinh scale."""
    if "BSOFTEN" not in header:
        return data
    a = data * 0.4 * math.log(10.0)
    return header["BOFFSET"] + header["BSOFTEN"] * 2.0 * np.sinh(a)


def read_image(path):
    with fits.open(path) as hdus:
        hdu = next(h for h in hdus if h.data is not None)
        return linear(hdu.data.astype(float), hdu.header), hdu.header


def zero_point(header):
    """Magnitude of one count in the exposure."""
    return float(header["FPA.ZP"]) + 2.5 * math.log10(float(header["EXPTIME"]))


def exposure_maps(task):
    """Matched-filter numerator and weight for r = 22.5 on a grid of STEP arcsec about the track; None without data."""
    store, row, bodies = task
    warp, stack = (store / name for _, name in cutouts(row))
    if not warp.exists() or not stack.exists():
        return None
    data, header = read_image(warp)
    deep, _ = read_image(stack)
    if deep.shape != data.shape:
        return None
    fwhm, color = FILTERS[row["filter"]]
    psf, scale = gaussian(fwhm), 10.0 ** (-0.4 * (22.5 + color - zero_point(header)))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", FITSFixedWarning)
        wcs = WCS(header)
    half = CELL * CELLS + RADIUS + 1
    axis = np.arange(-half, half + STEP / 2, STEP)
    east, north = np.meshgrid(axis, axis)
    ra, dec = float(row["ra"]), float(row["dec"])
    px, py = wcs.all_world2pix(ra + east / 3600 / math.cos(math.radians(dec)), dec + north / 3600, 0)
    static_middle, static_scatter = noise(deep)
    if not static_scatter > 0:
        return None
    smooth = fftconvolve(np.nan_to_num(deep - static_middle), psf, mode="same")
    static = smooth > STATIC * static_scatter * math.sqrt((psf**2).sum())
    # the sky level leaves the static sources out: with them it reads high, and every sum over the track low
    middle, scatter = noise(np.where(static, np.nan, data))
    if not scatter > 0:
        return None
    clean = data - middle
    if bodies:
        yy, xx = np.mgrid[: data.shape[0], : data.shape[1]]
        sigma = fwhm / 2.3548 / SCALE
        for (bx, by), magnitude in bodies:
            f = 1.0 if row.get("placed") else float(shape(float(row["mjd"])))
            cell = CELL * np.round(np.array([bx, by]) / CELL)
            at = cell + (np.array([bx, by]) - cell) * f
            cx, cy = wcs.all_world2pix(ra + at[0] / 3600 / math.cos(math.radians(dec)), dec + at[1] / 3600, 0)
            flux = 10.0 ** (-0.4 * (magnitude + color - zero_point(header)))
            clean = clean + flux * np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * sigma**2)) / (
                2 * math.pi * sigma**2
            )
    good = np.isfinite(clean) & np.isfinite(deep) & ~static & (np.abs(np.nan_to_num(clean)) <= CLIP * scatter)
    inverse = good / scatter**2
    top = fftconvolve(np.where(good, clean, 0.0) * inverse, psf, mode="same") * scale
    weight = np.clip(fftconvolve(inverse, psf**2, mode="same"), 0.0, None) * scale**2
    # half of a point source's weight at least: a source under a mask leaves its edge
    weight_full = (psf**2).sum() * scale**2 / scatter**2
    out = [map_coordinates(m, [py, px], order=1, cval=0.0) for m in (top, weight)]
    empty = out[1] < 0.5 * weight_full
    out[0][empty] = out[1][empty] = 0.0
    return out


def cells():
    ticks = range(-CELLS, CELLS + 1)
    return [(CELL * i, CELL * j) for j in ticks for i in ticks]


def bodies_for(magnitude):
    """One injected body in each null cell, by its offset at 2010.0 from the track."""
    rng = np.random.default_rng([qrng_seeds.resolve(SEED, ROOT)[0], MAGNITUDES.index(magnitude)])
    out = []
    for cell in cells():
        if cell == (0.0, 0.0):
            continue
        while math.hypot(*(offset := rng.uniform(-RADIUS, RADIUS, 2))) > RADIUS:
            pass
        out.append((np.array(cell) + offset, magnitude))
    return out


def scan(maps, mjd, null=None):
    """Largest S and its offset for each cell; the S of every offset of the other cells is appended to null."""
    steps = np.arange(-RADIUS, RADIUS + STEP / 2, STEP)
    dx, dy = (g.ravel() for g in np.meshgrid(steps, steps))
    keep = np.hypot(dx, dy) <= RADIUS
    dx, dy = dx[keep], dy[keep]
    half, factor = maps[0][0].shape[0] // 2, shape(mjd)
    out = {}
    for cx, cy in cells():
        top = weight = np.zeros(len(dx))
        for (t, w), f in zip(maps, factor, strict=True):
            iy = np.round((cy + f * dy) / STEP).astype(int) + half
            ix = np.round((cx + f * dx) / STEP).astype(int) + half
            top, weight = top + t[iy, ix], weight + w[iy, ix]
        s = np.where(weight > 0, top / np.sqrt(np.where(weight > 0, weight, 1.0)), -np.inf)
        k = int(np.argmax(s))
        if null is not None and (cx, cy) != (0.0, 0.0):
            null.append(s[np.isfinite(s)])
        if np.isfinite(s[k]):
            out[cx, cy] = (float(s[k]), float(dx[k]), float(dy[k]), float(top[k] / weight[k]), float(weight[k] ** -0.5))
    return out


def prepared(work, body, bodies):
    rows = load_rows(work, body)
    maps = parallel.ordered_map(exposure_maps, [(work / "cutouts", r, bodies) for r in rows], min_items=2)
    # neighboring sky cells overlap, so one exposure can have two warps of the same photons; the fuller one is kept
    best: dict[tuple[str, str], int] = {}
    for i, m in enumerate(maps):
        exposure = rows[i]["mjd"], rows[i]["filter"]
        if m is not None and (exposure not in best or m[1].sum() > maps[best[exposure]][1].sum()):
            best[exposure] = i
    held = sorted(best.values())
    if not held:
        raise ValueError("no exposure gives a map")
    return [rows[i] for i in held], [maps[i] for i in held]


def search_stage(work, body, unblind):
    home = (0.0, 0.0)
    rows, maps = prepared(work, body, [])
    mjd = np.array([float(r["mjd"]) for r in rows])
    offsets: list[np.ndarray] = []
    found = scan(maps, mjd, offsets)
    null = np.array([v[0] for c, v in found.items() if c != home])
    if len(null) < 40:
        raise ValueError(f"only {len(null)} null cells are covered")
    print(
        f"{body}: exposures {len(rows)}, null cells {len(null)} median {np.median(null):.2f} largest {null.max():.2f}"
    )
    if offsets:
        every = np.concatenate(offsets)
        print(f"  S over all null offsets: mean {every.mean():.2f}, spread {every.std():.2f}")
    if body == "po175" and not unblind:
        found.pop(home, None)
        for magnitude in MAGNITUDES:
            _, layered = prepared(work, body, bodies_for(magnitude))
            s = np.array([v[0] for c, v in scan(layered, mjd).items() if c != home])
            print(f"  r {magnitude}: recovered {(s > null.max()).sum()} of {len(s)}, median S {np.median(s):.2f}")
        print("  home cell withheld")
    elif home not in found:
        raise ValueError("no exposure covers the home cell")
    else:
        s, dx, dy, flux, error = found[home]
        print(f"  home cell S {s:.2f} at ({dx:.2f}, {dy:.2f}) arcsec at 2010.0; r {22.5 - 2.5 * math.log10(flux):.2f}")
        print("  above every null cell:", "yes" if s > null.max() else "no")
        for name, (_, color) in FILTERS.items():
            part = [(m, f) for r, m, f in zip(rows, maps, shape(mjd), strict=True) if r["filter"] == name]
            half = maps[0][0].shape[0] // 2
            at = [(round(f * dy / STEP) + half, round(f * dx / STEP) + half) for _, f in part]
            t, w = (sum(m[k][p] for (m, _), p in zip(part, at, strict=True)) for k in (0, 1))
            if w > 0 and t > 0:
                size = 22.5 + color - 2.5 * math.log10(t / w)
                print(f"  {name}: S {t / math.sqrt(w):.2f}, magnitude {size:.2f} +- {1.0857 * math.sqrt(w) / t:.2f}")
            else:
                print(f"  {name}: no positive flux")
        middle = np.median(mjd)
        for name, side in (("before", mjd < middle), ("from", mjd >= middle)):
            part = [(m, f) for m, f, on in zip(maps, shape(mjd), side, strict=True) if on]
            at = [(round(f * dy / STEP) + half, round(f * dx / STEP) + half) for _, f in part]
            t, w = (sum(m[k][p] for (m, _), p in zip(part, at, strict=True)) for k in (0, 1))
            print(f"  exposures {name} MJD {middle:.0f}: {len(part)}, S {t / math.sqrt(w) if w > 0 else math.nan:.2f}")
    lines = ["cell_x\tcell_y\tlargest_S\tx\ty\tflux\tflux_error"]
    lines += ["\t".join(f"{v:.3f}" for v in (*c, *v)) for c, v in found.items()]
    (work / f"{body}-cells.tsv").write_text("\n".join(lines) + "\n")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("stage", choices=("frames", "fetch", "search"))
    parser.add_argument("body", choices=sorted(BODIES))
    parser.add_argument("work", type=Path)
    parser.add_argument("--unblind", action="store_true")
    args = parser.parse_args(argv)
    if args.stage == "search":
        search_stage(args.work, args.body, args.unblind)
    else:
        {"frames": frames_stage, "fetch": fetch_stage}[args.stage](args.work, args.body)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
