"""Stand-in cutouts that rehearse a forced read on pixels already held.

  blind_s19_cross_standin.py anchor ROOT BINNED OUT ROW0 [--candidate=NAME] [--grid=A,B,C,D]
  blind_s19_cross_standin.py sector ROOT BINNED OUT ROW0 SECTOR START STOP [--candidate=NAME] [--grid=A,B,C,D]

Each writes OUT in the layout blind_s19_cross_search.py reads: cube.npy, the ROWS by COLUMNS window of the
candidate's sector 19 cutout whose first row is ROW0 and whose columns center on the family; time.npy; origin.json;
and family.npz, a family moved to the window's center. A window away from the candidate's own rows holds no
pixel the candidate was selected on.

anchor lays the candidate's sector 19 tracks of a 7 x 3 x 3 x 2 grid of the family's unit cube. sector lays the
tess-point tracks of a 9 x 5 x 5 x 3 grid over SECTOR between START and STOP (BTJD) on the sector 19 bins counted
from START: the shape of the bundle in that sector, with its spread and its many trials, on sector 19 pixels. It
reads the JPL Horizons table that `blind_s19_cross_data.py extent` caches under ROOT/_horizons.

ROOT and BINNED are those of blind_s19_cross_data.py; --candidate defaults to its default, and --grid replaces
the mode's grid counts.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from blind_s19_cross_data import (
    CANDIDATES,
    DEFAULT_CANDIDATE,
    horizons_table,
    kepler,
    save_npz,
    setup,
    tess_at,
    tracks,
)

ROWS, COLUMNS = 77, 126
ANCHOR_GRID = (7, 3, 3, 2)
SECTOR_GRID = (9, 5, 5, 3)


def unit_grid(counts: tuple[int, ...]) -> np.ndarray:
    axes = [np.linspace(-1.0, 1.0, count) for count in counts]
    return np.array(np.meshgrid(*axes, indexing="ij")).reshape(len(counts), -1).T


def centered(xy: np.ndarray) -> np.ndarray:
    """Tracks (members, bins, 2) moved as one so that their median position is the window's center."""
    out = np.asarray(xy, dtype=np.float32).copy()
    out[..., 0] += (COLUMNS // 2) - np.nanmedian(xy[..., 0])
    out[..., 1] += (ROWS // 2) - np.nanmedian(xy[..., 1])
    return out


def sector_tracks(frame, params: np.ndarray, table, sector: int, days: np.ndarray, at: np.ndarray) -> np.ndarray:
    """One-based detector (column, row) of each member at the times at, by tess-point at the daily times days and
    linear interpolation between them, on the camera and CCD of SECTOR that hold most of the points."""
    from tess_stars2px import tess_stars2px_function_entry

    r0, v0 = frame.states(params)
    path = kepler(r0, v0, days - frame.t0) - tess_at(table, days)[None, :, :]
    ra = np.degrees(np.arctan2(path[..., 1], path[..., 0])) % 360.0
    dec = np.degrees(np.arcsin(path[..., 2] / np.linalg.norm(path, axis=2)))
    found = tess_stars2px_function_entry(np.arange(ra.size), ra.ravel(), dec.ravel(), trySector=sector)
    index, camera, ccd, column, row = (np.asarray(found[k]) for k in (0, 4, 5, 6, 7))
    chips, counts = np.unique(np.stack([camera, ccd], axis=1)[camera > 0], axis=0, return_counts=True)
    held = (camera == chips[np.argmax(counts)][0]) & (ccd == chips[np.argmax(counts)][1])
    daily = np.full((ra.size, 2), np.nan)
    daily[index[held]] = np.stack([column[held], row[held]], axis=1)
    daily = daily.reshape(ra.shape + (2,))
    return np.stack([[np.interp(at, days, member[:, axis]) for member in daily] for axis in (0, 1)], axis=-1)


def main(argv: list[str]) -> None:
    flags = [word for word in argv if word.startswith("--")]
    words = [word for word in argv if not word.startswith("--")]
    names = [flag.split("=", 1)[1] for flag in flags if flag.startswith("--candidate=")]
    grids = [flag.split("=", 1)[1] for flag in flags if flag.startswith("--grid=")]
    if len(names) + len(grids) != len(flags) or len(names) > 1 or len(grids) > 1:
        raise SystemExit(__doc__)
    if len(words) not in (5, 8) or words[0] not in ("anchor", "sector") or (words[0] == "anchor") != (len(words) == 5):
        raise SystemExit(__doc__)
    counts = tuple(int(count) for count in grids[0].split(",")) if grids else None
    if counts is not None and (len(counts) != 4 or min(counts) < 1):
        raise SystemExit(__doc__)
    name = names[0] if names else DEFAULT_CANDIDATE
    candidate = CANDIDATES[name]
    root, binned, out, row0 = Path(words[1]), Path(words[2]), Path(words[3]), int(words[4])
    frame, skies, _ = setup(root, binned, candidate, keys=(candidate.anchor,))
    times = np.load(root / candidate.anchor / "time.npy")
    (own,) = tracks(frame, [skies[candidate.anchor]], frame.params_from_unit(unit_grid(ANCHOR_GRID)))
    column0 = int(round(float(np.nanmedian(own[..., 0])))) - COLUMNS // 2
    if words[0] == "anchor":
        params = frame.params_from_unit(unit_grid(counts or ANCHOR_GRID))
        (xy,) = tracks(frame, [skies[candidate.anchor]], params)
    else:
        sector, start, stop = int(words[5]), float(words[6]), float(words[7])
        days = np.linspace(start, stop, math.ceil(stop - start) + 1)
        at = start + (times - times[0])
        if at[-1] > stop:
            raise SystemExit(f"the sector 19 bins span {at[-1] - start:.2f} d, past STOP")
        jd, vec, _ = horizons_table(root / "_horizons", f"tess-s{sector}-extent", start - 1.0, stop + 1.0)
        params = frame.params_from_unit(unit_grid(counts or SECTOR_GRID))
        xy = sector_tracks(frame, params, (jd, vec), sector, days, at)
    cube = np.load(root / candidate.anchor / "cube.npy")
    if not (0 <= row0 and row0 + ROWS <= cube.shape[1] and 0 <= column0 and column0 + COLUMNS <= cube.shape[2]):
        raise SystemExit(f"the window at row {row0}, column {column0} leaves the {cube.shape[1:]} cutout")
    pixels = centered(xy)
    spread = np.nanmax(pixels, axis=0) - np.nanmin(pixels, axis=0)
    origin = json.loads((root / candidate.anchor / "origin.json").read_text())
    origin["column0"] += column0
    origin["row0"] += row0
    out.mkdir(parents=True, exist_ok=True)
    np.save(out / "cube.npy", cube[:, row0 : row0 + ROWS, column0 : column0 + COLUMNS])
    np.save(out / "time.npy", times)
    (out / "origin.json").write_text(json.dumps(origin))
    save_npz(out / "family.npz", params=params, pixels=pixels, member=np.arange(len(params)))
    report = {
        "mode": words[0],
        "candidate": name,
        "grid": list(counts or (ANCHOR_GRID if words[0] == "anchor" else SECTOR_GRID)),
        "members": len(params),
        "bins": len(times),
        "window": {"row0": row0, "column0": column0, "rows": ROWS, "columns": COLUMNS},
        "largest_spread_in_one_bin_px": [float(spread[:, 0].max()), float(spread[:, 1].max())],
    }
    (out / "standin.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report))


if __name__ == "__main__":
    main(sys.argv[1:])
