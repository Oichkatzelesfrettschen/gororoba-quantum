"""ZTF difference images of the dates of TESS sector 59, stacked at the place of the sector 59 peak.

A body behind the peak has the motion of 2018 PO175 and stands at a fixed offset from it, so its place on any image of
these dates is known without an orbit. 2018 PO175 lies in the same images and is the control.

    place --calib CALIB --wide WIDE --out OUT    the sky offset of the peak from the track; place.json
    frames --out OUT --work WORK                 the images that hold the path; frames.csv
    fetch --out OUT --work WORK                  their difference images and PSFs; manifest.tsv
    null --out OUT --work WORK                   the largest S of the offset cells and of the control; cells.tsv
    inject --out OUT --work WORK --seed REF      planted bodies in the offset cells; injections.tsv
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
    tasks = [
        (
            work / "frames",
            r,
            centers[i],
            HALF,
            path.corner,
            [(centers[i] + drift(b, times[i]), b["r"]) for b in planted],
        )
        for i, r in enumerate(rows)
    ]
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
    """The largest S of each cell over place, east rate and bend at one north rate."""
    top, weight, times, points, vy = task
    dt = times - T0
    rates = RATE_STEP * np.arange(-round(RATE / RATE_STEP), round(RATE / RATE_STEP) + 1)
    bends = np.arange(-BEND, BEND + 0.1, BEND_STEP)
    x, y = points[..., 0].astype(int) + HALF, points[..., 1].astype(int) + HALF
    best = np.full(len(points), -np.inf)
    trial = np.zeros((len(points), 5))
    floor = 0.25 * float(np.median(weight[:, HALF - 60 : HALF + 61, HALF - 60 : HALF + 61], (1, 2)).sum())
    dy = np.rint(vy * dt).astype(int)
    for vx in rates:
        for bend in bends:
            dx = np.rint(vx * dt + bend * (dt / BEND_DAYS) ** 2).astype(int)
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


def scan(maps: tuple[np.ndarray, np.ndarray, np.ndarray], centers: list[Any]) -> tuple[np.ndarray, np.ndarray]:
    top, weight, times = maps
    points = np.stack([disc(c) for c in centers])
    rates = RATE_STEP * np.arange(-round(RATE / RATE_STEP), round(RATE / RATE_STEP) + 1)
    with ThreadPoolExecutor(6) as pool:
        found = list(pool.map(scan_row, [(top, weight, times, points, vy) for vy in rates]))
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
    script = "docs/evidence/tess-tglc-star-model/po175_ztf_sector59.py"
    record = {"seed": seed, "seed_source": qrng_seeds.seed_record(script, "--seed", "po175-ztf-sector59", source)}
    (out / "injections.json").write_text(json.dumps(record, indent=1) + "\n")


def target_cmd(out: Path, work: Path) -> None:
    for name in ("cells.tsv", "injections.tsv"):
        if not (out / name).exists():
            raise ValueError(f"{name} is written before the target cell is read")
    maps = night_maps(out, work, [])
    best, trial = scan(maps, [(0.0, 0.0)])
    record = {**entry("target", (0.0, 0.0), best[0], trial[0]), "halves": halves(maps, trial[0])}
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
    if control <= bar:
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
        "null_cells_at_or_above_target": int((null >= target["S"]).sum()),
        "tail_probability": p,
        "recovered": found,
        "verdict": verdict,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    stages = ("place", "frames", "fetch", "null", "inject", "target", "judge", "check")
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
    elif args.stage == "inject":
        inject_cmd(args.out, args.work, args.seed, args.seed_source)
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
