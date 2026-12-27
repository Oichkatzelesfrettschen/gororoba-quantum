"""Positive control of the forced reader: 2010 WD81 on the retained binned camera 1 CCD 4 field of sector 19.

Usage, with BINNED the binned field of the CCD, CONES the retained Gaia cone folder of its 140 px tiles, TILES its
tiles.json, DATA the folder that holds the retained TESS vectors and OUT the tables directory beside this file:
  python known_body_control.py run BINNED CONES TILES DATA OUT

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


def run(binned: Path, cones: Path, tiles: Path, data: Path, out: Path) -> None:
    import torch
    from astropy.io import fits
    from astropy.table import Table

    from tess.ffi_field import frame_wcs, square

    start = time.perf_counter()
    rl.card_free()
    table, digest = rl.vector_table(data)
    frame = frame_wcs(fits.Header.fromstring((binned / "wcs.txt").read_text()))
    ends = np.array([rl.FIRST_TIME, rl.EPOCH])
    middle = frame.all_world2pix(body_radec(ends, table)[0], 1).mean(0)
    left, bottom = (int(round(float(v))) - SIZE // 2 for v in middle)
    field, wcs = square(binned, left, bottom, SIZE)
    times = np.asarray(field["time"], np.float64)
    moments = np.array([times[0], rl.EPOCH, CENSUS_T0])
    radec, distance, body = body_radec(moments, table)
    pixels = wcs.all_world2pix(radec, 0)
    shift = np.rint(pixels[1] - pixels[0])
    row = {
        "ra_deg": f"{radec[1, 0]:.6f}",
        "dec_deg": f"{radec[1, 1]:.6f}",
        "distance_au": f"{distance[1]:.3f}",
        "shift_x": f"{shift[0]:.0f}",
        "shift_y": f"{shift[1]:.0f}",
        "v_mag": "21.271",
    }
    census_offset = math.hypot(
        (radec[2, 0] - body["ra"]) * math.cos(math.radians(body["dec"])), radec[2, 1] - body["dec"]
    )
    center = (left + SIZE // 2, bottom + SIZE // 2)
    tile = next(
        t
        for t in json.loads(tiles.read_text())
        if t["left"] <= center[0] < t["left"] + 140 and t["bottom"] <= center[1] < t["bottom"] + 140
    )
    catalog = Table.read(cones / f"t{tile['k']:03}-full.csv", format="ascii.csv")
    catalog.rename_column("designation", "DESIGNATION")
    result = rl.evaluate(field, wcs, catalog, row, None, table)
    result.update(
        body=BODY,
        row=row,
        corner=[left, bottom],
        census_offset_px=round(census_offset * 3600.0 / 21.0, 2),
        stars=len(catalog),
        vectors_sha256=digest,
        seconds=round(time.perf_counter() - start, 1),
        peak_card_bytes=int(torch.cuda.max_memory_reserved()),
        run_utc=rl.utc(),
    )
    folder = out / "control"
    folder.mkdir(exist_ok=True)
    (folder / "wd81.json").write_text(json.dumps(result, indent=1) + "\n")
    print(BODY, f"S {result['primary']['score']:.3f}", f"{result['seconds']} s", flush=True)


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) != 6 or args[0] != "run":
        raise SystemExit(__doc__)
    run(*(Path(a) for a in args[1:]))
