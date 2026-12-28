"""Test detector-based routing and fixed covariance scales on separate Sector 19 sites."""

from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import math
import sys
from itertools import product
from pathlib import Path

import numpy as np

import parallel

from . import moving_plants as mp
from . import pixel_localization as px
from .field_reader import require

PROTOCOL = px.PROTOCOL.with_name("position_transfer_protocol.json")
SITES = tuple(product((210, 630, 850, 1570, 1910), (290, 770, 1250, 1730)))
MOTIONS = ((35, 0.18, -0.31), (58, -0.18, 0.31))
PHASES = ((0.31, -0.19), (-0.14, 0.43))
WIDTHS = (0.8, 1.0)
TARGETS = (("position", "reference_error_px", 0), ("velocity", "velocity_error_px_day", 2))


def radial_scales(fit):
    """Use the long axis of the covariance ellipse for each separate two-vector."""
    require(fit["valid"], "invalid fit cannot calibrate uncertainty")
    cov = np.array(fit["covariance"])
    require(cov.shape == (6, 6) and np.isfinite(cov).all() and np.allclose(cov, cov.T), "invalid covariance")
    require(np.linalg.eigvalsh(cov)[0] > 0, "singular covariance")
    return {name: float(np.sqrt(np.linalg.eigvalsh(cov[i : i + 2, i : i + 2])[-1])) for name, _, i in TARGETS}


def calibrate(rows):
    bright = [r for r in rows if r["flux_e_s"] == 29.12 and r["outcome"] == "detected"]
    require(len(bright) == 80 and len({r["site"] for r in bright}) == 5, "unexpected calibration sample")
    scores = {name: [] for name, _, _ in TARGETS}
    for row in bright:
        fit = row["joint"]
        scales = radial_scales(fit)
        for name, key, _ in TARGETS:
            value = fit[key] / scales[name]
            require(math.isfinite(value) and value >= 0, "invalid radial error")
            scores[name].append(value)
    rank = math.ceil((len(bright) + 1) * 0.95)
    return {name: sorted(values)[rank - 1] for name, values in scores.items()}


def transferred_intervals(fit, errors, multipliers):
    scales = radial_scales(fit)
    circles = {}
    for name, key, i in TARGETS:
        cov = np.asarray(fit["covariance"])[i : i + 2, i : i + 2]
        delta = errors[name]
        radius = scales[name] * multipliers[name]
        circles[name] = {
            "radius": radius,
            "scaled_circle": fit[key] <= radius,
            "nominal_circle": bool(fit[key] <= scales[name] * np.sqrt(px.RADIUS2_95)),
            "nominal_ellipse": bool(delta @ np.linalg.solve(cov, delta) <= px.RADIUS2_95),
        }
    return circles


def plant(frames, path, flux, sigma):
    """Add flux to each calibrated exposure before any rejection or binning."""
    require(path.shape == (len(frames), 2) and np.isfinite(path).all(), "invalid plant coordinates")
    require(np.isfinite(flux) and flux >= 0 and np.isfinite(sigma) and sigma > 0, "invalid source parameters")
    margin = mp.APERTURE_HALF
    centers = np.rint(path).astype(int)
    require(np.all(centers >= margin) and np.all(centers + margin < frames.shape[1:][::-1]), "truncated source")
    offsets = np.arange(-margin, margin + 1)
    x = centers[:, 0, None, None] + offsets
    y = centers[:, 1, None, None] + offsets[:, None]
    r2 = (x - path[:, 0, None, None]) ** 2 + (y - path[:, 1, None, None]) ** 2
    profile = np.exp(-r2 / (2 * sigma**2))
    planted = frames.copy()
    planted[np.arange(len(frames))[:, None, None], y, x] += flux * profile / profile.sum((1, 2), keepdims=True)
    return planted


def routes(fully_clipped):
    require(0 <= fully_clipped <= len(px.BANK) * len(mp.OFFSETS), "invalid fully clipped count")
    return {
        "huber": "huber",
        "raw": "raw",
        "joint": "joint",
        "routed_raw": "raw" if fully_clipped else "huber",
        "routed_joint": "joint" if fully_clipped else "huber",
    }


def evaluate(row, matched, frames, tracks, dt, labels, injected, multipliers):
    """Freeze all choices before comparing positions with the known injection."""
    choices = routes(row["fully_clipped_paths"])
    selected = np.flatnonzero(np.isin(labels, row["bins"]))
    index = np.r_[selected, len(labels)]
    fits, paths = px.localize(row["huber"], matched, frames[selected], tracks[:, index], dt[index])
    days = dt[selected[-1]] - dt[selected[0]]
    for name, path in paths.items():
        fits[name].update(px.errors(path, injected[index], days))
    if fits["joint"]["valid"]:
        delta = paths["joint"] - injected[index]
        errors = {"position": delta[-1], "velocity": (delta[-2] - delta[0]) / days}
        fits["joint"]["intervals"] = transferred_intervals(fits["joint"], errors, multipliers)
    row.update(fits)
    row["routes"] = choices


def _site(task):
    i, cube, times, labels, dt, original, bank, sources, controls, multipliers = task
    mask = ~np.isfinite(cube)
    binned = bank[:, : len(times)]
    tracks = bank[:, len(times) :]
    null = px.detect(cube, times, binned)[0]
    zero = plant(original, sources[0, :-1] + PHASES[0], 0.0, WIDTHS[0])
    baseline = px.combine(zero, labels, mask)
    require(np.array_equal(baseline, cube, equal_nan=True), "zero flux changed pixels")
    require(px.detect(baseline, times, binned)[0] == null, "zero flux changed detection")
    rows = []
    for truth, flux, sigma in product(range(len(sources)), px.FLUXES, WIDTHS):
        injected = sources[truth] + PHASES[truth]
        frames = plant(original, injected[:-1], flux, sigma)
        row, matched = px.detect(px.combine(frames, labels, mask), times, binned)
        outcome = px.classify(row, null, controls)
        if outcome == "detected":
            evaluate(row, matched, frames, tracks, dt, labels, injected, multipliers)
        rows.append({"site": i, "truth": truth, "flux_e_s": flux, "sigma_px": sigma, "outcome": outcome, **row})
    return null, rows


def summarize(rows):
    detections = [r for r in rows if r["outcome"] == "detected"]
    valid = [r["joint"] for r in detections if r["joint"]["valid"]]
    stages = {}
    for method in routes(0):
        fits = [r[r["routes"][method]] for r in detections]
        usable = [f for f in fits if f.get("valid", True)]
        stages[method] = {
            "valid": len(usable),
            "localized": sum(f["localized"] for f in usable),
            "trajectory": sum(f["trajectory"] for f in usable),
        }
    intervals = {}
    for name, _, _ in TARGETS:
        records = [fit["intervals"][name] for fit in valid]
        intervals[name] = {
            "nominal_ellipse": sum(f["nominal_ellipse"] for f in records),
            "nominal_circle": sum(f["nominal_circle"] for f in records),
            "scaled_circle": sum(f["scaled_circle"] for f in records),
            "median_radius": float(np.median([f["radius"] for f in records])) if records else None,
        }
    return {
        "scheduled": len(rows),
        "unavailable": sum(r["outcome"] == "unavailable" for r in rows),
        "alarm_veto": sum(r["outcome"] == "unplanted_alarm" for r in rows),
        "below_threshold": sum(r["outcome"] == "below_threshold" for r in rows),
        "detected": len(detections),
        "switched": sum(r["fully_clipped_paths"] > 0 for r in detections),
        "fits": stages,
        "intervals_on_valid_joint": intervals,
        "follow_up": None,
        "orbit": None,
    }


def run(root):
    protocol = PROTOCOL.read_bytes()
    raw = px.PROTOCOL.with_name("pixel_localization.json").read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    require(digest == json.loads(protocol)["baseline_sha256"], "changed calibration experiment")
    previous = json.loads(raw)
    vectors = hashlib.sha256((root / "stage2/19/tess-vectors.json").read_bytes()).hexdigest()
    require(vectors == previous["vectors_sha256"], "changed observer table")
    multipliers = calibrate(previous["plants"])
    controls = [
        row["huber"]["score"]
        for i, row in enumerate(previous["nulls"])
        if row["available"] and i not in previous["held"]
    ]
    require(len(controls) == 41 and sorted(controls)[-2] == 4.141934169776039, "changed detection calibration")
    sites = tuple(range(len(SITES)))
    times, cubes, wcs, inputs, epochs, frames = mp.read_pixels(root, sites=SITES, retain=sites)
    labels = np.repeat(np.arange(len(times)), [b["count"] for b in inputs["bins"]])
    require(
        hashlib.sha256(epochs.astype("<f8").tobytes()).hexdigest() == previous["epochs_sha256"],
        "changed exposure times",
    )
    require(inputs["wcs_sha256"] == previous["inputs"]["wcs_sha256"], "changed WCS")
    t0 = (times[0] + times[-1]) / 2
    all_times = np.r_[times, epochs, t0]
    sys.path.insert(0, str(mp.EVIDENCE))
    search_s19 = importlib.import_module("blind_search_s19")
    xyz = search_s19.tess_positions(root / "stage2", 19, all_times)
    native = slice(len(times), None)
    jobs = []
    for i in sites:
        bank = px.project(SITES[i], wcs, all_times, xyz, px.BANK)
        sources = px.project(SITES[i], wcs, all_times[native], xyz[native], MOTIONS)
        jobs.append(
            (i, cubes[i], times, labels, all_times[native] - t0, frames[i], bank, sources, controls, multipliers)
        )
    print("Searching transfer sites and planted copies", file=sys.stderr, flush=True)
    results = parallel.ordered_map(_site, jobs, min_items=2)
    nulls = [r[0] for r in results]
    rows = [r for _, group in results for r in group]
    schedule = list(product(sites, range(len(MOTIONS)), px.FLUXES, WIDTHS))
    require([(r["site"], r["truth"], r["flux_e_s"], r["sigma_px"]) for r in rows] == schedule, "changed schedule")
    usable = [i for i in sites if nulls[i]["available"]]
    alarms = [i for i in usable if mp.tail(nulls[i]["huber"]["score"], controls) <= 0.05]
    return {
        "protocol_sha256": hashlib.sha256(protocol).hexdigest(),
        "baseline_sha256": digest,
        "vectors_sha256": vectors,
        "inputs": inputs,
        "parameter_order": px.PARAMETERS,
        "epochs_sha256": previous["epochs_sha256"],
        "sites": SITES,
        "motions": MOTIONS,
        "phase_by_motion": PHASES,
        "multipliers": multipliers,
        "control_count": len(controls),
        "available_sites": usable,
        "alarms": alarms,
        "zero_flux_equal": sites,
        "strata": [
            {
                "flux_e_s": flux,
                "sigma_px": sigma,
                **summarize([r for r in rows if r["flux_e_s"] == flux and (sigma is None or r["sigma_px"] == sigma)]),
            }
            for flux, sigma in product(px.FLUXES, (None, *WIDTHS))
        ],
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
