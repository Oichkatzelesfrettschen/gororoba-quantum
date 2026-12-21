"""Cross-sector cutouts and dense orbit-family tracks for the stage 3 sector 19 candidate.

Usage:
  blind_s19_cross_data.py fetch ROOT KEY      write ROOT/KEY/{cube.npy,time.npy,wcs.txt,origin.json,provenance.json}
  blind_s19_cross_data.py family ROOT BINNED  write ROOT/KEY/family.npz for every KEY, from the cutouts of fetch
  blind_s19_cross_data.py check ROOT BINNED   verify the interface files, the density and the sector 19 frame check

KEY is SECTOR-CAMERA-CCD: 59-1-4, 73-1-4, 73-1-3 (TESScut) or 19-1-4 (the sector 19 calibrated frames in
ROOT/../s19-ccd14/ffi). Each cutout box is the family's extent in blind-s19-candidate/family-samples.tsv plus a 32 pixel
margin on every side (none for 19-1-4), clipped to the science area (columns 45 to 2092, rows 1 to 2048, one-based).
cube.npy holds the three-hour means of the QUALITY 0 frames (bins counted from the first accepted frame, as
tess.ffi_field.bin_frames does), time.npy the nominal bin centres in BTJD, and origin.json the one-based CCD column and
row of cutout pixel (0, 0). A TESScut cutout is 84 pixels square at most per request; the tiles overlap by 6 pixels
and are stitched by the corner each tile's header records, and the cutout WCS is one TAN-SIP fit to the tiles' own WCS.
family.npz holds params (members, 4) = (distance au, offset east, offset north in grid steps, radial velocity au/day)
and pixels (members, bins, 2), the 0-based cutout (x, y) of each member at every bin. The members are
those of blind_s19_candidate_family.py made dense: their heliocentric two-body tracks start at the sector 19 candidate
pixel at t0, the midpoint of the sector 19 bins, and a lattice in the principal directions of the tracks' response to
the four parameters spaces them so that, in each later-sector cutout, another member lies within 1 pixel at every bin.
"""

import hashlib
import json
import math
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import warnings
import zipfile
from pathlib import Path

import numpy as np
from astropy.coordinates import SkyCoord
from astropy.io import fits
from astropy.wcs import WCS, FITSFixedWarning
from astropy.wcs.utils import fit_wcs_from_points

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "gororoba_quantum"))
import parallel  # noqa: E402

TESSCUT = "https://mast.stsci.edu/tesscut/api/v0.1/astrocut"
SCIENCE_COLUMNS = (45, 2092)
SCIENCE_ROWS = (1, 2048)
MARGIN = 32
TILE = 84
OVERLAP = 6
BINS_PER_DAY = 8
TARGETS = {
    "59-1-4": (59, 1, 4, (1240, 1694), (1522, 1595), MARGIN),
    "73-1-4": (73, 1, 4, (46, 369), (1450, 1556), MARGIN),
    "73-1-3": (73, 1, 3, (1942, 2092), (1498, 1575), MARGIN),
    "19-1-4": (19, 1, 4, (45, 301), (1793, 2048), 0),
}


def target_box(key):
    """Sector, camera, CCD and the one-based inclusive (column, row) bounds of the cutout of KEY."""
    sector, camera, ccd, cols, rows, margin = TARGETS[key]
    c0, c1 = max(cols[0] - margin, SCIENCE_COLUMNS[0]), min(cols[1] + margin, SCIENCE_COLUMNS[1])
    r0, r1 = max(rows[0] - margin, SCIENCE_ROWS[0]), min(rows[1] + margin, SCIENCE_ROWS[1])
    return sector, camera, ccd, (c0, c1), (r0, r1)


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 24), b""):
            digest.update(block)
    return digest.hexdigest()


def trash(path):
    subprocess.run(["trash-put", str(path)], check=True)


def tile_starts(lo, hi):
    """First pixels of tiles of TILE pixels that overlap by OVERLAP and cover LO..HI (inclusive)."""
    if hi - lo + 1 <= TILE:
        return [lo]
    starts = list(range(lo, hi - TILE + 2, TILE - OVERLAP))
    if starts[-1] + TILE - 1 < hi:
        starts.append(hi - TILE + 1)
    return starts


def tile_corner(header):
    """One-based detector column and row of a tile's first pixel, from the physical WCS of its flux column."""
    corner = []
    for axis in (1, 2):
        step = header[f"{axis}CDL5P"]
        value = header[f"{axis}CRV5P"] + (1 - header[f"{axis}CRP5P"]) * step
        if step != 1 or not np.isfinite(value) or value != int(value):
            raise ValueError("expected integer detector positions on a unit grid")
        corner.append(int(value))
    return corner


def bin_labels(t, ok):
    """Three-hour bin label of each exposure, counted from the first accepted one (field_reader.bin_edges)."""
    return np.floor((t - t[ok][0]) * BINS_PER_DAY)


def download(url, path, attempts=4):
    for attempt in range(attempts):
        try:
            digest, size = hashlib.sha256(), 0
            with urllib.request.urlopen(url, timeout=3600) as response, open(path, "wb") as f:  # noqa: S310
                for block in iter(lambda: response.read(1 << 23), b""):
                    f.write(block)
                    digest.update(block)
                    size += len(block)
            return digest.hexdigest(), size
        except OSError:
            if attempt == attempts - 1:
                raise
            time.sleep(30 * (attempt + 1))
    raise AssertionError("unreachable")


def bin_tile(path):
    """Three-hour means of the QUALITY 0 frames of one TESScut tile, with the tile's corner, WCS and frame counts."""
    with fits.open(path, memmap=True) as h:
        data, header = h[1].data, h[1].header
        t = np.asarray(data["TIME"], np.float64)
        ok = (np.asarray(data["QUALITY"]) == 0) & np.isfinite(t)
        if not ok.any() or np.any(np.diff(t[ok]) <= 0):
            raise ValueError("frame times are not increasing")
        label = bin_labels(t, ok).astype(np.int64)
        bins = int(label[ok].max()) + 1
        flux = data["FLUX"]
        total = np.zeros((bins, *flux.shape[1:]))
        count = np.zeros((bins, *flux.shape[1:]), np.int32)
        for b in np.unique(label[ok]):
            rows = np.flatnonzero(ok & (label == b))
            block = np.asarray(flux[rows], np.float64)
            finite = np.isfinite(block)
            total[b] = np.where(finite, block, 0.0).sum(0)
            count[b] = finite.sum(0)
        with np.errstate(invalid="ignore", divide="ignore"):
            mean = np.where(count > 0, total / count, np.nan).astype(np.float32)
        return {
            "mean": mean,
            "t_first": float(t[ok][0]),
            "frames": int(len(t)),
            "accepted": int(ok.sum()),
            "corner": tile_corner(header),
            "wcs": h[2].header.tostring(),
            "cadence": np.asarray(data["CADENCENO"], np.int64),
        }


def fetch_tile(item):
    """Request, download, bin, hash and trash one TESScut tile; resumable through its npz in the tile directory."""
    root, key, ra, dec, col, row = item
    sector, camera, ccd, _, _ = target_box(key)
    tiles = root / "_tiles" / key
    tiles.mkdir(parents=True, exist_ok=True)
    stem = tiles / f"c{col}r{row}"
    done = stem.with_suffix(".json")
    if done.exists():
        return json.loads(done.read_text())
    query = {"ra": f"{ra:.9f}", "dec": f"{dec:.9f}", "y": TILE, "x": TILE, "units": "px", "sector": sector}
    url = f"{TESSCUT}?{urllib.parse.urlencode(query)}"
    started = time.time()
    archive = stem.with_suffix(".zip")
    sha, size = download(url, archive)
    with zipfile.ZipFile(archive) as z:
        names = []
        for name in z.namelist():
            with z.open(name) as member, fits.open(member) as h:
                if [h[0].header.get(k) for k in ("SECTOR", "CAMERA", "CCD")] == [sector, camera, ccd]:
                    names.append(name)
        if len(names) != 1:
            raise ValueError(f"{archive.name}: {len(names)} members for CCD {ccd}")
        member_path = Path(z.extract(names[0], tiles))
    result = bin_tile(member_path)
    np.savez(stem.with_suffix(".npz"), mean=result["mean"], cadence=result["cadence"])
    meta = {
        "request": query,
        "url": url,
        "archive_sha256": sha,
        "archive_bytes": size,
        "member": names[0],
        "t_first": result["t_first"],
        "frames": result["frames"],
        "accepted": result["accepted"],
        "corner": result["corner"],
        "wcs": result["wcs"],
        "seconds": round(time.time() - started, 1),
    }
    trash(member_path)
    trash(archive)
    done.write_text(json.dumps(meta))
    return meta


def pixel_center_sky(sector, camera, ccd, col, row):
    from tess_stars2px import tess_stars2px_reverse_function_entry

    out = tess_stars2px_reverse_function_entry(sector, camera, ccd, float(col), float(row))
    return float(out[0]), float(out[1])


def fit_cutout_wcs(tile_metas, col0, row0, ncols, nrows):
    """One TAN-SIP WCS fitted to the tiles' own WCS over the cutout; returns it and the largest residual in pixels."""
    xs, ys, ra, dec = [], [], [], []
    wcs_list = []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", FITSFixedWarning)
        for meta in tile_metas:
            wcs_list.append(WCS(fits.Header.fromstring(meta["wcs"])))
    for gx in range(0, ncols, 8):
        for gy in range(0, nrows, 8):
            best, margin = None, -1.0
            for meta, w in zip(tile_metas, wcs_list, strict=True):
                x, y = gx + col0 - meta["corner"][0], gy + row0 - meta["corner"][1]
                m = min(x, y, TILE - 1 - x, TILE - 1 - y)
                if m > margin:
                    best, margin = (meta, w, x, y), m
            if best is None or margin < 0:
                continue
            _, w, x, y = best
            sky = w.all_pix2world([[x, y]], 0)[0]
            xs.append(gx)
            ys.append(gy)
            ra.append(sky[0])
            dec.append(sky[1])
    world = SkyCoord(ra, dec, unit="deg")
    fitted = fit_wcs_from_points((np.array(xs), np.array(ys)), world, proj_point="center", sip_degree=4)
    back = fitted.all_world2pix(np.array(ra), np.array(dec), 0)
    residual = float(np.max(np.hypot(back[0] - xs, back[1] - ys)))
    return fitted, residual


def fetch_cmd(root, key):
    sector, camera, ccd, (c0, c1), (r0, r1) = target_box(key)
    out = root / key
    out.mkdir(parents=True, exist_ok=True)
    if sector == 19:
        return fetch_s19(root, key)
    items = []
    for col in tile_starts(c0, c1):
        for row in tile_starts(r0, r1):
            ra, dec = pixel_center_sky(sector, camera, ccd, col + TILE // 2, row + TILE // 2)
            items.append((root, key, ra, dec, col, row))
    started = time.time()
    metas = list(parallel.ordered_map(fetch_tile, items, min_items=1))
    ncols, nrows = c1 - c0 + 1, r1 - r0 + 1
    first = metas[0]
    if any(m["t_first"] != first["t_first"] for m in metas):
        raise ValueError("tiles disagree on the first accepted frame")
    cubes, covered = None, np.zeros((nrows, ncols), bool)
    bins = None
    for meta in metas:
        stem = root / "_tiles" / key / f"c{meta['corner'][0]}r{meta['corner'][1]}"
        z = np.load(stem.with_suffix(".npz"))
        mean = z["mean"]
        if cubes is None:
            bins = mean.shape[0]
            cubes = np.full((bins, nrows, ncols), np.nan, np.float32)
        elif mean.shape[0] != bins:
            raise ValueError("tiles disagree on the bin count")
        cx, cy = meta["corner"][0] - c0, meta["corner"][1] - r0
        x0, x1 = max(cx, 0), min(cx + mean.shape[2], ncols)
        y0, y1 = max(cy, 0), min(cy + mean.shape[1], nrows)
        cubes[:, y0:y1, x0:x1] = mean[:, y0 - cy : y1 - cy, x0 - cx : x1 - cx]
        covered[y0:y1, x0:x1] = True
    if not covered.all():
        raise ValueError(f"{int((~covered).sum())} cutout pixels are outside every tile")
    fitted, residual = fit_cutout_wcs(metas, c0, r0, ncols, nrows)
    times = first["t_first"] + (np.arange(bins) + 0.5) / BINS_PER_DAY
    write_cutout(out, cubes, times, fitted, (c0, r0), sector, camera, ccd)
    provenance = {
        "fetch": {
            "service": TESSCUT,
            "tiles": [{k: v for k, v in m.items() if k != "wcs"} for m in metas],
            "wcs_fit_max_residual_px": residual,
            "frames": first["frames"],
            "accepted": first["accepted"],
            "bins": int(bins),
            "bins_with_data": int(np.isfinite(cubes).any(axis=(1, 2)).sum()),
            "download_bytes": int(sum(m["archive_bytes"] for m in metas)),
            "seconds": round(time.time() - started, 1),
            "cube_sha256": sha256_file(out / "cube.npy"),
        }
    }
    update_provenance(out, provenance)
    print(key, cubes.shape, residual, provenance["fetch"]["download_bytes"], provenance["fetch"]["seconds"])


def write_cutout(out, cube, times, wcs, origin, sector, camera, ccd):
    np.save(out / "cube.npy", cube)
    np.save(out / "time.npy", np.asarray(times, np.float64))
    (out / "wcs.txt").write_text(wcs.to_header_string(relax=True))
    (out / "origin.json").write_text(
        json.dumps({"sector": sector, "camera": camera, "ccd": ccd, "column0": origin[0], "row0": origin[1]}) + "\n"
    )


def update_provenance(out, parts):
    path = out / "provenance.json"
    record = json.loads(path.read_text()) if path.exists() else {}
    record.update(parts)
    path.write_text(json.dumps(record, indent=1, sort_keys=True) + "\n")


def _bin_s19(item):
    paths, rows, cols = item
    total = np.zeros((rows[1] - rows[0] + 1, cols[1] - cols[0] + 1))
    for p in paths:
        with fits.open(p, memmap=True) as h:
            total += np.asarray(h[1].data[rows[0] - 1 : rows[1], cols[0] - 1 : cols[1]], np.float64)
    return (total / len(paths)).astype(np.float32)


def fetch_s19(root, key):
    sector, camera, ccd, (c0, c1), (r0, r1) = target_box(key)
    ffi = root.parent / "s19-ccd14" / "ffi"
    paths = sorted(ffi.glob(f"tess*-s{sector:04}-{camera}-{ccd}-*_ffic.fits"))
    started = time.time()
    records = []
    for p in paths:
        with fits.open(p, memmap=True) as h:
            hd = h[1].header
            records.append((0.5 * (float(hd["TSTART"]) + float(hd["TSTOP"])), int(hd["DQUALITY"])))
    order = np.argsort([r[0] for r in records], kind="stable")
    paths = [paths[i] for i in order]
    t = np.array([records[i][0] for i in order])
    ok = np.array([records[i][1] for i in order]) == 0
    label = bin_labels(t, ok).astype(np.int64)
    bins = int(label[ok].max()) + 1
    items = [([paths[i] for i in np.flatnonzero(ok & (label == b))], (r0, r1), (c0, c1)) for b in range(bins)]
    nonempty = [b for b in range(bins) if items[b][0]]
    means = list(parallel.ordered_map(_bin_s19, [items[b] for b in nonempty], min_items=1))
    cube = np.full((bins, r1 - r0 + 1, c1 - c0 + 1), np.nan, np.float32)
    for b, mean in zip(nonempty, means, strict=True):
        cube[b] = mean
    times = t[ok][0] + (np.arange(bins) + 0.5) / BINS_PER_DAY
    reference = (root.parent / "s19-ccd14" / "binned" / "wcs.txt").read_text()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", FITSFixedWarning)
        full = WCS(fits.Header.fromstring(reference))
        cut = full.slice((slice(r0 - 1, r1), slice(c0 - 1, c1)))
    out = root / key
    write_cutout(out, cube, times, cut, (c0, r0), sector, camera, ccd)
    names = [p.name for p in paths]
    update_provenance(
        out,
        {
            "fetch": {
                "source": "calibrated full-frame images of sector 19 camera 1 CCD 4 on the workstation",
                "frames": len(paths),
                "accepted": int(ok.sum()),
                "bins": bins,
                "bins_with_data": len(nonempty),
                "frame_list_sha256": hashlib.sha256("\n".join(names).encode()).hexdigest(),
                "frame_sizes_sha256": hashlib.sha256(
                    "\n".join(str(p.stat().st_size) for p in paths).encode()
                ).hexdigest(),
                "wcs_source": "scratch s19-ccd14 binned/wcs.txt, sliced to the cutout",
                "seconds": round(time.time() - started, 1),
                "cube_sha256": sha256_file(out / "cube.npy"),
            }
        },
    )
    print(key, cube.shape, len(paths), int(ok.sum()), bins, len(nonempty))


HORIZONS = "https://ssd.jpl.nasa.gov/api/horizons.api"
LATER = ("59-1-4", "73-1-4", "73-1-3")
ALL_KEYS = (*LATER, "19-1-4")
CANDIDATE = (117.0, 1901.0)
DELTA_AU = 33.0
V_EAST, V_NORTH = 3.498489e-03, 1.345573e-04
DISTANCE_RANGE = (31.5, 34.65)
OFFSET_HALF = 0.5
GM_SUN = 2.9591220828559115e-04
ARCSEC_PER_RAD = 180.0 * 3600.0 / math.pi
PIXEL_ARCSEC = 21.0
VR_MARGIN = 1.0 - 1e-6
NEIGHBOUR_PX = 1.0
LATTICE_SAFETY = 0.7
CHUNK = 20000


def load_wcs(directory):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", FITSFixedWarning)
        return WCS(fits.Header.fromstring((directory / "wcs.txt").read_text()))


class Pixels:
    """Sky to 0-based cutout pixel for a TAN WCS with SIP terms, vectorized (astropy's all_world2pix is the check)."""

    def __init__(self, wcs):
        self.ra0, self.dec0 = np.radians(wcs.wcs.crval)
        self.cd_inv = np.linalg.inv(wcs.pixel_scale_matrix)
        self.crpix = np.array(wcs.wcs.crpix, np.float64)
        sip = wcs.sip
        self.terms = []
        if sip is not None:
            for i in range(sip.a.shape[0]):
                for j in range(sip.a.shape[1]):
                    if sip.a[i, j] != 0.0 or sip.b[i, j] != 0.0:
                        self.terms.append((i, j, float(sip.a[i, j]), float(sip.b[i, j])))

    def __call__(self, ra, dec):
        """RA and Dec in radians (any shape) to the 0-based (x, y)."""
        d_ra = ra - self.ra0
        cos_c = np.sin(self.dec0) * np.sin(dec) + np.cos(self.dec0) * np.cos(dec) * np.cos(d_ra)
        xi = np.degrees(np.cos(dec) * np.sin(d_ra) / cos_c)
        eta = np.degrees((np.cos(self.dec0) * np.sin(dec) - np.sin(self.dec0) * np.cos(dec) * np.cos(d_ra)) / cos_c)
        big_u = self.cd_inv[0, 0] * xi + self.cd_inv[0, 1] * eta
        big_v = self.cd_inv[1, 0] * xi + self.cd_inv[1, 1] * eta
        u, v = big_u, big_v
        for _ in range(8):
            du = np.zeros_like(u)
            dv = np.zeros_like(v)
            for i, j, a, b in self.terms:
                power = u**i * v**j
                du += a * power
                dv += b * power
            u, v = big_u - du, big_v - dv
        return u + self.crpix[0] - 1.0, v + self.crpix[1] - 1.0


def horizons_table(out, name, start, stop):
    """Hourly heliocentric ICRF vectors of TESS over BTJD START..STOP, cached in OUT/NAME.json by sha256."""
    path = out / f"{name}.json"
    query = urllib.parse.urlencode(
        {
            "format": "json",
            "COMMAND": "'-95'",
            "OBJ_DATA": "NO",
            "MAKE_EPHEM": "YES",
            "EPHEM_TYPE": "VECTORS",
            "CENTER": "'500@10'",
            "REF_PLANE": "FRAME",
            "VEC_TABLE": "1",
            "OUT_UNITS": "AU-D",
            "CSV_FORMAT": "YES",
            "TLIST_TYPE": "JD",
            "START_TIME": f"'JD {start + 2457000.0:.4f}'",
            "STOP_TIME": f"'JD {stop + 2457000.0:.4f}'",
            "STEP_SIZE": "'1 h'",
        }
    )
    if not path.exists():
        with urllib.request.urlopen(f"{HORIZONS}?{query}", timeout=300) as response:  # noqa: S310
            path.write_bytes(response.read())
    body = path.read_bytes()
    result = json.loads(body)["result"]
    if "Target body name: TESS (spacecraft) (-95)" not in result or "Center body name: Sun (10)" not in result:
        raise ValueError("Horizons answered for another target or center")
    rows = [r.split(",") for r in result.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()]
    jd = np.array([float(r[0]) for r in rows]) - 2457000.0
    vec = np.array([[float(r[2]), float(r[3]), float(r[4])] for r in rows])
    return jd, vec, {"query": query, "sha256": hashlib.sha256(body).hexdigest(), "rows": len(rows)}


def tess_at(table, times):
    jd, vec = table
    return np.stack([np.interp(times, jd, vec[:, k]) for k in range(3)], axis=1)


def stumpff(z):
    c = np.zeros_like(z)
    s = np.zeros_like(z)
    term_c = np.ones_like(z) / 2.0
    term_s = np.ones_like(z) / 6.0
    for k in range(14):
        c += term_c
        s += term_s
        term_c = -term_c * z / ((2 * k + 3) * (2 * k + 4))
        term_s = -term_s * z / ((2 * k + 4) * (2 * k + 5))
    return c, s


def kepler(r0, v0, dt):
    """Heliocentric two-body positions (members, times, 3) of states R0, V0 (members, 3) after DT days (times,)."""
    sm = math.sqrt(GM_SUN)
    r0n = np.linalg.norm(r0, axis=1)[:, None]
    alpha = 2.0 / r0n - np.sum(v0 * v0, axis=1)[:, None] / GM_SUN
    sigma = np.sum(r0 * v0, axis=1)[:, None] / sm
    target = sm * dt[None, :]
    chi = target / r0n
    for _ in range(14):
        z = alpha * chi * chi
        c, s = stumpff(z)
        f = sigma * chi * chi * c + (1.0 - alpha * r0n) * chi**3 * s + r0n * chi - target
        slope = sigma * chi * (1.0 - z * s) + (1.0 - alpha * r0n) * chi * chi * c + r0n
        chi = chi - f / slope
    z = alpha * chi * chi
    if float(np.max(np.abs(z))) > 4.0:
        raise ValueError("universal anomaly series out of range")
    c, s = stumpff(z)
    f = sigma * chi * chi * c + (1.0 - alpha * r0n) * chi**3 * s + r0n * chi - target
    if float(np.max(np.abs(f))) > 1e-9:
        raise ValueError("Kepler iteration did not converge")
    f_coef = 1.0 - chi * chi * c / r0n
    g_coef = dt[None, :] - chi**3 * s / sm
    return f_coef[..., None] * r0[:, None, :] + g_coef[..., None] * v0[:, None, :]


class Frame:
    """The sector 19 anchor of the family: t0, the unit line of sight n0, its tangent basis, TESS at t0, the span."""

    def __init__(self, binned, wcs19, table19):
        times = np.load(binned / "time.npy")
        self.t0 = 0.5 * float(times[0] + times[-1])
        self.span = float(times[-1] - times[0])
        ra0, dec0 = wcs19.all_pix2world([[CANDIDATE[0] - 1.0, CANDIDATE[1] - 1.0]], 0)[0]
        ra, dec = np.radians(ra0), np.radians(dec0)
        self.n0 = np.array([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])
        east = np.cross([0.0, 0.0, 1.0], self.n0)
        self.east = east / np.linalg.norm(east)
        self.north = np.cross(self.n0, self.east)
        self.tess0 = tess_at(table19, np.array([self.t0]))[0]

    def states(self, params):
        """Heliocentric position and velocity (members, 3) of (distance, offset east, offset north, vr) rows."""
        delta, a, b = params[:, 0], params[:, 1], params[:, 2]
        r0 = self.tess0[None, :] + delta[:, None] * self.n0[None, :]
        step = (PIXEL_ARCSEC / ARCSEC_PER_RAD) * delta / self.span
        vt = (V_EAST + a * step)[:, None] * self.east + (V_NORTH + b * step)[:, None] * self.north
        return r0, vt + params[:, 3:4] * self.n0[None, :]

    def params_from_unit(self, c):
        """Rows of the unit cube [-1, 1]^4 (distance, east, north, radial fraction) to physical parameters."""
        delta = 0.5 * (DISTANCE_RANGE[0] + DISTANCE_RANGE[1]) + 0.5 * (DISTANCE_RANGE[1] - DISTANCE_RANGE[0]) * c[:, 0]
        a, b = OFFSET_HALF * c[:, 1], OFFSET_HALF * c[:, 2]
        base = np.stack([delta, a, b, np.zeros_like(delta)], axis=1)
        r0, vt = self.states(base)
        v_esc2 = 2.0 * GM_SUN / np.linalg.norm(r0, axis=1)
        room = v_esc2 - np.sum(vt * vt, axis=1)
        if np.any(room <= 0):
            raise ValueError("a member's tangential speed exceeds the escape speed")
        base[:, 3] = c[:, 3] * np.sqrt(room) * VR_MARGIN
        return base


class Sky:
    """One cutout's bin times, lines of sight and pixel map."""

    def __init__(self, root, key, table):
        directory = root / key
        self.key = key
        self.times = np.load(directory / "time.npy")
        self.pixels = Pixels(load_wcs(directory))
        self.tess = tess_at(table, self.times)
        origin = json.loads((directory / "origin.json").read_text())
        self.shape = np.load(directory / "cube.npy", mmap_mode="r").shape[1:]
        self.origin = origin

    def track(self, frame, params):
        """Raw 0-based cutout (x, y) of each member (members, bins, 2), on or off the cutout."""
        r0, v0 = frame.states(params)
        path = kepler(r0, v0, self.times - frame.t0) - self.tess[None, :, :]
        ra = np.arctan2(path[..., 1], path[..., 0])
        dec = np.arcsin(path[..., 2] / np.linalg.norm(path, axis=2))
        x, y = self.pixels(ra, dec)
        return np.stack([x, y], axis=-1).astype(np.float32)

    def on_cutout(self, xy):
        ny, nx = self.shape
        return (xy[..., 0] >= 0) & (xy[..., 0] <= nx - 1) & (xy[..., 1] >= 0) & (xy[..., 1] <= ny - 1)


def _track_chunk(item):
    frame, sky, params = item
    return sky.track(frame, params)


def tracks(frame, skies, params):
    """Raw track arrays of PARAMS in each of SKIES, in chunks over the process pool."""
    chunks = [params[i : i + CHUNK] for i in range(0, len(params), CHUNK)]
    out = []
    for sky in skies:
        parts = parallel.ordered_map(_track_chunk, [(frame, sky, c) for c in chunks], min_items=2)
        out.append(np.concatenate(parts) if parts else np.zeros((0, len(sky.times), 2), np.float32))
    return out


def setup(root, binned):
    """Frame (sector 19 anchor) and Sky for every key; Horizons tables are cached under ROOT/_horizons."""
    cache = root / "_horizons"
    cache.mkdir(exist_ok=True)
    tables, records = {}, {}
    for sector in (19, 59, 73):
        keys = [k for k in ALL_KEYS if k.startswith(f"{sector}-")]
        times = np.concatenate([np.load(root / k / "time.npy") for k in keys])
        jd, vec, record = horizons_table(cache, f"tess-s{sector}", float(times.min()) - 1.0, float(times.max()) + 1.0)
        tables[sector], records[sector] = (jd, vec), record
    frame = Frame(binned, load_wcs(root / "19-1-4"), tables[19])
    skies = {k: Sky(root, k, tables[int(k.split("-")[0])]) for k in ALL_KEYS}
    return frame, skies, records


UNIT_CHECK = np.array(
    [[(DELTA_AU - 0.5 * sum(DISTANCE_RANGE)) / (0.5 * (DISTANCE_RANGE[1] - DISTANCE_RANGE[0])), 0, 0, 0]]
)


def generators(frame, skies):
    """Lattice generators in the unit cube: the principal directions of the tracks' response to the four parameters,
    each stepped so that the linearized track moves at most LATTICE_SAFETY pixels at every bin, at every one of 17
    base points (the centre and the cube's half-width corners)."""
    h = 0.01
    signs = np.array(np.meshgrid(*[[-0.5, 0.5]] * 4, indexing="ij")).reshape(4, -1).T
    bases = np.vstack([UNIT_CHECK, signs])
    probes = []
    for base in bases:
        for k in range(4):
            for s in (-1.0, 1.0):
                c = base.copy()
                c[k] += s * h
                probes.append(c)
    params = frame.params_from_unit(np.array(probes))
    both = tracks(frame, [skies[k] for k in ("59-1-4", "73-1-4")], params)
    flat = np.concatenate([t.reshape(len(t), -1, 2) for t in both], axis=1).astype(np.float64)
    flat = flat.reshape(len(bases), 4, 2, *flat.shape[1:])
    jac = (flat[:, :, 1] - flat[:, :, 0]) / (2.0 * h)
    jac = np.moveaxis(jac, 1, -1)
    centre = jac[0].reshape(-1, 4)
    _, sing, vt = np.linalg.svd(centre, full_matrices=False)
    steps = np.empty(4)
    for k in range(4):
        response = np.einsum("pbxk,k->pbx", jac, vt[k])
        steps[k] = LATTICE_SAFETY / float(np.max(np.linalg.norm(response, axis=-1)))
    return vt.T * steps[None, :], sing, steps


def lattice(gen, start, limit=60_000_000):
    """Points of start + gen @ n (integer n) inside the unit cube, in chunks; the count first (None if over LIMIT)."""
    inverse = np.linalg.inv(gen)
    corners = np.array(np.meshgrid(*[[-1.0, 1.0]] * 4, indexing="ij")).reshape(4, -1).T - start
    n_all = corners @ inverse.T
    lo, hi = np.floor(n_all.min(0)).astype(np.int64), np.ceil(n_all.max(0)).astype(np.int64)
    total = int(np.prod(hi - lo + 1))
    return lo, hi, total


def lattice_points(gen, start):
    """Points start + gen @ n (integer n) inside the unit cube [-1, 1]^4, in a fixed order."""
    inverse = np.linalg.inv(gen)
    corners = np.array(np.meshgrid(*[[-1.0, 1.0]] * 4, indexing="ij")).reshape(4, -1).T - start
    n_all = corners @ inverse.T
    lo, hi = np.floor(n_all.min(0)).astype(np.int64), np.ceil(n_all.max(0)).astype(np.int64)
    axes = [np.arange(lo[k], hi[k] + 1) for k in range(4)]
    kept = []
    rest = np.array(np.meshgrid(axes[1], axes[2], axes[3], indexing="ij")).reshape(3, -1).T
    for n0 in axes[0]:
        n = np.column_stack([np.full(len(rest), n0), rest]).astype(np.float64)
        c = start + n @ gen.T
        kept.append(c[np.all(np.abs(c) <= 1.0 + 1e-12, axis=1)])
    return np.vstack(kept), lo, hi


def retained_mask(skies, xy):
    """Members with a bin on (or within 1.5 pixels of) a later-sector cutout, and the joint on-cutout bin mask."""
    masks = []
    for sky, track in zip(skies, xy, strict=True):
        ny, nx = sky.shape
        near = (
            (track[..., 0] >= -1.5)
            & (track[..., 0] <= nx - 0.5)
            & (track[..., 1] >= -1.5)
            & (track[..., 1] <= ny - 0.5)
        )
        masks.append(near)
    joint = np.concatenate(masks, axis=1)
    return joint.any(axis=1), joint


def neighbour_ok(xy, mask, anchors, depth=10):
    """True for each member whose track lies within NEIGHBOUR_PX of another member's at every bin of its own mask."""
    from scipy.spatial import cKDTree

    joint = np.concatenate(xy, axis=1)
    feature = joint[:, anchors, :].reshape(len(joint), -1).astype(np.float64)
    tree = cKDTree(feature)
    ok = np.zeros(len(joint), bool)
    for start in range(0, len(joint), 50000):
        block = slice(start, min(start + 50000, len(joint)))
        _, index = tree.query(feature[block], k=depth + 1, p=np.inf, distance_upper_bound=NEIGHBOUR_PX + 1e-9)
        own = np.arange(block.start, block.stop)
        for column in range(index.shape[1]):
            other = index[:, column]
            real = (other < len(joint)) & (other != own)
            idx = np.where(real, other, 0)
            gap = np.linalg.norm(joint[idx] - joint[block], axis=2)
            ok[block] |= real & ~np.any((gap > NEIGHBOUR_PX) & mask[block], axis=1)
    return ok


def build_family(root, binned, log):
    frame, skies, records = setup(root, binned)
    later = [skies[k] for k in LATER]
    gen, sing, steps = generators(frame, skies)
    log("singular values", sing, "unit steps", steps)
    members, lo, hi = lattice_points(gen, UNIT_CHECK[0])
    log("lattice", len(members), "box", lo, hi)
    bins59, bins73 = len(skies["59-1-4"].times), len(skies["73-1-4"].times)
    anchors = np.unique(
        np.concatenate([np.linspace(0, bins59 - 1, 4).astype(int), bins59 + np.linspace(0, bins73 - 1, 4).astype(int)])
    )
    rounds = []
    for round_number in range(6):
        params = frame.params_from_unit(members)
        xy = tracks(frame, later, params)
        keep, mask = retained_mask(later, xy)
        members = members[keep]
        xy = [t[keep] for t in xy]
        mask = mask[keep]
        ok = neighbour_ok(xy, mask, anchors)
        rounds.append({"round": round_number, "members": int(len(members)), "failing": int((~ok).sum())})
        log(rounds[-1])
        if ok.all() or round_number == 5:
            break
        bad = members[~ok]
        extra = []
        for k in range(4):
            for s in (-1.0, 1.0):
                extra.append(np.clip(bad + s * gen[:, k][None, :], -1.0, 1.0))
        extra = np.unique(np.round(np.vstack(extra), 12), axis=0)
        known = {tuple(np.round(m, 12)) for m in members}
        extra = np.array([e for e in extra if tuple(e) not in known])
        if len(extra) == 0:
            break
        members = np.vstack([members, extra])
    return frame, skies, records, members, ok, rounds, {"singular_values": sing.tolist(), "unit_steps": steps.tolist()}


def save_npz(path, **arrays):
    """An uncompressed npz with fixed member dates, so equal arrays give equal bytes."""
    with zipfile.ZipFile(path, "w", zipfile.ZIP_STORED) as z:
        for name, array in arrays.items():
            info = zipfile.ZipInfo(f"{name}.npy", date_time=(1980, 1, 1, 0, 0, 0))
            info.external_attr = 0o600 << 16
            with z.open(info, "w", force_zip64=True) as f:
                np.lib.format.write_array(f, np.ascontiguousarray(array), allow_pickle=False)


def family_cmd(root, binned, out_name="family.npz"):
    started = time.time()
    messages = []

    def log(*args):
        text = " ".join(str(a) for a in args)
        messages.append(text)
        print(text, flush=True)

    frame, skies, records, members, ok, rounds, geometry = build_family(root, binned, log)
    params = frame.params_from_unit(members)
    stats = {}
    for key in ALL_KEYS:
        sky = skies[key]
        (xy,) = tracks(frame, [sky], params)
        on = sky.on_cutout(xy)
        present = on.any(axis=1)
        pixels = np.where(on[..., None], xy, np.float32(np.nan)).astype(np.float32)
        save_npz(
            root / key / out_name,
            params=params[present],
            pixels=pixels[present],
            member=np.flatnonzero(present).astype(np.int64),
        )
        stats[key] = {"members": int(present.sum()), "bins": len(sky.times)}
    for key in ALL_KEYS:
        update_provenance(
            root / key,
            {
                "horizons": {str(s): r for s, r in records.items()},
                "family": {
                    "t0_btjd": frame.t0,
                    "span_days": frame.span,
                    "master_members": int(len(members)),
                    "members_passing_neighbour_rule": int(ok.sum()),
                    "neighbour_px": NEIGHBOUR_PX,
                    "rounds": rounds,
                    "per_directory": stats,
                    **geometry,
                    "seconds": round(time.time() - started, 1),
                },
            },
        )


def check_cmd(root, binned):
    frame, skies, records = setup(root, binned)
    report = {}
    for key in ALL_KEYS:
        d = root / key
        cube, times = np.load(d / "cube.npy", mmap_mode="r"), np.load(d / "time.npy")
        origin = json.loads((d / "origin.json").read_text())
        z = np.load(d / "family.npz")
        report[key] = {
            "cube": list(cube.shape),
            "bins": len(times),
            "members": int(len(z["params"])),
            "pixels": list(z["pixels"].shape),
            "origin": origin,
            "files": sorted(p.name for p in d.iterdir()),
        }
    z19 = np.load(root / "19-1-4" / "family.npz")
    index = int(np.argmin(np.abs(z19["params"] - np.array([DELTA_AU, 0.0, 0.0, 0.0])).sum(axis=1)))
    sky = skies["19-1-4"]
    b = int(np.argmin(np.abs(sky.times - frame.t0)))
    o = report["19-1-4"]["origin"]
    expected = np.array([CANDIDATE[0] - o["column0"], CANDIDATE[1] - o["row0"]])
    got = z19["pixels"][index, b]
    report["frame_check"] = {
        "member_params": z19["params"][index].tolist(),
        "bin": b,
        "time": float(sky.times[b]),
        "distance_px": float(np.hypot(*(got - expected))),
        "pixel": got.tolist(),
        "expected": expected.tolist(),
    }
    # astropy as the check of the vectorized pixel map, and solve_ivp as the check of the Kepler propagator
    from scipy.integrate import solve_ivp

    probe = frame.params_from_unit(np.array([[0.0, 0.3, -0.2, 0.5], [-0.8, -0.4, 0.4, -0.7], [0.9, 0.1, 0.9, 0.2]]))
    worst = 0.0
    for key in LATER:
        s = skies[key]
        ours = s.track(frame, probe)
        r0, v0 = frame.states(probe)
        for m in range(len(probe)):
            sol = solve_ivp(
                lambda t, y: np.concatenate([y[3:], -GM_SUN * y[:3] / np.linalg.norm(y[:3]) ** 3]),
                (0.0, float(s.times[-1] - frame.t0)),
                np.concatenate([r0[m], v0[m]]),
                method="DOP853",
                t_eval=s.times - frame.t0,
                rtol=1e-11,
                atol=1e-14,
            )
            path = sol.y[:3].T - s.tess
            ra, dec = (
                np.degrees(np.arctan2(path[:, 1], path[:, 0])),
                np.degrees(np.arcsin(path[:, 2] / np.linalg.norm(path, axis=1))),
            )
            ref = np.stack(load_wcs(root / key).all_world2pix(ra, dec, 0), axis=1)
            worst = max(worst, float(np.max(np.linalg.norm(ref - ours[m], axis=1))))
    report["propagator_and_wcs_vs_solve_ivp_astropy_px"] = worst
    print(json.dumps(report, indent=1))
    return report


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    command, base = sys.argv[1], Path(sys.argv[2])
    if command == "fetch" and len(sys.argv) == 4:
        fetch_cmd(base, sys.argv[3])
    elif command == "family" and len(sys.argv) == 4:
        family_cmd(base, Path(sys.argv[3]))
    elif command == "check" and len(sys.argv) == 4:
        check_cmd(base, Path(sys.argv[3]))
    else:
        raise SystemExit(__doc__)
