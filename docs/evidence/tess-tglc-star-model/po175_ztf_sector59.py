"""ZTF difference images of the dates of TESS sector 59, stacked at the place of the sector 59 peak.

A body behind the peak has the motion of 2018 PO175 and stands at a fixed offset from it, so its place on any image of
these dates is known without an orbit. 2018 PO175 lies in the same images and is the control.

    place --calib CALIB --wide WIDE --out OUT    the sky offset of the peak from the track; place.json
    frames --out OUT --work WORK                 the images that hold the path; frames.csv
    fetch --out OUT --work WORK                  their difference images and PSFs; manifest.tsv
    null --out OUT --work WORK                   the largest S of the offset cells and of the control; cells.tsv
    inject --out OUT --work WORK --seed REF      planted bodies in the offset cells; injections.tsv
    parallax --out OUT --work WORK --seed REF    planted bodies at the nearest and farthest distance; parallax.json
    distance --out OUT --work WORK --seed REF    the whole test searched over distance too; every-distance.json
    between --out OUT --work WORK --seed REF     parallax against Horizons, bodies between the trials; between.json
    target --out OUT --work WORK                 the target cell; target.json, once cells and injections are kept
    judge --out OUT                              verdict.json
    check --out OUT                              verdict.json from the retained tables
"""

import argparse
import csv
import io
import json
import sys
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(ROOT / "gororoba_quantum")]
import blind_s19_ccd3_ztf_stack as zs  # noqa: E402

import qrng_seeds  # noqa: E402

SCRIPT = "docs/evidence/tess-tglc-star-model/po175_ztf_sector59.py"
BODY = "2018 PO175"
T0 = 2923.2  # JD - 2457000, the middle of sector 59
START, STOP = 2900.0, 2947.0
RADIUS = 14.0  # arcsec: 0.66 TESS px, three times the error of a peak of z 4.5
CELL, CELLS = 72.0, 4
RATE, RATE_STEP = 2.9, 0.07  # arcsec per day on each axis, against the rate of the body
BEND, BEND_STEP = 8.0, 2.0  # arcsec at 24 days along right ascension, for another distance
BEND_DAYS = 24.0
HALF = int(CELL * CELLS + RADIUS + RATE * BEND_DAYS + BEND + 12)
MAGNITUDES = (21.3, 21.7, 22.1)
BODIES = 60
CONTROL_CLEAR = 60.0  # arcsec: offset cells this near the control or its image are left out
P_LIMIT = 1e-3
LEAST_COVERAGE = 0.8
PEAK_Z = 4.483
PARALLAX_R = 21.7
DISTANCES = 5  # trials between the ends, at most 1.1 arcsec apart
ZERO_POINT = 20.44  # TESS magnitude of 1 e-/s (TESS Instrument Handbook)
R_MINUS_T = (0.35, 0.75)  # distant bodies, neutral to very red
COLUMNS = "obsjd,field,ccdid,qid,filtercode,maglimit,seeing,infobits,filefracday,imgtypecode,exptime"


def ephemeris(work: Path) -> tuple[np.ndarray, np.ndarray]:
    """Astrometric place of the body from Palomar each 6 hours, JPL Horizons."""
    path = work / "palomar.json"
    if not path.exists():
        query = {
            "format": "json",
            "COMMAND": f"'DES={BODY};'",
            "OBJ_DATA": "NO",
            "MAKE_EPHEM": "YES",
            "EPHEM_TYPE": "OBSERVER",
            "CENTER": "'I41'",
            "START_TIME": f"'JD{2457000 + START - 1}'",
            "STOP_TIME": f"'JD{2457000 + STOP + 1}'",
            "STEP_SIZE": "'6h'",
            "QUANTITIES": "'1'",
            "ANG_FORMAT": "DEG",
            "CAL_FORMAT": "JD",
            "EXTRA_PREC": "YES",
            "CSV_FORMAT": "YES",
        }
        path.write_bytes(zs.get(f"{zs.HORIZONS}?{urllib.parse.urlencode(query)}"))
    body = json.loads(path.read_text())["result"].split("$$SOE")[1].split("$$EOE")[0]
    rows = [[v.strip() for v in r.split(",")] for r in body.strip().splitlines()]
    times = np.array([float(r[0]) - 2457000 for r in rows])
    places = np.array(
        [[float(v) for v in [c for c in r[1:] if c not in ("", "*", "m", "N", "A", "C")][:2]] for r in rows]
    )
    return times, places


class Path59:
    """The path of the body plus the offset of the peak, in one tangent plane (arcsec east and north)."""

    def __init__(self, out: Path, work: Path) -> None:
        from scipy.interpolate import CubicSpline

        self.offset = np.array(json.loads((out / "place.json").read_text())["offset_arcsec"])
        times, places = ephemeris(work)
        n = zs.unit(*places.T)
        line = CubicSpline(times, n)
        self.n0 = line(T0) / np.linalg.norm(line(T0))
        self.east, self.north = zs.basis(self.n0)
        depth = n @ self.n0
        plane = np.stack([n @ self.east / depth, n @ self.north / depth], -1) * zs.AS
        self.body = CubicSpline(times, plane)
        self.corner = (self.n0, self.east, self.north)

    def __call__(self, times: np.ndarray) -> np.ndarray:
        return np.asarray(self.body(times)) + self.offset

    def radec(self, xy: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        ra, dec = zs.plane_radec(self.corner, xy)
        return ra, dec


def place_cmd(calib: Path, wide: Path, out: Path) -> None:
    import po175_map_null as mn
    from blind_s19_cross_data import load_wcs

    strip = mn.load(calib, wide, "59-1-4")
    wcs = load_wcs(wide / "59-1-4")
    at = np.array([1.0, 4.0])
    steps = []
    for track in strip.track[:: max(1, len(strip.track) // 20)]:
        a, b = (zs.unit(*wcs.all_pix2world((track + d)[None], 0)[0]) for d in (np.zeros(2), at))
        east, north = zs.basis(a)
        steps.append([b @ east / (b @ a) * zs.AS, b @ north / (b @ a) * zs.AS])
    offsets = np.array(steps)
    out.mkdir(parents=True, exist_ok=True)
    record = {
        "peak_px": at.tolist(),
        "offset_arcsec": offsets.mean(0).round(2).tolist(),
        "spread_arcsec": np.ptp(offsets, axis=0).round(2).tolist(),
    }
    (out / "place.json").write_text(json.dumps(record, indent=1) + "\n")
    print(record)


def baseline(work: Path, times: np.ndarray) -> tuple[np.ndarray, float, float]:
    """TESS less Palomar in au (ICRF) at the times, and the distance and tangential speed of the body at T0."""

    def vectors(command: str, center: str, name: str) -> tuple[np.ndarray, np.ndarray]:
        path = work / f"{name}.json"
        if not path.exists():
            query = {
                "format": "json",
                "COMMAND": f"'{command}'",
                "OBJ_DATA": "NO",
                "MAKE_EPHEM": "YES",
                "EPHEM_TYPE": "VECTORS",
                "CENTER": f"'{center}'",
                "REF_PLANE": "FRAME",
                "VEC_TABLE": "2",
                "OUT_UNITS": "AU-D",
                "CSV_FORMAT": "YES",
                "START_TIME": f"'JD{2457000 + START - 1}'",
                "STOP_TIME": f"'JD{2457000 + STOP + 1}'",
                "STEP_SIZE": "'1h'",
            }
            path.write_bytes(zs.get(f"{zs.HORIZONS}?{urllib.parse.urlencode(query)}"))
        body = json.loads(path.read_text())["result"].split("$$SOE")[1].split("$$EOE")[0]
        rows = [r.split(",") for r in body.strip().splitlines()]
        return np.array([float(r[0]) - 2457000 for r in rows]), np.array([[float(v) for v in r[2:8]] for r in rows])

    at, tess = vectors("-95", "I41@399", "tess-from-palomar")
    when, body = vectors(f"DES={BODY};", "500@10", "body-from-sun")
    _, sight = vectors(f"DES={BODY};", "I41@399", "body-from-palomar")
    k = int(np.argmin(np.abs(when - T0)))
    line = sight[k, :3] / np.linalg.norm(sight[k, :3])
    speed = body[k, 3:] - (body[k, 3:] @ line) * line
    apart = np.stack([np.interp(times, at, tess[:, c]) for c in range(3)], -1)
    return apart, float(np.linalg.norm(sight[k, :3])), float(np.linalg.norm(speed))


def load_frames(out: Path) -> list[dict[str, str]]:
    with (out / "frames.csv").open() as f:
        return list(csv.DictReader(f))


def frames_cmd(out: Path, work: Path) -> None:
    path = Path59(out, work)
    rows: list[dict[str, Any]] = []
    seen = set()
    for center in np.arange(START + 5, STOP + 5, 10.0):
        ra, dec = path.radec(path(np.array([center])))
        where = f"obsjd>={2457000 + center - 5} AND obsjd<{2457000 + min(center + 5, STOP)}"
        query = {"POS": f"{ra[0]:.6f},{dec[0]:.6f}", "SIZE": "0.6", "WHERE": where, "ct": "csv"}
        query["COLUMNS"] = f"{COLUMNS},{zs.CORNERS}"
        body = zs.get(f"{zs.IRSA}search/ztf/products/sci?{urllib.parse.urlencode(query)}").decode()
        for r in csv.DictReader(io.StringIO(body)):
            key = (r["filefracday"], r["ccdid"], r["qid"])
            if key in seen or int(r["infobits"]) >= zs.USABLE or r["filtercode"] not in ("zg", "zr"):
                continue
            seen.add(key)
            time = float(r["obsjd"]) - 2457000.0 + 0.5 * float(r["exptime"]) / 86400.0
            a, d = path.radec(path(np.array([time])))
            if zs.inside(float(a[0]), float(d[0]), r):
                rows.append({**r, "btjd": f"{time:.6f}"})
    rows.sort(key=lambda r: (float(r["btjd"]), r["field"], r["ccdid"], r["qid"]))
    with (out / "frames.csv").open("w", newline="") as f:
        table = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        table.writeheader()
        table.writerows(rows)
    print("images", len(rows), "nights", len(zs.nights_of(rows)))


def fetch_cmd(out: Path, work: Path) -> None:
    store = work / "frames"
    store.mkdir(parents=True, exist_ok=True)
    tasks = [(folder + n, store / n) for folder, both in map(zs.names, load_frames(out)) for n in both]
    with ThreadPoolExecutor(3) as pool:
        done = list(pool.map(zs.fetch_one, tasks))
    lines = ["url\tbytes\tsha256"] + ["\t".join(str(v) for v in d) for d in done]
    (out / "manifest.tsv").write_text("\n".join(lines) + "\n")
    print("files", len(done), "absent", sum(d[1] is None for d in done), "bytes", sum(d[1] or 0 for d in done))


def night_maps(out: Path, work: Path, planted: list[Any]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Numerator, weight and time of each night on a 1 arcsec grid that moves with the path."""
    import parallel

    path = Path59(out, work)
    rows = load_frames(out)
    times = np.array([float(r["btjd"]) for r in rows])
    centers = path(times)
    shift = {b["au"]: parallax(path, work, times, b["au"]) for b in planted if "au" in b}
    still = np.zeros((len(times), 2))
    tasks = []
    for i, r in enumerate(rows):
        moved = [centers[i] + drift(b, times[i]) + shift.get(b.get("au", 0.0), still)[i] for b in planted]
        bodies = [(place, b["r"]) for place, b in zip(moved, planted, strict=True)]
        tasks.append((work / "frames", r, centers[i], HALF, path.corner, bodies))
    maps = list(parallel.ordered_map(zs.frame_maps, tasks, min_items=2))
    tops, weights, middles = [], [], []
    for group in zs.nights_of(rows):
        have = [i for i in group if maps[i] is not None and maps[i][2] > 0]
        if not have:
            continue
        top, weight = (sum(maps[i][k] for i in have) for k in (0, 1))
        # The images of a night share one reference image, whose noise does not fall with their number.
        excess = max(zs.spread_of(top, weight), 1.0) ** 2
        tops.append(top / excess)
        weights.append(weight / excess)
        w = np.array([maps[i][2] for i in have])
        middles.append(float((w * times[have]).sum() / w.sum()))
    return np.stack(tops), np.stack(weights), np.array(middles)


def parallax(path: Path59, work: Path, times: np.ndarray, au: float) -> np.ndarray:
    """Arcsec from the path of a body at this distance that TESS sees on the path of the peak: Palomar sees it moved by
    the baseline over its distance, and the path holds the same shift for the distance of 2018 PO175."""
    apart, distance, _ = baseline(work, times)
    across = np.stack([apart @ path.east, apart @ path.north], -1)
    return np.asarray(across * (1.0 / au - 1.0 / distance) * zs.AS)


def drift(body: dict[str, float], times: Any) -> np.ndarray:
    """Place against the path: offset, rate and bend."""
    dt = np.asarray(times) - T0
    bend = body["bend"] * (dt / BEND_DAYS) ** 2
    return np.stack([body["x"] + body["vx"] * dt + bend, body["y"] + body["vy"] * dt], -1)


def cells(offset: np.ndarray) -> list[tuple[float, float]]:
    """The home cell, then the offset cells clear of the control."""
    ticks = CELL * np.arange(-CELLS, CELLS + 1)
    away = [(float(x), float(y)) for y in ticks for x in ticks if (x, y) != (0.0, 0.0)]
    return [(0.0, 0.0), *(c for c in away if np.hypot(c[0] + offset[0], c[1] + offset[1]) > CONTROL_CLEAR)]


def disc(center: Any) -> np.ndarray:
    axis = np.arange(-np.ceil(RADIUS), np.ceil(RADIUS) + 1)
    x, y = np.meshgrid(axis, axis)
    keep = np.hypot(x, y) <= RADIUS
    return np.stack([x[keep], y[keep]], -1) + np.rint(np.asarray(center))


def scan_row(task: Any) -> tuple[np.ndarray, np.ndarray]:
    """The largest S of each cell over place, east rate and bend at one north rate.  sway is the parallax of a trial
    distance on each night."""
    top, weight, times, points, vy, sway = task
    dt = times - T0
    rates = RATE_STEP * np.arange(-round(RATE / RATE_STEP), round(RATE / RATE_STEP) + 1)
    bends = np.arange(-BEND, BEND + 0.1, BEND_STEP)
    x, y = points[..., 0].astype(int) + HALF, points[..., 1].astype(int) + HALF
    best = np.full(len(points), -np.inf)
    trial = np.zeros((len(points), 5))
    floor = 0.25 * float(np.median(weight[:, HALF - 60 : HALF + 61, HALF - 60 : HALF + 61], (1, 2)).sum())
    dy = np.rint(vy * dt + sway[:, 1]).astype(int)
    for vx in rates:
        for bend in bends:
            dx = np.rint(vx * dt + bend * (dt / BEND_DAYS) ** 2 + sway[:, 0]).astype(int)
            a = np.zeros(x.shape, np.float32)
            b = np.zeros(x.shape, np.float32)
            for k in range(len(times)):
                a += top[k][y + dy[k], x + dx[k]]
                b += weight[k][y + dy[k], x + dx[k]]
            s = np.where(b > floor, a / np.sqrt(np.maximum(b, 1e-30)), -np.inf)
            at = s.argmax(1)
            value = s[np.arange(len(s)), at]
            for c in np.flatnonzero(value > best):
                best[c] = value[c]
                trial[c] = [*points[c, at[c]], vx, vy, bend]
    return best, trial


def scan(
    maps: tuple[np.ndarray, np.ndarray, np.ndarray], centers: list[Any], sway: np.ndarray | None = None
) -> tuple[np.ndarray, np.ndarray]:
    top, weight, times = maps
    points = np.stack([disc(c) for c in centers])
    still = np.zeros((len(times), 2)) if sway is None else sway
    rates = RATE_STEP * np.arange(-round(RATE / RATE_STEP), round(RATE / RATE_STEP) + 1)
    with ThreadPoolExecutor(6) as pool:
        found = list(pool.map(scan_row, [(top, weight, times, points, vy, still) for vy in rates]))
    best = np.stack([f[0] for f in found])
    at = best.argmax(0)
    return best.max(0), np.stack([found[i][1][c] for c, i in enumerate(at)])


def halves(maps: tuple[np.ndarray, np.ndarray, np.ndarray], trial: np.ndarray) -> list[float]:
    top, weight, times = maps
    body = dict(zip(("x", "y", "vx", "vy", "bend"), trial, strict=True))
    place = np.rint(drift(body, times)).astype(int) + HALF
    a = np.array([top[k][p[1], p[0]] for k, p in enumerate(place)])
    b = np.array([weight[k][p[1], p[0]] for k, p in enumerate(place)])
    return [float(a[s].sum() / np.sqrt(max(b[s].sum(), 1e-30))) for s in (times < T0, times >= T0)]


def coverage(maps: tuple[np.ndarray, np.ndarray, np.ndarray], centers: list[Any]) -> np.ndarray:
    """The share of the places and nights of each cell, over the searched disc, that carry weight."""
    points = np.stack([disc(c) for c in centers]).astype(int) + HALF
    return np.asarray((maps[1][:, points[..., 1], points[..., 0]] > 0).mean((0, 2)))


def write_table(path: Path, rows: list[dict[str, Any]]) -> None:
    with path.open("w", newline="") as f:
        table = csv.DictWriter(f, list(rows[0]), delimiter="\t", lineterminator="\n")
        table.writeheader()
        table.writerows(rows)


def read_table(path: Path) -> list[dict[str, Any]]:
    with path.open() as f:
        return [
            {k: v if k in ("cell", "seed_source") else float(v) for k, v in r.items()}
            for r in csv.DictReader(f, delimiter="\t")
        ]


def entry(name: str, center: Any, s: float, trial: np.ndarray) -> dict[str, Any]:
    keys = ("x", "y", "vx", "vy", "bend")
    found = {k: round(float(v), 3) for k, v in zip(keys, trial, strict=True)}
    return {"cell": name, "cx": round(center[0], 2), "cy": round(center[1], 2), "S": round(float(s), 4), **found}


def null_cmd(out: Path, work: Path) -> None:
    if not (out / "manifest.tsv").exists():
        raise ValueError("the fetch has not ended, so images may be missing")
    if "\tabsent" in (out / "manifest.tsv").read_text():
        raise ValueError("the archive lacks an image of the list")
    offset = Path59(out, work).offset
    maps = night_maps(out, work, [])
    away = cells(offset)[1:]
    centers = [*away, tuple(-offset)]
    best, trial = scan(maps, centers)
    names = ["offset"] * len(away) + ["control"]
    write_table(out / "cells.tsv", [entry(*row) for row in zip(names, centers, best, trial, strict=True)])
    ends = halves(maps, trial[-1])
    depth = float(np.median(maps[1][:, HALF - 60 : HALF + 61, HALF - 60 : HALF + 61].sum(0)))
    record = {
        "nights": len(maps[2]),
        "expected_S": {str(m): float(np.sqrt(depth) * 10 ** (-0.4 * (m - 22.5))) for m in MAGNITUDES},
        "control_halves": ends,
    }
    (out / "depth.json").write_text(json.dumps(record, indent=1) + "\n")
    null = best[:-1]
    print(record, "null", len(null), np.quantile(null, [0.25, 0.5, 0.75, 1.0]).round(2), "control", best[-1])


def planted_bodies(seed: int, index: int, offset: np.ndarray) -> list[dict[str, float]]:
    """One body in each of BODIES offset cells, with a rate and bend inside the searched ranges."""
    rng = np.random.default_rng([seed, index])
    away = cells(offset)[1:]
    out = []
    for k in rng.permutation(len(away))[:BODIES]:
        while np.hypot(*(place := rng.uniform(-RADIUS, RADIUS, 2))) > RADIUS:
            pass
        vx, vy = rng.uniform(-RATE, RATE, 2)
        body = {"x": away[k][0] + place[0], "y": away[k][1] + place[1], "vx": vx, "vy": vy}
        out.append(
            {**body, "bend": rng.uniform(-BEND, BEND), "r": MAGNITUDES[index], "cx": away[k][0], "cy": away[k][1]}
        )
    return out


def inject_cmd(out: Path, work: Path, seed: int, source: str) -> None:
    offset = Path59(out, work).offset
    rows = []
    for index in range(len(MAGNITUDES)):
        planted = planted_bodies(seed, index, offset)
        maps = night_maps(out, work, planted)
        best, _ = scan(maps, [(b["cx"], b["cy"]) for b in planted])
        rows += [{k: round(v, 4) for k, v in {**b, "S": float(s)}.items()} for b, s in zip(planted, best, strict=True)]
        print(MAGNITUDES[index], np.quantile(best, [0.05, 0.5, 0.95]).round(2), flush=True)
    write_table(out / "injections.tsv", rows)
    record = {"seed": seed, "seed_source": qrng_seeds.seed_record(SCRIPT, "--seed", "po175-ztf-sector59", source)}
    (out / "injections.json").write_text(json.dumps(record, indent=1) + "\n")


def bound_distances(work: Path) -> tuple[float, float]:
    """The nearest and farthest distance at which a bound body can show the motion of 2018 PO175 near opposition.

    The motion on the sky is the Earth's speed less the body's over the distance, along one line.  The body's speed
    runs from the escape speed with the Earth to the escape speed against it."""
    _, distance, speed = baseline(work, np.array([T0]))
    earth = 0.0172021
    motion = (earth - speed) / distance
    found = [d for d in np.arange(10.0, 200.0, 0.1) if abs(earth - motion * d) <= earth * np.sqrt(2.0 / (d + 1.0))]
    return round(float(min(found)), 1), round(float(max(found)), 1)


def parallax_cmd(out: Path, work: Path, seed: int, source: str) -> None:
    path = Path59(out, work)
    times = np.array([float(r["btjd"]) for r in load_frames(out)])
    ends = bound_distances(work)
    planted = planted_bodies(seed, MAGNITUDES.index(PARALLAX_R), path.offset)
    for k, body in enumerate(planted):
        body["au"] = ends[k % 2]
    best, _ = scan(night_maps(out, work, planted), [(b["cx"], b["cy"]) for b in planted])
    bar = max(r["S"] for r in read_table(out / "cells.tsv") if r["cell"] == "offset")
    by_distance = {}
    for au in ends:
        read = [float(s) for b, s in zip(planted, best, strict=True) if b["au"] == au]
        by_distance[f"{au:.1f}"] = {
            "largest_shift_arcsec": float(np.hypot(*parallax(path, work, times, au).T).max()),
            "planted": len(read),
            "above_the_bar": sum(s > bar for s in read),
            "median_S": float(np.median(read)),
        }
    record = {
        "seed": seed,
        "seed_source": qrng_seeds.seed_record(SCRIPT, "--seed", "po175-ztf-parallax", source),
        "r": PARALLAX_R,
        "distance_of_2018_PO175_au": baseline(work, np.array([T0]))[1],
        "by_distance_au": by_distance,
    }
    (out / "parallax.json").write_text(json.dumps(record, indent=1) + "\n")
    print(json.dumps(record, indent=1))


def every_distance(out: Path, work: Path, maps: Any, centers: list[Any]) -> tuple[np.ndarray, np.ndarray]:
    """The largest S of each cell over the trial distances too, and the distance that gives it."""
    path = Path59(out, work)
    near, far = bound_distances(work)
    trials = 1.0 / np.linspace(1.0 / near, 1.0 / far, DISTANCES)
    read = np.stack([scan(maps, centers, parallax(path, work, maps[2], float(au)))[0] for au in trials])
    return read.max(0), trials[read.argmax(0)]


def distance_cmd(out: Path, work: Path, seed: int, source: str) -> None:
    """The null, the control, the planted bodies and then the target, searched over place, motion and distance."""
    offset = Path59(out, work).offset
    away = cells(offset)[1:]
    bare = night_maps(out, work, [])
    null, _ = every_distance(out, work, bare, [*away, tuple(-offset)])
    bar = float(null[:-1].max())
    ends = bound_distances(work)
    planted_at = {}
    for r in (PARALLAX_R, MAGNITUDES[0]):
        planted = planted_bodies(seed, MAGNITUDES.index(r), offset)
        for k, body in enumerate(planted):
            body["au"] = ends[k % 2]
        read, _ = every_distance(out, work, night_maps(out, work, planted), [(b["cx"], b["cy"]) for b in planted])
        planted_at[f"{r}"] = {
            f"{au:.1f}": {
                "planted": sum(b["au"] == au for b in planted),
                "above_the_bar": sum(bool(s > bar) for b, s in zip(planted, read, strict=True) if b["au"] == au),
                "median_S": float(np.median([s for b, s in zip(planted, read, strict=True) if b["au"] == au])),
            }
            for au in ends
        }
    found, au = every_distance(out, work, bare, [(0.0, 0.0)])
    record = {
        "seed": seed,
        "seed_source": qrng_seeds.seed_record(SCRIPT, "--seed", "po175-ztf-parallax", source),
        "trial_distances": DISTANCES,
        "ends_au": list(ends),
        "null_quartiles": np.quantile(null[:-1], [0.25, 0.5, 0.75]).tolist(),
        "bar": bar,
        "control": float(null[-1]),
        "planted": planted_at,
        "target": {"S": float(found[0]), "au": float(au[0]), "cells_at_or_above": int((null[:-1] >= found[0]).sum())},
    }
    (out / "every-distance.json").write_text(json.dumps(record, indent=1) + "\n")
    print(json.dumps(record, indent=1))


def between_cmd(out: Path, work: Path, seed: int, source: str) -> None:
    """The sign and scale of the parallax against places Horizons gives from TESS and from Palomar, and planted bodies
    halfway between the trial distances, where the search over distance is weakest."""
    path = Path59(out, work)
    seen = []
    for center, name in (("500@-95", "seen-from-tess"), ("I41@399", "seen-from-palomar")):
        store = work / f"{name}.json"
        if not store.exists():
            query = {
                "format": "json",
                "COMMAND": f"'DES={BODY};'",
                "OBJ_DATA": "NO",
                "MAKE_EPHEM": "YES",
                "EPHEM_TYPE": "OBSERVER",
                "CENTER": f"'{center}'",
                "QUANTITIES": "'1'",
                "ANG_FORMAT": "DEG",
                "EXTRA_PREC": "YES",
                "CSV_FORMAT": "YES",
                "CAL_FORMAT": "JD",
                "TIME_TYPE": "TT",
                "START_TIME": f"'JD{2457000 + START}'",
                "STOP_TIME": f"'JD{2457000 + STOP}'",
                "STEP_SIZE": "'12h'",
            }
            store.write_bytes(zs.get(f"{zs.HORIZONS}?{urllib.parse.urlencode(query)}"))
        table = json.loads(store.read_text())["result"].split("$$SOE")[1].split("$$EOE")[0]
        cells_of = [[c.strip() for c in line.split(",")] for line in table.strip().splitlines()]
        n = zs.unit(*np.array([[float(c[3]), float(c[4])] for c in cells_of]).T)
        depth = n @ path.n0
        seen.append(np.stack([n @ path.east / depth, n @ path.north / depth], -1) * zs.AS)
    times = np.array([float(c[0]) - 2457000 for c in cells_of])
    apart, distance, _ = baseline(work, times)
    ours = np.stack([apart @ path.east, apart @ path.north], -1) / distance * zs.AS
    theirs = seen[1] - seen[0]
    near, far = bound_distances(work)
    trials = np.linspace(1.0 / near, 1.0 / far, DISTANCES)
    middles = [round(float(v), 1) for v in 2.0 / (trials[1:] + trials[:-1])]
    planted = planted_bodies(seed, MAGNITUDES.index(PARALLAX_R), path.offset)
    for k, body in enumerate(planted):
        body["au"] = middles[k % len(middles)]
    read, _ = every_distance(out, work, night_maps(out, work, planted), [(b["cx"], b["cy"]) for b in planted])
    bar = float(json.loads((out / "every-distance.json").read_text())["bar"])
    record = {
        "seed": seed,
        "seed_source": qrng_seeds.seed_record(SCRIPT, "--seed", "po175-ztf-between", source),
        "anchor": {
            "epochs": len(times),
            "largest_shift_arcsec": float(np.hypot(*theirs.T).max()),
            "largest_difference_arcsec": float(np.hypot(*(ours - theirs).T).max()),
        },
        "r": PARALLAX_R,
        "between_the_trials": {
            f"{au:.1f}": {
                "planted": sum(b["au"] == au for b in planted),
                "above_the_bar": sum(bool(s > bar) for b, s in zip(planted, read, strict=True) if b["au"] == au),
            }
            for au in middles
        },
    }
    (out / "between.json").write_text(json.dumps(record, indent=1) + "\n")
    print(json.dumps(record, indent=1))


def brightness() -> dict[str, Any]:
    """r of a body that makes the peak, from the plants that reach its height and the light the plants leave out."""
    import gzip

    records = HERE / "blind-s19-ccd3"
    with gzip.open(records / "po175-peak-controls/plants.tsv.gz", "rt", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    before = {(r["cx"], r["cy"], r["side"]): float(r["z"]) for r in rows if r["cause"] == "none"}
    pairs = [(before[r["cx"], r["cy"], r["side"]], float(r["flux"])) for r in rows if r["cause"] == "moving"]
    start, flux_needed = np.array(pairs).T
    flux = float(np.polyfit(start, flux_needed, 1)[1])
    core = float(json.loads((records / "po175-peak-shape/star-blur.json").read_text())["light_in_core"])
    bright, faint = (ZERO_POINT - 2.5 * float(np.log10(f)) for f in (flux / core, flux))
    low = 2.5 * float(np.log10(PEAK_Z / (PEAK_Z - 2.0)))
    limits = [bright + R_MINUS_T[0], faint + R_MINUS_T[1]]
    record: dict[str, Any] = {
        "flux_on_a_site_of_zero_score": flux,
        "light_in_the_core_of_a_star": core,
        "tess_magnitude": [bright, faint],
        "r": limits,
        "r_at_two_standard_errors_less": [v + low for v in limits],
    }
    return {k: np.round(v, 4).tolist() for k, v in record.items()}


def target_cmd(out: Path, work: Path) -> None:
    for name in ("cells.tsv", "injections.tsv"):
        if not (out / name).exists():
            raise ValueError(f"{name} is written before the target cell is read")
    maps = night_maps(out, work, [])
    best, trial = scan(maps, [(0.0, 0.0)])
    record = {**entry("target", (0.0, 0.0), best[0], trial[0]), "halves": halves(maps, trial[0])}
    record["coverage"] = float(coverage(maps, [(0.0, 0.0)])[0])
    record["coverage_of_offset_cells"] = float(np.median(coverage(maps, cells(Path59(out, work).offset)[1:])))
    (out / "target.json").write_text(json.dumps(record, indent=1) + "\n")
    print(record)


def judge(out: Path) -> dict[str, Any]:
    table = read_table(out / "cells.tsv")
    null = np.array([r["S"] for r in table if r["cell"] == "offset"])
    control = next(r["S"] for r in table if r["cell"] == "control")
    planted = read_table(out / "injections.tsv")
    target = json.loads((out / "target.json").read_text())
    bar = float(null.max())
    found = {str(m): float(np.mean([r["S"] > bar for r in planted if r["r"] == m])) for m in MAGNITUDES}
    deep = [m for m in MAGNITUDES if found[str(m)] >= 0.95]
    p = min(zs.tail_probability(null, target["S"]), 1.0)  # the fitted tail starts at the median
    if not np.isfinite([target["S"], control, *null]).all() or target["coverage"] < LEAST_COVERAGE:
        verdict = "no reading: a cell is not covered"
    elif control <= bar:
        verdict = "no reading: the control is missed"
    elif target["S"] > bar and p <= P_LIMIT and min(target["halves"]) >= 2.5:
        verdict = "a body"
    elif target["S"] > bar:
        verdict = "follow-up"
    else:
        verdict = f"no body to r {max(deep)}" if deep else "no reading: too shallow"
    return {
        "null_cells": len(null),
        "null_quartiles": np.quantile(null, [0.25, 0.5, 0.75]).tolist(),
        "bar": bar,
        "control": control,
        "target": target["S"],
        "target_coverage": target["coverage"],
        "null_cells_at_or_above_target": int((null >= target["S"]).sum()),
        "tail_probability": p,
        "recovered": found,
        "verdict": verdict,
        "brightness_of_the_peak": brightness(),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    stages = (
        "place",
        "frames",
        "fetch",
        "null",
        "inject",
        "parallax",
        "distance",
        "between",
        "target",
        "judge",
        "check",
    )
    parser.add_argument("stage", choices=stages)
    parser.add_argument("--out", type=Path, required=True)
    for name in ("--work", "--calib", "--wide"):
        parser.add_argument(name, type=Path)
    qrng_seeds.add_seed_argument(parser, "--seed", help="qrng:<draw>#<index>, for inject")
    args = parser.parse_args()
    if args.stage == "place":
        place_cmd(args.calib, args.wide, args.out)
    elif args.stage in ("frames", "fetch", "null", "target"):
        {"frames": frames_cmd, "fetch": fetch_cmd, "null": null_cmd, "target": target_cmd}[args.stage](
            args.out, args.work
        )
    elif args.stage in ("inject", "parallax", "distance", "between"):
        runs = {"inject": inject_cmd, "parallax": parallax_cmd, "distance": distance_cmd, "between": between_cmd}
        runs[args.stage](args.out, args.work, args.seed, args.seed_source)
    else:
        found = judge(args.out)
        stored = args.out / "verdict.json"
        if args.stage == "judge":
            stored.write_text(json.dumps(found, indent=1) + "\n")
            print(json.dumps(found, indent=1))
        elif json.dumps(found, indent=1) + "\n" != stored.read_text():
            raise SystemExit("verdict.json differs from the tables")
        else:
            print("check passed")


if __name__ == "__main__":
    main()
