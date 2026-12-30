"""Measure recovery before binning on disjoint patches of one Sector 19 detector."""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import sys
from functools import partial
from pathlib import Path

import numpy as np
from scipy.ndimage import correlate
from scipy.optimize import least_squares

import parallel

from . import guarded_velocity as gv
from . import moving_plants as mp
from . import phase_transfer as ph
from . import pixel_localization as px
from . import position_transfer as pt
from . import velocity_coverage as vc
from . import velocity_refinement as vr
from .field_reader import require

LIMIT = 0.5568412831362575
FLUX = (3.64, 7.28, 14.56, 29.12)
MOTIONS = tuple(itertools.product((35, 46, 58), (-0.18, 0.18), (-0.31, 0.31)))
DELTA = np.array([1, 1, 1.5, 1.5, 0, 0])


def intervals(labels, n):
    """Use contiguous bins only when every requested label occurs in order."""
    require(
        labels.ndim == 1
        and len(labels)
        and n > 0
        and labels[0] == 0
        and labels[-1] == n - 1
        and np.isin(np.diff(labels), (0, 1)).all(),
        "bin order",
    )
    edges = np.searchsorted(labels, np.arange(n + 1))
    return tuple(slice(a, b) for a, b in zip(edges[:-1], edges[1:], strict=True))


def combine(frames, spans, mask):
    require(len(spans) == len(mask) and spans[-1].stop == len(frames), "exposure count")
    return np.where(mask, np.nan, np.stack([frames[s].mean(axis=0) for s in spans]))


def disjoint(a, b):
    return abs(a[0] - b[0]) > 2 * mp.HALF or abs(a[1] - b[1]) > 2 * (mp.HALF + mp.BLEED_HALF)


def sites():
    old = mp.SITES + px.SITES + pt.SITES + vc.SITES + vr.SITES + gv.HELD + gv.GUARDED + ph.centers()
    free = np.ones((1940, 1940), dtype=bool)

    def reserve(x, y):
        free[max(y - 60 - 70, 0) : max(y - 60 + 71, 0), max(x - 100 - 56, 0) : max(x - 100 + 57, 0)] = False

    for x, y in old:
        reserve(x, y)
    chosen = []
    for j, row in enumerate(free):
        while row.any():
            x, y = int(row.argmax()) + 100, j + 60
            chosen.append((x, y))
            reserve(x, y)
    choices = tuple(chosen)
    require(all(disjoint(p, q) for p in choices for q in old), "prior overlap")
    require(len(choices) == 380, "positions")
    require(all(disjoint(p, q) for i, p in enumerate(choices) for q in choices[:i]), "overlap")
    order = np.linspace(0, len(choices) - 1, 64).round().astype(int)
    test = tuple(choices[k] for k in order)
    return test, tuple(x for x in choices if x not in test)


def refine(cube, seed, t, *, wings=False):
    """Remove shared sky, then static pixels. Weight pixels by temporal scatter."""
    require(
        cube.ndim == 3
        and len(t) >= 2
        and t.shape == (len(cube),)
        and seed.shape == (len(t), 2)
        and np.all(np.diff(t) > 0)
        and np.isfinite(t).all()
        and np.isfinite(seed).all(),
        "fit geometry",
    )
    good = np.isfinite(cube).all(axis=0)
    data = np.where(good, cube, 0.0)
    data -= data.mean(axis=0)
    # Detector row/column changes share pixels beyond the moving source.
    for axis in (1, 2):
        data -= np.median(data, axis=axis, keepdims=True)
    if not good.any():
        return None
    level = np.median(data, axis=0)
    data -= level
    scatter = np.median(np.abs(data), axis=0) * 1.4826
    scale = np.maximum(scatter, np.median(scatter[good]))
    good &= scale > 0
    y, x = np.nonzero(good)
    if not len(x):
        return None
    near = ((x - seed[:, 0, None]) ** 2 + (y - seed[:, 1, None]) ** 2).min(axis=0) <= 7**2
    x, y = x[near], y[near]
    if not len(x):
        return None
    obs = data[:, y, x]
    inv = 1 / scale[y, x]
    rx, ry = x - seed[:, 0, None], y - seed[:, 1, None]

    def model(par, grad=False):
        dx, dy, vx, vy, flux, width = par
        u = (rx - dx - vx * t[:, None]) / width
        v = (ry - dy - vy * t[:, None]) / width
        s = u * u + v * v
        g = np.exp(-0.5 * s) / (2 * np.pi * width**2)
        if wings:
            # The outer Gaussian has twice the scale and one quarter the central density.
            outer = 0.3 * np.exp(-0.125 * s) / (8 * np.pi * width**2)
            g = 0.7 * g + outer
        p = flux * g
        if grad:
            slope = flux * (g - 0.75 * outer) if wings else p
            a, b = u * slope / width, v * slope / width
            dw = (s * slope - 2 * p) / width if wings else (s - 2) * p / width
            return np.column_stack([(q * inv).ravel() for q in (a, b, a * t[:, None], b * t[:, None], g, dw)])
        return ((p - obs) * inv).ravel()

    start = np.array([0.0, 0.0, 0.0, 0.0, 1.0, 0.9])
    g = model(start, True)[:, 4]
    if not g @ g > 0:
        return None
    start[4] = max(1.0, float(g @ (obs * inv).ravel() / (g @ g)))
    fit = least_squares(
        model,
        start,
        jac=lambda p: model(p, True),
        bounds=(px.LOWER - DELTA, px.UPPER + DELTA),
        loss="soft_l1",
        f_scale=2.0,
        max_nfev=40,
    )
    if not fit.success or fit.active_mask.any():
        return None
    return fit.x.tolist()


def footprint_support(cube, t, bank):
    """Require half the squared profile at every translation, without the surrounding median box."""
    sky, var = mp.blind.clean_cube(cube, t, t_max_days=3.0, min_side_samples=4, variance_floor=0.1)
    good = np.isfinite(sky) & np.isfinite(var)
    axis = np.arange(-mp.APERTURE_HALF, mp.APERTURE_HALF + 1)
    k = np.exp(-(axis[:, None] ** 2 + axis**2) / (2 * mp.SIGMA**2))
    k /= k.sum()
    frac = correlate(good.astype(float), (k * k / (k * k).sum())[None], mode="constant")
    centers = np.rint(bank).astype(int)[:, None] + mp.OFFSETS[:, None, :]
    require(np.all((centers >= mp.APERTURE_HALF) & (centers + mp.APERTURE_HALF < sky.shape[1:][::-1])), "edge")
    coverage = frac[np.arange(len(t)), centers[..., 1], centers[..., 0]].min(axis=(0, 1))
    bins = np.flatnonzero(coverage >= 0.5).tolist()
    return sky, var, k, bins


def footprint(cube, t, bank):
    sky, var, k, bins = footprint_support(cube, t, bank)
    if len(bins) < 12:
        return None
    a = sky[bins]
    for plane in a:
        live = np.isfinite(plane).any(axis=0)
        plane[:, live] -= np.nanmedian(plane[:, live], axis=0, keepdims=True)
    f, w = mp.blind.matched_filter(a, var[bins], k)
    return gv.peaks((bins, f, w, bank[:, bins]))


def load(root, sites, motions=pt.MOTIONS):
    times, cubes, wcs, inputs, epochs, frames = mp.read_pixels(root, sites=sites, retain=tuple(range(len(sites))))
    labels = np.repeat(np.arange(len(times)), [b["count"] for b in inputs["bins"]])
    ref = (times[0] + times[-1]) / 2
    ts = np.r_[times, epochs, ref]
    xyz = gv.load_search().tess_positions(root / "stage2", 19, ts)
    start = len(times)
    for i, center in enumerate(sites):
        bank = px.project(center, wcs, ts, xyz, px.BANK)
        sources = px.project(center, wcs, ts[start:], xyz[start:], motions)
        yield (i, frames[i], ~np.isfinite(cubes[i]), bank, sources, labels, times - ref, ts[start:] - ref), inputs


def calibrate(root):
    record = json.loads(
        gv.frozen("pixel_localization.json", "19aceeefacf1ebb7d569d7d0e2e76a87cc0e516454bedf1f0b3922d6313bf06a")
    )
    vectors = root / "stage2/19/tess-vectors.json"
    require(hashlib.sha256(vectors.read_bytes()).hexdigest() == record["vectors_sha256"], "ephemeris")
    _, images, _, meta = mp.read_pixels(root, sites=px.SITES)
    require(meta == record["inputs"], "changed calibration")
    ids = [i for i, r in enumerate(record["nulls"]) if r["available"] and i not in px.HELD]
    require(len(ids) == 41, "controls")
    return [record["nulls"][i]["huber"]["score"] for i in ids], images[ids]


def control_score(image, *, detector, mask, t, tracks, bins):
    row = detector(np.where(mask, np.nan, image), t, tracks)
    if row is None or row["bins"] != bins:
        return None
    return row["huber"]["score"]


def trial(job, *, controls, images, kind):
    i, frames, mask, bank, sources, labels, t, dt = job
    n = len(t)
    spans = intervals(labels, n)
    blank = combine(frames, spans, mask)
    detector = gv.detect
    null = detector(blank, t, bank[:, :n])
    expanded = null is None and kind not in ("population", "development")
    if expanded:
        detector = footprint
        null = detector(blank, t, bank[:, :n])
    rec = dict(site=i, status="unavailable", expanded=expanded, rows=[])
    if null is None:
        return rec
    bins = null["bins"]
    pooled = False
    if not expanded and bins == list(gv.POOLED_BINS):
        original = px.detect(blank, t, bank[:, :n])[0]
        pooled = original["available"] and original["bins"] == bins
    if not pooled:
        score = partial(control_score, detector=detector, mask=mask, t=t, tracks=bank[:, :n], bins=bins)
        controls = parallel.ordered_map(score, images, min_items=2)
        if None in controls:
            rec["status"] = "calibration_support"
            return rec
    p = mp.tail(null["huber"]["score"], controls)
    rec.update(blank=p, bins=bins, controls=controls, null=null["huber"], status="alarm" if p <= 0.05 else "clear")
    if kind == "blanks" or p <= 0.05:
        return rec
    live = np.flatnonzero(np.isin(labels, bins))
    indices = np.r_[live, len(dt) - 1]
    span = dt[live[-1]] - dt[live[0]]
    require(span > 0, "support")
    if kind in ("development", "transfer", "repeat", "wings"):
        schedule = itertools.product(("fixed", "swapped"), range(2), pt.WIDTHS, (vc.BRIGHT,))
    else:
        phases = ("population",) if kind == "population" else ("fixed", "swapped")
        schedule = itertools.product(phases, range(len(MOTIONS)), pt.WIDTHS, FLUX)
    inject = partial(
        injection,
        job=job,
        detector=detector,
        null=null,
        controls=controls,
        kind=kind,
        spans=spans,
        live=live,
        indices=indices,
        span=span,
    )
    rec["rows"] = parallel.ordered_map(inject, list(schedule), min_items=2)
    return rec


def injection(item, *, job, detector, null, controls, kind, spans, live, indices, span):
    i, frames, mask, bank, sources, labels, t, dt = job
    n = len(t)
    name, j, width, flux = item
    offset = pt.PHASES[((j if kind in ("development", "transfer", "repeat", "wings") else i) + (name == "swapped")) % 2]
    truth = sources[j] + offset
    if kind == "wings":
        core = pt.plant(frames, truth[:-1], 0.7 * flux, width)
        planted = pt.plant(core, truth[:-1], 0.3 * flux, 2 * width)
    else:
        planted = pt.plant(frames, truth[:-1], flux, width)
    cube = combine(planted, spans, mask)
    row = detector(cube, t, bank[:, :n])
    require(row is not None and row["bins"] == null["bins"], "changed support")
    outcome = px.classify(row, null, controls)
    out = dict(
        name=name,
        site=i,
        motion=j,
        width=width,
        flux=flux,
        outcome=outcome,
        score=row["huber"]["score"],
        rank=row["rank_tail"],
    )
    if outcome != "detected":
        return out
    raw = row["raw"]
    seed = bank[raw["motion"], n:] + raw["offset"]
    par = refine(cube, bank[raw["motion"], :n] + raw["offset"], t)
    improved = seed if par is None else seed + par[:2] + dt[:, None] * par[2:4]
    estimates = dict(raw=seed, wide=improved)
    if kind in ("development", "transfer", "repeat", "wings"):
        use = False
        if vr.patch(~mask[labels[live]], seed[live])[0].all():
            fit = vr.fit_native(planted[live], seed[live], dt[live], vr.RHO, 40)
            use = gv.choose_fit(fit, LIMIT, True)[0]
            delta = fit["parameters"]
        out["used_guard"] = use
        estimates["issued"] = seed + delta[:2] + dt[:, None] * delta[2:4] if use else seed
    out.update(par=par, raw=raw, audit={k: px.errors(v[indices], truth[indices], span) for k, v in estimates.items()})
    return out


def mask_counts(job):
    i, frames, mask, bank, _, labels, t, _ = job
    cube = combine(frames, intervals(labels, len(t)), mask)
    tracks = bank[:, : len(t)]
    sky, var, _, bins = footprint_support(cube, t, tracks)
    whole = gv.support(np.isfinite(sky) & np.isfinite(var), tracks)
    require(len(whole) < 12, "unexpected whole-window support")
    return dict(site=i, whole=whole, footprint=bins)


def diagnose(root, centers):
    """Recount both masks, including sites too short to score."""
    ids = (7, 14, 15, 47, 54, 62)
    samples = tuple(centers[i] for i in ids)
    jobs = []
    for job, _meta in load(root, samples):
        jobs.append((ids[job[0]], *job[1:]))
    return dict(positions=samples, inputs=_meta, counts=parallel.ordered_map(mask_counts, jobs, min_items=2))


def check_paths(job, site, kind):
    """Rebuild raw and issued wide path errors from the pixel geometry without a fit."""
    i, _, _, bank, sources, labels, t, dt = job
    require(site["site"] == i, "site")
    for row in site["rows"]:
        if row["outcome"] != "detected":
            continue
        j = row["motion"]
        phase = (i if kind in ("population", "spread") else j) ^ (row["name"] == "swapped")
        raw = row["raw"]
        delta = bank[raw["motion"], len(t) :] + raw["offset"] - (sources[j] + pt.PHASES[phase % 2])
        live = np.flatnonzero(np.isin(labels, site["bins"]))
        require(len(live) > 1 and dt[-1] == 0 and dt[live[-1]] > dt[live[0]], "epochs")
        for key in ("raw", "wide"):
            par = row["par"] if key == "wide" else None
            residual = delta.copy()
            if par is not None:
                residual += np.array(par[:2]) + np.outer(dt, par[2:4])
            shift = residual[live[-1]] - residual[live[0]]
            expected = {
                "reference_error_px": np.hypot(*residual[-1]),
                "max_error_px": np.hypot(*residual[live].T).max(),
                "velocity_error_px_day": np.hypot(*shift) / (dt[live[-1]] - dt[live[0]]),
            }
            require(all(abs(row["audit"][key][k] - v) < 1e-10 for k, v in expected.items()), "path errors")


def audit_pair(pair, *, kind):
    check_paths(*pair, kind)


def run(root, kind, verify_paths=False):
    test, others = sites()
    if kind == "support":
        require(not verify_paths, "support has no paths")
        return diagnose(root, test)
    more = others[80:]
    spread = tuple(more[i] for i in np.linspace(0, len(more) - 1, 16).round().astype(int))
    positions = {
        "development": ph.centers(),
        "transfer": test,
        "population": others[:16],
        "repeat": others[16:80],
        "wings": others[16:80],
        "blanks": more,
        "spread": spread,
    }[kind]
    if verify_paths:
        require(kind != "blanks", "blanks have no paths")
        saved = json.loads((px.PROTOCOL.parent / "trajectory-support" / f"{kind}.json").read_bytes())
        require(len(saved) == (len(positions) + 15) // 16, "batch count")
    else:
        controls, images = calibrate(root)
        work = partial(trial, controls=controls, images=images, kind=kind)
    records = []
    for start in range(0, len(positions), 16):
        group = positions[start : start + 16]
        jobs = []
        for job, _meta in load(root, group, MOTIONS if kind in ("population", "spread") else pt.MOTIONS):
            jobs.append((job[0] + start, *job[1:]))
        if verify_paths:
            batch = saved[start // 16]
            require(batch["inputs"] == _meta and batch["positions"] == list(map(list, group)), "pixel identity")
            parallel.ordered_map(
                partial(audit_pair, kind=kind), list(zip(jobs, batch["results"], strict=True)), min_items=2
            )
            records.append(len(group))
            continue
        results = parallel.ordered_map(work, jobs, min_items=2)
        records.append(dict(positions=group, inputs=_meta, results=results))
        print(kind, start, len(group), file=sys.stderr, flush=True)
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "kind", choices=("wings", "support", "development", "transfer", "repeat", "population", "blanks", "spread")
    )
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--verify-paths", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.data, args.kind, args.verify_paths), allow_nan=False, separators=(",", ":")))


if __name__ == "__main__":
    main()
