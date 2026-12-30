"""Parallax-gravity demodulation, exact dyadic track-tree stacking, and linear heliocentric orbit fitting.

Three classical operator factorizations reorganize archival solar-system moving-object search:

1. Rigid observer-parallax and zero-parameter solar transverse gravitational demodulation leaves a
   sky residual that falls below 0.10 pixel over a 24.97-day TESS sector only beyond about 27 au
   observer-target distance, where unknown target radial velocity couples to Earth's parallax;
   five radial-rate sheets (five times the track count) lower that distance to about 15 au.
2. An exact shift-normalized dyadic interval-DAG (`DyadicTrackTree`) shares partial sums across
   every sub-interval of an arbitrary rounded track bank `(dx, dy)` in bottom-up 4-tuple merge
   order, reproducing `blind_search.shift_sum` on interior core pixels while reducing 2D image
   additions from `M * (N_t - 1)` by a factor near 9.5 at `N_t = 190` for banks of 1e4 tracks or more; the
   factor grows with `N_t`.
3. A profiled 6-parameter linear inverse-distance plus solar-gravity generalized least-squares
   solver (`fit_heliocentric_linear_track`) fits `(xi_0, eta_0, omega_ra, omega_dec, pi_delta, gamma_r)`
   across TESS cadence bins and multi-epoch Gaia astrometric transits for both bound and unbound
   hyperbolic solar-system trajectories.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from functools import partial

import numpy as np
from scipy.linalg import lstsq
from scipy.optimize import least_squares

import parallel
import parallel_threads

from .blind_search import (
    ARCSEC_PER_RAD,
    AU_KM,
    GM_SUN_KM3_S2,
    escape_speed_au_day,
    huber_kappa,
    tangent_basis,
)
from .primitives import (
    APERTURE_HALF,
    APERTURE_SIZE,
    EPSF_GRID_SIZE,
    EPSF_OVERSAMPLE_FACTOR,
)

# Radial velocity fractions of the escape speed, dense near the ball's surface and at the edges of five radial sheets.
RADIAL_FRACTIONS: tuple[float, ...] = (
    -0.99, -0.95, -0.9, -0.85, -0.7071067811865476, -0.6, -0.4, -0.2, 0.0,
    0.2, 0.4, 0.6, 0.7071067811865476, 0.85, 0.9, 0.95, 0.99,
)  # fmt: skip

GM_SUN_AU3_DAY2: float = GM_SUN_KM3_S2 * (86_400.0**2) / (AU_KM**3)
EARTH_ORBITAL_SPEED_AU_DAY: float = math.sqrt(GM_SUN_AU3_DAY2)


@dataclass(frozen=True)
class DyadicMergeLevel:
    """One binary interval merge `[a, c) + [c, b) -> [a, b)` in a shift-normalized track DAG."""

    start_bin: int
    mid_bin: int
    end_bin: int
    n_patterns: int
    left_ids: np.ndarray
    right_ids: np.ndarray
    step_dx: np.ndarray
    step_dy: np.ndarray


@dataclass(frozen=True)
class DyadicTrackTree:
    """Exact shift-normalized dyadic interval-DAG over an integer shift bank `(M, N_t)`."""

    n_tracks: int
    n_bins: int
    max_abs_dx: int
    max_abs_dy: int
    root_pattern_ids: np.ndarray
    origin_dx: np.ndarray
    origin_dy: np.ndarray
    levels: tuple[tuple[DyadicMergeLevel, ...], ...]
    tree_additions: int
    brute_additions: int

    @property
    def compression_ratio(self) -> float:
        """Ratio of brute-force 2D shift-sum additions to dyadic DAG 2D image additions."""
        return float(self.brute_additions) / float(max(self.tree_additions, 1))


@dataclass(frozen=True)
class HeliocentricLinearFit:
    """Fitted 6-parameter inverse-distance plus solar-gravity astrometric trajectory."""

    xi0_rad: float
    eta0_rad: float
    omega_east_rad_day: float
    omega_north_rad_day: float
    pi_delta_inv_au: float
    gamma_radial_per_day: float
    max_residual_px: float
    rms_residual_px: float
    n_epochs: int

    @property
    def delta_au(self) -> float:
        """Estimated observer-target distance at `t0` in au (`inf` at zero parallax)."""
        return math.inf if self.pi_delta_inv_au <= 0.0 else 1.0 / self.pi_delta_inv_au


@dataclass(frozen=True)
class DemodulatedTrackBank:
    """Deduplicated integer shift bank `(dx, dy)` over tangential escape disk x radial-velocity sheets."""

    dx: np.ndarray
    dy: np.ndarray
    velocities_au_day: np.ndarray
    n_radial_sheets: int
    raw_candidates: int
    distinct_tracks: int


def am_gm_perspective_bound_px(
    heliocentric_au: float,
    delta_au: float,
    span_days: float = 24.97,
    pixel_arcsec: float = 21.0,
) -> float:
    """Self-perspective AM-GM bound (pixels) over bound target velocities in a stationary-observer frame.

    For any bound orbit `v_parallel^2 + ||v_perp||^2 <= 2 mu / r_0`, AM-GM yields
    `|v_parallel| * ||v_perp|| <= mu / r_0`. On `[-T/2, T/2]`, the minimax linear approximation to
    `tau^2` leaves residual `(T/2)^2 / 2 = T^2 / 8`, giving `mu * T^2 / (8 * theta_px * r_0 * Delta_0^2)`.
    Moving observers add the bilinear observer-target coupling quantified by `coupled_perspective_bound_px`.
    """
    if not (
        math.isfinite(heliocentric_au)
        and heliocentric_au > 0.0
        and math.isfinite(delta_au)
        and delta_au > 0.0
        and math.isfinite(span_days)
        and span_days > 0.0
        and math.isfinite(pixel_arcsec)
        and pixel_arcsec > 0.0
    ):
        raise ValueError("distances, span_days, and pixel_arcsec must be finite and positive")
    theta_px = pixel_arcsec / ARCSEC_PER_RAD
    return float(GM_SUN_AU3_DAY2 * (span_days**2) / (8.0 * theta_px * heliocentric_au * (delta_au**2)))


def coupled_perspective_bound_px(
    heliocentric_au: float,
    delta_au: float,
    geometry_name: str = "opposition",
    span_days: float = 24.97,
    pixel_arcsec: float = 21.0,
    *,
    line_of_sight_y: float | None = None,
) -> float:
    """Second-order Chebyshev estimate (pixels) including observer-target radial-parallax coupling.

    The expression bounds the quadratic term of the expansion only, so it is an empirical estimate of the integrated
    supremum: the solar-system record measures where it holds. `line_of_sight_y` is the component of the unit line
    of sight along Earth's velocity, for `geometry_name="phase"`.

    Zero-velocity rigid parallax subtraction removes `-v_obs_perp * v_obs_par / Delta_0^2` while leaving
    `c_2(v) = (-v_perp * v_par + v_perp * v_obs_par + v_obs_perp * v_par) / Delta_0^2`. Because
    `v_obs = sqrt(mu / 1 au)` exceeds `v_esc(r_0)` by `sqrt(r_0 / 2)`, unknown target radial velocity `v_par`
    modulates Earth's reflex parallax amplitude by `~ sqrt(2 * r_0 / 1 au)` times the self-perspective bound.
    """
    if geometry_name not in ("opposition", "quadrature", "phase"):
        raise ValueError("geometry_name must be 'opposition', 'quadrature' or 'phase'")
    if geometry_name == "phase" and not (line_of_sight_y is not None and abs(line_of_sight_y) <= 1.0):
        raise ValueError("phase geometry needs the Earth-velocity projection of the line of sight")
    if not (
        math.isfinite(heliocentric_au)
        and heliocentric_au > 1.0
        and math.isfinite(delta_au)
        and delta_au > 0.0
        and math.isfinite(span_days)
        and span_days > 0.0
        and math.isfinite(pixel_arcsec)
        and pixel_arcsec > 0.0
    ):
        raise ValueError("require heliocentric_au > 1.0 and positive finite delta_au, span_days, pixel_arcsec")

    v_esc = escape_speed_au_day(heliocentric_au)
    if geometry_name == "opposition":
        v_obs_par_abs = 0.0
        v_obs_perp = EARTH_ORBITAL_SPEED_AU_DAY
    elif geometry_name == "quadrature":
        # At quadrature r0 = (1, +-Delta_0, 0), obs0 = (1, 0, 0), v_obs0 = (0, v_earth, 0) || +-n0.
        v_obs_par_abs = EARTH_ORBITAL_SPEED_AU_DAY
        v_obs_perp = 0.0
    else:
        y = float(line_of_sight_y or 0.0)
        v_obs_par_abs = EARTH_ORBITAL_SPEED_AU_DAY * abs(y)
        v_obs_perp = EARTH_ORBITAL_SPEED_AU_DAY * math.sqrt(1.0 - y * y)

    # Maximize |sin(psi)| * (v_obs_par_abs + v_esc * |cos(psi)|) + |cos(psi)| * v_obs_perp over psi in [0, pi/2].
    psi_grid = np.linspace(0.0, 0.5 * math.pi, 2049)
    s_psi = np.sin(psi_grid)
    c_psi = np.cos(psi_grid)
    c2_max = (v_esc / (delta_au * delta_au)) * float(
        np.max(s_psi * (v_obs_par_abs + v_esc * c_psi) + c_psi * v_obs_perp)
    )
    theta_px = pixel_arcsec / ARCSEC_PER_RAD
    return float((span_days * span_days) / (8.0 * theta_px) * c2_max)


def rigid_parallax_and_gravity_offsets_px(
    times: np.ndarray,
    obs_xyz: np.ndarray,
    t0: float,
    obs_xyz0: np.ndarray,
    n0: np.ndarray,
    delta_au: float,
    *,
    pixel_arcsec: float = 21.0,
    include_solar_gravity: bool = True,
) -> tuple[np.ndarray, np.ndarray]:
    """Zero-velocity gnomonic sky displacements (pixels) from observer parallax and solar gravity at `delta_au`."""
    t_arr = np.asarray(times, dtype=np.float64)
    obs = np.asarray(obs_xyz, dtype=np.float64)
    obs0 = np.asarray(obs_xyz0, dtype=np.float64)
    n_unit = np.asarray(n0, dtype=np.float64)
    norm_n = float(np.linalg.norm(n_unit))
    if t_arr.ndim != 1 or obs.shape != (t_arr.size, 3) or obs0.shape != (3,) or norm_n <= 0.0 or delta_au <= 0.0:
        raise ValueError("invalid observer geometry or distance")
    n_unit = n_unit / norm_n
    east, north = tangent_basis(n_unit)

    tau = t_arr - float(t0)
    r0_vec = obs0 + float(delta_au) * n_unit
    r0_mag = float(np.linalg.norm(r0_vec))
    if include_solar_gravity and r0_mag > 0.0:
        # Exact Lagrange f-series through O(tau^2) for a zero-velocity reference state at r0_vec.
        grav = -0.5 * GM_SUN_AU3_DAY2 / (r0_mag**3) * (tau[:, None] ** 2) * r0_vec[None, :]
    else:
        grav = np.zeros_like(obs)

    p_vec = float(delta_au) * n_unit[None, :] - (obs - obs0[None, :]) + grav
    depth = p_vec @ n_unit
    if np.any(depth <= 0.0):
        raise ValueError("reference trajectory crosses behind the observer tangent plane")
    scale = ARCSEC_PER_RAD / float(pixel_arcsec)
    dx_px = ((p_vec @ east) / depth) * scale
    dy_px = ((p_vec @ north) / depth) * scale
    return dx_px, dy_px


def _chebyshev_line_residual_1d(tau: np.ndarray, values: np.ndarray, n_iters: int = 25) -> np.ndarray:
    """Minimax (L_infinity) linear-fit residual `values - (a + b * tau)` via Lawson reweighting."""
    design = np.column_stack((np.ones_like(tau), tau))
    weights = np.ones(tau.shape[0], dtype=np.float64)
    best_res = values - design @ lstsq(design, values, lapack_driver="gelsy")[0]
    best_sup = float(np.max(np.abs(best_res)))
    for _ in range(n_iters):
        w_sqrt = np.sqrt(weights)
        coeff, _, rank, _ = lstsq(design * w_sqrt[:, None], values * w_sqrt, lapack_driver="gelsy")
        if rank < 2:
            break
        res = values - design @ coeff
        sup = float(np.max(np.abs(res)))
        if sup < best_sup:
            best_sup = sup
            best_res = res
        weights = weights * np.maximum(np.abs(res), 1e-15 * max(sup, 1.0))
        w_sum = float(np.sum(weights))
        if not (math.isfinite(w_sum) and w_sum > 0.0):
            break
        weights /= w_sum
    return best_res


def _rk4_integrate_kepler(r0: np.ndarray, velocities: np.ndarray, span_days: float, half_steps: int) -> np.ndarray:
    """Fourth-order Runge-Kutta integration of two-body heliocentric orbits on `[-span/2, +span/2]`."""
    dt = span_days / 2.0 / float(half_steps)

    def accel(pos: np.ndarray) -> np.ndarray:
        rad = np.linalg.norm(pos, axis=-1, keepdims=True)
        return -GM_SUN_AU3_DAY2 * pos / (rad**3)

    def march(step: float) -> np.ndarray:
        x = np.broadcast_to(r0[None, :], (velocities.shape[0], 3)).copy()
        v = velocities.copy()
        traj = [x.copy()]
        for _ in range(half_steps):
            k1x, k1v = v, accel(x)
            k2x, k2v = v + 0.5 * step * k1v, accel(x + 0.5 * step * k1x)
            k3x, k3v = v + 0.5 * step * k2v, accel(x + 0.5 * step * k2x)
            k4x, k4v = v + step * k3v, accel(x + step * k3x)
            x = x + (step / 6.0) * (k1x + 2.0 * k2x + 2.0 * k3x + k4x)
            v = v + (step / 6.0) * (k1v + 2.0 * k2v + 2.0 * k3v + k4v)
            traj.append(x.copy())
        return np.asarray(traj, dtype=np.float64)

    back = march(-dt)[:0:-1]
    fwd = march(dt)
    return np.concatenate((back, fwd), axis=0)


def rk4_demodulated_linearity_supremum_px(
    r_au: float,
    geometry_name: str,
    *,
    span_days: float = 24.97,
    pixel_arcsec: float = 21.0,
    half_steps: int = 80,
    angles: int = 16,
    radial_fractions: Sequence[float] = RADIAL_FRACTIONS,
    phase_rad: float | None = None,
) -> dict[str, float]:
    """Measure supremum linear residual (pixels) over the 3D bound escape sphere after parallax+gravity demodulation.

    The value is the maximum over a finite velocity sample (`radial_fractions` of the escape speed, `angles` azimuths,
    half and full tangential remainder), so sampling reads below the supremum over the velocity ball. Each residual
    takes a Chebyshev line per axis, which is no smaller than the planar minimax residual, so the value is an
    estimate and not a bound on either side. `geometry_name`
    `"phase"` places the target at heliocentric longitude `phase_rad` in the observer's orbital plane.
    """
    if geometry_name not in ("opposition", "quadrature", "phase"):
        raise ValueError("geometry_name must be 'opposition', 'quadrature' or 'phase'")
    if (geometry_name == "phase") != (phase_rad is not None):
        raise ValueError("phase_rad belongs to the phase geometry")
    if r_au <= 1.0:
        raise ValueError("r_au must exceed 1.0 au")

    escape = escape_speed_au_day(r_au)
    steps = 2 * half_steps + 1
    tau = np.linspace(-span_days / 2.0, span_days / 2.0, steps)
    omega_earth = EARTH_ORBITAL_SPEED_AU_DAY * tau
    obs_xyz = np.stack((np.cos(omega_earth), np.sin(omega_earth), np.zeros_like(tau)), axis=-1)
    obs0 = np.array([1.0, 0.0, 0.0], dtype=np.float64)
    scale = ARCSEC_PER_RAD / float(pixel_arcsec)

    sides = (1.0, -1.0) if geometry_name == "quadrature" else (1.0,)
    worst_demod = 0.0
    worst_radial_sheets = 0.0
    worst_parallax_only = 0.0
    worst_raw = 0.0
    delta_val = 0.0
    n_radial_sheets = 5

    for side in sides:
        if phase_rad is not None:
            r0 = np.array([r_au * math.cos(phase_rad), r_au * math.sin(phase_rad), 0.0], dtype=np.float64)
        elif geometry_name == "opposition":
            r0 = np.array([r_au, 0.0, 0.0], dtype=np.float64)
        else:
            r0 = np.array([1.0, side * math.sqrt(r_au * r_au - 1.0), 0.0], dtype=np.float64)
        p0 = r0 - obs0
        delta_val = float(np.linalg.norm(p0))
        n0 = p0 / delta_val
        east, north = tangent_basis(n0)

        vel_list = [np.zeros(3, dtype=np.float64)]
        az = np.arange(angles, dtype=np.float64) * (2.0 * math.pi / float(angles))
        for f_rad in radial_fractions:
            if abs(f_rad) >= 1.0:
                continue
            max_tan = math.sqrt(max(0.0, 1.0 - f_rad * f_rad))
            for f_tan_scale in (0.5, 1.0):
                f_tan = f_tan_scale * max_tan
                for angle in az:
                    vel_list.append(
                        escape * (f_rad * n0 + f_tan * (math.cos(float(angle)) * east + math.sin(float(angle)) * north))
                    )
        velocities = np.asarray(vel_list, dtype=np.float64)

        bodies = _rk4_integrate_kepler(r0, velocities, span_days, half_steps)
        rel = bodies - obs_xyz[:, None, :]
        depth = np.einsum("tbk,k->tb", rel, n0)
        x_raw = np.einsum("tbk,k->tb", rel, east) / depth * scale
        y_raw = np.einsum("tbk,k->tb", rel, north) / depth * scale

        ref_dx, ref_dy = rigid_parallax_and_gravity_offsets_px(
            tau, obs_xyz, 0.0, obs0, n0, delta_val, pixel_arcsec=pixel_arcsec, include_solar_gravity=True
        )
        par_dx, par_dy = rigid_parallax_and_gravity_offsets_px(
            tau, obs_xyz, 0.0, obs0, n0, delta_val, pixel_arcsec=pixel_arcsec, include_solar_gravity=False
        )

        x_demod = x_raw - ref_dx[:, None]
        y_demod = y_raw - ref_dy[:, None]
        x_par = x_raw - par_dx[:, None]
        y_par = y_raw - par_dy[:, None]

        # Screen candidates by their vectorized OLS residual, then refit the top ones with a per-axis Chebyshev line.
        design = np.column_stack((np.ones_like(tau), tau))
        rx_ols = x_demod - design @ lstsq(design, x_demod, lapack_driver="gelsy")[0]
        ry_ols = y_demod - design @ lstsq(design, y_demod, lapack_driver="gelsy")[0]
        rad_ols = np.hypot(rx_ols, ry_ols).max(axis=0)
        top_indices = np.argsort(-rad_ols)[:12]
        for idx in top_indices:
            rx = _chebyshev_line_residual_1d(tau, x_demod[:, idx])
            ry = _chebyshev_line_residual_1d(tau, y_demod[:, idx])
            worst_demod = max(worst_demod, float(np.max(np.hypot(rx, ry))))

        # 5-sheet kinematic radial-rate + trial-slope perspective demodulation: each trial velocity knows its own
        # tangential rate omega = v_perp / Delta_0 and snaps v_par to the nearest of 5 uniform sheets in [-v_esc, v_esc]
        sheet_centers = np.linspace(
            -escape * (1.0 - 1.0 / n_radial_sheets),
            escape * (1.0 - 1.0 / n_radial_sheets),
            n_radial_sheets,
        )
        v_par_true = velocities @ n0
        nearest_sheet = sheet_centers[np.argmin(np.abs(v_par_true[:, None] - sheet_centers[None, :]), axis=1)]
        v_trial = (velocities - v_par_true[:, None] * n0[None, :]) + nearest_sheet[:, None] * n0[None, :]
        grav_vec = -0.5 * GM_SUN_AU3_DAY2 / (float(np.linalg.norm(r0)) ** 3) * (tau[:, None] ** 2) * r0[None, :]
        p_model = (
            delta_val * n0[None, None, :]
            + tau[:, None, None] * v_trial[None, :, :]
            - (obs_xyz - obs0[None, :])[:, None, :]
            + grav_vec[:, None, :]
        )
        d_model = np.einsum("tbk,k->tb", p_model, n0)
        xm = np.einsum("tbk,k->tb", p_model, east) / d_model * scale
        ym = np.einsum("tbk,k->tb", p_model, north) / d_model * scale
        dx_sheet = x_raw - xm
        dy_sheet = y_raw - ym
        rxs = dx_sheet - design @ lstsq(design, dx_sheet, lapack_driver="gelsy")[0]
        rys = dy_sheet - design @ lstsq(design, dy_sheet, lapack_driver="gelsy")[0]
        for idx in np.argsort(-np.hypot(rxs, rys).max(axis=0))[:8]:
            rx = _chebyshev_line_residual_1d(tau, dx_sheet[:, idx])
            ry = _chebyshev_line_residual_1d(tau, dy_sheet[:, idx])
            worst_radial_sheets = max(worst_radial_sheets, float(np.max(np.hypot(rx, ry))))

        rx_p = x_par - design @ lstsq(design, x_par, lapack_driver="gelsy")[0]
        ry_p = y_par - design @ lstsq(design, y_par, lapack_driver="gelsy")[0]
        for idx in np.argsort(-np.hypot(rx_p, ry_p).max(axis=0))[:8]:
            rx = _chebyshev_line_residual_1d(tau, x_par[:, idx])
            ry = _chebyshev_line_residual_1d(tau, y_par[:, idx])
            worst_parallax_only = max(worst_parallax_only, float(np.max(np.hypot(rx, ry))))

        rx_r = x_raw - design @ lstsq(design, x_raw, lapack_driver="gelsy")[0]
        ry_r = y_raw - design @ lstsq(design, y_raw, lapack_driver="gelsy")[0]
        worst_raw = max(worst_raw, float(np.max(np.hypot(rx_r, ry_r))))

    am_gm = am_gm_perspective_bound_px(r_au, delta_val, span_days=span_days, pixel_arcsec=pixel_arcsec)
    coupled = coupled_perspective_bound_px(
        r_au,
        delta_val,
        geometry_name=geometry_name,
        span_days=span_days,
        pixel_arcsec=pixel_arcsec,
        line_of_sight_y=float(n0[1]) if geometry_name == "phase" else None,
    )
    return {
        "r_au": float(r_au),
        "delta_au": delta_val,
        "am_gm_self_bound_px": am_gm,
        "coupled_bound_px": coupled,
        "rk4_demodulated_sup_px": worst_demod,
        "rk4_5sheet_radial_demod_sup_px": worst_radial_sheets,
        "rk4_parallax_only_sup_px": worst_parallax_only,
        "rk4_raw_apparent_sup_px": worst_raw,
    }


def _dedup_four_int32(keys: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Deduplicate an `(M, 4)` int32 array; return `(unique_rows, inverse_ids)` deterministically."""
    contig = np.ascontiguousarray(keys, dtype=np.int32)
    row_dtype = np.dtype((np.void, contig.dtype.itemsize * 4))
    viewed = contig.view(row_dtype).ravel()
    _, first_idx, inverse = np.unique(viewed, return_index=True, return_inverse=True)
    # Reorder by first appearance so pattern indices stay independent of platform endianness.
    order = np.argsort(first_idx, kind="stable")
    remap = np.empty_like(order)
    remap[order] = np.arange(order.size)
    return contig[first_idx[order]], remap[inverse]


def build_dyadic_track_tree(dx: np.ndarray, dy: np.ndarray) -> DyadicTrackTree:
    """Build an exact shift-normalized dyadic interval-DAG from integer shift arrays `(M, N_t)`.

    At every internal interval `[a, b) = [a, c) + [c, b)`, two tracks share the identical shift-normalized
    sub-track on `[a, b)` if and only if they share the 4-tuple `(left_id, right_id, dx[c] - dx[a], dy[c] - dy[a])`.
    """
    dx_i = np.asarray(dx, dtype=np.int32)
    dy_i = np.asarray(dy, dtype=np.int32)
    if dx_i.ndim != 2 or dx_i.shape != dy_i.shape or dx_i.shape[0] == 0 or dx_i.shape[1] == 0:
        raise ValueError("dx and dy must be nonempty 2D integer arrays of identical shape")
    n_tracks, n_bins = dx_i.shape

    # Start with one leaf interval [t, t + 1) per bin; every track has pattern id 0 on a 1-bin leaf.
    intervals: list[tuple[int, int, np.ndarray]] = [
        (t, t + 1, np.zeros(n_tracks, dtype=np.int32)) for t in range(n_bins)
    ]
    all_levels: list[tuple[DyadicMergeLevel, ...]] = []
    total_additions = 0

    while len(intervals) > 1:
        next_intervals: list[tuple[int, int, np.ndarray]] = []
        level_merges: list[DyadicMergeLevel] = []
        idx = 0
        while idx < len(intervals):
            if idx + 1 < len(intervals):
                a, c, left_ids = intervals[idx]
                _, b, right_ids = intervals[idx + 1]
                step_x = dx_i[:, c] - dx_i[:, a]
                step_y = dy_i[:, c] - dy_i[:, a]
                quads = np.column_stack((left_ids, right_ids, step_x, step_y))
                uniq, merged_ids = _dedup_four_int32(quads)
                node = DyadicMergeLevel(
                    start_bin=a,
                    mid_bin=c,
                    end_bin=b,
                    n_patterns=int(uniq.shape[0]),
                    left_ids=uniq[:, 0].copy(),
                    right_ids=uniq[:, 1].copy(),
                    step_dx=uniq[:, 2].copy(),
                    step_dy=uniq[:, 3].copy(),
                )
                level_merges.append(node)
                next_intervals.append((a, b, merged_ids.astype(np.int32)))
                total_additions += int(uniq.shape[0])
                idx += 2
            else:
                next_intervals.append(intervals[idx])
                idx += 1
        all_levels.append(tuple(level_merges))
        intervals = next_intervals

    _, _, root_ids = intervals[0]
    max_dx = int(np.max(np.abs(dx_i)))
    max_dy = int(np.max(np.abs(dy_i)))
    return DyadicTrackTree(
        n_tracks=n_tracks,
        n_bins=n_bins,
        max_abs_dx=max_dx,
        max_abs_dy=max_dy,
        root_pattern_ids=root_ids,
        origin_dx=dx_i[:, 0].copy(),
        origin_dy=dy_i[:, 0].copy(),
        levels=tuple(all_levels),
        tree_additions=total_additions,
        brute_additions=n_tracks * max(n_bins - 1, 0),
    )


def _shifted_pair_sum(left: np.ndarray, right: np.ndarray, sx: int, sy: int) -> np.ndarray:
    """Return `out[y, x] = left[y, x] + right[y + sy, x + sx]`, zero-padded outside frame boundaries."""
    ny, nx = left.shape
    out = left.copy()
    x0, x1 = max(0, -sx), min(nx, nx - sx)
    y0, y1 = max(0, -sy), min(ny, ny - sy)
    if x0 < x1 and y0 < y1:
        out[y0:y1, x0:x1] += right[y0 + sy : y1 + sy, x0 + sx : x1 + sx]
    return out


def _translate_frame(image: np.ndarray, sx: int, sy: int) -> np.ndarray:
    """Return `out[y, x] = image[y + sy, x + sx]`, zero outside `[0, ny) x [0, nx)`."""
    if sx == 0 and sy == 0:
        return image.copy()
    ny, nx = image.shape
    out = np.zeros_like(image)
    x0, x1 = max(0, -sx), min(nx, nx - sx)
    y0, y1 = max(0, -sy), min(ny, ny - sy)
    if x0 < x1 and y0 < y1:
        out[y0:y1, x0:x1] = image[y0 + sy : y1 + sy, x0 + sx : x1 + sx]
    return out


# Pixel additions below which a loop runs on the calling thread: 0.07 s at the measured 7e7 additions a second.
THREADED_PIXEL_ADDITIONS = 5_000_000


def _fill(target: np.ndarray, one: Callable[[int], None]) -> None:
    """Run `one` for every image of `target`, in threads when the images hold enough pixels."""
    count = target.shape[0]
    size = max(1, -(-count // (8 * parallel.workers())))

    def chunk(start: int) -> None:
        for p in range(start, min(start + size, count)):
            one(p)

    threads = 1 if target.size < THREADED_PIXEL_ADDITIONS else None
    parallel_threads.ordered_thread_map(chunk, range(0, count, size), threads)


def evaluate_dyadic_track_tree(images: np.ndarray, tree: DyadicTrackTree) -> np.ndarray:
    """Evaluate all `M` track stacks `(M, ny, nx)` via bottom-up dyadic DAG traversal.

    On interior core pixels `[max_abs_dy : ny - max_abs_dy, max_abs_dx : nx - max_abs_dx]`, every intermediate
    and root shift stays inside `[0, ny) x [0, nx)`, so the output equals `blind_search.shift_sum` up to
    floating-point summation associativity (and bit-for-bit on integer cubes). Integer and boolean cubes are summed in
    int64, and a cube whose sums could leave int64 is refused.

    The patterns of one merge read finished banks and write one image each, so they run in threads that share the banks;
    the levels stay in order.
    """
    if images.ndim != 3 or images.shape[0] != tree.n_bins:
        raise ValueError("images must have shape (n_bins, ny, nx) matching tree.n_bins")
    ny, nx = images.shape[1], images.shape[2]
    if ny <= 2 * tree.max_abs_dy or nx <= 2 * tree.max_abs_dx:
        raise ValueError("cutout dimensions must exceed twice the maximum shift margin")
    if images.dtype.kind in "biu":
        bound = np.iinfo(np.int64)
        if int(images.min()) * tree.n_bins < bound.min or int(images.max()) * tree.n_bins > bound.max:
            raise OverflowError("the sums of this integer cube could leave int64")
        images = images.astype(np.int64)

    store: dict[tuple[int, int], np.ndarray] = {(t, t + 1): images[t : t + 1].copy() for t in range(tree.n_bins)}
    for level in tree.levels:
        next_keys: set[tuple[int, int]] = set()
        for node in level:
            merged = np.empty((node.n_patterns, ny, nx), dtype=images.dtype)
            left, right = store[(node.start_bin, node.mid_bin)], store[(node.mid_bin, node.end_bin)]
            _fill(merged, partial(_merge_pattern, merged, left, right, node))
            key = (node.start_bin, node.end_bin)
            store[key] = merged
            next_keys.add(key)
        # Release child banks once both halves have been consumed.
        consumed = [
            k
            for node in level
            for k in ((node.start_bin, node.mid_bin), (node.mid_bin, node.end_bin))
            if k not in next_keys
        ]
        for k in consumed:
            store.pop(k, None)

    out = np.empty((tree.n_tracks, ny, nx), dtype=images.dtype)
    _fill(out, partial(_place_track, out, store[(0, tree.n_bins)], tree))
    return out


def dyadic_blind_search_stack(
    score_cube: np.ndarray,
    weight_cube: np.ndarray,
    tree: DyadicTrackTree,
    *,
    kappa: float | None = None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Stack `score_cube` and `weight_cube` through one shared `DyadicTrackTree` (R-01).

    Returns `(snr_stack, score_sum, weight_sum)` of shape `(n_tracks, ny, nx)`, where
    `snr_stack = score_sum / sqrt(kappa * weight_sum)` wherever `weight_sum > 0` (`NaN` elsewhere). Passing
    `kappa=1.0` produces standard matched-filter S/N `F / sqrt(W)` from `(f_cube, w_cube)`, while `kappa=None`
    uses `huber_kappa()` for Huber score images `(u_cube, w_cube)`.
    """
    u_arr = np.asarray(score_cube, dtype=np.float64)
    w_arr = np.asarray(weight_cube, dtype=np.float64)
    if u_arr.ndim != 3 or u_arr.shape != w_arr.shape:
        raise ValueError("score_cube and weight_cube must be 3D arrays of identical shape")
    kappa_val = huber_kappa() if kappa is None else float(kappa)
    if not (math.isfinite(kappa_val) and kappa_val > 0.0):
        raise ValueError("kappa must be finite and positive")

    score_sum = evaluate_dyadic_track_tree(u_arr, tree)
    weight_sum = evaluate_dyadic_track_tree(w_arr, tree)
    ok = np.isfinite(score_sum) & np.isfinite(weight_sum) & (weight_sum > 0.0)
    denom = np.sqrt(kappa_val * np.where(ok, weight_sum, 1.0))
    snr = np.where(ok, score_sum / denom, np.nan)
    return snr, score_sum, weight_sum


def _merge_pattern(merged: np.ndarray, left: np.ndarray, right: np.ndarray, node: DyadicMergeLevel, p: int) -> None:
    merged[p] = _shifted_pair_sum(
        left[int(node.left_ids[p])], right[int(node.right_ids[p])], int(node.step_dx[p]), int(node.step_dy[p])
    )


def _place_track(out: np.ndarray, root: np.ndarray, tree: DyadicTrackTree, m: int) -> None:
    out[m] = _translate_frame(root[int(tree.root_pattern_ids[m])], int(tree.origin_dx[m]), int(tree.origin_dy[m]))


def segmented_partial_sum_gain(
    dx: np.ndarray,
    dy: np.ndarray,
    n_segments: int,
    *,
    neighborhood_k_star: float = 16.6,
) -> dict[str, float]:
    """Model the multi-segment partial-sum gather reduction over `n_segments` contiguous bin slices.

    The return value is a cost-formula estimate from the measured pattern multiplicities of the bank, not a timing.

    In a two-stage segmented scorer over `N_t` bins split into `S = n_segments` slices of length `L_s`:
    1. Each distinct shift-normalized slice pattern `c` of size `k` either builds a local correlation box
       (costing `neighborhood_k_star * L_s` gathers amortized across `k` members) or gathers directly,
       bounded via Jensen's inequality by `L_s * k_star / (K_{w,s} + k_star)` per member.
    2. Summing `S` precomputed slice scores per member costs `S` lookups instead of `N_t` lookups.
    """
    dx_i = np.asarray(dx, dtype=np.int32)
    dy_i = np.asarray(dy, dtype=np.int32)
    if dx_i.ndim != 2 or dx_i.shape != dy_i.shape or n_segments < 1 or n_segments > dx_i.shape[1]:
        raise ValueError("invalid track arrays or segment count")
    n_members, n_bins = dx_i.shape
    edges = np.linspace(0, n_bins, n_segments + 1, dtype=int)

    prep_gathers_per_member = 0.0
    kw_list: list[float] = []
    distinct_list: list[int] = []
    for s in range(n_segments):
        a, b = int(edges[s]), int(edges[s + 1])
        seg_len = b - a
        norm_x = dx_i[:, a:b] - dx_i[:, a : a + 1]
        norm_y = dy_i[:, a:b] - dy_i[:, a : a + 1]
        packed = np.ascontiguousarray(np.hstack((norm_x, norm_y)), dtype=np.int32)
        row_dtype = np.dtype((np.void, packed.dtype.itemsize * packed.shape[1]))
        _, counts = np.unique(packed.view(row_dtype).ravel(), return_counts=True)
        kw = float(np.sum(counts.astype(np.float64) ** 2) / float(n_members))
        kw_list.append(kw)
        distinct_list.append(int(counts.size))
        hybrid_class_cost = float(np.sum(np.minimum(counts.astype(np.float64), neighborhood_k_star)))
        prep_gathers_per_member += float(seg_len) * (hybrid_class_cost / float(n_members))

    combine_gathers = float(n_segments) if n_segments > 1 else 0.0
    total_effective_gathers = prep_gathers_per_member + combine_gathers
    return {
        "n_segments": float(n_segments),
        "mean_distinct_patterns": float(np.mean(distinct_list)),
        "mean_kw": float(np.mean(kw_list)),
        "effective_gathers_per_member": total_effective_gathers,
        "speedup_over_per_bin_gather": float(n_bins) / total_effective_gathers,
    }


def _lagrange_fg_fourth_order(
    tau: np.ndarray,
    r0_mag: float,
    r0_dot_v0_over_delta: float,
    delta_au: float,
    v0_sq_over_delta_sq: float,
) -> tuple[np.ndarray, np.ndarray]:
    """Two-body heliocentric Lagrange `f(tau)` and `g(tau)` series through `O(tau^4)`."""
    u = GM_SUN_AU3_DAY2 / (r0_mag**3)
    # p = (r0 . v0) / r0^2 and q = |v0|^2 / r0^2 - u, with v0 = Delta * (v_perp / Delta + gamma_r n0).
    p = (r0_dot_v0_over_delta * delta_au) / (r0_mag * r0_mag)
    q = v0_sq_over_delta_sq * (delta_au * delta_au) / (r0_mag * r0_mag) - u
    t2 = tau * tau
    t3 = t2 * tau
    t4 = t2 * t2
    f = 1.0 - 0.5 * u * t2 + 0.5 * u * p * t3 + (u / 24.0) * (u - 15.0 * p * p + 3.0 * q) * t4
    g = tau - (u / 6.0) * t3 + 0.25 * u * p * t4
    return f, g


def _solve_linear_4param_given_nonlinear(
    tau: np.ndarray,
    xi_obs: np.ndarray,
    eta_obs: np.ndarray,
    weights: np.ndarray,
    obs_xyz: np.ndarray,
    obs0: np.ndarray,
    n0: np.ndarray,
    east: np.ndarray,
    north: np.ndarray,
    pi_delta: float,
    gamma_r: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Solve exact 4x4 weighted GLS for `(xi0, eta0, omega_east, omega_north)` given `(pi_delta, gamma_r)`."""
    d_obs = obs_xyz - obs0[None, :]
    d_east = d_obs @ east
    d_north = d_obs @ north
    d_los = d_obs @ n0

    if pi_delta <= 1e-12:
        f = np.ones_like(tau)
        g = tau.copy()
        r0_east = 0.0
        r0_north = 0.0
        r0_los_term = np.zeros_like(tau)
    else:
        delta = 1.0 / pi_delta
        r0_vec = obs0 + delta * n0
        r0_mag = float(np.linalg.norm(r0_vec))
        # First pass with purely radial r0.v0 approximation, followed by one Picard refinement with tangential v.
        r0_los = float(r0_vec @ n0)
        f, g = _lagrange_fg_fourth_order(tau, r0_mag, r0_los * gamma_r / delta, delta, gamma_r * gamma_r)
        r0_east = float(obs0 @ east) * pi_delta
        r0_north = float(obs0 @ north) * pi_delta
        r0_los_term = (f - 1.0) * (float(obs0 @ n0) * pi_delta + 1.0)

    for _ in range(2):
        depth_scale = 1.0 + r0_los_term + g * gamma_r - pi_delta * d_los
        rhs_xi = xi_obs * depth_scale + pi_delta * d_east - (f - 1.0) * r0_east
        rhs_eta = eta_obs * depth_scale + pi_delta * d_north - (f - 1.0) * r0_north

        # Tangent-plane equation: p_east / Delta = f * xi0 + g * omega_east + (f - 1) * r0_east - pi * d_east.
        design_1d = np.column_stack((f, g))
        w_sqrt = np.sqrt(weights)
        c_xi, _, _, _ = lstsq(design_1d * w_sqrt[:, None], rhs_xi * w_sqrt, lapack_driver="gelsy")
        c_eta, _, _, _ = lstsq(design_1d * w_sqrt[:, None], rhs_eta * w_sqrt, lapack_driver="gelsy")
        xi0, om_e = float(c_xi[0]), float(c_xi[1])
        eta0, om_n = float(c_eta[0]), float(c_eta[1])

        if pi_delta <= 1e-12:
            break
        delta = 1.0 / pi_delta
        p0_unit = n0 + xi0 * east + eta0 * north
        r0_vec = obs0 + delta * p0_unit
        r0_mag = float(np.linalg.norm(r0_vec))
        v_over_delta = om_e * east + om_n * north + gamma_r * n0
        f, g = _lagrange_fg_fourth_order(
            tau, r0_mag, float(r0_vec @ v_over_delta), delta, float(v_over_delta @ v_over_delta)
        )
        r0_los_term = (f - 1.0) * (float(obs0 @ n0) * pi_delta + 1.0)

    # Evaluate the gnomonic projection of the fifth-order series from the 6 parameters.
    if pi_delta <= 1e-12:
        pred_xi = xi0 + om_e * tau
        pred_eta = eta0 + om_n * tau
    else:
        delta = 1.0 / pi_delta
        p0_vec = delta * (n0 + xi0 * east + eta0 * north)
        r0_vec = obs0 + p0_vec
        v0_vec = delta * (om_e * east + om_n * north + gamma_r * n0)
        pred_xi, pred_eta = _forward_gnomonic_kepler(tau, obs_xyz, r0_vec, v0_vec, n0, east, north)

    params4 = np.array([xi0, eta0, om_e, om_n], dtype=np.float64)
    return params4, pred_xi - xi_obs, pred_eta - eta_obs


def _lagrange_fg_fifth_order(
    tau: np.ndarray,
    r0_vec: np.ndarray,
    v0_vec: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Two-body Lagrange `f(tau)`, `g(tau)` through `O(tau^5)`, so that `r(tau) = f r0 + g v0`.

    The coefficients are the Taylor coefficients of `r'' = -mu r / |r|^3` in `u = mu / |r0|^3`,
    `p = r0 . v0 / |r0|^2` and `q = |v0|^2 / |r0|^2 - u`; the truncation error is `O(tau^6)`.
    """
    r0_mag = float(np.linalg.norm(r0_vec))
    u = GM_SUN_AU3_DAY2 / (r0_mag**3)
    p = float(r0_vec @ v0_vec) / (r0_mag * r0_mag)
    q = float(v0_vec @ v0_vec) / (r0_mag * r0_mag) - u
    t2 = tau * tau
    t3 = t2 * tau
    t4 = t2 * t2
    t5 = t4 * tau
    f = (
        1.0
        - 0.5 * u * t2
        + 0.5 * u * p * t3
        + (u / 24.0) * (u - 15.0 * p * p + 3.0 * q) * t4
        + (u * p / 8.0) * (-u + 7.0 * p * p - 3.0 * q) * t5
    )
    g = tau - (u / 6.0) * t3 + 0.25 * u * p * t4 + (u / 120.0) * (u - 45.0 * p * p + 9.0 * q) * t5
    return f, g


def _forward_gnomonic_kepler(
    tau: np.ndarray,
    obs_xyz: np.ndarray,
    r0_vec: np.ndarray,
    v0_vec: np.ndarray,
    n0: np.ndarray,
    east: np.ndarray,
    north: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Evaluate two-body gnomonic coordinates `(xi, eta)` at sorted or unsorted `tau` from the fifth-order series."""
    f, g = _lagrange_fg_fifth_order(tau, r0_vec, v0_vec)
    r_t = f[:, None] * r0_vec[None, :] + g[:, None] * v0_vec[None, :]
    rel = r_t - obs_xyz
    depth = rel @ n0
    return (rel @ east) / depth, (rel @ north) / depth


def fit_straight_track_4param(
    times: np.ndarray,
    ra_deg: np.ndarray,
    dec_deg: np.ndarray,
    obs_xyz: np.ndarray,
    *,
    t0: float | None = None,
    delta_au_fixed: float = 30.0,
    pixel_arcsec: float = 21.0,
) -> tuple[float, float]:
    """Baseline 4-parameter zero-radial-velocity zero-gravity straight-track residual `(max_px, rms_px)` (`L05`)."""
    t_arr = np.asarray(times, dtype=np.float64)
    ra_rad = np.radians(np.asarray(ra_deg, dtype=np.float64))
    dec_rad = np.radians(np.asarray(dec_deg, dtype=np.float64))
    obs = np.asarray(obs_xyz, dtype=np.float64)
    mid_idx = int(t_arr.size // 2)
    t0_val = float(t_arr[mid_idx]) if t0 is None else float(t0)
    obs0 = np.array([np.interp(t0_val, t_arr, obs[:, k]) for k in range(3)], dtype=np.float64)

    dirs = np.stack(
        (np.cos(dec_rad) * np.cos(ra_rad), np.cos(dec_rad) * np.sin(ra_rad), np.sin(dec_rad)),
        axis=-1,
    )
    n0 = dirs[mid_idx] / np.linalg.norm(dirs[mid_idx])
    east, north = tangent_basis(n0)
    depth = dirs @ n0
    xi_obs = (dirs @ east) / depth
    eta_obs = (dirs @ north) / depth

    par_dx, par_dy = rigid_parallax_and_gravity_offsets_px(
        t_arr, obs, t0_val, obs0, n0, delta_au_fixed, pixel_arcsec=pixel_arcsec, include_solar_gravity=False
    )
    scale = ARCSEC_PER_RAD / float(pixel_arcsec)
    tau = t_arr - t0_val
    design = np.column_stack((np.ones_like(tau), tau))
    x_demod = xi_obs * scale - par_dx
    y_demod = eta_obs * scale - par_dy
    rx = x_demod - design @ lstsq(design, x_demod, lapack_driver="gelsy")[0]
    ry = y_demod - design @ lstsq(design, y_demod, lapack_driver="gelsy")[0]
    rad = np.hypot(rx, ry)
    return float(np.max(rad)), float(np.sqrt(np.mean(rad * rad)))


def fit_heliocentric_linear_track(
    times: np.ndarray,
    ra_deg: np.ndarray,
    dec_deg: np.ndarray,
    obs_xyz: np.ndarray,
    *,
    t0: float | None = None,
    weights: np.ndarray | None = None,
    pixel_arcsec: float = 21.0,
) -> HeliocentricLinearFit:
    """Fit 6-parameter `(xi0, eta0, omega_east, omega_north, pi_delta, gamma_r)` with a fifth-order two-body series.

    Profiles `(pi_delta, gamma_r)` across log-spaced inverse distances `[0.002, 2.0] au^-1` with exact 4x4
    pivoted-QR GLS for the tangent-plane state, followed by bounded trust-region refinement over all 6 parameters.
    Admits both bound solar-system orbits and unbound hyperbolic interstellar trajectories (`e > 1`).
    """
    t_arr = np.asarray(times, dtype=np.float64)
    ra_rad = np.radians(np.asarray(ra_deg, dtype=np.float64))
    dec_rad = np.radians(np.asarray(dec_deg, dtype=np.float64))
    obs = np.asarray(obs_xyz, dtype=np.float64)
    if t_arr.ndim != 1 or t_arr.size < 4 or ra_rad.shape != t_arr.shape or dec_rad.shape != t_arr.shape:
        raise ValueError("require at least 4 finite astrometric epochs")
    if obs.shape != (t_arr.size, 3):
        raise ValueError("obs_xyz must have shape (n_epochs, 3)")
    w = np.ones_like(t_arr) if weights is None else np.asarray(weights, dtype=np.float64)
    if w.shape != t_arr.shape or np.any(w <= 0.0) or not np.isfinite(w).all():
        raise ValueError("weights must be finite and strictly positive")

    mid_idx = int(t_arr.size // 2)
    t0_val = float(t_arr[mid_idx]) if t0 is None else float(t0)
    obs0 = np.array([np.interp(t0_val, t_arr, obs[:, k]) for k in range(3)], dtype=np.float64)
    tau = t_arr - t0_val

    dirs = np.stack(
        (np.cos(dec_rad) * np.cos(ra_rad), np.cos(dec_rad) * np.sin(ra_rad), np.sin(dec_rad)),
        axis=-1,
    )
    n0 = dirs[mid_idx] / np.linalg.norm(dirs[mid_idx])
    east, north = tangent_basis(n0)
    depth = dirs @ n0
    xi_obs = (dirs @ east) / depth
    eta_obs = (dirs @ north) / depth

    # Coarse 2D profile over log-spaced pi_delta in [1/200, 1/0.4] au^-1 and gamma_r in [-0.015, +0.015] d^-1.
    pi_grid = np.geomspace(0.005, 2.5, 28)
    gamma_grid = np.linspace(-0.012, 0.012, 9)
    best_cost = math.inf
    best_seed = (0.0, 0.0, 0.0, 0.0, 0.025, 0.0)

    for pi_cand in pi_grid:
        for gam_cand in gamma_grid:
            p4, r_xi, r_eta = _solve_linear_4param_given_nonlinear(
                tau, xi_obs, eta_obs, w, obs, obs0, n0, east, north, float(pi_cand), float(gam_cand)
            )
            cost = float(np.sum(w * (r_xi * r_xi + r_eta * r_eta)))
            if cost < best_cost:
                best_cost = cost
                best_seed = (float(p4[0]), float(p4[1]), float(p4[2]), float(p4[3]), float(pi_cand), float(gam_cand))

    w_sqrt = np.sqrt(w)

    def residuals_6param(theta: np.ndarray) -> np.ndarray:
        xi0, eta0, om_e, om_n, pi_d, gam = (float(v) for v in theta)
        if pi_d <= 1e-12:
            pred_xi = xi0 + om_e * tau
            pred_eta = eta0 + om_n * tau
        else:
            delta = 1.0 / pi_d
            r0_vec = obs0 + delta * (n0 + xi0 * east + eta0 * north)
            v0_vec = delta * (om_e * east + om_n * north + gam * n0)
            pred_xi, pred_eta = _forward_gnomonic_kepler(tau, obs, r0_vec, v0_vec, n0, east, north)
        return np.concatenate(((pred_xi - xi_obs) * w_sqrt, (pred_eta - eta_obs) * w_sqrt))

    lower = np.array([-0.5, -0.5, -0.2, -0.2, 0.0, -0.1], dtype=np.float64)
    upper = np.array([0.5, 0.5, 0.2, 0.2, 5.0, 0.1], dtype=np.float64)
    opt = least_squares(
        residuals_6param,
        x0=np.asarray(best_seed, dtype=np.float64),
        bounds=(lower, upper),
        ftol=1e-13,
        xtol=1e-13,
        gtol=1e-13,
        max_nfev=400,
    )
    xi0, eta0, om_e, om_n, pi_d, gam = (float(v) for v in opt.x)
    raw_res = residuals_6param(opt.x)
    n_ep = t_arr.size
    d_xi = raw_res[:n_ep] / w_sqrt
    d_eta = raw_res[n_ep:] / w_sqrt
    scale_px = ARCSEC_PER_RAD / float(pixel_arcsec)
    rad_px = np.hypot(d_xi, d_eta) * scale_px

    return HeliocentricLinearFit(
        xi0_rad=xi0,
        eta0_rad=eta0,
        omega_east_rad_day=om_e,
        omega_north_rad_day=om_n,
        pi_delta_inv_au=pi_d,
        gamma_radial_per_day=gam,
        max_residual_px=float(np.max(rad_px)),
        rms_residual_px=float(np.sqrt(np.mean(rad_px * rad_px))),
        n_epochs=n_ep,
    )


def demodulated_track_bank_px(
    times: np.ndarray,
    obs_xyz: np.ndarray,
    t0: float,
    obs_xyz0: np.ndarray,
    n0: np.ndarray,
    delta_au: float,
    *,
    n_radial_sheets: int = 5,
    pixel_arcsec: float = 21.0,
    max_speed_over_escape: float = 1.0,
    include_solar_gravity: bool = True,
) -> DemodulatedTrackBank:
    """Build deduplicated integer shift bank `(dx, dy)` across tangential lattice x radial-rate sheets (R-02).

    The ball `|v| <= v_max` splits into `n_radial_sheets` line-of-sight bins of equal width. A tangential velocity takes
    every bin that meets its admissible radial range, at the bin center or at the end of that range, whichever is nearer
    to zero, so every admissible radial velocity lies within half a bin width of a track. The tangential lattice keeps
    the points inside the disk, as `velocity_grid` does. Solar gravity enters as `-0.5 * mu / r_0^3 * tau^2 * r_0`.
    `max_speed_over_escape > 1.0` admits unbound bodies.
    """
    t_arr = np.asarray(times, dtype=np.float64)
    obs = np.asarray(obs_xyz, dtype=np.float64)
    obs0 = np.asarray(obs_xyz0, dtype=np.float64)
    n_unit = np.asarray(n0, dtype=np.float64)
    norm_n = float(np.linalg.norm(n_unit))
    if type(n_radial_sheets) is not int or n_radial_sheets < 1:
        raise ValueError("n_radial_sheets must be a positive integer")
    if (
        t_arr.ndim != 1
        or t_arr.size < 2
        or obs.shape != (t_arr.size, 3)
        or obs0.shape != (3,)
        or norm_n <= 0.0
        or not (math.isfinite(delta_au) and delta_au > 0.0)
        or not (math.isfinite(pixel_arcsec) and pixel_arcsec > 0.0)
        or not (math.isfinite(max_speed_over_escape) and max_speed_over_escape > 0.0)
    ):
        raise ValueError("invalid observer geometry, distance, or speed bound")

    n_unit = n_unit / norm_n
    east, north = tangent_basis(n_unit)
    span_days = float(np.max(t_arr) - np.min(t_arr))
    if not (math.isfinite(span_days) and span_days > 0.0):
        raise ValueError("times must span a positive duration")

    r0_vec = obs0 + float(delta_au) * n_unit
    r0_mag = float(np.linalg.norm(r0_vec))
    if r0_mag <= 0.0:
        raise ValueError("heliocentric distance must be positive")
    v_max = float(max_speed_over_escape) * escape_speed_au_day(r0_mag)

    step = (float(pixel_arcsec) / ARCSEC_PER_RAD) * float(delta_au) / span_days
    # A point on the rim stays when rounding puts it one unit in the last place outside.
    slack = 1.0 + 1e-12
    reach = int(math.floor(v_max / step * slack))
    k_grid, m_grid = np.meshgrid(np.arange(-reach, reach + 1), np.arange(-reach, reach + 1), indexing="ij")
    v_tan_sq = (k_grid * k_grid + m_grid * m_grid) * (step * step)
    keep_tan = v_tan_sq <= v_max * v_max * slack
    ve_flat = (k_grid[keep_tan] * step).astype(np.float64)
    vn_flat = (m_grid[keep_tan] * step).astype(np.float64)
    v_room_flat = np.sqrt(np.maximum(0.0, v_max * v_max - v_tan_sq[keep_tan]))

    if n_radial_sheets == 1:
        vel_3d = ve_flat[:, None] * east[None, :] + vn_flat[:, None] * north[None, :]
    else:
        sheets = np.linspace(
            -v_max * (1.0 - 1.0 / float(n_radial_sheets)),
            v_max * (1.0 - 1.0 / float(n_radial_sheets)),
            n_radial_sheets,
        )
        half_width = v_max / float(n_radial_sheets)
        v_par = np.clip(sheets[None, :], -v_room_flat[:, None], v_room_flat[:, None])
        rows, cols = np.nonzero(np.abs(sheets)[None, :] - half_width <= v_room_flat[:, None] + 1e-7 * half_width)
        vel_3d = ve_flat[rows, None] * east + vn_flat[rows, None] * north + v_par[rows, cols, None] * n_unit

    tau = t_arr - float(t0)
    d_obs = obs - obs0[None, :]
    if include_solar_gravity:
        grav = -0.5 * GM_SUN_AU3_DAY2 / (r0_mag**3) * (tau[:, None] ** 2) * r0_vec[None, :]
    else:
        grav = np.zeros_like(obs)

    base_vec = float(delta_au) * n_unit[None, :] - d_obs + grav
    p_x = base_vec[None, :, 0] + np.outer(vel_3d[:, 0], tau)
    p_y = base_vec[None, :, 1] + np.outer(vel_3d[:, 1], tau)
    p_z = base_vec[None, :, 2] + np.outer(vel_3d[:, 2], tau)
    depth = p_x * n_unit[0] + p_y * n_unit[1] + p_z * n_unit[2]
    if np.any(depth <= 0.0):
        raise ValueError("candidate trajectory crosses behind the observer tangent plane")

    scale = ARCSEC_PER_RAD / float(pixel_arcsec)
    xi_px = ((p_x * east[0] + p_y * east[1] + p_z * east[2]) / depth) * scale
    eta_px = ((p_x * north[0] + p_y * north[1] + p_z * north[2]) / depth) * scale
    dx_raw = np.rint(xi_px).astype(np.int32)
    dy_raw = np.rint(eta_px).astype(np.int32)

    packed = np.ascontiguousarray(np.hstack((dx_raw, dy_raw)), dtype=np.int32)
    row_dtype = np.dtype((np.void, packed.dtype.itemsize * packed.shape[1]))
    _, first_idx = np.unique(packed.view(row_dtype).ravel(), return_index=True)
    keep = np.sort(first_idx)

    return DemodulatedTrackBank(
        dx=dx_raw[keep],
        dy=dy_raw[keep],
        velocities_au_day=vel_3d[keep],
        n_radial_sheets=n_radial_sheets,
        raw_candidates=int(vel_3d.shape[0]),
        distinct_tracks=int(keep.size),
    )


def analytic_trail_snr_fractions(trail_length_px: float, sigma_px: float) -> tuple[float, float]:
    """Closed-form `(point_filter_snr_fraction, trailed_filter_snr_fraction)` for a Gaussian PSF of width `sigma_px`.

    Relative to an untrailed point source of identical total flux under white pixel noise:
    - `point_fraction = sqrt(pi) * erf(u) / (2 * u)` with `u = L / (4 * sigma)`,
    - `trailed_fraction = sqrt(sqrt(pi) * erf(v) / v - (1 - exp(-v^2)) / v^2)` with `v = L / (2 * sigma)`.
    """
    if not (math.isfinite(trail_length_px) and trail_length_px >= 0.0):
        raise ValueError("trail_length_px must be finite and nonnegative")
    if not (math.isfinite(sigma_px) and sigma_px > 0.0):
        raise ValueError("sigma_px must be finite and positive")
    if trail_length_px == 0.0:
        return 1.0, 1.0
    u = trail_length_px / (4.0 * sigma_px)
    v = trail_length_px / (2.0 * sigma_px)
    point_frac = math.sqrt(math.pi) * math.erf(u) / (2.0 * u)
    if v < 1e-3:
        # The series of the square; the next term is below 1e-19.
        trailed_frac = math.sqrt(1.0 - v * v / 6.0 + v**4 / 30.0)
    else:
        trailed_frac = math.sqrt(max(0.0, math.sqrt(math.pi) * math.erf(v) / v + math.expm1(-v * v) / (v * v)))
    return float(point_frac), float(trailed_frac)


def trailed_psf_kernel(
    psf_or_sigma: np.ndarray | float,
    trail_dx_px: float,
    trail_dy_px: float,
    *,
    size: int = APERTURE_SIZE,
    n_substeps: int = 33,
) -> np.ndarray:
    """Construct a unit-sum line-integral trailed PSF kernel `(size, size)` for fast-moving objects (R-05).

    `psf_or_sigma` accepts either a positive Gaussian width `sigma_px` (`float`) or a 2x-oversampled `(23, 23)`
    TGLC ePSF grid (`np.ndarray`, requiring `size == 11`). Integrates `n_substeps` midpoint shifts uniformly across
    `[-0.5, +0.5] * (trail_dx_px, trail_dy_px)` and normalizes the resulting template to unit flux sum.
    """
    if type(size) is not int or size < 3 or size % 2 == 0:
        raise ValueError("size must be an odd integer >= 3")
    if type(n_substeps) is not int or n_substeps < 1:
        raise ValueError("n_substeps must be a positive integer")
    if not (math.isfinite(trail_dx_px) and math.isfinite(trail_dy_px)):
        raise ValueError("trail displacements must be finite")

    fractions = ((np.arange(n_substeps, dtype=np.float64) + 0.5) / float(n_substeps)) - 0.5
    half = size // 2

    if isinstance(psf_or_sigma, np.ndarray):
        grid = np.asarray(psf_or_sigma, dtype=np.float64)
        if grid.shape != (EPSF_GRID_SIZE, EPSF_GRID_SIZE) or not np.isfinite(grid).all():
            raise ValueError("ePSF grid must be a finite 23x23 array")
        if size != APERTURE_SIZE:
            raise ValueError("23x23 2x-oversampled ePSF grid requires size == 11")
        from scipy.ndimage import map_coordinates

        yy, xx = np.indices((APERTURE_SIZE, APERTURE_SIZE), dtype=np.float64)
        center = EPSF_GRID_SIZE // 2
        acc = np.zeros((APERTURE_SIZE, APERTURE_SIZE), dtype=np.float64)
        for s_val in fractions:
            du = float(s_val) * float(trail_dx_px)
            dv = float(s_val) * float(trail_dy_px)
            coords = [
                center + EPSF_OVERSAMPLE_FACTOR * (yy - APERTURE_HALF - dv),
                center + EPSF_OVERSAMPLE_FACTOR * (xx - APERTURE_HALF - du),
            ]
            acc += np.asarray(map_coordinates(grid, coords, order=1), dtype=np.float64)
    else:
        if isinstance(psf_or_sigma, (bool, np.bool_)):
            raise ValueError("sigma_px must be a positive float")
        sigma = float(psf_or_sigma)
        if not (math.isfinite(sigma) and sigma > 0.0):
            raise ValueError("sigma_px must be finite and positive")
        axis = np.arange(-half, half + 1, dtype=np.float64)
        yy, xx = np.meshgrid(axis, axis, indexing="ij")
        inv_two_s2 = 1.0 / (2.0 * sigma * sigma)
        acc = np.zeros((size, size), dtype=np.float64)
        for s_val in fractions:
            du = float(s_val) * float(trail_dx_px)
            dv = float(s_val) * float(trail_dy_px)
            acc += np.exp(-((xx - du) ** 2 + (yy - dv) ** 2) * inv_two_s2)

    total = float(np.sum(acc))
    if not (math.isfinite(total) and total > 0.0):
        raise ValueError("trailed kernel has nonpositive total response")
    return acc / total
