"""Select ED138 remote-template calibration fields on the other CCDs of camera 1 from Gaia DR3 catalog counts.

Usage: remote_field_selection.py headers|validate|select|audit WORKDIR
headers fetches the 20 frame headers, validate compares polygon counts with retained projection counts on
spent rows, select ranks the new grid, applies the exclusions, bracketing pairs and registration ceilings,
and prints the candidate table, and audit names the exclusion behind every sky overlap and replays the walk
without the hulls of withheld sectors. Raw responses stay in WORKDIR; each carries a receipt binding it to its
ADQL and UTC time, and queries.tsv lists the receipts of fresh requests.
"""

import csv
import functools
import hashlib
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from fractions import Fraction
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.table import Table
from astropy.wcs import WCS

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "gororoba_quantum"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from gaia_support import digest, intersects, outline, reference

import parallel
from tess.astrometry import propagate_catalog_positions
from tess.calibration import registration_counts
from tess.paired import on_science_pixels
from tess.remote_template import remote_crops

HERE = Path(__file__).resolve().parent
SECTORS = (12, 39, 66, 93, 104)
TARGET_CCD = {12: 2, 39: 2, 66: 2, 93: 2, 104: 3}
WIDTH = {12: 140, 39: 140, 66: 140, 93: 108, 104: 140}
STEP = 180
FIELDS = 4
HEADER_BYTES = 20160
ARCHIVE = "https://stpubdata.s3.amazonaws.com/"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
GAIA_TABLE = "gaiadr3.gaia_source"
# Copies of Gaia DR3 by name. On one cone of 54,792 stars the copy at IRSA holds the same stars, with places equal to
# 5e-12 degree, magnitudes to 1e-6 and proper motions to 0.0005 mas a year (measured 2026-12-29).
GAIA_SERVICES = {"esa": (TAP, GAIA_TABLE), "irsa": ("https://irsa.ipac.caltech.edu/TAP/sync", "gaia_dr3_source")}
EDGE_VERTICES = 8
ENLARGE_DEG = 0.1
TOLERANCE = 0.005
VALIDATION_STRIDE = 25
REGISTRATION_EDGE = 3.5
LEDGER = HERE / "remote-field-queries.tsv"
CLOCK = ("TDB", "SOLARSYSTEM", "SPACECRAFT", "d", 2457000, 0, 0.5)


def frame_keys():
    """Archive keys per (sector, ccd): the retained target frame and the same cadence on the other CCDs."""
    with (HERE / "gaia-frames.tsv").open() as f:
        rows = {int(r["sector"]): r for r in csv.DictReader(f, delimiter="\t")}
    keys = {}
    for s in SECTORS:
        target = TARGET_CCD[s]
        base = rows[s]["key"]
        if f"/1-{target}/" not in base or f"-1-{target}-" not in base:
            raise ValueError("unexpected frame key")
        for ccd in (1, 2, 3, 4):
            keys[s, ccd] = base.replace(f"/1-{target}/", f"/1-{ccd}/").replace(f"-1-{target}-", f"-1-{ccd}-")
    return keys, {s: rows[s]["sha256"] for s in SECTORS}


def header_path(folder, s, ccd):
    return folder / "frames" / f"{s:04}-1-{ccd}.hdr"


def fetch_header(item):
    url, path = item
    if not path.is_file():
        request = urllib.request.Request(url, headers={"Range": f"bytes=0-{HEADER_BYTES - 1}"})
        with urllib.request.urlopen(request, timeout=120) as response:
            if response.status != 206:
                raise ValueError("archive ignored the header byte range")
            data = response.read(HEADER_BYTES + 1)
        if len(data) != HEADER_BYTES:
            raise ValueError("short frame header")
        write_atomic(path, data)
    return digest(path)


def committed_frames():
    """Header digests of the committed frame table, keyed by (sector, CCD); empty before the first run."""
    path = HERE / "remote-field-frames.tsv"
    if not path.is_file():
        return {}
    with path.open() as f:
        return {(int(r["sector"]), int(r["ccd"])): r["sha256"] for r in csv.DictReader(f, delimiter="\t")}


def headers(folder):
    keys, retained = frame_keys()
    (folder / "frames").mkdir(parents=True, exist_ok=True)
    items = [(ARCHIVE + keys[k], header_path(folder, *k)) for k in sorted(keys)]
    digests = dict(zip(sorted(keys), parallel.ordered_map(fetch_header, items, min_items=2), strict=True))
    for s in SECTORS:
        if digests[s, TARGET_CCD[s]] != retained[s]:
            raise ValueError("retained frame changed")
    committed = committed_frames()
    if any(committed.get(k, d) != d for k, d in digests.items()):
        raise ValueError("frame header differs from the committed frame table")
    print("sector", "camera", "ccd", "key", "bytes", "sha256", sep="\t")
    for k in sorted(keys):
        print(k[0], 1, k[1], keys[k], HEADER_BYTES, digests[k], sep="\t")


def read_frame(folder, s, ccd):
    """WCS and observer epoch (TJD) of one frame header, with the clock and quality checks of the retained frames."""
    path = header_path(folder, s, ccd)
    if committed_frames().get((s, ccd), digest(path)) != digest(path):
        raise ValueError("frame header differs from the committed frame table")
    with path.open("rb") as f:
        fits.Header.fromfile(f)
        h = fits.Header.fromfile(f)
    if (h["CAMERA"], h["CCD"], h["DQUALITY"]) != (1, ccd, 0):
        raise ValueError("wrong detector")
    if (
        tuple(h.get(k) for k in ("TIMESYS", "TIMEREF", "TASSIGN", "TIMEUNIT", "BJDREFI", "BJDREFF", "TIMEPIXR"))
        != CLOCK
    ):
        raise ValueError("ambiguous frame clock")
    if not np.isfinite([h["TSTART"], h["TSTOP"], h["BARYCORR"]]).all() or h["TSTOP"] <= h["TSTART"]:
        raise ValueError("invalid exposure interval")
    return WCS(h, naxis=2, fix=False), (h["TSTART"] + h["TSTOP"]) / 2 - h["BARYCORR"]


@functools.cache
def cached_frame(folder, s, ccd):
    return read_frame(folder, s, ccd)


def grid(s):
    width = WIDTH[s]
    return [
        (left, bottom)
        for left in range(45, 2093, STEP)
        for bottom in range(1, 2049, STEP)
        if on_science_pixels(left, bottom, width)
    ]


def vertices(frame, left, bottom, width):
    """Sky polygon of the half-open square [left - 0.5, left + width - 0.5) in one-based pixels."""
    corners = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], dtype=float) * width + [left - 0.5, bottom - 0.5]
    t = np.arange(EDGE_VERTICES)[:, None] / EDGE_VERTICES
    points = np.vstack([a + t * (b - a) for a, b in zip(corners, np.roll(corners, -1, axis=0), strict=True)])
    sky = frame.all_pix2world(points, 1)
    if not np.isfinite(sky).all() or np.ptp(sky[:, 0]) >= 180:
        raise ValueError("square crosses the right-ascension origin")
    return sky


def count_adql(sky, band):
    ra0, ra1 = sky[:, 0].min() - 0.01, sky[:, 0].max() + 0.01
    dec0, dec1 = sky[:, 1].min() - 0.01, sky[:, 1].max() + 0.01
    polygon = ",".join(f"{a:.9f},{d:.9f}" for a, d in sky)
    return (
        f"SELECT COUNT(*) AS stars FROM gaiadr3.gaia_source WHERE phot_g_mean_mag BETWEEN {band[0]} AND {band[1]} "
        f"AND 1=CONTAINS(POINT('ICRS',ra,dec),POLYGON('ICRS',{polygon})) "
        f"AND ra BETWEEN {ra0:.9f} AND {ra1:.9f} AND dec BETWEEN {dec0:.9f} AND {dec1:.9f}"
    )


def cone_adql(frame, left, bottom, width, columns):
    """Bright rows (G <= 14) in a cone enlarged by 0.1 degree beyond the square's farthest corner."""
    sky = vertices(frame, left, bottom, width)
    center = frame.all_pix2world([[left - 0.5 + width / 2, bottom - 0.5 + width / 2]], 1)[0]
    a, d = np.deg2rad(center)
    ra, dec = np.deg2rad(sky).T
    cosine = np.sin(d) * np.sin(dec) + np.cos(d) * np.cos(dec) * np.cos(ra - a)
    radius = float(np.rad2deg(np.arccos(np.clip(cosine, -1, 1))).max()) + ENLARGE_DEG
    if abs(center[1]) + radius >= 89.0:
        raise ValueError("cone reaches a celestial pole")
    span = radius / np.cos(np.deg2rad(abs(center[1]) + radius)) + 0.01
    if center[0] - span < 0 or center[0] + span >= 360:
        raise ValueError("cone crosses the right-ascension origin")
    return (
        f"SELECT {columns} FROM gaiadr3.gaia_source WHERE phot_g_mean_mag <= 14 "
        f"AND 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{center[0]:.9f},{center[1]:.9f},{radius:.4f})) "
        f"AND ra BETWEEN {center[0] - span:.9f} AND {center[0] + span:.9f} "
        f"AND dec BETWEEN {center[1] - radius - 0.01:.9f} AND {center[1] + radius + 0.01:.9f}"
    )


@functools.cache
def ledger():
    """Committed receipts by query name: the authority for responses fetched before receipts existed."""
    if not LEDGER.is_file():
        return {}
    with LEDGER.open() as f:
        return {r["name"]: r for r in csv.DictReader(f, delimiter="\t")}


def write_atomic(path, data):
    partial = path.with_name(path.name + ".partial")
    partial.write_bytes(data)
    os.replace(partial, path)


def set_gaia_service(name):
    """Ask another copy of Gaia DR3. The saved query names its table, so each answer shows where it came from."""
    global TAP, GAIA_TABLE
    if name not in GAIA_SERVICES:
        raise SystemExit(f"--gaia takes one of {sorted(GAIA_SERVICES)}, not {name!r}")
    TAP, GAIA_TABLE = GAIA_SERVICES[name]


def tap(item):
    """Run one synchronous ADQL query, or reuse a response its receipt binds. Return the receipt and freshness.

    The response lands before its receipt, each by atomic rename, so a stop between them leaves no receipt and
    the next run asks again. A response without a receipt counts only when the committed ledger names the same
    query and response digests.
    """
    folder, name, adql = item
    adql = adql.replace(GAIA_SERVICES["esa"][1], GAIA_TABLE)
    base = folder / "queries" / name
    query, response, receipt = (base.with_suffix(s) for s in (".adql", ".csv", ".receipt"))
    adql_sha = hashlib.sha256(adql.encode()).hexdigest()
    if receipt.is_file() and response.is_file():
        utc, query_sha, response_sha = receipt.read_text().split("\t")
        if query_sha == adql_sha and digest(response) == response_sha:
            return name, utc, adql_sha, response_sha, False
    known = ledger().get(name)
    if (
        known
        and response.is_file()
        and known["adql_sha256"] == adql_sha
        and digest(response) == known["response_sha256"]
    ):
        write_atomic(query, adql.encode())
        write_atomic(receipt, f"{known['utc']}\t{adql_sha}\t{known['response_sha256']}".encode())
        return name, known["utc"], adql_sha, known["response_sha256"], False
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "MAXREC": "1000000", "QUERY": adql}
    ).encode()
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(TAP, data=data), timeout=600) as r:
                body = r.read()
            break
        except urllib.error.URLError, TimeoutError:
            if attempt == 2:
                raise
            time.sleep(15)
    utc = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    response_sha = hashlib.sha256(body).hexdigest()
    write_atomic(query, adql.encode())
    write_atomic(response, body)
    write_atomic(receipt, f"{utc}\t{adql_sha}\t{response_sha}".encode())
    return name, utc, adql_sha, response_sha, True


def run_queries(folder, named):
    (folder / "queries").mkdir(parents=True, exist_ok=True)
    receipts = parallel.ordered_map(tap, [(folder, n, a) for n, a in named], min_items=2)
    log = folder / "queries.tsv"
    fresh = [r[:4] for r in receipts if r[4]]
    if fresh:
        new = not log.is_file()
        with log.open("a") as f:
            if new:
                print("name", "utc", "adql_sha256", "response_sha256", sep="\t", file=f)
            for r in fresh:
                print(*r, sep="\t", file=f)
    return {r[0]: r for r in receipts}


def stars(folder, name):
    with (folder / "queries" / f"{name}.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 1 or list(rows[0]) != ["stars"] or not rows[0]["stars"].isdecimal():
        raise ValueError(f"unreadable count response {name}")
    return int(rows[0]["stars"])


def validate(folder):
    """Polygon counts against retained projection counts: the five originals and every 25th density row."""
    with (HERE / "gaia-fields.tsv").open() as f:
        rows = [r for r in csv.DictReader(f, delimiter="\t") if r["inside"] != "-"]
    chosen = [r for r in rows if r["reason"] == "original"]
    chosen += [r for r in rows if r["index"] != "-" and int(r["index"]) % VALIDATION_STRIDE == 0]
    named = []
    for r in chosen:
        s = int(r["sector"])
        frame, _ = reference(header_path(folder, s, TARGET_CCD[s]), r)
        sky = vertices(frame, int(r["left"]), int(r["bottom"]), int(r["width"]))
        named.append((f"validate-{s}-{r['left']}-{r['bottom']}", count_adql(sky, (10, 18))))
    run_queries(folder, named)
    print("sector", "left", "bottom", "inside", "polygon", "relative", sep="\t")
    worst = 0.0
    for r, (name, _) in zip(chosen, named, strict=True):
        n, p = int(r["inside"]), stars(folder, name)
        relative = abs(p - n) / n
        worst = max(worst, relative)
        print(r["sector"], r["left"], r["bottom"], n, p, f"{relative:.6f}", sep="\t")
    print(f"# worst {worst:.6f} tolerance {TOLERANCE} {'pass' if worst <= TOLERANCE else 'fail'}")
    marker = folder / "validated"
    if worst <= TOLERANCE:
        write_atomic(marker, inputs_digest().encode())
    elif marker.is_file():
        marker.unlink()
    return worst <= TOLERANCE


def inputs_digest():
    """The selector, grid record and frame tables a validation run covers."""
    tables = [HERE / "gaia-fields.tsv", HERE / "gaia-frames.tsv", HERE / "remote-field-frames.tsv"]
    parts = [digest(Path(__file__))] + [digest(p) for p in tables if p.is_file()]
    return hashlib.sha256("".join(parts).encode()).hexdigest()


def retained_hulls(item):
    """Hulls of one grid-record row and, for an original, its prior tiles, tagged with the row's sector."""
    folder, r = item
    s = int(r["sector"])
    frame, _ = reference(header_path(folder, s, TARGET_CCD[s]), r)
    hulls = [outline(frame, r)]
    if r["reason"] == "original":
        for tile in r["original_tiles"].split(","):
            _, left, bottom = map(int, tile.split("/"))
            hulls.append(outline(frame, dict(r, left=left, bottom=bottom, width=84)))
    return [(f"retained-{s}", h) for h in hulls]


def exclusions(folder):
    """Sky hulls of the 20 prior tiles and every retained projection, in each sector's target frame."""
    with (HERE / "gaia-fields.tsv").open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    return [h for hs in parallel.ordered_map(retained_hulls, [(folder, r) for r in rows]) for h in hs]


def square_hull(item):
    folder, s, ccd, left, bottom = item
    return outline(cached_frame(folder, s, ccd)[0], {"sector": s, "left": left, "bottom": bottom, "width": WIDTH[s]})


def density_query(item):
    folder, s, ccd, left, bottom = item
    sky = vertices(cached_frame(folder, s, ccd)[0], left, bottom, WIDTH[s])
    return f"density-{s}-{ccd}-{left}-{bottom}", count_adql(sky, (10, 18))


def bright_rows(folder, name, count_name):
    count = stars(folder, count_name)
    table = Table.read(folder / "queries" / f"{name}.csv", format="ascii.csv")
    if len(table) and any(np.ma.getmaskarray(table[k]).any() for k in ("source_id", "ra", "dec", "phot_g_mean_mag")):
        raise ValueError(f"missing Gaia values in {name}")
    ids = np.asarray(table["source_id"])
    if len(table) != count or ids.dtype.kind not in "iu" or len(np.unique(ids)) != count or (ids <= 0).any():
        raise ValueError(f"incomplete bright catalog {name}")
    return table


def bright_census(frame, epoch, left, bottom, width, table):
    """Registration ceilings (physical edge) and the catalog-epoch G 10 to 14 count on the half-open square."""
    ids = np.asarray(table["source_id"], dtype=np.int64)
    g = np.asarray(table["phot_g_mean_mag"], dtype=float)
    sky = np.c_[np.asarray(table["ra"], dtype=float), np.asarray(table["dec"], dtype=float)]
    if not np.isfinite(g).all() or not np.isfinite(sky).all():
        raise ValueError("missing Gaia values")
    shifted = frame.all_world2pix(sky, 1) - (np.array([left, bottom]) - 0.5)
    count = int((((shifted >= 0) & (shifted < width)).all(1) & (g >= 10) & (g <= 14)).sum())
    moved = propagate_catalog_positions(table, [epoch])
    xy = frame.all_world2pix(np.c_[moved["ra_epoch"], moved["dec_epoch"]], 1) - [left, bottom]
    motion = np.column_stack([np.ma.asarray(table[k], dtype=float).filled(np.nan) for k in ("pmra", "pmdec")])
    counts, _, _ = registration_counts(xy, g, motion, list(map(str, ids)), width, edge=REGISTRATION_EDGE)
    return counts, count


def passes_ceiling(counts):
    return counts[0] >= 30 and counts[1] >= 30 and min(counts[2:]) >= 5


class Sector:
    """Hull cache and exclusion tests on one sector's candidate CCDs.

    Exclusions are (source, hull) pairs, so an audit can name the source behind each overlap.
    """

    def __init__(self, folder, s, frames, retained):
        self.folder, self.s, self.frames, self.retained = folder, s, frames, retained
        self.width = WIDTH[s]
        keys = [(c, x, y) for c in (1, 2, 3, 4) if c != TARGET_CCD[s] for x, y in grid(s)]
        hulls = parallel.ordered_map(square_hull, [(folder, s, *k) for k in keys])
        self.hulls = dict(zip(keys, hulls, strict=True))
        free = parallel.ordered_map(clear_of, [(h, retained) for h in hulls])
        self.free = dict(zip(keys, free, strict=True))

    def clear(self, c, x, y, taken):
        """True when the square avoids every retained hull and every hull in taken; also its hull."""
        h = self.hulls[c, x, y]
        return self.free[c, x, y] and not any(intersects(h, p) for _, p in taken), h

    def ceiling(self, c, x, y):
        name = f"bright-{self.s}-{c}-{x}-{y}"
        frame, epoch = self.frames[self.s, c]
        columns = "source_id,ra,dec,pmra,pmdec,phot_g_mean_mag"
        run_queries(
            self.folder,
            [
                (name + "-count", cone_adql(frame, x, y, self.width, "COUNT(*) AS stars")),
                (name, cone_adql(frame, x, y, self.width, columns)),
            ],
        )
        return bright_census(frame, epoch, x, y, self.width, bright_rows(self.folder, name, name + "-count"))

    def walk(self, window, taken, ceiling):
        """Decide each ranked candidate in order; taken grows with each selected field and its two crops."""
        picked, notes = [], {}
        tag = f"selected-{self.s}"
        for _, c, x, y in window:
            if len(picked) == FIELDS:
                notes[c, x, y] = ("below-cut",)
                continue
            ok, h = self.clear(c, x, y, taken)
            if not ok:
                sources = {t for t, p in (*self.retained, *taken) if intersects(h, p)}
                notes[c, x, y] = ("sky-overlap", ",".join(sorted(sources)))
                continue
            crops = [q for q in grid(self.s) if q != (x, y) and self.clear(c, *q, taken)[0]]
            try:
                low, high = remote_crops((x, y), crops, self.width)
            except ValueError:
                notes[c, x, y] = ("no-bracket",)
                continue
            counts, bright = (None, None)
            if ceiling:
                counts, bright = self.ceiling(c, x, y)
                if not passes_ceiling(counts):
                    notes[c, x, y] = ("ceiling", counts, bright)
                    continue
            picked.append((c, x, y))
            taken.extend([(tag, h), (tag, self.hulls[(c, *low)]), (tag, self.hulls[(c, *high)])])
            notes[c, x, y] = ("selected", counts, bright, low, high)
        return picked, notes


def clear_of(item):
    h, retained = item
    return not any(intersects(h, p) for _, p in retained)


def walk_all(folder, drop_withheld=False):
    """Both walks over every sector in order; drop_withheld removes a withheld sector's hulls before the next."""
    if os.environ.get("GOROROBA_WORKERS") != "4":
        raise ValueError("run with GOROROBA_WORKERS=4 to bound archive concurrency")
    marker = folder / "validated"
    if not marker.is_file() or marker.read_text() != inputs_digest():
        raise ValueError("run validate on these inputs first")
    with (HERE / "gaia-fields.tsv").open() as f:
        originals = {int(r["sector"]): r for r in csv.DictReader(f, delimiter="\t") if r["reason"] == "original"}
    frames = {(s, c): read_frame(folder, s, c) for s in SECTORS for c in (1, 2, 3, 4)}
    retained = exclusions(folder)
    squares = sorted((s, c, x, y) for s in SECTORS for c in (1, 2, 3, 4) if c != TARGET_CCD[s] for x, y in grid(s))
    named = parallel.ordered_map(density_query, [(folder, *k) for k in squares])
    for s in SECTORS:
        o = originals[s]
        sky = vertices(frames[s, TARGET_CCD[s]][0], int(o["left"]), int(o["bottom"]), WIDTH[s])
        named.append((f"reference-{s}", count_adql(sky, (10, 18))))
    run_queries(folder, named)
    density = {k: stars(folder, "density-{}-{}-{}-{}".format(*k)) for k in squares}
    table, summary, sectors = [], [], {}
    chosen_hulls, plain_hulls = [], []
    for s in SECTORS:
        o = originals[s]
        ref = stars(folder, f"reference-{s}")
        sector = Sector(folder, s, frames, retained)
        ref_counts, ref_bright = sector.ceiling(TARGET_CCD[s], int(o["left"]), int(o["bottom"]))
        window = sorted(
            (Fraction(max(n, ref), min(n, ref)), c, x, y)
            for (t, c, x, y), n in density.items()
            if t == s and n > 0 and 2 * n >= ref and n <= 2 * ref
        )
        before = len(chosen_hulls)
        picked, notes = sector.walk(window, chosen_hulls, True)
        plain, plain_notes = sector.walk(window, plain_hulls, False)
        for rank, (_, c, x, y) in enumerate(window, 1):
            n = notes.get((c, x, y), ("unreached",))
            scored = n[0] in ("ceiling", "selected")
            counts = n[1] if scored else ["-"] * 6
            bright = n[2] if scored else "-"
            crops = (f"{n[3][0]}/{n[3][1]}", f"{n[4][0]}/{n[4][1]}") if n[0] == "selected" else ("-", "-")
            inside = density[s, c, x, y]
            table.append(
                (
                    s,
                    1,
                    c,
                    x,
                    y,
                    WIDTH[s],
                    inside,
                    ref,
                    f"{inside / ref:.6f}",
                    rank,
                    n[0],
                    plain_notes.get((c, x, y), ("unreached",))[0],
                    *counts,
                    bright,
                    ref_bright,
                    *crops,
                )
            )
        ratios = [density[s, c, x, y] / ref for c, x, y in picked]
        brights = [notes[k][2] / ref_bright for k in picked]
        verdict = "selected" if len(picked) == FIELDS else "withheld-incomplete"
        if verdict == "selected" and (np.median(ratios) < 0.75 or not 0.5 <= np.median(brights) <= 2):
            verdict = "withheld-balance"
        if drop_withheld and verdict != "selected":
            del chosen_hulls[before:]
        medians = (f"{np.median(ratios):.6f}", f"{np.median(brights):.6f}") if picked else ("-", "-")
        summary.append((s, ref, ref_bright, *ref_counts, len(window), len(picked), len(plain), *medians, verdict))
        sectors[s] = notes
    return table, summary, sectors


SUMMARY = (
    "sector",
    "reference",
    "reference_bright",
    "train",
    "check",
    "q0",
    "q1",
    "q2",
    "q3",
    "window",
    "selected",
    "selected_without_ceiling",
    "median_density_ratio",
    "median_bright_ratio",
    "verdict",
)
CANDIDATES = (
    "sector",
    "camera",
    "ccd",
    "left",
    "bottom",
    "width",
    "inside",
    "reference",
    "ratio",
    "rank",
    "decision",
    "decision_without_ceiling",
    "train",
    "check",
    "q0",
    "q1",
    "q2",
    "q3",
    "bright",
    "reference_bright",
    "crop_low",
    "crop_high",
)


def select(folder):
    table, summary, _ = walk_all(folder)
    with (folder / "summary.tsv").open("w") as f:
        for row in (SUMMARY, *summary):
            print(*row, sep="\t", file=f)
    for row in (CANDIDATES, *table):
        print(*row, sep="\t")


def audit(folder):
    """Name the exclusions behind each sky overlap, then replay with withheld sectors' hulls removed.

    Each overlap lists every source whose hull met the square at its turn: a retained grid projection or prior
    tile of a sector, or a field or crop selected before it. replay.tsv compares the replay's picks and verdicts.
    """
    table, summary, sectors = walk_all(folder)
    print("sector", "ccd", "left", "bottom", "sources", sep="\t")
    for s, notes in sectors.items():
        for (c, x, y), note in notes.items():
            if note[0] == "sky-overlap":
                print(s, c, x, y, note[1], sep="\t")
    replay_table, replay, _ = walk_all(folder, drop_withheld=True)
    with (folder / "replay.tsv").open("w") as f:
        print("sector", "verdict", "replay_verdict", "picks", "replay_picks", sep="\t", file=f)
        for a, b in zip(summary, replay, strict=True):
            picks = [
                ";".join("/".join(map(str, t[2:5])) for t in rows if t[0] == a[0] and t[10] == "selected")
                for rows in (table, replay_table)
            ]
            print(a[0], a[-1], b[-1], *picks, sep="\t", file=f)


def main():
    command, folder = sys.argv[1], Path(sys.argv[2])
    if command == "headers":
        headers(folder)
    elif command == "validate":
        sys.exit(0 if validate(folder) else 1)
    elif command == "select":
        select(folder)
    elif command == "audit":
        audit(folder)
    else:
        raise SystemExit("usage: remote_field_selection.py headers|validate|select|audit WORKDIR")


if __name__ == "__main__":
    main()
