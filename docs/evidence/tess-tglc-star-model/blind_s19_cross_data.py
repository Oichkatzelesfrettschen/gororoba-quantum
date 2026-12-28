"""Cross-sector cutouts and dense orbit-family tracks for a sector 19 peak of the blind search.

Usage:
  blind_s19_cross_data.py fetch ROOT KEY      write ROOT/KEY/{cube.npy,time.npy,wcs.txt,origin.json,provenance.json}
  blind_s19_cross_data.py family ROOT BINNED  write ROOT/KEY/family.npz for every KEY, from the cutouts of fetch
  blind_s19_cross_data.py rerun ROOT BINNED   rebuild the family beside family.npz and compare the bytes
  blind_s19_cross_data.py trial ROOT BINNED N build a family of about N members and print its density, writing nothing
  blind_s19_cross_data.py check ROOT BINNED   verify the interface files, the density and the sector 19 frame check
  blind_s19_cross_data.py bound ROOT BINNED   print the distances at which every tangential offset stays bound, and
                                              those at which some offset does
  blind_s19_cross_data.py extent ROOT BINNED SECTOR START STOP  print the family's detector box in SECTOR (BTJD span)

--candidate=NAME selects a row of CANDIDATES for family, rerun, trial, check, bound and extent: ccd4-0,7 (the
default, the stage 3 candidate of camera 1 CCD 4 at raw column 117, row 1901, 33 au) or cam3-ccd2-0,7 (the forward
peak of camera 3 CCD 2 at column 213, row 1966, 77.812 au). BINNED is the binned sector 19 field of the candidate's CCD.

KEY is SECTOR-CAMERA-CCD: 59-1-4, 73-1-4, 73-1-3 and 20-3-4 (TESScut), or 19-1-4 and 19-3-2 (the sector 19
calibrated frames in ROOT/../s19-ccd14/ffi and ROOT/../s19-ccd32/ffi). Each cutout box is the family's extent in
family-samples.tsv of blind_s19_candidate_family.py plus a 32 pixel
margin on every side (none for a sector 19 key), clipped to the science area (columns 45 to 2092, rows 1 to 2048,
one-based). 20-3-4 is one TESScut request of the whole box (ONE_REQUEST), and its cutout is the tile that request
returns, with the tile's own corner as origin.
cube.npy holds the three-hour means of the QUALITY 0 frames (bins counted from the first accepted frame, as
tess.ffi_field.bin_frames does), time.npy the nominal bin centers in BTJD, and origin.json the one-based CCD column and
row of cutout pixel (0, 0). TESScut limits a cutout to 10,000 pixels of area per request (AREA_LIMIT_PX); the tiles
are 84 pixels square, overlap by 6 pixels and are stitched by the corner each tile's header records, and the cutout
WCS is one TAN-SIP fit to the tiles' own WCS.
family.npz holds params (members, 4) = (distance au, offset east, offset north in grid steps, radial velocity au/day)
and pixels (members, bins, 2), the 0-based cutout (x, y) of each member at every bin. The members are
those of blind_s19_candidate_family.py made dense: their heliocentric two-body tracks start at the sector 19 candidate
pixel at t0, the midpoint of the sector 19 bins, and a lattice in the principal directions of the tracks' response to
the four parameters spaces them so that, in each later-sector cutout, another member lies within 1 pixel at every bin.
A candidate with scale_rate set spans distances beyond half a grid step: its tangential velocity at distance d is
(d / d0) v + (1 - d / d0) w, with v the peak's velocity at its distance d0 and w the mean velocity of TESS over the
sector 19 bins, so that every distance keeps the peak's mean sky rate against TESS over sector 19.
"""

import hashlib
import json
import math
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
import warnings
import zipfile
from pathlib import Path
from typing import NamedTuple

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
# The cutout area one TESScut request serves; a larger request is answered with status 400 (TESScut API
# documentation, "The service applies a cutout area limit of 10,000 pixels").
AREA_LIMIT_PX = 10_000
TILE = 84
OVERLAP = 6
BINS_PER_DAY = 8
TARGETS = {
    "59-1-4": (59, 1, 4, (1240, 1694), (1522, 1595), MARGIN),
    "73-1-4": (73, 1, 4, (46, 369), (1450, 1556), MARGIN),
    "73-1-3": (73, 1, 3, (1942, 2092), (1498, 1575), MARGIN),
    "19-1-4": (19, 1, 4, (45, 301), (1793, 2048), 0),
    "20-3-4": (20, 3, 4, (1738, 1799), (1877, 1889), MARGIN),
    "19-3-2": (19, 3, 2, (86, 341), (1793, 2048), 0),
}
# A key fetched as one TESScut request of its whole box, with no tiles and no request for a gap.
ONE_REQUEST = frozenset({"20-3-4"})
# Sector 19 key: the scratch directory beside ROOT that holds its calibrated frames and binned field, and their host.
S19_FRAMES = {"19-1-4": ("s19-ccd14", "the workstation"), "19-3-2": ("s19-ccd32", "the build host")}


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
    root, key, ra, dec, col, row, *size = item
    nx, ny = size or (TILE, TILE)
    sector, camera, ccd, _, _ = target_box(key)
    tiles = root / "_tiles" / key
    tiles.mkdir(parents=True, exist_ok=True)
    stem = tiles / f"c{col}r{row}"
    done = stem.with_suffix(".json")
    if done.exists():
        return json.loads(done.read_text())
    query = {"ra": f"{ra:.9f}", "dec": f"{dec:.9f}", "y": ny, "x": nx, "units": "px", "sector": sector}
    url = f"{TESSCUT}?{urllib.parse.urlencode(query)}"
    started = time.time()
    archive = stem.with_suffix(".zip")
    sha, archive_bytes = download(url, archive)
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
        "archive_bytes": archive_bytes,
        "member": names[0],
        "t_first": result["t_first"],
        "frames": result["frames"],
        "accepted": result["accepted"],
        "corner": result["corner"],
        "wcs": result["wcs"],
        "seconds": round(time.time() - started, 1),
    }
    if size:
        meta["size"] = [int(result["mean"].shape[2]), int(result["mean"].shape[1])]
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
                wide, high = meta.get("size", (TILE, TILE))
                m = min(x, y, wide - 1 - x, high - 1 - y)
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


def stitch(root, key, items, metas, origin, size):
    """The cutout cube and coverage mask assembled from the tiles' bin means, placed by their recorded corners."""
    (c0, r0), (ncols, nrows) = origin, size
    cubes, covered, bins = None, np.zeros((nrows, ncols), bool), None
    for item, meta in zip(items, metas, strict=True):
        mean = np.load(root / "_tiles" / key / f"c{item[4]}r{item[5]}.npz")["mean"]
        if cubes is None:
            bins = mean.shape[0]
            cubes = np.full((bins, nrows, ncols), np.nan, np.float32)
        elif mean.shape[0] != bins:
            raise ValueError("tiles disagree on the bin count")
        cx, cy = meta["corner"][0] - c0, meta["corner"][1] - r0
        x0, x1 = max(cx, 0), min(cx + mean.shape[2], ncols)
        y0, y1 = max(cy, 0), min(cy + mean.shape[1], nrows)
        if x1 > x0 and y1 > y0:
            cubes[:, y0:y1, x0:x1] = mean[:, y0 - cy : y1 - cy, x0 - cx : x1 - cx]
            covered[y0:y1, x0:x1] = True
    return cubes, covered


def fetch_cmd(root, key):
    sector, camera, ccd, (c0, c1), (r0, r1) = target_box(key)
    out = root / key
    out.mkdir(parents=True, exist_ok=True)
    if sector == 19:
        return fetch_s19(root, key)
    if key in ONE_REQUEST:
        return fetch_one(root, key)
    items = []
    for col in tile_starts(c0, c1):
        for row in tile_starts(r0, r1):
            ra, dec = pixel_center_sky(sector, camera, ccd, col + TILE // 2, row + TILE // 2)
            items.append((root, key, ra, dec, col, row))
    started = time.time()
    metas = list(parallel.ordered_map(fetch_tile, items, min_items=1))
    ncols, nrows = c1 - c0 + 1, r1 - r0 + 1
    first = metas[0]
    for _ in range(3):
        if any(m["t_first"] != first["t_first"] for m in metas):
            raise ValueError("tiles disagree on the first accepted frame")
        cubes, covered = stitch(root, key, items, metas, (c0, r0), (ncols, nrows))
        if covered.all():
            break
        # A tile's corner lands within a pixel of the requested one; request tiles over the bounding box of the gap.
        gap_y, gap_x = np.nonzero(~covered)
        more = [
            (root, key, *pixel_center_sky(sector, camera, ccd, col + TILE // 2, row + TILE // 2), col, row)
            for col in tile_starts(max(int(gap_x.min()) + c0 - 3, 1), int(gap_x.max()) + c0 + 3)
            for row in tile_starts(max(int(gap_y.min()) + r0 - 3, 1), int(gap_y.max()) + r0 + 3)
        ]
        items = items + more
        metas = metas + list(parallel.ordered_map(fetch_tile, more, min_items=1))
    if not covered.all():
        raise ValueError(f"{int((~covered).sum())} cutout pixels are outside every tile")
    bins = cubes.shape[0]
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


def fetch_one(root, key):
    """The cutout of KEY from one TESScut request of its whole box. The tile the service returns is the cutout: its
    recorded corner is the origin, so a corner a pixel off the requested one moves the box and asks for no more."""
    sector, camera, ccd, (c0, c1), (r0, r1) = target_box(key)
    out = root / key
    ncols, nrows = c1 - c0 + 1, r1 - r0 + 1
    if ncols * nrows > AREA_LIMIT_PX:
        raise SystemExit(f"{key}: {ncols} by {nrows} px exceeds the {AREA_LIMIT_PX} px a TESScut request serves")
    ra, dec = pixel_center_sky(sector, camera, ccd, c0 + ncols // 2, r0 + nrows // 2)
    started = time.time()
    meta = fetch_tile((root, key, ra, dec, c0, r0, ncols, nrows))
    cube = np.load(root / "_tiles" / key / f"c{c0}r{r0}.npz")["mean"]
    bins, high, wide = cube.shape
    if (wide, high) != (ncols, nrows):
        raise SystemExit(f"{key}: the service returned {wide} by {high} px for a request of {ncols} by {nrows}")
    corner = (int(meta["corner"][0]), int(meta["corner"][1]))
    fitted, residual = fit_cutout_wcs([meta], corner[0], corner[1], wide, high)
    times = meta["t_first"] + (np.arange(bins) + 0.5) / BINS_PER_DAY
    write_cutout(out, cube, times, fitted, corner, sector, camera, ccd)
    provenance = {
        "fetch": {
            "service": TESSCUT,
            "requests": 1,
            "requested_box": {"column0": c0, "row0": r0, "columns": ncols, "rows": nrows},
            "tiles": [{k: v for k, v in meta.items() if k != "wcs"}],
            "wcs_fit_max_residual_px": residual,
            "frames": meta["frames"],
            "accepted": meta["accepted"],
            "bins": int(bins),
            "bins_with_data": int(np.isfinite(cube).any(axis=(1, 2)).sum()),
            "download_bytes": int(meta["archive_bytes"]),
            "seconds": round(time.time() - started, 1),
            "cube_sha256": sha256_file(out / "cube.npy"),
        }
    }
    update_provenance(out, provenance)
    print(key, cube.shape, corner, residual, provenance["fetch"]["download_bytes"], provenance["fetch"]["seconds"])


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
    scratch, host = S19_FRAMES[key]
    ffi = root.parent / scratch / "ffi"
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
    reference = (root.parent / scratch / "binned" / "wcs.txt").read_text()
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
                "source": f"calibrated full-frame images of sector 19 camera {camera} CCD {ccd} on {host}",
                "frames": len(paths),
                "accepted": int(ok.sum()),
                "bins": bins,
                "bins_with_data": len(nonempty),
                "frame_list_sha256": hashlib.sha256("\n".join(names).encode()).hexdigest(),
                "frame_sizes_sha256": hashlib.sha256(
                    "\n".join(str(p.stat().st_size) for p in paths).encode()
                ).hexdigest(),
                "wcs_source": f"scratch {scratch} binned/wcs.txt, sliced to the cutout",
                "seconds": round(time.time() - started, 1),
                "cube_sha256": sha256_file(out / "cube.npy"),
            }
        },
    )
    print(key, cube.shape, len(paths), int(ok.sum()), bins, len(nonempty))


HORIZONS = "https://ssd.jpl.nasa.gov/api/horizons.api"
OFFSET_HALF = 0.5
GM_SUN = 2.9591220828559115e-04
ARCSEC_PER_RAD = 180.0 * 3600.0 / math.pi
PIXEL_ARCSEC = 21.0
VR_MARGIN = 1.0 - 1e-6
NEIGHBOUR_PX = 1.0
LATTICE_SAFETY = 0.7
CHUNK = 20000
MEMBER_TARGET = 1_500_000
COMPANION_PX = 0.9


class Candidate(NamedTuple):
    """A sector 19 peak of the blind search and the cutouts that follow its orbit family."""

    anchor: str  # the sector 19 cutout
    later: tuple[str, ...]  # the cutouts of later sectors
    lattice: tuple[str, ...]  # the later cutouts whose track response spaces the lattice
    pixel: tuple[float, float]  # raw one-based column and row at t0
    delta_au: float
    v_east: float  # tangential heliocentric ICRF velocity at delta_au, au/day
    v_north: float
    distance_range: tuple[float, float]
    scale_rate: bool  # every distance keeps the peak's mean sky rate against TESS over sector 19

    @property
    def keys(self):
        return (*self.later, self.anchor)

    @property
    def unit_check(self):
        """The row of the unit cube at the peak's own distance, zero offsets and zero radial velocity."""
        lo, hi = self.distance_range
        return np.array([[(self.delta_au - 0.5 * (lo + hi)) / (0.5 * (hi - lo)), 0, 0, 0]])


DEFAULT_CANDIDATE = "ccd4-0,7"
CANDIDATES = {
    "ccd4-0,7": Candidate(
        "19-1-4",
        ("59-1-4", "73-1-4", "73-1-3"),
        ("59-1-4", "73-1-4"),
        (117.0, 1901.0),
        33.0,
        3.498489e-03,
        1.345573e-04,
        (31.5, 34.65),
        False,
    ),
    "cam3-ccd2-0,7": Candidate(
        "19-3-2",
        ("20-3-4",),
        ("20-3-4",),
        (213.0, 1966.0),
        77.812,
        -3.172789e-04,
        6.345577e-04,
        (67.3, 89.7),
        True,
    ),
}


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
    for k in range(8):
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
    for _ in range(5):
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

    def __init__(self, binned, wcs19, origin19, table19, candidate):
        self.candidate = candidate
        self.times_path = str(binned / "time.npy")
        times = np.load(binned / "time.npy")
        self.t0 = 0.5 * float(times[0] + times[-1])
        self.span = float(times[-1] - times[0])
        column, row = candidate.pixel
        ra0, dec0 = wcs19.all_pix2world([[column - origin19[0], row - origin19[1]]], 0)[0]
        ra, dec = np.radians(ra0), np.radians(dec0)
        self.n0 = np.array([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])
        east = np.cross([0.0, 0.0, 1.0], self.n0)
        self.east = east / np.linalg.norm(east)
        self.north = np.cross(self.n0, self.east)
        self.tess0 = tess_at(table19, np.array([self.t0]))[0]
        # The mean velocity of TESS over the sector 19 bins: the least-squares slope of its position against time.
        mean_velocity = np.polyfit(times - self.t0, tess_at(table19, times), 1)[0]
        self.tess_east, self.tess_north = float(mean_velocity @ self.east), float(mean_velocity @ self.north)

    def states(self, params):
        """Heliocentric position and velocity (members, 3) of (distance, offset east, offset north, vr) rows."""
        c = self.candidate
        delta, a, b = params[:, 0], params[:, 1], params[:, 2]
        r0 = self.tess0[None, :] + delta[:, None] * self.n0[None, :]
        step = (PIXEL_ARCSEC / ARCSEC_PER_RAD) * delta / self.span
        if c.scale_rate:
            ratio = delta / c.delta_au
            v_east = self.tess_east + (c.v_east - self.tess_east) * ratio
            v_north = self.tess_north + (c.v_north - self.tess_north) * ratio
            vt = (v_east + a * step)[:, None] * self.east + (v_north + b * step)[:, None] * self.north
        else:
            vt = (c.v_east + a * step)[:, None] * self.east + (c.v_north + b * step)[:, None] * self.north
        return r0, vt + params[:, 3:4] * self.n0[None, :]

    def bound_distances(self, lo, hi, count=2001, every=True):
        """The distances of an even grid on [lo, hi] at which the tangential speed stays under the escape speed at
        every corner of the offset square, so that each tangential offset of the family holds bound members there.
        The squared speed is convex in the offsets, so the corners decide the square. With every false: the
        distances at which some offset of a 21 by 21 grid on the square is bound."""
        delta = np.linspace(lo, hi, count)
        offsets = np.array((-OFFSET_HALF, OFFSET_HALF)) if every else np.linspace(-OFFSET_HALF, OFFSET_HALF, 21)
        a, b = (grid.ravel() for grid in np.meshgrid(offsets, offsets, indexing="ij"))
        rows = np.stack([np.tile(delta, len(a)), np.repeat(a, count), np.repeat(b, count)], axis=1)
        r0, vt = self.states(np.concatenate([rows, np.zeros((len(rows), 1))], axis=1))
        bound = (np.sum(vt * vt, axis=1) < 2.0 * GM_SUN / np.linalg.norm(r0, axis=1)).reshape(len(a), count)
        return delta[bound.all(axis=0) if every else bound.any(axis=0)]

    def params_from_unit(self, c):
        """Rows of the unit cube [-1, 1]^4 (distance, east, north, radial fraction) to physical parameters."""
        lo, hi = self.candidate.distance_range
        delta = 0.5 * (lo + hi) + 0.5 * (hi - lo) * c[:, 0]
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


def setup(root, binned, candidate, keys=None):
    """Frame (sector 19 anchor) and Sky for every key of CANDIDATE, or for KEYS of them; Horizons tables are cached
    under ROOT/_horizons."""
    keys = candidate.keys if keys is None else keys
    cache = root / "_horizons"
    cache.mkdir(exist_ok=True)
    tables, records = {}, {}
    for sector in sorted({int(k.split("-")[0]) for k in keys}):
        held = [k for k in keys if k.startswith(f"{sector}-")]
        times = np.concatenate([np.load(root / k / "time.npy") for k in held])
        jd, vec, record = horizons_table(cache, f"tess-s{sector}", float(times.min()) - 1.0, float(times.max()) + 1.0)
        tables[sector], records[sector] = (jd, vec), record
    anchor = candidate.anchor
    origin19 = json.loads((root / anchor / "origin.json").read_text())
    frame = Frame(binned, load_wcs(root / anchor), (origin19["column0"], origin19["row0"]), tables[19], candidate)
    skies = {k: Sky(root, k, tables[int(k.split("-")[0])]) for k in keys}
    return frame, skies, records


def generators(frame, skies):
    """Lattice generators in the unit cube: the principal directions of the tracks' response to the four parameters,
    each stepped so that the linearized track moves at most LATTICE_SAFETY pixels at every bin, at every one of 17
    base points (the center and the cube's half-width corners)."""
    h = 0.01
    signs = np.array(np.meshgrid(*[[-0.5, 0.5]] * 4, indexing="ij")).reshape(4, -1).T
    bases = np.vstack([frame.candidate.unit_check, signs])
    probes = []
    for base in bases:
        for k in range(4):
            for s in (-1.0, 1.0):
                c = base.copy()
                c[k] += s * h
                probes.append(c)
    params = frame.params_from_unit(np.array(probes))
    both = tracks(frame, [skies[k] for k in frame.candidate.lattice], params)
    flat = np.concatenate([t.reshape(len(t), -1, 2) for t in both], axis=1).astype(np.float64)
    flat = flat.reshape(len(bases), 4, 2, *flat.shape[1:])
    jac = (flat[:, :, 1] - flat[:, :, 0]) / (2.0 * h)
    jac = np.moveaxis(jac, 1, -1)
    center = jac[0].reshape(-1, 4)
    _, sing, vt = np.linalg.svd(center, full_matrices=False)
    steps = np.empty(4)
    for k in range(4):
        response = np.einsum("pbxk,k->pbx", jac, vt[k])
        steps[k] = LATTICE_SAFETY / float(np.max(np.linalg.norm(response, axis=-1)))
    return vt.T * steps[None, :], sing, steps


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


def retained_masks(skies, xy):
    """Per later-sector cutout, the bins on or within 1.5 pixels of the cutout, and members with any such bin."""
    masks = []
    for sky, track in zip(skies, xy, strict=True):
        ny, nx = sky.shape
        masks.append(
            (track[..., 0] >= -1.5)
            & (track[..., 0] <= nx - 0.5)
            & (track[..., 1] >= -1.5)
            & (track[..., 1] <= ny - 0.5)
        )
    return masks, np.any([m.any(axis=1) for m in masks], axis=0)


def worst_gap(xy, masks, own, other):
    """Largest per-bin pixel distance, over the bins in MASKS of member OWN, to member OTHER (arrays of indices)."""
    worst = np.zeros(len(own))
    for track, mask in zip(xy, masks, strict=True):
        gap = np.linalg.norm(track[other] - track[own], axis=2)
        worst = np.maximum(worst, np.max(np.where(mask[own], gap, 0.0), axis=1))
    return worst


def anchor_features(xy, anchors):
    return np.concatenate([t[:, a, :].reshape(len(t), -1) for t, a in zip(xy, anchors, strict=True)], axis=1).astype(
        np.float64
    )


def _partner_gap(item):
    """Partner test of members START to STOP, reading the tracks, masks and partners from the memory-mapped files."""
    paths, partner_path, start, stop = item
    tracks = [np.load(t, mmap_mode="r") for t, _ in paths]
    masks = [np.load(m, mmap_mode="r") for _, m in paths]
    own = np.arange(start, stop)
    mate = np.asarray(np.load(partner_path, mmap_mode="r")[start:stop])
    return (mate != own) & (worst_gap(tracks, masks, own, mate) <= NEIGHBOUR_PX)


def partner_ok(xy, masks, partner, workdir=None, chunk=100000):
    """True for each member whose PARTNER lies within NEIGHBOUR_PX at every bin of the member's mask, never itself.

    The chunks run over the process pool; each worker memory-maps the tracks, masks and partners from .npy files in a
    temporary directory under WORKDIR, so no chunk carries a copy of the track arrays.
    """
    count = len(xy[0])
    with tempfile.TemporaryDirectory(prefix="partner-", dir=workdir) as folder:
        paths = []
        for k, (track, mask) in enumerate(zip(xy, masks, strict=True)):
            track_path, mask_path = Path(folder) / f"xy{k}.npy", Path(folder) / f"mask{k}.npy"
            np.save(track_path, track)
            np.save(mask_path, mask)
            paths.append((str(track_path), str(mask_path)))
        partner_path = Path(folder) / "partner.npy"
        np.save(partner_path, np.asarray(partner))
        items = [(paths, str(partner_path), s, min(s + chunk, count)) for s in range(0, count, chunk)]
        parts = parallel.ordered_map(_partner_gap, items, min_items=1)
    return np.concatenate(parts) if parts else np.zeros(0, bool)


def neighbour_ok(xy, masks, anchors, depth=10, partner=None, workdir=None):
    """True for each member whose track lies within NEIGHBOUR_PX of another member's at every bin of its own mask.

    PARTNER[i] names the member built to sit beside member i, never i itself; it is tested first, on the bins of i's
    own mask. The
    anchor search then runs for the members that test leaves open. The search compares every anchor bin, masked or not,
    and a member that leaves the cutout can drift past NEIGHBOUR_PX at an unmasked anchor bin while it stays within
    it on every masked bin, so the search alone misses its partner.
    """
    from scipy.spatial import cKDTree

    count = len(xy[0])
    ok = partner_ok(xy, masks, partner, workdir) if partner is not None else np.zeros(count, bool)
    rest = np.flatnonzero(~ok)
    if len(rest) == 0:
        return ok
    feature = anchor_features(xy, anchors)
    tree = cKDTree(feature)
    for start in range(0, len(rest), 50000):
        own = rest[start : start + 50000]
        _, index = tree.query(feature[own], k=depth + 1, p=np.inf, distance_upper_bound=NEIGHBOUR_PX + 1e-9)
        for column in range(index.shape[1]):
            other = index[:, column]
            real = (other < count) & (other != own)
            pick = np.flatnonzero(real)
            if len(pick):
                ok[own[pick]] |= worst_gap(xy, masks, own[pick], other[pick]) <= NEIGHBOUR_PX
    return ok


def covering_quantiles(frame, later, xy, anchors):
    """Distance, in the worst bin, from deterministic test orbits (a Halton sequence in the unit cube) to the nearest
    member: the covering radius that the stored family achieves, in pixels."""
    from scipy.spatial import cKDTree

    primes = (2, 3, 5, 7)
    count = 3000
    halton = np.empty((count, 4))
    for d, p in enumerate(primes):
        for i in range(count):
            f, r, n = 1.0, 0.0, i + 1
            while n:
                f /= p
                r += f * (n % p)
                n //= p
            halton[i, d] = 2.0 * r - 1.0
    test = tracks(frame, later, frame.params_from_unit(halton))
    tree = cKDTree(anchor_features(xy, anchors))
    _, near = tree.query(anchor_features(test, anchors), k=40)
    best = np.full(count, np.inf)
    for column in range(near.shape[1]):
        worst = np.zeros(count)
        for sky, t, member_track in zip(later, test, xy, strict=True):
            gap = np.linalg.norm(member_track[near[:, column]] - t, axis=2)
            worst = np.maximum(worst, np.max(np.where(sky.on_cutout(t), gap, 0.0), axis=1))
        best = np.minimum(best, worst)
    return {
        "test_orbits": count,
        "fraction_within_1px": float(np.mean(best <= 1.0)),
        "fraction_within_2px": float(np.mean(best <= 2.0)),
        "fraction_within_4px": float(np.mean(best <= 4.0)),
        "median_px": float(np.median(best)),
        "p90_px": float(np.quantile(best, 0.9)),
        "max_px": float(np.max(best)),
    }


def build_family(root, binned, log, candidate):
    frame, skies, records = setup(root, binned, candidate)
    start = candidate.unit_check[0]
    later = [skies[k] for k in candidate.later]
    gen, sing, steps = generators(frame, skies)
    log("singular values", sing, "unit steps", steps)
    # The fine direction (the weakest response) keeps the 1 pixel step; the others coarsen by one factor, chosen so
    # that the cube holds about MEMBER_TARGET points: the full 1 pixel lattice would hold full_count.
    full_count = 2.0**4 / abs(float(np.linalg.det(gen)))
    coarsen = max(1.0, (full_count / (0.65 * MEMBER_TARGET)) ** (1.0 / 3.0))
    gen = gen * np.array([coarsen, coarsen, coarsen, 1.0])[None, :]
    members, lo, hi = lattice_points(gen, start)
    log("full lattice estimate", full_count, "coarsen", coarsen, "lattice", len(members), "box", lo, hi)
    counts = [len(skies[k].times) for k in candidate.later]
    anchors = [np.unique(np.linspace(0, c - 1, 4).astype(int)) for c in counts]
    started = time.time()
    xy = tracks(frame, later, frame.params_from_unit(members))
    masks, keep = retained_masks(later, xy)
    members, xy, masks = members[keep], [t[keep] for t in xy], [m[keep] for m in masks]
    log("lattice tracks", len(members), round(time.time() - started, 1), "s")
    # Every lattice member gets a companion displaced along the fine direction by the largest step that keeps its
    # track within COMPANION_PX of the member's at every bin, measured on the tracks and not assumed linear.
    fine = gen[:, 3]
    sign = np.where(np.all(np.abs(members + 0.5 * fine[None, :]) <= 1.0, axis=1), 1.0, -1.0)
    scale = np.full(len(members), 0.5)
    companion = np.empty_like(members)
    comp_xy = [np.empty_like(t) for t in xy]
    pending = np.arange(len(members))
    for attempt in range(5):
        trial = np.clip(members[pending] + (sign * scale)[pending, None] * fine[None, :], -1.0, 1.0)
        companion[pending] = trial
        trial_xy = tracks(frame, later, frame.params_from_unit(trial))
        gap = np.zeros(len(pending))
        for k, t in enumerate(trial_xy):
            comp_xy[k][pending] = t
            diff = np.linalg.norm(t - xy[k][pending], axis=2)
            gap = np.maximum(gap, np.max(np.where(masks[k][pending], diff, 0.0), axis=1))
        short = (gap > COMPANION_PX) | (gap < 0.05)
        log(
            "companion pass",
            attempt,
            "pending",
            len(pending),
            "outside",
            int(short.sum()),
            round(time.time() - started, 1),
        )
        if not short.any():
            break
        shrink = np.where(gap > 0, 0.7 * COMPANION_PX / np.maximum(gap, 1e-12), 4.0)
        scale[pending[short]] *= np.clip(shrink[short], 0.1, 4.0)
        pending = pending[short]
    members = np.vstack([members, companion])
    xy = [np.concatenate([a, b]) for a, b in zip(xy, comp_xy, strict=True)]
    masks = [np.concatenate([m, m]) for m in masks]
    half = len(members) // 2
    partner = np.concatenate([np.arange(half, 2 * half), np.arange(half)])
    ok = neighbour_ok(xy, masks, anchors, partner=partner, workdir=root)
    rounds = [{"members": int(len(members)), "failing": int((~ok).sum())}]
    log(rounds[-1])
    covering = covering_quantiles(frame, later, xy, anchors)
    log("covering", covering)
    geometry = {
        "singular_values": sing.tolist(),
        "unit_steps": steps.tolist(),
        "coarsen": coarsen,
        "full_one_pixel_lattice_members": full_count,
        "generators": gen.tolist(),
        "start": start.tolist(),
        "covering": covering,
    }
    return frame, skies, records, members, xy, ok, rounds, geometry


def save_npz(path, **arrays):
    """An uncompressed npz with fixed member dates, so equal arrays give equal bytes."""
    with zipfile.ZipFile(path, "w", zipfile.ZIP_STORED) as z:
        for name, array in arrays.items():
            info = zipfile.ZipInfo(f"{name}.npy", date_time=(1980, 1, 1, 0, 0, 0))
            info.external_attr = 0o600 << 16
            with z.open(info, "w", force_zip64=True) as f:
                np.lib.format.write_array(f, np.ascontiguousarray(array), allow_pickle=False)


def family_cmd(root, binned, candidate, out_name="family.npz"):
    started = time.time()

    def log(*args):
        print(*args, flush=True)

    frame, skies, records, members, xy, ok, rounds, geometry = build_family(root, binned, log, candidate)
    params = frame.params_from_unit(members)
    tracks_by_key = dict(zip(candidate.later, xy, strict=True))
    (tracks_by_key[candidate.anchor],) = tracks(frame, [skies[candidate.anchor]], params)
    stats, digests = {}, {}
    for key in candidate.keys:
        sky = skies[key]
        track = tracks_by_key[key]
        on = sky.on_cutout(track)
        present = on.any(axis=1)
        pixels = np.where(on[..., None], track, np.float32(np.nan)).astype(np.float32)
        path = root / key / out_name
        save_npz(path, params=params[present], pixels=pixels[present], member=np.flatnonzero(present).astype(np.int64))
        digests[key] = sha256_file(path)
        stats[key] = {"members": int(present.sum()), "bins": len(sky.times), "bytes": path.stat().st_size}
        del pixels
    if out_name == "family.npz":
        for key in candidate.keys:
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
                        "sha256": digests,
                        **geometry,
                        "seconds": round(time.time() - started, 1),
                    },
                },
            )
    return digests


def rerun_cmd(root, binned, candidate):
    """Rebuild the family into family-rerun.npz and compare each file with family.npz byte for byte."""
    digests = family_cmd(root, binned, candidate, "family-rerun.npz")
    same = {}
    for key in candidate.keys:
        rerun = root / key / "family-rerun.npz"
        same[key] = sha256_file(root / key / "family.npz") == digests[key]
        trash(rerun)
    update_provenance(root / candidate.anchor, {"family_rerun_identical": same})
    print("rerun identical", same)


def bound_cmd(root, binned, candidate):
    """Print the distances, from 0.5 to 2 times the peak's, at which the family holds bound members; it reads the
    sector 19 cutout alone."""
    frame, _, _ = setup(root, binned, candidate, keys=(candidate.anchor,))
    lo, hi = 0.5 * candidate.delta_au, 2.0 * candidate.delta_au
    bound = frame.bound_distances(lo, hi)
    some = frame.bound_distances(lo, hi, every=False)
    step = (hi - lo) / 2000
    report = {
        "scanned_au": [lo, hi],
        "step_au": step,
        "bound_au": [float(bound.min()), float(bound.max())] if len(bound) else None,
        "some_offset_bound_au": [float(some.min()), float(some.max())] if len(some) else None,
        "contiguous": bool(len(bound) and np.all(np.diff(bound) < 1.5 * step)),
        "tess_mean_velocity_east_north_au_day": [frame.tess_east, frame.tess_north],
        "distance_range": list(candidate.distance_range),
    }
    print(json.dumps(report, indent=1))
    return report


def extent_cmd(root, binned, candidate, sector, start, stop):
    """Print the one-based detector box that the family covers in SECTOR on each CCD between START and STOP (BTJD),
    by tess-point at daily times, over the 625 rows of a five-point grid on each axis of the unit cube (its corners
    included). It reads the sector 19 cutout alone, and so sizes a row of TARGETS before any request."""
    from tess_stars2px import tess_stars2px_function_entry

    frame, _, _ = setup(root, binned, candidate, keys=(candidate.anchor,))
    times = np.linspace(start, stop, math.ceil(stop - start) + 1)
    jd, vec, _ = horizons_table(root / "_horizons", f"tess-s{sector}-extent", start - 1.0, stop + 1.0)
    grid = np.array(np.meshgrid(*[np.linspace(-1.0, 1.0, 5)] * 4, indexing="ij")).reshape(4, -1).T
    r0, v0 = frame.states(frame.params_from_unit(grid))
    path = kepler(r0, v0, times - frame.t0) - tess_at((jd, vec), times)[None, :, :]
    ra = np.degrees(np.arctan2(path[..., 1], path[..., 0])) % 360.0
    dec = np.degrees(np.arcsin(path[..., 2] / np.linalg.norm(path, axis=2)))
    found = tess_stars2px_function_entry(np.arange(ra.size), ra.ravel(), dec.ravel(), trySector=sector)
    camera, ccd, column, row = (np.asarray(found[k]) for k in (4, 5, 6, 7))
    report = {"sector": sector, "btjd": [float(times[0]), float(times[-1])], "points": int(ra.size), "boxes": {}}
    for cam, chip in sorted({(int(a), int(b)) for a, b in zip(camera, ccd, strict=True) if a > 0}):
        held = (camera == cam) & (ccd == chip)
        report["boxes"][f"{sector}-{cam}-{chip}"] = {
            "points": int(held.sum()),
            "columns": [float(column[held].min()), float(column[held].max())],
            "rows": [float(row[held].min()), float(row[held].max())],
        }
    print(json.dumps(report, indent=1))
    return report


def check_cmd(root, binned, candidate):
    frame, skies, records = setup(root, binned, candidate)
    anchor = candidate.anchor
    report = {}
    for key in candidate.keys:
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
    z19 = np.load(root / anchor / "family.npz")
    index = int(np.argmin(np.abs(z19["params"] - np.array([candidate.delta_au, 0.0, 0.0, 0.0])).sum(axis=1)))
    sky = skies[anchor]
    b = int(np.argmin(np.abs(sky.times - frame.t0)))
    o = report[anchor]["origin"]
    expected = np.array([candidate.pixel[0] - o["column0"], candidate.pixel[1] - o["row0"]])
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
    for key in candidate.later:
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
    options = [a for a in sys.argv[1:] if a.startswith("--")]
    flags = dict(a.split("=", 1) for a in options if "=" in a)
    argv = [a for a in sys.argv[1:] if not a.startswith("--")]
    known = len(flags) == len(options) and not set(flags) - {"--candidate"}
    if len(argv) < 2 or not known or flags.get("--candidate", DEFAULT_CANDIDATE) not in CANDIDATES:
        raise SystemExit(__doc__)
    chosen = CANDIDATES[flags.get("--candidate", DEFAULT_CANDIDATE)]
    command, base = argv[0], Path(argv[1])
    if command == "fetch" and len(argv) == 3 and not flags:
        fetch_cmd(base, argv[2])
    elif command == "family" and len(argv) == 3:
        family_cmd(base, Path(argv[2]), chosen)
    elif command == "trial" and len(argv) == 4:
        MEMBER_TARGET = int(argv[3])
        started = time.time()
        built = build_family(base, Path(argv[2]), print, chosen)
        print("members", len(built[3]), "passing", int(built[5].sum()), "seconds", round(time.time() - started, 1))
    elif command == "rerun" and len(argv) == 3:
        rerun_cmd(base, Path(argv[2]), chosen)
    elif command == "check" and len(argv) == 3:
        check_cmd(base, Path(argv[2]), chosen)
    elif command == "bound" and len(argv) == 3:
        bound_cmd(base, Path(argv[2]), chosen)
    elif command == "extent" and len(argv) == 6:
        extent_cmd(base, Path(argv[2]), chosen, int(argv[3]), float(argv[4]), float(argv[5]))
    else:
        raise SystemExit(__doc__)
