"""Positive control of the forced reader: 2010 WD81 on the retained binned camera 1 CCD 4 field of sector 19.

Usage, with BINNED the binned field of the CCD, CONES the retained Gaia cone folder of its 140 px tiles, TILES its
tiles.json, DATA the folder that holds the retained TESS vectors and OUT the tables directory beside this file:
  python known_body_control.py run BINNED CONES TILES DATA OUT [SIZE]
  python known_body_control.py second BINNED CONES TILES DATA OUT [SIZE]   the second read's reader on the same square
  python known_body_control.py size BINNED DATA         the smallest square that gives the family TRANSLATES translates

The square is SIZE px on a side (84 without it), centered on the midpoint of the body's motion from the first
planned time to the epoch.

The place, the distance from TESS and the shift come from the two-body propagation of the retained orbital elements,
and the reader is evaluate of rice_laughlin_forced.py. rice_laughlin_forced.py table binds OUT/control/.
"""

from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import rice_laughlin_forced as rl  # noqa: E402

sys.path.insert(0, str(rl.STAR / "search-limits"))

BODY = "(2010 WD81)"
CENSUS_T0 = 1828.6360
SIZE = rl.TILE
# Forward translates the square must give under the family rule: the largest count at any of the eleven candidates.
TRANSLATES = 6


def body_radec(
    times: np.ndarray, table: tuple[np.ndarray, np.ndarray]
) -> tuple[np.ndarray, np.ndarray, dict[str, Any]]:
    """ICRF (ra, dec) in degrees and distance in au of the body from TESS at each time, and its census row."""
    import known_bodies_by_limit as census
    from blind_s19_cross_data import tess_at

    body = next(b for b in census.load_bodies(4) if b["name"] == BODY)
    elements = np.asarray([[body[k] for k in ("e", "q", "tp", "node", "peri", "incl")]], dtype=np.float64)
    r, _ = census.kepler_state(elements, 2457000.0 + times)
    p = r[0] - tess_at(table, times)
    distance = np.linalg.norm(p, axis=1)
    ra = np.degrees(np.arctan2(p[:, 1], p[:, 0])) % 360.0
    dec = np.degrees(np.arcsin(p[:, 2] / distance))
    return np.stack([ra, dec], axis=1), distance, body


def corner(frame: Any, table: tuple[np.ndarray, np.ndarray], size: int) -> tuple[int, int]:
    """One-based detector column and row of the square's first pixel."""
    ends = np.array([rl.FIRST_TIME, rl.EPOCH])
    middle = frame.all_world2pix(body_radec(ends, table)[0], 1).mean(0)
    left, bottom = (int(round(float(v))) - size // 2 for v in middle)
    return left, bottom


def catalog_row(wcs: Any, times: np.ndarray, table: tuple[np.ndarray, np.ndarray]) -> dict[str, str]:
    """The body as a published row: its place and distance from TESS at the epoch and its shift from the first bin."""
    radec, distance, _ = body_radec(np.array([times[0], rl.EPOCH]), table)
    pixels = wcs.all_world2pix(radec, 0)
    shift = np.rint(pixels[1] - pixels[0])
    return {
        "ra_deg": f"{radec[1, 0]:.6f}",
        "dec_deg": f"{radec[1, 1]:.6f}",
        "distance_au": f"{distance[1]:.3f}",
        "shift_x": f"{shift[0]:.0f}",
        "shift_y": f"{shift[1]:.0f}",
        "v_mag": "21.271",
    }


def family_room(
    frame: Any, times: np.ndarray, table: tuple[np.ndarray, np.ndarray], size: int
) -> tuple[bool, int, int]:
    """Whether every member of the reader's family fits the square at the place, the translates that keep every
    member inside under the family rule, and the members per axis: geometry alone, no pixel read."""
    left, bottom = corner(frame, table, size)
    wcs = frame.slice((slice(bottom - 1, bottom - 1 + size), slice(left - 1, left - 1 + size)))
    row = catalog_row(wcs, times, table)
    axes = [rl.Geometry(wcs, t, table, row) for t in (times, rl.reversed_axis(times))]
    pixels = rl.place_pixels(axes[0].place)
    distances = list(rl.bracket_distances(axes[0].distance))
    tracks = np.concatenate([g.shifts(distances)[0] for g in axes])
    shift = np.array([float(row["shift_x"]), float(row["shift_y"])])
    velocity = rl.reference_velocity(axes[0], shift, float(times[0]))[0]
    reference = axes[0].positions(axes[0].distance, velocity[None], times, axes[0].tess)[0]
    low = pixels.min(0) + tracks.reshape(-1, 2).min(0)
    high = pixels.max(0) + tracks.reshape(-1, 2).max(0)
    at_place = bool((low >= rl.EDGE).all() and (high <= size - 1 - rl.EDGE).all())
    offsets = rl.translate_offsets(pixels, tracks, reference[-1] - reference[0], size)
    return at_place, len(offsets), len(tracks) // 2 * len(pixels)


def smallest(binned: Path, data: Path) -> None:
    from astropy.io import fits

    from tess.ffi_field import frame_wcs

    table, _ = rl.vector_table(data)
    frame = frame_wcs(fits.Header.fromstring((binned / "wcs.txt").read_text()))
    times = np.load(binned / "time.npy")
    for size in range(rl.TILE, 201, 2):
        at_place, translates, members = family_room(frame, times, table, size)
        print(size, at_place, translates, members, flush=True)
        if at_place and translates >= TRANSLATES:
            return
    raise SystemExit("no square up to 200 px gives the translates")


def cone_stars(cones: Path, tiles: Path, left: int, bottom: int, size: int) -> tuple[Any, list[int]]:
    """The stars of the retained cones of the 140 px tiles the square needs, each star once: the tile that holds the
    square's center for the 84 px square, and every tile the square overlaps for a larger one."""
    from astropy.table import Table, unique, vstack

    if size == SIZE:
        low, high = (left + size // 2, bottom + size // 2), (left + size // 2, bottom + size // 2)
    else:
        low, high = (left, bottom), (left + size - 1, bottom + size - 1)
    used = [
        int(t["k"])
        for t in json.loads(tiles.read_text())
        if t["left"] <= high[0] and low[0] < t["left"] + 140 and t["bottom"] <= high[1] and low[1] < t["bottom"] + 140
    ]
    catalog = vstack([Table.read(cones / f"t{k:03}-full.csv", format="ascii.csv") for k in used])
    catalog = unique(catalog, keys="designation", keep="first") if len(used) > 1 else catalog
    catalog.rename_column("designation", "DESIGNATION")
    return catalog, used


def run(binned: Path, cones: Path, tiles: Path, data: Path, out: Path, size: int = SIZE, second: bool = False) -> None:
    import torch
    from astropy.io import fits

    from tess.ffi_field import frame_wcs, square

    start = time.perf_counter()
    rl.card_free()
    table, digest = rl.vector_table(data)
    frame = frame_wcs(fits.Header.fromstring((binned / "wcs.txt").read_text()))
    left, bottom = corner(frame, table, size)
    field, wcs = square(binned, left, bottom, size)
    times = np.asarray(field["time"], np.float64)
    row = catalog_row(wcs, times, table)
    radec, _, body = body_radec(np.array([CENSUS_T0]), table)
    census_offset = math.hypot(
        (radec[0, 0] - body["ra"]) * math.cos(math.radians(body["dec"])), radec[0, 1] - body["dec"]
    )
    catalog, used = cone_stars(cones, tiles, left, bottom, size)
    # The row's shift is the body's own motion from the first bin to the epoch, so the matched family takes sign 1.
    result = (
        rl.evaluate_second(field, wcs, catalog, row, 1, table)
        if second
        else rl.evaluate(field, wcs, catalog, row, None, table)
    )
    result.update(
        body=BODY,
        row=row,
        corner=[left, bottom],
        size=size,
        census_offset_px=round(census_offset * 3600.0 / 21.0, 2),
        stars=len(catalog),
        cone_tiles=used,
        vectors_sha256=digest,
        seconds=round(time.perf_counter() - start, 1),
        peak_card_bytes=int(torch.cuda.max_memory_reserved()),
        run_utc=rl.utc(),
    )
    folder = out / "control"
    folder.mkdir(exist_ok=True)
    name = "wd81.json" if size == SIZE else f"wd81-{size}.json"
    (folder / (f"second-{name}" if second else name)).write_text(json.dumps(result, indent=1) + "\n")
    found = result["families"]["matched"] if second else result["primary"]
    print(BODY, f"S {found.get('score')}", f"{result['seconds']} s", flush=True)


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) == 3 and args[0] == "size":
        smallest(Path(args[1]), Path(args[2]))
    elif len(args) in (6, 7) and args[0] in ("run", "second"):
        binned, cones, tiles, data, out = (Path(a) for a in args[1:6])
        run(binned, cones, tiles, data, out, int(args[6]) if len(args) == 7 else SIZE, args[0] == "second")
    else:
        raise SystemExit(__doc__)
