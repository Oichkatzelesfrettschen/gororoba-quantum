"""The printed shifts of Rice and Laughlin 2020 and their mirrors at candidates 8 to 13, read on squares of the
binned sector 19 camera 3 CCD 2 field centered on each published place.

Usage, with BINNED the binned field of the CCD, CONES the retained Gaia cone folder of its 140 px tiles, TILES its
tiles.json, DATA the folder that holds the retained TESS vectors and OUT the tables directory beside this file:
  python published_shift_direction.py geometry BINNED DATA OUT   the side of the squares -> OUT/direction/geometry.tsv
  python published_shift_direction.py run BINNED CONES TILES DATA OUT N DIRECTION
                                                               one candidate, printed or mirror, on the card
  python published_shift_direction.py table OUT [--check]        OUT/direction/direction.tsv from the score files

The reader is evaluate_second of rice_laughlin_forced.py, unchanged: straight tracks about the signed shift, the
translates across it, the reversed time axis and the injections of its matched family. A run of direction printed
gives the reader the shift as table 2 prints it; a run of direction mirror gives it the negative. Each run also
reads the other direction as the reader's opposite family, without injections. The tiles of the earlier reads are
centered on the midpoint of the mirror motion, so the printed direction leaves them at five of these six places; a
square centered on the place at the epoch holds both.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import known_body_control as control  # noqa: E402
import rice_laughlin_forced as rl  # noqa: E402

NUMBERS = (8, 9, 10, 11, 12, 13)
CAMERA, CCD = 3, 2
SIGNS = {"printed": 1, "mirror": -1}
# Forward translates each direction must keep at every place, the count the positive control's square was sized for.
TRANSLATES = control.TRANSLATES
GEOMETRY_COLUMNS = (
    "number",
    "place_column",
    "place_row",
    "left",
    "bottom",
    "side",
    "direction",
    "members",
    "members_at_place",
    "translates",
)
DIRECTION_COLUMNS = ("number", "direction", "members", "members_kept", *rl.SECOND_COLUMNS, "other_run_score", "seconds")


def frame_of(binned: Path) -> Any:
    from astropy.io import fits

    from tess.ffi_field import frame_wcs

    field = json.loads((binned / "field.json").read_text())
    if (field["sector"], field["camera"], field["ccd"]) != (rl.SECTOR, CAMERA, CCD):
        raise SystemExit(f"{binned} is not the binned field of sector {rl.SECTOR} camera {CAMERA} CCD {CCD}")
    return frame_wcs(fits.Header.fromstring((binned / "wcs.txt").read_text()))


def row_of(out: Path, number: int) -> dict[str, str]:
    row = rl.published(out)[number, "poly"]
    if (int(row["camera"]), int(row["ccd"])) != (CAMERA, CCD):
        raise SystemExit(f"candidate {number} is not on camera {CAMERA} CCD {CCD}")
    return row


def corner(frame: Any, row: dict[str, str], side: int) -> tuple[int, int]:
    """One-based detector column and row of the first pixel of the square centered on the published place."""
    place = frame.all_world2pix([[float(row["ra_deg"]), float(row["dec_deg"])]], 1)[0]
    left, bottom = (int(round(float(v))) - side // 2 for v in place)
    return left, bottom


def room(place: np.ndarray, times: np.ndarray, shift: np.ndarray, side: int) -> dict[str, tuple[int, int, int]]:
    """For each direction on a square of the side: the members of its family, those that fit at the place on both time
    axes, and the translates of its exact track through the pixel nearest the place. Geometry alone."""
    pixels = rl.place_pixels(place)
    center = np.rint(place).astype(int)
    found = {}
    for name, sign in SIGNS.items():
        displacement = sign * shift
        families = [
            rl.straight_tracks(axis, displacement + np.array(rl.RATES, float))
            for axis in (times, rl.reversed_axis(times))
        ]
        at_place = rl.fits_tile(families[0], pixels, (0, 0), side) & rl.fits_tile(families[1], pixels, (0, 0), side)
        exact = np.stack([family[rl.EXACT] for family in families])
        fits = bool(rl.fits_tile(exact, center[None], (0, 0), side).all())
        offsets = rl.translate_offsets(center[None], exact, displacement, side) if fits else []
        found[name] = (at_place.size, int(at_place.sum()), len(offsets))
    return found


def places(binned: Path, out: Path) -> tuple[Any, np.ndarray, list[tuple[int, dict[str, str], np.ndarray]]]:
    frame = frame_of(binned)
    times = np.load(binned / "time.npy")
    found = []
    for number in NUMBERS:
        row = row_of(out, number)
        found.append((number, row, np.array([float(row["shift_x"]), float(row["shift_y"])])))
    return frame, times, found


def side_of(binned: Path, out: Path) -> tuple[int, list[tuple[Any, ...]]]:
    """The smallest even side at which, at every one of the six places, every member of both directions fits at the
    place and each direction keeps TRANSLATES translates; and the rows of geometry.tsv at that side."""
    frame, times, found = places(binned, out)
    for side in range(rl.TILE, 261, 2):
        body: list[tuple[Any, ...]] = []
        good = True
        for number, row, shift in found:
            left, bottom = corner(frame, row, side)
            wcs = frame.slice((slice(bottom - 1, bottom - 1 + side), slice(left - 1, left - 1 + side)))
            place = wcs.all_world2pix([[float(row["ra_deg"]), float(row["dec_deg"])]], 0)[0]
            for name, (members, at_place, translates) in room(place, times, shift, side).items():
                good &= at_place == members and translates >= TRANSLATES
                cells = (f"{left + place[0]:.2f}", f"{bottom + place[1]:.2f}", left, bottom, side)
                body.append((number, *cells, name, members, at_place, translates))
        if good:
            return side, body
    raise SystemExit("no square up to 260 px holds both directions at the six places")


def geometry(binned: Path, out: Path) -> None:
    side, body = side_of(binned, out)
    folder = out / "direction"
    folder.mkdir(exist_ok=True)
    (folder / "geometry.tsv").write_text(rl.tsv(GEOMETRY_COLUMNS, body))
    print("side", side, flush=True)


def run(binned: Path, cones: Path, tiles: Path, data: Path, out: Path, number: int, direction: str) -> None:
    import torch

    from tess.ffi_field import square

    start = time.perf_counter()
    rl.card_free()
    sign = SIGNS[direction]
    row = row_of(out, number)
    planned = [r for r in rl.rows(out / "direction" / "geometry.tsv") if int(r["number"]) == number]
    left, bottom, side = (int(planned[0][k]) for k in ("left", "bottom", "side"))
    if (left, bottom) != corner(frame_of(binned), row, side):
        raise SystemExit("geometry.tsv is not the geometry of this binned field")
    table, digest = rl.vector_table(data)
    field, wcs = square(binned, left, bottom, side)
    catalog, used = control.cone_stars(cones, tiles, left, bottom, side)
    result = rl.evaluate_second(field, wcs, catalog, row, sign, table)
    result.update(
        number=number,
        direction=direction,
        corner=[left, bottom],
        size=side,
        field={"sector": rl.SECTOR, "camera": CAMERA, "ccd": CCD},
        stars=len(catalog),
        cone_tiles=used,
        vectors_sha256=digest,
        seconds=round(time.perf_counter() - start, 1),
        peak_card_bytes=int(torch.cuda.max_memory_reserved()),
        run_utc=rl.utc(),
    )
    folder = out / "direction" / "scores"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{number:02}-{direction}.json").write_text(json.dumps(result, indent=1) + "\n")
    print(number, direction, f"S {result['families']['matched'].get('score')}", f"{result['seconds']} s", flush=True)


def direction_table(out: Path) -> str:
    """One row a candidate and direction: the matched family of the run of that direction under the second read's
    level, reach and verdict rules, and the score the run of the other direction gives the same tracks as its opposite
    family."""
    results = {
        (r["number"], r["direction"]): r
        for r in (json.loads(p.read_text()) for p in sorted((out / "direction" / "scores").glob("*.json")))
    }
    body: list[tuple[Any, ...]] = []
    for (number, direction), result in sorted(results.items()):
        record = result["families"]["matched"]
        other = results.get((number, next(d for d in SIGNS if d != direction)), {"families": {}})
        twin = other["families"].get("opposite", {}).get("score")
        if not record["read"]:
            raise SystemExit(f"candidate {number} {direction}: the family is not read on its square")
        cells, _ = rl.second_cells("matched", record, result["injected"])
        tail = ("-" if twin is None else f"{twin:.3f}", f"{result['seconds']:.0f}")
        body.append((number, direction, record["total"], record["members"], *cells, *tail))
    return rl.tsv(DIRECTION_COLUMNS, body)


def main() -> None:
    args = sys.argv[1:]
    if len(args) == 4 and args[0] == "geometry":
        geometry(Path(args[1]), Path(args[3]))
    elif len(args) == 8 and args[0] == "run" and args[7] in SIGNS and int(args[6]) in NUMBERS:
        run(*(Path(a) for a in args[1:6]), int(args[6]), args[7])
    elif args[:1] == ["table"] and len(args) in (2, 3) and args[2:] in ([], ["--check"]):
        out = Path(args[1])
        rl.write_tables(out / "direction", {"direction.tsv": direction_table(out)}, len(args) == 3)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
