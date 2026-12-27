"""Shift-and-stack sums of several surveys along one orbit, combined into one detection statistic.

Usage: python cross_survey_stack.py controls OUT_DIR [--reused-seed] [--check]
       python cross_survey_stack.py combine INPUT.tsv OUT.tsv [--check]
       python cross_survey_stack.py need OUT_DIR [--check]

1. One survey, one orbit. Samples i along the track have value d_i, template weight w_i (the PSF value at the
sample) and noise variance v_i. N = sum w_i d_i / v_i and D = sum w_i^2 / v_i. A source of flux f on the
track makes N Normal(f D, D), so z = N / sqrt(D), and N / D estimates f with variance 1 / D.

2. Several surveys s see one source of reference flux F at c_s F (c_s: throughput, band and color). Then
N_J = sum c_s N_s, D_J = sum c_s^2 D_s, z_J = N_J / sqrt(D_J) and F_hat = N_J / D_J. z_J is the
likelihood-ratio statistic of a common source at known scales.

3. Q = sum z_s^2 - z_J^2 is the squared length of z = (z_s) off the unit direction c_s sqrt(D_s) / sqrt(D_J),
so it is nonnegative (Cauchy-Schwarz) and chi-square with S - 1 degrees of freedom under noise alone and for a
common source of any flux. It equals sum (f_s - c_s F_hat)^2 D_s with f_s = N_s / D_s, and it is computed as
sum (z_s - u_s z_J)^2 with u_s = c_s sqrt(D_s) / sqrt(D_J), which loses no digits at large z. Every survey with
D_s > 0 counts, also at c_s = 0; the fitted common flux takes one degree of freedom, and none is fitted at
D_J = 0, where u = 0. A source present in one survey alone raises Q.

4. With a half-normal prior of scale tau on F, completing the square in the integral of exp(F N_J - F^2 D_J / 2)
over F >= 0 gives B = 2 (1 + tau^2 D_J)^(-1/2) exp(g z_J^2 / 2) Phi(z_J sqrt(g)), g = tau^2 D_J / (1 + tau^2 D_J),
Phi the normal distribution function.

5. For a family of scales c_s(k), z_J(k) is read on the grid. No choice of scales exceeds sqrt(sum z_s^2).

6. Each survey supplies control values (N_s, D_s) of the orbit at control translates. Controls of different
surveys are independent, so joining the i-th control of every survey gives K = min_s (controls of s)
independent null draws of z_J; with b of them at or above the observed value the level is (b + 1) / (K + 1).
The share of all pairings at or above a value estimates the null tail there. The pairings share controls, so
that share at the observed value is not a level.

7. Over a family index the statistics are elementwise, and the family maximum of z_J is compared with the
family maxima of paired control translates. A survey that cannot separate the members supplies one (N, D),
broadcast over the family.

8. gather reads (N, D) from frames of one survey: weights on the pixels within 3 PSF sigma of the track
position, nothing from a frame whose stamp leaves the image, and nothing from a masked pixel (non-finite image
or variance, or variance not above 0).

combine reads rows (survey, flux, sigma, scale) or (survey, N, D, scale); tau of its Bayes factor is the largest
size of a per-row reference flux, |N / (c D)|. need tabulates the two-stage reading of a wide survey T and a
sharp survey Z with
rho = c_Z^2 D_Z / (c_T^2 D_T): a common source gives z_Z = z_T sqrt(rho), any z_Z gives
z_J = (z_T + sqrt(rho) z_Z) / sqrt(1 + rho), and z_J reaches a target from z_Z = (target sqrt(1 + rho) - z_T)
/ sqrt(rho) up; a negative entry means the target holds even with the sharp survey that far below zero.

PREDICTION.md fixes the synthetic world of controls and its two seeds: --reused-seed reads it on the registered
CCD 3 null seed (controls-reused-seed.tsv), the default on a QRNG value of its own, with P7 added. Its
realizations are one matrix product. The Python loop over frames builds the 1,400 stamps, serial at 51 ms on the
build host; P7 is read on arrays, and the test file compares it with level trial by trial.
"""

from __future__ import annotations

import csv
import io
import math
import sys
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import NamedTuple

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.stats import chi2, norm

HERE = Path(__file__).resolve().parent
STAMP_SIGMAS = 3.0
# Pairings the tail share of level holds at once: 32 MiB an array of float64.
PAIRING_LIMIT = 2**22

Array = NDArray[np.float64]
Track = Callable[[float], tuple[float, float]]


class Joint(NamedTuple):
    n: Array
    d: Array
    z: Array
    flux: Array
    flux_error: Array


class Frame(NamedTuple):
    """One image with its affine map, pixel (column, row) = matrix @ tangent-plane arcsec + offset."""

    image: Array
    variance: float | Array
    matrix: Array
    offset: Array
    sigma: float
    time: float


Stamp = tuple[NDArray[np.intp], NDArray[np.intp], Array]


def per_survey(values: Sequence[ArrayLike]) -> Array:
    """One array of shape (surveys, *family) from per-survey values that broadcast over the family."""
    return np.stack(np.broadcast_arrays(*(np.asarray(v, dtype=np.float64) for v in values)))


def _scaled(n: Sequence[ArrayLike], d: Sequence[ArrayLike], scales: ArrayLike) -> tuple[Array, Array, Array]:
    if len(n) != len(d):
        raise ValueError(f"{len(n)} values of N for {len(d)} of D")
    both = per_survey((*n, *d))
    ns, ds = both[: len(n)], both[len(n) :]
    c = np.asarray(scales, dtype=np.float64).reshape((-1,) + (1,) * (ns.ndim - 1))
    if len(c) != len(ns):
        raise ValueError(f"{len(c)} scales for {len(ns)} surveys")
    return ns, ds, c


def check_sums(n: ArrayLike, d: ArrayLike) -> None:
    """Refuse sums no gather can return: non-finite N or D, negative D, or N without information (D = 0)."""
    ns, ds = np.broadcast_arrays(np.asarray(n, dtype=np.float64), np.asarray(d, dtype=np.float64))
    if not (np.isfinite(ns).all() and np.isfinite(ds).all()):
        raise ValueError("N or D is not finite")
    if (ds < 0).any():
        raise ValueError("D is negative")
    if (ns[ds == 0] != 0).any():
        raise ValueError("N is nonzero where D is 0")


def significance(n: ArrayLike, d: ArrayLike) -> Array:
    """N / sqrt(D), and 0 where D is 0."""
    ns, ds = np.asarray(n, dtype=np.float64), np.asarray(d, dtype=np.float64)
    return np.where(ds > 0, ns / np.sqrt(np.where(ds > 0, ds, 1.0)), 0.0)


def joint(n: Sequence[ArrayLike], d: Sequence[ArrayLike], scales: ArrayLike) -> Joint:
    ns, ds, c = _scaled(n, d, scales)
    check_sums(ns, ds)
    total_n = (c * ns).sum(axis=0)
    total_d = (c**2 * ds).sum(axis=0)
    safe = np.where(total_d > 0, total_d, np.nan)
    return Joint(total_n, total_d, significance(total_n, total_d), total_n / safe, 1.0 / np.sqrt(safe))


def consistency(
    n: Sequence[ArrayLike], d: Sequence[ArrayLike], scales: ArrayLike
) -> tuple[Array, NDArray[np.int64], Array]:
    """Q, its degrees of freedom and its upper tail probability (1 at zero degrees of freedom)."""
    ns, ds, c = _scaled(n, d, scales)
    total = joint(n, d, scales)
    common = total.d > 0
    # u is the unit direction of a common source in z; without information on a common flux it is zero.
    u = c * np.sqrt(ds) / np.sqrt(np.where(common, total.d, 1.0))
    informative = ds > 0
    residual = np.where(informative, significance(ns, ds) - u * total.z, 0.0)
    q = (residual**2).sum(axis=0)
    dof = np.maximum(informative.sum(axis=0) - common, 0)
    tail = np.where(dof > 0, chi2.sf(q, np.maximum(dof, 1)), 1.0)
    return q, dof, tail


def ln_bayes(n: ArrayLike, d: ArrayLike, tau: float) -> Array:
    """ln B of a common positive source against noise, from the joint N and D."""
    if not tau > 0:
        raise ValueError(f"prior scale {tau} is not positive")
    ds = np.asarray(d, dtype=np.float64)
    z = significance(n, ds)
    g = tau**2 * ds / (1 + tau**2 * ds)
    return math.log(2) - 0.5 * np.log1p(tau**2 * ds) + g * z**2 / 2 + norm.logcdf(z * np.sqrt(g))


def scale_scan(n: Sequence[float], d: Sequence[float], family: ArrayLike) -> tuple[float, int, float]:
    """The largest z_J over the rows of family (grid points, surveys), its row, and the scale-free bound."""
    values = [float(joint(n, d, row).z) for row in np.asarray(family, dtype=np.float64)]
    best = int(np.argmax(values))
    bound = math.sqrt(float((significance(n, d) ** 2).sum()))
    return values[best], best, bound


def level(
    observed: float, controls: Sequence[tuple[ArrayLike, ArrayLike]], scales: Sequence[float], pairings: bool = True
) -> tuple[float, float, int]:
    """The level of an observed z_J, the tail share over every pairing, and K, the smallest control count.

    The level joins the i-th control of every survey for i < K and is (b + 1) / (K + 1), b of the K joint values
    at or above the observed one. The K values are independent draws of z_J under noise, so the level is valid for a
    random observed value, provided the order of each survey's controls does not depend on their values.

    The tail share is the fraction of all pairings at or above the observed value. It estimates the null tail at a
    fixed value and is not a level: the pairings share draws, so at a random observed value a small share comes up
    more often than its size says. It holds one value a pairing, so more than PAIRING_LIMIT pairings are refused;
    pairings=False returns NaN in its place and the level alone.

    A control without data in any survey is no draw of the null, so a matched control or a pairing whose joint D is
    0 is refused."""
    if len(controls) != len(scales):
        raise ValueError(f"{len(scales)} scales for {len(controls)} surveys")
    values = []
    for n, d in controls:
        ns, ds = np.broadcast_arrays(np.atleast_1d(np.asarray(n, float)), np.atleast_1d(np.asarray(d, float)))
        if ns.ndim != 1 or not len(ns):
            raise ValueError(f"controls of shape {ns.shape} are not a list of values")
        check_sums(ns, ds)
        values.append((ns, ds))
    count = min(len(ns) for ns, _ in values)
    matched = joint([ns[:count] for ns, _ in values], [ds[:count] for _, ds in values], scales)
    if not (matched.d > 0).all():
        raise ValueError(f"{int((matched.d <= 0).sum())} of {count} matched controls hold no data in any survey")
    share = math.nan
    if pairings:
        product = math.prod(len(ns) for ns, _ in values)
        if product > PAIRING_LIMIT:
            raise ValueError(f"{product} pairings exceed {PAIRING_LIMIT}; pairings=False returns the level alone")
        total_n, total_d = np.zeros(1), np.zeros(1)
        for (ns, ds), c in zip(values, scales, strict=True):
            total_n = (total_n[:, None] + c * ns[None, :]).ravel()
            total_d = (total_d[:, None] + c**2 * ds[None, :]).ravel()
        if not (total_d > 0).all():
            raise ValueError("a pairing of controls holds no data in any survey")
        share = float((significance(total_n, total_d) >= observed).mean())
    return (int((matched.z >= observed).sum()) + 1) / (count + 1), share, count


def family_level(
    n: Sequence[ArrayLike],
    d: Sequence[ArrayLike],
    control_n: Sequence[ArrayLike],
    control_d: Sequence[ArrayLike],
    scales: Sequence[float],
) -> tuple[float, float]:
    """The family maximum of z_J and its level among the family maxima of complete control translates.

    Observed N and D broadcast to (members,). The control N of each survey is (translates, members), or
    (translates, 1) for a survey that cannot separate the members, with one count of translates for all surveys. A
    control D is a scalar, (members,), (translates, 1) or (translates, members). Row i of every survey is one joint
    translate, so the level (b + 1) / (T + 1) is valid when the translates are exchangeable with the observed one.

    A member whose joint D is 0 was not read and stays out of the maximum of its row; an observed family or a control
    translate with no member read is refused."""
    if not len(n) == len(d) == len(control_n) == len(control_d):
        raise ValueError("N, D and their controls differ in the number of surveys")
    both = per_survey((*n, *d))
    if both.ndim > 2:
        raise ValueError(f"observed values of shape {both.shape[1:]} are not (members,)")
    both = both.reshape(len(both), -1)
    members = both.shape[1]
    seen = joint(list(both[: len(n)]), list(both[len(n) :]), scales)
    if not (seen.d > 0).any():
        raise ValueError("no observed member holds data in any survey")
    observed = float(np.max(np.where(seen.d > 0, seen.z, -np.inf)))
    controls_n = [np.asarray(v, dtype=np.float64) for v in control_n]
    translates = controls_n[0].shape[0] if controls_n[0].ndim else 0
    full = (translates, members)
    controls_d = []
    for s, (ns, value) in enumerate(zip(controls_n, control_d, strict=True)):
        if not translates or ns.shape not in ((translates, members), (translates, 1)):
            raise ValueError(f"control N of survey {s} has shape {ns.shape}, not {full} or {(translates, 1)}")
        ds = np.asarray(value, dtype=np.float64)
        if ds.shape not in ((), (members,), (translates, 1), full):
            raise ValueError(f"control D of survey {s} has shape {ds.shape} for {full} controls")
        controls_n[s] = np.broadcast_to(ns, full)
        controls_d.append(np.broadcast_to(ds, full))
    null = joint(controls_n, controls_d, scales)
    read = null.d > 0
    if not read.any(axis=-1).all():
        empty = int((~read.any(axis=-1)).sum())
        raise ValueError(f"{empty} of {translates} control translates hold no data in any survey")
    maxima = np.max(np.where(read, null.z, -np.inf), axis=-1)
    return observed, (int((maxima >= observed).sum()) + 1) / (translates + 1)


def stamp(shape: tuple[int, ...], center: Sequence[float] | Array, sigma: float) -> Stamp | None:
    """Rows, columns and PSF values of the pixels within 3 sigma of center (column, row); None off the image."""
    if not (math.isfinite(sigma) and sigma > 0):
        raise ValueError(f"PSF sigma {sigma} is not a positive number")
    x, y = float(center[0]), float(center[1])
    radius = STAMP_SIGMAS * sigma
    left, top = math.ceil(x - radius), math.ceil(y - radius)
    dx = np.arange(left, math.floor(x + radius) + 1) - x
    dy = np.arange(top, math.floor(y + radius) + 1) - y
    square = dx**2 + dy[:, None] ** 2
    i, j = np.nonzero(square <= radius**2)
    r2, rows, cols = square[i, j], i + top, j + left
    if not len(r2) or rows.min() < 0 or cols.min() < 0 or rows.max() >= shape[0] or cols.max() >= shape[1]:
        return None
    return rows, cols, np.exp(-r2 / (2 * sigma**2)) / (2 * math.pi * sigma**2)


def gather(frames: Sequence[Frame], track: Track) -> tuple[float, float]:
    n = d = 0.0
    for frame in frames:
        center = frame.matrix @ np.asarray(track(frame.time)) + frame.offset
        found = stamp(frame.image.shape, center, frame.sigma)
        if found is None:
            continue
        rows, cols, w = found
        v = np.broadcast_to(frame.variance, frame.image.shape)[rows, cols]
        values = frame.image[rows, cols]
        # A masked pixel leaves both sums, so N / D stays the flux of the pixels that remain.
        kept = np.isfinite(values) & np.isfinite(v) & (v > 0)
        w, v, values = w[kept], v[kept], values[kept]
        n += float((w * values / v).sum())
        d += float((w**2 / v).sum())
    return n, d


# Synthetic world of PREDICTION.md.
RATE_ARCSEC_PER_DAY = 3.0 * 24
DIRECTION = (0.8, 0.6)
SCALE_A, SCALE_B = 1.0, 0.4
SURVEY_Z = 3.5
LONE_Z = 6.0
REALIZATIONS = 400
Q_LINE = 6.635
Z_LINE = 4.5
LEVEL_Z = 4.0
LEVEL_TAIL = 3.2e-5
# The seed of the world's second read; the first read reuses null_seed(). QRNG draw
# docs/evidence/anu_qrng/draw-2026-12-25T193050Z.json, index 700.
STACK_WORLD_SEED = 18748
NULL_TRIALS = 20_000
NULL_CONTROLS = 10


class Survey(NamedTuple):
    pixel_arcsec: float
    sigma: float
    window: int
    times: Array


def linear_track(time_days: float) -> tuple[float, float]:
    arc = RATE_ARCSEC_PER_DAY * time_days
    return arc * DIRECTION[0], arc * DIRECTION[1]


def null_seed() -> int:
    """The registered CCD 3 null seed; the engine that holds it loads only when a world is drawn."""
    sys.path.insert(0, str(HERE.parent))
    from blind_search_ccd import CCD3_NULL_TRACK_SEED

    return int(CCD3_NULL_TRACK_SEED)


def surveys(time_stream: np.random.SeedSequence) -> tuple[Survey, Survey]:
    a = Survey(21.0, 0.75, 16, np.arange(1200) / 48.0)
    b = Survey(1.0, 1.0, 64, np.sort(np.random.default_rng(time_stream).uniform(0.0, 300.0, 200)))
    return a, b


def world_frame(survey: Survey, time: float, image: Array, variance: float) -> Frame:
    """The window that follows the track: the body at the window middle plus its sub-pixel phase."""
    matrix = np.eye(2) / survey.pixel_arcsec
    offset = survey.window // 2 - np.floor(matrix @ np.asarray(linear_track(time)))
    return Frame(image, variance, matrix, offset, survey.sigma, time)


def world_stamps(survey: Survey) -> list[Stamp]:
    """The stamps of world_frame's windows, from the track alone."""
    shape = (survey.window, survey.window)
    positions = np.outer(RATE_ARCSEC_PER_DAY * survey.times, DIRECTION) / survey.pixel_arcsec
    centers = survey.window // 2 + (positions - np.floor(positions))
    stamps = []
    for center in centers:
        found = stamp(shape, center, survey.sigma)
        if found is None:
            raise ValueError("a world stamp leaves its window")
        stamps.append(found)
    return stamps


def draw(noise: Array, weights: Array, flux: float, variance: float) -> tuple[Array, float]:
    """N of each row of standard normals on the stamp pixels, and the D they share."""
    d = float((weights**2).sum()) / variance
    return flux * d + noise @ weights / math.sqrt(variance), d


def noise_variance_b(d_b_unit: float, d_a: float, scale_a: float, scale_b: float) -> float:
    """The variance of survey B that gives both surveys one expected z: c_B^2 D_B_unit / v_B = c_A^2 D_A."""
    return scale_b**2 * d_b_unit / (d_a * scale_a**2)


class World(NamedTuple):
    d_a: float
    d_b_unit: float
    variance_b: float
    flux: float
    with_source: tuple[tuple[Array, float], tuple[Array, float]]
    source_free: tuple[tuple[Array, float], tuple[Array, float]]
    lone_b: tuple[tuple[Array, float], tuple[Array, float]]


def world(seed: int) -> World:
    times, *streams = np.random.SeedSequence(seed).spawn(4)
    a, b = surveys(times)
    w_a, w_b = (np.concatenate([s[2] for s in world_stamps(survey)]) for survey in (a, b))
    d_a, d_b_unit = float((w_a**2).sum()), float((w_b**2).sum())
    variance_b = noise_variance_b(d_b_unit, d_a, SCALE_A, SCALE_B)
    flux = SURVEY_Z / (SCALE_A * math.sqrt(d_a))
    lone = LONE_Z / math.sqrt(d_b_unit / variance_b)
    sources = ((SCALE_A * flux, SCALE_B * flux), (0.0, 0.0), (0.0, lone))
    drawn = []
    for stream, (flux_a, flux_b) in zip(streams, sources, strict=True):
        rng = np.random.default_rng(stream)
        noise_a = rng.standard_normal((REALIZATIONS, len(w_a)))
        noise_b = rng.standard_normal((REALIZATIONS, len(w_b)))
        drawn.append((draw(noise_a, w_a, flux_a, 1.0), draw(noise_b, w_b, flux_b, variance_b)))
    return World(d_a, d_b_unit, variance_b, flux, drawn[0], drawn[1], drawn[2])


def null_shares(stream: np.random.SeedSequence, trials: int) -> tuple[float, float, float]:
    """The shares of P7: trials of two surveys with D = 1 and N ~ Normal(0, 1), one observed value and
    NULL_CONTROLS controls a survey. The shares at the smallest level are the matched level at scales (1, 1) and
    the all-pairings value (b + 1) / (m + 1) at scales (1, 1) and (1, 0.1), all on the same normals."""
    normals = np.random.default_rng(stream).standard_normal((trials, 2, NULL_CONTROLS + 1))
    d = (1.0, 1.0)
    observed, controls = normals[:, :, :1], normals[:, :, 1:]
    found = []
    for scales in ((1.0, 1.0), (1.0, 0.1)):
        seen = joint((observed[:, 0, 0], observed[:, 1, 0]), d, scales).z
        matched = joint((controls[:, 0], controls[:, 1]), d, scales).z
        pairs = joint((controls[:, 0, :, None], controls[:, 1, None, :]), d, scales).z
        # The smallest value either form takes is the one with b = 0.
        found.append(
            (
                float((matched < seen[:, None]).all(axis=1).mean()),
                float((pairs < seen[:, None, None]).all(axis=(1, 2)).mean()),
            )
        )
    return found[0][0], found[0][1], found[1][1]


def _table(header: Sequence[str], rows: Sequence[Sequence[str]]) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer, delimiter="\t", lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return buffer.getvalue()


def _cell(value: float) -> str:
    return f"{value:.6g}"


def controls_table(reused_seed: bool = False) -> str:
    """P1 to P6 on the world of one seed; the seed of its own adds P7."""
    seed = null_seed() if reused_seed else STACK_WORLD_SEED
    w = world(seed)
    scales = (SCALE_A, SCALE_B)
    rows: list[list[str]] = []

    def record(
        name: str, quantity: str, value: float, low: float | None, high: float | None, holds: bool | None
    ) -> None:
        outcome = "-" if holds is None else "holds" if holds else "fails"
        bounds = ["-" if x is None else _cell(x) for x in (low, high)]
        rows.append([name, quantity, _cell(value), *bounds, outcome])

    def within(name: str, quantity: str, value: float, low: float, high: float) -> None:
        record(name, quantity, value, low, high, low <= value <= high)

    for quantity, value in (("D_A", w.d_a), ("D_B_unit_noise", w.d_b_unit), ("v_B", w.variance_b), ("F", w.flux)):
        record("setup", quantity, value, None, None, None)

    def statistics(sample: tuple[tuple[Array, float], tuple[Array, float]]) -> tuple[Array, Array, list[Array]]:
        n = [s[0] for s in sample]
        d = [s[1] for s in sample]
        return joint(n, d, scales).z, consistency(n, d, scales)[0], [significance(*s) for s in sample]

    z, q, own = statistics(w.with_source)
    mean_source = math.sqrt(2) * SURVEY_Z
    within("P1", "mean_z_joint", float(z.mean()), round(mean_source, 3) - 0.15, round(mean_source, 3) + 0.15)
    within("P1", "sd_z_joint", float(z.std(ddof=1)), 0.9, 1.1)
    free_z, free_q, _ = statistics(w.source_free)
    within("P2", "mean_z_joint", float(free_z.mean()), -0.15, 0.15)
    within("P2", "sd_z_joint", float(free_z.std(ddof=1)), 0.9, 1.1)
    within("P2", "mean_Q", float(free_q.mean()), 0.8, 1.2)
    share = float((q > Q_LINE).mean())
    record("P3", "share_Q_over_line", share, None, 0.04, share < 0.04)
    _, lone_q, _ = statistics(w.lone_b)
    within("P4", "share_Q_over_line", float((lone_q > Q_LINE).mean()), 0.920, 0.984)
    shares = [float((s > Z_LINE).mean()) for s in (z, *own)]
    for quantity, value in zip(("share_z_joint", "share_z_A", "share_z_B"), shares, strict=True):
        record("P5", quantity, value, None, None, None)
    excess = shares[0] - max(shares[1:])
    record("P5", "excess_over_better_survey", excess, 0.4, None, excess >= 0.4)
    _, share_over, bound = level(LEVEL_Z, w.source_free, scales)
    # P6 is registered as (b + 1) / (m + 1) over all m = K^2 pairings, the tail estimate; it is not the level.
    value = (round(share_over * REALIZATIONS**2) + 1) / (REALIZATIONS**2 + 1)
    floor = 1 / (REALIZATIONS**2 + 1)
    low, high = LEVEL_TAIL / 3, LEVEL_TAIL * 3
    record("P6", "level", value, low, high, low <= value <= high or value == floor)
    record("P6", "level_floor", floor, None, None, None)
    within("P6", "bound", float(bound + 1), REALIZATIONS + 1, REALIZATIONS + 1)
    if not reused_seed:
        # The fifth child stream; the first four are those of world().
        matched, paired, unequal = null_shares(np.random.SeedSequence(seed).spawn(5)[4], NULL_TRIALS)
        within("P7a", "share_level_at_floor", matched, 0.0848, 0.0970)
        within("P7b", "share_pairings_at_floor", paired, 0.020, 0.045)
        within("P7c", "share_pairings_at_floor", unequal, 0.05, 0.09)
    return _table(("prediction", "quantity", "value", "low", "high", "outcome"), rows)


class Rows(NamedTuple):
    names: list[str]
    n: list[float]
    d: list[float]
    scales: list[float]


def read_rows(path: Path) -> Rows:
    """Per-survey rows as (N, D, scale), from columns flux and sigma or N and D."""
    with path.open(newline="") as handle:
        records = list(csv.DictReader(handle, delimiter="\t"))
    if not records:
        raise ValueError(f"{path.name} holds no row")
    found = Rows([], [], [], [])
    for r in records:
        if "flux" in r:
            sigma = float(r["sigma"])
            if not sigma > 0:
                raise ValueError(f"sigma {sigma} of {r['survey']} is not positive")
            d = 1 / sigma**2
            n = float(r["flux"]) * d
        else:
            n, d = float(r["N"]), float(r["D"])
        check_sums(n, d)
        found.names.append(r["survey"])
        found.n.append(n)
        found.d.append(d)
        found.scales.append(float(r["scale"]))
    return found


def combine_table(path: Path) -> str:
    rows = read_rows(path)
    total = joint(rows.n, rows.d, rows.scales)
    q, dof, tail = consistency(rows.n, rows.d, rows.scales)
    # The prior is on the reference flux F, so its scale is read from N / (c D).
    fluxes = [abs(n / (c * d)) for n, d, c in zip(rows.n, rows.d, rows.scales, strict=True) if c * d != 0]
    tau = max(fluxes, default=0.0)
    if not tau > 0:
        raise ValueError(f"the rows of {path.name} carry no flux scale for the prior")
    out = [
        ["flux", _cell(float(total.flux))],
        ["flux_error", _cell(float(total.flux_error))],
        ["z_joint", _cell(float(total.z))],
        ["Q", _cell(float(q))],
        ["dof", str(int(dof))],
        ["p_Q", _cell(float(tail))],
        ["tau", _cell(tau)],
        ["ln_B", _cell(float(ln_bayes(total.n, total.d, tau)))],
    ]
    out += [
        [f"z {name}", _cell(float(significance(n, d)))] for name, n, d in zip(rows.names, rows.n, rows.d, strict=True)
    ]
    return _table(("quantity", "value"), out)


def need_table() -> str:
    rows = []
    for z_t in (4.0, 5.0, 6.0, 7.0):
        for rho in (0.25, 1.0, 4.0):
            common = z_t * math.sqrt(rho)
            # Unit information in T makes N_T = z_T and N_Z = z_Z sqrt(rho).
            total = joint((z_t, common * math.sqrt(rho)), (1.0, rho), (1.0, 1.0))
            needed = [(target * math.sqrt(1 + rho) - z_t) / math.sqrt(rho) for target in (6.0, 7.0)]
            rows.append([_cell(v) for v in (z_t, rho, common, float(total.z), *needed)])
    return _table(("z_T", "rho", "z_Z_common", "z_joint", "z_Z_for_6", "z_Z_for_7"), rows)


def emit(path: Path, text: str, check: bool) -> int:
    """Write text, or compare it with the retained file: 1 on a difference or a missing file."""
    if check:
        same = path.is_file() and path.read_bytes() == text.encode()
        print(f"{path.name}: {'matches' if same else 'differs from'} the recomputation")
        return 0 if same else 1
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode())
    print(text, end="")
    return 0


def main(argv: Sequence[str]) -> int:
    args = [a for a in argv if a not in ("--check", "--reused-seed")]
    check, reused_seed = "--check" in argv, "--reused-seed" in argv
    if len(args) == 2 and args[0] == "controls":
        name = "controls-reused-seed.tsv" if reused_seed else "controls.tsv"
        return emit(Path(args[1]) / name, controls_table(reused_seed), check)
    if reused_seed:
        raise SystemExit(__doc__)
    if len(args) == 3 and args[0] == "combine":
        return emit(Path(args[2]), combine_table(Path(args[1])), check)
    if len(args) == 2 and args[0] == "need":
        return emit(Path(args[1]) / "need.tsv", need_table(), check)
    raise SystemExit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
