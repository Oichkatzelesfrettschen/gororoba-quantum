"""Deterministic verification record for TESS-Gaia operator-factorization roadmap items R-01, R-02, R-04, and R-05.

Pre-registered predictions: `docs/evidence/tess-tglc-star-model/PREDICTIONS-roadmap-r01-r05.md`.
Arithmetic: deterministic float64 / int32 arrays and exact Halton sequences; zero random draws enter.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from astropy.wcs import WCS

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT / "gororoba_quantum") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "gororoba_quantum"))
if str(REPO_ROOT / "docs/evidence/tess-tglc-star-model") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "docs/evidence/tess-tglc-star-model"))

import blind_s19_ccd3_cross_score as cs  # noqa: E402

from tess.blind_search import (  # noqa: E402
    ARCSEC_PER_RAD,
    OUTER_OORT_CEILING_AU,
    RIGID_LINEARITY_FLOOR_AU,
    escape_speed_au_day,
    huber_kappa,
    matched_filter,
    outer_solar_system_distance_grid,
    shift_sum,
    tangent_basis,
)
from tess.field_reader import bin_edges  # noqa: E402
from tess.operator_factorization import (  # noqa: E402
    EARTH_ORBITAL_SPEED_AU_DAY,
    GM_SUN_AU3_DAY2,
    DemodulatedTrackBank,
    analytic_trail_snr_fractions,
    build_dyadic_track_tree,
    demodulated_track_bank_px,
    dyadic_blind_search_stack,
    fit_heliocentric_linear_track,
    fit_straight_track_4param,
    rigid_parallax_and_gravity_offsets_px,
    trailed_psf_kernel,
)

RECORD = REPO_ROOT / "docs/evidence/tess-tglc-star-model/roadmap-r01-r05-verification.json"


def require(condition: bool, message: str) -> None:
    """Raise ValueError when an invariant or validation requirement fails (active under `python -O`)."""
    if not condition:
        raise ValueError(message)


def _sector_observer_geometry(
    n_bins: int = 96,
    span_days: float = 24.97,
) -> tuple[np.ndarray, np.ndarray, float, np.ndarray, np.ndarray]:
    """Deterministic 24.97-day TESS sector epochs (with 1.2-day mid-sector perigee gap) and observer trajectory."""
    half = n_bins // 2
    times = np.concatenate(
        (
            np.linspace(-span_days / 2.0, -0.6, half),
            np.linspace(0.6, span_days / 2.0, n_bins - half),
        )
    )
    w_earth = EARTH_ORBITAL_SPEED_AU_DAY * times
    w_tess = (2.0 * math.pi / 13.7) * times
    obs_xyz = np.stack(
        (
            np.cos(w_earth) + 0.0025 * np.cos(w_tess),
            np.sin(w_earth) + 0.0020 * np.sin(w_tess),
            0.0010 * np.sin(w_tess),
        ),
        axis=-1,
    )
    t0 = 0.0
    obs0 = np.array([1.0025, 0.0, 0.0], dtype=np.float64)
    n0 = np.array([0.82, 0.35, 0.45265881], dtype=np.float64)
    n0 /= np.linalg.norm(n0)
    return times, obs_xyz, t0, obs0, n0


def _rk4_two_body(times: np.ndarray, t0: float, r0_vec: np.ndarray, v0_vec: np.ndarray) -> np.ndarray:
    """Integrate exact two-body heliocentric trajectory `r(t)` from `t0` to every epoch of `times`.

    Every epoch is its own integration in steps of at most 0.05 days; all epochs step together, and one that has taken
    its steps keeps its state.
    """
    span = np.asarray(times, dtype=np.float64) - float(t0)
    n_sub = np.maximum(1, np.ceil(np.abs(span) / 0.05)).astype(np.int64)
    h = (span / n_sub)[:, None]
    x = np.tile(r0_vec, (span.size, 1))
    v = np.tile(v0_vec, (span.size, 1))

    def accel(pos: np.ndarray) -> np.ndarray:
        return -GM_SUN_AU3_DAY2 * pos / (np.sqrt((pos * pos).sum(axis=1, keepdims=True)) ** 3)

    for step in range(int(n_sub.max())):
        k1x, k1v = v, accel(x)
        k2x, k2v = v + 0.5 * h * k1v, accel(x + 0.5 * h * k1x)
        k3x, k3v = v + 0.5 * h * k2v, accel(x + 0.5 * h * k2x)
        k4x, k4v = v + h * k3v, accel(x + h * k3x)
        active = (step < n_sub)[:, None]
        x = np.where(active, x + (h / 6.0) * (k1x + 2.0 * k2x + 2.0 * k3x + k4x), x)
        v = np.where(active, v + (h / 6.0) * (k1v + 2.0 * k2v + 2.0 * k3v + k4v), v)
    return x


def verify_r01_outer_dyadic_stack() -> dict[str, Any]:
    """Verify R-01: [26, 1000] au distance grid, 1000 au reflex parallax, and 2-channel `(u, w)` DyadicTrackTree."""
    grid = outer_solar_system_distance_grid()
    require(
        math.isclose(float(grid[0]), RIGID_LINEARITY_FLOOR_AU, rel_tol=0.0, abs_tol=1e-12)
        and float(grid[-1]) >= OUTER_OORT_CEILING_AU,
        "outer_solar_system_distance_grid failed to cover [26, 1000] au",
    )

    times190, obs190, t0, obs0, n0 = _sector_observer_geometry(n_bins=190, span_days=24.97)
    # Stationary inner-Oort object at 1000 au along opposition line of sight (1, 0, 0).
    n_opp = np.array([1.0, 0.0, 0.0], dtype=np.float64)
    dx_1000, dy_1000 = rigid_parallax_and_gravity_offsets_px(
        times190, obs190, t0, obs0, n_opp, 1000.0, pixel_arcsec=21.0, include_solar_gravity=True
    )
    excursion_1000_px = float(np.max(np.hypot(dx_1000 - dx_1000[0], dy_1000 - dy_1000[0])))
    # Non-linear chord sagitta at 1000 au opposition (curvature separate from uniform proper motion).
    tau = times190 - t0
    design = np.column_stack((np.ones_like(tau), tau))
    rx = dx_1000 - design @ np.linalg.lstsq(design, dx_1000, rcond=None)[0]
    ry = dy_1000 - design @ np.linalg.lstsq(design, dy_1000, rcond=None)[0]
    nonlinear_sagitta_1000_px = float(np.max(np.hypot(rx, ry)))

    # 2-channel `(u, w)` DyadicTrackTree stack at the new 26.0 au floor across all 190 sector bins.
    bank26 = demodulated_track_bank_px(
        times190, obs190, t0, obs0, n0, 26.0, n_radial_sheets=1, include_solar_gravity=True
    )
    tree26 = build_dyadic_track_tree(bank26.dx, bank26.dy)

    mx, my = tree26.max_abs_dx, tree26.max_abs_dy
    ny, nx = 8 + 2 * my, 8 + 2 * mx
    t_idx = np.arange(tree26.n_bins, dtype=np.float64)[:, None, None]
    y_idx = np.arange(ny, dtype=np.float64)[None, :, None]
    x_idx = np.arange(nx, dtype=np.float64)[None, None, :]
    u_cube = np.sin(0.13 * t_idx + 0.29 * y_idx - 0.19 * x_idx)
    w_cube = 1.2 + 0.4 * np.cos(0.07 * t_idx - 0.17 * y_idx + 0.23 * x_idx)

    snr_dag, su_dag, sw_dag = dyadic_blind_search_stack(u_cube, w_cube, tree26)
    kappa = huber_kappa()
    cy, cx = slice(my, ny - my), slice(mx, nx - mx)
    max_snr_diff = 0.0
    for m in range(tree26.n_tracks):
        su_ref = shift_sum(u_cube, bank26.dx[m], bank26.dy[m])
        sw_ref = shift_sum(w_cube, bank26.dx[m], bank26.dy[m])
        snr_ref_core = su_ref[cy, cx] / np.sqrt(kappa * sw_ref[cy, cx])
        max_snr_diff = max(max_snr_diff, float(np.max(np.abs(snr_dag[m, cy, cx] - snr_ref_core))))
        max_snr_diff = max(max_snr_diff, float(np.max(np.abs(su_dag[m, cy, cx] - su_ref[cy, cx]))))
        max_snr_diff = max(max_snr_diff, float(np.max(np.abs(sw_dag[m, cy, cx] - sw_ref[cy, cx]))))

    return {
        "distance_grid_low_au": float(grid[0]),
        "distance_grid_high_au": float(grid[-1]),
        "distance_grid_shells": int(grid.size),
        "oort_1000au_reflex_excursion_px": excursion_1000_px,
        "oort_1000au_nonlinear_sagitta_px": nonlinear_sagitta_1000_px,
        "floor_26au_distinct_tracks": tree26.n_tracks,
        "floor_26au_tree_additions_per_channel": tree26.tree_additions,
        "floor_26au_brute_additions_per_channel": tree26.brute_additions,
        "floor_26au_compression_ratio": tree26.compression_ratio,
        "max_core_snr_float64_abs_diff": max_snr_diff,
    }


def _core_peak_snr(f_cube: np.ndarray, w_cube: np.ndarray, bank: DemodulatedTrackBank, y0: int, x0: int) -> float:
    """Peak S/N of every track of `bank` over the 7 x 7 pixels about `(y0, x0)`.

    The sums are those of `shift_sum` read at 49 pixels; the full stacks of a 9 au bank would hold 1 TB. Every shifted
    pixel must stay inside the cube, so no zero padding enters.
    """
    half = 3
    n_t, ny, nx = f_cube.shape
    dx, dy = bank.dx.astype(np.int64), bank.dy.astype(np.int64)
    require(
        int(dy.min()) + y0 - half >= 0
        and int(dy.max()) + y0 + half < ny
        and int(dx.min()) + x0 - half >= 0
        and int(dx.max()) + x0 + half < nx,
        "a shifted core pixel leaves the cube",
    )
    base = (np.arange(n_t, dtype=np.int64)[None, :] * ny + y0 + dy) * nx + x0 + dx
    f_flat, w_flat = f_cube.ravel(), w_cube.ravel()
    require(bool(np.isfinite(f_flat).all() and np.isfinite(w_flat).all()), "the cubes must be finite")
    peak = -math.inf
    for oy in range(-half, half + 1):
        for ox in range(-half, half + 1):
            for start in range(0, base.shape[0], 16_384):
                at = base[start : start + 16_384] + oy * nx + ox
                weight = w_flat[at].sum(axis=1)
                require(bool((weight > 0.0).all()), "a core pixel has no weight")
                peak = max(peak, float((f_flat[at].sum(axis=1) / np.sqrt(weight)).max()))
    return peak


def _centaur_blind_recovery_case(r_au: float, radial_frac: float = 0.75, tan_frac: float = 0.50) -> dict[str, Any]:
    """Compare 5-sheet radial+gravity bank vs 1-sheet zero-radial bank on an injected RK4 Centaur cube."""
    times, obs_xyz, t0, obs0, _ = _sector_observer_geometry(n_bins=190, span_days=24.97)
    # Opposition geometry maximizes radial-velocity modulation of Earth's transverse reflex parallax.
    n_opp = np.array([1.0, 0.0, 0.0], dtype=np.float64)
    delta_au = float(r_au) - float(obs0[0])
    r0_vec = obs0 + delta_au * n_opp
    r0_mag = float(np.linalg.norm(r0_vec))
    v_esc = escape_speed_au_day(r0_mag)
    east, north = tangent_basis(n_opp)
    v0_vec = v_esc * (radial_frac * n_opp + tan_frac * (0.8 * east + 0.6 * north))

    pos_t = _rk4_two_body(times, t0, r0_vec, v0_vec)
    rel = pos_t - obs_xyz
    depth = rel @ n_opp
    scale = ARCSEC_PER_RAD / 21.0
    xi_true = (rel @ east) / depth * scale
    eta_true = (rel @ north) / depth * scale

    bank5 = demodulated_track_bank_px(
        times, obs_xyz, t0, obs0, n_opp, delta_au, n_radial_sheets=5, include_solar_gravity=True
    )
    bank1 = demodulated_track_bank_px(
        times, obs_xyz, t0, obs0, n_opp, delta_au, n_radial_sheets=1, include_solar_gravity=False
    )
    mx = max(int(np.abs(bank5.dx).max()), int(np.abs(bank1.dx).max()), int(np.max(np.abs(np.rint(xi_true)))) + 4)
    my = max(int(np.abs(bank5.dy).max()), int(np.abs(bank1.dy).max()), int(np.max(np.abs(np.rint(eta_true)))) + 4)
    ny, nx = 11 + 2 * my, 11 + 2 * mx
    cx0, cy0 = nx // 2, ny // 2

    # Inject noiseless unit-flux Gaussian PSF (sigma = 0.8 px) along exact continuous RK4 coordinates.
    sigma_px = 0.8
    yy, xx = np.indices((ny, nx), dtype=np.float64)
    flux_Per_bin = 10.0
    cube = np.zeros((times.size, ny, nx), dtype=np.float64)
    for idx in range(times.size):
        ux = float(cx0) + float(xi_true[idx])
        uy = float(cy0) + float(eta_true[idx])
        psf = np.exp(-((xx - ux) ** 2 + (yy - uy) ** 2) / (2.0 * sigma_px * sigma_px))
        cube[idx] = flux_Per_bin * (psf / float(np.sum(psf)))

    variance = np.ones_like(cube)
    kernel = trailed_psf_kernel(sigma_px, 0.0, 0.0, size=11, n_substeps=1)
    f_cube, w_cube = matched_filter(cube, variance, kernel)

    # Co-moving integer-rounded oracle S/N at (cy0, cx0).
    dx_oracle = np.rint(xi_true).astype(np.int32)
    dy_oracle = np.rint(eta_true).astype(np.int32)
    f_oracle = shift_sum(f_cube, dx_oracle, dy_oracle)[cy0, cx0]
    w_oracle = shift_sum(w_cube, dx_oracle, dy_oracle)[cy0, cx0]
    snr_oracle = float(f_oracle / math.sqrt(float(w_oracle)))

    peak_snr5 = _core_peak_snr(f_cube, w_cube, bank5, cy0, cx0)
    peak_snr1 = _core_peak_snr(f_cube, w_cube, bank1, cy0, cx0)

    return {
        "r_au": float(r_au),
        "delta_au": delta_au,
        "radial_speed_over_escape": radial_frac,
        "bank1_distinct_tracks": bank1.distinct_tracks,
        "bank5_distinct_tracks": bank5.distinct_tracks,
        "oracle_rounded_snr": snr_oracle,
        "bank1_zero_radial_peak_snr": peak_snr1,
        "bank5_radial_sheets_peak_snr": peak_snr5,
        "bank5_fraction_of_oracle": peak_snr5 / snr_oracle,
        "bank5_gain_over_bank1": (peak_snr5 / peak_snr1) - 1.0,
    }


def verify_r02_centaur_radial_sheets() -> dict[str, Any]:
    """Verify R-02 on Centaur injections at the registered 12 and 15 au, and at 9 au, which carries no prediction."""
    return {
        "centaur_15au": _centaur_blind_recovery_case(15.0),
        "centaur_12au": _centaur_blind_recovery_case(12.0),
        "centaur_9au": _centaur_blind_recovery_case(9.0),
    }


def _build_synthetic_sector19_frame_and_sky() -> tuple[cs.Frame, cs.Sky, np.ndarray]:
    """Construct a deterministic Sector 19 `Frame` and `Sky` for wide cross-sector slab-6 prefilter testing."""
    times19 = np.linspace(1816.0, 1841.0, 190, dtype=np.float64)
    jd_table = np.linspace(1810.0, 1850.0, 401, dtype=np.float64)
    tau_table = jd_table - 0.5 * (times19[0] + times19[-1])
    w_e = EARTH_ORBITAL_SPEED_AU_DAY * tau_table
    # Opposition-like TESS Sector 19 observer velocity (~Earth orbital speed transverse to candidate pixel).
    vec_table = np.stack((np.cos(w_e), np.sin(w_e), np.zeros_like(w_e)), axis=-1)
    table19 = (jd_table, vec_table)

    wcs19 = WCS(naxis=2)
    wcs19.wcs.ctype = ["RA---TAN", "DEC--TAN"]
    wcs19.wcs.crpix = [float(cs.CANDIDATE_PIXEL[0]), float(cs.CANDIDATE_PIXEL[1])]
    wcs19.wcs.crval = [0.0, 0.0]
    deg_per_px = 21.0 / 3600.0
    wcs19.wcs.cd = [[-deg_per_px, 0.0], [0.0, deg_per_px]]

    frame = cs.Frame(cs.SPACES["wide"], times19, wcs19, table19)
    sky19 = cs.Sky("19", 19, times19, wcs19, (2048, 2048), table19)
    ref = sky19.track(frame, cs.reference_params(frame), None)[0]
    return frame, sky19, ref


def verify_r04_wide_slab6_prefilter() -> dict[str, Any]:
    """Verify R-04: bit-identical prefilter on wide slabs 1..5 and finite zero-miss prefilter on slab 6 (55-80 au)."""
    frame, sky19, ref = _build_synthetic_sector19_frame_and_sky()
    dims = frame.space.dims
    h = 0.01
    bins_expected = np.unique(np.linspace(0, len(sky19.times) - 1, cs.PREFILTER_BINS).round().astype(int))
    probes_zero = np.vstack([np.zeros((1, dims)), np.concatenate([h * np.eye(dims), -h * np.eye(dims)])])

    slabs_1_to_5_bit_identical = True
    for slab in range(1, 6):
        p_zero = frame.params_from_unit(slab, probes_zero)
        require(bool(np.isfinite(p_zero).all()), f"expected slab {slab} origin stencil to be finite")
        t_zero = sky19.track(frame, p_zero, None)[:, bins_expected, :]
        resp_zero = ((t_zero[1 : 1 + dims] - t_zero[1 + dims :]) / (2.0 * h)).reshape(dims, -1)
        off_zero = (t_zero[0] - ref[bins_expected]).reshape(-1)

        bins_new, off_new, resp_new = cs.prefilter_model(frame, slab, sky19, ref, None, h=h)
        if not (
            np.array_equal(bins_new, bins_expected)
            and np.array_equal(off_new, off_zero)
            and np.array_equal(resp_new, resp_zero)
        ):
            slabs_1_to_5_bit_identical = False

    # Slab 6 (55-80 au): verify u=0 origin is infeasible (NaN) while repaired prefilter_model is finite and sound.
    p_slab6_zero = frame.params_from_unit(6, np.zeros((1, dims)))
    origin_is_infeasible_nan = not bool(np.isfinite(p_slab6_zero).all())

    bins6, off6, resp6 = cs.prefilter_model(frame, 6, sky19, ref, None, h=h)
    model_finite = bool(np.isfinite(off6).all() and np.isfinite(resp6).all())

    u_draw = cs.halton(100_000, dims)
    p_draw = frame.params_from_unit(6, u_draw)
    feasible_count = int(np.isfinite(p_draw).all(axis=1).sum())
    ok = cs.admit(frame, sky19, ref, p_draw, None)
    admitted_count = int(ok.sum())
    if admitted_count > 0:
        pre = np.linalg.norm((u_draw[ok] @ resp6 + off6[None, :]).reshape(-1, len(bins6), 2), axis=2).max(axis=1)
        misses = int((pre > cs.ADMIT_PX + cs.PREFILTER_SLACK_PX).sum())
        max_prefilter_px = float(np.max(pre))
    else:
        misses = -1
        max_prefilter_px = math.nan

    return {
        "slabs_1_to_5_bit_identical": slabs_1_to_5_bit_identical,
        "slab6_distance_au": list(cs.SPACES["wide"].slabs[6]),
        "slab6_origin_u0_infeasible_nan": origin_is_infeasible_nan,
        "slab6_repaired_model_finite": model_finite,
        "slab6_halton_draws": 100_000,
        "slab6_halton_feasible": feasible_count,
        "slab6_halton_admitted": admitted_count,
        "slab6_prefilter_misses": misses,
        "slab6_max_admitted_prefilter_px": max_prefilter_px,
    }


def _recover_30min_trailed_orbit(
    r0_vec: np.ndarray,
    v_tan_frac: tuple[float, float],
    v_rad_frac: float,
) -> dict[str, Any]:
    """Simulate 48 sub-hour 30-minute trailed FFI exposures, extract trailed matched-filter centroids, and fit orbit."""
    times, obs_xyz, t0, obs0, _ = _sector_observer_geometry(n_bins=48, span_days=24.97)
    r0_mag = float(np.linalg.norm(r0_vec))
    v_esc = escape_speed_au_day(r0_mag)
    p0 = r0_vec - obs0
    true_delta = float(np.linalg.norm(p0))
    n0 = p0 / true_delta
    east, north = tangent_basis(n0)
    v0_vec = v_esc * (v_tan_frac[0] * east + v_tan_frac[1] * north + v_rad_frac * n0)

    # Integrate mid-exposure and +-15 minute exposure endpoints to simulate actual intra-cadence trailing.
    dt_half = 15.0 / 1440.0
    pos_mid = _rk4_two_body(times, t0, r0_vec, v0_vec)
    pos_lo = _rk4_two_body(times - dt_half, t0, r0_vec, v0_vec)
    pos_hi = _rk4_two_body(times + dt_half, t0, r0_vec, v0_vec)

    # Approximate observer linear motion over +-15 min from velocity finite difference.
    v_obs = np.gradient(obs_xyz, times, axis=0)
    obs_lo = obs_xyz - dt_half * v_obs
    obs_hi = obs_xyz + dt_half * v_obs

    scale = ARCSEC_PER_RAD / 21.0

    def to_gnomonic_px(pos_arr: np.ndarray, obs_arr: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        rel = pos_arr - obs_arr
        dep = rel @ n0
        return (rel @ east) / dep * scale, (rel @ north) / dep * scale

    xi_mid, eta_mid = to_gnomonic_px(pos_mid, obs_xyz)
    xi_lo, eta_lo = to_gnomonic_px(pos_lo, obs_lo)
    xi_hi, eta_hi = to_gnomonic_px(pos_hi, obs_hi)
    trail_dx = xi_hi - xi_lo
    trail_dy = eta_hi - eta_lo

    # Synthesize 31x31 local trailed stamps per epoch, correlate with trailed_psf_kernel, and extract quadratic peak.
    sigma_px = 0.8
    stamp_size = 31
    c_mid = stamp_size // 2
    yy, xx = np.indices((stamp_size, stamp_size), dtype=np.float64)
    n_sub = 25
    fracs = ((np.arange(n_sub, dtype=np.float64) + 0.5) / float(n_sub)) - 0.5

    meas_xi_rad = np.empty(times.size, dtype=np.float64)
    meas_eta_rad = np.empty(times.size, dtype=np.float64)
    for idx in range(times.size):
        # The shift stays subpixel, so the centroid fit sees a nonzero fractional phase.
        base_ix = int(np.rint(xi_mid[idx]))
        base_iy = int(np.rint(eta_mid[idx]))
        sub_x = float(xi_mid[idx]) - float(base_ix)
        sub_y = float(eta_mid[idx]) - float(base_iy)

        stamp = np.zeros((stamp_size, stamp_size), dtype=np.float64)
        for s_val in fracs:
            ux = float(c_mid) + sub_x + float(s_val) * float(trail_dx[idx])
            uy = float(c_mid) + sub_y + float(s_val) * float(trail_dy[idx])
            stamp += np.exp(-((xx - ux) ** 2 + (yy - uy) ** 2) / (2.0 * sigma_px * sigma_px))
        stamp /= float(np.sum(stamp))

        kern = trailed_psf_kernel(sigma_px, float(trail_dx[idx]), float(trail_dy[idx]), size=15, n_substeps=25)
        f_img, _ = matched_filter(stamp[None, :, :], np.ones((1, stamp_size, stamp_size)), kern)
        corr = f_img[0]
        py, px = np.unravel_index(int(np.argmax(corr)), corr.shape)
        # 1D parabolic peak interpolation along x and y around (py, px).
        denom_x = corr[py, px - 1] - 2.0 * corr[py, px] + corr[py, px + 1]
        dx_hat = 0.0 if abs(denom_x) < 1e-15 else 0.5 * (corr[py, px - 1] - corr[py, px + 1]) / denom_x
        denom_y = corr[py - 1, px] - 2.0 * corr[py, px] + corr[py + 1, px]
        dy_hat = 0.0 if abs(denom_y) < 1e-15 else 0.5 * (corr[py - 1, px] - corr[py + 1, px]) / denom_y

        xi_px_hat = float(base_ix) + (float(px) + float(dx_hat) - float(c_mid))
        eta_px_hat = float(base_iy) + (float(py) + float(dy_hat) - float(c_mid))
        meas_xi_rad[idx] = xi_px_hat / scale
        meas_eta_rad[idx] = eta_px_hat / scale

    # Convert tangent-plane gnomonic coordinates back to ICRF (ra_deg, dec_deg).
    dirs = n0[None, :] + meas_xi_rad[:, None] * east[None, :] + meas_eta_rad[:, None] * north[None, :]
    dirs /= np.linalg.norm(dirs, axis=-1, keepdims=True)
    ra_deg = np.degrees(np.arctan2(dirs[:, 1], dirs[:, 0])) % 360.0
    dec_deg = np.degrees(np.arcsin(dirs[:, 2]))

    fit6 = fit_heliocentric_linear_track(times, ra_deg, dec_deg, obs_xyz, t0=t0)
    straight_max, straight_rms = fit_straight_track_4param(times, ra_deg, dec_deg, obs_xyz, t0=t0, delta_au_fixed=30.0)
    true_pi = 1.0 / true_delta
    return {
        "heliocentric_r_au": r0_mag,
        "true_delta_au": true_delta,
        "fitted_delta_au": fit6.delta_au,
        "pi_delta_rel_error": abs(fit6.pi_delta_inv_au - true_pi) / true_pi,
        "max_trail_length_30min_px": float(np.max(np.hypot(trail_dx, trail_dy))),
        "fit6_rms_residual_px": fit6.rms_residual_px,
        "fit6_max_residual_px": fit6.max_residual_px,
        "straight4_30au_max_residual_px": straight_max,
        "straight4_30au_rms_residual_px": straight_rms,
    }


def verify_r05_fast_movers() -> dict[str, Any]:
    """Verify R-05: configurable sub-hour bin_edges, trailed PSF matched-filter S/N, and 30-min trailed recovery."""
    # 1. Configurable FFI cadence bin_edges across 10, 30, and 180 minutes on a 200-second raw cadence stream.
    raw_t = np.arange(0.0, 3.0, 200.0 / 86_400.0, dtype=np.float64)
    ok = np.ones(raw_t.size, dtype=bool)
    e180 = bin_edges(raw_t, ok, bin_minutes=180.0)
    e180_legacy = np.floor((raw_t - raw_t[ok][0]) * 8.0)
    e30 = bin_edges(raw_t, ok, bin_minutes=30.0)
    e10 = bin_edges(raw_t, ok, bin_minutes=10.0)
    bin_180_bit_identical = bool(np.array_equal(e180, e180_legacy))
    n_bins_180 = int(np.unique(e180).size)
    n_bins_30 = int(np.unique(e30).size)
    n_bins_10 = int(np.unique(e10).size)

    # 2. Numerical vs closed-form trailed matched-filter S/N fractions at L = 4.0 px and fresh L = 7.0 px (sigma = 0.8).
    sigma_px = 0.8
    angle = math.radians(25.0)
    k_point = trailed_psf_kernel(sigma_px, 0.0, 0.0, size=25, n_substeps=1)
    snr_untrailed = math.sqrt(float(np.sum(k_point * k_point)))

    trail_metrics: dict[str, Any] = {}
    for length_px in (4.0, 7.0):
        k_trail = trailed_psf_kernel(
            sigma_px,
            length_px * math.cos(angle),
            length_px * math.sin(angle),
            size=25,
            n_substeps=129,
        )
        # Under unit white noise and unit total source flux, true trailed image equals k_trail.
        snr_point_on_trail = float(np.sum(k_point * k_trail)) / snr_untrailed
        snr_trail_on_trail = math.sqrt(float(np.sum(k_trail * k_trail)))
        num_point_frac = snr_point_on_trail / snr_untrailed
        num_trail_frac = snr_trail_on_trail / snr_untrailed
        ana_point_frac, ana_trail_frac = analytic_trail_snr_fractions(length_px, sigma_px)
        trail_metrics[f"L_{int(length_px)}px"] = {
            "length_px": length_px,
            "analytic_point_fraction": ana_point_frac,
            "analytic_trailed_fraction": ana_trail_frac,
            "numeric_point_fraction": num_point_frac,
            "numeric_trailed_fraction": num_trail_frac,
            "max_analytic_numeric_diff": max(
                abs(num_point_frac - ana_point_frac), abs(num_trail_frac - ana_trail_frac)
            ),
            "amplitude_snr_gain": (num_trail_frac / num_point_frac) - 1.0,
            "fisher_variance_gain": ((num_trail_frac / num_point_frac) ** 2) - 1.0,
        }

    # 3. End-to-end 30-minute trailed-stamp centroid extraction -> fit_heliocentric_linear_track.
    mba = _recover_30min_trailed_orbit(np.array([2.25, 0.95, 0.35], dtype=np.float64), (0.62, 0.21), 0.28)
    hyperbolic = _recover_30min_trailed_orbit(np.array([20.0, 12.0, 9.0], dtype=np.float64), (1.35, -0.60), -1.15)

    return {
        "cadence_binning": {
            "bin_180_matches_legacy_bit_for_bit": bin_180_bit_identical,
            "bins_in_3days_at_180min": n_bins_180,
            "bins_in_3days_at_30min": n_bins_30,
            "bins_in_3days_at_10min": n_bins_10,
        },
        "trail_matched_filter": trail_metrics,
        "mba_2p5au_30min_recovery": mba,
        "hyperbolic_25au_30min_recovery": hyperbolic,
    }


def build_result() -> dict[str, Any]:
    """Build the complete R-01, R-02, R-04, and R-05 verification record."""
    r01 = verify_r01_outer_dyadic_stack()
    r02 = verify_r02_centaur_radial_sheets()
    r04 = verify_r04_wide_slab6_prefilter()
    r05 = verify_r05_fast_movers()

    result = {
        "schema": "tess-roadmap-r01-r05-v1",
        "deterministic": True,
        "random_draws": 0,
        "r01_outer_dyadic_stack": r01,
        "r02_centaur_radial_sheets": r02,
        "r04_wide_slab6_prefilter": r04,
        "r05_fast_movers": r05,
    }
    result["criteria"] = criteria(result)
    return result


def criteria(result: dict[str, Any]) -> dict[str, dict[str, bool]]:
    """Each registered criterion against the measured numbers; a prediction holds when all of its criteria hold."""
    r01, r04 = result["r01_outer_dyadic_stack"], result["r04_wide_slab6_prefilter"]
    c12 = result["r02_centaur_radial_sheets"]["centaur_12au"]
    r05 = result["r05_fast_movers"]
    t4 = r05["trail_matched_filter"]["L_4px"]
    orbits = (r05["mba_2p5au_30min_recovery"], r05["hyperbolic_25au_30min_recovery"])
    return {
        "P-R01": {
            "core_difference_at_most_1e-12": r01["max_core_snr_float64_abs_diff"] <= 1.0e-12,
            "addition_reduction_at_least_8.5": r01["floor_26au_compression_ratio"] >= 8.5,
            "excursion_at_1000au_above_0.15_px": r01["oort_1000au_reflex_excursion_px"] > 0.15,
        },
        "P-R02": {
            "retention_at_least_0.92": c12["bank5_fraction_of_oracle"] >= 0.92,
            "gain_at_least_0.08": c12["bank5_gain_over_bank1"] >= 0.08,
        },
        "P-R04": {
            "slabs_1_to_5_bit_identical": r04["slabs_1_to_5_bit_identical"],
            "slab6_model_finite": r04["slab6_repaired_model_finite"],
            "slab6_admitted_at_least_500": r04["slab6_halton_admitted"] >= 500,
            "slab6_misses_zero": r04["slab6_prefilter_misses"] == 0,
        },
        "P-R05": {
            "trail_agreement_within_2e-3": t4["max_analytic_numeric_diff"] <= 2.0e-3,
            "trail_gain_at_least_0.25": t4["amplitude_snr_gain"] >= 0.25,
            "fit_rms_below_0.05_px": all(o["fit6_rms_residual_px"] < 0.05 for o in orbits),
            "parallax_error_below_0.01": all(o["pi_delta_rel_error"] < 0.01 for o in orbits),
        },
    }


def validate(result: dict[str, Any]) -> None:
    """Check the invariants and that every stored criterion follows from the stored numbers."""
    require(result.get("schema") == "tess-roadmap-r01-r05-v1", "unexpected schema")
    require(result.get("deterministic") is True and result.get("random_draws") == 0, "must be deterministic")
    require(result["criteria"] == criteria(result), "the criteria differ from the measured numbers")
    binning = result["r05_fast_movers"]["cadence_binning"]
    require(binning["bin_180_matches_legacy_bit_for_bit"] is True, "the 180 minute bins changed")
    require(binning["bins_in_3days_at_30min"] == 144, "3 days hold 144 bins of 30 minutes")


def serialize_result(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=1, sort_keys=True, allow_nan=False) + "\n"


def run_self_test() -> None:
    """Execute the mutant controls of the prefilter, the binning, the trailed filter and the validator."""
    # Mutant 1: Unrepaired u0 = 0 origin expansion on wide slab 6 produces NaN and fails finiteness.
    frame, _, _ = _build_synthetic_sector19_frame_and_sky()
    p_zero6 = frame.params_from_unit(6, np.zeros((1, frame.space.dims)))
    require(not bool(np.isfinite(p_zero6).all()), "mutant 1 failed: slab 6 origin unexpectedly became feasible")

    # Mutant 2: A slab 6 offset moved by 10 px misses admitted orbits.
    _, sky19, ref = _build_synthetic_sector19_frame_and_sky()
    bins6, off6, resp6 = cs.prefilter_model(frame, 6, sky19, ref, None, h=0.01)
    u_draw = cs.halton(10_000, frame.space.dims)
    p_draw = frame.params_from_unit(6, u_draw)
    ok = cs.admit(frame, sky19, ref, p_draw, None)
    bad_off = off6 + 10.0
    bad_pre = np.linalg.norm((u_draw[ok] @ resp6 + bad_off[None, :]).reshape(-1, len(bins6), 2), axis=2).max(axis=1)
    require(
        int((bad_pre > cs.ADMIT_PX + cs.PREFILTER_SLACK_PX).sum()) > 0,
        "mutant 2 failed: shifted prefilter offset rejected zero admitted orbits",
    )

    # Mutant 3: Invalid `bin_minutes` (zero or bool) raises ValueError in `field_reader.bin_edges`.
    for bad_bin in (0.0, -30.0, 2000.0, True):
        rejected = False
        try:
            bin_edges(np.array([0.0, 0.1]), np.array([True, True]), bin_minutes=bad_bin)
        except ValueError:
            rejected = True
        require(rejected, f"mutant 3 failed: bin_edges accepted {bad_bin!r}")

    # Mutant 4: Untrailed point filter loses > 30% S/N on L = 4.0 px trail relative to untrailed source.
    p_frac, t_frac = analytic_trail_snr_fractions(4.0, 0.8)
    require(p_frac < 0.70 and t_frac > p_frac, "mutant 4 failed: point filter showed no trailing loss at L=4 px")

    # Mutant 5: A stored criterion that its number does not support is refused.
    record = json.loads(RECORD.read_text(encoding="utf-8"))
    validate(record)
    record["criteria"]["P-R02"]["gain_at_least_0.08"] = not record["criteria"]["P-R02"]["gain_at_least_0.08"]
    refused = False
    try:
        validate(record)
    except ValueError:
        refused = True
    require(refused, "mutant 5 failed: the validator accepted a flipped criterion")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path, help="Compute, validate, and write canonical JSON record")
    mode.add_argument("--check", type=Path, help="Recompute and verify byte-for-byte equality with PATH")
    mode.add_argument("--self-test", action="store_true", help="Run the mutant controls")
    args = parser.parse_args(argv)

    if args.self_test:
        run_self_test()
        return 0

    result = build_result()
    validate(result)
    rendered = serialize_result(result)

    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered, encoding="utf-8")
        return 0

    existing = args.check.read_text(encoding="utf-8")
    require(existing == rendered, f"record bytes at {args.check} differ from recomputed bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
