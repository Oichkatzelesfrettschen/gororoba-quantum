#!/usr/bin/env python3
"""Cross-sector family search of the stage 3 candidate (PREDICTIONS-blind-s19-candidate-cross-sector.md, Method).

search DIR            family trials over the dilated midpoint pixels of one cutout directory, forward and time
                      reversed; writes peaks-forward.tsv, peaks-reverse.tsv and threshold.txt.
followup DIR59 DIR73 SEED
                      forced scores of the sector 59 peaks' family members along their sector 73 tracks and the
                      single-track p-value against random family-shaped tracks of the sector 73 cube.
inject DIR FLUX N     N injections of FLUX e/s along family tracks into a copy of the cube, scored like search.
inject73 DIR73 SEED FLUX N
                      N injections of FLUX e/s along family tracks into a copy of a sector 73 cube, each scored like
                      the follow-up against the same random-track null; the power of the follow-up.
trials DIR            distinct trial counts and searched pixels of the forward and time-reversed passes (CPU only).
forced DIR            the forced read of a family that stays one bundle of tracks: the largest forced score over the
                      members at the family's own place, forward and time reversed, ranked among the same statistic
                      at every integer offset of the bundle up to 24 px, outside the exclusion about the place; writes
                      forced-places.tsv and forced.tsv.
inject1 DIR FLUX N    N injections of FLUX e/s, one track in one copy of the cube each, at N places displaced from
                      the family's own, each read like forced at its place; FLUX 0 reads the places uninjected.
                      With --own every injection lies at the family's own place, on the pixels as they are, and the
                      table is injections1-own-FLUX.tsv.
                      With --places=FILE the members and places are the rows of FILE (a table of clear), and
                      the table is injections1-STEM-FLUX.tsv for the file's stem.
clear DIR N           clear-places.tsv of a masked DIR: for each of N evenly spaced members the nearest place of the
                      registered ring where its track meets no masked pixel.
                      With --assign, maximize the number of distinct clear places jointly and write assigned-places.tsv.
mask DIR OUT T G      a copy of DIR at OUT with every pixel whose median over the bins exceeds T e/s, grown by G px,
                      empty in every bin; forced, inject1 and subtract read OUT like any cutout directory.
subtract DIR FLUX N   FLUX e/s subtracted along each of N member tracks at the family's own place; the track's score
                      there, ranked from below among its scores at the far places; writes subtracted-own-FLUX.tsv.

SEED is qrng:<draw>#<index> (or repro:<integer> for a retained run) and seeds the random-track null; the output names
carry the draw index.

A cutout directory holds cube.npy (bins, ny, nx), time.npy, origin.json and family.npz (params, pixels); pixels are
0-based cutout (x, y) per member and bin. A trial is the distinct integer shift sequence of a member track about the
track's position at the sector's mid time; the output pixel of a trial is the track's midpoint pixel.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE.parents[2] / "gororoba_quantum"))

import qrng_seeds  # noqa: E402

SIGMA_PX = 0.8
KERNEL_HALF = 5
DILATE_PX = 2
TOP_PEAKS = 50
FOLLOW_TOP = 3
MEMBER_TOLERANCE_PX = 1.0
RANDOM_TRACKS = 1000
RANDOM_OFFSET_PX = 24
RANDOM_EXCLUDE_PX = 3
FORCED_HALF = 1
ALPHA = 0.01
PLAIN_LIMIT = 3
# Beyond the patch a source of sigma 0.8 px still reaches a pixel through the matched filter: the response of the
# kernel to itself is 3e-2 at 3 px, 2e-3 at 4 px, 6e-5 at 5 px and 8e-7 at 6 px of its peak.
BUNDLE_MARGIN_PX = 2
# The offsets (dx, dy) of the injected places: 16 places on the square of Chebyshev radius 16 px.
INJECT_PLACES = (
    (16, 0),
    (-16, 0),
    (0, 16),
    (0, -16),
    (16, 16),
    (16, -16),
    (-16, 16),
    (-16, -16),
    (16, 8),
    (16, -8),
    (-16, 8),
    (-16, -8),
    (8, 16),
    (8, -16),
    (-8, 16),
    (-8, -16),
)
INJECT_RADIUS_PX = 2
CHUNK_MEMBERS = 16384
CHUNK_THREADS = 8


def _ccd():
    """The stage 3 machinery of blind_search_ccd.py, imported when a GPU route needs it."""
    import blind_search_ccd as ccd

    return ccd


def gaussian_kernel(sigma: float = SIGMA_PX, half: int = KERNEL_HALF) -> np.ndarray:
    """The (2 half + 1)^2 Gaussian matched-filter kernel of unit sum."""
    axis = np.arange(-half, half + 1, dtype=np.float64)
    k = np.exp(-(axis[None, :] ** 2 + axis[:, None] ** 2) / (2.0 * sigma * sigma))
    return k / k.sum()


def load_dir(directory: Path) -> dict:
    d = Path(directory)
    family = np.load(d / "family.npz")
    cube = np.load(d / "cube.npy")
    # The cutout grid keeps empty 3 h bins (the orbit gap) as NaN images; the stage 3 orbit split is the largest step
    # of the bin times, so those bins leave the cube, the times and the tracks together.
    keep = np.isfinite(cube).any(axis=(1, 2))
    return {
        "dir": d,
        "cube": cube[keep],
        "times": np.load(d / "time.npy").astype(np.float64)[keep],
        "origin": json.loads((d / "origin.json").read_text()),
        "params": np.asarray(family["params"], dtype=np.float64),
        # float32 as stored: a float64 copy of 1.9 million members' tracks is 6 GB, and every use upcasts per chunk.
        "pixels": np.asarray(family["pixels"])[:, keep],
    }


def interpolate_tracks(pixels: np.ndarray, times: np.ndarray, at: np.ndarray) -> np.ndarray:
    """Each member's (x, y) track linearly interpolated from the bin times to the times at; (members, len(at), 2).

    np.interp's arithmetic, vectorized over members: slope (fp[j+1] - fp[j]) / (xp[j+1] - xp[j]) times (x - xp[j]) plus
    fp[j] on xp[j] <= x < xp[j+1], fp[j] where x equals xp[j], and the end values outside or at the ends."""
    xp = np.asarray(times, dtype=np.float64)
    x = np.asarray(at, dtype=np.float64)
    fp = np.asarray(pixels, dtype=np.float64)
    if len(xp) == 1:
        return np.repeat(fp[:, :1, :], len(x), axis=1)
    j = np.clip(np.searchsorted(xp, x, side="right") - 1, 0, len(xp) - 2)
    lo = fp[:, j, :]
    out = (fp[:, j + 1, :] - lo) / (xp[j + 1] - xp[j])[None, :, None] * (x - xp[j])[None, :, None] + lo
    exact = x == xp[j]
    out[:, exact, :] = lo[:, exact, :]
    out[:, x <= xp[0], :] = fp[:, :1, :]
    out[:, x >= xp[-1], :] = fp[:, -1:, :]
    return out


def build_trials(pixels: np.ndarray, times: np.ndarray, at: np.ndarray, t0: float):
    """Distinct integer shift sequences of the members about their position at t0.

    pixels (members, bins, 2) sit at times; the tracks are read at the times at (the bin times, or their time
    reversal). Returns (shifts, members_of, reference, usable): shifts a list of (len(at), 2) int arrays (dx, dy) in
    first-seen order, members_of the member indices of each trial, reference (members, 2) the position at t0, and
    usable the boolean mask of members with a finite track on every bin (the others are dropped).
    """
    count = pixels.shape[0]
    usable = np.zeros(count, dtype=bool)
    reference = np.full((count, 2), np.nan)
    wanted = np.concatenate([[t0], at])

    def rounded(a: int) -> np.ndarray:
        """The rounded shifts of the usable members of one chunk, a row each; writes only the chunk's own places."""
        part = pixels[a : a + CHUNK_MEMBERS]
        ok = np.isfinite(part).all(axis=(1, 2))
        usable[a : a + len(part)] = ok
        tracks = interpolate_tracks(part if ok.all() else part[ok], times, wanted)
        ref = tracks[:, 0].copy()
        reference[a + np.nonzero(ok)[0]] = ref
        s = tracks[:, 1:]
        s -= ref[:, None]
        np.rint(s, out=s)
        if s.size and max(s.max(), -s.min()) > np.iinfo(np.int16).max:
            raise ValueError("a member's shift exceeds the int16 range")
        return s.astype(np.int16).reshape(len(s), 2 * len(at))

    # Only the rounded shifts are kept (int16), so memory stays near the stored float32 tracks for a family of millions.
    # NumPy releases the interpreter lock in these loops, so threads share the one large array.
    with ThreadPoolExecutor(min(CHUNK_THREADS, len(os.sched_getaffinity(0)))) as pool:
        rows = np.concatenate(list(pool.map(rounded, range(0, count, CHUNK_MEMBERS))) or [np.empty((0, 2), np.int16)])
    if not len(rows):
        return [], [], reference, usable
    members = np.nonzero(usable)[0]
    # A row of integers as one value of raw bytes: equal rows have equal bytes, and one comparison replaces one for
    # each column. The order of the groups differs from that of the columns and is replaced by first appearance below.
    _, first, inverse = np.unique(
        rows.view(np.dtype((np.void, rows.shape[1] * 2)))[:, 0], return_index=True, return_inverse=True
    )
    unique = rows[first]
    order = np.argsort(first, kind="stable")
    rank = np.empty_like(order)
    rank[order] = np.arange(len(order))
    trial_of = rank[np.asarray(inverse).ravel()]
    shifts = [unique[k].reshape(len(at), 2).astype(np.int64) for k in order]
    grouped = members[np.argsort(trial_of, kind="stable")]
    bounds = np.cumsum(np.bincount(trial_of, minlength=len(order)))[:-1]
    members_of = [g.tolist() for g in np.split(grouped, bounds)]
    return shifts, members_of, reference, usable


def search_mask(reference: np.ndarray, usable: np.ndarray, shape: tuple[int, int], dilate: int = DILATE_PX):
    """Boolean (ny, nx) mask of the usable members' rounded midpoint pixels dilated by dilate px (square), and its
    bounding window (y0, y1, x0, x1)."""
    from scipy.ndimage import binary_dilation

    mask = np.zeros(shape, dtype=bool)
    pts = np.rint(reference[usable]).astype(int)
    ok = (pts[:, 0] >= 0) & (pts[:, 0] < shape[1]) & (pts[:, 1] >= 0) & (pts[:, 1] < shape[0])
    mask[pts[ok, 1], pts[ok, 0]] = True
    mask = binary_dilation(mask, structure=np.ones((2 * dilate + 1, 2 * dilate + 1), dtype=bool))
    ys, xs = np.nonzero(mask)
    if len(ys) == 0:
        raise ValueError("no usable member midpoint lies on the cutout")
    return mask, (int(ys.min()), int(ys.max()) + 1, int(xs.min()), int(xs.max()) + 1)


def rank_p_value(score: float, null_scores: np.ndarray) -> float:
    """Single-track p-value (1 + #null >= score) / (1 + n) over the finite null scores; NaN null scores are dropped,
    and a NaN score has no p-value (NaN)."""
    if not np.isfinite(score):
        return float("nan")
    null = np.asarray(null_scores, dtype=np.float64)
    null = null[np.isfinite(null)]
    return float((1 + np.count_nonzero(null >= score)) / (1 + len(null)))


def sector73_members(near, match: np.ndarray, usable: np.ndarray) -> list[int]:
    """The distinct usable sector 73 members matched by the sector 59 members near, in first-seen order; two sector 59
    members can match one sector 73 member, whose track then counts once in the Bonferroni factor."""
    return list(dict.fromkeys(int(match[m]) for m in near if match[m] >= 0 and usable[match[m]]))


def peak_p73(p_members: list[float]) -> float:
    """The smallest single-track p-value times the member count, capped at 1."""
    if not p_members:
        return 1.0
    return float(min(1.0, min(p_members) * len(p_members)))


def members_near_peak(
    pixels: np.ndarray,
    times: np.ndarray,
    t0: float,
    peak_xy: tuple[int, int],
    best: int,
    tol: float = MEMBER_TOLERANCE_PX,
):
    """Members whose track lies within tol px at every bin of the peak's track (the best trial's shift sequence placed
    on the peak pixel). Returns (indices, fallback): fallback is True when none qualifies and the single nearest
    member is returned instead."""
    usable = np.isfinite(pixels).all(axis=(1, 2))
    ref = interpolate_tracks(pixels[best : best + 1], times, np.array([t0]))[0, 0]
    shifts = np.rint(pixels[best] - ref[None, :])
    track = shifts + np.asarray(peak_xy, dtype=np.float64)[None, :]
    dist = np.full(pixels.shape[0], np.inf)
    dist[usable] = np.linalg.norm(pixels[usable] - track[None], axis=2).max(axis=1)
    near = np.nonzero(dist <= tol)[0]
    if len(near):
        return [int(i) for i in near], False
    return [int(np.argmin(dist))], True


def match_members(params_a: np.ndarray, params_b: np.ndarray) -> np.ndarray:
    """For each row of params_a the index of the equal row of params_b (-1 when absent)."""
    index = {tuple(row): i for i, row in enumerate(np.round(params_b, 9).tolist())}
    return np.array([index.get(tuple(row), -1) for row in np.round(params_a, 9).tolist()], dtype=np.int64)


def random_track_draws(seed: int, members: np.ndarray, count: int = RANDOM_TRACKS):
    """count (member, dx, dy) draws: a random member and a midpoint offset uniform in the square of
    RANDOM_OFFSET_PX px, outside the Chebyshev radius RANDOM_EXCLUDE_PX; the draw order is fixed by seed."""
    rng = np.random.default_rng(seed)
    out: list[tuple[int, float, float]] = []
    while len(out) < count:
        m = int(members[rng.integers(len(members))])
        off = rng.uniform(-RANDOM_OFFSET_PX, RANDOM_OFFSET_PX, size=2)
        if np.max(np.abs(off)) <= RANDOM_EXCLUDE_PX:
            continue
        out.append((m, float(off[0]), float(off[1])))
    return out


def gaussian_inject(cube: np.ndarray, tracks: np.ndarray, flux: float, sigma: float = SIGMA_PX) -> np.ndarray:
    """A copy of cube with flux e/s of unit-sum Gaussian PSF added at each track's (x, y) per bin (NaN bins stay)."""
    out = cube.copy()
    ny, nx = out.shape[1:]
    half = KERNEL_HALF
    yy, xx = np.mgrid[-half : half + 1, -half : half + 1]
    for track in tracks:
        for t, (x, y) in enumerate(track):
            i, j = int(np.rint(x)), int(np.rint(y))
            if not (half <= i < nx - half and half <= j < ny - half):
                continue
            psf = np.exp(-((xx + i - x) ** 2 + (yy + j - y) ** 2) / (2.0 * sigma * sigma))
            psf /= 2.0 * np.pi * sigma * sigma
            patch = out[t, j - half : j + half + 1, i - half : i + half + 1]
            patch += flux * psf
    return out


def _search_pass(data: dict, cube: np.ndarray, reverse: bool, verbose: bool = True) -> dict:
    """Normalized score map of the family trials over the dilated midpoint pixels, forward or time reversed."""
    ccd = _ccd()
    from tess.blind_search import centre_kernel, huber_kappa, matched_filter, score_images  # noqa: F401

    times = data["times"]
    t0 = 0.5 * (times[0] + times[-1])
    at = 2.0 * t0 - times[::-1] if reverse else times
    cube_p = np.asarray(cube[::-1] if reverse else cube, dtype=np.float64)
    shifts, members_of, reference, usable = build_trials(data["pixels"], times, at, t0)
    mask, window = search_mask(reference, usable, cube_p.shape[1:])
    residual, variance = ccd.stage3_background(cube_p, at, ccd.BACKGROUND3)
    f, w = matched_filter(residual, variance, gaussian_kernel())
    u = score_images(f, w)
    support = (w > 0).astype(np.float64)
    split = int(np.argmax(np.diff(at))) + 1
    pad = int(max(np.max(np.abs(s)) for s in shifts)) + 1
    gpu = ccd.GpuStack(u, f, w, support, split, pad)
    kappa = huber_kappa()
    import blind_search_s19 as s19

    from tess.blind_search import MAD_TO_SIGMA  # noqa: F401

    min_cover = s19.MIN_COVERAGE * len(at)
    maps = ccd.fused_search(gpu, shifts, window, kappa, min_cover)
    null_mean, null_scale = ccd.empirical_null(gpu, shifts, window, kappa, min_cover)
    y0, y1, x0, x1 = window
    shape = cube_p.shape[1:]
    full = {}
    for name in ("robust", "orbit1", "orbit2", "share_r"):
        a = np.full(shape, np.nan)
        a[y0:y1, x0:x1] = maps[name]
        full[name] = a
    trial = np.full(shape, -1, dtype=np.int64)
    trial[y0:y1, x0:x1] = maps["trial_r"]
    snr = np.full(shape, np.nan)
    snr[y0:y1, x0:x1] = (maps["robust"] - null_mean) / null_scale
    snr[~mask] = np.nan
    full["snr"], full["trial"] = snr, trial
    full.update(mask=mask, window=window, members_of=members_of, shifts=shifts, usable=usable, reference=reference)
    return full


def _write_peaks(path: Path, res: dict, origin: dict) -> list:
    from tess.blind_search import local_peaks

    snr = res["snr"]
    peaks = local_peaks(snr, np.isfinite(snr))[:TOP_PEAKS]
    lines = ["rank\tscore\tx\ty\tcolumn\trow\tbest_member\tmembers_in_trial\trobust\torbit1\torbit2\n"]
    for rank, (v, x, y) in enumerate(peaks, start=1):
        trial = int(res["trial"][y, x])
        members = res["members_of"][trial]
        lines.append(
            f"{rank}\t{v:.4f}\t{x}\t{y}\t{x + origin['column0']}\t{y + origin['row0']}\t{members[0]}\t{len(members)}\t"
            f"{res['robust'][y, x]:.4f}\t{res['orbit1'][y, x]:.4f}\t{res['orbit2'][y, x]:.4f}\n"
        )
    Path(path).write_text("".join(lines))
    return peaks


def search_cmd(directory: Path) -> None:
    start = time.time()
    data = load_dir(directory)
    out = Path(directory)
    fwd = _search_pass(data, data["cube"], reverse=False)
    peaks_f = _write_peaks(out / "peaks-forward.tsv", fwd, data["origin"])
    rev = _search_pass(data, data["cube"], reverse=True)
    peaks_r = _write_peaks(out / "peaks-reverse.tsv", rev, data["origin"])
    r_value = float(np.nanmax(rev["snr"]))
    wall = time.time() - start
    (out / "threshold.txt").write_text(
        f"R\t{r_value:.4f}\nforward_max\t{float(np.nanmax(fwd['snr'])):.4f}\ntrials\t{len(fwd['shifts'])}\n"
        f"members_usable\t{int(fwd['usable'].sum())}\nmembers_total\t{len(fwd['usable'])}\nwall_seconds\t{wall:.1f}\n"
    )
    print(
        f"R={r_value:.4f} forward_top={peaks_f[0][0] if peaks_f else float('nan'):.4f} "
        f"reverse_top={peaks_r[0][0] if peaks_r else float('nan'):.4f} trials={len(fwd['shifts'])} wall={wall:.1f}s"
    )


def _read_threshold(directory: Path) -> float:
    for line in (Path(directory) / "threshold.txt").read_text().splitlines():
        key, _, value = line.partition("\t")
        if key == "R":
            return float(value)
    raise SystemExit("threshold.txt has no R line")


def _read_peaks(path: Path) -> list[dict]:
    rows = Path(path).read_text().splitlines()
    head = rows[0].split("\t")
    return [dict(zip(head, r.split("\t"), strict=True)) for r in rows[1:]]


def _forced_scorer(d73: dict, cube: np.ndarray):
    """(forced, usable): forced(m, ox, oy) is the normalized robust score of member m's sector 73 track in cube,
    midpoint at its reference pixel plus the offset, the largest over the 3 x 3 pixels about it; usable masks the
    members with a finite track on every bin."""
    ccd = _ccd()
    import blind_search_s19 as s19

    from tess.blind_search import huber_kappa, matched_filter, score_images

    times73 = d73["times"]
    t0_73 = 0.5 * (times73[0] + times73[-1])
    cube = np.asarray(cube, dtype=np.float64)
    residual, variance = ccd.stage3_background(cube, times73, ccd.BACKGROUND3)
    f, w = matched_filter(residual, variance, gaussian_kernel())
    u = score_images(f, w)
    shifts_list, _, reference, usable = build_trials(d73["pixels"], times73, times73, t0_73)
    pad = int(max(np.max(np.abs(s)) for s in shifts_list)) + 1
    split = int(np.argmax(np.diff(times73))) + 1
    gpu = ccd.GpuStack(u, f, w, (w > 0).astype(np.float64), split, pad)
    kappa = huber_kappa()
    min_cover = s19.MIN_COVERAGE * len(times73)
    ny, nx = cube.shape[1:]
    window = (0, ny, 0, nx)
    null_mean, null_scale = ccd.empirical_null(gpu, shifts_list, window, kappa, min_cover)

    def forced(m: int, ox: float, oy: float) -> float:
        # The normalized robust score of member m's sector 73 shifts, midpoint at its reference pixel plus the offset;
        # the largest over the 3 x 3 pixels about it.
        s = np.rint(d73["pixels"][m] - reference[m][None, :]).astype(np.int64)
        cx, cy = int(np.rint(reference[m, 0] + ox)), int(np.rint(reference[m, 1] + oy))
        if not (FORCED_HALF <= cx < nx - FORCED_HALF and FORCED_HALF <= cy < ny - FORCED_HALF):
            return float("nan")
        acc = gpu.stack(s[:, 0], s[:, 1]).sum(0)
        ys, xs = slice(cy - FORCED_HALF, cy + FORCED_HALF + 1), slice(cx - FORCED_HALF, cx + FORCED_HALF + 1)
        ok = (acc[3, ys, xs] >= min_cover) & (acc[2, ys, xs] > 0)
        root = gpu.torch.sqrt(gpu.torch.clamp(acc[2, ys, xs], min=1e-30))
        robust = (acc[0, ys, xs] / (np.sqrt(kappa) * root)).cpu().numpy()
        z = (robust - null_mean[ys, xs]) / null_scale[ys, xs]
        z = np.where(ok.cpu().numpy() & np.isfinite(z), z, -np.inf)
        best = float(z.max())
        return best if np.isfinite(best) else float("nan")

    return forced, usable


def bundle_best(maps, shape: tuple[int, int], reach: int = RANDOM_OFFSET_PX) -> np.ndarray:
    """best[reach + dy, reach + dx]: the largest score over a bundle of tracks moved as one by the offset (dx, dy).

    maps yields, per trial, its score map of the given shape (-inf where a pixel has no score) and the (n, 2)
    integer midpoint pixels (x, y) of the members that share the trial. A place where no member has a score is NaN.
    """
    ny, nx = shape
    side = 2 * reach + 1
    best = np.full((side, side), -np.inf)
    padded = np.full((ny + 2 * reach, nx + 2 * reach), -np.inf)
    for scores, centers in maps:
        padded[reach : reach + ny, reach : reach + nx] = scores
        for cx, cy in np.unique(np.asarray(centers, dtype=np.int64).reshape(-1, 2), axis=0):
            # A midpoint outside the frame still has the places whose offset brings it back in.
            i0, i1 = max(0, -cx), min(side, nx + 2 * reach - cx)
            j0, j1 = max(0, -cy), min(side, ny + 2 * reach - cy)
            if i0 < i1 and j0 < j1:
                part = best[j0:j1, i0:i1]
                np.maximum(part, padded[cy + j0 : cy + j1, cx + i0 : cx + i1], out=part)
    return np.where(np.isfinite(best), best, np.nan)


def bundle_exclusion(shifts: list[np.ndarray], members_of: list[list[int]], centers: np.ndarray) -> int:
    """The Chebyshev radius about a place inside which another placement of the bundle reads a pixel of it in the
    same bin: the largest spread of the bundle's stacked pixels in one bin on one axis, the 3 x 3 patch of the
    forced score on both placements, the exclusion of the random-track null, and BUNDLE_MARGIN_PX.

    shifts and members_of are the trials of build_trials for the pass read (forward or time reversed), and centers
    (members, 2) the integer midpoint pixels: a member of a trial stacks the pixel center + shift[t] in bin t.
    """
    low = high = None
    for shift, members in zip(shifts, members_of, strict=True):
        held = centers[members]
        first, last = shift + held.min(axis=0), shift + held.max(axis=0)
        low = first if low is None else np.minimum(low, first)
        high = last if high is None else np.maximum(high, last)
    if low is None or high is None:
        raise ValueError("a bundle without trials has no exclusion")
    return RANDOM_EXCLUDE_PX + 2 * FORCED_HALF + BUNDLE_MARGIN_PX + int((high - low).max())


def interior(scores: np.ndarray, half: int = FORCED_HALF) -> np.ndarray:
    """scores with -inf on the border of width half, where a forced score has no whole patch (as _forced_scorer
    gives no score to a midpoint that close to the edge)."""
    out = np.full(scores.shape, -np.inf)
    out[half : scores.shape[0] - half, half : scores.shape[1] - half] = scores[half:-half, half:-half]
    return out


def plain_controls(text: str) -> int | None:
    """The count of uninjected places that rank at or below ALPHA in the table of inject1 DIR 0 16, or None unless
    the table holds every place of INJECT_PLACES once, each with a finite forward and reversed rank."""
    rows = [line.split("\t") for line in text.splitlines()[1:]]
    try:
        places = [(int(row[1]), int(row[2])) for row in rows]
        ranks = np.array([[float(row[4]), float(row[6])] for row in rows])
        hits = sum(int(row[7]) for row in rows)
    except IndexError, ValueError:
        return None
    if sorted(places) != sorted(INJECT_PLACES) or not np.isfinite(ranks).all():
        return None
    return hits


def outcome(p: float, p_rev: float, plain_hits: int | None) -> str:
    """The outcome of a forced read, the first that applies: unread (a rank is missing or not finite, the
    uninjected places are incomplete (plain_hits None), or PLAIN_LIMIT or more of them rank at or below ALPHA),
    structure (forward and reversed at or below ALPHA), survives (forward alone), not seen."""
    if not (np.isfinite(p) and np.isfinite(p_rev)) or plain_hits is None or plain_hits >= PLAIN_LIMIT:
        return "unread"
    if p <= ALPHA:
        return "structure" if p_rev <= ALPHA else "survives"
    return "not seen"


def place_p_value(best: np.ndarray, at: tuple[int, int], exclude: int) -> tuple[float, float, int]:
    """(score, p, places): the bundle's score at the offset at = (dx, dy), its rank p-value among the scores of the
    places farther than exclude px (Chebyshev) from it, and the count of those places with a score."""
    reach = (best.shape[0] - 1) // 2
    dy, dx = np.mgrid[-reach : reach + 1, -reach : reach + 1]
    far = np.maximum(np.abs(dx - at[0]), np.abs(dy - at[1])) > exclude
    null = best[far & np.isfinite(best)]
    score = float(best[reach + at[1], reach + at[0]])
    if len(null) == 0:
        return score, float("nan"), 0
    return score, rank_p_value(score, null), len(null)


def trial_scores(data: dict, cube: np.ndarray, reverse: bool = False) -> tuple:
    """(maps, shifts, members_of, centers, shape) of the family's distinct shift sequences in cube, forward or time
    reversed: maps yields per sequence the normalized robust score of its stack at every pixel (-inf where a pixel
    has no score) and the members that share it; centers (members, 2) holds the integer midpoint pixels (x, y)."""
    ccd = _ccd()
    import blind_search_s19 as s19

    from tess.blind_search import huber_kappa, matched_filter, score_images

    times = data["times"]
    t0 = 0.5 * (times[0] + times[-1])
    at = 2.0 * t0 - times[::-1] if reverse else times
    cube_p = np.asarray(cube[::-1] if reverse else cube, dtype=np.float64)
    shifts, members_of, reference, usable = build_trials(data["pixels"], times, at, t0)
    if not shifts:
        raise ValueError("no member has a finite track on every bin")
    residual, variance = ccd.stage3_background(cube_p, at, ccd.BACKGROUND3)
    f, w = matched_filter(residual, variance, gaussian_kernel())
    u = score_images(f, w)
    pad = int(max(np.max(np.abs(s)) for s in shifts)) + 1
    split = int(np.argmax(np.diff(at))) + 1
    gpu = ccd.GpuStack(u, f, w, (w > 0).astype(np.float64), split, pad)
    kappa = huber_kappa()
    min_cover = s19.MIN_COVERAGE * len(at)
    shape = cube_p.shape[1:]
    null_mean, null_scale = ccd.empirical_null(gpu, shifts, (0, shape[0], 0, shape[1]), kappa, min_cover)
    centers = np.rint(np.where(usable[:, None], reference, 0.0)).astype(np.int64)

    def maps():
        for shift, members in zip(shifts, members_of, strict=True):
            acc = gpu.stack(shift[:, 0], shift[:, 1]).sum(0)
            ok = ((acc[3] >= min_cover) & (acc[2] > 0)).cpu().numpy()
            root = gpu.torch.sqrt(gpu.torch.clamp(acc[2], min=1e-30))
            z = ((acc[0] / (np.sqrt(kappa) * root)).cpu().numpy() - null_mean) / null_scale
            yield np.where(ok & np.isfinite(z), z, -np.inf), members

    return maps(), shifts, members_of, centers, shape


def forced_map(z: np.ndarray) -> np.ndarray:
    """The forced score of every midpoint pixel of a score map: the largest score over the 3 x 3 pixels about it."""
    from scipy.ndimage import maximum_filter

    return interior(maximum_filter(z, size=2 * FORCED_HALF + 1, mode="constant", cval=-np.inf))


def bundle_places(data: dict, cube: np.ndarray, reverse: bool = False) -> tuple[np.ndarray, int, int]:
    """(best, exclude, trials): bundle_best of the family's forced scores in cube, forward or time reversed, the
    exclusion radius of its places, and the count of distinct shift sequences read. A member's forced score at a
    place is the forced score of _forced_scorer: the normalized robust score of its shifts, the largest over the
    3 x 3 pixels about its moved midpoint."""
    maps, shifts, members_of, centers, shape = trial_scores(data, cube, reverse)
    scored = ((forced_map(z), centers[members]) for z, members in maps)
    return bundle_best(scored, shape), bundle_exclusion(shifts, members_of, centers), len(shifts)


def member_places(scores: np.ndarray, center: np.ndarray, reach: int = RANDOM_OFFSET_PX) -> np.ndarray:
    """grid[reach + dy, reach + dx]: the score of one track's map at its midpoint pixel moved by (dx, dy); NaN where
    the moved midpoint leaves the frame or has no score."""
    ny, nx = scores.shape
    cx, cy = int(center[0]), int(center[1])
    side = 2 * reach + 1
    grid = np.full((side, side), np.nan)
    j0, j1 = max(0, reach - cy), min(side, ny + reach - cy)
    i0, i1 = max(0, reach - cx), min(side, nx + reach - cx)
    if i0 < i1 and j0 < j1:
        part = scores[cy - reach + j0 : cy - reach + j1, cx - reach + i0 : cx - reach + i1]
        grid[j0:j1, i0:i1] = np.where(np.isfinite(part), part, np.nan)
    return grid


def low_rank(grid: np.ndarray, exclude: int) -> tuple[float, float, int]:
    """(score, p_low, places): the score at the middle of grid, the share (1 + places at or below it) / (1 + places)
    among the places farther than exclude px (Chebyshev) from the middle, and the count of those places."""
    reach = (grid.shape[0] - 1) // 2
    dy, dx = np.mgrid[-reach : reach + 1, -reach : reach + 1]
    null = grid[(np.maximum(np.abs(dx), np.abs(dy)) > exclude) & np.isfinite(grid)]
    score = float(grid[reach, reach])
    if len(null) == 0 or not np.isfinite(score):
        return score, float("nan"), len(null)
    return score, float((1 + np.count_nonzero(null <= score)) / (1 + len(null))), len(null)


def forced_cmd(directory: Path) -> None:
    """The forced read of the family's place, forward and time reversed, every place of both passes, and the
    outcome once inject1 DIR 0 16 has read the uninjected places."""
    data = load_dir(directory)
    out = Path(directory)
    reach = RANDOM_OFFSET_PX
    passes = {}
    ranks = {}
    lines = ["pass\tscore\tp\tplaces\texclude_px\ttrials\n"]
    for name, reverse in (("forward", False), ("reverse", True)):
        best, exclude, trials = bundle_places(data, data["cube"], reverse)
        score, p, places = place_p_value(best, (0, 0), exclude)
        passes[name] = best
        lines.append(f"{name}\t{score:.4f}\t{p:.6f}\t{places}\t{exclude}\t{trials}\n")
        ranks[name] = p
        print(f"{name}: score {score:.4f} p {p:.6f} among {places} places, exclusion {exclude} px, {trials} trials")
    tracked = int(np.isfinite(data["pixels"]).all(axis=(1, 2)).sum())
    print(f"members with a track on every bin: {tracked} of {len(data['pixels'])}")
    (out / "forced-members.txt").write_text(f"{tracked}\t{len(data['pixels'])}\n")
    (out / "forced.tsv").write_text("".join(lines))
    plain = out / "injections1-0.tsv"
    if plain.exists():
        hits = plain_controls(plain.read_text())
        verdict = outcome(ranks["forward"], ranks["reverse"], hits)
        (out / "forced-outcome.txt").write_text(f"{verdict}\n")
        counted = (
            "the uninjected places are incomplete" if hits is None else f"{hits} uninjected places at p <= {ALPHA}"
        )
        print(f"outcome: {verdict} ({counted})")
    else:
        print("outcome: needs injections1-0.tsv (run inject1 DIR 0 16 first)")
    rows = ["dx\tdy\tforward\treverse\n"]
    for j in range(2 * reach + 1):
        for i in range(2 * reach + 1):
            rows.append(f"{i - reach}\t{j - reach}\t{passes['forward'][j, i]:.4f}\t{passes['reverse'][j, i]:.4f}\n")
    (out / "forced-places.tsv").write_text("".join(rows))


def inject_places(count: int, own: bool) -> tuple[tuple[int, int], ...]:
    """The first count places of INJECT_PLACES, or the family's own place count times."""
    return ((0, 0),) * count if own else INJECT_PLACES[:count]


def bright_mask(cube: np.ndarray, threshold: float, grow: int) -> np.ndarray:
    """The pixels whose median over the bins with data exceeds threshold e/s, grown by grow px (Chebyshev)."""
    from scipy.ndimage import maximum_filter

    some = (~np.isnan(cube)).any(axis=0)
    median = np.full(cube.shape[1:], -np.inf)
    median[some] = np.nanmedian(cube[:, some], axis=0)
    bright = median > threshold
    return maximum_filter(bright, size=2 * grow + 1, mode="constant", cval=False) if grow else bright


def mask_cmd(directory: Path, out: Path, threshold: float, grow: int) -> None:
    """A copy of a cutout directory with the bright pixels of bright_mask empty in every bin. A masked pixel adds
    no data to the temporal modes, the variance floor or the matched filter. The filter still gives a masked pixel a
    score from the unmasked pixels inside its 11 x 11 kernel, at the weight they carry, and such a bin counts toward
    a track's coverage; a flux injected onto a masked pixel is lost with it. The mask is a function of the pixels'
    medians alone, so it is fixed before any score."""
    import hashlib
    import shutil

    if grow < 0 or threshold <= 0:
        raise SystemExit("mask takes a threshold above 0 and a growth of 0 or more")
    out = Path(out)
    if out.exists():
        raise SystemExit(f"{out} exists; a masked copy is written once")
    source = Path(directory) / "cube.npy"
    cube = np.load(source)
    mask = bright_mask(cube, threshold, grow)
    if mask.all():
        raise SystemExit("the mask covers every pixel")
    out.mkdir(parents=True)
    np.save(out / "cube.npy", np.where(mask[None], np.nan, cube).astype(cube.dtype))
    for name in ("time.npy", "origin.json", "family.npz"):
        shutil.copyfile(Path(directory) / name, out / name)
    record = {
        "source_cube_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "threshold_e_per_s": threshold,
        "grow_px": grow,
        "masked_pixels": int(mask.sum()),
        "pixels": int(mask.size),
        "masked_rows": [int(v) for v in mask.sum(axis=1)],
    }
    (out / "mask.json").write_text(json.dumps(record, indent=1) + "\n")
    print(f"masked {record['masked_pixels']} of {record['pixels']} pixels above {threshold:g} e/s grown by {grow} px")


def ring_places(radius: int = 16) -> list[tuple[int, int]]:
    """Every integer offset (dx, dy) at Chebyshev distance radius, the ring that holds INJECT_PLACES."""
    span = range(-radius, radius + 1)
    return [(dx, dy) for dy in span for dx in span if max(abs(dx), abs(dy)) == radius]


def masked_bins(track: np.ndarray, mask: np.ndarray, at: tuple[int, int]) -> int:
    """The bins in which the 3 x 3 pixels about a track's pixel, moved by at = (dx, dy), hold a masked pixel or
    leave the frame."""
    ny, nx = mask.shape
    padded = np.ones((ny + 2, nx + 2), dtype=bool)
    padded[1:-1, 1:-1] = mask
    x = np.rint(track[:, 0]).astype(np.int64) + at[0]
    y = np.rint(track[:, 1]).astype(np.int64) + at[1]
    inside = (x >= 1) & (x < nx - 1) & (y >= 1) & (y < ny - 1)
    hit = ~inside
    for oy in (-1, 0, 1):
        for ox in (-1, 0, 1):
            hit |= padded[np.clip(y + oy + 1, 0, ny + 1), np.clip(x + ox + 1, 0, nx + 1)]
    return int(hit.sum())


def clear_places(pixels: np.ndarray, mask: np.ndarray, picks: np.ndarray) -> list[tuple[int, int, int, int]]:
    """Per pick k, (dx, dy, masked bins at INJECT_PLACES[k], clear): the place of the ring nearest INJECT_PLACES[k]
    (Chebyshev, then smaller dx, then smaller dy) where the member's track has no masked bin by masked_bins and
    that no earlier pick took; clear is 0, with the registered place kept, when the ring holds none. The rule reads
    the mask and the tracks alone."""
    taken: set[tuple[int, int]] = set()
    rows = []
    for m, (dx0, dy0) in zip(picks, INJECT_PLACES, strict=False):
        order = sorted(ring_places(), key=lambda p: (max(abs(p[0] - dx0), abs(p[1] - dy0)), p[0], p[1]))
        found = next((p for p in order if p not in taken and masked_bins(pixels[m], mask, p) == 0), None)
        if found is not None:
            taken.add(found)
        dx, dy = found if found is not None else (dx0, dy0)
        rows.append((dx, dy, masked_bins(pixels[m], mask, (dx0, dy0)), int(found is not None)))
    return rows


def assigned_places(pixels: np.ndarray, mask: np.ndarray, picks: np.ndarray) -> list[tuple[int, int, int, int]]:
    """Maximize distinct clear ring placements, then minimize total Chebyshev movement.

    One dilation tests all nine pixels of each patch. The constant border rejects
    patches crossing the edge. An occupied edge costs more than all possible moves.
    Equal optima may differ between SciPy versions. Replay the saved table for the same offsets.
    """
    from scipy.ndimage import maximum_filter
    from scipy.optimize import linear_sum_assignment

    n = len(picks)
    if not 1 <= n <= len(INJECT_PLACES) or len(np.unique(picks)) != n or not np.isfinite(pixels[picks]).all():
        raise ValueError("assignment needs distinct finite tracks by index")
    ring = np.array(ring_places())
    registered = np.array(INJECT_PLACES[:n])
    distance = np.max(np.abs(registered[:, None] - ring), axis=2)
    blocked = maximum_filter(mask, size=3, mode="constant", cval=True)
    ny, nx = mask.shape
    x, y = (np.rint(pixels[picks]).astype(int)[:, None] + ring[None, :, None]).transpose(3, 0, 1, 2)
    lost = blocked[y.clip(0, ny - 1), x.clip(0, nx - 1)].sum(axis=2)
    rows, cols = linear_sum_assignment(distance + (lost > 0) * (n * distance.max() + 1))
    original = lost[np.arange(n), distance.argmin(axis=1)]
    result = []
    for i, j in zip(rows, cols, strict=True):
        ok = lost[i, j] == 0
        dx, dy = ring[j]
        result.append((int(dx), int(dy), int(original[i]), int(ok)))
    return result


def clear_cmd(directory: Path, count: int, assign: bool = False) -> None:
    """clear-places.tsv of a masked cutout directory: for each of count evenly spaced members the place of
    clear_places, beside its registered place and the bins that place loses to the mask; and the bins the family's
    members lose at the family's own place."""
    if not 1 <= count <= len(INJECT_PLACES):
        raise SystemExit(f"clear takes 1 to {len(INJECT_PLACES)} members")
    data = load_dir(directory)
    mask = ~np.isfinite(data["cube"]).any(axis=0)
    picks = spaced_members(data, count)
    lines = ["member\tdx\tdy\tregistered_dx\tregistered_dy\tmasked_bins_registered\tclear\n"]
    rows = (assigned_places if assign else clear_places)(data["pixels"], mask, picks)
    for m, (dx0, dy0), (dx, dy, lost, clear) in zip(picks, INJECT_PLACES, rows, strict=False):
        lines.append(f"{m}\t{dx}\t{dy}\t{dx0}\t{dy0}\t{lost}\t{clear}\n")
    name = "assigned-places.tsv" if assign else "clear-places.tsv"
    (Path(directory) / name).write_text("".join(lines))
    finite = np.nonzero(np.isfinite(data["pixels"]).all(axis=(1, 2)))[0]
    own = sorted(masked_bins(data["pixels"][m], mask, (0, 0)) for m in finite)
    bins = data["cube"].shape[0]
    print(f"masked pixels: {int(mask.sum())} of {mask.size}; bins with data: {bins}")
    print(f"clear places: {sum(row[3] for row in rows)} of {count}")
    print(f"own place, masked bins per member: least {own[0]}, median {own[len(own) // 2]}, most {own[-1]}")


def read_places(path: Path, data: dict | None = None) -> tuple[np.ndarray, tuple[tuple[int, int], ...]]:
    """(members, places) of a table written by clear_cmd: the member and the place (dx, dy) of each row. A table
    must have distinct finite member indices, distinct ring places and explicit clear flags.
    At injection, check every flagged place against the current cube and tracks."""
    lines = Path(path).read_text().splitlines()
    rows = [line.split("\t") for line in lines[1:]]
    if not rows:
        raise SystemExit(f"{path} holds no place")
    header = lines[0].split("\t")
    short = ["member", "dx", "dy", "clear"]
    full = short[:3] + ["registered_dx", "registered_dy", "masked_bins_registered", "clear"]
    if header not in (short, full) or any(len(row) != len(header) for row in rows):
        raise SystemExit(f"{path} needs a clear table header and matching rows")
    if any(row[-1] != "1" for row in rows):
        raise SystemExit(f"{path} holds a place that is not clear")
    try:
        places = tuple((int(row[1]), int(row[2])) for row in rows)
        picks = np.array([int(row[0]) for row in rows], dtype=np.int64)
    except (ValueError, OverflowError) as error:
        raise SystemExit(f"{path} has an invalid member or place") from error
    if len(set(places)) != len(places):
        raise SystemExit(f"{path} names a place twice")
    if not set(places).issubset(ring_places()):
        raise SystemExit(f"{path} names a place outside the injection ring")
    if (picks < 0).any() or len(np.unique(picks)) != len(picks):
        raise SystemExit(f"{path} names a repeated or negative member")
    if data is not None:
        pixels = data["pixels"]
        if (picks >= len(pixels)).any() or not np.isfinite(pixels[picks]).all():
            raise SystemExit(f"{path} names an invalid member")
        mask = ~np.isfinite(data["cube"]).any(axis=0)
        if any(masked_bins(pixels[m], mask, p) for m, p in zip(picks, places, strict=True)):
            raise SystemExit(f"{path} marks a masked place as clear")
    return picks, places


def low_counts(ranks: list[float]) -> tuple[int, int]:
    """(low, read): the ranks at or below ALPHA and the finite ranks; a track with no score or no far place has a
    NaN rank and is unread, which is no rank above ALPHA."""
    finite = [p for p in ranks if np.isfinite(p)]
    return sum(p <= ALPHA for p in finite), len(finite)


def spaced_members(data: dict, count: int) -> np.ndarray:
    """count evenly spaced members among those with a finite track on every bin."""
    finite = np.nonzero(np.isfinite(data["pixels"]).all(axis=(1, 2)))[0]
    return finite[np.linspace(0, len(finite) - 1, count).round().astype(int)]


def subtract_cmd(directory: Path, flux: float, count: int) -> None:
    """Whether the pixels at the family's own place allow a body of flux e/s on a member's track: with the body
    subtracted along that track the cube holds noise alone there, and the track's score is ranked from below among
    the same track's scores at the places beyond the bundle's exclusion. A low rank says the noise would have had to
    fall that far for the body to leave the score observed. The midpoint pixel is the track's own pixel; the forced
    score takes the largest of 3 x 3 pixels and so falls less under a subtraction. Flux 0 ranks the scores as
    observed."""
    if not 1 <= count <= len(INJECT_PLACES):
        raise SystemExit(f"subtract takes 1 to {len(INJECT_PLACES)} members")
    if flux < 0:
        raise SystemExit("subtract takes a flux of 0 or more")
    data = load_dir(directory)
    lines = ["member\tmidpoint\tp_low\tforced\tp_low_forced\tplaces\n"]
    ranks = []
    for m in spaced_members(data, count):
        cube = gaussian_inject(data["cube"], data["pixels"][m][None], -flux) if flux else data["cube"]
        maps, shifts, members_of, centers, _ = trial_scores(data, cube)
        exclude = bundle_exclusion(shifts, members_of, centers)
        z = next(z for z, members in maps if m in members)
        midpoint, p_low, places = low_rank(member_places(interior(z), centers[m]), exclude)
        forced, p_low_forced, _ = low_rank(member_places(forced_map(z), centers[m]), exclude)
        ranks.append(p_low)
        lines.append(f"{m}\t{midpoint:.4f}\t{p_low:.6f}\t{forced:.4f}\t{p_low_forced:.6f}\t{places}\n")
    (Path(directory) / f"subtracted-own-{flux:g}.tsv").write_text("".join(lines))
    low, read = low_counts(ranks)
    print(f"flux {flux:g} e/s subtracted: {low} of {read} midpoint scores read at p_low <= {ALPHA}")
    if read < count:
        raise SystemExit(f"{count - read} of {count} tracks have no rank: the control is unread for them")


def inject1_cmd(directory: Path, flux: float, count: int, own: bool = False, table: Path | None = None) -> None:
    """Power of the forced read: flux e/s along one member's track moved to one of INJECT_PLACES, in its own copy
    of the cube, read as forced_cmd reads the family's place; count evenly spaced members take the first count
    places. Flux 0 reads the same places without an injection, forward and time reversed. With own, each track
    stays at the family's own place and adds to the pixels as they are: the reach of the read at that place, given
    the score the place already has."""
    if not 1 <= count <= len(INJECT_PLACES):
        raise SystemExit(f"inject1 takes 1 to {len(INJECT_PLACES)} injections")
    if own and not flux:
        raise SystemExit("inject1 --own takes a flux above 0; forced reads the place without one")
    if own and table is not None:
        raise SystemExit("inject1 takes --own or --places, not both")
    data = load_dir(directory)
    if table is None:
        picks, at = spaced_members(data, count), inject_places(count, own)
    else:
        picks, at = read_places(table, data)
        if len(picks) != count:
            raise SystemExit(f"{table} holds {len(picks)} places, not {count}")
    lines = ["member\tdx\tdy\tscore\tp\tplaces\tp_reverse\trecovered\n"]
    hits = reverse_hits = 0
    plain = None if flux else (bundle_places(data, data["cube"]), bundle_places(data, data["cube"], reverse=True))
    for m, (dx, dy) in zip(picks, at, strict=True):
        p_reverse = float("nan")
        if plain is None:
            track = data["pixels"][m] + np.array([dx, dy], dtype=data["pixels"].dtype)
            best, exclude, _ = bundle_places(data, gaussian_inject(data["cube"], track[None], flux))
        else:
            (best, exclude, _), (turned, turned_exclude, _) = plain
            p_reverse = place_p_value(turned, (dx, dy), turned_exclude)[1]
            reverse_hits += bool(np.isfinite(p_reverse) and p_reverse <= ALPHA)
        score, p, places = place_p_value(best, (dx, dy), exclude)
        hit = bool(np.isfinite(p) and p <= ALPHA)
        hits += hit
        lines.append(f"{m}\t{dx}\t{dy}\t{score:.4f}\t{p:.6f}\t{places}\t{p_reverse:.6f}\t{int(hit)}\n")
    tag = "own-" if own else f"{Path(table).stem}-" if table is not None else ""
    name = f"injections1-{tag}{flux:g}.tsv"
    (Path(directory) / name).write_text("".join(lines))
    print(f"flux {flux:g} e/s: {hits} of {len(picks)} at p <= {ALPHA}")
    if plain is not None:
        print(f"reversed, no injection: {reverse_hits} of {len(picks)} at p <= {ALPHA}")


def seed_tag(seed: int, source: str) -> str:
    """The output-name tag of a null seed: index N of a qrng draw, or the integer of a repro seed."""
    if source.startswith("qrng:"):
        return f"index{qrng_seeds.resolve(source)[2]}"
    return f"seed{seed}"


def followup_cmd(dir59: Path, dir73: Path, seed: int, source: str) -> None:
    d59, d73 = load_dir(dir59), load_dir(dir73)
    r59 = _read_threshold(dir59)
    peaks = _read_peaks(Path(dir59) / "peaks-forward.tsv")
    chosen = [p for k, p in enumerate(peaks) if float(p["score"]) > r59 or k < FOLLOW_TOP]
    t0_59 = 0.5 * (d59["times"][0] + d59["times"][-1])
    forced, usable = _forced_scorer(d73, d73["cube"])

    valid73 = np.nonzero(usable)[0]
    draws = random_track_draws(seed, valid73)
    null_scores = np.array([forced(m, ox, oy) for m, ox, oy in draws])
    match = match_members(d59["params"], d73["params"])
    lines = ["peak_rank\tscore59\tx59\ty59\tmember\tfallback\tscore73\tp_single\tmembers\tp73\n"]
    print(f"seed {source} = {seed}; null tracks {np.isfinite(null_scores).sum()} finite of {len(null_scores)}")
    for p in chosen:
        best, peak_xy = int(p["best_member"]), (int(p["x"]), int(p["y"]))
        near, fallback = members_near_peak(d59["pixels"], d59["times"], t0_59, peak_xy, best)
        m73 = sector73_members(near, match, usable)
        scores = [forced(m, 0.0, 0.0) for m in m73]
        ps = [rank_p_value(s, null_scores) for s in scores if np.isfinite(s)]
        p_all = peak_p73(ps)
        for m, s in zip(m73, scores, strict=True):
            lines.append(
                f"{p['rank']}\t{p['score']}\t{peak_xy[0]}\t{peak_xy[1]}\t{m}\t{int(fallback)}\t{s:.4f}\t"
                f"{rank_p_value(s, null_scores):.6f}\t{len(ps)}\t{p_all:.6f}\n"
            )
        print(f"peak {p['rank']} score59={p['score']} members={len(m73)} fallback={fallback} p73={p_all:.6f}")
    tag = seed_tag(seed, source)
    (Path(dir73) / f"followup-{tag}.tsv").write_text("".join(lines))
    (Path(dir73) / f"followup-{tag}.seed").write_text(f"{source}\t{seed}\n")


def inject_cmd(directory: Path, flux: float, count: int) -> None:
    data = load_dir(directory)
    r_value = _read_threshold(directory)
    times = data["times"]
    t0 = 0.5 * (times[0] + times[-1])
    _, _, reference, usable = build_trials(data["pixels"], times, times, t0)
    ok = np.nonzero(usable)[0]
    picks = ok[np.linspace(0, len(ok) - 1, count).round().astype(int)]
    cube = gaussian_inject(data["cube"], data["pixels"][picks], flux)
    res = _search_pass(data, cube, reverse=False)
    lines = ["member\tx\ty\tsnr\trecovered\n"]
    hits = 0
    for m in picks:
        cx, cy = int(np.rint(reference[m, 0])), int(np.rint(reference[m, 1]))
        patch = res["snr"][
            max(0, cy - INJECT_RADIUS_PX) : cy + INJECT_RADIUS_PX + 1,
            max(0, cx - INJECT_RADIUS_PX) : cx + INJECT_RADIUS_PX + 1,
        ]
        best = float(np.nanmax(patch)) if np.isfinite(patch).any() else float("nan")
        hit = bool(best > r_value)
        hits += hit
        lines.append(f"{m}\t{cx}\t{cy}\t{best:.4f}\t{int(hit)}\n")
    (Path(directory) / f"injections-{flux:g}.tsv").write_text("".join(lines))
    print(f"flux {flux:g} e/s: {hits} of {len(picks)} above R={r_value:.4f}")


def inject73_cmd(dir73: Path, seed: int, source: str, flux: float, count: int) -> None:
    """Power of the sector 73 follow-up: flux e/s along count evenly spaced members' tracks, each scored by the
    follow-up's forced score against the same 1,000 random-track null: the follow-up's seed and usable members give
    the same draws). Flux 0 measures how often an uninjected track reaches the floor."""
    d73 = load_dir(dir73)
    finite = np.nonzero(np.isfinite(d73["pixels"]).all(axis=(1, 2)))[0]
    picks = finite[np.linspace(0, len(finite) - 1, count).round().astype(int)]
    cube = gaussian_inject(d73["cube"], d73["pixels"][picks], flux) if flux else d73["cube"]
    forced, usable = _forced_scorer(d73, cube)
    null_scores = np.array([forced(m, ox, oy) for m, ox, oy in random_track_draws(seed, np.nonzero(usable)[0])])
    floor = 1.0 / (1 + np.isfinite(null_scores).sum())
    lines = ["member\tscore73\tp_single\tabove_every_null\n"]
    top = 0
    for m in picks:
        s = forced(int(m), 0.0, 0.0)
        p = rank_p_value(s, null_scores) if np.isfinite(s) else 1.0
        top += p <= floor
        lines.append(f"{m}\t{s:.4f}\t{p:.6f}\t{int(p <= floor)}\n")
    (Path(dir73) / f"injections73-{flux:g}-{seed_tag(seed, source)}.tsv").write_text("".join(lines))
    print(f"flux {flux:g} e/s: {top} of {len(picks)} above every null track (p_single {floor:.6f})")


def trials_cmd(directory: Path) -> None:
    """Distinct trial counts and searched pixels of the forward and time-reversed passes, into trials.txt."""
    data = load_dir(directory)
    times = data["times"]
    t0 = 0.5 * (times[0] + times[-1])
    lines = ["pass\ttrials\tpixels\tmembers_usable\n"]
    for name, at in (("forward", times), ("reverse", 2.0 * t0 - times[::-1])):
        shifts, _, reference, usable = build_trials(data["pixels"], times, at, t0)
        mask, _ = search_mask(reference, usable, data["cube"].shape[1:])
        lines.append(f"{name}\t{len(shifts)}\t{int(mask.sum())}\t{int(usable.sum())}\n")
    (Path(directory) / "trials.txt").write_text("".join(lines))
    print("".join(lines), end="")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("dir", type=Path)
    f = sub.add_parser("followup")
    f.add_argument("dir59", type=Path)
    f.add_argument("dir73", type=Path)
    qrng_seeds.add_seed_argument(f, "seed", help="qrng:<draw>#<index> of the random-track null")
    i = sub.add_parser("inject")
    i.add_argument("dir", type=Path)
    i.add_argument("flux", type=float)
    i.add_argument("count", type=int)
    j = sub.add_parser("inject73")
    j.add_argument("dir73", type=Path)
    qrng_seeds.add_seed_argument(j, "seed", help="qrng:<draw>#<index> of the follow-up's random-track null")
    j.add_argument("flux", type=float)
    j.add_argument("count", type=int)
    k = sub.add_parser("trials")
    k.add_argument("dir", type=Path)
    g = sub.add_parser("forced")
    g.add_argument("dir", type=Path)
    h = sub.add_parser("inject1")
    h.add_argument("dir", type=Path)
    h.add_argument("flux", type=float)
    h.add_argument("count", type=int)
    h.add_argument("--own", action="store_true")
    h.add_argument("--places", type=Path)
    h = sub.add_parser("clear")
    h.add_argument("--assign", action="store_true")
    h.add_argument("dir", type=Path)
    h.add_argument("count", type=int)
    h = sub.add_parser("mask")
    h.add_argument("dir", type=Path)
    h.add_argument("out", type=Path)
    h.add_argument("threshold", type=float)
    h.add_argument("grow", type=int)
    h = sub.add_parser("subtract")
    h.add_argument("dir", type=Path)
    h.add_argument("flux", type=float)
    h.add_argument("count", type=int)
    a = parser.parse_args()
    if a.cmd == "search":
        search_cmd(a.dir)
    elif a.cmd == "followup":
        followup_cmd(a.dir59, a.dir73, a.seed, a.seed_source)
    elif a.cmd == "inject73":
        inject73_cmd(a.dir73, a.seed, a.seed_source, a.flux, a.count)
    elif a.cmd == "trials":
        trials_cmd(a.dir)
    elif a.cmd == "forced":
        forced_cmd(a.dir)
    elif a.cmd == "inject1":
        inject1_cmd(a.dir, a.flux, a.count, a.own, a.places)
    elif a.cmd == "clear":
        clear_cmd(a.dir, a.count, a.assign)
    elif a.cmd == "mask":
        mask_cmd(a.dir, a.out, a.threshold, a.grow)
    elif a.cmd == "subtract":
        subtract_cmd(a.dir, a.flux, a.count)
    else:
        inject_cmd(a.dir, a.flux, a.count)


if __name__ == "__main__":
    main()
