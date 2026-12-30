"""A second TESS sector for the blind search: read one CCD in bands of rows, and check its depth on known bodies.

  second_sector_ccd.py frames OUT                 list the images of the CCD and read their headers
                                                  -> OUT/frames.tsv.gz, OUT/frames.json and OUT/wcs.txt
  second_sector_ccd.py band OUT FIRST LAST        rows FIRST to LAST of every accepted image as three-hour means
                                                  -> OUT/band-FIRST-LAST/, in the layout of tess.ffi_field.bin_frames
  second_sector_ccd.py join OUT BINNED            the bands of OUT, which must cover every row once, as one field
  second_sector_ccd.py tracks OUT                 the bodies and TESS from JPL Horizons at the bin times
  second_sector_ccd.py cones OUT NAME...          the Gaia stars of the three tiles of each body, with retries
  second_sector_ccd.py score OUT NAME...          star model on the band of each body, then its forced score
                                                  -> OUT/depth.json
  second_sector_ccd.py calibrate OUT WORK3 WORK4  the same scorer on the retained residual images of sector 19
                                                  -> OUT/calibration.json
  second_sector_ccd.py report OUT                 write sector-45/depth.tsv from both

The record is PREDICTIONS-second-sector.md. An image is read by HTTP range from the public archive and only its sum is
kept, so the 123 GB of the CCD leave a field of a few GB. A band interrupted midway resumes at the first missing bin.
score and calibrate need a GPU.
"""

from __future__ import annotations

import concurrent.futures
import csv
import functools
import gzip
import json
import sys
import time
import urllib.parse
import urllib.request
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "search-limits"), str(HERE.parents[2] / "gororoba_quantum")]
import tess_ffi_strips as strips  # noqa: E402

import parallel  # noqa: E402
from tess.ffi_field import SATURATION, frame_wcs  # noqa: E402
from tess.field_reader import bin_edges  # noqa: E402
from tess.primitives import SCIENCE_COLUMNS, SCIENCE_ROWS  # noqa: E402

SECTOR, CAMERA, CCD = 45, 1, 3
SPAN = ("2021-11-04", "2021-12-05")
EVIDENCE = HERE / "sector-45"
HORIZONS = "https://ssd.jpl.nasa.gov/api/horizons.api"
# Horizons name and the first row of the 140 row band that holds the whole path of the body.
BODIES = {
    "84922 (2003 VS2)": ("84922;", 1174),
    "19521 Chaos (1998 WH24)": ("19521;", 1542),
    "470443 (2007 XV50)": ("470443;", 1),
}
# CCD of sector 19 camera 1 that holds the body, and its forced V4 score there (known-body-gate/scores-ccd*-V4.npz).
RETAINED = {"84922 (2003 VS2)": (4, 12.66), "19521 Chaos (1998 WH24)": (4, 9.87), "470443 (2007 XV50)": (3, 8.27)}
BAR, NEEDED = 7.2, 2
CONTROL = 4.0  # DS-3: a backward path of this score or more voids the band of its body
VARIANT = "V4"
TILE, SIDE = 140, 3
STEP = 136
# Half the width of the scored window across the motion, and along it.
ACROSS, ALONG = 64, 20
Fetch = Callable[[str, int, int], bytes]


def columns_of(count: int, middle: float, low: int, high: int) -> list[int]:
    """First pixels of COUNT tiles STEP apart, centered on MIDDLE and moved inside LOW to HIGH."""
    width = (count - 1) * STEP + TILE
    first = int(np.clip(round(middle - width / 2), low, high - width + 1))
    return [first + STEP * k for k in range(count)]


def frames_cmd(out: Path, workers: int = 16) -> None:
    out.mkdir(parents=True, exist_ok=True)
    keys = strips.list_keys(SECTOR, CAMERA, CCD)
    with concurrent.futures.ThreadPoolExecutor(workers) as pool:
        heads = list(pool.map(strips.header_of, [f"{strips.BUCKET}/{k}" for k in keys]))
    middle = np.array([0.5 * (float(h["TSTART"]) + float(h["TSTOP"])) for h, _ in heads])
    order = np.argsort(middle, kind="stable")
    shapes = {(int(h["NAXIS1"]), int(h["NAXIS2"])) for h, _ in heads}
    if len(shapes) != 1 or len(np.unique(middle)) != len(middle):
        raise ValueError("the images disagree in size or repeat a time")
    with gzip.open(out / "frames.tsv.gz", "wt", newline="") as handle:
        table = csv.writer(handle, delimiter="\t", lineterminator="\n")
        table.writerow(["key", "offset", "time", "quality"])
        for i in order:
            table.writerow([keys[i], heads[i][1], repr(float(middle[i])), int(heads[i][0]["DQUALITY"])])
    good = [i for i in order if int(heads[i][0]["DQUALITY"]) == 0 and np.isfinite(middle[i])]
    nearest = good[int(np.argmin(np.abs(middle[good] - np.median(middle[good]))))]
    (out / "wcs.txt").write_text(frame_wcs(heads[nearest][0]).to_header_string(relax=True))
    record = {
        "width": shapes.pop()[0],
        "reference": Path(keys[nearest]).name,
        "frames": len(keys),
        "accepted": len(good),
    }
    (out / "frames.json").write_text(json.dumps(record, indent=1) + "\n")
    print(record)


def frames(out: Path) -> tuple[list[str], np.ndarray, np.ndarray, np.ndarray]:
    """Keys and data offsets of the accepted images in time order, their times, and the bin of each from 0."""
    with gzip.open(out / "frames.tsv.gz", "rt", newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    times = np.array([float(r["time"]) for r in rows])
    ok = np.array([int(r["quality"]) == 0 for r in rows]) & np.isfinite(times)
    label = np.unique(bin_edges(times, ok)[ok], return_inverse=True)[1]
    keep = [r for r, good in zip(rows, ok, strict=True) if good]
    return [r["key"] for r in keep], np.array([int(r["offset"]) for r in keep]), times[ok], label


def bin_band(
    keys: list[str], offsets: np.ndarray, width: int, rows: tuple[int, int], fetch: Fetch = strips.read_range
) -> tuple[np.ndarray, np.ndarray]:
    """Mean flux of the science columns over the images, and the pixels that saturate in any, as bin_frames has them."""
    first, last = SCIENCE_COLUMNS
    total = np.zeros((rows[1] - rows[0] + 1, last - first + 1))
    hit = np.zeros(total.shape, bool)
    for key, offset in zip(keys, offsets, strict=True):
        _, band = strips.strip_of(f"{strips.BUCKET}/{key}", int(offset), width, rows, fetch=fetch)
        block = band[:, first - 1 : last]
        total += block
        hit |= block >= SATURATION
    return (total / len(keys)).astype(np.float32), hit


def band_cmd(out: Path, first: int, last: int, workers: int = 8, fetch: Fetch = strips.read_range) -> None:
    if not SCIENCE_ROWS[0] <= first < last <= SCIENCE_ROWS[1]:
        raise SystemExit(f"rows {first} to {last} leave the science pixels")
    head = json.loads((out / "frames.json").read_text())
    keys, offsets, times, label = frames(out)
    folder = out / f"band-{first}-{last}"
    parts = folder / "parts"
    parts.mkdir(parents=True, exist_ok=True)
    count = int(label.max()) + 1
    start = time.monotonic()

    def one(b: int) -> None:
        path = parts / f"b{b:03}.npz"
        if path.exists():
            return
        mine = np.flatnonzero(label == b)
        flux, hit = bin_band([keys[i] for i in mine], offsets[mine], head["width"], (first, last), fetch)
        partial = path.with_suffix(".partial.npz")
        np.savez(partial, flux=flux, hit=hit)
        partial.replace(path)

    with concurrent.futures.ThreadPoolExecutor(workers) as pool:
        for b, _ in enumerate(pool.map(one, range(count))):
            if b % 20 == 0:
                print(f"bin {b} of {count}, {time.monotonic() - start:.0f} s", flush=True)
    shape = (count, last - first + 1, SCIENCE_COLUMNS[1] - SCIENCE_COLUMNS[0] + 1)
    flux = np.lib.format.open_memmap(folder / "flux.npy", "w+", np.float32, shape)
    hit = np.lib.format.open_memmap(folder / "saturated.npy", "w+", np.bool_, shape)
    for b in range(count):
        with np.load(parts / f"b{b:03}.npz") as part:
            flux[b], hit[b] = part["flux"], part["hit"]
    flux.flush()
    hit.flush()
    np.save(folder / "time.npy", np.array([times[label == b].mean() for b in range(count)]))
    write_layout(out, folder, (first, last), count)
    print(f"rows {first} to {last}: {count} bins, {len(keys)} images, {time.monotonic() - start:.0f} s")


def write_layout(out: Path, folder: Path, rows: tuple[int, int], bins: int) -> None:
    head = json.loads((out / "frames.json").read_text())
    (folder / "wcs.txt").write_text((out / "wcs.txt").read_text())
    record = {"frames": head["frames"], "accepted": head["accepted"], "bins": bins, "columns": list(SCIENCE_COLUMNS)}
    record |= {"rows": list(rows), "reference": head["reference"]}
    (folder / "bins.json").write_text(json.dumps(record, indent=1) + "\n")
    (folder / "field.json").write_text(json.dumps({"sector": SECTOR, "camera": CAMERA, "ccd": CCD}) + "\n")


def join_cmd(out: Path, binned: Path) -> None:
    bands = sorted((tuple(int(v) for v in p.name.split("-")[1:]), p) for p in out.glob("band-*") if p.is_dir())
    edges = [SCIENCE_ROWS[0] - 1, *(b[0][1] for b in bands)]
    if [b[0][0] for b in bands] != [e + 1 for e in edges[:-1]] or edges[-1] != SCIENCE_ROWS[1]:
        raise SystemExit(f"the bands do not cover the rows once: {[b[0] for b in bands]}")
    times = np.load(bands[0][1] / "time.npy")
    if not all(np.array_equal(np.load(p / "time.npy"), times) for _, p in bands):
        raise SystemExit("the bands have other bins")
    binned.mkdir(parents=True, exist_ok=True)
    shape = (len(times), SCIENCE_ROWS[1], SCIENCE_COLUMNS[1] - SCIENCE_COLUMNS[0] + 1)
    for name, kind in (("flux.npy", np.float32), ("saturated.npy", np.bool_)):
        whole = np.lib.format.open_memmap(binned / name, "w+", kind, shape)
        for (first, last), folder in bands:
            whole[:, first - 1 : last] = np.load(folder / name, mmap_mode="r")
        whole.flush()
    np.save(binned / "time.npy", times)
    write_layout(out, binned, SCIENCE_ROWS, len(times))
    print(f"{len(bands)} bands, {len(times)} bins")


def horizons(command: str, center: str, times: np.ndarray) -> list[list[str]]:
    """The observer rows of a body at BTJD times (TT), forty a request."""
    rows = []
    for k in range(0, len(times), 40):
        query = {
            "format": "json",
            "COMMAND": f"'{command}'",
            "OBJ_DATA": "NO",
            "MAKE_EPHEM": "YES",
            "EPHEM_TYPE": "OBSERVER",
            "CENTER": f"'{center}'",
            "TLIST": " ".join(f"'{2457000.0 + t:.5f}'" for t in times[k : k + 40]),
            "TIME_TYPE": "TT",
            "QUANTITIES": "'1,9,20'",
            "ANG_FORMAT": "DEG",
            "EXTRA_PREC": "YES",
            "CSV_FORMAT": "YES",
        }
        request = urllib.request.Request(
            f"{HORIZONS}?{urllib.parse.urlencode(query)}", headers={"User-Agent": "sector-link/1"}
        )
        time.sleep(1.0)
        with urllib.request.urlopen(request, timeout=120) as answer:
            text = json.loads(answer.read())["result"]
        if "$$SOE" not in text:
            raise SystemExit(f"{command}: {text[-300:]}")
        rows += [r.split(",") for r in text.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()]
    return [[v.strip() for v in r] for r in rows]


def track_of(command: str, times: np.ndarray) -> dict[str, Any]:
    """Right ascension and declination of a body from TESS at each bin, the last entry at the middle time."""
    rows = horizons(command, "500@-95", np.append(times, 0.5 * (times[0] + times[-1])))
    if len(rows) != len(times) + 1:
        raise SystemExit(f"{command}: {len(rows)} rows for {len(times) + 1} times")
    return {"sky": [[float(r[3]), float(r[4])] for r in rows], "V": float(rows[-1][5]), "au": float(rows[-1][7])}


def tracks_cmd(out: Path) -> None:
    import blind_search_s19 as s19
    import tno2_forced_recovery as tf

    _, _, times, label = frames(out)
    middles = np.array([times[label == b].mean() for b in range(int(label.max()) + 1)])
    tf.SECTORS[SECTOR] = (CCD, *SPAN)
    s19.vectors(out, SECTOR)
    held = {name: track_of(command, middles) for name, (command, _) in BODIES.items()}
    (out / "tracks.json").write_text(json.dumps(held) + "\n")
    print({name: (t["V"], t["au"]) for name, t in held.items()})


def trials_at(
    delta: float, wcs: Any, times: np.ndarray, tess: np.ndarray, t0: float, tess0: np.ndarray, place: np.ndarray
) -> np.ndarray:
    """The rounded paths of every trial speed at one distance, [speed, bin, 2], in the order of the speeds."""
    import blind_search_ccd as ccd

    from tess.blind_search import velocity_grid

    n0 = ccd._unit(*wcs.all_pix2world(place[None].astype(float), 0)[0])
    speeds = velocity_grid(n0, delta, float(times[-1] - times[0]))
    found = ccd.projected_tracks(wcs, times, tess, t0, tess0, n0, delta, speeds, place, batch_wcs=True)
    return np.stack([path for _, path in found])


def lattice_of(
    wcs: Any, times: np.ndarray, tess: np.ndarray, t0: float, tess0: np.ndarray, place: np.ndarray
) -> list[np.ndarray]:
    """The different paths of the search about a place, each once, in the order of distance and speed."""
    from tess.blind_search import distance_grid

    at = functools.partial(trials_at, wcs=wcs, times=times, tess=tess, t0=t0, tess0=tess0, place=place)
    trials: dict[bytes, np.ndarray] = {}
    for paths in parallel.ordered_map(at, list(distance_grid()), min_items=2):
        for path in paths:
            trials.setdefault(path.tobytes(), path)
    return list(trials.values())


def forced(
    cube: np.ndarray,
    times: np.ndarray,
    wcs: Any,
    sky: np.ndarray,
    vectors: tuple[Path, int],
    grid: np.ndarray,
    seed: int,
) -> dict[str, float]:
    """Forced V4 score of a body on residual images: the engine's background, filter, clipped scores and empirical null,
    summed on the rounded path of the body, the largest of the 3 by 3 pixels about its place at the middle time."""
    import blind_search_ccd as ccd
    from in_grid_forced_scores import normalized_map
    from known_body_scores import body_and_null

    from tess.blind_search import centre_kernel, huber_kappa, matched_filter, score_images

    s19 = ccd.s19
    path = wcs.all_world2pix(sky, 0)
    place = np.rint(path[-1]).astype(int)
    shifts = np.rint(path[:-1] - path[-1]).astype(np.int64)
    ny, nx = cube.shape[1:]
    along = 0 if np.ptp(path[:, 0]) > np.ptp(path[:, 1]) else 1
    half = (ALONG, ACROSS) if along == 0 else (ACROSS, ALONG)
    x0, x1 = max(0, place[0] - half[0]), min(nx, place[0] + half[0] + 1)
    y0, y1 = max(0, place[1] - half[1]), min(ny, place[1] + half[1] + 1)
    window = (int(y0), int(y1), int(x0), int(x1))
    t0 = 0.5 * (times[0] + times[-1])
    folder, sector = vectors
    tess = s19.tess_positions(folder, sector, times)
    tess0 = s19.tess_positions(folder, sector, np.array([t0]))[0]
    lattice = lattice_of(wcs, times, tess, t0, tess0, place)
    residual, variance = ccd.stage3_background(cube, times, VARIANT)
    f, w = matched_filter(residual, variance, centre_kernel(grid))
    u = score_images(f, w)
    pad = int(max(np.abs(np.stack(lattice)).max(), np.abs(shifts).max())) + 1
    gpu = ccd.GpuStack(u, f, w, (w > 0).astype(np.float64), int(np.argmax(np.diff(times))) + 1, pad)
    kappa, cover = huber_kappa(), s19.MIN_COVERAGE * len(times)
    mean, scale = ccd.empirical_null(gpu, lattice, window, kappa, cover, seed=seed)
    out: dict[str, float] = {"trials": len(lattice), "bins": len(times)}
    for name, move in (("score", shifts), ("backward", shifts[::-1])):
        summed = gpu.stack(move[:, 0], move[:, 1]).sum(0)[:, y0:y1, x0:x1].cpu().numpy().astype(np.float64)
        scores = normalized_map(summed, mean, scale, kappa, cover)
        value, null = body_and_null(scores, int(place[0] - x0), int(place[1] - y0))
        out |= {name: value, f"{name}_null_median": float(np.median(null)), f"{name}_places": len(null)}
        out[f"{name}_p"] = (1.0 + float((null >= value).sum())) / (1.0 + len(null))
    del gpu
    ccd.release_gpu()
    return out


def tiles_of(out: Path, name: str) -> tuple[list[tuple[str, int]], int]:
    """The tags and first columns of the three tiles of a body, and their first row."""
    from astropy.io import fits

    frame = frame_wcs(fits.Header.fromstring((out / "wcs.txt").read_text()))
    sky = np.array(json.loads((out / "tracks.json").read_text())[name]["sky"])
    bottom = BODIES[name][1]
    lefts = columns_of(SIDE, float(frame.all_world2pix(sky[-1:], 1)[0, 0]), *SCIENCE_COLUMNS)
    return [(f"c{left}-r{bottom}", left) for left in lefts], bottom


def cones_cmd(out: Path, names: list[str], tries: int = 20, pause: float = 60.0) -> None:
    """The star catalog answers 503 at times. Every answer is kept, so a further try asks only for what is missing."""
    import remote_field_photometry as rfp
    from astropy.io import fits

    frame = frame_wcs(fits.Header.fromstring((out / "wcs.txt").read_text()))
    (out / "cones" / "queries").mkdir(parents=True, exist_ok=True)
    for name in names:
        tiles, bottom = tiles_of(out, name)
        for tag, left in tiles:
            if (out / "cones" / f"{tag}-full.csv").exists():
                continue
            ra, dec = frame.all_pix2world([[left + (TILE - 1) / 2, bottom + (TILE - 1) / 2]], 1)[0]
            for k in range(tries):
                try:
                    print(tag, rfp.assemble_cone(out / "cones", tag, float(ra), float(dec))[0], "stars", flush=True)
                    break
                except OSError as error:
                    print(tag, "try", k + 1, error, flush=True)
                    if k == tries - 1:
                        raise
                    time.sleep(pause)


def score_cmd(out: Path, names: list[str]) -> None:
    import blind_search_ccd as ccd
    import remote_field_photometry as rfp
    from astropy.io import fits
    from astropy.table import Table

    from tess.ffi_field import square

    held = json.loads((out / "tracks.json").read_text())
    path = out / "depth.json"
    done = json.loads(path.read_text()) if path.exists() else {}
    frame = frame_wcs(fits.Header.fromstring((out / "wcs.txt").read_text()))
    for name in names:
        tiles, bottom = tiles_of(out, name)
        band = out / f"band-{bottom}-{bottom + TILE - 1}"
        sky = np.array(held[name]["sky"])
        pieces, grids = [], []
        for tag, left in tiles:
            field, crop = square(band, left, bottom, TILE)
            catalog = Table.read(out / "cones" / f"{tag}-full.csv", format="ascii.csv")
            catalog.rename_column("designation", "DESIGNATION")
            residual, grid = ccd.gpu_residual(rfp.built_source(catalog, field, crop, SECTOR))
            ccd.release_gpu()
            pieces.append(residual)
            grids.append(grid)
        times = np.load(band / "time.npy")
        done[name] = {
            "V": held[name]["V"],
            "au": held[name]["au"],
            **forced(
                joined(pieces),
                times,
                crop_of(frame, tiles[0][1], bottom),
                sky,
                (out, SECTOR),
                grids[1],
                ccd.S45_NULL_TRACK_SEED,
            ),
        }
        path.write_text(json.dumps(done, indent=1) + "\n")
        print(name, done[name], flush=True)


def joined(pieces: list[np.ndarray]) -> np.ndarray:
    """Tiles STEP apart along the columns as one cube, each pixel from the tile whose middle is nearest."""
    cut = (TILE - STEP) // 2
    last = len(pieces) - 1
    return np.concatenate(
        [p[:, :, (cut if k else 0) : (TILE - cut if k < last else TILE)] for k, p in enumerate(pieces)], axis=2
    )


def crop_of(frame: Any, left: int, bottom: int) -> Any:
    """The coordinates of a crop whose first pixel is the one-based detector (LEFT, BOTTOM)."""
    return frame.slice((slice(bottom - 1, None), slice(left - 1, None)))


def calibrate_cmd(out: Path, works: dict[int, Path]) -> None:
    import blind_search_ccd as ccd
    from astropy.io import fits

    done = {}
    width = (SIDE - 1) * STEP + TILE
    for name, (number, _) in RETAINED.items():
        binned, stage = works[number] / "binned", works[number] / "stage2"
        record = json.loads((binned / "bins.json").read_text())
        times = np.load(binned / "time.npy")
        frame = frame_wcs(fits.Header.fromstring((binned / "wcs.txt").read_text()))
        sky = np.array(track_of(BODIES[name][0], times)["sky"])
        spot = frame.all_world2pix(sky, 1)
        # the motion of sector 19 runs along columns, so the band turns with it: 140 columns by 412 rows
        c0, r0 = record["columns"][0], record["rows"][0]
        left = int(
            np.clip(round((spot[:, 0].min() + spot[:, 0].max()) / 2) - TILE // 2, c0, record["columns"][1] - TILE + 1)
        )
        bottom = int(np.clip(round(spot[-1, 1]) - width // 2, r0, record["rows"][1] - width + 1))
        mosaic = np.load(stage / "mosaic.npy", mmap_mode="r")
        cube = np.array(mosaic[:, bottom - r0 : bottom - r0 + width, left - c0 : left - c0 + TILE], np.float64)
        tiles = json.loads((stage / "tiles.json").read_text())
        near = min(tiles, key=lambda t: np.hypot(t["left"] + 69.5 - spot[-1, 0], t["bottom"] + 69.5 - spot[-1, 1]))
        grid = np.load(stage / "grids.npy")[near["k"]]
        seed = ccd.CCD3_NULL_TRACK_SEED if number == 3 else ccd.NULL_TRACK_SEED
        done[name] = forced(cube, times, crop_of(frame, left, bottom), sky, (stage, 19), grid, seed)
        print(name, done[name], flush=True)
    out.mkdir(parents=True, exist_ok=True)
    (out / "calibration.json").write_text(json.dumps(done, indent=1) + "\n")


def verdict(scores: list[tuple[float, float]], left: int) -> str:
    """The rule of the record on (score, backward score): two bodies above the bar read the CCD, and too few left to
    reach two stop it. A body whose backward path reaches CONTROL counts as none."""
    above = sum(s > BAR and back < CONTROL for s, back in scores)
    if above >= NEEDED:
        return "read the CCD"
    return "stop" if above + left < NEEDED else "read the next body"


def report_cmd(out: Path) -> None:
    depth, check = (json.loads((out / f"{n}.json").read_text()) for n in ("depth", "calibration"))
    EVIDENCE.mkdir(exist_ok=True)
    rows = []
    for name, d in depth.items():
        number, retained = RETAINED[name]
        row = {"body": name, "V": f"{d['V']:.2f}", "au": f"{d['au']:.1f}", "sector45": f"{d['score']:.2f}"}
        row |= {"p": f"{d['score_p']:.4f}", "backward": f"{d['backward']:.2f}", "places": str(d["score_places"])}
        row |= {"sector19": f"{retained:.2f}", "sector19_window": f"{check[name]['score']:.2f}"}
        rows.append(row | {"ratio": f"{d['score'] / check[name]['score']:.2f}", "sector19_ccd": str(number)})
    with (EVIDENCE / "depth.tsv").open("w", newline="") as handle:
        table = csv.DictWriter(handle, list(rows[0]), delimiter="\t", lineterminator="\n")
        table.writeheader()
        table.writerows(rows)
    print(verdict([(d["score"], d["backward"]) for d in depth.values()], len(BODIES) - len(depth)))


def main() -> None:
    command, *args = sys.argv[1:] or ["-"]
    if command == "frames" and len(args) == 1:
        frames_cmd(Path(args[0]))
    elif command == "band" and len(args) == 3:
        band_cmd(Path(args[0]), int(args[1]), int(args[2]))
    elif command == "join" and len(args) == 2:
        join_cmd(Path(args[0]), Path(args[1]))
    elif command == "tracks" and len(args) == 1:
        tracks_cmd(Path(args[0]))
    elif command == "cones" and len(args) >= 2 and set(args[1:]) <= set(BODIES):
        cones_cmd(Path(args[0]), args[1:])
    elif command == "score" and len(args) >= 2 and set(args[1:]) <= set(BODIES):
        score_cmd(Path(args[0]), args[1:])
    elif command == "calibrate" and len(args) == 3:
        calibrate_cmd(Path(args[0]), {3: Path(args[1]), 4: Path(args[2])})
    elif command == "report" and len(args) == 1:
        report_cmd(Path(args[0]))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
