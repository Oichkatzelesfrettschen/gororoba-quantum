#!/usr/bin/env python3
"""Forced scores of the in-grid catalogued bodies (PREDICTIONS-in-grid-forced-scores.md, with its amendments).

  in_grid_forced_scores.py --seed-ccd3 REF --seed-ccd4 REF --workdir3 DIR --workdir4 DIR [--stage fs1|all] [--out DIR]

A work directory holds binned/ (bins.json, time.npy, wcs.txt) and stage2/ (mosaic.npy, grids.npy, tiles.json,
19/tess-vectors.json) of one CCD's search. REF is qrng:<draw>#<index>; the CCD 3 reference seeds the null positions of
CCD 3 and the CCD 4 reference those of CCD 4, one generator per CCD with the bodies drawn in table order.

fs1 replays the retained peak trial of the four recovered bodies and scores their nearest trials. all adds the
nearest-trial and exact-track scores of the 27 in-grid bodies on science pixels and each body's exact shift pattern
at NULL_POSITIONS random positions.

A body's track is its two-body position from the JPL elements (known_bodies_by_limit.kepler_state) seen from TESS
(the vectors the search reads), mapped through the WCS of its core. Its shift pattern is the rounded displacement from
its t0 position; its t0 pixel is the Horizons pixel of the census row (column, row), since the two-body position lies
2 to 3 px from it and the displacement is the part the elements fix. The nearest trial is the trial of that core's
lattice, built as blind_search_ccd.search_core builds it, with the smallest largest miss between the trial's
displacement and the body's displacement. A score is the stage 3 snr of blind_search_ccd.search_core: the summed Huber
score images over the summed weights, normalized per pixel by the empirical null of 24 trial tracks; a body's score is
the largest over the 3 x 3 pixels about its t0 pixel within the core window, a replayed peak the value at its retained
pixel. A null position is admitted when the pattern placed there stays at least EXCLUDE_PX from the track of every
slow-table body at every bin.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE / "search-limits"))
sys.path.insert(2, str(HERE.parents[2] / "gororoba_quantum"))

import known_bodies_by_limit as census  # noqa: E402

import parallel  # noqa: E402
import qrng_seeds  # noqa: E402

NULL_POSITIONS = 1000
POOL_POSITIONS = 1300
EXCLUDE_PX = 10.0
FORCED_HALF = 1
FS1_TOLERANCE = 0.01
FS2_MAX_DIFFERENCE = 0.5
FS4_DEEP_PREDICTED = 7.0
FS4_RATIO = (0.25, 0.85)
FS4_P = 0.01
FS4_FAIL_P = 0.05
FS4_FAINT_PREDICTED = 2.5
FS4_FAINT_MAX = 3
# The null positions (CCD 3, CCD 4) of the retained runs in this QRNG draw: indices 512 and 513 of the first run,
# 516 and 517 of the rerun on the padded exclusion.
RECORDED_NULL_DRAW = "draw-2026-12-21T200802Z.json"
RECORDED_NULL_VALUES = ((30812, 36583), (15515, 53068))
COLUMNS = (
    "ccd name V predicted_score R forced_nearest forced_exact difference p verdict core t0_x t0_y retained_peak "
    "replay_score replay_gap nearest_over_peak trial_delta_au shell trial_miss_px census_mismatch_px "
    "exact_over_predicted p_nearest admitted_fraction gpu_cpu_delta horizons_offset_px"
).split()
HOLDS, FAILS, INCONCLUSIVE, UNTESTED = "holds", "fails", "inconclusive", "untested"


def _ccd() -> Any:
    import blind_search_ccd as ccd

    return ccd


def config(ccd: int) -> dict[str, Any]:
    """The stage 3 background, null seed name and retained tables of one CCD's search."""
    evidence = census.EVIDENCE
    if ccd == 3:
        folder = evidence / "blind-s19-ccd3" / "V4"
        return {
            "variant": "V4",
            "seed_name": "CCD3_NULL_TRACK_SEED",
            "recovered": folder / "known-bodies-recovered.tsv",
            "peaks": folder / "peaks-forward.tsv.gz",
            "slow": evidence / "blind-s19-ccd3" / "known-bodies.tsv",
        }
    folder = evidence / "blind-s19-ccd-stage3"
    return {
        "variant": None,
        "seed_name": "NULL_TRACK_SEED",
        "recovered": folder / "known-bodies-recovered.tsv",
        "peaks": folder / "peaks-forward.tsv.gz",
        "slow": evidence / "blind-s19-ccd" / "known-bodies.tsv",
    }


def thresholds(ccd: int) -> dict[int, float]:
    """R_s by shell (1 to 4) of CCD 3 under V4, or the single stage 3 R of CCD 4 under shell 0."""
    evidence = census.EVIDENCE
    if ccd == 3:
        rows = census.read_tsv(evidence / "blind-s19-ccd3" / "V4" / "thresholds.tsv")
        return {int(r["shell"]): float(r["R_s"]) for r in rows if r["shell"].isdigit()}
    for line in (evidence / "blind-s19-ccd-stage3" / "admit-summary.txt").read_text().splitlines():
        if line.startswith("R = "):
            return {0: float(line.split()[2])}
    raise SystemExit("admit-summary.txt of the CCD 4 stage 3 record has no R line")


def select_bodies(rows: list[dict[str, str]], ccd: int) -> list[dict[str, str]]:
    """The census rows of one CCD inside the trial grid and on science pixels, in table order."""
    return [r for r in rows if r["ccd"] == str(ccd) and r["inside_grid"] == "true" and r["on_science"] == "true"]


def p_value(score: float, null: np.ndarray) -> float:
    """(1 + number of null scores at or above score) over (1 + number of null scores)."""
    return (1.0 + float(np.count_nonzero(null >= score))) / (1.0 + len(null))


def nearest_trial(body: np.ndarray, trials: np.ndarray) -> tuple[int, float]:
    """Index of the trial displacement (n, bins, 2) with the smallest largest miss to body (bins, 2), and that miss."""
    miss = np.linalg.norm(trials - body[None], axis=-1).max(axis=1)
    index = int(np.argmin(miss))
    return index, float(miss[index])


def predicted_ratio(score: float, predicted: float) -> float:
    return score / predicted if predicted > 0 else math.nan


def time_matched_allowed(
    slow: np.ndarray, shifts: np.ndarray, shape: tuple[int, int], radius: float = EXCLUDE_PX
) -> np.ndarray:
    """Boolean (ny, nx) map of the t0 pixels p where p + shifts[t] lies at least radius from slow[b, t] for all b, t.

    slow (bodies, bins, 2) holds the (x, y) pixels of the slow-table bodies, shifts (bins, 2) the pattern; the
    excluded p lie within radius of slow[b, t] - shifts[t], found on the pixel grid by a distance transform of those
    points rounded to pixels. The grid is padded by the radius, so a point just outside the frame still excludes the
    frame pixels within radius of it."""
    from scipy.ndimage import distance_transform_edt

    ny, nx = shape
    pad = int(math.ceil(radius)) + 1
    points = np.rint((slow - shifts[None]).reshape(-1, 2))
    points = points[np.isfinite(points).all(axis=1)].astype(np.int64) + pad
    inside = (points[:, 0] >= 0) & (points[:, 0] < nx + 2 * pad) & (points[:, 1] >= 0) & (points[:, 1] < ny + 2 * pad)
    hit = np.zeros((ny + 2 * pad, nx + 2 * pad), dtype=bool)
    hit[points[inside, 1], points[inside, 0]] = True
    if not hit.any():
        return np.ones(shape, dtype=bool)
    return np.asarray(distance_transform_edt(~hit) >= radius)[pad : pad + ny, pad : pad + nx]


def allowed_job(job: tuple[np.ndarray, np.ndarray, tuple[int, int]]) -> np.ndarray:
    """time_matched_allowed of one (slow, shifts, shape) body job, a module-level function for the process pool."""
    slow, shifts, shape = job
    return time_matched_allowed(slow, shifts, shape)


def draw_pool(seed: int, allowed: list[np.ndarray], size: int = POOL_POSITIONS) -> list[np.ndarray]:
    """One pool of (size, 2) integer (x, y) per admitted map, in order, from one generator seeded with seed."""
    rng = np.random.default_rng(seed)
    pools = []
    for mask in allowed:
        ny, nx = mask.shape
        kept: list[np.ndarray] = []
        total = 0
        while total < size:
            xs, ys = rng.integers(0, nx, size=2 * size), rng.integers(0, ny, size=2 * size)
            good = mask[ys, xs]
            kept.append(np.stack([xs[good], ys[good]], axis=1))
            total += int(good.sum())
        pools.append(np.concatenate(kept)[:size])
    return pools


def window_max(z: np.ndarray, xs: np.ndarray, ys: np.ndarray) -> np.ndarray:
    """Largest z over the 3 x 3 pixels about each (x, y), pixels outside z ignored; NaN where none is finite."""
    from scipy.ndimage import maximum_filter

    best = maximum_filter(np.where(np.isfinite(z), z, -np.inf), size=2 * FORCED_HALF + 1, mode="constant", cval=-np.inf)
    inside = (xs >= 0) & (xs < z.shape[1]) & (ys >= 0) & (ys < z.shape[0])
    out = np.full(len(xs), np.nan)
    got = best[ys[inside], xs[inside]]
    out[inside] = np.where(np.isfinite(got), got, np.nan)
    return out


def value_at(z: np.ndarray, x: int, y: int) -> float:
    """z at one pixel; NaN outside the map or where uncovered."""
    if not (0 <= x < z.shape[1] and 0 <= y < z.shape[0]) or not np.isfinite(z[y, x]):
        return math.nan
    return float(z[y, x])


def normalized_map(
    acc: np.ndarray, null_mean: np.ndarray, null_scale: np.ndarray, kappa: float, min_cover: float
) -> np.ndarray:
    """The stage 3 snr map of a shift-and-add (4, ny, nx) of u, f, w and support: -inf where uncovered."""
    ok = (acc[3] >= min_cover) & (acc[2] > 0)
    root = np.sqrt(np.maximum(acc[2], 1e-30))
    z = (acc[0] / (np.sqrt(kappa) * root) - null_mean) / null_scale
    return np.where(ok & np.isfinite(z), z, -np.inf)


def verdict_fs1(replay: float, peak: float) -> str:
    if not math.isfinite(replay):
        return UNTESTED
    return HOLDS if abs(replay - peak) <= FS1_TOLERANCE + 1e-9 else FAILS


def verdict_fs2(nearest: float, exact: float) -> str:
    if not (math.isfinite(nearest) and math.isfinite(exact)):
        return UNTESTED
    return HOLDS if abs(exact - nearest) <= FS2_MAX_DIFFERENCE else FAILS


def verdict_fs3(nearest: float, threshold: float) -> str:
    if not math.isfinite(nearest):
        return UNTESTED
    return HOLDS if nearest < threshold else FAILS


def verdict_fs4_deep(exact: float, predicted: float, p: float) -> str:
    """Holds at a ratio in FS4_RATIO and p at most FS4_P; fails above FS4_FAIL_P or off the ratio; else inconclusive."""
    if not (math.isfinite(exact) and math.isfinite(p)):
        return UNTESTED
    in_range = FS4_RATIO[0] <= predicted_ratio(exact, predicted) <= FS4_RATIO[1]
    if p > FS4_FAIL_P or not in_range:
        return FAILS
    return HOLDS if p <= FS4_P else INCONCLUSIVE


def fs1_failed(rows: list[dict[str, Any]]) -> bool:
    """True when a recovered body's retained peak fails to replay, so the scorer misses the stage 3 statistic."""
    return any(
        verdict_fs1(r.get("replay_score", math.nan), r["retained_peak"]) == FAILS for r in rows if r["recovered"]
    )


def body_verdicts(row: dict[str, Any], fs1_failed: bool = False) -> dict[str, str]:
    """The verdicts a body enters, by prediction name; FS-2 to FS-4 read untested once FS-1 has failed.

    row carries recovered, forced_*, replay_score, p, R, peak."""
    out: dict[str, str] = {}
    if row["recovered"]:
        out["FS-1"] = verdict_fs1(row.get("replay_score", math.nan), row["retained_peak"])
    else:
        out["FS-3"] = UNTESTED if fs1_failed else verdict_fs3(row["forced_nearest"], row["R"])
    if "forced_exact" in row:
        out["FS-2"] = UNTESTED if fs1_failed else verdict_fs2(row["forced_nearest"], row["forced_exact"])
        if not row["recovered"] and row["predicted_score"] >= FS4_DEEP_PREDICTED:
            out["FS-4"] = (
                UNTESTED if fs1_failed else verdict_fs4_deep(row["forced_exact"], row["predicted_score"], row["p"])
            )
    return out


def faint_count(rows: list[dict[str, Any]]) -> int:
    """Tested bodies predicted at FS4_FAINT_PREDICTED or less whose exact-track p is at most FS4_P."""
    return sum(1 for r in rows if r["predicted_score"] <= FS4_FAINT_PREDICTED and r["p"] <= FS4_P)


def body_radec(elements: np.ndarray, times: np.ndarray, tess: np.ndarray) -> np.ndarray:
    """ICRF (ra, dec) degrees (n, m, 2) seen from TESS of the two-body position of each element row at each time."""
    r, _ = census.kepler_state(np.asarray(elements, dtype=np.float64), 2457000.0 + np.asarray(times, dtype=np.float64))
    p = r - np.asarray(tess)[None, :, :]
    ra = np.degrees(np.arctan2(p[..., 1], p[..., 0])) % 360.0
    dec = np.degrees(np.arcsin(p[..., 2] / np.linalg.norm(p, axis=-1)))
    return np.stack([ra, dec], axis=-1)


def field(workdir: Path) -> dict[str, Any]:
    """The binned record of a work directory: columns, rows, times and the frame WCS."""
    import json

    from astropy.io import fits

    ccd = _ccd()
    binned = Path(workdir) / "binned"
    record = json.loads((binned / "bins.json").read_text())
    (c0, c1), (r0, r1) = record["columns"], record["rows"]
    return {
        "c0": c0,
        "r0": r0,
        "nx": c1 - c0 + 1,
        "ny": r1 - r0 + 1,
        "times": np.load(binned / "time.npy"),
        "frame": ccd.frame_wcs(fits.Header.fromstring((binned / "wcs.txt").read_text())),
    }


def mosaic_wcs(info: dict[str, Any]) -> Any:
    r0, c0 = info["r0"], info["c0"]
    return info["frame"].slice((slice(r0 - 1, r0 - 1 + info["ny"]), slice(c0 - 1, c0 - 1 + info["nx"])))


def core_of(x: float, y: float, nx: int, ny: int) -> tuple[int, int]:
    """Core (i, j) of a mosaic pixel, the search's CORE-pixel cores."""
    size = _ccd().CORE
    return int(np.clip(x // size, 0, nx // size - 1)), int(np.clip(y // size, 0, ny // size - 1))


def anchor_core(body: dict[str, Any], info: dict[str, Any], nx: int, ny: int) -> tuple[int, int]:
    """Core of a body's Horizons t0 pixel, the census (column, row) in mosaic coordinates."""
    return core_of(body["column"] - info["c0"], body["row"] - info["r0"], nx, ny)


def anchor_pixel(body: dict[str, Any], info: dict[str, Any], i: int, j: int, size: int) -> tuple[int, int]:
    """A body's Horizons t0 pixel, rounded, in the coordinates of core (i, j); the two-body t0 pixel lies 2 to 3 px
    from it, and the forced score reads the window at the Horizons pixel."""
    return int(np.rint(body["column"] - info["c0"])) - i * size, int(np.rint(body["row"] - info["r0"])) - j * size


def replay_trial(deltas: np.ndarray, velocities: np.ndarray, delta: float, target: np.ndarray) -> tuple[int, float]:
    """Index of the lattice trial at distance delta (to 5e-4 au) whose velocity lies nearest target, and that gap."""
    near = np.nonzero(np.abs(deltas - delta) < 5e-4)[0]
    if len(near) == 0:
        raise SystemExit(f"no lattice trial at {delta} au")
    gaps = np.linalg.norm(velocities[near] - target, axis=1)
    return int(near[np.argmin(gaps)]), float(gaps.min())


def match_peak_row(name: str, table: dict[str, str], peaks: list[dict[str, str]]) -> dict[str, str]:
    """The one retained peak row of a recovered body: same rank in its core, value within 6e-4 and within 20 px."""
    peak, column, row = float(table["peak_score"]), float(table["column"]), float(table["row"])
    hits = [p for p in peaks if p["rank"] == table["peak_rank_in_core"] and abs(float(p["value"]) - peak) < 6e-4]
    hits = [p for p in hits if math.hypot(float(p["column"]) - column, float(p["row"]) - row) < 20]
    if len(hits) != 1:
        raise SystemExit(f"{name}: {len(hits)} retained peak rows match its recovered-table peak")
    return hits[0]


def trial_pixels(wcs: Any, radec: np.ndarray) -> np.ndarray:
    """The pixels of tracks [track, time, 2], each inverted until it has converged itself, as the search does.

    all_world2pix iterates every point of a call until the slowest has converged, so one call for all tracks moves some
    of them by up to 6e-6 px, and over a half pixel."""
    out: np.ndarray = _ccd().invert_tracks(wcs, radec)
    return out


def core_job(job: tuple[Any, ...]) -> dict[str, Any]:
    """The trial lattice of one core; for each body assigned to it the exact and nearest-trial shift patterns, and for
    each replay the lattice trial of the retained peak."""
    workdir, i, j, bodies, replays = job
    ccd = _ccd()
    s19 = ccd.s19
    info = field(Path(workdir))
    times, c0, r0 = info["times"], info["c0"], info["r0"]
    cx0, cy0, sx0, sx1, sy0, sy1 = ccd.core_geometry(i, j, info["nx"], info["ny"])
    wcs = info["frame"].slice((slice(sy0 + r0 - 1, sy1 + r0 - 1), slice(sx0 + c0 - 1, sx1 + c0 - 1)))
    center = np.array([cx0 - sx0 + (ccd.CORE - 1) / 2, cy0 - sy0 + (ccd.CORE - 1) / 2])
    n0 = ccd._unit(*wcs.all_pix2world(center[None, :], 0)[0])
    t0 = 0.5 * (times[0] + times[-1])
    stage2 = Path(workdir) / "stage2"
    tess = s19.tess_positions(stage2, ccd.SECTOR, times)
    tess0 = s19.tess_positions(stage2, ccd.SECTOR, np.array([t0]))[0]
    span = float(times[-1] - times[0])
    east, north = s19._tangent(n0)
    seen: set[bytes] = set()
    deltas: list[float] = []
    shifts: list[np.ndarray] = []
    displacement: list[np.ndarray] = []
    velocity: list[np.ndarray] = []
    for delta in ccd.distance_grid():
        velocities = ccd.velocity_grid(n0, delta, span)
        radec = np.stack([ccd.apparent_radec(times, tess, t0, tess0, n0, delta, v) for v in velocities])
        pix = trial_pixels(wcs, radec) - center
        for k in range(len(velocities)):
            s = np.rint(pix[k]).astype(int)
            key = s.tobytes()
            if key not in seen:
                seen.add(key)
                deltas.append(float(delta))
                shifts.append(s.astype(np.int16))
                displacement.append(pix[k])
                velocity.append(velocities[k])
    trials = np.stack(displacement)
    found: dict[str, dict[str, Any]] = {}
    for name, elements in bodies:
        track = s19.track_pixels(wcs, body_radec(np.asarray([elements]), times, tess)[0])
        at_t0 = s19.track_pixels(wcs, body_radec(np.asarray([elements]), np.array([t0]), tess0[None, :])[0])[0]
        body = track - at_t0
        index, miss = nearest_trial(body, trials)
        found[name] = {"t0": at_t0, "exact": np.rint(body).astype(np.int16), "nearest": index, "miss": miss}
    replayed: dict[str, dict[str, Any]] = {}
    delta_array, velocity_array = np.array(deltas), np.stack(velocity)
    for name, delta, v_east, v_north in replays:
        pick, gap = replay_trial(delta_array, velocity_array, delta, v_east * east + v_north * north)
        replayed[name] = {"index": pick, "gap": gap, "step": float(np.linalg.norm(velocity_array[pick]))}
    return {
        "i": i,
        "j": j,
        "deltas": delta_array,
        "shifts": np.stack(shifts),
        "bodies": found,
        "replays": replayed,
    }


class CoreScorer:
    """The stage 3 images of one core on the GPU: shift-and-add, the empirical null and the normalized map."""

    def __init__(self, workdir: Path, i: int, j: int, variant: str | None, seed: int, shifts: np.ndarray, extra: int):
        import json

        from tess.blind_search import centre_kernel, huber_kappa, matched_filter, score_images

        ccd = _ccd()
        s19 = ccd.s19
        info = field(workdir)
        stage2 = Path(workdir) / "stage2"
        c0, r0 = info["c0"], info["r0"]
        times = info["times"]
        cx0, cy0, sx0, sx1, sy0, sy1 = ccd.core_geometry(i, j, info["nx"], info["ny"])
        cube = np.array(np.load(stage2 / "mosaic.npy", mmap_mode="r")[:, sy0:sy1, sx0:sx1], dtype=np.float64)
        tiles = json.loads((stage2 / "tiles.json").read_text())
        core_raw = np.array([cx0 + c0 + (ccd.CORE - 1) / 2, cy0 + r0 + (ccd.CORE - 1) / 2])
        near = min(tiles, key=lambda t: np.hypot(t["left"] + 69.5 - core_raw[0], t["bottom"] + 69.5 - core_raw[1]))
        grid = np.load(stage2 / "grids.npy")[near["k"]]
        residual, variance = ccd.stage3_background(cube, times, variant or ccd.BACKGROUND3)
        f, w = matched_filter(residual, variance, centre_kernel(grid))
        u = score_images(f, w)
        support = (w > 0).astype(np.float64)
        split = int(np.argmax(np.diff(times))) + 1
        pad = int(max(np.abs(shifts).max(), extra)) + 1
        self.gpu = ccd.GpuStack(u, f, w, support, split, pad)
        self.planes = [np.nan_to_num(a, nan=0.0, posinf=0.0, neginf=0.0) for a in (u, f, w, support)]
        self.kappa = huber_kappa()
        self.min_cover = s19.MIN_COVERAGE * len(times)
        self.window = (cy0 - sy0, cy0 - sy0 + ccd.CORE, cx0 - sx0, cx0 - sx0 + ccd.CORE)
        self.null_mean, self.null_scale = ccd.empirical_null(
            self.gpu, list(shifts.astype(np.int64)), self.window, self.kappa, self.min_cover, seed=seed
        )

    def map(self, shifts: np.ndarray) -> np.ndarray:
        y0, y1, x0, x1 = self.window
        summed = self.gpu.stack(shifts[:, 0], shifts[:, 1]).sum(0)[:, y0:y1, x0:x1].cpu().numpy().astype(np.float64)
        return normalized_map(summed, self.null_mean, self.null_scale, self.kappa, self.min_cover)

    def map_cpu(self, shifts: np.ndarray) -> np.ndarray:
        from tess.blind_search import shift_sum

        y0, y1, x0, x1 = self.window
        acc = np.stack([shift_sum(p, shifts[:, 0], shifts[:, 1])[y0:y1, x0:x1] for p in self.planes])
        return normalized_map(acc, self.null_mean, self.null_scale, self.kappa, self.min_cover)

    def release(self) -> None:
        torch = self.gpu.torch
        del self.gpu
        torch.cuda.empty_cache()


def slow_positions(ccd: int, info: dict[str, Any], workdir: Path) -> tuple[np.ndarray, list[str]]:
    """Mosaic (x, y) pixels (bodies, bins, 2) of the slow-table bodies at the bin times, and names without elements."""
    s19 = _ccd().s19
    names = [r["name"] for r in census.read_tsv(config(ccd)["slow"])]
    loaded = {b["name"]: b for b in census.load_bodies(ccd)}
    have = [n for n in names if n in loaded and np.isfinite(loaded[n]["e"])]
    elements = np.array([[loaded[n][k] for k in ("e", "q", "tp", "node", "peri", "incl")] for n in have])
    times = info["times"]
    tess = s19.tess_positions(Path(workdir) / "stage2", _ccd().SECTOR, times)
    radec = body_radec(elements, times, tess)
    pix = s19.track_pixels(mosaic_wcs(info), radec.reshape(-1, 2)).reshape(radec.shape)
    return pix, [n for n in names if n not in have]


def read_peaks(path: Path) -> list[dict[str, str]]:
    with gzip.open(path, "rt") as handle:
        return [r for r in csv.DictReader(handle, delimiter="\t") if r["statistic"] == "snr"]


def census_bodies(ccd: int, rows: list[dict[str, str]]) -> list[dict[str, Any]]:
    """The in-grid bodies of a CCD with their elements, retained table values, outcomes and retained peak trials."""
    cfg = config(ccd)
    chosen = select_bodies(rows, ccd)
    loaded = {b["name"]: b for b in census.load_bodies(ccd)}
    held = {r["name"]: r for r in census.read_tsv(cfg["recovered"])}
    peaks = read_peaks(cfg["peaks"])
    out = []
    for r in chosen:
        b = loaded[r["name"]]
        table = held[r["name"]]
        peak = float(table["peak_score"])
        replay = None
        if math.isfinite(peak):
            p = match_peak_row(r["name"], table, peaks)
            core = tuple(int(v) for v in p["core"].split(","))
            replay = {
                "core": core,
                "column": int(p["column"]),
                "row": int(p["row"]),
                "delta": float(p["delta_au"]),
                "v_east": float(p["v_east_au_day"]),
                "v_north": float(p["v_north_au_day"]),
            }
        out.append(
            {
                "name": r["name"],
                "elements": [b["e"], b["q"], b["tp"], b["node"], b["peri"], b["incl"]],
                "V": float(table["V"]),
                "predicted_score": float(table["predicted_score"]),
                "recovered": r["outcome"] == "recovered",
                "retained_peak": peak,
                "replay": replay,
                "census_mismatch_px": float(r["mismatch_px"]),
                "column": float(r["column"]),
                "row": float(r["row"]),
            }
        )
    return out


def r_threshold(ccd: int, limits: dict[int, float], shell: int) -> float:
    return limits[shell + 1] if ccd == 3 else limits[0]


def score_ccd(
    ccd: int, workdir: Path, seed: int, stage: str, rows: list[dict[str, str]], report: Any
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    cfg = config(ccd)
    limits = thresholds(ccd)
    bodies = census_bodies(ccd, rows)
    everything = stage == "all"
    if not everything:
        bodies = [b for b in bodies if b["recovered"]]
    info = field(workdir)
    nx, ny = info["nx"], info["ny"]
    ccd_module = _ccd()
    s19 = ccd_module.s19
    size = ccd_module.CORE
    t0 = 0.5 * (info["times"][0] + info["times"][-1])
    tess0 = s19.tess_positions(Path(workdir) / "stage2", ccd_module.SECTOR, np.array([t0]))[0]
    wcs = mosaic_wcs(info)
    for b in bodies:
        position = s19.track_pixels(wcs, body_radec(np.asarray([b["elements"]]), np.array([t0]), tess0[None, :])[0])[0]
        b["core"] = anchor_core(b, info, nx, ny)
        b["horizons_offset_px"] = float(
            math.hypot(position[0] + info["c0"] - b["column"], position[1] + info["r0"] - b["row"])
        )
    cores = {b["core"] for b in bodies} | {b["replay"]["core"] for b in bodies if b["replay"]}
    if everything:
        cores = {(i, j) for i in range(nx // size) for j in range(ny // size)}
    core_list = sorted(cores)
    jobs = [
        (
            str(workdir),
            i,
            j,
            [(b["name"], b["elements"]) for b in bodies if b["core"] == (i, j)],
            [
                (b["name"], b["replay"]["delta"], b["replay"]["v_east"], b["replay"]["v_north"])
                for b in bodies
                if b["replay"] and b["replay"]["core"] == (i, j)
            ],
        )
        for i, j in core_list
    ]
    report(f"ccd {ccd}: {len(bodies)} bodies, {len(core_list)} cores to build")
    built = {(r["i"], r["j"]): r for r in parallel.ordered_map(core_job, jobs, min_items=1)}
    for b in bodies:
        found = built[b["core"]]["bodies"][b["name"]]
        b["exact_shifts"] = found["exact"].astype(np.int64)
        b["nearest_index"] = found["nearest"]
        b["trial_miss_px"] = found["miss"]
        b["t0_core"] = found["t0"]
        b["trial_delta_au"] = float(built[b["core"]]["deltas"][found["nearest"]])
        b["shell"] = ccd_module.shell_of_distance(b["trial_delta_au"])
        if b["replay"]:
            got = built[b["replay"]["core"]]["replays"][b["name"]]
            b["replay"].update(index=got["index"], gap=got["gap"] / got["step"])
    diagnostics: dict[str, Any] = {}
    if everything:
        slow, missing = slow_positions(ccd, info, workdir)
        diagnostics = {"slow_bodies_with_elements": len(slow), "slow_bodies_without_elements": missing}
        allowed = parallel.ordered_map(allowed_job, [(slow, b["exact_shifts"], (ny, nx)) for b in bodies], min_items=1)
        for b, mask in zip(bodies, allowed, strict=True):
            b["admitted_fraction"] = float(mask.mean())
        pools = draw_pool(seed, allowed)
        for b, pool in zip(bodies, pools, strict=True):
            b["pool"] = pool
            b["pool_core"] = np.stack([pool[:, 0] // size, pool[:, 1] // size], axis=1).clip(0, nx // size - 1)
            b["null"] = np.full(len(pool), np.nan)
        report(f"ccd {ccd}: {diagnostics}; admitted {[round(b['admitted_fraction'], 3) for b in bodies]}")
    null_seed = getattr(ccd_module, cfg["seed_name"])
    extra = max([int(np.abs(b["exact_shifts"]).max()) for b in bodies] + [0])
    for i, j in core_list:
        here = [b for b in bodies if b["core"] == (i, j)]
        replays = [b for b in bodies if b["replay"] and b["replay"]["core"] == (i, j)]
        if not here and not replays and not everything:
            continue
        built_core = built[(i, j)]
        scorer = CoreScorer(workdir, i, j, cfg["variant"], null_seed, built_core["shifts"], extra)
        for b in here:
            x, y = anchor_pixel(b, info, i, j, size)
            nearest_shifts = built_core["shifts"][b["nearest_index"]].astype(np.int64)
            z = scorer.map(nearest_shifts)
            b["forced_nearest"] = float(window_max(z, np.array([x]), np.array([y]))[0])
            z_cpu = scorer.map_cpu(nearest_shifts)
            cpu = float(window_max(z_cpu, np.array([x]), np.array([y]))[0])
            b["gpu_cpu_delta"] = abs(b["forced_nearest"] - cpu) if math.isfinite(cpu) else math.nan
            b["t0_xy"] = (x + i * size, y + j * size)
            if everything:
                z_exact = scorer.map(b["exact_shifts"])
                b["forced_exact"] = float(window_max(z_exact, np.array([x]), np.array([y]))[0])
            report(
                f"ccd {ccd} core {i},{j} {b['name']}: nearest {b['forced_nearest']:.4f} cpu delta {b['gpu_cpu_delta']}"
            )
        for b in replays:
            rep = b["replay"]
            z = scorer.map(built_core["shifts"][rep["index"]].astype(np.int64))
            x, y = anchor_pixel(rep, info, i, j, size)
            b["replay_score"] = value_at(z, x, y)
            report(f"ccd {ccd} core {i},{j} {b['name']}: replay {b['replay_score']:.4f} peak {b['retained_peak']:.4f}")
        if everything:
            for b in bodies:
                pick = np.nonzero((b["pool_core"][:, 0] == i) & (b["pool_core"][:, 1] == j))[0]
                if len(pick) == 0:
                    continue
                z = scorer.map(b["exact_shifts"])
                b["null"][pick] = window_max(z, b["pool"][pick, 0] - i * size, b["pool"][pick, 1] - j * size)
        scorer.release()
        report(f"ccd {ccd} core {i},{j} done")
    rows_out = []
    for b in bodies:
        shell = b["shell"]
        record: dict[str, Any] = {
            "ccd": ccd,
            "name": b["name"],
            "V": b["V"],
            "predicted_score": b["predicted_score"],
            "R": r_threshold(ccd, limits, shell),
            "forced_nearest": b["forced_nearest"],
            "recovered": b["recovered"],
            "retained_peak": b["retained_peak"],
            "core": f"{b['core'][0]},{b['core'][1]}",
            "t0_x": b["t0_xy"][0],
            "t0_y": b["t0_xy"][1],
            "trial_delta_au": b["trial_delta_au"],
            "shell": shell + 1,
            "trial_miss_px": b["trial_miss_px"],
            "census_mismatch_px": b["census_mismatch_px"],
            "gpu_cpu_delta": b["gpu_cpu_delta"],
            "horizons_offset_px": b["horizons_offset_px"],
        }
        if "replay_score" in b:
            record["replay_score"] = b["replay_score"]
            record["replay_gap"] = b["replay"]["gap"]
        if math.isfinite(b["retained_peak"]):
            record["nearest_over_peak"] = b["forced_nearest"] / b["retained_peak"]
        if everything:
            finite = b["null"][np.isfinite(b["null"])]
            if len(finite) < NULL_POSITIONS:
                raise SystemExit(f"{b['name']}: {len(finite)} finite null scores of {NULL_POSITIONS} needed")
            null = finite[:NULL_POSITIONS]
            exact = b["forced_exact"]
            record.update(
                forced_exact=exact,
                difference=exact - b["forced_nearest"],
                p=p_value(exact, null) if math.isfinite(exact) else math.nan,
                p_nearest=p_value(b["forced_nearest"], null) if math.isfinite(b["forced_nearest"]) else math.nan,
                exact_over_predicted=predicted_ratio(exact, b["predicted_score"]),
                admitted_fraction=b["admitted_fraction"],
            )
        rows_out.append(record)
    return rows_out, diagnostics


def format_row(r: dict[str, Any], fs1_failed: bool = False) -> str:
    verdicts = body_verdicts(r, fs1_failed)
    text = " ".join(f"{k}:{v}" for k, v in sorted(verdicts.items())) or "-"

    def num(key: str, digits: int = 4) -> str:
        return f"{r[key]:.{digits}f}" if key in r else "-"

    values = {
        "ccd": str(r["ccd"]),
        "name": r["name"],
        "V": f"{r['V']:.3f}",
        "predicted_score": f"{r['predicted_score']:.1f}",
        "R": f"{r['R']:.3f}",
        "forced_nearest": num("forced_nearest"),
        "forced_exact": num("forced_exact"),
        "difference": num("difference"),
        "p": num("p", 6),
        "verdict": text,
        "core": r["core"],
        "t0_x": str(r["t0_x"]),
        "t0_y": str(r["t0_y"]),
        "retained_peak": f"{r['retained_peak']:.4f}" if math.isfinite(r["retained_peak"]) else "-",
        "replay_score": num("replay_score"),
        "replay_gap": num("replay_gap", 6),
        "nearest_over_peak": num("nearest_over_peak", 3),
        "trial_delta_au": f"{r['trial_delta_au']:.3f}",
        "shell": str(r["shell"]),
        "trial_miss_px": f"{r['trial_miss_px']:.4f}",
        "census_mismatch_px": f"{r['census_mismatch_px']:.4f}",
        "exact_over_predicted": num("exact_over_predicted", 3),
        "p_nearest": num("p_nearest", 6),
        "admitted_fraction": num("admitted_fraction", 4),
        "gpu_cpu_delta": f"{r['gpu_cpu_delta']:.2e}",
        "horizons_offset_px": f"{r['horizons_offset_px']:.3f}",
    }
    return "\t".join(values[c] for c in COLUMNS) + "\n"


def tally(labels: list[str]) -> str:
    return ", ".join(f"{labels.count(k)} {k}" for k in (HOLDS, FAILS, INCONCLUSIVE, UNTESTED) if k in labels) or "none"


def aggregate(labels: list[str]) -> str:
    """Holds when every tested body holds, fails when one fails, else inconclusive; untested bodies enter no count."""
    tested = [x for x in labels if x != UNTESTED]
    if FAILS in tested:
        return FAILS
    if not tested:
        return UNTESTED
    return INCONCLUSIVE if INCONCLUSIVE in tested else HOLDS


def summary_lines(rows: list[dict[str, Any]], stage: str) -> list[str]:
    lines = []
    recovered = [r for r in rows if r["recovered"]]
    fs1 = [verdict_fs1(r.get("replay_score", math.nan), r["retained_peak"]) for r in recovered]
    lines.append(
        f"FS-1: {aggregate(fs1)}; "
        + "; ".join(
            f"{r['name']} replay {r.get('replay_score', math.nan):.4f} peak {r['retained_peak']:.4f} "
            f"gap {r.get('replay_gap', math.nan):.2e} nearest {r['forced_nearest']:.4f} "
            f"nearest/peak {r['forced_nearest'] / r['retained_peak']:.3f}"
            for r in recovered
        )
    )
    if stage != "all":
        lines.append("FS-2 to FS-4 untested")
        return lines
    if fs1_failed(rows):
        lines.append("FS-2 to FS-4 untested: FS-1 fails")
        return lines
    fs2 = [verdict_fs2(r["forced_nearest"], r["forced_exact"]) for r in rows]
    lines.append(
        f"FS-2: {aggregate(fs2)} ({tally(fs2)}); largest difference "
        f"{max((abs(r['difference']) for r in rows if math.isfinite(r['difference'])), default=math.nan):.4f}"
    )
    rest = [r for r in rows if not r["recovered"]]
    fs3 = [verdict_fs3(r["forced_nearest"], r["R"]) for r in rest]
    over = [r["name"] for r, v in zip(rest, fs3, strict=True) if v == FAILS]
    lines.append(f"FS-3: {aggregate(fs3)} ({tally(fs3)}); at or above R: {over}")
    deep = [r for r in rest if r["predicted_score"] >= FS4_DEEP_PREDICTED]
    labels = [verdict_fs4_deep(r["forced_exact"], r["predicted_score"], r["p"]) for r in deep]
    faint = faint_count(rows)
    lines.append(
        f"FS-4: deep {aggregate(labels)} ({tally(labels)}), faint at p <= {FS4_P}: {faint} "
        f"({'holds' if faint <= FS4_FAINT_MAX else 'fails'}); "
        + "; ".join(f"{r['name']} ratio {r['exact_over_predicted']:.3f} p {r['p']:.6f}" for r in deep)
    )
    return lines


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    qrng_seeds.add_seed_argument(
        parser, "--seed-ccd3", required=True, help="qrng:<draw>#<index> of the CCD 3 null positions"
    )
    qrng_seeds.add_seed_argument(
        parser, "--seed-ccd4", required=True, help="qrng:<draw>#<index> of the CCD 4 null positions"
    )
    parser.add_argument("--workdir3", type=Path, required=True)
    parser.add_argument("--workdir4", type=Path, required=True)
    parser.add_argument("--stage", choices=("fs1", "all"), default="all")
    parser.add_argument("--out", type=Path, default=HERE / "in-grid-forced-scores")
    a = parser.parse_args()
    if (a.seed_ccd3, a.seed_ccd4) not in RECORDED_NULL_VALUES:
        print(f"seeds differ from the retained run {RECORDED_NULL_DRAW}: {RECORDED_NULL_VALUES}", flush=True)
    rows = census.read_tsv(census.OUT_BODIES)
    a.out.mkdir(parents=True, exist_ok=True)
    results: list[dict[str, Any]] = []
    notes: list[str] = []
    for ccd, workdir, seed in ((3, a.workdir3, a.seed_ccd3), (4, a.workdir4, a.seed_ccd4)):
        got, diagnostics = score_ccd(ccd, workdir, seed, a.stage, rows, lambda text: print(text, flush=True))
        results += got
        if diagnostics:
            notes.append(f"ccd {ccd} exclusion: {diagnostics}")
    name = "forced-scores.tsv" if a.stage == "all" else "fs1-scores.tsv"
    failed = fs1_failed(results)
    (a.out / name).write_text("\t".join(COLUMNS) + "\n" + "".join(format_row(r, failed) for r in results))
    summary = summary_lines(results, a.stage) + notes
    (a.out / ("summary.txt" if a.stage == "all" else "fs1-summary.txt")).write_text("\n".join(summary) + "\n")
    (a.out / "forced-scores.seed").write_text(
        f"ccd3\t{a.seed_ccd3_source}\t{a.seed_ccd3}\nccd4\t{a.seed_ccd4_source}\t{a.seed_ccd4}\n"
    )
    print("\n".join(summary))


if __name__ == "__main__":
    main()
