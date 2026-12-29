"""Depth and cutout size of a one-season ZTF stack at each admitted TESS place, from image metadata alone.

Usage: ztf_second_stage_depth.py size
       ztf_second_stage_depth.py control BINNED WORK
       ztf_second_stage_depth.py stacked CCD BINNED WORK
       ztf_second_stage_depth.py reach [--check]
       ztf_second_stage_depth.py STAGE CCD BINNED WORK [--places=N]

CCD is ccd3 or ccd4, BINNED the binned field of that CCD (wcs.txt and time.npy) and WORK a scratch directory that
holds tess-vectors.json. Stages:

box      for each forward place of ztf-second-stage/places-CCD-forward.tsv, the sky box of its reference path over the
         100 days and the displacement of its orbit family from that path at 41 dates; writes
         ztf-second-stage/box-CCD.tsv
control  how close the best track of each cell of the 2007 XV50 field comes to the body at the time of an image; writes
         ztf-second-stage/control-cells.tsv; BINNED is the field of CCD 3
stacked  the bytes of cutouts at the two stacked places, from their tracked frame tables, both senses; printed. BINNED
         is the field of CCD and WORK as below
size     the cutout sizes those displacements need, from tracked tables alone; printed for both CCDs
query    one frame-table query a place, over its box, to the public archive at IRSA; writes WORK/CCD-NNN.csv
depth    the images that hold the path, the predicted limit and the reach; writes ztf-second-stage/depth-CCD.tsv and
         the images themselves, held-CCD.tsv.gz
reach    the counts, their margins and the bytes from those two tables; writes ztf-second-stage/reach.txt, or with
         --check compares it

The record is PREDICTIONS-ztf-second-stage-depth.md. No image is requested.
"""

from __future__ import annotations

import csv
import gzip
import hashlib
import io
import math
import sys
import time
import urllib.parse
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "gororoba_quantum"))
import blind_s19_ccd3_ztf_stack as stack  # noqa: E402
import ztf_second_stage_checks as checks  # noqa: E402

import parallel  # noqa: E402

TABLES = HERE / "ztf-second-stage"
MARGIN_DEG = 0.02
EPOCHS = np.linspace(stack.T0 - stack.WINDOW, stack.T0 + stack.WINDOW, 41)
BAR = 10.4
# The rule of the prediction, then those of its first revision and of its first text; all three counts are printed.
BARS = ((checks.NIGHT_CAP, BAR), (checks.NIGHT_CAP, 10.2), (None, 9.96))
REACH_R = 21.8
PIXEL = 1.012
PAUSE_S = 1.0
FAR_AU = 60.0
NEAR_AU = 41.4  # 60 / 1.45: above it a family that ends at 60 au would cut the distances the TESS peak allows
TILT = math.cos(math.radians(3.4)) + math.sin(math.radians(3.4))  # quadrants lie up to 3.32 degrees off north
CARDS_BYTES = 28800  # headers and padding of one cutout, from the probe
HELD = ("obsjd", "filtercode", "maglimit", "filefracday", "ccdid", "qid")
QUADRANT_MB = 7.7  # median of the retained quadrants
NEAR_LIST_AU = 60.0
OVERLAP_PX = 2 * stack.CELL * (stack.CELLS + 0.5) / 21.0  # TESS pixels under which the grids of two places share sky


def geometry(row: dict[str, str], work: Path, binned: Path) -> Any:
    """The stack's geometry for one place, its reference orbit at the place's own trial distance."""
    distance = float(row["delta_au"])
    a, b = row["core"].split(",")
    velocity = (float(row["v_east_au_day"]), float(row["v_north_au_day"]))
    stack.FIELDS["place"] = ((float(row["column"]), float(row["row"])), distance, velocity, (int(a), int(b)))
    near, far, step = (45.0, 130.0, 0.4) if distance > FAR_AU else (0.65 * distance, 1.45 * distance, 0.1)
    if distance <= NEAR_AU:
        near, far = 20.0, FAR_AU
    stack.DISTANCES["place"] = (near, far, step, distance)
    return stack.Geometry("place", work, binned)


def box(ra: np.ndarray, dec: np.ndarray) -> tuple[float, float, float, float]:
    """Center and widths, in degrees, of the box that holds the path with a margin; the field is far from RA 0."""
    middle_ra, middle_dec = 0.5 * (ra.min() + ra.max()), 0.5 * (dec.min() + dec.max())
    width = (ra.max() - ra.min()) * math.cos(math.radians(middle_dec)) + 2 * MARGIN_DEG
    return float(middle_ra), float(middle_dec), float(width), float(dec.max() - dec.min() + 2 * MARGIN_DEG)


def cutout_side(displacement: float, span: float = stack.WINDOW) -> int:
    """Pixels a side of what frame_maps reads for the 9 by 9 grid: its map in arcsec, and its 40 px on either side.

    displacement is the family's, in arcsec, and span the days over which the rate offsets move a sample."""
    half = int(stack.HALF + stack.RATE * span + displacement + 12)
    return math.ceil((2 * half + 1) * TILT / PIXEL) + 81


def bytes_of(side: int) -> int:
    return 4 * side * side + CARDS_BYTES


def held(rows: list[dict[str, str]], geo: Any) -> list[dict[str, str]]:
    """The usable g and r images whose quadrant holds the forward reference path at their own time, each once."""
    single = {(r["filefracday"], r["ccdid"], r["qid"]): r for r in rows}
    usable = [r for r in single.values() if int(r["infobits"]) < stack.USABLE and r["filtercode"] in ("zg", "zr")]
    usable = [r for r in usable if r["imgtypecode"] == "o" and r["maglimit"].strip()]
    if not usable:
        return []
    times = np.array([float(r["obsjd"]) - 2457000.0 + 0.5 * float(r["exptime"]) / 86400.0 for r in usable])
    ra, dec = geo.radec(geo.ground(geo.reference, times))
    return [r for k, r in enumerate(usable) if stack.inside(float(ra[k]), float(dec[k]), r)]


def write(path: Path, rows: list[dict[str, Any]]) -> None:
    with path.open("w", newline="") as handle:
        out = csv.DictWriter(handle, list(rows[0]), delimiter="\t", lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def box_stage(places: list[dict[str, str]], ccd: str, binned: Path, work: Path) -> None:
    out = []
    for k, row in enumerate(places):
        geo = geometry(row, work, binned)
        path = geo.ground(geo.reference, EPOCHS)
        ra, dec, width, height = box(*geo.radec(path))
        spread = np.abs(geo.family(EPOCHS)[2] - path).max((0, 2))
        entry = {"place": k, "ra": f"{ra:.6f}", "dec": f"{dec:.6f}", "width": f"{width:.4f}", "height": f"{height:.4f}"}
        out.append({**entry, "displacement": ",".join(f"{s:.2f}" for s in spread)})
        print(out[-1], flush=True)
    write(TABLES / f"box-{ccd}.tsv", out)


def track_of(task: tuple[Any, np.ndarray, dict[str, str]]) -> np.ndarray:
    """The best track of one cell at the image times: its orbit's path, moved by the cell's offset and rate."""
    geo, times, r = task
    state = geo.refit(float(r["distance_au"]), float(r["radial_au_day"]))[0]
    offset, rate = ([float(r[a]), float(r[b])] for a, b in (("x", "y"), ("rate_east", "rate_north")))
    path: np.ndarray = geo.ground(state, times) + np.array(offset) + np.outer(times - stack.T0, rate)
    return path


def control_stage(binned: Path, work: Path) -> None:
    """The home cell's best track stands for the body: it lies within 1.23 arcsec of JPL over the window."""
    stem = checks.STACKS["xv50"]
    frames = [r for r in checks.read(HERE / f"{stem}-frames.csv", ",") if r["forward"] == "1"]
    times = np.array([float(r["btjd"]) for r in frames])
    geo = stack.Geometry("xv50", work, binned)

    cells = checks.read(HERE / f"{stem}-cells.tsv")
    tracks = parallel.ordered_map(track_of, [(geo, times, r) for r in cells], min_items=2)
    body = next(p for p, r in zip(tracks, cells, strict=True) if (r["cell_x"], r["cell_y"]) == ("0", "0"))
    out = []
    for path, r in zip(tracks, cells, strict=True):
        gap = np.hypot(*(path - body).T)
        nights = {math.floor(t) for t in times[gap <= checks.ON_BODY_ARCSEC]}
        entry = {"cell_x": r["cell_x"], "cell_y": r["cell_y"], "largest_S": r["largest_S"]}
        out.append({**entry, "closest_arcsec": f"{gap.min():.2f}", "days_within": len(nights)})
    write(TABLES / "control-cells.tsv", out)


def stacked_stage(ccd: str, binned: Path, work: Path) -> None:
    """Each image at its own date and the family's own displacement, for the place of the CCD that was stacked."""
    field = checks.STACKS[ccd].rsplit("/", 1)[1]
    frames = checks.read(HERE / f"{checks.STACKS[ccd]}-frames.csv", ",")
    geo = stack.Geometry(field, work, binned)
    single = fitted = images = 0
    for sense in ("forward", "reversed"):
        times = np.array([float(r["btjd"]) for r in frames if r[sense] == "1"])
        reverse = sense == "reversed"
        spread = np.abs(geo.family(times, reverse)[2] - geo.ground(geo.reference, times, reverse)).max((0, 2))
        images += len(times)
        single += len(times) * bytes_of(cutout_side(float(spread.max())))
        fitted += sum(
            bytes_of(cutout_side(float(s), abs(float(t) - stack.T0))) for s, t in zip(spread, times, strict=True)
        )
        print(f"{ccd} {sense}: {len(times)} images, displacement up to {spread.max():.1f} arcsec")
    manifest = checks.read(HERE / f"{checks.STACKS[ccd]}-manifest.tsv")
    whole = [int(r["bytes"]) for r in manifest if r["url"].endswith("scimrefdiffimg.fits.fz")]
    print(f"{ccd}: {images} cutouts, one size {single / 1e9:.2f} GB, by date {fitted / 1e9:.2f} GB; ", end="")
    print(f"{len(whole)} quadrants {sum(whole) / 1e9:.2f} GB")


def size_stage() -> None:
    """Megabytes an image, uncompressed: one size for the whole place, and a size fitted to each image's date."""
    for ccd in checks.KNOWN:
        largest, single, fitted = [], [], []
        for b in checks.read(TABLES / f"box-{ccd}.tsv"):
            spread = [float(s) for s in b["displacement"].split(",")]
            largest.append(max(spread))
            single.append(bytes_of(cutout_side(max(spread))) / 1e6)
            sides = [cutout_side(s, abs(float(e) - stack.T0)) for s, e in zip(spread, EPOCHS, strict=True)]
            fitted.append(sum(bytes_of(s) for s in sides) / len(sides) / 1e6)
        for name, values in (("displacement, arcsec", largest), ("one size, MB", single), ("fitted size, MB", fitted)):
            low, middle, high = np.percentile(values, [0, 50, 100])
            print(f"{ccd} {name}: least {low:.1f}, median {middle:.1f}, mean {np.mean(values):.2f}, most {high:.1f}")


def query_stage(ccd: str, work: Path, count: int) -> None:
    low, high = (2457000 + stack.T0 + s * stack.WINDOW for s in (-1, 1))
    where = f"obsjd>={low} AND obsjd<{high} AND filtercode IN ('zg','zr') AND infobits<{stack.USABLE}"
    for b in checks.read(TABLES / f"box-{ccd}.tsv")[:count]:
        path = work / f"{ccd}-{int(b['place']):03d}.csv"
        if path.exists():
            continue
        query = {"POS": f"{b['ra']},{b['dec']}", "SIZE": f"{b['width']},{b['height']}", "WHERE": where, "ct": "csv"}
        query["COLUMNS"] = f"{stack.COLUMNS},{stack.CORNERS}"
        body = stack.get(f"{stack.IRSA}search/ztf/products/sci?{urllib.parse.urlencode(query)}")
        if not body.startswith(b"in_row_id") and not body.startswith(b"obsjd"):
            raise SystemExit(f"{path.name}: the answer is no frame table: {body[:200]!r}")
        path.write_bytes(body)
        print(path.name, len(body), body.count(b"\n") - 1, flush=True)
        time.sleep(PAUSE_S)


def control_sets(ccd: str, kept: list[dict[str, str]], geo: Any) -> tuple[int, str]:
    """D-1: the images of the CCD's first place, from the new table and from the tracked table of its earlier stack."""
    stem = checks.STACKS["ccd3"] if ccd == "ccd3" else checks.FAR["far"]
    old = held(checks.read(HERE / f"{stem}-frames.csv", ","), geo)
    new_set, old_set = ({(r["filefracday"], r["ccdid"], r["qid"]) for r in rows} for rows in (kept, old))
    counts = [[sum(r["filtercode"] == f for r in rows) for f in ("zr", "zg")] for rows in (kept, old)]
    split = [f"{red} r and {green} g" for red, green in counts]
    alone = f"new alone {len(new_set - old_set)}, tracked alone {len(old_set - new_set)}"
    return len(new_set ^ old_set), f"{split[0]}, tracked {split[1]}; {alone}"


def depth_of(task: tuple[Any, ...]) -> tuple[dict[str, Any], list[bool], int, str, list[dict[str, str]]]:
    """One place: its row, its reach under each rule, at the first place the control's difference and line, and the
    images that hold its path."""
    row, b, ccd, binned, work = task
    body = (work / f"{ccd}-{int(b['place']):03d}.csv").read_bytes()
    geo = geometry(row, work, binned)
    kept = held(list(csv.DictReader(io.StringIO(body.decode()))), geo)
    differ, line = control_sets(ccd, kept, geo) if b["place"] == "0" else (0, "")
    red, green = (sum(r["filtercode"] == f for r in kept) for f in ("zr", "zg"))
    nights = [math.floor(float(r["obsjd"]) - checks.NOON) for r in kept]
    joined = checks.joined_limit(kept)
    at_bar = joined - 2.5 * math.log10(BAR / 5)
    spread = np.array([float(s) for s in b["displacement"].split(",")])
    side = cutout_side(float(spread.max()))
    days = [float(r["obsjd"]) - 2457000.0 - stack.T0 for r in kept]
    fitted = [cutout_side(float(np.interp(d, EPOCHS - stack.T0, spread)), abs(d)) for d in days]
    reach = [checks.joined_limit(kept, cap) - 2.5 * math.log10(bar / 5) >= REACH_R for cap, bar in BARS]
    entry = {
        **{c: row[c] for c in ("column", "row", "value", "delta_au")},
        "r_images": red,
        "g_images": green,
        "nights": len(set(nights)),
        "fullest_night": max((nights.count(n) for n in set(nights)), default=0),
        "limit_uncapped": f"{checks.joined_limit(kept, None):.2f}",
        "limit_r": f"{joined:.2f}",
        "limit_at_bar": f"{at_bar:.2f}",
        "in_reach": int(at_bar >= REACH_R),
        "displacement_arcsec": f"{spread.max():.1f}",
        "cutout_px": side,
        "forward_cutouts_mb": f"{len(kept) * bytes_of(side) / 1e6:.0f}",
        "forward_fitted_mb": f"{sum(bytes_of(s) for s in fitted) / 1e6:.0f}",
        "table_rows": body.count(b"\n") - 1,
        "table_sha256": hashlib.sha256(body).hexdigest(),
    }
    images = [{"place": b["place"], **{c: r[c] for c in HELD}} for r in kept]
    return entry, reach, differ, line, images


def write_held(path: Path, rows: list[dict[str, str]]) -> None:
    text = "\n".join(["\t".join(rows[0]), *("\t".join(r.values()) for r in rows)]) + "\n"
    path.write_bytes(gzip.compress(text.encode(), 9, mtime=0))


def read_held(path: Path) -> dict[int, list[dict[str, str]]]:
    out: dict[int, list[dict[str, str]]] = {}
    for r in csv.DictReader(io.StringIO(gzip.decompress(path.read_bytes()).decode()), delimiter="\t"):
        out.setdefault(int(r["place"]), []).append(r)
    return out


def quiet_nights(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    """The images of the nights that hold no more of them than the cap."""
    nights = [math.floor(float(r["obsjd"]) - checks.NOON) for r in rows]
    return [r for r, n in zip(rows, nights, strict=True) if nights.count(n) <= checks.NIGHT_CAP]


def group_line(name: str, some: list[dict[str, Any]]) -> str:
    """Images, bytes and the crowded nights of a set of places."""
    count = {k: sum(int(p[k]) for p in some) for k in ("forward_fitted_mb", "forward_cutouts_mb")}
    images = [(r["filefracday"], r["ccdid"], r["qid"], r["filtercode"]) for p in some for r in p["images"]]
    sizes = f"by date {count['forward_fitted_mb'] / 1e3:.1f} GB, one size {count['forward_cutouts_mb'] / 1e3:.1f} GB"
    crowded = sum(int(p["fullest_night"]) > checks.NIGHT_CAP for p in some)
    quadrants = f"{len(set(images))} quadrants {len(set(images)) * QUADRANT_MB / 1e3:.0f} GB"
    return f"  {name}: {len(some)} places, {len(images)} images, {sizes}, {quadrants}; {crowded} with a crowded night"


def reach_text() -> str:
    """Every count of the record from the tracked tables; a limit that the images do not give ends the run. Serial: all
    119 places take 0.08 s."""
    places: list[dict[str, Any]] = []
    for ccd in checks.KNOWN:
        held_images = read_held(TABLES / f"held-{ccd}.tsv.gz")
        for k, r in enumerate(checks.read(TABLES / f"depth-{ccd}.tsv")):
            images = held_images[k]
            limit = checks.joined_limit(images)
            if f"{limit:.2f}" != r["limit_r"] or len(images) != int(r["r_images"]) + int(r["g_images"]):
                raise SystemExit(f"{ccd} place {k}: the images give {limit:.2f} and the table {r['limit_r']}")
            quiet = checks.joined_limit(quiet_nights(images))
            places.append({**r, "ccd": ccd, "place": k, "images": images, "limit": limit, "quiet": quiet})
    move = 2.5 * math.log10(BAR / 5)
    counts = {s: sum(p["limit"] - move + s >= REACH_R for p in places) for s in (-0.05, 0.0, 0.05)}
    lines = [
        f"{len(places)} places; in reach {counts[0.0]}, moved by -0.05 mag {counts[-0.05]}, by +0.05 {counts[0.05]}"
    ]
    hit = [p for p in places if p["limit"] - move >= REACH_R]
    near = [p for p in hit if float(p["delta_au"]) <= NEAR_LIST_AU]
    # the first place of each CCD was stacked before
    groups = {"in reach": hit, "in reach, 60 au or less": near}
    groups |= {f"new, {name}": [p for p in some if p["place"] > 0] for name, some in groups.items()}
    lines += [group_line(name, some) for name, some in groups.items()]
    lines.append(f"in reach with every night of more than {checks.NIGHT_CAP} images left out")
    for name, some in {"all": places, **groups}.items():
        lines.append(f"  {name}: {sum(p['quiet'] - move >= REACH_R for p in some)} of {len(some)}")
    crowd = [int(p["fullest_night"]) for p in places]
    bins = {"over 6": (7, 999), "8 to 165": (8, 165), "166 to 168": (166, 168), "over 168": (169, 999)}
    spread = ", ".join(f"{name} {sum(low <= c <= high for c in crowd)}" for name, (low, high) in bins.items())
    lines.append(f"images of the fullest night, places: {spread}")
    lines.append("new places at 60 au or less whose grids share sky at the middle of the window")
    new = groups["new, in reach, 60 au or less"]
    for a, p in enumerate(new):
        for q in new[a + 1 :]:
            gap = math.dist(*((float(x["column"]), float(x["row"])) for x in (p, q)))
            if p["ccd"] == q["ccd"] and gap < OVERLAP_PX:
                pair = " and ".join(f"({x['column']}, {x['row']}) at {x['delta_au']} au" for x in (p, q))
                lines.append(f"  {p['ccd']}: {pair}, {gap:.0f} px apart")
    return "\n".join(lines) + "\n"


def depth_stage(places: list[dict[str, str]], ccd: str, binned: Path, work: Path) -> int:
    boxes = checks.read(TABLES / f"box-{ccd}.tsv")
    tasks = [(row, b, ccd, binned, work) for row, b in zip(places, boxes[: len(places)], strict=True)]
    found = parallel.ordered_map(depth_of, tasks, min_items=2)
    out = [entry for entry, *_ in found]
    print(f"{ccd} control: {found[0][3]}")
    # a part of the list is a rehearsal and leaves the tracked table alone
    folder = TABLES if len(places) == len(boxes) else work
    write(folder / f"depth-{ccd}.tsv", out)
    write_held(folder / f"held-{ccd}.tsv.gz", [r for *_, images in found for r in images])
    for k, (cap, bar) in enumerate(BARS):
        count = sum(reach[k] for _, reach, *_ in found)
        print(f"{ccd}: {count} of {len(out)} places in reach at the bar {bar}, night cap {cap}")
    return int(any(differ for _, _, differ, *_ in found))


def main(argv: list[str]) -> int:
    if argv == ["size"]:
        size_stage()
        return 0
    if len(argv) == 3 and argv[0] == "control":
        control_stage(Path(argv[1]), Path(argv[2]))
        return 0
    if len(argv) == 4 and argv[0] == "stacked" and argv[1] in checks.KNOWN:
        stacked_stage(argv[1], Path(argv[2]), Path(argv[3]))
        return 0
    if argv in (["reach"], ["reach", "--check"]):
        text = reach_text()
        if argv[1:]:
            same = text == (TABLES / "reach.txt").read_text()
            print("reach.txt is what the tables give" if same else "reach.txt differs")
            return int(not same)
        (TABLES / "reach.txt").write_text(text)
        print(text, end="")
        return 0
    options = [a for a in argv if a.startswith("--places=")]
    words = [a for a in argv if not a.startswith("--")]
    if len(words) != 4 or words[0] not in ("box", "query", "depth") or words[1] not in checks.KNOWN:
        raise SystemExit(__doc__)
    stage, ccd, binned, work = words[0], words[1], Path(words[2]), Path(words[3])
    if not (work / "tess-vectors.json").exists():
        raise SystemExit("WORK holds no tess-vectors.json; this script asks JPL for nothing")
    places = checks.read(TABLES / f"places-{ccd}-forward.tsv")
    if options:
        places = places[: int(options[0].split("=")[1])]
    if stage == "box" and options:
        raise SystemExit("box rewrites a tracked table and takes the whole list")
    if stage == "box":
        box_stage(places, ccd, binned, work)
    elif stage == "query":
        query_stage(ccd, work, len(places))
    else:
        return depth_stage(places, ccd, binned, work)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
