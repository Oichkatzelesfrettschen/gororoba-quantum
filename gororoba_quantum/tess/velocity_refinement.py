"""Compare solver effort and temporal whitening at fixed TESS detections.

The held population uses new detector patches. Historical cases were selected
by earlier failures and only diagnose mechanisms. A separate site with
effectively zero flux illustrates loss of trajectory information.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import sys
import time
from itertools import product
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

import parallel

from . import moving_plants as mp
from . import pixel_localization as px
from . import position_transfer as pt
from . import velocity_coverage as vc
from .field_reader import require

PROTOCOL = px.PROTOCOL.with_name("velocity_refinement_protocol.json")
SITES = tuple(product((265, 645, 1100, 1490, 1850), (395, 875, 1325, 1805)))
RHO = 0.95


def whiten(values, rho, *, centered=False):
    """Apply the AR(1) innovations matrix and profile the transformed nuisance levels."""
    require(0 <= rho < 1, "nonstationary noise model")
    if rho == 0:
        return values if centered else px.profile(values)
    initial = np.sqrt(1 - rho**2)
    residual = np.empty_like(values, dtype=float)
    residual[0] = initial * values[0]
    residual[1:] = values[1:] - rho * values[:-1]
    constant = np.full(len(values), 1 - rho, dtype=float)
    constant[0] = initial
    constant /= np.linalg.norm(constant)
    mean = np.einsum("i,i...->...", constant, residual)
    residual -= constant.reshape((-1,) + (1,) * (residual.ndim - 1)) * mean
    if not centered:
        residual -= residual.mean(axis=1, keepdims=True)
    return residual


def patch(frames, seed):
    x0, y0 = np.floor(seed.min(axis=0)).astype(int) - 9
    x1, y1 = np.ceil(seed.max(axis=0)).astype(int) + 10
    require(0 <= x0 < x1 <= frames.shape[2] and 0 <= y0 < y1 <= frames.shape[1], "incomplete native rectangle")
    values = frames[:, y0:y1, x0:x1].reshape(len(seed), -1)
    require(np.isfinite(values).all(), "missing native measurements")
    return values, np.arange(x0, x1) - seed[:, 0, None], np.arange(y0, y1) - seed[:, 1, None]


def profiled_jacobian(theta, x, y, dt, rho):
    """Center contiguous derivative planes, then return the solver's original row layout."""
    require(0 <= rho < 1, "nonstationary noise model")
    dx, dy, vx, vy, flux, sigma = theta
    rx = x - (dx + vx * dt)[:, None]
    ry = y - (dy + vy * dt)[:, None]
    wx = px.kernel_axis(rx, sigma)
    wy = px.kernel_axis(ry, sigma)
    cols = np.empty((6, len(dt), y.shape[1], x.shape[1]))
    gx, gy, gvx, gvy, psf, gs = cols
    work = np.empty_like(psf)
    np.multiply(wy[:, :, None], wx[:, None, :], out=psf)
    np.multiply(flux, psf, out=work)

    def center(delta, weights):
        return delta - (weights * delta).sum(axis=1, keepdims=True)

    np.multiply(work, center(rx, wx)[:, None, :], out=gx)
    np.multiply(work, center(ry, wy)[:, :, None], out=gy)
    gx /= sigma**2
    gy /= sigma**2
    np.multiply(gx, dt[:, None, None], out=gvx)
    np.multiply(gy, dt[:, None, None], out=gvy)
    np.add(center(rx**2, wx)[:, None, :], center(ry**2, wy)[:, :, None], out=gs)
    gs *= work
    gs /= sigma**3
    if rho:
        initial = np.sqrt(1 - rho**2)
        constant = np.full(len(dt), 1 - rho, dtype=float)
        constant[0] = initial
        constant /= np.linalg.norm(constant)
    work = work.reshape(len(dt), -1)
    for col in cols.reshape(6, len(dt), -1):
        col -= col.mean(axis=0, keepdims=True)
        col -= col.mean(axis=1, keepdims=True)
        if rho:
            np.multiply(rho, col[:-1], out=work[1:])
            col[1:] -= work[1:]
            col[0] *= initial
            mean = np.einsum("i,i...->...", constant, col)
            np.multiply(constant[:, None], mean, out=work)
            col -= work
    mat = cols.reshape(6, -1).T
    return mat.copy(order="C")


def fit_native(frames, seed, dt, rho, budget):
    values, x, y = patch(frames, seed)
    data = whiten(values, rho)

    def residual(theta):
        return (whiten(px.source_model(theta, x, y, dt), rho) - data).ravel()

    def jacobian(theta):
        if rho == 0:
            return px.source_model(theta, x, y, dt, derivative=True)
        return profiled_jacobian(theta, x, y, dt, rho)

    initial = np.array([0.0, 0.0, 0.0, 0.0, 1.0, 0.9])
    template = whiten(px.source_model(initial, x, y, dt), rho)
    power = float(np.sum(template**2))
    require(power > 0, "source absorbed by nuisance background")
    initial[4] = max(0.0, float(np.sum(template * data)) / power)
    fit = least_squares(residual, initial, jac=jacobian, bounds=(px.LOWER, px.UPPER), max_nfev=budget)
    active = (fit.active_mask != 0) | (fit.x <= px.LOWER + 1e-7) | (fit.x >= px.UPPER - 1e-7)
    dof = (len(dt) - 1) * (values.shape[1] - 1) - len(initial)
    stats = px.curvature(fit.jac, 2 * fit.cost, dof, interior=fit.success and not active.any())
    return {
        "parameters": fit.x.tolist(),
        "status": int(fit.status),
        "evaluations": fit.nfev,
        "active_bounds": active.tolist(),
        **stats,
    }


def result(fit, seed, source, dt, limits):
    record = {k: fit[k] for k in ("valid", "status", "evaluations", "parameters", "rank", "condition", "active_bounds")}
    if fit["valid"]:
        theta = np.asarray(fit["parameters"])
        delta = seed + theta[:2] + dt[:, None] * theta[2:4] - source
        error = float(np.linalg.norm(vc.velocity(delta, dt[-1] - dt[0])))
        scale = pt.radial_scales(fit)["velocity"]
        record.update(
            error=error,
            long_axis=scale,
            within=error <= limits["common"],
            earlier_radius=scale * limits["earlier"],
            site_radius=scale * limits["site"],
        )
    return record


def flux_components(background, frames, seed, source, dt, row):
    """Project background and added source into the same trial flux coordinate."""
    old = np.array(row["joint"]["parameters"])
    target = seed + old[:2] + dt[:, None] * old[2:4]
    background_pixels, x, y = patch(background, seed)
    difference = patch(frames, seed)[0] - background_pixels
    estimates = {}
    for name, path, sigma in (("seed", seed, 0.9), ("injected", source, row["sigma_px"]), ("terminal", target, old[5])):
        shift = path - seed
        model = px.source_model(
            np.array([0.0, 0.0, 0.0, 0.0, 1.0, sigma]), x - shift[:, 0, None], y - shift[:, 1, None], dt
        )
        estimates[name] = {}
        for label, rho in (("independent", 0.0), ("whitened", RHO)):
            kernel = whiten(model, rho)
            power = float(np.sum(kernel**2))
            bg = float(np.sum(kernel * whiten(background_pixels, rho)) / power)
            signal = float(np.sum(kernel * whiten(difference, rho)) / power)
            estimates[name][label] = {"background": bg, "signal": signal, "unconstrained_flux": bg + signal}
    return {"rank": row["joint"]["rank"], "fitted_flux": float(old[4]), "estimates": estimates}


def _site(task):
    kind, i, cube, times, labels, dt, original, bank, sources, controls, limits, history = task
    mask = ~np.isfinite(cube)
    binned = bank[:, : len(times)]
    native = bank[:, len(times) :]
    null = px.detect(cube, times, binned)[0]
    zero = pt.plant(original, sources[0, :-1] + pt.PHASES[0], 0.0, pt.WIDTHS[0])
    baseline = px.combine(zero, labels, mask)
    require(
        np.array_equal(baseline, cube, equal_nan=True) and px.detect(baseline, times, binned)[0] == null,
        "zero flux changed detection",
    )
    rows = []
    for truth, sigma in product(range(len(pt.MOTIONS)), pt.WIDTHS):
        if kind != "fresh" and (truth, sigma) not in history:
            continue
        old = history.get((truth, sigma))
        injected = sources[truth] + pt.PHASES[truth]
        frames = pt.plant(original, injected[:-1], vc.BRIGHT, sigma)
        row, matched = px.detect(px.combine(frames, labels, mask), times, binned)
        outcome = px.classify(row, null, controls)
        item = {"site": i, "truth": truth, "sigma_px": sigma, "outcome": outcome}
        rows.append(item)
        if old is not None:
            require(outcome == "detected", "historical decision changed")
        if outcome != "detected":
            continue
        f, w, tracks = matched
        raw = px.peak(f, w, tracks)[0]
        live = np.flatnonzero(np.isin(labels, row["bins"]))
        seed = native[raw["motion"], live] + raw["offset"]
        observed = frames[live]
        source = injected[live]
        t = dt[live]
        error = float(np.linalg.norm(vc.velocity(seed - source, t[-1] - t[0])))
        item.update(
            motion=raw["motion"],
            offset=raw["offset"],
            raw={"valid": True, "error": error, "within": error <= limits["common"]},
        )
        if kind == "boundary":
            require(
                raw["motion"] == old["raw"]["motion"] and raw["offset"] == old["raw"]["offset"], "changed boundary seed"
            )
            item["boundary"] = flux_components(original[live], observed, seed, source, t, old)
            continue
        independent = px.joint_fit(observed, seed, t)
        item["independent"] = result(independent, seed, source, t, limits)
        if kind == "historical":
            require(abs(error - old["raw_error_px_day"]) < 1e-10, "changed historical seed error")
            require(
                independent["valid"] == old["valid"] and independent["status"] == old["status"],
                "changed historical termination",
            )
            flux = independent["parameters"][4]
            if old.get("audit_terminal") and not old["valid"]:
                item["terminal_flux_delta"] = flux - old["fitted_flux"]
            else:
                require(np.isclose(flux, old["fitted_flux"], rtol=1e-10, atol=1e-10), "changed historical fit")
            if old["valid"]:
                require(abs(old["error_px_day"] - item["independent"]["error"]) < 1e-10, "changed historical error")
            item["selected"] = "miss" if old["valid"] else "limit"
            item["extended"] = result(fit_native(observed, seed, t, 0.0, 120), seed, source, t, limits)
        item["whitened"] = result(fit_native(observed, seed, t, RHO, 40), seed, source, t, limits)
        item["fallback"] = "whitened" if item["whitened"]["valid"] else "raw"
    print(f"{kind} site {i} complete, worker CPU {time.process_time():.2f}s", file=sys.stderr, flush=True)
    return null, rows


def summary(rows, *, diagnostic=False):
    detected = [r for r in rows if r["outcome"] == "detected"]
    methods = ["raw", "independent", "whitened", "fallback"]
    if diagnostic:
        methods.append("extended")
    common = [r for r in detected if r["independent"]["valid"] and r["whitened"]["valid"]]
    sites = {r["site"] for r in detected}
    totals = {}
    for key in methods:
        fits = [r[r["fallback"] if key == "fallback" else key] for r in detected]
        valid = [fit for fit in fits if fit["valid"]]
        missed = {r["site"] for r, f in zip(detected, fits, strict=True) if not f.get("within", False)}
        totals[key] = {
            "valid": len(valid),
            "within": sum(f["within"] for f in valid),
            "all_detected_within_sites": len(sites - missed),
            "median_error": vc.median([f["error"] for f in valid]),
        }
        if key in ("raw", "independent", "whitened"):
            totals[key]["median_paired_error"] = vc.median([r[key]["error"] for r in common])
        if key not in ("raw", "fallback"):
            for name in ("earlier_radius", "site_radius"):
                totals[key][name] = {
                    "covered": sum(f["error"] <= f[name] for f in valid),
                    "median": vc.median([f[name] for f in valid]),
                }
    return {
        "scheduled": len(rows),
        "detected": len(detected),
        "sites_with_detections": len(sites),
        "paired": len(common),
        "methods": totals,
    }


def prepare(root, *, audit_terminal=False):
    protocol = PROTOCOL.read_bytes()
    raw = vc.PROTOCOL.with_name("velocity_coverage.json").read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    require(digest == json.loads(protocol)["coverage_sha256"], "changed coverage record")
    prior = json.loads(raw)
    transfer = pt.PROTOCOL.with_name("position_transfer.json").read_bytes()
    require(hashlib.sha256(transfer).hexdigest() == prior["transfer_sha256"], "changed prior transfer")
    first = json.loads(transfer)
    baseline = px.PROTOCOL.with_name("pixel_localization.json").read_bytes()
    require(hashlib.sha256(baseline).hexdigest() == first["baseline_sha256"], "changed control calibration")
    require(
        hashlib.sha256((root / "stage2/19/tess-vectors.json").read_bytes()).hexdigest() == first["vectors_sha256"],
        "changed vectors",
    )
    initial = json.loads(baseline)
    controls = [
        r["huber"]["score"] for i, r in enumerate(initial["nulls"]) if r["available"] and i not in initial["held"]
    ]
    require(len(controls) == 41, "missing controls")
    limits = {
        "common": prior["calibration"]["raw"]["radius_factor"],
        "earlier": prior["old_multiplier"],
        "site": prior["calibration"]["joint"]["radius_factor"],
    }
    selected = {}
    for row in prior["validation"]["plants"]:
        if row["flux_e_s"] == vc.BRIGHT and row["outcome"] == "detected" and not row.get("covered", False):
            row["audit_terminal"] = audit_terminal
            selected.setdefault(row["site"], {})[(row["truth"], row["sigma_px"])] = row
    require(sum(map(len, selected.values())) == 22, "changed historical subset")
    boundary = {
        (r["truth"], r["sigma_px"]): r for r in first["plants"] if r["site"] == 18 and r["flux_e_s"] == vc.BRIGHT
    }
    entries = [("historical", i, vc.SITES[i], v) for i, v in sorted(selected.items())]
    entries.append(("boundary", 18, pt.SITES[18], boundary))
    entries.extend(("fresh", i, center, {}) for i, center in enumerate(SITES))
    centers = tuple(x[2] for x in entries)
    times, cubes, wcs, inputs, epochs, frames = mp.read_pixels(root, sites=centers, retain=tuple(range(len(centers))))
    require(inputs["wcs_sha256"] == first["inputs"]["wcs_sha256"], "changed WCS")
    require(hashlib.sha256(epochs.astype("<f8").tobytes()).hexdigest() == first["epochs_sha256"], "changed times")
    labels = np.repeat(np.arange(len(times)), [b["count"] for b in inputs["bins"]])
    t0 = (times[0] + times[-1]) / 2
    all_times = np.r_[times, epochs, t0]
    native = slice(len(times), None)
    dt = all_times[native] - t0
    sys.path.insert(0, str(mp.EVIDENCE))
    search = importlib.import_module("blind_search_s19")
    xyz = search.tess_positions(root / "stage2", 19, all_times)
    jobs = []
    for j, (kind, i, center, history) in enumerate(entries):
        bank = px.project(center, wcs, all_times, xyz, px.BANK)
        sources = px.project(center, wcs, all_times[native], xyz[native], pt.MOTIONS)
        jobs.append((kind, i, cubes[j], times, labels, dt, frames[j], bank, sources, controls, limits, history))
    amendment = PROTOCOL.with_name("velocity_refinement_site18.json").read_bytes()
    info = {
        "protocol_sha256": hashlib.sha256(protocol).hexdigest(),
        "coverage_sha256": digest,
        "site18_note_sha256": hashlib.sha256(amendment).hexdigest(),
        "inputs": inputs,
        "centers_in_input_order": centers,
        "sites": SITES,
        "radius_or_multiplier": limits,
        "rho": RHO,
        "velocity_unit": "pixel/day",
    }
    if audit_terminal:
        info["audit_invalid_terminal_flux"] = True
    return jobs, info, controls


def replay(jobs, info, controls):
    print("Comparing temporal weighting and solver limits", file=sys.stderr, flush=True)
    results = parallel.ordered_map(_site, jobs, min_items=2)
    historical = []
    fresh = []
    boundary = []
    nulls = []
    for job, (null, rows) in zip(jobs, results, strict=True):
        kind = job[0]
        if kind == "fresh":
            fresh.extend(rows)
            nulls.append(null)
        elif kind == "historical":
            historical.extend(rows)
        else:
            boundary.extend(rows)
    require(len(historical) == 22 and len(boundary) == 4, "incomplete diagnostic")
    schedule = list(product(range(len(SITES)), range(len(pt.MOTIONS)), pt.WIDTHS))
    require([(r["site"], r["truth"], r["sigma_px"]) for r in fresh] == schedule, "incomplete transfer")
    usable = [i for i, r in enumerate(nulls) if r["available"]]
    report = {
        **info,
        "diagnostic": {
            key: summary([r for r in historical if r["selected"] == key], diagnostic=True) for key in ("limit", "miss")
        },
        "historical": historical,
        "boundary": boundary,
        "nulls": nulls,
        "available_sites": usable,
        "alarms": [i for i in usable if mp.tail(nulls[i]["huber"]["score"], controls) <= 0.05],
        "zero_flux_equal": list(range(len(SITES))),
        "validation": summary(fresh),
        "by_width": [
            {"sigma_px": width, **summary([r for r in fresh if r["sigma_px"] == width])} for width in pt.WIDTHS
        ],
        "plants": fresh,
        "follow_up": None,
        "orbit": None,
    }
    return (json.dumps(report, allow_nan=False, indent=1) + "\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--verify-twice", action="store_true")
    parser.add_argument("--audit-terminal", action="store_true", help="retain invalid solver endpoints as diagnostics")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    args = parser.parse_args()
    inputs = prepare(args.data, audit_terminal=args.audit_terminal)
    payload = replay(*inputs)
    if args.verify_twice:
        require(payload == replay(*inputs), "repeat on retained exposure arrays differs")
    if args.check:
        require(args.check.read_bytes() == payload, "replay differs")
    else:
        with args.out.open("xb") as out:
            out.write(payload)


if __name__ == "__main__":
    main()
