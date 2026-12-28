"""Diagnose a velocity coverage shortfall and transfer a whole-site calibration.

The previous transfer remains the measured failure. Its native frames
supply a paired temporal intervention and its site maxima set new radii.
A disjoint lattice evaluates those radii with the original detector.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import math
import sys
from collections import Counter
from itertools import product
from pathlib import Path

import numpy as np

import parallel

from . import moving_plants as mp
from . import pixel_localization as px
from . import position_transfer as pt
from .field_reader import require

PROTOCOL = px.PROTOCOL.with_name("velocity_coverage_protocol.json")
SITES = tuple(product((125, 445, 910, 1330, 1680, 2010), (205, 605, 1005, 1405, 1805)))
STEP = 0.001
BRIGHT = 29.12


def site_order(scores):
    """A site enters once, with its greatest issued prediction error."""
    maxima = []
    for site, values in sorted(scores.items()):
        require(len(values) > 0 and np.isfinite(values).all() and min(values) >= 0, "invalid site score")
        maxima.append({"site": site, "maximum": max(values)})
    n = len(maxima)
    rank = (9 * (n + 1) + 9) // 10
    require(rank <= n, "insufficient sites for finite 90 percent calibration")
    return {"maxima": maxima, "count": n, "rank": rank, "radius_factor": sorted(r["maximum"] for r in maxima)[rank - 1]}


def calibrate(rows):
    joint = {}
    raw = {}
    for row in rows:
        if row["flux_e_s"] != BRIGHT or row["outcome"] != "detected":
            continue
        site = row["site"]
        raw.setdefault(site, []).append(row["raw"]["velocity_error_px_day"])
        fit = row["joint"]
        if fit["valid"]:
            joint.setdefault(site, []).append(fit["velocity_error_px_day"] / pt.radial_scales(fit)["velocity"])
    return {"joint": site_order(joint), "raw": site_order(raw)}


def rearrange(n):
    require(n >= 4, "insufficient epochs for temporal rearrangement")
    stride = next(k for k in range(math.ceil(0.38 * n), n) if math.gcd(k, n) == 1)
    return np.arange(n) * stride % n


def lag_one(frames, seed, order):
    """Pooled adjacent-frame cosine after projecting off static pixels and exposure levels."""
    start = np.floor(seed.min(axis=0)).astype(int) - 9
    stop = np.ceil(seed.max(axis=0)).astype(int) + 10
    require(np.all(start >= 0) and np.all(stop <= frames.shape[1:][::-1]), "incomplete temporal diagnostic")
    pixels = frames[:, start[1] : stop[1], start[0] : stop[0]].reshape(len(frames), -1)
    residual = px.profile(pixels)[order]
    a, b = residual[:-1], residual[1:]
    scale = np.linalg.norm(a) * np.linalg.norm(b)
    require(np.isfinite(scale) and scale > 0, "temporal diagnostic lacks contrast")
    return float(np.sum(a * b) / scale)


def velocity(path, span):
    require(span > 0 and np.isfinite(span), "invalid span")
    return (path[-1] - path[0]) / span


def timing(seed, source, parameters, dt, reference_difference, bin_span):
    """Compare native endpoint errors with the local derivative and a bin-span substitution."""
    fit = seed + parameters[:2] + dt[:, None] * parameters[2:4]
    span = dt[-1] - dt[0]
    target = velocity(source, span)
    native = velocity(fit, span) - target
    instantaneous = velocity(reference_difference, 2 * STEP) + parameters[2:4]
    alternate = velocity(fit, bin_span) - target
    return {
        "span_days": float(span),
        "bin_span_days": float(bin_span),
        "signed_velocity_error": native.tolist(),
        "reference_error_px_day": float(np.linalg.norm(instantaneous)),
        "reference_minus_endpoint_px_day": float(np.linalg.norm(instantaneous - native)),
        "bin_span_error_px_day": float(np.linalg.norm(alternate)),
        "shared_bin_span_error_px_day": float(np.linalg.norm(native) * span / bin_span),
    }


def intervention(background, source, seed, dt, row, multiplier):
    """Replant into the same background samples with their exposure ordering changed."""
    perm = rearrange(len(background))
    planted = pt.plant(background[perm], source, row["flux_e_s"], row["sigma_px"])
    fit = px.joint_fit(planted, seed, dt)
    result = {
        "lag_original": lag_one(background, seed, np.arange(len(dt))),
        "lag_rearranged": lag_one(background, seed, perm),
        "valid": fit["valid"],
        "status": fit["status"],
        "active_bounds": fit["active_bounds"],
    }
    if fit["valid"]:
        theta = np.asarray(fit["parameters"])
        path = seed + theta[:2] + dt[:, None] * theta[2:4]
        error = float(np.linalg.norm(velocity(path - source, dt[-1] - dt[0])))
        result.update(error_px_day=error, old_covered=error <= multiplier * pt.radial_scales(fit)["velocity"])
    return result


def measured(row, calibration):
    """Retain the outcome of every trial and interval eligibility of every detection."""
    record = {key: row[key] for key in ("site", "truth", "flux_e_s", "sigma_px", "outcome")}
    if row["outcome"] != "detected":
        return record
    fit = row["joint"]
    raw = row["raw"]["velocity_error_px_day"]
    record.update(
        raw_error_px_day=raw,
        raw_covered=raw <= calibration["raw"]["radius_factor"],
        valid=fit["valid"],
        status=fit["status"],
        active_bounds=fit["active_bounds"],
        rank=fit["rank"],
        condition=fit["condition"],
        fitted_flux=fit["parameters"][4],
        fitted_sigma=fit["parameters"][5],
        raw_motion=row["raw"]["motion"],
    )
    if fit["valid"]:
        scale = pt.radial_scales(fit)["velocity"]
        radius = scale * calibration["joint"]["radius_factor"]
        error = fit["velocity_error_px_day"]
        old = fit["intervals"]["velocity"]
        record.update(
            signal_noise=float(fit["parameters"][4] / np.sqrt(fit["covariance"][4][4])),
            error_px_day=error,
            old_radius=old["radius"],
            old_covered=old["scaled_circle"],
            radius=radius,
            covered=error <= radius,
            nominal_covered=old["nominal_ellipse"],
        )
    return record


def _diagnostic(task):
    rows, original, tracks, sources, dt, labels, times, derivative, calibration, multiplier = task
    records = []
    for row in rows:
        item = measured(row, calibration)
        if row["outcome"] == "detected":
            truth = row["truth"]
            bins = row["bins"]
            indices = np.flatnonzero(np.isin(labels, bins))
            native = dt[indices]
            motion = row["raw"]["motion"]
            seed = tracks[motion, indices] + row["raw"]["offset"]
            injected = sources[truth, indices] + pt.PHASES[truth]
            fitted = np.asarray(row["joint"]["parameters"])
            difference = derivative[motion] - derivative[len(px.BANK) + truth]
            item["temporal"] = intervention(original[indices], injected, seed, native, row, multiplier)
            if item["valid"]:
                check = timing(seed, injected, fitted, native, difference, times[bins[-1]] - times[bins[0]])
                error = float(np.linalg.norm(check["signed_velocity_error"]))
                require(abs(error - item["error_px_day"]) < 1e-10, "native velocity reconstruction mismatch")
                item["timing"] = check
        records.append(item)
    return records


def _validation(task):
    data, calibration = task
    null, rows = pt._site(data)
    return null, [measured(row, calibration) for row in rows]


def median(values):
    return float(np.median(values)) if values else None


def summarize(rows):
    detected = [r for r in rows if r["outcome"] == "detected"]
    valid = [r for r in detected if r["valid"]]
    invalid = [r for r in detected if not r["valid"]]
    sites = {r["site"] for r in rows}
    issued = {r["site"] for r in valid}
    covered = sum(r["covered"] for r in valid)
    return {
        "scheduled": len(rows),
        "outcomes": dict(Counter(r["outcome"] for r in rows)),
        "detected": len(detected),
        "valid": len(valid),
        "invalid": len(invalid),
        "evaluation_limit": sum(r["status"] == 0 for r in invalid),
        "bound": sum(any(r["active_bounds"]) for r in invalid),
        "rank_deficient": sum(r["rank"] < 6 for r in detected),
        "nominal_covered": sum(r["nominal_covered"] for r in valid),
        "old_covered": sum(r["old_covered"] for r in valid),
        "covered": covered,
        "covered_per_valid": covered / len(valid) if valid else None,
        "covered_per_detection": covered / len(detected) if detected else None,
        "covered_per_schedule": covered / len(rows) if rows else None,
        "raw_covered": sum(r["raw_covered"] for r in detected),
        "sites": len(sites),
        "represented": len(issued),
        "abstaining_sites": len(sites - issued),
        "all_issued_covered": len(issued - {r["site"] for r in valid if not r["covered"]}),
        "median_error": median([r["error_px_day"] for r in valid]),
        "median_old_radius": median([r["old_radius"] for r in valid]),
        "median_radius": median([r["radius"] for r in valid]),
    }


def paired(rows):
    detected = [r for r in rows if r["outcome"] == "detected"]
    valid = [r for r in detected if r["valid"]]
    both = [r for r in valid if r["temporal"]["valid"]]
    flipped = {
        key: sum((r["timing"][key] <= r["old_radius"]) != r["old_covered"] for r in valid)
        for key in ("reference_error_px_day", "bin_span_error_px_day", "shared_bin_span_error_px_day")
    }
    return {
        "endpoint_mean_signed_error": np.mean([r["timing"]["signed_velocity_error"] for r in valid], axis=0).tolist()
        if valid
        else None,
        "reference_max_velocity_difference": max(
            (r["timing"]["reference_minus_endpoint_px_day"] for r in valid), default=None
        ),
        "coverage_flips": flipped,
        "both_valid": len(both),
        "lost_validity": len(valid) - len(both),
        "gained_validity": sum(not r["valid"] and r["temporal"]["valid"] for r in detected),
        "median_lag_before": median([r["temporal"]["lag_original"] for r in both]),
        "median_lag_after": median([r["temporal"]["lag_rearranged"] for r in both]),
        "median_error_before": median([r["error_px_day"] for r in both]),
        "median_error_after": median([r["temporal"]["error_px_day"] for r in both]),
        "old_coverage_before": sum(r["old_covered"] for r in both),
        "old_coverage_after": sum(r["temporal"]["old_covered"] for r in both),
    }


def groups(rows):
    result = {}
    for axis in ("site", "truth", "sigma_px", "signal_noise", "condition"):
        buckets = {}
        for row in rows:
            value = row.get(axis)
            if value is not None and axis == "signal_noise":
                value = "below_10" if value < 10 else "10_to_below_30" if value < 30 else "at_least_30"
            if value is not None and axis == "condition":
                value = "below_90" if value < 90 else "at_least_90"
            buckets.setdefault(str(value) if value is not None else "unmeasured", []).append(row)
        result[axis] = {}
        for key, group in buckets.items():
            stats = summarize(group)
            result[axis][key] = {
                k: stats[k]
                for k in (
                    "scheduled",
                    "detected",
                    "valid",
                    "invalid",
                    "old_covered",
                    "covered",
                    "raw_covered",
                    "median_error",
                )
            }
    return result


def campaign(root, prior, controls, calibration, *, diagnostic):
    centers = pt.SITES if diagnostic else SITES
    sites = tuple(range(len(centers)))
    times, cubes, wcs, inputs, epochs, frames = mp.read_pixels(root, sites=centers, retain=sites)
    require(inputs["wcs_sha256"] == prior["inputs"]["wcs_sha256"], "changed WCS")
    require(
        hashlib.sha256(epochs.astype("<f8").tobytes()).hexdigest() == prior["epochs_sha256"], "changed exposure times"
    )
    if diagnostic:
        require(inputs == prior["inputs"], "changed calibration pixels")
    labels = np.repeat(np.arange(len(times)), [b["count"] for b in inputs["bins"]])
    t0 = (times[0] + times[-1]) / 2
    all_times = np.r_[times, epochs, t0]
    native = slice(len(times), None)
    dt = all_times[native] - t0
    search_s19 = importlib.import_module("blind_search_s19")
    xyz = search_s19.tess_positions(root / "stage2", 19, all_times)
    around = np.array([t0 - STEP, t0 + STEP, t0])
    reference = search_s19.tess_positions(root / "stage2", 19, around)
    jobs = []
    for i, center in enumerate(centers):
        bank = px.project(center, wcs, all_times, xyz, px.BANK)
        sources = px.project(center, wcs, all_times[native], xyz[native], pt.MOTIONS)
        if diagnostic:
            derivative = px.project(center, wcs, around, reference, px.BANK + pt.MOTIONS)[:, :2]
            sample = [r for r in prior["plants"] if r["site"] == i]
            jobs.append(
                (
                    sample,
                    frames[i],
                    bank[:, native],
                    sources,
                    dt,
                    labels,
                    times,
                    derivative,
                    calibration,
                    prior["multipliers"]["velocity"],
                )
            )
        else:
            task = (i, cubes[i], times, labels, dt, frames[i], bank, sources, controls, prior["multipliers"])
            jobs.append((task, calibration))
    if diagnostic:
        print("Reconstructing historical endpoint errors and rearranging backgrounds", file=sys.stderr, flush=True)
        rows = [r for group in parallel.ordered_map(_diagnostic, jobs, min_items=2) for r in group]
        nulls = prior["nulls"]
    else:
        print("Testing fixed radii on disjoint sites", file=sys.stderr, flush=True)
        results = parallel.ordered_map(_validation, jobs, min_items=2)
        rows = [r for _, group in results for r in group]
        nulls = [null for null, _ in results]
    schedule = list(product(sites, range(len(pt.MOTIONS)), px.FLUXES, pt.WIDTHS))
    require([(r["site"], r["truth"], r["flux_e_s"], r["sigma_px"]) for r in rows] == schedule, "changed schedule")
    summaries = []
    for flux in px.FLUXES:
        group = [r for r in rows if r["flux_e_s"] == flux]
        summary = {"flux_e_s": flux, **summarize(group), "groups": groups(group)}
        if diagnostic:
            summary["intervention"] = paired(group)
        summaries.append(summary)
    usable = [i for i, r in enumerate(nulls) if r["available"]]
    alarms = [i for i in usable if mp.tail(nulls[i]["huber"]["score"], controls) <= 0.05]
    return {
        "sites": centers,
        "inputs": inputs,
        "available_sites": usable,
        "alarms": alarms,
        "zero_flux_equal": prior["zero_flux_equal"] if diagnostic else sites,
        "strata": summaries,
        "plants": rows,
        **({} if diagnostic else {"nulls": nulls}),
    }


def run(root):
    protocol = PROTOCOL.read_bytes()
    transfer = PROTOCOL.with_name("position_transfer.json").read_bytes()
    digest = hashlib.sha256(transfer).hexdigest()
    require(digest == json.loads(protocol)["transfer_sha256"], "changed transfer record")
    prior = json.loads(transfer)
    baseline = PROTOCOL.with_name("pixel_localization.json").read_bytes()
    require(hashlib.sha256(baseline).hexdigest() == prior["baseline_sha256"], "changed initial calibration")
    require(
        hashlib.sha256((root / "stage2/19/tess-vectors.json").read_bytes()).hexdigest() == prior["vectors_sha256"],
        "changed observer",
    )
    original = json.loads(baseline)
    controls = [
        row["huber"]["score"]
        for i, row in enumerate(original["nulls"])
        if row["available"] and i not in original["held"]
    ]
    require(len(controls) == 41, "missing detector controls")
    calibration = calibrate(prior["plants"])
    sys.path.insert(0, str(mp.EVIDENCE))
    historical = campaign(root, prior, controls, calibration, diagnostic=True)
    bright = historical["strata"][1]
    require(
        (bright["detected"], bright["valid"], bright["old_covered"]) == (64, 53, 45), "changed historical denominator"
    )
    validation = campaign(root, prior, controls, calibration, diagnostic=False)
    return {
        "protocol_sha256": hashlib.sha256(protocol).hexdigest(),
        "transfer_sha256": digest,
        "velocity_unit": "pixel/day",
        "old_multiplier": prior["multipliers"]["velocity"],
        "calibration": calibration,
        "historical": historical,
        "validation": validation,
        "follow_up": None,
        "orbit": None,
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
