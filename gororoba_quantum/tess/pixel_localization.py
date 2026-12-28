"""Validate localization on disjoint Sector 19 cutouts after a fixed robust detection.

The discrete peaks use binned measurements. The joint fit returns to every
individual exposure in a scored bin and profiles background levels on a
fixed detector rectangle. All methods receive the same robust decision.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import sys
from itertools import product
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares
from scipy.stats import chi2, norm

import parallel

from . import blind_search as blind
from . import moving_plants as mp
from .field_reader import require

PROTOCOL = mp.PROTOCOL.with_name("pixel_localization_protocol.json")
SITES = tuple(product((340, 530, 995, 1210, 1770), range(110, 1911, 200)))
HELD = tuple(i for i, (x, y) in enumerate(SITES) if x in (340, 995, 1770) and y in (510, 1510))
BANK = tuple(product((35, 58), (-0.30, 0.30), (-0.30, 0.30)))
INJECTIONS = tuple(product((35, 58), (-0.22, 0.22), (-0.39, 0.39)))
PHASES = ((0.23, -0.36), (-0.41, 0.17))
FLUXES = (3.64, 29.12)
METHODS = ("huber", "remove_clip", "raw", "joint")
PARAMETERS = ("dx_px", "dy_px", "dvx_px_day", "dvy_px_day", "flux_e_s", "sigma_px")
LOWER = np.array([-2.5, -2.5, -1.5, -1.5, 0.0, 0.45])
UPPER = np.array([2.5, 2.5, 1.5, 1.5, np.inf, 1.35])
RADIUS2_95 = chi2.ppf(0.95, 2)
NORMAL_95 = norm.ppf(0.975)


def project(center, wcs, times, xyz, motions):
    """Use the last epoch as reference for all distances and both sky components."""
    ra, dec = np.radians(wcs.all_pix2world([center], 1)[0])
    n = np.array([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])
    east, north = blind.tangent_basis(n)
    tracks = []
    for distance, a, b in motions:
        velocity = blind.escape_speed_au_day(distance + 1) * (a * east + b * north)
        angles = blind.apparent_radec(times, xyz, times[-1], xyz[-1], n, distance, velocity)
        tracks.append(wcs.all_world2pix(angles, 1) - center + mp.HALF)
    require(np.isfinite(tracks).all(), "nonfinite detector track")
    return np.array(tracks)


def profile(matrix):
    """Project exposure by pixel data off arbitrary static pixels and frame levels."""
    residual = matrix - matrix.mean(axis=0, keepdims=True)
    residual -= residual.mean(axis=1, keepdims=True)
    return residual


def kernel_axis(delta, sigma):
    weights = np.exp(-0.5 * (delta / sigma) ** 2)
    weights /= weights.sum(axis=1, keepdims=True)
    return weights


def source_model(theta, x, y, dt, *, derivative=False):
    """Evaluate a unit-integral sampled PSF and the exact normalized derivatives."""
    dx, dy, vx, vy, flux, sigma = theta
    rx = x - (dx + vx * dt)[:, None]
    ry = y - (dy + vy * dt)[:, None]
    wx, wy = kernel_axis(rx, sigma), kernel_axis(ry, sigma)
    psf = wy[:, :, None] * wx[:, None, :]
    if not derivative:
        return psf.reshape(len(dt), -1) * flux

    def center(values, weights):
        return values - (weights * values).sum(axis=1, keepdims=True)

    grad_x = flux * psf * center(rx, wx)[:, None, :] / sigma**2
    grad_y = flux * psf * center(ry, wy)[:, :, None] / sigma**2
    grad_sigma = flux * psf * (center(rx**2, wx)[:, None, :] + center(ry**2, wy)[:, :, None]) / sigma**3
    columns = (grad_x, grad_y, grad_x * dt[:, None, None], grad_y * dt[:, None, None], psf, grad_sigma)
    return np.column_stack([profile(col.reshape(len(dt), -1)).ravel() for col in columns])


def curvature(jacobian, rss, dof, *, interior):
    """Profiled Gauss-Newton information under independent equal-variance pixel noise."""
    require(dof > 0 and rss >= 0 and np.isfinite(rss), "invalid residual variance")
    _, s, vt = np.linalg.svd(jacobian, full_matrices=False)
    rank = int(np.sum(s > s[0] * max(jacobian.shape) * np.finfo(float).eps))
    full = rank == jacobian.shape[1]
    valid = bool(interior and full and rss > 0)
    covariance = (vt.T * (rss / dof / s**2)) @ vt if valid else None
    return {
        "rank": rank,
        "singular_values": s.tolist(),
        "condition": float(s[0] / s[-1]) if full else None,
        "residual_dof": int(dof),
        "residual_variance": float(rss / dof),
        "valid": valid,
        "covariance": covariance.tolist() if valid else None,
    }


def joint_fit(frames, seed, dt):
    """Fit trajectory, flux and width on original exposures with nuisance backgrounds profiled."""
    require((len(frames), 2) == seed.shape and dt.shape == (len(frames),), "inconsistent fit support")
    x0, y0 = np.floor(seed.min(axis=0)).astype(int) - 9
    x1, y1 = np.ceil(seed.max(axis=0)).astype(int) + 10
    require(0 <= x0 < x1 <= frames.shape[2] and 0 <= y0 < y1 <= frames.shape[1], "incomplete native rectangle")
    values = frames[:, y0:y1, x0:x1].reshape(len(dt), -1)
    require(np.isfinite(values).all(), "nonfinite native measurement")
    x = np.arange(x0, x1) - seed[:, 0, None]
    y = np.arange(y0, y1) - seed[:, 1, None]
    data = profile(values)

    def residual(theta):
        return (profile(source_model(theta, x, y, dt)) - data).ravel()

    def jacobian(theta):
        return source_model(theta, x, y, dt, derivative=True)

    initial = np.array([0, 0, 0, 0, 1, 0.9])
    model = profile(source_model(initial, x, y, dt))
    power = float(np.sum(model**2))
    if power == 0:
        return {"valid": False, "reason": "stationary source absorbed into static pixels"}
    initial[4] = max(0.0, float(np.sum(model * data)) / power)
    fit = least_squares(residual, initial, jac=jacobian, bounds=(LOWER, UPPER), max_nfev=40)
    active = (fit.active_mask != 0) | (fit.x <= LOWER + 1e-7) | (fit.x >= UPPER - 1e-7)
    dof = (len(dt) - 1) * (values.shape[1] - 1) - len(initial)
    stats = curvature(fit.jac, 2 * fit.cost, dof, interior=fit.success and not active.any())
    background = values - source_model(fit.x, x, y, dt)
    levels = background.mean(axis=1)
    return {
        "parameters": fit.x.tolist(),
        "frames": len(dt),
        "pixels_per_frame": values.shape[1],
        "static_median_e_s": float(np.median(background.mean(axis=0))),
        "frame_offset_rms_e_s": float(levels.std()),
        "status": int(fit.status),
        "evaluations": fit.nfev,
        "active_bounds": active.tolist(),
        **stats,
    }


def errors(path, truth, days):
    """The final point gives the reference position. Endpoint displacement gives mean velocity."""
    delta = path - truth
    reference = delta[-1]
    velocity = (delta[-2] - delta[0]) / days
    ref_norm = float(np.linalg.norm(reference))
    maximum = float(np.linalg.norm(delta[:-1], axis=1).max())
    return {
        "reference_error_px": ref_norm,
        "max_error_px": maximum,
        "velocity_error_px_day": float(np.linalg.norm(velocity)),
        "localized": ref_norm <= 1.5,
        "trajectory": ref_norm <= 1.5 and maximum <= 1.5,
    }


def coverage(path, truth, days, flux, joint):
    """Evaluate marginal intervals and two-dimensional ellipses after fitting."""
    delta = path - truth
    cov = np.array(joint["covariance"])

    def ellipse(v, block):
        return bool(v @ np.linalg.solve(block, v) <= RADIUS2_95)

    return {
        "position": ellipse(delta[-1], cov[:2, :2]),
        "velocity": ellipse((delta[-2] - delta[0]) / days, cov[2:4, 2:4]),
        "flux": bool(abs(joint["parameters"][4] - flux) <= NORMAL_95 * np.sqrt(cov[4, 4])),
        "sigma": bool(abs(joint["parameters"][5] - mp.SIGMA) <= NORMAL_95 * np.sqrt(cov[5, 5])),
    }


def peak(scores, weights, tracks):
    z, idx, centers = mp.bank_scores(scores, weights, tracks)
    best = np.unravel_index(z.argmax(), z.shape)
    return (
        {
            "motion": int(best[0]),
            "offset": mp.OFFSETS[best[1]].tolist(),
            "score": float(z[best]),
            "ties": int((z == z[best]).sum()),
        },
        idx,
        centers,
    )


def detect(cube, times, bank):
    live, f, w, reason = mp.matched_images(cube, times, bank)
    if reason:
        return {"available": False, "bins": live.tolist(), "reason": reason}, None
    tracks = bank[:, live] - mp.BOX // 2
    scores = blind.score_images(f, w)
    winner, idx, centers = peak(scores, w, tracks)
    clipped = (scores[idx] >= mp.HUBER_C * np.sqrt(w[idx])).sum(axis=-1)
    offset = mp.OFFSETS.tolist().index(winner["offset"])
    return {
        "available": True,
        "bins": live.tolist(),
        "huber": winner,
        "positive_clip_count": int(clipped[winner["motion"], offset]),
        "fully_clipped_paths": int((clipped == len(live)).sum()),
        "unique_paths": int(len(np.unique(centers.reshape(-1, len(live) * 2), axis=0))),
    }, (f, w, tracks)


def classify(row, null, controls):
    if not null["available"] or not row["available"]:
        return "unavailable"
    require(row["bins"] == null["bins"], "changed paired support")
    if len(controls) < 19:
        return "uncalibrated"
    row["rank_tail"] = mp.tail(row["huber"]["score"], controls)
    if mp.tail(null["huber"]["score"], controls) <= 0.05:
        return "unplanted_alarm"
    if row["rank_tail"] > 0.05:
        return "below_threshold"
    return "detected"


def localize(huber, matched, exposures, tracks, dt):
    """Fit all locations without receiving the plant parameters or injected path."""
    f, w, bank = matched
    remove, _, _ = peak(blind.score_images(f, w, c=np.inf), w, bank)
    raw, _, _ = peak(f, w, bank)
    fits = {"huber": huber, "remove_clip": remove, "raw": raw}
    paths = {key: tracks[item["motion"]] + item["offset"] for key, item in fits.items()}
    fit = joint_fit(exposures, paths["raw"][:-1], dt[:-1])
    fits["joint"] = fit
    if fit["valid"]:
        theta = np.array(fit["parameters"])
        paths["joint"] = paths["raw"] + theta[:2] + dt[:, None] * theta[2:4]
    return fits, paths


def combine(frames, labels, mask):
    """Use the same original bin membership and detector mask for every copy."""
    require(len(labels) == len(frames) and len(mask) == labels[-1] + 1, "inconsistent bin membership")
    cube = np.stack([frames[labels == k].mean(axis=0) for k in range(len(mask))])
    return np.where(mask, np.nan, cube)


def _null(task):
    cube, times, bank = task
    return detect(cube, times, bank)[0]


def _site(task):
    i, cube, times, labels, dt, original, tracks, sources, null, controls = task
    mask = ~np.isfinite(cube)
    bank = tracks[:, : len(times)]
    native = tracks[:, len(times) :]
    zero = mp.plant(original, sources[0, :-1] + PHASES[0], 0.0)
    baseline = combine(zero, labels, mask)
    require(np.array_equal(baseline, cube, equal_nan=True), "zero flux changed pixels")
    require(_null((baseline, times, bank)) == null, "zero flux changed detection")
    rows = []
    for truth, phase, flux in product(range(len(sources)), PHASES, FLUXES):
        injected = sources[truth] + phase
        frames = mp.plant(original, injected[:-1], flux)
        row, matched = detect(combine(frames, labels, mask), times, bank)
        outcome = classify(row, null, controls)
        if outcome == "detected":
            selected = np.flatnonzero(np.isin(labels, row["bins"]))
            index = np.r_[selected, len(labels)]
            fits, paths = localize(row["huber"], matched, frames[selected], native[:, index], dt[index])
            days = dt[selected[-1]] - dt[selected[0]]
            for name, path in paths.items():
                fits[name].update(errors(path, injected[index], days))
            if fits["joint"]["valid"]:
                fits["joint"]["covered_95"] = coverage(paths["joint"], injected[index], days, flux, fits["joint"])
            row.update(fits)
        rows.append({"site": i, "truth": truth, "phase": phase, "flux_e_s": flux, "outcome": outcome, **row})
    return rows


def summarize(rows):
    detected = [r for r in rows if r["outcome"] == "detected"]
    valid = [r for r in detected if r["joint"]["valid"]]
    stages = {}
    for name in METHODS:
        fits = [r[name] for r in detected if r[name].get("valid", True)]
        stages[name] = {
            "valid": len(fits),
            "localized": sum(r["localized"] for r in fits),
            "trajectory": sum(r["trajectory"] for r in fits),
            "median_reference_px": float(np.median([r["reference_error_px"] for r in fits])) if fits else None,
        }
    return {
        "scheduled": len(rows),
        "unavailable": sum(r["outcome"] == "unavailable" for r in rows),
        "uncalibrated": sum(r["outcome"] == "uncalibrated" for r in rows),
        "alarm_veto": sum(r["outcome"] == "unplanted_alarm" for r in rows),
        "below_threshold": sum(r["outcome"] == "below_threshold" for r in rows),
        "detected": len(detected),
        "fits": stages,
        "median_raw_reference_px_on_valid_joint": (
            float(np.median([r["raw"]["reference_error_px"] for r in valid])) if valid else None
        ),
        "covered_95": {
            name: sum(r["joint"]["covered_95"][name] for r in valid)
            for name in ("position", "velocity", "flux", "sigma")
        },
        "follow_up": None,
        "orbit": None,
    }


def run(root):
    protocol = PROTOCOL.read_bytes()
    vectors = root / "stage2/19/tess-vectors.json"
    digest = hashlib.sha256(vectors.read_bytes()).hexdigest()
    require(json.loads(protocol)["vectors_sha256"] == digest, "observer table changed")
    times, cubes, wcs, inputs, epochs, frames = mp.read_pixels(root, sites=SITES, retain=HELD)
    labels = np.repeat(np.arange(len(times)), [b["count"] for b in inputs["bins"]])
    require(len(epochs) == len(labels) and np.all(np.diff(epochs) > 0), "unexpected exposure times")
    t0 = (times[0] + times[-1]) / 2
    all_times = np.r_[times, epochs, t0]
    sys.path.insert(0, str(mp.EVIDENCE))
    search_s19 = importlib.import_module("blind_search_s19")
    xyz = search_s19.tess_positions(root / "stage2", 19, all_times)
    banks = [project(site, wcs, all_times, xyz, BANK) for site in SITES]
    native = slice(len(times), None)
    plants = [project(SITES[i], wcs, all_times[native], xyz[native], INJECTIONS) for i in HELD]
    print("Searching unplanted sites", file=sys.stderr, flush=True)
    nulls = parallel.ordered_map(
        _null, [(cube, times, bank[:, : len(times)]) for cube, bank in zip(cubes, banks, strict=True)]
    )
    controls = [r["huber"]["score"] for i, r in enumerate(nulls) if i not in HELD and r["available"]]
    usable = [i for i in HELD if nulls[i]["available"]]
    alarms = (
        [i for i in usable if mp.tail(nulls[i]["huber"]["score"], controls) <= 0.05] if len(controls) >= 19 else None
    )
    print(
        f"{len(controls)} controls, {len(usable)} held sites available. Injecting on individual exposures.",
        file=sys.stderr,
        flush=True,
    )
    jobs = [
        (i, cubes[i], times, labels, all_times[native] - t0, frames[j], banks[i], plants[j], nulls[i], controls)
        for j, i in enumerate(HELD)
    ]
    rows = [r for group in parallel.ordered_map(_site, jobs, min_items=2) for r in group]
    schedule = list(product(HELD, range(len(INJECTIONS)), PHASES, FLUXES))
    require([(r["site"], r["truth"], r["phase"], r["flux_e_s"]) for r in rows] == schedule, "changed schedule")
    return {
        "protocol_sha256": hashlib.sha256(protocol).hexdigest(),
        "vectors_sha256": digest,
        "inputs": inputs,
        "epochs_sha256": hashlib.sha256(epochs.astype("<f8").tobytes()).hexdigest(),
        "reference_tdb_minus_2457000": float(t0),
        "sites": SITES,
        "held": HELD,
        "motion_order": ("distance_au", "east_escape_fraction", "north_escape_fraction"),
        "bank": BANK,
        "injections": INJECTIONS,
        "parameter_order": PARAMETERS,
        "trials_per_search": len(BANK) * len(mp.OFFSETS),
        "control_count": len(controls),
        "held_available": usable,
        "held_alarms": alarms,
        "zero_flux_equal": HELD,
        "strata": [{"flux_e_s": flux, **summarize([r for r in rows if r["flux_e_s"] == flux])} for flux in FLUXES],
        "nulls": nulls,
        "plants": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    args = parser.parse_args()
    payload = (json.dumps(run(args.data), allow_nan=False, indent=1) + "\n").encode()
    if args.check:
        require(args.check.read_bytes() == payload, "replay differs")
    else:
        with args.out.open("xb") as out:
            out.write(payload)


if __name__ == "__main__":
    main()
