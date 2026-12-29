"""Shift-and-stack search for slow moving sources over a star-subtracted TESS bin cube.

The search cleans each bin per pixel against the same pixel 1.5 to 5.0 days away, as gls_matched_patch does along
a known path, forms the per-bin matched filter of the ePSF, and stacks either the matched filter itself or the
Huber score test at zero amplitude along trial tracks. A trial track is the reflex parallax of TESS scaled by the
object's distance plus a tangential intrinsic velocity inside the escape speed of its heliocentric distance.
"""

from __future__ import annotations

import math
import warnings
from collections.abc import Sequence

import numpy as np
from scipy.ndimage import correlate, maximum_filter
from scipy.stats import norm

import parallel
import parallel_threads

from .gls_photometry import HUBER_C
from .primitives import EPSF_GRID_SIZE, MAD_TO_SIGMA

AU_KM = 149_597_870.7
KM_S_TO_AU_DAY = 86_400.0 / AU_KM
# Heliocentric gravitational parameter (IAU 2015 nominal), km^3 s^-2.
GM_SUN_KM3_S2 = 1.32712440018e11
ARCSEC_PER_RAD = 180.0 * 3600.0 / math.pi
# Ends of the outer grid (R-01). At 26 au the residual of rigid parallax and gravity demodulation is 0.103 px at
# opposition and 0.096 px at quadrature over one sector (solar-system-quantum-bounds.md). At 1000 au the reflex motion
# spans 4.2 px over 24.97 days, of which 0.027 px differs from uniform motion.
RIGID_LINEARITY_FLOOR_AU: float = 26.0
OUTER_OORT_CEILING_AU: float = 1000.0


def huber_kappa(c: float = HUBER_C) -> float:
    """E[psi(Z)^2] for a standard Gaussian Z and the Huber function clipped at c."""
    if not (math.isfinite(c) and c > 0):
        raise ValueError("the Huber constant must be finite and positive")
    inside = (2.0 * norm.cdf(c) - 1.0) - 2.0 * c * norm.pdf(c)
    return float(inside + 2.0 * c * c * norm.sf(c))


def _time_median(samples: np.ndarray) -> np.ndarray:
    """Partition contiguous time series when every pixel has the same finite support."""
    panel = samples
    if not np.isfinite(panel).all():
        keep = ~np.isnan(panel).all(axis=(1, 2))
        if not keep.any() or keep.all():
            return np.nanmedian(samples, axis=0)
        panel = samples[keep]
        if not np.isfinite(panel).all():
            return np.nanmedian(samples, axis=0)
    # Tied zeros can have different signs under a different partition order.
    if np.any((panel == 0) & np.signbit(panel)):
        return np.nanmedian(samples, axis=0)
    series = np.moveaxis(panel, 0, -1).copy(order="C")
    return np.median(series, axis=-1, overwrite_input=True)


def clean_cube(
    a: np.ndarray,
    t: np.ndarray,
    *,
    t_min_days: float = 1.5,
    t_max_days: float = 5.0,
    variance_floor: float = 1e-6,
    min_side_samples: int = 1,
) -> tuple[np.ndarray, np.ndarray]:
    """Per-bin, per-pixel background subtraction and robust variance from bins t_min to t_max days away.

    A pixel of a bin has support when it is finite and the window holds min_side_samples finite samples of it on each
    side; the
    background is the median of the window's samples and the variance (1.4826 MAD)^2, floored at variance_floor times
    the median positive variance of the bin's frame. A pixel without support is NaN in both outputs.
    """
    if a.ndim != 3 or len(t) != a.shape[0]:
        raise ValueError("inconsistent cube and time geometry")
    if not (np.isfinite(t).all() and np.all(np.diff(t) > 0)):
        raise ValueError("bin times must be finite and strictly increasing")
    if not (math.isfinite(variance_floor) and variance_floor > 0):
        raise ValueError("variance_floor must be finite and positive")
    if min_side_samples < 1:
        raise ValueError("min_side_samples must be at least 1")
    residual = np.full(a.shape, np.nan, dtype=np.float64)
    variance = np.full(a.shape, np.nan, dtype=np.float64)
    for index in range(len(t)):
        lag = t - t[index]
        window = (np.abs(lag) >= t_min_days) & (np.abs(lag) <= t_max_days)
        left, right = window & (lag < 0), window & (lag > 0)
        if left.sum() < min_side_samples or right.sum() < min_side_samples:
            continue
        samples = np.asarray(a[window], dtype=np.float64)
        support = (
            np.isfinite(a[index])
            & (np.isfinite(a[left]).sum(axis=0) >= min_side_samples)
            & (np.isfinite(a[right]).sum(axis=0) >= min_side_samples)
        )
        if not support.any():
            continue
        with warnings.catch_warnings():
            # A pixel without samples yields NaN here, and the support mask already excludes it.
            warnings.simplefilter("ignore", RuntimeWarning)
            background = _time_median(samples)
            mad = MAD_TO_SIGMA * _time_median(np.abs(samples - background))
        positive = mad[support & (mad > 0)]
        if positive.size == 0:
            continue
        floor = variance_floor * float(np.median(positive * positive))
        residual[index][support] = a[index][support] - background[support]
        variance[index][support] = np.maximum(mad[support] ** 2, floor)
    return residual, variance


def centre_kernel(kernel_grid: np.ndarray) -> np.ndarray:
    """The 11 x 11 integer-pixel samples of a 2x oversampled 23 x 23 ePSF grid at centre phase."""
    if kernel_grid.shape != (EPSF_GRID_SIZE, EPSF_GRID_SIZE) or not np.isfinite(kernel_grid).all():
        raise ValueError("kernel_grid must be a finite 23x23 ePSF grid")
    return np.asarray(kernel_grid[1::2, 1::2], dtype=np.float64)


def matched_filter(
    residual: np.ndarray, variance: np.ndarray, kernel: np.ndarray, workers: int = 1
) -> tuple[np.ndarray, np.ndarray]:
    """Per bin, F = sum K D / var and W = sum K^2 / var over the kernel footprint about each pixel.

    F / W is the inverse-variance amplitude of a source centred on the pixel, 1 / sqrt(W) its standard error and
    F / sqrt(W) its S/N; a pixel without support contributes nothing. With workers > 1 each bin is correlated by its
    own scipy call through parallel_threads.ordered_thread_map: a bin's output depends on that bin alone and the kernel
    footprint is walked in the same order, so the arrays equal the single call's bit for bit. Threads, not
    parallel.ordered_map processes: scipy.ndimage.correlate releases the GIL and each bin writes its own slice of one
    output array, which a process pool would copy.
    """
    if residual.shape != variance.shape or residual.ndim != 3:
        raise ValueError("residual and variance must be cubes of one shape")
    ok = np.isfinite(residual) & np.isfinite(variance) & (variance > 0)
    inverse = np.where(ok, 1.0 / np.where(ok, variance, 1.0), 0.0)
    weighted = np.where(ok, residual, 0.0) * inverse
    k = kernel[None, :, :]
    workers = min(workers, parallel.workers())
    if workers <= 1:
        f = correlate(weighted, k, mode="constant", cval=0.0)
        w = correlate(inverse, k * k, mode="constant", cval=0.0)
        return f, w
    squared = k * k
    f, w = np.empty_like(weighted), np.empty_like(inverse)

    def one_bin(t: int) -> None:
        correlate(weighted[t : t + 1], k, output=f[t : t + 1], mode="constant", cval=0.0)
        correlate(inverse[t : t + 1], squared, output=w[t : t + 1], mode="constant", cval=0.0)

    parallel_threads.ordered_thread_map(one_bin, range(residual.shape[0]), workers)
    return f, w


def score_images(f: np.ndarray, w: np.ndarray, c: float = HUBER_C) -> np.ndarray:
    """Per-bin Huber score images psi(z / s) sqrt(W), with z = F / sqrt(W) and s the 1.4826 MAD of z over the frame."""
    return _score_and_scale(f, w, c)[0]


def weighted_score_images(
    f: np.ndarray, w: np.ndarray, c: float = HUBER_C
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Frame-adjusted clipped numerator, plain numerator and precision for the same stack and null."""
    if f.shape != w.shape or f.ndim != 3:
        raise ValueError("expected two cubes of one shape")
    valid = (w > 0) & np.isfinite(w) & np.isfinite(f)
    w = np.where(valid, w, 0.0)
    f = np.where(valid, f, 0.0)
    # A supported weight must survive the stack's float32 conversion and the null's root floor.
    with np.errstate(over="ignore", invalid="ignore", under="ignore"):
        u, inverse = _score_and_scale(f, w, c)
        precision = inverse**2
        clipped, plain, weight = u * inverse, f * precision, w * precision
    cap = float(np.finfo(np.float32).max) / max(1, len(f))
    live = (weight >= 1e-30) & (weight <= cap) & (np.abs(clipped) <= cap) & (np.abs(plain) <= cap)
    return np.where(live, clipped, 0.0), np.where(live, plain, 0.0), np.where(live, weight, 0.0)


def _score_and_scale(f: np.ndarray, w: np.ndarray, c: float) -> tuple[np.ndarray, np.ndarray]:
    inverse = np.zeros((len(f), 1, 1), dtype=np.float64)
    u = np.zeros(f.shape, dtype=np.float64)
    for index in range(f.shape[0]):
        ok = w[index] > 0
        if not ok.any():
            continue
        root = np.sqrt(w[index][ok])
        z = f[index][ok] / root
        scale = MAD_TO_SIGMA * float(np.median(np.abs(z - np.median(z))))
        if not (math.isfinite(scale) and scale > 0):
            continue
        u[index][ok] = np.clip(z / scale, -c, c) * root
        inverse[index] = 1.0 / scale
    return u, inverse


def shift_sum(images: np.ndarray, dx: Sequence[int] | np.ndarray, dy: Sequence[int] | np.ndarray) -> np.ndarray:
    """S[y, x] = sum_t images[t, y + dy[t], x + dx[t]], each term zero where it leaves the frame."""
    n, ny, nx = images.shape
    if len(dx) != n or len(dy) != n:
        raise ValueError("one shift per bin")
    out = np.zeros((ny, nx), dtype=np.float64)
    for index in range(n):
        sx, sy = int(dx[index]), int(dy[index])
        x0, x1 = max(0, -sx), min(nx, nx - sx)
        y0, y1 = max(0, -sy), min(ny, ny - sy)
        if x0 < x1 and y0 < y1:
            out[y0:y1, x0:x1] += images[index, y0 + sy : y1 + sy, x0 + sx : x1 + sx]
    return out


def tangent_basis(n0: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Unit vectors toward increasing RA and increasing Dec at the direction n0."""
    n = np.asarray(n0, dtype=np.float64) / np.linalg.norm(n0)
    east = np.cross([0.0, 0.0, 1.0], n)
    if np.linalg.norm(east) < 1e-12:
        raise ValueError("the direction is a celestial pole; the tangent basis is undefined")
    east /= np.linalg.norm(east)
    return east, np.cross(n, east)


def apparent_radec(
    times: np.ndarray,
    tess_xyz: np.ndarray,
    t0: float,
    tess_xyz0: np.ndarray,
    n0: np.ndarray,
    delta_au: float,
    v_au_day: np.ndarray,
) -> np.ndarray:
    """Apparent ICRF degrees in time order for a velocity (3,) or a batch (N, 3)."""
    n = np.asarray(n0, dtype=np.float64) / np.linalg.norm(n0)
    v = np.asarray(v_au_day)
    if v.ndim not in (1, 2) or v.shape[-1] != 3:
        raise ValueError("expected three components per velocity")
    motion = (np.asarray(times) - t0)[:, None] * v[..., None, :]
    p = delta_au * n + motion - (np.asarray(tess_xyz) - np.asarray(tess_xyz0))
    ra = np.degrees(np.arctan2(p[..., 1], p[..., 0])) % 360.0
    dec = np.degrees(np.arcsin(p[..., 2] / np.linalg.norm(p, axis=-1)))
    return np.stack([ra, dec], axis=-1)


def escape_speed_au_day(heliocentric_au: float) -> float:
    """sqrt(2 GM / r) at heliocentric distance r, in au per day."""
    return math.sqrt(2.0 * GM_SUN_KM3_S2 / (heliocentric_au * AU_KM)) * KM_S_TO_AU_DAY


def distance_grid(low_au: float = 30.0, high_au: float = 100.0, ratio: float = 1.1) -> np.ndarray:
    """Distances from low to high in geometric steps, ending at the first step at or above high."""
    if not (0 < low_au < high_au and ratio > 1):
        raise ValueError("invalid distance grid")
    count = math.ceil(math.log(high_au / low_au) / math.log(ratio)) + 1
    return low_au * ratio ** np.arange(count)


def outer_solar_system_distance_grid(
    low_au: float = RIGID_LINEARITY_FLOOR_AU,
    high_au: float = OUTER_OORT_CEILING_AU,
    ratio: float = 1.1,
) -> np.ndarray:
    """Extended geometric distance grid [26, 1000] au covering outer TNOs, detached objects, and Sednoids (R-01)."""
    return distance_grid(low_au=low_au, high_au=high_au, ratio=ratio)


def velocity_grid(n0: np.ndarray, delta_au: float, span_days: float, pixel_arcsec: float = 21.0) -> np.ndarray:
    """Tangential velocities (au per day, ICRF) on a square lattice inside the escape disk at delta_au + 1 au.

    The spacing moves the track at either end of the span by half a pixel between neighbours: one pixel over the
    span, converted to au per day at the distance delta_au.
    """
    east, north = tangent_basis(n0)
    step = (pixel_arcsec / ARCSEC_PER_RAD) * delta_au / span_days
    radius = escape_speed_au_day(delta_au + 1.0)
    reach = int(math.floor(radius / step))
    k, m = np.meshgrid(np.arange(-reach, reach + 1), np.arange(-reach, reach + 1), indexing="ij")
    keep = (k * k + m * m) * step * step <= radius * radius
    return step * (k[keep, None] * east[None, :] + m[keep, None] * north[None, :])


def local_peaks(
    values: np.ndarray, valid: np.ndarray, merge_px: float = 3.0, limit: int | None = None
) -> list[tuple[float, int, int]]:
    """Local maxima (3 x 3) of values inside valid, strongest first, each at least merge_px from a stronger one; with
    limit, the first limit of them (the scan stops there, and each kept peak is the one an unlimited scan keeps)."""
    field = np.where(valid & np.isfinite(values), values, -np.inf)
    is_peak = (field == maximum_filter(field, size=3, mode="constant", cval=-np.inf)) & np.isfinite(field)
    ys, xs = np.nonzero(is_peak)
    order = np.argsort(-field[ys, xs], kind="stable")
    kept: list[tuple[float, int, int]] = []
    for idx in order:
        if limit is not None and len(kept) >= limit:
            break
        y, x = int(ys[idx]), int(xs[idx])
        if all((x - kx) ** 2 + (y - ky) ** 2 > merge_px * merge_px for _, kx, ky in kept):
            kept.append((float(field[y, x]), x, y))
    return kept
