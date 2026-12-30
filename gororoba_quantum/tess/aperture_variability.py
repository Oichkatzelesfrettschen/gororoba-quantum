"""Variability of a star in an image cutout against control apertures around it.

A 3 x 3 aperture at pixel (x, y) is read against up to eight apertures of the same size around it, after a sky
plane per cadence: 2 h medians, a running median in time, the deepest 6 h mean, a Lomb-Scargle periodogram and
pairs of bright cadences.
"""

from __future__ import annotations

from typing import Any, TypedDict

import numpy as np
from astropy.timeseries import LombScargle

from .primitives import MAD_TO_SIGMA
from .warp_controls import scatter

OFFSETS = ((-4, -4), (-4, 0), (-4, 4), (0, -4), (0, 4), (4, -4), (4, 0), (4, 4))
BIN_DAYS = 2 / 24


class TimedStats(TypedDict):
    median: float
    resid_sigma: float
    dip: float
    period: float
    power: float
    fap: float
    high: np.ndarray
    dip_e_s: float
    dip_time: float
    inner_period: float
    inner_power: float
    inner_fap: float


def mad_sigma(values: np.ndarray) -> float:
    """Normal-consistent median absolute deviation of the finite values."""
    return scatter(values[np.isfinite(values)])


def bin_series(t: np.ndarray, v: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    edges = np.arange(t.min(), t.max() + BIN_DAYS, BIN_DAYS)
    index = np.digitize(t, edges)
    need = 0.5 * BIN_DAYS / np.median(np.diff(t))
    times, values = [], []
    for k in np.unique(index):
        mask = index == k
        if mask.sum() >= need:
            times.append(t[mask].mean())
            values.append(np.median(v[mask]))
    return np.array(times), np.array(values)


def apertures(shape: tuple[int, ...], x: float, y: float) -> tuple[list[tuple[int, int]], np.ndarray]:
    """Control aperture centers inside the cutout, and the sky pixels outside every aperture."""
    ny, nx = shape
    yy, xx = np.indices((ny, nx))
    i0, j0 = round(x), round(y)
    centers = [(i0 + dx, j0 + dy) for dx, dy in OFFSETS if 1 <= i0 + dx < nx - 1 and 1 <= j0 + dy < ny - 1]
    sky = np.hypot(xx - x, yy - y) > 3.0
    for ci, cj in centers:
        sky &= ~((abs(xx - ci) <= 1) & (abs(yy - cj) <= 1))
    return centers, sky


def sky_plane_residual(flux: np.ndarray, sky: np.ndarray) -> np.ndarray:
    """flux less a plane per cadence, fitted to the sky pixels without stars and with one 3 sigma clip."""
    ny, nx = flux.shape[1:]
    yy, xx = np.indices((ny, nx))
    design = np.stack([np.ones((ny, nx)), xx - (nx - 1) / 2, yy - (ny - 1) / 2])
    pixels = flux[:, sky]
    seen = np.any(np.isfinite(pixels), axis=0)
    pixels, basis = pixels[:, seen], design[:, sky][:, seen].T
    level = np.nanmedian(pixels, axis=0)
    quiet = level - np.median(level) <= 5 * mad_sigma(level)
    pixels, basis = pixels[:, quiet], basis[quiet]
    finite = np.isfinite(pixels)
    filled = np.where(finite, pixels, 0.0)

    def fit(use: np.ndarray) -> np.ndarray:
        normal = np.einsum("nm,mi,mj->nij", use, basis, basis)
        solvable = np.linalg.matrix_rank(normal) == 3
        normal[~solvable] = np.eye(3)
        coef = np.linalg.solve(normal, np.einsum("nm,mi->ni", filled * use, basis)[..., None])[..., 0]
        coef[~solvable] = np.nan
        return coef

    coef = fit(finite)
    resid = np.where(finite, pixels - coef @ basis.T, np.nan)
    empty = ~np.any(np.isfinite(resid), axis=1)
    resid[empty] = 0.0
    deviation = np.abs(resid - np.nanmedian(resid, axis=1, keepdims=True))
    clip = 3 * MAD_TO_SIGMA * np.nanmedian(deviation, axis=1, keepdims=True)
    coef = fit(finite & (deviation <= clip))
    return flux - np.einsum("ni,iyx->nyx", coef, design)


def time_median(t: np.ndarray, v: np.ndarray, half: float) -> np.ndarray:
    """Running median of v over the samples within half days of each sample."""
    lo = np.searchsorted(t, t - half - 1e-6, side="left")
    hi = np.searchsorted(t, t + half + 1e-6, side="right")
    out = np.empty(len(t))
    for size in np.unique(hi - lo):
        at = np.flatnonzero(hi - lo == size)
        out[at] = np.median(v[lo[at][:, None] + np.arange(size)], axis=1)
    return out


def timed_stats(t: np.ndarray, v: np.ndarray) -> TimedStats:
    """series_stats with windows in time, over the finite cadences; high flags the cadences above 5 sigma."""
    finite = np.isfinite(v)
    tc, vc = t[finite], v[finite]
    tb, vb = bin_series(tc, vc)
    resid = vb - time_median(tb, vb, 13 / 24)
    sigma = mad_sigma(resid)
    # Three 2 h bins inside 4 h; a bin beside a gap has no 6 h window.
    near = [resid[np.abs(tb - center) <= 2.1 / 24] for center in tb]
    run, run_time = min((window.mean(), tb[n]) for n, window in enumerate(near) if len(window) >= 3)
    periodogram = LombScargle(tb, vb)
    freq, power = periodogram.autopower(minimum_frequency=1 / 13, maximum_frequency=10, samples_per_peak=10)
    k = int(np.argmax(power))
    fap = periodogram.false_alarm_probability(power[k], minimum_frequency=1 / 13, maximum_frequency=10)
    # Highest power below 12.5 d, which the 13 d edge of the search range can outrank.
    below = np.flatnonzero(freq > 1 / 12.5)
    inner = below[np.argmax(power[below])]
    cadence_resid = vc - time_median(tc, vc, 6 / 24)
    high = np.zeros(len(t), dtype=bool)
    high[finite] = cadence_resid > 5 * mad_sigma(cadence_resid)
    return {
        "median": float(np.median(vb)),
        "resid_sigma": float(sigma),
        "dip": float(run / (sigma / np.sqrt(3))),
        "period": float(1 / freq[k]),
        "power": float(power[k]),
        "fap": float(fap),
        "high": high,
        "dip_e_s": float(run),
        "dip_time": float(run_time),
        "inner_period": float(1 / freq[inner]),
        "inner_power": float(power[inner]),
        "inner_fap": float(
            periodogram.false_alarm_probability(power[inner], minimum_frequency=1 / 13, maximum_frequency=10)
        ),
    }


def is_moving(
    t: np.ndarray,
    excess: np.ndarray,
    bright: np.ndarray,
    pair: tuple[int | np.integer, int | np.integer],
    i0: int,
    j0: int,
    adjacent: np.ndarray,
) -> bool:
    """True when a source followed from the target aperture at the pair reaches 3 px between two positions."""
    yy, xx = np.indices(excess.shape[1:])
    aperture = (abs(xx - i0) <= 1) & (abs(yy - j0) <= 1)
    seeds = [(excess[n][p], n, p) for n in pair for p in zip(*np.nonzero(aperture & bright[n]), strict=True)]
    if not seeds:
        return False
    _, start, seed = max(seeds)
    track = [seed]
    for step in (-1, 1):
        n, (j, i) = start, seed
        while 0 <= n + step < len(t) and adjacent[min(n, n + step)] and abs(t[n + step] - t[start]) <= 6 / 24:
            n += step
            found = np.nonzero(bright[n] & (np.hypot(yy - j, xx - i) <= 1.5))
            if not len(found[0]):
                break
            best = int(np.argmax(excess[n][found]))
            j, i = found[0][best], found[1][best]
            track.append((j, i))
    points = np.array(track, dtype=float)
    return bool(np.max(np.hypot(*(points[:, None] - points[None]).T)) >= 3)


def bright_pixels(resid: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Each pixel of resid less its time median, and the cadences above 5 of its own sigma."""
    present = np.any(np.isfinite(resid), axis=0)
    excess = np.zeros_like(resid)
    excess[:, present] = resid[:, present] - np.nanmedian(resid[:, present], axis=0)
    scale = np.full(present.shape, np.inf)
    scale[present] = MAD_TO_SIGMA * np.nanmedian(
        np.abs(excess[:, present] - np.nanmedian(excess[:, present], axis=0)), axis=0
    )
    excess = np.where(np.isfinite(excess), excess, 0.0)
    return excess, excess > 5 * scale


def measure_cube(t: np.ndarray, flux: np.ndarray, x: float, y: float) -> dict[str, Any]:
    """Second-pass statistics of the star at pixel (x, y) against the control apertures."""
    i0, j0 = round(x), round(y)
    centers, sky = apertures(flux.shape[1:], x, y)
    resid = sky_plane_residual(flux, sky)

    def stats(ci: int, cj: int) -> TimedStats:
        return timed_stats(t, np.sum(resid[:, cj - 1 : cj + 2, ci - 1 : ci + 2], axis=(1, 2)))

    target = stats(i0, j0)
    controls = [stats(ci, cj) for ci, cj in centers]
    eligible = [c for c in controls if abs(c["median"]) < target["median"]]

    excess, bright = bright_pixels(resid)
    adjacent = np.diff(t) < 1.5 * np.median(np.diff(t))
    high = target["high"]
    counts = {"moving": 0, "shared": 0, "unexplained": 0}
    for n in np.flatnonzero(high[1:] & high[:-1] & adjacent):
        pair = (n, n + 1)
        if is_moving(t, excess, bright, pair, i0, j0, adjacent):
            counts["moving"] += 1
        elif any(c["high"][list(pair)].any() for c in controls):
            counts["shared"] += 1
        else:
            counts["unexplained"] += 1

    sigma, level = target["resid_sigma"], target["median"]
    worst_dip: float | str
    excess_frac: float | str
    limit: float | str
    power_max: float | str
    worst_dip = excess_frac = limit = power_max = "none"
    if eligible:
        floor = float(np.median([c["resid_sigma"] for c in eligible]))
        dip = min(c["dip"] for c in eligible)
        depth = abs(dip) * sigma / np.sqrt(3) / level
        worst_dip = round(dip, 2)
        excess_frac = round(float(np.sqrt(max(sigma**2 - floor**2, 0.0))) / level, 4)
        limit = round(float(depth), 4) if target["dip"] >= dip and depth <= 1 else "no limit"
        power_max = round(max(c["power"] for c in eligible), 3)
    return {
        "cadences": len(t),
        "flux_e_s": round(level, 1),
        "frac_2h_rms": round(sigma / level, 4),
        "excess_frac": excess_frac,
        "dip_sigma": round(target["dip"], 2),
        "control_dip_min": worst_dip,
        "dip6h_depth_limit": limit,
        "ls_period_d": round(target["period"], 3),
        "ls_power": round(target["power"], 3),
        "ls_fap": f"{target['fap']:.1e}",
        "control_ls_power_max": power_max,
        "flare_pairs": sum(counts.values()),
        "flare_pairs_moving": counts["moving"],
        "flare_pairs_shared": counts["shared"],
        "flare_pairs_unexplained": counts["unexplained"],
        "controls": len(controls),
        "eligible_controls": len(eligible),
    }
