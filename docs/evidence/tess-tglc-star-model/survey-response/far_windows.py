"""Audit two retained ZTF search windows without opening any new target scores.

Run far_windows.py --data DATA --out far-windows.json or --check far-windows.json.
DATA contains binned/ and ztf/. The replay reads map weights and clocks only.
It uses float64 refits, with the original nine radial fractions and distance spacing.
The wider window is a coverage experiment. It separates bound refits from projected
examples and samples both signs of the extra eastward rate.
No random draw or fitted tail enters the audit.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

EVIDENCE = Path(__file__).resolve().parents[1]
TABLES = EVIDENCE / "blind-s19-ccd4/far-ztf-stack"
FIELDS = ("far", "far7")
EXTRA = np.arange(39, 81) / 20


def require(ok, message):
    if not ok:
        raise ValueError(message)


def refits(task):
    """Separate a missing escape-speed interval from the second energy check and mismatch."""
    geo, d, tolerance = task
    first, miss = geo.refit(d, 0.0)
    limit = geo.radial_limit(first)
    if limit is None:
        # A constructive probe at zero radial velocity, outside the historic refit algorithm.
        # Preserve the fitted intercept and tangential direction. Use 99.99% of escape speed.
        test = np.array(first, float)
        stationary = test.copy()
        stationary[2:4] = 0
        test[2:4] *= 0.9999 * geo.radial_limit(stationary) / np.linalg.norm(test[2:4])
        require(geo.radial_limit(test) is not None, "speed projection failed")
        track = geo.path(test, geo.times, geo.tess(geo.times))
        error = np.linalg.norm(track - geo.seen, axis=1).max()
        return d, miss, None, (float(error), test.tolist())
    rows = []
    for f in np.linspace(-0.99, 0.99, 9):
        state, gap = geo.refit(d, f * limit)
        cap = geo.radial_limit(state)
        bound = cap is not None and abs(state[5]) <= cap
        rows.append((bound, gap <= tolerance, state))
    return d, miss, rows, None


def summarize(rows):
    projected = [r[3] for r in rows if r[3] is not None]
    examples = sorted(r for r in projected if r[0] <= 10.5)
    intervals = [d for d, _, states, _ in rows if states is not None]
    sample = [r for _, _, states, _ in rows if states is not None for r in states]
    bound = [state for ok, _, state in sample if ok]
    passed = [state for ok, match, state in sample if ok and match]
    return {
        "distances": len(rows),
        "projected_survivors": len(examples),
        "projected_minimum_miss_arcsec": round(min(projected)[0], 6) if projected else None,
        "projected_example": examples[0] if examples else None,
        "no_radial_interval": len(rows) - len(intervals),
        "zero_radial_minimum_mismatch_arcsec": round(float(min(r[1] for r in rows)), 5),
        "evaluated": len(sample),
        "energy_rejected": len(sample) - len(bound),
        "bound_mismatch_rejected": len(bound) - len(passed),
        "admitted": len(passed),
        "maximum_admitted_au": round(float(max(s[4] for s in passed)), 3) if passed else None,
        "minimum_admitted_au": round(float(min(s[4] for s in passed)), 3) if passed else None,
    }


def support(weights, times, omit, offsets, rates, radius):
    """Sample the actual weight at each trial center and test the whole cell lattice against map edges.

    The shape is (state, east rate, night, axis). A zero weight excludes that night.
    The edge test requires the entire lattice at every night, even where its center has weight.
    """
    h = weights.shape[1] // 2
    require(weights.shape == (len(times), 2 * h + 1, 2 * h + 1), "wrong map shape")
    require(0 <= omit < len(times), "missing dense night")
    xy = offsets[:, None] + np.outer(rates, times)[None, :, :, None] * np.array([1.0, 0.0])
    require(np.isfinite(xy).all(), "invalid bank")
    x, y = np.moveaxis(np.rint(xy).astype(int), -1, 0)
    inside = (abs(x) <= h) & (abs(y) <= h)
    weight = weights[np.arange(len(times)), np.clip(y + h, 0, 2 * h), np.clip(x + h, 0, 2 * h)]
    usable = inside & np.isfinite(weight) & (weight > 0)
    edge = np.abs(xy).max(axis=-1) + radius <= h
    keep = np.arange(len(times)) != omit
    return {
        "paths": len(offsets) * len(rates),
        "all_nights_positive": int(usable.all(-1).sum()),
        "all_other_nights_positive": int(usable[..., keep].all(-1).sum()),
        "minimum_supported_nights": int(usable.sum(-1).min()),
        "whole_lattice_in_bounds": int(edge.all(-1).sum()),
        "whole_lattice_in_bounds_omitting_dense": int(edge[..., keep].all(-1).sum()),
    }


def delta_rate(a, b, times):
    """Fit the displacement b minus a in the tangent plane of a at common epochs."""
    first = a.ground(a.reference, times)
    second = b.ground(b.reference, times)
    ra, dec = b.radec(second)
    from blind_s19_ccd3_ztf_stack import unit

    difference = a.plane(unit(ra, dec)) - first
    return np.polyfit(times - times.mean(), difference, 1)[0]


def project_state(job):
    geo, state, times, site = job
    return geo.path(state, times, site)


def project_bank(geo, states, times, stack):
    site = stack.palomar(times)
    jobs = [(geo, state, times, site) for state in states]
    return np.array(stack.parallel.ordered_map(project_state, jobs, min_items=2))


def map_support(geo, states, data, stack, reverse):
    label = geo.field + ("-reversed" if reverse else "")
    with np.load(data / "ztf" / f"{label}-maps.npz") as archive:
        times, weights = archive["times"], archive["weight"]
    with (TABLES / f"{geo.field}-frames.csv").open() as stream:
        rows = [r for r in csv.DictReader(stream) if r["reversed" if reverse else "forward"] == "1"]
    nights = stack.nights_of(rows)
    require(len(nights) == len(times) and np.all(np.diff(times) > 0), "night count or order")
    for t, ids in zip(times, nights, strict=True):
        require(float(rows[ids[0]]["btjd"]) - 1e-5 <= t <= float(rows[ids[-1]]["btjd"]) + 1e-5, "night mismatch")
    dense = int(np.argmax([len(n) for n in nights]))
    require(len(nights[dense]) == 166, "wrong dense night")
    # Evaluate the shared Palomar ephemeris once for all paths.
    paths = project_bank(geo, states, times, stack)
    if reverse:
        near = stack.T0 + np.array([-0.5, 0.0, 0.5])
        left, mid, right = np.swapaxes(project_bank(geo, states, near, stack), 0, 1)
        paths = 2 * (mid[:, None] + (times - stack.T0)[:, None] * (right - left)[:, None]) - paths
    offsets = paths - geo.ground(geo.reference, times, reverse)
    low = np.array([s[4] <= 72 for s in states])
    result = {
        "nights": len(times),
        "images": len(rows),
        "dense_night_btjd": round(float(times[dense]), 4),
        "half_width_arcsec": weights.shape[1] // 2,
        "weight_sha256": hashlib.sha256(weights).hexdigest(),
        "times_sha256": hashlib.sha256(times).hexdigest(),
    }
    radius = max(x for x, _ in stack.cells()) + stack.RADIUS
    for key, mask in (("45_to_72", low), ("above_72", ~low)):
        if not mask.any():
            result[key] = {"bound_states": 0}
            continue
        result[key] = {
            name: support(weights, times - stack.T0, dense, offsets[mask], rates, radius)
            for name, rates in (("original_rates", stack.rate_axis()), ("east", EXTRA), ("west", -EXTRA))
        }
    return result


def joint_bar(controls):
    keys = set(controls[0])
    require(len(keys) == 80 and all(set(c) == keys for c in controls), "unpaired offset cells")
    maxima = np.array([[c[k] for c in controls] for k in sorted(keys)])
    require(np.isfinite(maxima).all(), "nonfinite cell")
    return float(maxima.max()), 1 / (len(keys) + 1)


def historical(stack):
    groups = []
    for field in FIELDS:
        for label in ("withheld", "reversed"):
            cells = stack.read_cells(TABLES / f"{field}-{label}-cells.tsv")
            home = cells.pop((0, 0))
            require((home is None) == (label == "withheld"), "wrong withheld home")
            require(home is None or np.isfinite(home[0]), "nonfinite home")
            groups.append({k: value[0] for k, value in cells.items()})
    bar, resolution = joint_bar(groups)
    result = {
        "nonhome_joint_bar": bar,
        "minimum_empirical_rank": resolution,
        "reverse_home_inclusive_bar": max(
            bar, *(stack.read_cells(TABLES / f"{field}-reversed-cells.tsv")[(0, 0)][0] for field in FIELDS)
        ),
    }
    recoveries = {}
    for field in FIELDS:
        for mag in ("21.4", "21.8"):
            with (TABLES / f"{field}-inject{mag}-bodies.tsv").open() as stream:
                scores = np.array([float(r["largest_S"]) for r in csv.DictReader(stream, delimiter="\t")])
            require(len(scores) == 64 and np.isfinite(scores).all(), "wrong injection support")
            recoveries[f"{field}_{mag}"] = int((scores > result["reverse_home_inclusive_bar"]).sum())
    return {**result, "recovered_against_inclusive_bar_of_64": recoveries, "22.2": "not run"}


def energy_slack(geo, state, gm, scale):
    """Twice the binding energy per unit mass at the displaced position, with radial parameter zero."""
    x, y, ve, vn, distance, radial = state
    require(radial == 0, "nonzero radial parameter")
    direction = geo.n0 + (x * geo.east + y * geo.north) / scale
    radius = np.linalg.norm(geo.tess0 + distance * direction / np.linalg.norm(direction))
    return 2 * gm / radius - ve**2 - vn**2


def minimize_gap(geo, distance, gm, scale):
    """SLSQP minimizes an upper bound on the 27 distances, in arcsec. A failure gives no exclusion."""
    from scipy.optimize import minimize

    initial, _ = geo.refit(distance, 0.0)
    origin = np.array(initial[:4])
    limit = np.sqrt(energy_slack(geo, [*origin[:2], 0, 0, distance, 0], gm, scale))
    origin[2:] *= 0.9999 * limit / np.linalg.norm(origin[2:])
    observers = geo.tess(geo.times)

    def state(p):
        return np.array([*(origin + p[:4] * [1, 1, 1e-5, 1e-5]), distance, 0])

    def miss(s):
        return np.linalg.norm(geo.path(s, geo.times, observers) - geo.seen, axis=1)

    def constraints(p):
        trial = state(p)
        return np.append(p[4] - miss(trial), energy_slack(geo, trial, gm, scale) * 1e8 - 1e-5)

    start = np.zeros(5)
    start[4] = miss(state(start)).max() + 0.1
    fit = minimize(
        lambda p: p[4],
        start,
        method="SLSQP",
        constraints={"type": "ineq", "fun": constraints},
        options={"maxiter": 250, "ftol": 1e-8, "eps": 1e-5},
    )
    return state(fit.x), bool(fit.success), str(fit.message)


def sampled_track(geo, stack, times, data):
    """Reconstruct the original TESS reference at arbitrary epochs from the core center."""
    from astropy.io import fits

    from tess.ffi_field import frame_wcs

    frame = frame_wcs(fits.Header.fromstring((data / "binned/wcs.txt").read_text()))
    pixel, d, v, core = stack.FIELDS[geo.field]
    center = np.array([45, 1]) + 256 * np.asarray(core) + 127.5
    n = stack.unit(*frame.all_pix2world(center[None], 1)[0])
    e, north = stack.basis(n)
    mid = 0.5 * (times[-1] + times[0])
    direction = geo.tess([mid])[0] + d * n + np.outer(times - mid, v[0] * e + v[1] * north) - geo.tess(times)
    x, y, z = direction.T
    angles = np.degrees(np.column_stack((np.arctan2(y, x), np.arctan2(z, np.hypot(x, y)))))
    shifted = frame.all_world2pix(angles, 1) - center + pixel
    return geo.plane(stack.unit(*frame.all_pix2world(shifted, 1).T))


def boundary(geo, data, stack):
    distance = float(np.arange(geo.near, 70, geo.step)[-1])
    state, converged, message = minimize_gap(geo, distance, stack.GM, stack.AS)
    slack = energy_slack(geo, state, stack.GM, stack.AS)
    direct = geo.path(state, geo.times, geo.tess(geo.times))
    gap = np.linalg.norm(direct - geo.seen, axis=1).max()
    dense = np.linspace(geo.times[0], geo.times[-1], 26 * 40 + 1)
    reference = sampled_track(geo, stack, dense, data)
    require(np.allclose(reference[::40], geo.seen, rtol=0, atol=1e-5), "dense reference differs at knots")
    dense_gap = np.linalg.norm(geo.path(state, dense, geo.tess(dense)) - reference, axis=1).max()
    return {
        "state_x_y_east_north_distance_radial": state.tolist(),
        "solver_converged": converged,
        "solver_message": message,
        "twice_binding_energy_au2_per_day2": float(slack),
        "max_27_arcsec": float(gap),
        "max_1041_arcsec": float(dense_gap),
        "witness_27": bool(slack > 0 and gap <= stack.RESIDUAL),
        "witness_1041": bool(slack > 0 and dense_gap <= stack.RESIDUAL),
    }


def build_result(data):
    from astropy.utils import iers

    iers.conf.auto_download = False
    sys.path.insert(0, str(EVIDENCE))
    import blind_s19_ccd3_ztf_stack as stack

    table = data / "ztf/tess-vectors.json"
    require(table.is_file() and "Center body name: Sun (10)" in table.read_text(), "missing local TESS vectors")
    geo = [stack.Geometry(field, data / "ztf", data / "binned") for field in FIELDS]
    original = stack.rate_axis()
    require(np.allclose(original, np.arange(-38, 39) / 20), "original rate lattice changed")
    probe = boundary(geo[1], data, stack)
    rates = delta_rate(*geo, stack.T0 + np.array([-0.5, 0.5]))
    out = {
        "far7_minus_far_east_north_arcsec_day_at_t0": rates.round(6).tolist(),
        "east_rate_origin": "each refitted path, arcsec/day, north perturbation zero",
        "rate_grid": "original -1.90 to +1.90, additional +/-1.95 through +/-4.00, step 0.05",
        "historical_only": historical(stack),
        "far7_minimax": probe,
        "expanded_scores": "withheld, no joint expanded null",
        "vectors_sha256": hashlib.sha256(table.read_bytes()).hexdigest(),
    }
    for g in geo:
        distances = np.arange(g.near, g.far + 0.01, g.step)
        rows = stack.parallel.ordered_map(refits, [(g, d, stack.RESIDUAL) for d in distances])
        bound = [state for _, _, group, _ in rows if group for ok, match, state in group if ok and match]
        projected = [r[3][1] for r in rows if r[0] <= 72 and r[3] is not None and r[3][0] <= stack.RESIDUAL]
        all_rows = summarize(rows)
        require(all_rows["admitted"] == {"far": 513, "far7": 567}[g.field], "family replay differs")
        out[g.field] = {
            "all": all_rows,
            "additional_low_forward": map_support(g, projected, data, stack, False) if projected else None,
            "additional_low_reverse": map_support(g, projected, data, stack, True) if projected else None,
            "below_70": summarize([r for r in rows if r[0] < 70]),
            "45_to_72": summarize([r for r in rows if r[0] <= 72]),
            "forward": map_support(g, bound, data, stack, False),
            "reverse": map_support(g, bound, data, stack, True),
        }
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--out", type=Path)
    modes.add_argument("--check", type=Path)
    args = parser.parse_args()
    payload = (json.dumps(build_result(args.data), allow_nan=False, sort_keys=True, indent=1) + "\n").encode()
    if args.check:
        require(args.check.read_bytes() == payload, "far windows differ")
        print("far windows match")
    else:
        args.out.write_bytes(payload)


if __name__ == "__main__":
    main()
