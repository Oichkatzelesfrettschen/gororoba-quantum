"""Replay pre-photometry Gaia support from the fixed detector grid and enlarged cones."""

import csv
import hashlib
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.table import Table
from astropy.wcs import WCS
from scipy.spatial import ConvexHull, cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "gororoba_quantum"))
import parallel
from tess.astrometry import propagate_catalog_positions
from tess.calibration import registration_counts
from tess.gaia_calibration import isolated_templates
from tess.paired import on_science_pixels
from tess.recovery import detector_count

HERE = Path(__file__).resolve().parent
SECTORS = (12, 39, 66, 93, 104)


def outline(frame, r):
    """Convex hull of the projected detector boundary on the common tangent plane."""
    _, x, y = key(r)
    width = int(r["width"])
    corners = np.array([[0, 0], [1, 0], [1, 1], [0, 1]])
    fraction = np.arange(140)[:, None] / 140
    points = np.vstack([a + fraction * (b - a) for a, b in zip(corners, np.roll(corners, -1, axis=0), strict=True)])
    ra, dec = np.deg2rad(frame.all_pix2world([x - 0.5, y - 0.5] + width * points, 1)).T
    denominator = -np.sin(ra) * np.cos(dec)
    if not np.all(denominator > 0.25):
        raise ValueError("outside common tangent plane")
    xy = np.c_[np.cos(ra) * np.cos(dec), np.sin(dec)] / denominator[:, None]
    return xy[ConvexHull(xy).vertices]


def intersects(p, q):
    """Convex polygons intersect unless a separating edge normal exists."""
    if np.any(p.min(0) > q.max(0)) or np.any(q.min(0) > p.max(0)):
        return False
    for a in (p, q):
        d = np.roll(a, -1, axis=0) - a
        axes = np.stack([-d[:, 1], d[:, 0]], axis=1)
        left, right = axes @ p.T, axes @ q.T
        if np.any(left.max(axis=1) < right.min(axis=1)) or np.any(right.max(axis=1) < left.min(axis=1)):
            return False
    return True


def reference(header, r):
    with (HERE / "gaia-frames.tsv").open() as f:
        (frame,) = [v for v in csv.DictReader(f, delimiter="\t") if int(v["sector"]) == key(r)[0]]
    if digest(header) != frame["sha256"]:
        raise ValueError("wrong frame digest")
    with header.open("rb") as f:
        fits.Header.fromfile(f)
        h = fits.Header.fromfile(f)
    if (h["CAMERA"], h["CCD"], h["DQUALITY"]) != (int(r["camera"]), int(r["ccd"]), 0):
        raise ValueError("wrong detector")
    clock = ("TIMESYS", "TIMEREF", "TASSIGN", "TIMEUNIT", "BJDREFI", "BJDREFF", "TIMEPIXR")
    if tuple(h.get(k) for k in clock) != ("TDB", "SOLARSYSTEM", "SPACECRAFT", "d", 2457000, 0, 0.5):
        raise ValueError("ambiguous frame clock")
    if not np.isfinite([h["TSTART"], h["TSTOP"], h["BARYCORR"]]).all() or h["TSTOP"] <= h["TSTART"]:
        raise ValueError("invalid exposure interval")
    return WCS(h, naxis=2, fix=False), (h["TSTART"] + h["TSTOP"]) / 2 - h["BARYCORR"]


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def key(r):
    return tuple(int(r[k]) for k in ("sector", "left", "bottom"))


def selection(folder):
    with (HERE / "gaia-fields.tsv").open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    if len(rows) != 551 or len({key(r) for r in rows}) != 551:
        raise ValueError("incomplete grid")
    queries = {}
    with (HERE / "gaia-density-queries.tsv").open() as f:
        for q in csv.DictReader(f, delimiter="\t"):
            queries.setdefault(q["index"], []).append(q)
    used = set()
    selected = {}
    hulls = []
    prior = {}
    for s in SECTORS:
        (original,) = [r for r in rows if key(r)[0] == s and r["reason"] == "original"]
        frame, _ = reference(folder / f"{s:04}.hdr", original)
        _, x, y = key(original)
        width = int(original["width"])
        expected = {
            (s, i, j)
            for i in range(x - 2160, x + 2161, 180)
            for j in range(y - 2160, y + 2161, 180)
            if on_science_pixels(i, j, width)
        }
        if expected != {key(r) for r in rows if key(r)[0] == s}:
            raise ValueError("detector grid mismatch")
        for tile in original["original_tiles"].split(","):
            sector, left, bottom = map(int, tile.split("/"))
            if sector != s:
                raise ValueError("wrong original sector")
            prior[tile] = outline(frame, dict(original, left=left, bottom=bottom, width=84))
    if len(prior) != 20:
        raise ValueError("missing retained tile")
    for s in SECTORS:
        group = [r for r in rows if key(r)[0] == s]
        (original,) = [r for r in group if r["reason"] == "original"]
        frame, _ = reference(folder / f"{s:04}.hdr", original)
        ref = int(original["inside"])
        order = []
        for r in group:
            if any(r[k] != original[k] for k in ("camera", "ccd", "width")):
                raise ValueError("inconsistent detector")
            if r["reason"] in ("original", "exclude-tile"):
                if r["original_tiles"] == "-":
                    raise ValueError("missing tile exclusion")
                continue
            index = r["index"]
            qs = queries[index]
            if index in used or len(qs) not in (2, 4):
                raise ValueError("invalid cone identity")
            used.add(index)
            pairs = {(q["band"], q["kind"]) for q in qs}
            bands = ("full",) if len(qs) == 2 else ("low", "high")
            if pairs != {(b, k) for b in bands for k in ("count", "rows")}:
                raise ValueError("unpaired density queries")
            h = hashlib.sha256()
            for q in qs:
                h.update(hashlib.sha256(q["adql"].encode()).digest() + bytes.fromhex(q["response_sha256"]))
            if h.hexdigest() != r["evidence_sha256"]:
                raise ValueError("query or response changed")
            n = int(r["inside"])
            if n < 0 or n > int(r["cone"]):
                raise ValueError("invalid projection")
            if 2 * n >= ref and n <= 2 * ref:
                order.append((Fraction(max(n, ref), min(n, ref)), key(r), r))
            elif r["reason"] != "density-outside":
                raise ValueError("density cut")
        count = 0
        for rank, (_, k, r) in enumerate(sorted(order), 1):
            if int(r["rank"]) != rank:
                raise ValueError("rank mismatch")
            if count < 4:
                polygon = outline(frame, r)
            if count == 4:
                decision = "below-cut"
            elif any(intersects(polygon, prior) for prior in hulls):
                decision = "sky-overlap"
            else:
                if any(intersects(polygon, tile) for tile in prior.values()):
                    raise ValueError("selected field overlaps a retained tile")
                decision = "selected"
                hulls.append(polygon)
                selected[k] = r
                count += 1
            if decision != r["reason"]:
                raise ValueError("selection mismatch")
        if count != 4:
            raise ValueError("incomplete selection")
    if len(used) != 526 or used != queries.keys():
        raise ValueError("unmatched cones")
    return list(selected.values())


def census(item):
    folder, r = item
    sector, x, y = key(r)
    width = int(r["width"])
    prefix = f"{sector}-{x}-{y}"
    files = [folder / f"{prefix}-{kind}.{suffix}" for kind in ("count", "stars") for suffix in ("adql", "csv")]
    header = folder / f"{sector:04}.hdr"
    frame, time = reference(header, r)
    for p in files:
        if not p.is_file():
            raise ValueError("incomplete catalog receipt")
    with (HERE / "gaia-motion-queries.tsv").open() as f:
        entries = [q for q in csv.DictReader(f, delimiter="\t") if q["field"] == prefix]
    for q, kind, query, response in zip(entries, ("count", "stars"), files[::2], files[1::2], strict=True):
        if q["kind"] != kind or q["adql"] != query.read_text() or q["response_sha256"] != digest(response):
            raise ValueError("changed Gaia motion receipt")
    with files[1].open(encoding="utf-8-sig") as response_file:
        (count_row,) = csv.DictReader(response_file)
    count = int(count_row["stars"])
    catalog = Table.read(files[3], format="ascii.csv")
    if any(np.ma.getmaskarray(catalog[k]).any() for k in ("source_id", "ra", "dec", "phot_g_mean_mag")):
        raise ValueError("missing Gaia values")
    if catalog["source_id"].dtype.kind not in "iu" or (catalog["source_id"] <= 0).any():
        raise ValueError("inexact source identifiers")
    ids = np.asarray(catalog["source_id"], dtype=np.int64)
    g = np.ma.asarray(catalog["phot_g_mean_mag"], dtype=float).filled(np.nan)
    sky = np.c_[catalog["ra"], catalog["dec"]]
    if len(ids) != count or len(np.unique(ids)) != count or not np.isfinite(g).all() or (g > 18).any():
        raise ValueError("incomplete enlarged catalog")
    use = g >= 10
    inside = detector_count(ids[use], sky[use], g[use], int(use.sum()), frame.all_world2pix, (x, y), width)
    if inside != int(r["inside"]):
        raise ValueError("expanded cone changes detector density")
    epoch = propagate_catalog_positions(catalog, [time])
    xy = frame.all_world2pix(np.c_[epoch["ra_epoch"], epoch["dec_epoch"]], 1) - [x, y]
    motion = np.column_stack([np.ma.asarray(catalog[k], dtype=float).filled(np.nan) for k in ("pmra", "pmdec")])
    bright = g <= 14
    counts, _, _ = registration_counts(xy[bright], g[bright], motion[bright], list(map(str, ids[bright])), width)
    # Every possible 19-square center after a <=4 pixel translation starts inside the crop.
    crop = ((xy >= 0) & (xy < width)).all(axis=1)
    template = crop & (g > 14) & (g <= 16)
    finite = np.isfinite(motion).all(axis=1)
    distance = cKDTree(xy[finite]).query(xy[template], k=2)[0][:, 1]
    conservative = int((distance > 11).sum())
    isolated = int((isolated_templates(xy, g) & crop).sum())
    if isolated > conservative:
        raise ValueError("omitting neighbors reduced support")
    # Two finite-motion sources in the same seven-pixel cell witness a neighbor
    # distinct from the target at distance at most sqrt(98), even if one is itself.
    cells, labels = np.unique(np.floor(xy / 7), axis=0, return_inverse=True)
    occupancy = np.bincount(labels[finite], minlength=len(cells))[labels[template]]
    if len(occupancy) == 0:
        raise ValueError("empty template band in retained field")
    return (
        sector,
        x,
        y,
        time,
        count,
        *counts,
        int(template.sum()),
        isolated,
        conservative,
        float(distance.max(initial=0)),
        int(occupancy.min()),
        digest(header),
        *(digest(p) for p in files),
    )


def main(folder):
    records = parallel.ordered_map(census, [(folder, r) for r in selection(folder)], min_items=2)
    print(
        "sector",
        "left",
        "bottom",
        "observer_tjd",
        "cone",
        "train",
        "check",
        "q0",
        "q1",
        "q2",
        "q3",
        "template_band",
        "isolated",
        "ceiling",
        "max_second_px",
        "min_cell_count",
        "header_sha256",
        "count_query_sha256",
        "count_sha256",
        "stars_query_sha256",
        "stars_sha256",
        sep="\t",
    )
    for row in records:
        print(*row, sep="\t")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
