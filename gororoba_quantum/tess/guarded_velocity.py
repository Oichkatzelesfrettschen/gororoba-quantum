"""Replay two fixed Sector 19 schedules on the support of the entire local search bank."""

from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import sys
from functools import partial
from itertools import product
from pathlib import Path

import numpy as np

import parallel

from . import moving_plants as mp
from . import pixel_localization as px
from . import position_transfer as pt
from . import velocity_coverage as vc
from . import velocity_refinement as vr
from .field_reader import require

HELD = tuple(product((276, 1100, 1490, 1843), (100, 270, 550, 720, 1020, 1170, 1480, 1630, 1960)))
GUARDED = (
    (110, 430),
    (210, 530),
    (210, 1530),
    (410, 330),
    (410, 930),
    (410, 1530),
    (510, 430),
    (510, 1430),
    (610, 630),
    (610, 1630),
    (710, 830),
    (710, 1830),
    (810, 930),
    (810, 1530),
    (910, 130),
    (910, 830),
    (910, 1530),
    (1010, 430),
    (1010, 1430),
    (1210, 230),
    (1210, 1230),
    (1310, 330),
    (1310, 830),
    (1310, 1530),
    (1410, 430),
    (1410, 1430),
    (1610, 130),
    (1610, 1030),
    (1610, 1630),
    (1710, 430),
    (1710, 1130),
    (1710, 1630),
    (1910, 430),
    (1910, 1130),
    (1910, 1830),
    (2010, 1630),
)
MATCHED = {
    "held": "2ba0ce7caa506ffe444f318e735cf907c482e3aac91fc1f7258285aeca602f77",
    "guarded": "2e11742795960c5991f12229be0b6869c24a901b05d71abed771dcbd1b4e748b",
}
COHORTS = {"held": HELD, "guarded": GUARDED}
POOLED_BINS = tuple(range(16, 40))
RECORDS = {
    "held": "9d2377d05ebd6ca73218bd36bdedf1c5932fe72dae308a657ebbd7715d01c7f6",
    "guarded": "ea77d8f7ec179134d1f06be87ea686d610a33a38824c65dc7a7513cc9131a50d",
}


def frozen(name, digest):
    data = px.PROTOCOL.with_name(name).read_bytes()
    require(hashlib.sha256(data).hexdigest() == digest, f"changed evidence {name}")
    return data


def support(valid, bank):
    """Check all translations, apertures and background windows at once per bin."""
    h = mp.BOX // 2
    margin = h + mp.APERTURE_HALF + int(abs(mp.OFFSETS).max())
    require(
        bank.ndim == 3 and bank.shape[1:] == (len(valid), 2) and len(bank) > 0 and np.isfinite(bank).all(),
        "invalid bank",
    )
    # Match rounding in bank_scores, which indexes the cropped frames.
    centers = np.rint(bank - h) + h
    size = np.array(valid.shape[1:][::-1])
    inside = ((centers >= margin) & (centers + margin < size)).all(axis=(0, 2))
    bins = np.flatnonzero(inside)
    x, y = centers[:, bins].astype(int).transpose(2, 0, 1) - margin
    width = 2 * margin + 1
    windows = np.lib.stride_tricks.sliding_window_view(valid, (width, width), axis=(1, 2))
    return bins[windows[bins, y, x].all(axis=(0, 2, 3))].tolist()


def filtered(cube, times, bank):
    residual, variance = mp.blind.clean_cube(cube, times, t_max_days=3.0, min_side_samples=4, variance_floor=0.1)
    h = mp.BOX // 2
    usable = support(np.isfinite(residual) & np.isfinite(variance), bank)
    if len(usable) < 12:
        return None
    selected = residual[usable].copy()
    for plane in selected:
        cols = np.isfinite(plane).any(axis=0)
        plane[:, cols] -= np.nanmedian(plane[:, cols], axis=0, keepdims=True)
    windows = np.lib.stride_tricks.sliding_window_view(selected, (mp.BOX, mp.BOX), axis=(1, 2))
    pixels = selected[:, h:-h, h:-h] - np.median(windows, axis=(-1, -2))
    axis = np.arange(-mp.APERTURE_HALF, mp.APERTURE_HALF + 1)
    kernel = np.exp(-(axis[:, None] ** 2 + axis**2) / (2 * mp.SIGMA**2))
    f, w = mp.blind.matched_filter(pixels, variance[usable, h:-h, h:-h], kernel / kernel.sum())
    return usable, f, w, bank[:, usable] - h


def detect(cube, times, bank):
    return peaks(filtered(cube, times, bank))


def peaks(matched):
    if matched is None:
        return None
    usable, f, w, tracks = matched
    huber = px.peak(mp.blind.score_images(f, w), w, tracks)[0]
    raw = px.peak(f, w, tracks)[0]
    return dict(available=True, bins=usable, huber=huber, raw=raw)


def choose_fit(fit, radius, guarded):
    """Decide on the fitted correction before comparing either velocity to truth."""
    if not fit.get("valid", False):
        return False, None
    correction = float(np.linalg.norm(fit["parameters"][2:4]))
    require(np.isfinite(correction) and 0 < radius < np.inf, "invalid correction or radius")
    return not guarded or correction <= radius, correction


def masked_site(meta, outcome):
    """Preserve every scheduled trial when support fails before detection."""
    rows = [
        dict(truth=truth, width=width, outcome=outcome) for truth, width in product(range(len(pt.MOTIONS)), pt.WIDTHS)
    ]
    return dict(**meta, outcome=outcome, rows=rows)


def masked_score(mask, times, bank, bins, cal):
    result = detect(np.where(mask, np.nan, cal), times, bank)
    if result is None or result["bins"] != bins:
        return None
    return result["huber"]["score"]


def measure_trial(original, labels, mask, times, bank, paths, null, controls, dt, limit, guarded, audit, trial):
    truth, width = trial
    binned = bank[:, : len(times)]
    path = paths[truth]
    frames = pt.plant(original, path[:-1], vc.BRIGHT, width)
    cube = px.combine(frames, labels, mask)
    if audit is None:
        row = detect(cube, times, binned)
    else:
        matched = filtered(cube, times, binned)
        row = peaks(matched)
    require(row is not None, "changed paired support")
    row.update(truth=truth, width=width, outcome=px.classify(row, null, controls))
    if row["outcome"] != "detected":
        return row
    live = np.flatnonzero(np.isin(labels, row["bins"]))
    seed = bank[row["raw"]["motion"], len(times) + live] + row["raw"]["offset"]
    t = dt[live]
    row["raw_error"] = float(np.linalg.norm(vc.velocity(seed - path[live], t[-1] - t[0])))
    row["native_supported"] = bool(vr.patch(~mask[labels[live]], seed)[0].all())
    if row["native_supported"]:
        fit = vr.fit_native(frames[live], seed, t, vr.RHO, 40)
        row["fit"] = vr.result(fit, seed, path[live], t, limit)
    fit_row = row.get("fit", {})
    use, correction = choose_fit(fit_row, limit["common"], guarded)
    row["issued_error"] = fit_row["error"] if use else row["raw_error"]
    if guarded:
        row["previous_error"] = fit_row.get("error", row["raw_error"])
        if correction is not None:
            row["correction"] = correction
    row["within"] = row["issued_error"] <= limit["common"]
    if audit is not None:
        row["path"] = audit(matched, row, bank[:, len(times) :], path, dt, live, use)
    return row


def process(job, *, phases=pt.PHASES, audit=None):
    i, center, cube, original, times, labels, dt, bank, sources, controls, limit, cals, guarded = job
    binned = bank[:, : len(times)]
    mask = ~np.isfinite(cube)
    old = px.detect(cube, times, binned)[0]
    offsets = np.asarray(phases, dtype=float)
    require(offsets.shape == (len(sources), 2) and np.isfinite(offsets).all(), "phase offsets")
    paths = sources + offsets[:, None, :]
    zero = pt.plant(original, paths[0, :-1], 0.0, pt.WIDTHS[0])
    baseline = px.combine(zero, labels, mask)
    mp.require(np.array_equal(baseline, cube, equal_nan=True), "zero flux mismatch")
    meta = dict(site=i, center=center, whole=old, zero=True)
    null = detect(cube, times, binned)
    if null is None:
        require(not old["available"], "lost complete patch")
        return masked_site(meta, "unavailable")
    require(null == detect(baseline, times, binned), "zero score changed")
    if old["available"] and old["bins"] == null["bins"] == list(POOLED_BINS):
        require(null["huber"] == old["huber"], "full blank changed")
    else:
        recalibrate = partial(masked_score, mask, times, binned, null["bins"])
        controls = parallel.ordered_map(recalibrate, cals, min_items=2)
        if None in controls:
            return masked_site(meta, "calibration_support")
    mp.require(len(controls) == 41, "control count")
    meta.update(null=null, controls=controls, blank_tail=mp.tail(null["huber"]["score"], controls))
    plant = partial(
        measure_trial, original, labels, mask, times, bank, paths, null, controls, dt, limit, guarded, audit
    )
    trials = list(product(range(len(pt.MOTIONS)), pt.WIDTHS))
    return dict(**meta, rows=parallel.ordered_map(plant, trials, min_items=2))


def check_spacing():
    prior = mp.SITES + px.SITES + pt.SITES + vc.SITES + vr.SITES
    for sites in COHORTS.values():
        require(len(sites) == 36, "site count")
        for i, (x, y) in enumerate(sites):
            for u, v in prior + sites[:i]:
                require(abs(x - u) > 2 * mp.HALF or abs(y - v) > 2 * (mp.HALF + mp.BLEED_HALF), "overlap")
        prior += sites


def bank_maximum(scores, weights, bins, bank):
    return px.peak(scores, weights, bank[:, bins] - mp.BOX // 2)[0]["score"]


def score_control(job):
    """Reuse each complete control's score images only across changes of integer paths."""
    cube, times, own, reference, targets = job
    null, images = px.detect(cube, times, own)
    require(
        null["available"] and null["huber"] == reference["huber"] and null["bins"] == reference["bins"],
        "control replay",
    )
    f, w, _ = images
    scores = mp.blind.score_images(f, w)
    return parallel.ordered_map(partial(bank_maximum, scores, w, null["bins"]), targets, min_items=2)


def matched_scores(cals, times, wcs, xyz, selected, record, banks):
    """Change the bank while holding all 41 control backgrounds fixed."""
    jobs = []
    for i in selected:
        own = px.project(px.SITES[i], wcs, times, xyz, px.BANK)[:, :-1]
        jobs.append((cals[i], times[:-1], own, record["nulls"][i], banks))
    columns = parallel.ordered_map(score_control, jobs, min_items=2)
    return np.asarray(columns).T.tolist()


def load_search():
    """Restore import precedence even if the observer script inserts additional paths."""
    before = sys.path.copy()
    try:
        sys.path.insert(0, str(mp.EVIDENCE))
        search = importlib.import_module("blind_search_s19")
        require(Path(search.__file__).resolve() == mp.EVIDENCE / "blind_search_s19.py", "unexpected observer module")
        return search
    finally:
        sys.path[:] = before


def replay(root, cohort, *, match_banks=False):
    check_spacing()
    return run_schedule(root, COHORTS[cohort], guarded=cohort == "guarded", match_banks=match_banks)


def run_schedule(root, sites, *, guarded, match_banks=False, phases=pt.PHASES, audit=None):
    offsets = np.asarray(phases, dtype=float)
    require(offsets.shape == (len(pt.MOTIONS), 2) and np.isfinite(offsets).all(), "phase offsets")
    for i, (x, y) in enumerate(sites):
        for u, v in (*px.SITES, *sites[:i]):
            require(abs(x - u) > 2 * mp.HALF or abs(y - v) > 2 * (mp.HALF + mp.BLEED_HALF), "overlap")
    record = json.loads(
        frozen("pixel_localization.json", "19aceeefacf1ebb7d569d7d0e2e76a87cc0e516454bedf1f0b3922d6313bf06a")
    )
    limits = json.loads(
        frozen("velocity_refinement.json", "2e32a72b7c0b00db91c22f9fc01ae5de59d62210051cd6c1f5f39665b8dbb837")
    )["radius_or_multiplier"]
    _, cals, _, calinputs = mp.read_pixels(root, sites=px.SITES)
    mp.require(calinputs == record["inputs"], "calibration identity")
    selected = [i for i, r in enumerate(record["nulls"]) if r["available"] and i not in px.HELD]
    require(
        len(selected) == 41 and all(record["nulls"][i]["bins"] == list(POOLED_BINS) for i in selected), "control bins"
    )
    controls = [record["nulls"][i]["huber"]["score"] for i in selected]
    times, cubes, wcs, inputs, epochs, frames = mp.read_pixels(root, sites=sites, retain=tuple(range(len(sites))))
    labels = np.repeat(np.arange(len(times)), [b["count"] for b in inputs["bins"]])
    t0 = (times[0] + times[-1]) / 2
    all_times = np.r_[times, epochs, t0]
    search = load_search()
    require(
        hashlib.sha256((root / "stage2/19/tess-vectors.json").read_bytes()).hexdigest() == record["vectors_sha256"],
        "vectors",
    )
    xyz = search.tess_positions(root / "stage2", 19, all_times)
    native = slice(len(times), None)
    calibration = cals[selected]
    banks = [px.project(center, wcs, all_times, xyz, px.BANK) for center in sites]
    scores = [controls] * len(sites)
    if match_banks:
        ref = np.r_[0 : len(times), len(all_times) - 1]
        scores = matched_scores(
            cals, all_times[ref], wcs, xyz[ref], selected, record, [bank[:, : len(times)] for bank in banks]
        )
    jobs = []
    for i, center in enumerate(sites):
        bank = banks[i]
        sources = px.project(center, wcs, all_times[native], xyz[native], pt.MOTIONS)
        jobs.append(
            (
                i,
                center,
                cubes[i],
                frames[i],
                times,
                labels,
                all_times[native] - t0,
                bank,
                sources,
                scores[i],
                limits,
                calibration,
                guarded,
            )
        )
    results = parallel.ordered_map(partial(process, phases=phases, audit=audit), jobs, min_items=2)
    return dict(
        inputs=inputs, sites=results, limit=limits["common"], scheduled=len(sites) * len(pt.MOTIONS) * len(pt.WIDTHS)
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cohort", choices=COHORTS)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--match-banks", action="store_true", help="Rescore complete controls under each target bank")
    parser.add_argument("--check", action="store_true", help="Require byte agreement with the selected calibration")
    args = parser.parse_args()
    result = replay(args.data, args.cohort, match_banks=args.match_banks)
    if args.match_banks:
        result["calibration"] = "target_bank"
    data = json.dumps(result, allow_nan=False, indent=2) + "\n"
    if args.check and args.match_banks:
        require(hashlib.sha256(data.encode()).hexdigest() == MATCHED[args.cohort], "changed matched calibration replay")
    elif args.check:
        require(
            data.encode() == frozen(f"velocity_{args.cohort}.json", RECORDS[args.cohort]), "changed recovery replay"
        )
    else:
        sys.stdout.write(data)


if __name__ == "__main__":
    main()
