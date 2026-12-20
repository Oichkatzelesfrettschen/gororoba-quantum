"""Forced-path recovery of 2010 WD81 (TESS TNO-2) with the paired ED138 estimator.

Subcommands, each run from the repository's Python environment with OUT on the compute workstation:

  horizons OUT          hourly Horizons tables from TESS for each sector (OUT/SECTOR/ephem.json)
  plan OUT              a 12-pixel probe cutout per sector fixes the 140-pixel square about the path midpoint
                        and the four tile centers (OUT/SECTOR/plan.json)
  fetch OUT [SECTORS]   the four 84-pixel TESScut tiles of each square (OUT/SECTOR/tileI.zip)
  cone OUT [SECTORS]    the Gaia DR3 cone about each square's center (OUT/cones)
  run OUT SECTOR        star model, matched cleaning and paired contrasts, complete then partial support;
                        writes OUT/SECTOR/scores.tsv, offsets.tsv and stack.npz

PREDICTIONS-tno2-forced.md holds the forecast, committed before any pixel fetch.
"""

import datetime as dt
import hashlib
import json
import os
import shutil
import sys
import urllib.parse
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from astropy.coordinates import SkyCoord
from astropy.io import fits
from astropy.table import Table
from astropy.time import Time
from astropy.wcs import WCS

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "gororoba_quantum"))

import remote_field_photometry as rfp  # noqa: E402

from tess.effective_psf import get_psf  # noqa: E402
from tess.field_reader import read_field  # noqa: E402
from tess.paired import on_science_pixels, paired_contrast, tile_corner  # noqa: E402
from tess.path_photometry import track_amplitudes  # noqa: E402
from tess.star_subtract import fit_cube, subtract_star_model  # noqa: E402

TARGET = "2010 WD81"
# Camera 1 CCD and the UTC span that brackets each sector (TESS orbit times; sector 86 holds the object on CCD 4
# from 2024-12-11 to 2024-12-18 only).
SECTORS = {
    19: (4, "2019-11-27", "2019-12-25"),
    59: (4, "2022-11-25", "2022-12-25"),
    73: (3, "2023-12-05", "2024-01-05"),
    86: (4, "2024-11-20", "2024-12-20"),
}
# The UTC window in which the object lies on the CCD, where it differs from the sector.
WINDOWS = {86: ("2024-12-11", "2024-12-19")}
SIZE = 140
PROBE = 12
OFFSETS = np.r_[0.0, np.linspace(-48, -8, 42), np.linspace(8, 48, 42)]
STACK_HALF = 10


def fetch_bytes(url, timeout):
    with urllib.request.urlopen(url, timeout=timeout) as response:  # noqa: S310
        return response.read()


def fetch_zip(url, timeout):
    """A TESScut answer; an error page (a position off every CCD of the sector) raises in place of being saved."""
    body = fetch_bytes(url, timeout)
    if body[:4] != b"PK\x03\x04":
        raise ValueError(f"TESScut returned no archive: {body[:200]!r}")
    return body


def write_atomic(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_suffix(path.suffix + ".partial")
    partial.write_bytes(data)
    os.replace(partial, path)
    return hashlib.sha256(data).hexdigest()


def horizons(out):
    for n, (_, start, stop) in SECTORS.items():
        query = urllib.parse.urlencode(
            {
                "format": "json",
                "COMMAND": f"'DES={TARGET};'",
                "OBJ_DATA": "NO",
                "MAKE_EPHEM": "YES",
                "EPHEM_TYPE": "OBSERVER",
                "CENTER": "'500@-95'",
                "START_TIME": f"'{start}'",
                "STOP_TIME": f"'{stop}'",
                "STEP_SIZE": "'60 min'",
                "QUANTITIES": "'1,2'",
                "ANG_FORMAT": "'DEG'",
                "CSV_FORMAT": "YES",
            }
        )
        body = fetch_bytes(f"{rfp.HORIZONS}?{query}", 300)
        result = json.loads(body)["result"]
        if f"Target body name: ({TARGET})" not in result or "Center body name: TESS (spacecraft) (-95)" not in result:
            raise ValueError("Horizons answered for another target or center")
        print(n, write_atomic(out / str(n) / "ephem.json", body), sep="\t")


def ephemeris(path):
    """Times (TDB less 2457000) and ICRF (ra, dec) in degrees of an hourly Horizons table."""
    result = json.loads(path.read_text())["result"]
    rows = [r.split(",") for r in result.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()]
    times = Time([dt.datetime.strptime(r[0].strip(), "%Y-%b-%d %H:%M") for r in rows], scale="utc")
    return times.tdb.jd - 2457000, np.array([[float(r[3]), float(r[4])] for r in rows])


def cutout(ra, dec, size, n):
    query = urllib.parse.urlencode({"ra": ra, "dec": dec, "x": size, "y": size, "units": "px", "sector": n})
    return fetch_zip(f"{rfp.TESSCUT}?{query}", 900)


def ccd_member(archive, n, ccd):
    """The single CCD member of a TESScut zip and its (corner, WCS)."""
    names = []
    with zipfile.ZipFile(archive) as z:
        for name in z.namelist():
            with fits.open(z.open(name)) as h:
                if [h[0].header.get(k) for k in ("SECTOR", "CAMERA", "CCD")] == [n, 1, ccd]:
                    names.append((name, tile_corner(h[1].header), WCS(h[2].header)))
    if len(names) != 1:
        raise ValueError(f"{archive} holds no single camera 1 CCD {ccd} member")
    return names[0]


def plan(out):
    """Place each square on the path midpoint through a probe cutout's WCS and plan its four tiles."""
    for n, (ccd, _, _) in SECTORS.items():
        times, pos = ephemeris(out / str(n) / "ephem.json")
        if n in WINDOWS:
            first, last = (Time(v, scale="utc").tdb.jd - 2457000 for v in WINDOWS[n])
            pos = pos[(times >= first) & (times <= last)]
        if not len(pos):
            print(n, "probe", "window holds no ephemeris row", sep="\t")
            continue
        probe = out / str(n) / "probe.zip"
        mid = pos[len(pos) // 2]
        if not probe.exists():
            write_atomic(probe, cutout(mid[0], mid[1], PROBE, n))
        try:
            _, corner, wcs = ccd_member(probe, n, ccd)
        except ValueError as error:
            print(n, "probe", error, sep="\t")
            continue
        # Zero-based probe pixel p sits at one-based physical corner + p.
        xy = wcs.all_world2pix(pos, 0) + np.asarray(corner, float)
        on = np.isfinite(xy).all(1)
        center = np.round((xy[on].min(0) + xy[on].max(0)) / 2).astype(int)
        left, bottom = (int(v) for v in center - SIZE // 2)
        corners = rfp.tile_corners(left, bottom, SIZE)
        sky = wcs.all_pix2world(np.asarray(corners, float) + rfp.CENTER_FROM_CORNER - np.asarray(corner) + 1, 0)
        square_center = wcs.all_pix2world([np.asarray([left, bottom], float) + SIZE / 2 - np.asarray(corner)], 0)[0]
        record = {
            "sector": n,
            "ccd": ccd,
            "square": [left, bottom],
            "science": on_science_pixels(left, bottom, SIZE),
            "path_min": xy[on].min(0).tolist(),
            "path_max": xy[on].max(0).tolist(),
            "center": square_center.tolist(),
            "tiles": [
                {"corner": list(c), "ra": float(s[0]), "dec": float(s[1])} for c, s in zip(corners, sky, strict=True)
            ],
        }
        write_atomic(out / str(n) / "plan.json", json.dumps(record, indent=1).encode())
        print(n, left, bottom, record["path_min"], record["path_max"], sep="\t")


def _tile(job):
    out, n, k, tile = job
    path = out / str(n) / f"tile{k}.zip"
    if not path.exists():
        if shutil.disk_usage(path.parent).free < rfp.MIN_FREE_BYTES:
            raise SystemExit(f"free space under {rfp.MIN_FREE_BYTES >> 30} GiB; {path} not fetched")
        write_atomic(path, cutout(tile["ra"], tile["dec"], rfp.TILE, n))
    _, corner, _ = ccd_member(path, n, SECTORS[n][0])
    if max(abs(corner[0] - tile["corner"][0]), abs(corner[1] - tile["corner"][1])) > 1:
        raise ValueError(f"sector {n} tile {k} corner {corner} beyond one pixel of {tile['corner']}")
    with path.open("rb") as stream:
        return n, k, *corner, hashlib.file_digest(stream, "sha256").hexdigest()


def fetch(out, sectors):
    jobs = []
    for n in sectors:
        record = json.loads((out / str(n) / "plan.json").read_text())
        jobs += [(out, n, k, tile) for k, tile in enumerate(record["tiles"])]
    with ThreadPoolExecutor(rfp.FETCH_WORKERS) as pool:
        for line in pool.map(_tile, jobs):
            print(*line, sep="\t", flush=True)


def cone(out, sectors):
    folder = out / "cones"
    (folder / "queries").mkdir(parents=True, exist_ok=True)
    for n in sectors:
        ra, dec = json.loads((out / str(n) / "plan.json").read_text())["center"]
        print(n, *rfp.assemble_cone(folder, f"tno2-s{n:04}", ra, dec), sep="\t", flush=True)


def source(out, n):
    record = json.loads((out / str(n) / "plan.json").read_text())
    left, bottom = record["square"]
    field = read_field(
        [out / str(n) / f"tile{k}.zip" for k in range(4)], n, 1, record["ccd"], size=SIZE, crop_origin=(left, bottom)
    )
    if field is None:
        return None
    data, wcs = field
    name = f"tno2-s{n:04}"
    count = int((out / "cones" / "queries" / f"{name}-count.csv").read_text().splitlines()[1])
    catalog = Table.read(out / "cones" / f"{name}-full.csv", format="ascii.csv")
    catalog.rename_column("designation", "DESIGNATION")
    if not len(catalog) == count == len(set(catalog["DESIGNATION"])):
        raise ValueError("cone disagrees with its count")
    corners = wcs.all_pix2world([[-5, -5], [SIZE + 4, SIZE + 4], [-5, SIZE + 4], [SIZE + 4, -5]], 0)
    reach = SkyCoord(*record["center"], unit="deg").separation(SkyCoord(corners, unit="deg")).deg.max()
    if not reach < rfp.CONE_DEG:
        raise ValueError("cone misses the square's corners")
    return rfp.built_source(catalog, data, wcs, n)


def stack(residual, mask, xy):
    """Mean star-subtracted residual, without the temporal cleaner, in a box about each bin's predicted position,
    with its peak offset (exploratory)."""
    a = residual.astype(float)
    a[mask] = np.nan
    side = 2 * STACK_HALF + 1
    boxes = []
    for frame, (u, v) in zip(a, xy, strict=True):
        i, j = round(u), round(v)
        if STACK_HALF <= i < a.shape[2] - STACK_HALF and STACK_HALF <= j < a.shape[1] - STACK_HALF:
            boxes.append(frame[j - STACK_HALF : j + STACK_HALF + 1, i - STACK_HALF : i + STACK_HALF + 1])
    image = np.nanmean(np.array(boxes), axis=0) if boxes else np.full((side, side), np.nan)
    peak = np.unravel_index(np.nanargmax(image), image.shape) if np.isfinite(image).any() else (STACK_HALF, STACK_HALF)
    return image, len(boxes), (int(peak[1]) - STACK_HALF, int(peak[0]) - STACK_HALF)


def run(out, n):
    src = source(out, n)
    folder = out / str(n)
    if src is None:
        (folder / "scores.tsv").write_text(
            f"sector\tsupport\ttag\tscore\tusable\ttarget_bins\n{n}\t-\texcluded\t-\t-\t-\n"
        )
        print(n, "excluded: square outside the science pixels")
        return
    times, pos = ephemeris(folder / "ephem.json")
    keep = (times >= src.time.min() - 0.2) & (times <= src.time.max() + 0.2)
    times, pos = times[keep], pos[keep]
    matrix, _, over, *_ = get_psf(src, factor=2, psf_size=11, edge_compression=1e-4)
    params = fit_cube(matrix, src, over, power=1.4, reject_flagged=True)
    res, failed = subtract_star_model(src.flux, matrix, params, src.size)
    if failed.any() or not (np.isfinite(params).all() and np.isfinite(res).all()):
        raise ValueError("star model failed")
    xy = src.wcs.all_world2pix(np.stack([np.interp(src.time, times, c) for c in pos.T], 1), 0)
    inside = (xy > 5).all(1) & (xy < SIZE - 6).all(1)
    print(n, "path", xy.min(0), xy.max(0), "bins on square", int(inside.sum()), "of", len(xy), flush=True)
    rows, offset_rows = [], []
    for partial_support in (False, True):
        support = "partial" if partial_support else "complete"
        tracks = track_amplitudes(
            src.time,
            src.wcs,
            src.pixel_mask,
            res,
            params,
            times,
            pos,
            OFFSETS,
            matched=True,
            allow_partial=partial_support,
        )
        for tag, values in tracks:
            if tag == "row_reverse":
                continue
            counts, means, score = paired_contrast(values)
            usable = int(np.isfinite(means).sum())
            rows.append((n, support, tag, score, usable, int(np.isfinite(values[0]).sum())))
            print(*rows[-1], sep="\t", flush=True)
            offset_rows += [(n, support, tag, o, c, m) for o, c, m in zip(OFFSETS[1:], counts, means, strict=True)]
    with (folder / "scores.tsv").open("w") as f:
        f.write("sector\tsupport\ttag\tscore\tusable\ttarget_bins\n")
        f.writelines("\t".join(str(v) for v in r) + "\n" for r in rows)
    with (folder / "offsets.tsv").open("w") as f:
        f.write("sector\tsupport\ttag\toffset\tcount\tmean\n")
        f.writelines("\t".join(str(v) for v in r) + "\n" for r in offset_rows)
    image, used, peak = stack(res, src.pixel_mask, xy)
    np.savez_compressed(folder / "stack.npz", image=image, used=used, peak=np.asarray(peak))
    print(n, "stack bins", used, "peak offset (column, row)", peak, flush=True)


def main():
    command, *args = sys.argv[1:] or [""]
    if command == "horizons" and len(args) == 1:
        horizons(Path(args[0]))
    elif command == "plan" and len(args) == 1:
        plan(Path(args[0]))
    elif command in ("fetch", "cone") and len(args) in (1, 2):
        sectors = [int(v) for v in args[1].split(",")] if len(args) == 2 else list(SECTORS)
        (fetch if command == "fetch" else cone)(Path(args[0]), sectors)
    elif command == "run" and len(args) == 2:
        run(Path(args[0]), int(args[1]))
    else:
        raise SystemExit(
            "usage: tno2_forced_recovery.py horizons OUT | plan OUT | fetch OUT [S] | cone OUT [S] | run OUT SECTOR"
        )


if __name__ == "__main__":
    main()
