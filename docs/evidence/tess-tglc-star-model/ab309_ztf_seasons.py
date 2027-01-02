"""(2015 AB309) in the ZTF seasons after its orbit was fitted: one place a season, named before the images are read.

  ab309_ztf_seasons.py plan WORK            the orbit's places of 2020 to 2026, their errors and the public images there
  ab309_ztf_seasons.py fetch WORK           difference-image cutouts and PSF files of plan.tsv
  ab309_ztf_seasons.py score WORK [--open]  control boxes and, with --open, the home box of each season
  ab309_ztf_seasons.py orbit WORK           the orbit through each season's place, and without the last two
  ab309_ztf_seasons.py halves WORK          each season's place from its even and odd images and from its quarters
  ab309_ztf_seasons.py apart WORK           each season without a night, by filter, and with its nights moved apart
  ab309_ztf_seasons.py report [--check]     the text of the retained tables

The orbit is the one through the 21 published places, the 21 Subaru places and two places of the ZTF orbit, all dated
before 2020. Record: PREDICTIONS-ab309-ztf-seasons.md.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import csv
import hashlib
import io
import math
import os
import sys
import time
import urllib.error
import urllib.parse
import warnings
from pathlib import Path
from typing import Any

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import map_coordinates
from scipy.signal import fftconvolve

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "gororoba_quantum")]
import ab309_hsc_frames as hsc  # noqa: E402
import blind_s19_ccd3_ztf_stack as stack  # noqa: E402
import ztf_second_stage_stack as cutouts  # noqa: E402

import parallel  # noqa: E402

warps = hsc.warps
OUT = HERE / "ab309-ztf-seasons"
hsc.LONG = {**hsc.LONG, "STOP_TIME": "'2027-03-01'"}
PALOMAR = (-116.8650, 33.3563, 1712.0)
FIRST, LAST = 58849.0, 61406.0  # 2020-01-01, after the last image of the earlier ZTF stacks, to 2027-01-01
SEARCH = "https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci?"
SIDE = 130.0  # arcsec
# the brightness that the stack of 2018 and 2019 gave, as AB magnitudes
BRIGHT = {"zr": 22.27, "zg": 22.69}
EXTENT, FINE = 48, 1.0
REACH = 2.0  # arcsec, the least half side of a box; three errors of the orbit where they are more
CLIP = 8.0  # errors of one pixel
SEEING = 2.1  # arcsec
# docs/evidence/anu_qrng/draw-2026-12-28T194132Z.json, values[13]
APART_SEED = 18416
MIXES = 200
LAST_TWO = ("2024-25", "2025-26")
Row = dict[str, str]


def season_of(mjd: float) -> str:
    """Years that meet at the winter in which the body is opposite the Sun; a season changes on 1 July."""
    year = int((mjd - 51544 - 181) // 365.25) + 2000
    return f"{year}-{(year + 1) % 100}"


def orbit(work: Path, more: tuple[Any, ...] | None = ()) -> tuple[np.ndarray, np.ndarray, list[np.ndarray]]:
    """The orbit of the 21 published, 21 Subaru and two ZTF places and of any more sets; states one error away along
    each axis; residuals. None asks for the published places alone."""
    states, nominal = warps.family()
    rows = [warps.read_rows(hsc.OUT / n) for n in ("published.tsv", "centers.tsv")]
    sets: list[tuple[Any, ...]] = [
        (
            np.array([float(r["mjd_mid"]) for r in some]),
            np.array([[float(r["ra"]), float(r["dec"])] for r in some]),
            site,
            error,
        )
        for some, site, error in zip(rows, (hsc.HALEAKALA, hsc.SUBARU), (hsc.PUBLISHED, hsc.FRAMES), strict=True)
    ]
    days = sorted({math.floor(float(r["mjd"])) for r in warps.read_rows(warps.OUT / "plan.tsv")})
    for day in (float(days[len(days) // 2]), 58610.0):
        at = np.array([day])
        sets.append((at, hsc.places(work, states[:1], at, hsc.HALEAKALA, True)[0], hsc.HALEAKALA, hsc.STACKS))
    state, cov, off = hsc.fitted(work, nominal, sets[:1] if more is None else [*sets, *more])
    return state, hsc.spread_of(state, cov), off


def listing(task: tuple[float, float, np.ndarray]) -> list[Row]:
    """Usable images of a span of days about a track. The archive takes some 44 s for the narrowest question and 115 s
    for one of 3 degrees and a year, so a span is asked for whole and sorted here."""
    low, high, track = task
    where = f"obsjd>={low + 2400000.5} AND obsjd<{high + 2400000.5}"
    where += f" AND filtercode IN ('zg','zr') AND infobits<{stack.USABLE}"
    middle, reach = (track.max(0) + track.min(0)) / 2, np.ptp(track, axis=0)
    size = max(reach[0] * math.cos(math.radians(middle[1])), reach[1]) + 0.1
    query = {"POS": f"{middle[0]:.4f},{middle[1]:.4f}", "SIZE": f"{size:.2f}", "WHERE": where, "ct": "csv"}
    query["COLUMNS"] = f"{stack.COLUMNS},{stack.CORNERS}"
    return list(csv.DictReader(io.StringIO(warps.get(SEARCH + urllib.parse.urlencode(query)).decode())))


def plan_stage(work: Path) -> None:
    state, arms, _ = orbit(work)
    days = np.arange(FIRST, LAST + 1, 5.0)
    there = hsc.places(work, state[None], days, PALOMAR, True)[0]
    names = np.array([season_of(d) for d in days])
    spans = [(days[names == n].min(), days[names == n].max() + 5, there[names == n]) for n in sorted(set(names))]
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        found = list(pool.map(listing, spans))
    rows = {(r["filefracday"], r["ccdid"], r["qid"]): r for some in found for r in some}
    near = [r for _, r in sorted(rows.items()) if r["imgtypecode"] == "o" and r["maglimit"].strip()]
    mid = np.array([float(r["obsjd"]) - 2400000.5 + float(r["exptime"]) / 172800 for r in near])
    sky = np.stack([np.interp(mid, days, there[:, k]) for k in (0, 1)], 1)
    held = [stack.inside(float(p[0]), float(p[1]), r) for p, r in zip(sky, near, strict=True)]
    kept, mjd = [r for r, h in zip(near, held, strict=True) if h], mid[held]
    print("images near the track", len(near), "that hold it", len(kept), flush=True)
    _, nominal = warps.family()
    track = hsc.places(work, np.concatenate([state[None], arms, nominal[None]]), mjd, PALOMAR, True)
    off = hsc.offsets_of(track[1:], track[0])
    error = np.sqrt((off[:6] ** 2).sum(0))
    lines = []
    for k, r in enumerate(kept):
        lines.append(
            {
                "season": season_of(mjd[k]),
                "mjd_mid": f"{mjd[k]:.6f}",
                **{n: r[n] for n in ("filefracday", "field", "ccdid", "qid", "filtercode", "imgtypecode")},
                "maglimit": f"{float(r['maglimit']):.3f}",
                "seeing": f"{float(r['seeing']):.3f}",
                "ra": f"{track[0, k, 0]:.7f}",
                "dec": f"{track[0, k, 1]:.7f}",
                "error_east": f"{error[k, 0]:.3f}",
                "error_north": f"{error[k, 1]:.3f}",
                "catalogued_east": f"{off[6, k, 0]:.1f}",
                "catalogued_north": f"{off[6, k, 1]:.1f}",
            }
        )
    warps.write_rows(OUT / "plan.tsv", lines)
    table = []
    for name in sorted({r["season"] for r in lines}):
        at = np.array([r["season"] == name for r in lines])
        some = [r for r in lines if r["season"] == name]
        depth = [5 * 10 ** (-0.4 * (BRIGHT[r["filtercode"]] - float(r["maglimit"]))) for r in some]
        arm = off[:6, at] - off[:6, at].mean(1, keepdims=True)
        table.append(
            {
                "season": name,
                "images": len(some),
                "nights": len({int(float(r["mjd_mid"])) for r in some}),
                "error_east": f"{error[at, 0].max():.2f}",
                "error_north": f"{error[at, 1].max():.2f}",
                "error_within_season": f"{np.sqrt((arm**2).sum(0)).max():.2f}",
                "catalogued_orbit_off": f"{np.hypot(*off[6, at].T).mean():.0f}",
                "expected_S": f"{math.sqrt(sum(d * d for d in depth)):.1f}",
            }
        )
    warps.write_rows(OUT / "seasons.tsv", table)
    print((OUT / "seasons.tsv").read_text())


def fetch_one(task: tuple[Path, Row, str]) -> list[Any]:
    store, row, kind = task
    folder, names = stack.names(row)
    name = names[kind == "psf"]
    path = store / name
    if not path.exists():
        box = {"center": f"{row['ra']},{row['dec']}", "size": f"{SIDE}arcsec", "gzip": "false"}
        url = folder + name + ("" if kind == "psf" else "?" + urllib.parse.urlencode(box, safe=","))
        for attempt in range(6):
            time.sleep(0.9 + 6 * attempt)
            try:
                body = stack.get(url, timeout=25)
            except urllib.error.HTTPError as error:
                error.close()
                if error.code == 404:
                    return [name, "-", "absent"]
                continue
            except OSError:
                continue
            if body.startswith(b"SIMPLE  ="):
                part = path.with_suffix(".part")
                part.write_bytes(body)
                part.rename(path)
                break
        else:
            return [name, "-", "late"]
    body = path.read_bytes()
    return [name, len(body), hashlib.sha256(body).hexdigest()]


def fetch_stage(work: Path) -> None:
    store = work / "frames"
    store.mkdir(parents=True, exist_ok=True)
    tasks = [(store, r, kind) for r in warps.read_rows(OUT / "plan.tsv") for kind in ("image", "psf")]
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        done = list(pool.map(fetch_one, tasks))
    warps.write_rows(OUT / "manifest.tsv", [dict(zip(("file", "bytes", "sha256"), d, strict=True)) for d in done])
    for word in ("absent", "late"):
        print(word, sum(d[2] == word for d in done))
    print("files", len(done), "bytes", sum(d[1] for d in done if d[1] != "-"))


def frame_map(task: tuple[Path, Row]) -> tuple[np.ndarray, np.ndarray] | None:
    """Flux sum and weight of the matched filter for the assumed brightness, on the grid about the predicted place."""
    store, row = task
    image, psf_file = (store / n for n in stack.names(row)[1])
    if not image.exists() or not psf_file.exists():
        return None
    with warnings.catch_warnings(), fits.open(image) as hdus:
        warnings.simplefilter("ignore")
        hdu = next((h for h in hdus if h.data is not None and h.data.ndim == 2), None)
        if hdu is None or min(hdu.data.shape) < 60:
            return None
        data, wcs, zero = cutouts.without_fill(hdu.data.astype(float)), WCS(hdu.header), float(hdu.header["MAGZP"])
    if np.isfinite(data).mean() < 0.1:
        return None
    psf = np.clip(fits.getdata(psf_file).astype(float), 0, None)
    psf /= psf.sum()
    middle = np.nanmedian(data)
    spread = 1.4826 * np.nanmedian(np.abs(data - middle))
    clean = (data - middle) / spread
    with np.errstate(invalid="ignore"):
        good = np.abs(clean) <= CLIP
    unit = 10 ** (-0.4 * (BRIGHT[row["filtercode"]] - zero)) / spread
    top = fftconvolve(np.where(good, clean, 0), psf[::-1, ::-1], "same") * unit
    weight = np.maximum(fftconvolve(good.astype(float), psf[::-1, ::-1] ** 2, "same"), 0) * unit**2
    # a place keeps its weight only where most of the star's light falls on good pixels
    weight[weight < 0.7 * (psf**2).sum() * unit**2] = 0
    axis = np.arange(-EXTENT, EXTENT + 1) * FINE
    north, east = np.meshgrid(axis, axis, indexing="ij")
    ra, dec = float(row["ra"]), float(row["dec"])
    lat = dec + north / 3600
    x, y = wcs.all_world2pix(ra + east / 3600 / np.cos(np.radians(dec)), lat, 0)
    at = np.stack([y, x])
    value = map_coordinates(np.where(weight > 0, top, 0), at, order=1, cval=0)
    held = map_coordinates(weight, at, order=1, cval=0)
    near = map_coordinates((weight > 0).astype(float), at, order=1, cval=0) > 0.999
    return np.where(near, value, 0), np.where(near, held, 0)


def sums(maps: list[tuple[np.ndarray, np.ndarray]]) -> tuple[np.ndarray, np.ndarray]:
    """Weighted flux, in units of the assumed brightness, and weight; a sample five errors from that is left out."""
    top, weight = np.zeros((2, 2 * EXTENT + 1, 2 * EXTENT + 1))
    for a, w in maps:
        one = np.divide(a, np.sqrt(w), out=np.zeros_like(a), where=w > 0)
        scale = max(1.0, 1.4826 * float(np.median(np.abs(one[w > 0])))) if (w > 0).any() else 1.0
        fine = np.abs(one) <= 5 * scale
        top += np.where(fine, a, 0) / scale**2
        weight += np.where(fine, w, 0) / scale**2
    return top, weight


def summit(score: np.ndarray, j: int, i: int) -> tuple[float, float]:
    """East and north of the top of the parabola through the largest value and its neighbors along each axis."""
    score, out = np.pad(score, 1, constant_values=np.nan), []
    for low, mid, high, at in (
        (*score[j + 1, i : i + 3], i),
        (*score[j : j + 3, i + 1], j),
    ):
        bend = low - 2 * mid + high
        move = 0.5 * (low - high) / bend if np.isfinite(bend) and bend < 0 else 0.0
        out.append((at - EXTENT + float(np.clip(move, -0.5, 0.5))) * FINE)
    return out[0], out[1]


def boxes(half: tuple[int, int]) -> list[tuple[int, int]]:
    """Centers, east and north, of boxes of one size that touch neither each other nor the home box."""
    (de, me), (dn, mn) = ((2 * h + 3, (EXTENT - h) // (2 * h + 3)) for h in half)
    return [(de * i, dn * j) for j in range(-mn, mn + 1) for i in range(-me, me + 1)]


def season_maps(task: tuple[Path, list[Row]]) -> tuple[np.ndarray, np.ndarray, int]:
    store, rows = task
    maps = [m for r in rows if (m := frame_map((store, r))) is not None]
    return (*sums(maps), len(maps))


def score_stage(work: Path, opened: bool) -> None:
    plan = warps.read_rows(OUT / "plan.tsv")
    seasons = warps.read_rows(OUT / "seasons.tsv")
    tasks = [(work / "frames", [r for r in plan if r["season"] == s["season"]]) for s in seasons]
    controls: list[dict[str, Any]] = []
    home: list[dict[str, Any]] = []
    axis = np.arange(-EXTENT, EXTENT + 1)
    for s, (top, weight, used) in zip(seasons, parallel.ordered_map(season_maps, tasks, min_items=2), strict=True):
        score = np.divide(top, np.sqrt(weight), out=np.full(top.shape, np.nan), where=weight > 0.5 * weight.max())
        half = tuple(math.ceil(max(REACH, 3 * float(s[k]))) for k in ("error_east", "error_north"))
        for e, n in boxes((half[0], half[1])):
            inside = (np.abs(axis[None, :] - e) <= half[0]) & (np.abs(axis[:, None] - n) <= half[1])
            if (e, n) == (0, 0) and not opened:
                continue
            some = np.where(inside, score, np.nan)
            if np.isfinite(some).sum() < 0.9 * inside.sum():
                continue
            j, i = (int(k) for k in np.unravel_index(np.nanargmax(some), some.shape))
            row = {
                "season": s["season"],
                "images_used": used,
                "east": e,
                "north": n,
                "S": f"{score[j, i]:.3f}",
                "peak_east": f"{summit(score, j, i)[0]:.2f}",
                "peak_north": f"{summit(score, j, i)[1]:.2f}",
                "flux_over_assumed": f"{top[j, i] / weight[j, i]:.3f}",
                "S_of_assumed": f"{math.sqrt(weight[j, i]):.3f}",
            }
            (home if (e, n) == (0, 0) else controls).append(row)
    warps.write_rows(OUT / "controls.tsv", controls)
    if opened:
        warps.write_rows(OUT / "home.tsv", home)


def season_sets(work: Path) -> dict[str, tuple[Any, ...]]:
    """One place for each season above its controls, at the middle of its weight."""
    plan, controls = warps.read_rows(OUT / "plan.tsv"), warps.read_rows(OUT / "controls.tsv")
    first = orbit(work)[0]
    sets: dict[str, tuple[Any, ...]] = {}
    for h in warps.read_rows(OUT / "home.tsv"):
        if float(h["S"]) <= max(float(r["S"]) for r in controls if r["season"] == h["season"]):
            continue
        some = [r for r in plan if r["season"] == h["season"]]
        maps = parallel.ordered_map(frame_map, [(work / "frames", r) for r in some], min_items=2)
        weight = np.array([0.0 if m is None else m[1][EXTENT, EXTENT] for m in maps])
        at = np.array([float(np.average([float(r["mjd_mid"]) for r in some], weights=weight))])
        place = hsc.places(work, first[None], at, PALOMAR, True)[0]
        # a star of 2.1 arcsec is placed to its width over 2.35 S; a tenth stands for the plates
        error = math.hypot(SEEING / 2.3548 / float(h["S"]), 0.1)
        sets[h["season"]] = (
            at,
            hsc.moved(place[0], float(h["peak_east"]), float(h["peak_north"]))[None],
            PALOMAR,
            error,
        )
    return sets


def orbit_stage(work: Path) -> None:
    """The orbits through no season, all but the last two, and all, against the place of each season."""
    sets = season_sets(work)
    names = list(sets)
    early = [n for n in names if n not in LAST_TWO]
    lines = []
    for label, used in (("before 2020", []), ("without the last two", early), ("all seasons", names)):
        state, arms, _ = orbit(work, tuple(sets[n] for n in used))
        row = {"fit": label}
        for n in names:
            track = hsc.places(work, np.concatenate([state[None], arms]), sets[n][0], PALOMAR, True)[:, 0]
            miss, arm = hsc.offsets_of(sets[n][1][0], track[0]), hsc.offsets_of(track[1:], track[0])
            cov = arm.T @ arm + np.eye(2) * sets[n][3] ** 2 * (1 if n not in used else 0)
            size = math.sqrt(miss @ np.linalg.solve(cov, miss)) if n not in used else math.hypot(*miss) / sets[n][3]
            lines.append({**row, "season": n, "mjd": f"{sets[n][0][0]:.3f}", "fitted": int(n in used)})
            lines[-1] |= {"east": f"{miss[0]:+.3f}", "north": f"{miss[1]:+.3f}", "place_error": f"{sets[n][3]:.3f}"}
            lines[-1] |= {"orbit_error_east": f"{np.hypot.reduce(arm[:, 0]):.3f}"}
            lines[-1] |= {"orbit_error_north": f"{np.hypot.reduce(arm[:, 1]):.3f}", "miss_in_errors": f"{size:.2f}"}
            # by the orbit's own error alone: the larger axis, and along the whole ellipse
            own = np.abs(miss) / np.hypot.reduce(arm)
            lines[-1] |= {"own_errors_by_axis": f"{own.max():.2f}" if n not in used else "-"}
            along = math.sqrt(miss @ np.linalg.solve(arm.T @ arm, miss))
            lines[-1] |= {"own_errors_ellipse": f"{along:.2f}" if n not in used else "-"}
    warps.write_rows(OUT / "orbits.tsv", lines)


def halves_stage(work: Path) -> None:
    """Even and odd images of each season read apart: their distance tests the error given to a place."""
    plan, lines = warps.read_rows(OUT / "plan.tsv"), []
    names = [r["season"] for r in warps.read_rows(OUT / "home.tsv") if float(r["S"]) > 5]
    rows = [[r for r in plan if r["season"] == n] for n in names]
    tasks = [(work / "frames", some[k::2]) for some in rows for k in (0, 1)]
    done = parallel.ordered_map(season_maps, tasks, min_items=2)
    for n, (even, odd) in zip(names, zip(done[::2], done[1::2], strict=True), strict=True):
        line: dict[str, Any] = {"season": n}
        for label, (top, weight, used) in (("even", even), ("odd", odd)):
            score = np.divide(top, np.sqrt(weight), out=np.full(top.shape, np.nan), where=weight > 0.5 * weight.max())
            near = score[EXTENT - 3 : EXTENT + 4, EXTENT - 3 : EXTENT + 4]
            j, i = (int(k) + EXTENT - 3 for k in np.unravel_index(np.nanargmax(near), near.shape))
            east, north = summit(score, j, i)
            line |= {f"{label}_images": used, f"{label}_S": f"{score[j, i]:.2f}"}
            line |= {f"{label}_east": f"{east:.2f}", f"{label}_north": f"{north:.2f}"}
        error = SEEING / 2.3548 * math.hypot(1 / float(line["even_S"]), 1 / float(line["odd_S"]))
        for way in ("east", "north"):
            line[f"{way}_gap_in_errors"] = f"{(float(line[f'even_{way}']) - float(line[f'odd_{way}'])) / error:+.2f}"
        lines.append(line)
    warps.write_rows(OUT / "halves.tsv", lines)
    parts = [(work / "frames", n, some) for n, some in zip(names, rows, strict=True)]
    warps.write_rows(OUT / "quarters.tsv", parallel.ordered_map(quarters, parts, min_items=2))


def quarters(task: tuple[Path, str, list[Row]]) -> Row:
    """A season's place from each quarter of its weight in order of time, and their scatter over the stated errors."""
    store, season, rows = task
    read = [(float(r["mjd_mid"]), m) for r in rows if (m := frame_map((store, r))) is not None]
    read.sort(key=lambda r: r[0])
    share = np.cumsum([m[1][EXTENT, EXTENT] for _, m in read])
    part = np.minimum((4 * share / share[-1] - 1e-9).astype(int), 3)
    line, got = {"season": season}, []
    for q in range(4):
        top, weight = sums([m for (_, m), p in zip(read, part, strict=True) if p == q])
        score = np.divide(top, np.sqrt(weight), out=np.full(top.shape, np.nan), where=weight > 0.3 * weight.max())
        near = score[EXTENT - 3 : EXTENT + 4, EXTENT - 3 : EXTENT + 4]
        j, i = (int(k) + EXTENT - 3 for k in np.unravel_index(np.nanargmax(near), near.shape))
        east, north = summit(score, j, i)
        got.append((east, north, SEEING / 2.3548 / score[j, i]))
        line |= {f"S_{q + 1}": f"{score[j, i]:.2f}", f"east_{q + 1}": f"{east:.2f}", f"north_{q + 1}": f"{north:.2f}"}
    places = np.array(got)
    pull = 1 / places[:, 2:] ** 2
    off = places[:, :2] - (pull * places[:, :2]).sum(0) / pull.sum()
    east_sum, north_sum = (pull * off**2).sum(0)
    return line | {"chi2_east": f"{east_sum:.1f}", "chi2_north": f"{north_sum:.1f}"}


def home_score(top: np.ndarray, weight: np.ndarray, half: tuple[int, int]) -> float:
    """The largest S of the home box; no number when nine tenths of it have no weight, as for a control box."""
    near = (slice(EXTENT - half[1], EXTENT + half[1] + 1), slice(EXTENT - half[0], EXTENT + half[0] + 1))
    held = weight > 0.5 * weight.max()
    if held[near].mean() < 0.9:
        return math.nan
    return float(np.divide(top, np.sqrt(weight), out=np.full(top.shape, -np.inf), where=held)[near].max())


def said(score: float) -> str:
    return "-" if math.isnan(score) else f"{score:.2f}"


def apart(task: tuple[Path, Row, list[Row], int]) -> Row:
    """One season without each of its nights, in each filter, and with each night moved by an offset of its own."""
    store, s, rows, stream = task
    half = (math.ceil(max(REACH, 3 * float(s["error_east"]))), math.ceil(max(REACH, 3 * float(s["error_north"]))))
    read = [(r, m) for r in rows if (m := frame_map((store, r))) is not None]
    nights = sorted({int(float(r["mjd_mid"])) for r, _ in read})
    by_night = [sums([m for r, m in read if int(float(r["mjd_mid"])) == n]) for n in nights]
    top, weight = (np.sum([m[k] for m in by_night], 0) for k in (0, 1))
    without = [home_score(top - a, weight - w, half) for a, w in by_night]
    rng = np.random.default_rng([APART_SEED, stream])
    mixed = []
    for _ in range(MIXES):
        # an offset of 8 to 40 arcsec on each axis leaves the body outside the home box
        move = rng.integers(8, 41, (len(nights), 2)) * rng.choice([-1, 1], (len(nights), 2))
        rolled = [[np.roll(m, tuple(v), (0, 1)) for m in pair] for pair, v in zip(by_night, move, strict=True)]
        mixed.append(home_score(np.sum([r[0] for r in rolled], 0), np.sum([r[1] for r in rolled], 0), half))
    row = {"season": s["season"], "nights": str(len(nights)), "S_by_night": said(home_score(top, weight, half))}
    row["least_without_one_night"] = said(min(without)) if not any(map(math.isnan, without)) else "-"
    for name in ("zg", "zr"):
        some = [m for r, m in read if r["filtercode"] == name]
        row |= {f"images_{name}": str(len(some)), f"S_{name}": said(home_score(*sums(some), half))}
    held = [x for x in mixed if not math.isnan(x)]
    return row | {"mixed": str(len(held)), "largest_mixed": said(max(held, default=math.nan))}


def apart_stage(work: Path) -> None:
    plan, seasons = warps.read_rows(OUT / "plan.tsv"), warps.read_rows(OUT / "seasons.tsv")
    tasks = [(work / "frames", s, [r for r in plan if r["season"] == s["season"]], k) for k, s in enumerate(seasons)]
    warps.write_rows(OUT / "apart.tsv", parallel.ordered_map(apart, tasks, min_items=2))


def report_text() -> str:
    controls = warps.read_rows(OUT / "controls.tsv")
    home = warps.read_rows(OUT / "home.tsv") if (OUT / "home.tsv").exists() else []
    lines = []
    for s in warps.read_rows(OUT / "seasons.tsv"):
        some = [r for r in controls if r["season"] == s["season"]]
        value = np.array([float(r["S"]) for r in some])
        line = f"{s['season']}: {some[0]['images_used']} of {s['images']} images, {s['nights']} nights, "
        line += f"{len(some)} controls, median {np.median(value):.2f}, largest {value.max():.2f}; "
        line += f"assumed brightness gives {np.median([float(r['S_of_assumed']) for r in some]):.1f}"
        for r in home:
            if r["season"] == s["season"]:
                line += f"; home S {r['S']} at {r['peak_east']} east, {r['peak_north']} north, "
                line += f"{r['flux_over_assumed']} of the assumed flux"
        lines.append(line)
    if (OUT / "orbits.tsv").exists():
        for r in warps.read_rows(OUT / "orbits.tsv"):
            lines.append(
                "orbit, {fit}: {season} off by {east} east, {north} north, {miss_in_errors} errors".format(**r)
                + (
                    "; of the orbit alone {own_errors_by_axis} by axis, {own_errors_ellipse} by ellipse".format(**r)
                    if r["fitted"] == "0"
                    else ""
                )
            )
    if (OUT / "halves.tsv").exists():
        gaps = [
            float(r[f"{way}_gap_in_errors"]) for r in warps.read_rows(OUT / "halves.tsv") for way in ("east", "north")
        ]
        size = math.hypot(*gaps) / math.sqrt(len(gaps))
        lines.append(f"even against odd images: {len(gaps)} gaps, root mean square {size:.2f} errors")
    if (OUT / "quarters.tsv").exists():
        parts = warps.read_rows(OUT / "quarters.tsv")
        # a quarter below S 5 may hold a peak of the noise and not the body
        clear = [r for r in parts if min(float(r[f"S_{q}"]) for q in range(1, 5)) >= 5]
        for name, some in (("all seasons", parts), ("seasons with every quarter at S 5 or more", clear)):
            total = sum(float(r[f"chi2_{way}"]) for r in some for way in ("east", "north"))
            lines.append(
                f"quarters of a season, {name}: chi-square {total:.1f} for {6 * len(some)}, "
                f"errors short by {math.sqrt(total / (6 * len(some))):.2f}"
            )
    if (OUT / "apart.tsv").exists():
        for r in warps.read_rows(OUT / "apart.tsv"):
            line = "apart, {season}: {S_by_night} by {nights} nights, least without one {least_without_one_night}, "
            lines.append((line + "g {S_zg}, r {S_zr}; largest of {mixed} mixed {largest_mixed}").format(**r))
    return "\n".join(lines) + ("" if home else "\nhome boxes withheld") + "\n"


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    sub = parser.add_subparsers(dest="stage", required=True)
    for name in ("plan", "fetch", "score", "orbit", "halves", "apart"):
        sub.add_parser(name).add_argument("work", type=Path)
    sub.choices["score"].add_argument("--open", action="store_true")
    sub.add_parser("report").add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    os.environ.update({k: os.environ.get(k, v) for k, v in hsc.KEEP_MEMORY.items()})
    if args.stage == "score":
        score_stage(args.work, args.open)
    elif args.stage == "report":
        text = report_text()
        if args.check:
            return int((OUT / "report.txt").read_text() != text)
        (OUT / "report.txt").write_text(text)
        print(text, end="")
    else:
        {"plan": plan_stage, "fetch": fetch_stage, "orbit": orbit_stage, "halves": halves_stage, "apart": apart_stage}[
            args.stage
        ](args.work)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
