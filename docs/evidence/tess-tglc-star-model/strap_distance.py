"""Distance of a forced track from the strap columns of its CCD after each data gap, against PREDICTIONS-strap-distance.md.

A strap column answers scattered light more strongly than its neighbors, and the GLS patch of a bin is 11 columns
wide, so a strap column enters the fit of a track only while the track lies within a few columns of it. The
offset tracks are displaced along the normal to the motion, which is a row to within one part in a hundred in the
seven retained fields, so all of them share the columns of the forward track. The first subcommand reads tile
headers and ephemerides, no flux: it places the track on the detector at the kept bins of each after-gap window of
bin_order.py and gives its distance from the nearest listed strap column. The table of strap columns is Table A.3
of the TESS Instrument Handbook, whose columns count from 1 inside the imaging area; its entry 874 between 973 and
977 is read as 974. No random draw enters.

Subcommands:
  tracks TNO2 CONTROLS JSON  the after-gap windows of the seven fields of bin_order.py: common part, control range,
                             track columns and strap distance; TNO2 holds SECTOR/ in the tno2_forced_recovery.py
                             layout, CONTROLS holds the ED138 sectors (sector 39 in CONTROLS/..)
  position TNO2 CONTROLS FIELD TIME
                             one track position, for a comparison with the position the photometry uses
  score TRACKS [--out JSON | --check JSON]
                             SD-1 from the windows
  raw COLUMNS [--out JSON | --check JSON]
                             SD-2 or SD-3 from a column profile of post_gap_patches.py columns
  --self-test                the table, the placement and the verdict functions on synthetic input
"""

from __future__ import annotations

import json
import os
import sys
import zipfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "gororoba_quantum"))

import bin_order  # noqa: E402

# Table A.3: each strap group holds three pairs of adjacent columns four columns apart.
PAIRS = (0, 1, 4, 5, 8, 9)
M2_GROUPS = (77, 205, 333, 461, 589, 717, 845, 973, 1067, 1195, 1323, 1451, 1579, 1707, 1835, 1963)
M1_GROUPS = (516, 1524)
SENSORS = (673, 674, 675, 676, 1373, 1374, 1375, 1376)
STRAPS = (
    {first + k: "M2" for first in M2_GROUPS for k in PAIRS}
    | {first + k: "M1" for first in M1_GROUPS for k in PAIRS}
    | dict.fromkeys(SENSORS, "M2 sensor")
)
COLLATERAL = 44
TILE = 84
FIELDS = {
    "tno2-19-gls": ("tno2", 19),
    "tno2-59-gls": ("tno2", 59),
    "tno2-73-gls": ("tno2", 73),
    "ed138-39-gls": ("ed138", 39),
    "ed138-66-gls": ("ed138", 66),
    "ed138-12-gls": ("ed138", 12),
    "ed138-104-gls": ("ed138", 104),
}
# The fields whose track columns no record held when the prediction was committed.
BLIND = ("ed138-39-gls", "ed138-66-gls", "ed138-12-gls", "ed138-104-gls")
SECTOR_39_ORIGIN, SECTOR_39_TRIM = (1259, 1491), 3
SIZE = 140
# SD-1: a patch spans five columns to either side of its center, the band two columns beyond a strap pair.
DISTANCE = 7.5
BIAS = 0.5
# SD-2 and SD-3.
LEVEL_COLUMNS = slice(0, 25)
HIGH_LEVEL = 50.0
NEIGHBORHOOD = 4
VISIBLE = (0.02, 0.15)
QUIET = 0.01
PATTERN = (34, 35, 38, 39, 42, 43)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def rounded(value, digits=4):
    return float(f"{float(value):.{digits}g}")


def strap_distance(column):
    """Distance in columns from a science column to the nearest listed strap column, and that column."""
    nearest = min(STRAPS, key=lambda c: (abs(c - column), c))
    return abs(nearest - column), nearest


def science_column(left, u):
    """One-based science column of the zero-based square column u, the square starting at one-based FFI column left."""
    return left + u - COLLATERAL


def placement(corners, size, crop_origin=None):
    """Crop of a tile mosaic as read_field places it: its one-based corner and the shift of the first tile in it."""
    corners = np.asarray(corners)
    low = corners.min(axis=0)
    offsets = corners - low
    width, height = offsets.max(axis=0) + TILE
    require(min(width, height) >= size, "the tiles are smaller than the crop")
    x0, y0 = (width - size) // 2, (height - size) // 2
    if crop_origin is not None:
        x0, y0 = crop_origin[0] - int(low[0]), crop_origin[1] - int(low[1])
        require(0 <= x0 <= width - size and 0 <= y0 <= height - size, "crop origin outside the tiles")
    return (int(low[0] + x0), int(low[1] + y0)), (int(offsets[0][0] - x0), int(offsets[0][1] - y0))


def tile_frame(archives, members, corner_of):
    from astropy.io import fits
    from astropy.wcs import WCS

    corners = []
    for archive, member in zip(archives, members, strict=True):
        with zipfile.ZipFile(archive) as z, fits.open(z.open(member)) as h:
            corners.append(corner_of(h[1].header))
            if len(corners) == 1:
                wcs = WCS(h[2].header)
    return corners, wcs


def frame(kind, n, tno2, controls):
    """Left edge of the square as a one-based FFI column, its WCS, and the ephemeris, from headers alone."""
    from tess.field_reader import tile_member
    from tess.paired import tile_corner

    if kind == "tno2":
        import tno2_forced_recovery as tf

        record = json.loads((tno2 / str(n) / "plan.json").read_text())
        archives = [tno2 / str(n) / f"tile{k}.zip" for k in range(4)]
        corners, wcs = tile_frame(archives, [tile_member(a, n, 1, record["ccd"]) for a in archives], tile_corner)
        corner, shift = placement(corners, tf.SIZE, tuple(record["square"]))
        times, pos = tf.ephemeris(tno2 / str(n) / "ephem.json")
        ccd = record["ccd"]
    else:
        from paired_fields import ephemeris

        folder = controls.parent if n == 39 else controls / str(n)
        here = Path.cwd()
        os.chdir(folder)
        try:
            times, pos = ephemeris(n)
            if n == 39:
                from sector39 import INPUTS

                archives = [Path(k) for k in sorted(INPUTS) if k.endswith(".zip")]
                with zipfile.ZipFile(archives[0]) as z:
                    members = [zipfile.ZipFile(a).namelist()[0] for a in archives]
                corners, wcs = tile_frame(
                    archives, members, lambda h: [int(h["1CRV5P"]), int(h["2CRV5P"])]
                )
                ccd = 2
                shift = tuple(int(c - o - SECTOR_39_TRIM) for c, o in zip(corners[0], SECTOR_39_ORIGIN, strict=True))
                corner = tuple(o + SECTOR_39_TRIM for o in SECTOR_39_ORIGIN)
            else:
                _, _, cam, ccd = json.loads(Path("coords.json").read_text())
                archives = [Path(f"tile{i}.zip") for i in range(4)]
                corners, wcs = tile_frame(archives, [tile_member(a, n, cam, ccd) for a in archives], tile_corner)
                corner, shift = placement(corners, SIZE)
        finally:
            os.chdir(here)
    wcs.wcs.crpix += shift
    return corner, ccd, wcs, times, pos


def along_track(wcs, times, pos, t):
    return wcs.all_world2pix(np.stack([np.interp(t, times, c) for c in pos.T], 1), 0)


def window_rows(name, left, xy, time, share):
    """The after-gap windows of bin_order.py with the track columns of their bins."""
    out = []
    listed = bin_order.windows(share, time)
    for (gap, end), window in zip(bin_order.segments(time)[1:], listed, strict=True):
        bins = slice(gap, min(gap + bin_order.WIDTH, len(time)))
        columns = [science_column(left, u) for u in xy[bins, 0]]
        distances = [strap_distance(c) for c in columns]
        least = min(distances)
        low, high = window["control_range"]
        outside = not low <= window["common_part"] <= high
        out.append(
            {
                "field": name,
                "blind": name in BLIND,
                "first_bin": int(gap),
                "bins": int(bins.stop - bins.start),
                "bins_inside_the_segment": int(min(bins.stop, end) - gap),
                "gap_days": window["gap_days"],
                "common_part": window["common_part"],
                "control_range": window["control_range"],
                "bias": bool(outside and abs(window["common_part"]) >= BIAS),
                "science_columns": [rounded(columns[0], 6), rounded(columns[-1], 6)],
                "square_row": rounded(float(np.median(xy[bins, 1])), 5),
                "strap_distance": [rounded(d) for d, _ in distances],
                "least_distance": rounded(least[0]),
                "nearest_strap": int(least[1]),
                "nearest_layer": STRAPS[least[1]],
            }
        )
    return out


def tracks(tno2, controls, target):
    require(not target.exists(), f"{target} exists")
    fields, windows = {}, []
    for name, (kind, n) in FIELDS.items():
        share, time = bin_order.shares(name)
        corner, ccd, wcs, times, pos = frame(kind, n, tno2, controls)
        xy = along_track(wcs, times, pos, time)
        step = xy[-1] - xy[0]
        fields[name] = {
            "sector": n,
            "ccd": int(ccd),
            "square": [int(v) for v in corner],
            "along": [rounded(v) for v in step / np.linalg.norm(step)],
            "columns_per_bin": rounded(step[0] / (len(time) - 1)),
            "science_columns": [rounded(science_column(corner[0], xy[k, 0]), 6) for k in (0, -1)],
        }
        windows += window_rows(name, corner[0], xy, time, share)
    record = {"distance": DISTANCE, "bias": BIAS, "fields": fields, "windows": windows}
    target.write_text(json.dumps(record, indent=1, sort_keys=True) + "\n")


def position(tno2, controls, name, t):
    kind, n = FIELDS[name]
    corner, _, wcs, times, pos = frame(kind, n, tno2, controls)
    u, v = along_track(wcs, times, pos, np.array([t]))[0]
    return {"field": name, "time": t, "square": [rounded(u, 6), rounded(v, 6)], "science_column": rounded(science_column(corner[0], u), 7)}


def score(record):
    """SD-1: every blind window with a bias lies within DISTANCE of a strap column, every blind one without lies beyond."""
    require(record["distance"] == DISTANCE and record["bias"] == BIAS, "the record was made under other thresholds")
    blind = [w for w in record["windows"] if w["blind"]]
    require(bool(blind), "no blind window")
    near = lambda w: w["least_distance"] <= DISTANCE  # noqa: E731
    biased = [w for w in blind if w["bias"]]
    plain = [w for w in blind if not w["bias"]]
    label = lambda w: f"{w['field']} bin {w['first_bin']}"  # noqa: E731
    need = "no test" if not biased else "holds" if all(near(w) for w in biased) else "fails"
    only = "no test" if not plain else "holds" if not any(near(w) for w in plain) else "fails"
    return {
        "SD-1a": need,
        "SD-1b": only,
        "biased_near": [label(w) for w in biased if near(w)],
        "biased_far": [label(w) for w in biased if not near(w)],
        "plain_near": [label(w) for w in plain if near(w)],
        "plain_far": [label(w) for w in plain if not near(w)],
        "least_distance": {label(w): w["least_distance"] for w in record["windows"]},
        "known_before": {label(w): [w["common_part"], w["least_distance"]] for w in record["windows"] if not w["blind"]},
    }


def detrended(values, clear):
    """The values less the straight line fitted to the clear columns."""
    x = np.arange(len(values), dtype=float)
    slope, intercept = np.polyfit(x[clear], np.asarray(values, dtype=float)[clear], 1)
    return np.asarray(values, dtype=float) - (slope * x + intercept)


def raw_share(profile):
    """Share of the background level by which the listed strap columns, or the pattern columns, stand above a line.

    Per bin from the gap on with a level of HIGH_LEVEL or more: the level is the median of the first 25 profile
    columns, the line is fitted to the columns farther than NEIGHBORHOOD from every strap column, and the share is
    the median over the columns of the residual over the level. Without a listed column in the profile, the columns
    are the six of sector 59's pairs, a pattern that no strap carries there.
    """
    left, first = profile["square"][0], profile["first_column"]
    bins = profile["bins"]
    count = len(next(iter(bins.values()))["raw_columns"])
    science = [science_column(left, first + k) for k in range(count)]
    listed = [k for k, c in enumerate(science) if c in STRAPS]
    clear = np.array([strap_distance(c)[0] > NEIGHBORHOOD for c in science])
    require(clear[LEVEL_COLUMNS].all(), "a strap column lies among the level columns")
    require(int(clear.sum()) >= 20, "under 20 columns are clear of the straps")
    columns = listed or list(PATTERN)
    rows = {}
    for key, entry in bins.items():
        if int(key) < 0 or "raw_columns" not in entry:
            continue
        values = entry["raw_columns"]
        if not np.isfinite(values).all():
            continue
        level = float(np.median(values[LEVEL_COLUMNS]))
        rest = detrended(values, clear)
        rows[key] = {
            "level": rounded(level),
            "side": entry.get("raw_side", "both"),
            "share": rounded(float(np.median(rest[columns])) / level) if level >= HIGH_LEVEL else None,
            "clear_scatter": rounded(float(np.std(rest[clear])) / level) if level >= HIGH_LEVEL else None,
        }
    high = [row["share"] for row in rows.values() if row["share"] is not None]
    median = float(np.median(high)) if high else None
    if listed:
        clause = "SD-2"
        verdict = "no test" if median is None else "holds" if VISIBLE[0] <= median <= VISIBLE[1] else "fails"
    else:
        clause = "SD-3"
        verdict = "no test" if median is None else "holds" if abs(median) < QUIET else "fails"
    return {
        "sector": profile["sector"],
        "listed_columns": [first + k for k in listed],
        "listed_science_columns": [int(science[k]) for k in listed],
        "layers": sorted({STRAPS[science[k]] for k in listed}),
        "scored_columns": [first + k for k in columns],
        "bins": rows,
        "high_bins": len(high),
        "median_share": None if median is None else rounded(median),
        clause: verdict,
    }


def self_test():
    require(len(STRAPS) == 116 and min(STRAPS) == 77 and max(STRAPS) == 1972, "the strap table has another size")
    require(all(c in STRAPS for c in (973, 974, 977, 978, 981, 982)) and 874 not in STRAPS, "the misprint is kept")
    require(STRAPS[1524] == "M1" and STRAPS[525] == "M1" and STRAPS[1375] == "M2 sensor", "a layer is misplaced")
    require(strap_distance(967.85)[1] == 973 and abs(strap_distance(967.85)[0] - 5.15) < 1e-9, "wrong nearest strap")
    require(strap_distance(1498.43)[1] == 1524 and strap_distance(384.5)[1] == 342, "wrong nearest strap")
    require(science_column(943, 68.85) == 967.85, "the square column maps to another science column")
    # Four tiles of 84 pixels whose corners are 62 apart, as a 146 pixel mosaic.
    corners = [(1489, 1363), (1489, 1425), (1551, 1363), (1551, 1425)]
    require(placement(corners, 140) == ((1492, 1366), (-3, -3)), "the centered crop sits elsewhere")
    require(placement(corners, 140, (1489, 1368)) == ((1489, 1368), (0, -5)), "the planned crop sits elsewhere")
    require(placement(corners[::-1], 140)[1] == (59, 59), "the first tile's shift ignores its corner")
    try:
        placement(corners, 140, (1500, 1366))
    except ValueError:
        pass
    else:
        raise ValueError("a crop outside the tiles was accepted")

    def window(field, common, low, high, distance, blind=True):
        outside = not low <= common <= high
        return {"field": field, "first_bin": 5, "blind": blind, "common_part": common, "least_distance": distance,
                "bias": outside and abs(common) >= BIAS}  # fmt: skip

    def record(*windows):
        return {"distance": DISTANCE, "bias": BIAS, "windows": list(windows)}

    fair = score(record(window("a", -1.0, -0.3, 0.3, 4.0), window("b", 0.1, -0.3, 0.3, 30.0)))
    require(fair["SD-1a"] == "holds" and fair["SD-1b"] == "holds", "a near bias and a far quiet window do not hold")
    require(score(record(window("a", -1.0, -0.3, 0.3, 7.6)))["SD-1a"] == "fails", "a bias beyond the distance holds")
    require(score(record(window("a", -1.0, -0.3, 0.3, 7.5)))["SD-1a"] == "holds", "the distance limit is exclusive")
    require(score(record(window("b", 0.1, -0.3, 0.3, 2.0)))["SD-1b"] == "fails", "a quiet window near a strap holds")
    require(score(record(window("b", 0.1, -0.3, 0.3, 2.0)))["SD-1a"] == "no test", "no bias window is not a no test")
    # Outside its controls by less than BIAS: no bias.
    require(score(record(window("c", 0.19, -0.46, 0.15, 2.0)))["SD-1b"] == "fails", "a small excursion counts as a bias")
    require(score(record(window("c", -0.6, -0.9, 0.1, 30.0)))["SD-1b"] == "holds", "a part inside its controls is a bias")
    try:
        score(record(window("a", -1.0, -0.3, 0.3, 4.0, blind=False)))
    except ValueError:
        pass
    else:
        raise ValueError("a record without a blind window was scored")
    try:
        score({"distance": 10.0, "bias": BIAS, "windows": [window("a", -1.0, -0.3, 0.3, 4.0)]})
    except ValueError:
        pass
    else:
        raise ValueError("a record under another distance was scored")

    def profile(left, level, excess, slope=0.0, sector=73, side=None, pattern=()):
        science = [science_column(left, 40 + k) for k in range(61)]
        values = [level + slope * k for k in range(61)]
        for k, c in enumerate(science):
            if c in STRAPS or k in pattern:
                values[k] += excess * level
        entry = {"raw_columns": values} | ({"raw_side": side} if side else {})
        return {"sector": sector, "square": [left, 1366], "first_column": 40,
                "bins": {"-1": {"raw_columns": [9e9] * 61}, "0": entry, "3": entry}}  # fmt: skip

    seen = raw_share(profile(1492, 400.0, 0.08, slope=0.5, side="right"))
    require(seen["listed_columns"] == [76, 77, 80, 81, 84, 85] and seen["layers"] == ["M1"], "the listed columns differ")
    require(seen["SD-2"] == "holds" and abs(seen["median_share"] - 0.08) < 0.004, "an 8 percent strap is not seen")
    require(seen["high_bins"] == 2 and seen["bins"]["0"]["side"] == "right", "a bin before the gap is scored")
    require(raw_share(profile(1492, 400.0, 0.0, slope=0.5))["SD-2"] == "fails", "a strap without excess holds")
    require(raw_share(profile(1492, 400.0, 0.3))["SD-2"] == "fails", "a strap three times the band holds")
    require(raw_share(profile(1492, 30.0, 0.08))["SD-2"] == "no test", "a low level is scored")
    # A slope alone: the line takes it, where the level of the first 25 columns would read it as a share.
    require(abs(raw_share(profile(1492, 400.0, 0.05, slope=2.0))["median_share"] - 0.05) < 0.004, "the slope enters")
    plain = raw_share(profile(361, 400.0, 0.08, slope=0.5, sector=19))
    require(plain["listed_columns"] == [] and plain["SD-3"] == "holds", "a field without straps shows a pattern")
    require(plain["scored_columns"] == [74, 75, 78, 79, 82, 83], "the pattern columns differ")
    require(
        raw_share(profile(361, 400.0, 0.08, sector=19, pattern=PATTERN))["SD-3"] == "fails",
        "a pattern where no strap is listed holds",
    )
    require(raw_share(profile(361, 30.0, 0.08, sector=19, pattern=PATTERN))["SD-3"] == "no test", "a low level is scored")
    try:
        raw_share(profile(77 + 44 - 45, 400.0, 0.08))
    except ValueError:
        pass
    else:
        raise ValueError("a strap among the level columns was accepted")
    print("self-test passed")


def emit(record, args):
    text = json.dumps(record, indent=1, sort_keys=True) + "\n"
    if not args:
        print(text, end="")
    elif args[0] == "--out":
        require(not Path(args[1]).exists(), f"{args[1]} exists")
        Path(args[1]).write_text(text)
    else:
        require(Path(args[1]).read_text() == text, f"{args[1]} differs from its input")
        print(f"{Path(args[1]).name} reproduced")


def main():
    command, *args = sys.argv[1:] or [""]
    tail = args[1:]
    checked = not tail or (len(tail) == 2 and tail[0] in ("--out", "--check"))
    if command == "--self-test" and not args:
        self_test()
    elif command == "tracks" and len(args) == 3:
        tracks(Path(args[0]).resolve(), Path(args[1]).resolve(), Path(args[2]).resolve())
    elif command == "position" and len(args) == 4:
        row = position(Path(args[0]).resolve(), Path(args[1]).resolve(), args[2], float(args[3]))
        print(json.dumps(row, sort_keys=True))
    elif command == "score" and args and checked:
        emit(score(json.loads(Path(args[0]).read_text())), tail)
    elif command == "raw" and args and checked:
        emit(raw_share(json.loads(Path(args[0]).read_text())), tail)
    else:
        raise SystemExit(
            "usage: strap_distance.py tracks TNO2 CONTROLS JSON | position TNO2 CONTROLS FIELD TIME"
            " | score TRACKS [--out JSON | --check JSON] | raw COLUMNS [--out JSON | --check JSON] | --self-test"
        )


if __name__ == "__main__":
    main()
