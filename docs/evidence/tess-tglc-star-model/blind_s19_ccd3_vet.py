#!/usr/bin/env python3
"""In-sector vetting of the CCD 3 core 5,7 peak (PREDICTIONS-blind-s19-ccd3-candidate-vetting.md).

Usage (from this directory):
  python blind_s19_ccd3_vet.py score BINNED OUT DEST [--limit=N]
  python blind_s19_ccd3_vet.py known DEST [--sb-ident FILE] [--closing DATE]

score runs the work list of blind_s19_ccd3_shape.py under the V4 background (every admitted V4 forward peak, every
grid7 injection, the rank-1 reversed snr peak of each core) and writes segments.tsv: for each track its robust score and
the six segment scores of the rule of PREDICTIONS-blind-s19-ccd-stage3-vetting.md, three per TESS orbit, from the score
images that search_core builds. For the forward peak at core 5,7 it also writes controls.tsv (the same quantities on
eight tracks of the same velocity whose origins sit 10 px away, and the stationary-pixel score at the six segment
midpoint pixels with the 99th percentile of that score over the core), track.tsv (BTJD, RA and Dec of the track at
the first bin, the six segment midpoint bins and the last bin) and track-bins.tsv (every bin: BTJD, one-based pixel,
RA and Dec, the score u, the weight W, the per-bin score u / sqrt(kappa W) and the stationary score at that pixel).
--limit=N runs the first N tasks, for timing; it writes nothing a record cites.

known asks JPL sb_ident (geocentric, asteroids and comets, every rate, V to 24, half-widths of 0.25 degree) at each
epoch of track.tsv and writes known.tsv: every body returned, its separation from the track at that epoch and its rate
over the track's rate, and sb-ident.json.gz with the answers. Each body within 120 arcsec of the track at an epoch
gets JPL Horizons positions seen from TESS (500@-95) at the bins of track-bins.tsv within one day of that epoch, and
crossings.tsv records each such bin: the separation from the track in pixels and whether the bin carries weight at the
track pixel; horizons.json.gz holds the answers. --sb-ident reads the sb_ident and Horizons answers from files in place
of the network (the Horizons file beside it, horizons.json.gz). The probe takes no random input.

A peak is closed only on answers no older than the day it is closed: JPL did not list 2018 PO175 on 2026-12-21, when
this peak was vetted, and did five days later. --closing DATE (YYYY-MM-DD, UTC) states that day; known then stops unless
every answer carries the day it was asked on and none is older. Answers asked by this script carry it.
"""

from __future__ import annotations

import datetime
import gzip
import json
import math
import re
import resource
import sys
import time
import urllib.parse
from pathlib import Path
from typing import Any

import blind_s19_ccd3_shape as shape3
import numpy as np
from astropy.io import fits
from astropy.time import Time

b = shape3.b
shp = shape3.shp
parallel = shape3.parallel
HERE = Path(__file__).resolve().parent
VARIANT = "V4"
TARGET = (5, 7, 1433, 1998)
OFFSET_PX = 10
OFFSETS = tuple(
    (dx, dy) for dx in (-OFFSET_PX, 0, OFFSET_PX) for dy in (-OFFSET_PX, 0, OFFSET_PX) if (dx, dy) != (0, 0)
)
HALF_WIDTH_DEG = 0.25
KINDS = ("a", "c")
NEAR_ARCSEC = 120.0
HORIZONS = "https://ssd.jpl.nasa.gov/api/horizons.api"
HEADER = (
    "group\tcore\tcube\tcolumn\trow\tdistance_au\tpeak_score\tfactor\trecovered_shell\trobust\t"
    + "\t".join(f"segment{k}" for k in range(1, 7))
    + "\tpositive\tlargest_share\tconsistent\n"
)
Task = tuple[Any, ...]


def segment_edges(times: np.ndarray) -> list[tuple[int, int]]:
    """Six bin ranges, three per TESS orbit split at the largest gap, of near-equal bin count."""
    split = int(np.argmax(np.diff(times))) + 1
    ranges = []
    for lo, hi in ((0, split), (split, len(times))):
        edges = np.linspace(lo, hi, 4).round().astype(int)
        ranges += [(int(a), int(c)) for a, c in zip(edges[:-1], edges[1:], strict=True)]
    return ranges


def segment_scores(
    u: np.ndarray, w: np.ndarray, xs: np.ndarray, ys: np.ndarray, ranges: list[tuple[int, int]], kappa: float
) -> tuple[float, np.ndarray]:
    """Robust score and six segment scores sum u / sqrt(kappa sum W) along the pixels (xs[t], ys[t])."""
    t = np.flatnonzero((xs >= 0) & (xs < u.shape[2]) & (ys >= 0) & (ys < u.shape[1]))
    uu, ww = np.nan_to_num(u[t, ys[t], xs[t]]), np.nan_to_num(w[t, ys[t], xs[t]])
    ok = ww > 0
    segments = np.full(len(ranges), np.nan)
    for k, (a, c) in enumerate(ranges):
        m = ok & (t >= a) & (t < c)
        if ww[m].sum() > 0:
            segments[k] = uu[m].sum() / np.sqrt(kappa * ww[m].sum())
    robust = uu[ok].sum() / np.sqrt(kappa * ww[ok].sum()) if ww[ok].sum() > 0 else np.nan
    return float(robust), segments


def verdict(segments: np.ndarray) -> tuple[int, float, bool]:
    """Positive segments, the largest positive share and the registered rule (at least 5 of 6, share at most 0.40)."""
    positive = np.clip(np.nan_to_num(segments), 0, None)
    share = float(positive.max() / positive.sum()) if positive.sum() > 0 else float("nan")
    count = int(np.sum(segments > 0))
    return count, share, bool(count >= 5 and share <= 0.40)


def stationary_scores(u: np.ndarray, w: np.ndarray, kappa: float) -> np.ndarray:
    """Score of a stationary source at every pixel: sum over bins of u / sqrt(kappa sum W)."""
    uu, ww = np.nan_to_num(u), np.nan_to_num(w)
    total = ww.sum(axis=0)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(total > 0, uu.sum(axis=0) / np.sqrt(kappa * total), np.nan)


def run_task(task: Task) -> tuple[list[tuple[Any, ...]], dict[str, Any] | None, float, int]:
    """One core and cube direction under V4: the background and score images once, then every track of the task."""
    started = time.time()
    binned, out, variant, kind, i, j, items = task
    b.set_ccd(3)
    binned, out = Path(binned), Path(out)
    record = json.loads((binned / "bins.json").read_text())
    (c0, c1), (r0, r1) = record["columns"], record["rows"]
    cx0, cy0, sx0, sx1, sy0, sy1 = b.core_geometry(i, j, c1 - c0 + 1, r1 - r0 + 1)
    times = np.load(binned / "time.npy")
    cube = np.array(np.load(out / "mosaic.npy", mmap_mode="r")[:, sy0:sy1, sx0:sx1], dtype=np.float64)
    frame = b.frame_wcs(fits.Header.fromstring((binned / "wcs.txt").read_text()))
    wcs = frame.slice((slice(sy0 + r0 - 1, sy1 + r0 - 1), slice(sx0 + c0 - 1, sx1 + c0 - 1)))
    centre = np.array([cx0 - sx0 + (b.CORE - 1) / 2, cy0 - sy0 + (b.CORE - 1) / 2])
    n0 = b._unit(*wcs.all_pix2world(centre[None, :], 0)[0])
    t0 = 0.5 * (times[0] + times[-1])
    core_raw = np.array([cx0 + c0 + (b.CORE - 1) / 2, cy0 + r0 + (b.CORE - 1) / 2])
    tile = min(b._tiles(out), key=lambda t: np.hypot(t["left"] + 69.5 - core_raw[0], t["bottom"] + 69.5 - core_raw[1]))
    grid = np.load(out / "grids.npy")[tile["k"]]
    tess = b.s19.tess_positions(out, b.SECTOR, times)
    tess0 = b.s19.tess_positions(out, b.SECTOR, np.array([t0]))[0]
    if kind == "grid7":
        per_flux = 1.0 / float(b.centre_kernel(grid).sum())
        for col, row, factor, delta in b.grid7_injections(c0, r0):
            pixel = np.array([col - c0 - sx0, row - r0 - sy0], dtype=float)
            n_inj = b._unit(*wcs.all_pix2world(pixel[None, :], 0)[0])
            track = b.s19.track_pixels(wcs, b.apparent_radec(times, tess, t0, tess0, n_inj, delta, np.zeros(3)))
            cube = b.s19.inject(cube, grid, times, [track], factor * b.GRID7_UNIT_FLUX * per_flux)
    if kind == "reverse":
        times, cube = 2.0 * t0 - times[::-1], cube[::-1].copy()
        tess = b.s19.tess_positions(out, b.SECTOR, times)
    residual, variance = b.stage3_background(cube, times, variant)
    f, w = b.matched_filter(residual, variance, b.centre_kernel(grid))
    u = b.score_images(f, w)
    kappa = b.huber_kappa()
    ranges = segment_edges(times)
    east, north = b.s19._tangent(n0)
    rows: list[tuple[Any, ...]] = []
    controls: dict[str, Any] | None = None
    for group, col, row, delta, ve, vn, score, factor, recovered in items:
        if kind == "grid7":
            pixel = np.array([col - c0 - sx0, row - r0 - sy0], dtype=float)
            n_inj = b._unit(*wcs.all_pix2world(pixel[None, :], 0)[0])
            pix = b.s19.track_pixels(wcs, b.apparent_radec(times, tess, t0, tess0, n_inj, delta, np.zeros(3)))
            xs, ys = np.rint(pix[:, 0]).astype(int), np.rint(pix[:, 1]).astype(int)
        else:
            pix = b.s19.track_pixels(wcs, b.apparent_radec(times, tess, t0, tess0, n0, delta, ve * east + vn * north))
            shifts = np.rint(pix - centre).astype(int)
            xs, ys = col - c0 - sx0 + shifts[:, 0], row - r0 - sy0 + shifts[:, 1]
        robust, segments = segment_scores(u, w, xs, ys, ranges, kappa)
        count, share, consistent = verdict(segments)
        cube_name = "reverse" if kind == "reverse" else "forward"
        rows.append(
            (
                group,
                f"{i},{j}",
                cube_name,
                col,
                row,
                delta,
                score,
                factor,
                recovered,
                robust,
                *segments,
                count,
                share,
                consistent,
            )
        )
        if kind == "forward" and (i, j, col, row) == TARGET:
            controls = {"offsets": [], "stationary": [], "p99": float("nan"), "track": [], "bins": []}
            for dx, dy in OFFSETS:
                r_off, s_off = segment_scores(u, w, xs + dx, ys + dy, ranges, kappa)
                controls["offsets"].append((dx, dy, r_off, *s_off, *verdict(s_off)))
            still = stationary_scores(u, w, kappa)
            core = still[cy0 - sy0 : cy0 - sy0 + b.CORE, cx0 - sx0 : cx0 - sx0 + b.CORE]
            controls["p99"] = float(np.nanpercentile(core, 99))
            mids = [(a + c - 1) // 2 for a, c in ranges]
            for k, t in enumerate(mids):
                x, y = int(xs[t]), int(ys[t])
                inside = 0 <= x < still.shape[1] and 0 <= y < still.shape[0]
                controls["stationary"].append((k + 1, x + sx0 + c0, y + sy0 + r0, still[y, x] if inside else np.nan))
            local = pix - centre + np.array([col - c0 - sx0, row - r0 - sy0], dtype=float)
            epochs = [0, *mids, len(times) - 1]
            sky = wcs.all_pix2world(local[epochs], 0)
            controls["track"] = [
                (float(times[t]), float(ra), float(dec)) for t, (ra, dec) in zip(epochs, sky, strict=True)
            ]
            every = wcs.all_pix2world(local, 0)
            controls["bins"] = []
            for t in range(len(times)):
                x, y = int(xs[t]), int(ys[t])
                inside = 0 <= x < still.shape[1] and 0 <= y < still.shape[0]
                uu = float(u[t, y, x]) if inside else np.nan
                ww = float(w[t, y, x]) if inside else np.nan
                per = uu / math.sqrt(kappa * ww) if inside and ww > 0 else np.nan
                controls["bins"].append(
                    (
                        t,
                        float(times[t]),
                        x + sx0 + c0,
                        y + sy0 + r0,
                        float(every[t, 0]),
                        float(every[t, 1]),
                        uu,
                        ww,
                        per,
                        float(still[y, x]) if inside else np.nan,
                    )
                )
    return rows, controls, time.time() - started, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss


def fmt(value: Any) -> str:
    if isinstance(value, (bool, np.bool_)):
        return str(bool(value))
    if isinstance(value, (float, np.floating)):
        return "nan" if not math.isfinite(value) else f"{value:.6g}"
    return str(value)


def summarize(rows: list[tuple[Any, ...]], controls: dict[str, Any]) -> str:
    col = {name: k for k, name in enumerate(HEADER.split())}

    def share(keep) -> tuple[int, int]:
        sel = [r for r in rows if keep(r)]
        return sum(bool(r[col["consistent"]]) for r in sel), len(sel)

    p0 = share(lambda r: r[0] == "null")
    p1 = share(lambda r: r[0] == "injection" and r[col["recovered_shell"]])
    p1b = share(lambda r: r[0] == "injection" and r[col["recovered_shell"]] and 6.0 <= r[col["peak_score"]] <= 9.0)
    lines = [
        f"null maxima consistent: {p0[0]} of {p0[1]}",
        f"recovered injections consistent: {p1[0]} of {p1[1]}; with peak score 6 to 9: {p1b[0]} of {p1b[1]}",
    ]
    for r in rows:
        if r[0] == "candidate":
            segs = " ".join(f"{v:+.2f}" for v in r[col["segment1"] : col["segment6"] + 1])
            lines.append(
                f"forward peak {r[col['core']]} ({r[col['column']]}, {r[col['row']]}): robust {r[col['robust']]:.3f},"
                f" segments {segs}, {r[col['positive']]}/6, share {r[col['largest_share']]:.3f},"
                f" consistent {r[col['consistent']]}"
            )
    if controls:
        best = max(o[2] for o in controls["offsets"])
        lines.append(f"largest off-track robust score (8 origins at {OFFSET_PX} px): {best:.3f}")
        weighted = [r for r in controls["bins"] if math.isfinite(r[8])]
        per = np.array([r[8] for r in weighted])
        every_still = float(np.nanmax([r[9] for r in weighted]))
        lines.append(
            f"track bins with weight: {len(weighted)}; per-bin score median {np.median(per):.3f},"
            f" largest {per.max():.3f}, above 2: {int(np.sum(per > 2))};"
            f" largest stationary score over them {every_still:.3f} (exploratory; VF-1 reads the six midpoints)"
        )
        still = max(s[3] for s in controls["stationary"])
        lines.append(
            f"largest stationary score at segment midpoints: {still:.3f}; core 99th percentile {controls['p99']:.3f}"
        )
    return "\n".join(lines) + "\n"


def score(binned: Path, out: Path, dest: Path, limit: int | None) -> None:
    b.set_ccd(3)
    b.check_field(binned)
    work = shape3.tasks(binned, out, VARIANT, HERE / "blind-s19-ccd3" / VARIANT)
    if not any(t[3] == "forward" and (t[4], t[5]) == TARGET[:2] for t in work):
        raise SystemExit("core 5,7 holds no admitted V4 forward peak")
    if limit is not None:
        work = work[:limit]
    results = parallel.ordered_map(run_task, work, min_items=1)
    rows: list[tuple[Any, ...]] = []
    controls: dict[str, Any] = {}
    for task, (part, extra, seconds, rss) in zip(work, results, strict=True):
        print(f"{task[3]} {task[4]},{task[5]}: {seconds:.1f} s, peak RSS {rss / 1e6:.2f} GB", file=sys.stderr)
        rows += part
        controls = extra or controls
    order = {"injection": 0, "null": 1, "candidate": 2}
    rows.sort(key=lambda r: (order[r[0]], r[1], r[3], r[4]))
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "segments.tsv").write_text(HEADER + "".join("\t".join(fmt(v) for v in r) + "\n" for r in rows))
    if controls:
        head = "kind\tdx_or_segment\tdy_or_column\trow\tscore\t" + "\t".join(f"segment{k}" for k in range(1, 7))
        lines = [head + "\tpositive\tlargest_share\tconsistent"]
        for dx, dy, r_off, *rest in controls["offsets"]:
            lines.append("\t".join(fmt(v) for v in ("offset", dx, dy, "-", r_off, *rest)))
        for k, x, y, s in controls["stationary"]:
            lines.append("\t".join(fmt(v) for v in ("stationary", k, x, y, s, *["-"] * 9)))
        lines.append("\t".join(fmt(v) for v in ("core_p99", "-", "-", "-", controls["p99"], *["-"] * 9)))
        (dest / "controls.tsv").write_text("\n".join(lines) + "\n")
        track = "btjd\tra_deg\tdec_deg\n" + "".join(
            f"{t:.6f}\t{ra:.6f}\t{dec:.6f}\n" for t, ra, dec in controls["track"]
        )
        (dest / "track.tsv").write_text(track)
        head = "bin\tbtjd\tcolumn\trow\tra_deg\tdec_deg\tu\tweight\tbin_score\tstationary_score\n"
        cells = ("{}", "{:.6f}", "{}", "{}", "{:.6f}", "{:.6f}", "{:.6g}", "{:.6g}", "{:.6g}", "{:.6g}")
        body = "".join("\t".join(c.format(v) for c, v in zip(cells, r, strict=True)) + "\n" for r in controls["bins"])
        (dest / "track-bins.tsv").write_text(head + body)
    (dest / "summary.txt").write_text(summarize(rows, controls))


def sb_query(btjd: float, ra: float, dec: float, kind: str) -> str:
    when = Time(btjd + 2457000.0, format="jd", scale="tdb").utc.strftime("%Y-%m-%d %H:%M:%S")
    return "https://ssd-api.jpl.nasa.gov/sb_ident.api?" + urllib.parse.urlencode(
        {
            "sb-kind": kind,
            "mpc-code": "500",
            "obs-time": when,
            "fov-ra-center": sexagesimal(ra / 15.0, False),
            "fov-dec-center": sexagesimal(dec, True),
            "fov-ra-hwidth": str(HALF_WIDTH_DEG),
            "fov-dec-hwidth": str(HALF_WIDTH_DEG),
            "vmag-lim": "24",
            "two-pass": "true",
            "suppress-first-pass": "true",
            "req-elem": "false",
        }
    )


def sexagesimal(value: float, sign: bool) -> str:
    tenths = round(abs(value) * 36000)
    d, rest = divmod(tenths, 36000)
    m, s = divmod(rest, 600)
    text = f"{d:02d}-{m:02d}-{s / 10:04.1f}"
    return ("-" if value < 0 else "+") + text if sign else text


def parse_sexagesimal(text: str, hours: bool) -> float:
    """Degrees of an sb_ident position: 04:11:14.07 in hours, or +27 59'26.4" in degrees."""
    sign = -1.0 if text.strip().startswith("-") else 1.0
    d, m, s = (float(v) for v in re.findall(r"\d+(?:\.\d*)?", text)[:3])
    value = sign * (d + m / 60.0 + s / 3600.0)
    return value * 15.0 if hours else value


def fetch_json(url: str) -> Any:
    import urllib.request

    req = urllib.request.Request(url, headers={"User-Agent": "tess-known-bodies/1"})
    with urllib.request.urlopen(req, timeout=600) as response:
        body = json.loads(response.read())
    time.sleep(1.0)
    return body


def angular_arcsec(ra1: float, dec1: float, ra2: float, dec2: float) -> float:
    a, b = math.radians(dec1), math.radians(dec2)
    cosine = math.sin(a) * math.sin(b) + math.cos(a) * math.cos(b) * math.cos(math.radians(ra1 - ra2))
    return math.degrees(math.acos(min(1.0, cosine))) * 3600.0


def horizons_command(name: str) -> tuple[str, str]:
    """The Horizons COMMAND of an sb_ident name and the text its target line must contain.

    sb_ident names a numbered asteroid "833016 (2010 GV78)" or "433 Eros (A898 PA)", an unnumbered one "(2023 QM43)",
    a periodic comet "29P/Schwassmann-Wachmann 1" and another comet "C/2019 L3 (ATLAS)"; any other form raises.
    """
    if m := re.fullmatch(r"(\d+)(?: [^()]+)? \(([^()]+)\)", name):
        return f"{m.group(1)};", m.group(1)
    if m := re.fullmatch(r"\((\d{4} [A-Z]{2}\d*)\)", name):
        return f"DES={m.group(1)};", m.group(1)
    if m := re.match(r"(\d+P)/", name):
        return f"DES={m.group(1)};CAP;", m.group(1)
    if m := re.match(r"([CPDXI]/\d{4} [A-Z]{1,2}\d*)", name):
        return f"DES={m.group(1)};CAP;", m.group(1)
    raise ValueError(f"unrecognized sb_ident name {name!r}")


def horizons_query(command: str, btjds: list[float]) -> str:
    return (
        HORIZONS
        + "?"
        + urllib.parse.urlencode(
            {
                "format": "json",
                "COMMAND": f"'{command}'",
                "OBJ_DATA": "NO",
                "MAKE_EPHEM": "YES",
                "EPHEM_TYPE": "OBSERVER",
                "CENTER": "'500@-95'",
                "TLIST": " ".join(f"'{2457000.0 + t:.6f}'" for t in btjds),
                "TLIST_TYPE": "JD",
                "TIME_TYPE": "TT",
                "QUANTITIES": "'1'",
                "ANG_FORMAT": "DEG",
                "EXTRA_PREC": "YES",
                "CSV_FORMAT": "YES",
            }
        )
    )


def horizons_radec(answer: dict[str, Any], expect: str) -> list[tuple[float, float]]:
    text = answer["result"]
    target = next((line for line in text.splitlines() if line.startswith("Target body name:")), "")
    if expect not in target:
        raise SystemExit(f"Horizons answered for {target!r}, not {expect}")
    rows = text[text.index("$$SOE") + 5 : text.index("$$EOE")].strip().splitlines()
    out = []
    for row in rows:
        # QUANTITIES 1 in CSV: date, solar-presence flag, lunar-presence flag, RA, Dec.
        cells = [c.strip() for c in row.split(",")]
        out.append((float(cells[3]), float(cells[4])))
    return out


def require_current(answers: list[dict[str, Any]], closing: datetime.date) -> None:
    """Stop unless every catalog answer was asked on the closing day of the peak or later."""
    asked = [a.get("asked") for a in answers]
    if not asked or not all(asked):
        raise SystemExit("an sb_ident answer names no day it was asked on; ask again before the peak is closed")
    oldest = min(datetime.date.fromisoformat(str(day)) for day in asked)
    if oldest < closing:
        raise SystemExit(f"an sb_ident answer is of {oldest}, older than the closing day {closing}; ask again")


def known(dest: Path, answers_file: Path | None, closing: datetime.date | None = None) -> None:
    track = [tuple(float(v) for v in line.split("\t")) for line in (dest / "track.tsv").read_text().splitlines()[1:]]
    head, *body = (dest / "track-bins.tsv").read_text().splitlines()
    col = {name: k for k, name in enumerate(head.split("\t"))}
    bins = [line.split("\t") for line in body]
    if answers_file is not None:
        with gzip.open(answers_file, "rt") as handle:
            answers = json.load(handle)
        with gzip.open(answers_file.parent / "horizons.json.gz", "rt") as handle:
            ephemerides = json.load(handle)
    else:
        today = datetime.datetime.now(datetime.UTC).date().isoformat()
        answers = [
            {"epoch": k, "kind": kind, "asked": today, "answer": fetch_json(sb_query(btjd, ra, dec, kind))}
            for k, (btjd, ra, dec) in enumerate(track)
            for kind in KINDS
        ]
        ephemerides = {}
    if sorted((a["epoch"], a["kind"]) for a in answers) != sorted((k, c) for k in range(len(track)) for c in KINDS):
        raise SystemExit("sb_ident answers do not cover every epoch and kind")
    if closing is not None:
        require_current(answers, closing)
    rate = []
    for k in range(len(track)):
        a, c = (k, k + 1) if k + 1 < len(track) else (k - 1, k)
        dt_h = (track[c][0] - track[a][0]) * 24.0
        dra = (track[c][1] - track[a][1]) * math.cos(math.radians(track[a][2])) * 3600.0
        rate.append(math.hypot(dra, (track[c][2] - track[a][2]) * 3600.0) / dt_h)
    lines = ["epoch\tbtjd\tkind\tname\tseparation_arcsec\tmagnitude\trate_arcsec_h\trate_over_track"]
    near: list[tuple[int, str]] = []
    for item in sorted(answers, key=lambda a: (a["epoch"], a["kind"])):
        k, kind, answer = item["epoch"], item["kind"], item["answer"]
        btjd, ra, dec = track[k]
        fields = answer.get("fields_second", [])
        for entry in (dict(zip(fields, row, strict=False)) for row in answer.get("data_second_pass", [])):
            b_ra = parse_sexagesimal(entry["Astrometric RA (hh:mm:ss)"], True)
            b_dec = parse_sexagesimal(entry["Astrometric Dec (dd mm'ss\")"], False)
            sep = angular_arcsec(ra, dec, b_ra, b_dec)
            body_rate = math.hypot(float(entry['RA rate ("/h)']), float(entry['Dec rate ("/h)']))
            magnitude = next((str(v) for key, v in entry.items() if "magnitude" in key.lower()), "-")
            name = str(entry[fields[0]])
            lines.append(
                "\t".join(
                    (
                        str(k),
                        f"{btjd:.6f}",
                        kind,
                        name,
                        f"{sep:.1f}",
                        magnitude,
                        f"{body_rate:.3f}",
                        f"{body_rate / rate[k]:.3f}",
                    )
                )
            )
            if sep <= NEAR_ARCSEC:
                near.append((k, name))
    (dest / "known.tsv").write_text("\n".join(lines) + "\n")
    if answers_file is None:
        with gzip.open(dest / "sb-ident.json.gz", "wt") as handle:
            json.dump(answers, handle)
    crossing = ["name\tepoch\tbin\tbtjd\tseparation_px\tweight\tbin_score"]
    for k, name in near:
        picks = [b for b in bins if abs(float(b[col["btjd"]]) - track[k][0]) <= 1.0]
        key = f"{name}|{k}"
        if key not in ephemerides:
            if answers_file is not None:
                raise SystemExit(f"no Horizons answer for {key}")
            command = horizons_command(name)[0]
            ephemerides[key] = fetch_json(horizons_query(command, [float(b[col["btjd"]]) for b in picks]))
        expect = horizons_command(name)[1]
        for b, (h_ra, h_dec) in zip(picks, horizons_radec(ephemerides[key], expect), strict=True):
            sep_px = angular_arcsec(float(b[col["ra_deg"]]), float(b[col["dec_deg"]]), h_ra, h_dec) / 21.0
            crossing.append(
                "\t".join(
                    (
                        name,
                        str(k),
                        b[col["bin"]],
                        b[col["btjd"]],
                        f"{sep_px:.2f}",
                        b[col["weight"]],
                        b[col["bin_score"]],
                    )
                )
            )
    (dest / "crossings.tsv").write_text("\n".join(crossing) + "\n")
    if answers_file is None:
        with gzip.open(dest / "horizons.json.gz", "wt") as handle:
            json.dump(ephemerides, handle)
    print(
        f"{len(lines) - 1} bodies over {len(track)} epochs and {len(KINDS)} kinds; {len(near)} within {NEAR_ARCSEC:g}"
        f" arcsec; track rate {min(rate):.3f} to {max(rate):.3f} arcsec/h"
    )


def split_options(argv: list[str], known_options: tuple[str, ...]) -> tuple[list[str], dict[str, str]]:
    """The plain arguments, and the value of each option given as --name VALUE or --name=VALUE; another option stops."""
    plain, given, rest = [], {}, iter(argv)
    for word in rest:
        if not word.startswith("--"):
            plain.append(word)
            continue
        name, equals, value = word.partition("=")
        value = value if equals else next(rest, "")
        if name not in known_options or not value or value.startswith("--"):
            raise SystemExit(f"{word} is no option with a value here")
        given[name] = value
    return plain, given


def main() -> None:
    args, given = split_options(
        sys.argv[1:],
        {"score": ("--limit",), "known": ("--sb-ident", "--closing")}.get(sys.argv[1] if sys.argv[1:] else "", ()),
    )
    if args[:1] == ["score"] and len(args) == 4:
        score(Path(args[1]), Path(args[2]), Path(args[3]), int(given["--limit"]) if "--limit" in given else None)
    elif args[:1] == ["known"] and len(args) == 2:
        closing = datetime.date.fromisoformat(given["--closing"]) if "--closing" in given else None
        known(Path(args[1]), Path(given["--sb-ident"]) if "--sb-ident" in given else None, closing)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
