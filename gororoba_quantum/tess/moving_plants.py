"""Measure a local moving-source search on real Sector 19 pixels before background subtraction.

From gororoba_quantum run python -m tess.moving_plants --data DATA --out FILE.
DATA holds ffi/ and stage2/19/tess-vectors.json. Each experiment starts from
the same unprocessed bin means. The plant label enters scoring only after
the search selects its strongest path. These ranks apply to a local bank.
"""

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
from astropy.io import fits
from scipy.ndimage import maximum_filter1d

import parallel

from . import blind_search as blind
from .ffi_field import BLEED_HALF, SATURATION, frame_record, frame_wcs
from .field_reader import bin_edges, require
from .gls_photometry import HUBER_C
from .primitives import APERTURE_HALF

EVIDENCE = Path(__file__).resolve().parents[2] / "docs/evidence/tess-tglc-star-model"
PROTOCOL = EVIDENCE / "survey-response/moving_plants_protocol.json"
SITES = tuple(product((80, 720, 1416, 2056), range(112, 1913, 200)))
HELD = tuple(i for i, (_, y) in enumerate(SITES) if y in (512, 1512))
MOTIONS = tuple(product((33, 60), (-0.5, 0.0, 0.5)))
FACTORS = (0.65, 0.75, 4.0)
OFFSETS = np.array(list(product(range(-2, 3), repeat=2)))
HALF = 28
BOX = 15
SIGMA = 0.8
UNIT_FLUX = 0.91
N_BINS = 56


def _bin(paths, *, sites=SITES, retain=()):
    """Read all fixed detector patches together. Include the bleed margin before cropping."""
    x, y = np.array(sites).T - 1
    xx = x[:, None, None] + np.arange(-HALF, HALF + 1)
    yy = y[:, None, None] + np.arange(-HALF - BLEED_HALF, HALF + BLEED_HALF + 1)[:, None]
    total = np.zeros((len(sites), yy.shape[1], xx.shape[2]))
    bad = np.zeros_like(total, bool)
    epochs = []
    exposures = []
    digest = hashlib.sha256()
    for path in paths:
        with fits.open(path, memmap=True) as h:
            header = h[1].header
            require(
                (header["CAMERA"], header["CCD"], header["BUNIT"]) == (1, 4, "electrons/s"), "wrong detector or unit"
            )
            require(header["DQUALITY"] == 0 and header["BJDREFI"] == 2457000, "quality or epoch mismatch")
            epoch = (header["TSTART"] + header["TSTOP"]) / 2 - header["BARYCORR"]
            values = np.array(h[1].data[yy, xx], dtype="<f8")
        epochs.append(epoch)
        if retain:
            exposures.append(values[list(retain), BLEED_HALF:-BLEED_HALF])
        digest.update(path.name.encode())
        digest.update(values.tobytes())
        bad |= ~np.isfinite(values) | (values >= SATURATION)
        total += np.where(np.isfinite(values), values, 0.0)
    invalid = maximum_filter1d(bad, size=2 * BLEED_HALF + 1, axis=1)
    image = np.where(invalid, np.nan, total / len(paths))[:, BLEED_HALF:-BLEED_HALF]
    return float(np.mean(epochs)), image, digest.hexdigest(), epochs, exposures


def read_pixels(root, *, sites=SITES, retain=()):
    paths = sorted((root / "ffi").glob("tess*-s0019-1-4-*_ffic.fits"))
    require(len(paths) == 1155, "unexpected Sector 19 inventory")
    paths = paths[:432]
    records = parallel.ordered_map(frame_record, paths)
    t, quality = np.asarray(records).T
    require(np.isfinite(t).all() and np.all(np.diff(t) > 0), "invalid frame ordering")
    ok = quality == 0
    require(ok.any(), "no usable exposures")
    labels = bin_edges(t, ok)
    groups = [[paths[i] for i in np.flatnonzero(ok & (labels == label))] for label in np.unique(labels[ok])[:N_BINS]]
    require(len(groups) == N_BINS, "incomplete bin selection")
    with fits.open(groups[N_BINS // 2][0], memmap=True) as h:
        wcs = frame_wcs(h[1].header)
    print(f"Reading {sum(map(len, groups))} exposures in {N_BINS} bins", file=sys.stderr, flush=True)
    data = parallel.ordered_map(partial(_bin, sites=sites, retain=retain), groups, min_items=2)
    times = np.array([r[0] for r in data])
    require(np.isfinite(times).all() and np.all(np.diff(times) > 0), "invalid bin times")
    inputs = {
        "frame_inventory": 1155,
        "inspected": len(paths),
        "quality_zero": int(ok.sum()),
        "used": sum(map(len, groups)),
        "wcs_frame": groups[N_BINS // 2][0].name,
        "wcs_sha256": hashlib.sha256(wcs.to_header_string(relax=True).encode()).hexdigest(),
        "bins": [
            {"tdb_minus_2457000": tdb, "count": len(group), "filenames_and_pixels_sha256": digest}
            for (tdb, _, digest, _, _), group in zip(data, groups, strict=True)
        ],
    }
    result = times, np.stack([r[1] for r in data], axis=1), wcs, inputs
    if retain:
        return *result, np.concatenate([r[3] for r in data]), np.concatenate([r[4] for r in data]).swapaxes(0, 1)
    return result


def paths_at_site(center, *, wcs, times, xyz):
    t0 = float((times[0] + times[-1]) / 2)
    ra, dec = np.radians(wcs.all_pix2world([center], 1)[0])
    n = np.array([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])
    east, _ = blind.tangent_basis(n)
    paths = []
    for distance, fraction in MOTIONS:
        velocity = fraction * blind.escape_speed_au_day(distance + 1) * east
        angles = blind.apparent_radec(times, xyz[:-1], t0, xyz[-1], n, distance, velocity)
        paths.append(wcs.all_world2pix(angles, 1) - center + HALF)
    require(np.isfinite(paths).all(), "invalid path geometry")
    return np.array(paths)


def plant(cube, path, flux):
    """Normalize the finite sampled PSF separately in every bin."""
    require(path.shape == (len(cube), 2) and np.isfinite(path).all(), "invalid path")
    require(np.isfinite(flux) and flux >= 0, "invalid flux")
    centers = np.rint(path).astype(int)
    require(
        np.all(centers >= APERTURE_HALF) and np.all(centers + APERTURE_HALF < cube.shape[1:][::-1]), "clipped plant"
    )
    d = np.arange(-APERTURE_HALF, APERTURE_HALF + 1)
    xx = centers[:, 0, None, None] + d
    yy = centers[:, 1, None, None] + d[:, None]
    r2 = (xx - path[:, 0, None, None]) ** 2 + (yy - path[:, 1, None, None]) ** 2
    weights = np.exp(-r2 / (2 * SIGMA**2))
    out = cube.copy()
    out[np.arange(len(cube))[:, None, None], yy, xx] += flux * weights / weights.sum((1, 2), keepdims=True)
    return out


def bank_scores(scores, weights, tracks):
    """Search all local translations and motions with the same support and no truth input."""
    centers = np.rint(tracks).astype(int)[:, None] + OFFSETS[:, None, :]
    require(
        np.all(centers >= APERTURE_HALF) and np.all(centers + APERTURE_HALF < scores.shape[1:][::-1]), "clipped bank"
    )
    idx = np.arange(len(scores)), centers[..., 1], centers[..., 0]
    sums = weights[idx].sum(axis=-1)
    require((weights[idx] > 0).all(), "zero trial weight")
    z = scores[idx].sum(axis=-1) / np.sqrt(sums)
    require(np.isfinite(z).all(), "nonfinite trial")
    return z, idx, centers


def select(scores, weights, tracks):
    z, _, _ = bank_scores(scores, weights, tracks)
    motion, offset = np.unravel_index(np.argmax(z), z.shape)
    return float(z[motion, offset]), int(motion), OFFSETS[offset].tolist()


def local_fit(scores, f, w, tracks):
    """The raw matched filter chooses only a position after the Huber decision."""
    z, idx, centers = bank_scores(scores, w, tracks)
    raw, _, _ = bank_scores(f, w, tracks)
    best = np.unravel_index(z.argmax(), z.shape)
    motion, offset = np.unravel_index(raw.argmax(), raw.shape)
    capped = (scores[idx] >= HUBER_C * np.sqrt(w[idx])).sum(axis=-1)
    return {
        "motion": int(motion),
        "offset": OFFSETS[offset].tolist(),
        "raw_score": float(raw.max()),
        "huber_cap": float(HUBER_C * np.sqrt(len(scores))),
        "huber_ties": int((z == z.max()).sum()),
        "raw_ties": int((raw == raw.max()).sum()),
        "winner_clipped_bins": int(capped[best]),
        "fully_clipped_tracks": int((capped == len(scores)).sum()),
        "unique_paths": len(np.unique(centers.reshape(z.size, -1), axis=0)),
    }


def matched_images(cube, times, paths):
    """Apply the same temporal and 15-pixel spatial rejection to each unlabeled image cube."""
    residual, variance = blind.clean_cube(cube, times, t_max_days=3.0, min_side_samples=4, variance_floor=0.1)
    live = np.flatnonzero(np.isfinite(residual).all((1, 2)))
    if len(live) < 12:
        return live, None, None, "fewer than 12 complete bins"
    half = BOX // 2
    tracks = paths[:, live] - half
    margin = APERTURE_HALF + 2
    if (np.rint(tracks) < margin).any() or (np.rint(tracks) + margin >= cube.shape[1] - 2 * half).any():
        return live, None, None, "incomplete search footprint"
    selected = residual[live]
    selected -= np.median(selected, axis=1, keepdims=True)
    windows = np.lib.stride_tricks.sliding_window_view(selected, (BOX, BOX), axis=(1, 2))
    pixels = selected[:, half:-half, half:-half] - np.median(windows, axis=(-1, -2))
    axis = np.arange(-APERTURE_HALF, APERTURE_HALF + 1)
    kernel = np.exp(-(axis[:, None] ** 2 + axis**2) / (2 * SIGMA**2))
    f, w = blind.matched_filter(pixels, variance[live, half:-half, half:-half], kernel / kernel.sum())
    return live, f, w, None


def search(cube, times, paths, *, localize=False):
    live, f, w, reason = matched_images(cube, times, paths)
    if reason:
        return {"available": False, "bins": live.tolist(), "reason": reason}
    tracks = paths[:, live] - BOX // 2
    scores = blind.score_images(f, w)
    score, motion, offset = select(scores, w, tracks)
    winner = {"available": True, "bins": live.tolist(), "score": score, "motion": motion, "offset": offset}
    if localize:
        winner["fit"] = local_fit(scores, f, w, tracks)
    return winner


def _trial(task):
    site, cube, times, paths, truth, factor, *detected = task
    if truth is None:
        return {"site": site, **search(cube, times, paths)}
    phase = 0.5 if SITES[site][1] == 1512 else 0.0
    path = paths[truth] + phase
    image = plant(cube, path, UNIT_FLUX * factor)
    winner = search(image, times, paths, localize=bool(detected and detected[0]))
    if winner["available"]:
        live = winner["bins"]
        predicted = paths[winner["motion"], live] + winner["offset"]
        winner["max_error_px"] = float(np.linalg.norm(predicted - path[live], axis=1).max())
        if "fit" in winner:
            fit = winner["fit"]
            fitted = paths[fit["motion"], live] + fit["offset"]
            fit["max_error_px"] = float(np.linalg.norm(fitted - path[live], axis=1).max())
    return {"site": site, "truth": truth, "factor": factor, "phase": phase, **winner}


def tail(score, controls):
    require(
        len(controls) >= 19 and np.isfinite(controls).all() and np.isfinite(score), "insufficient or invalid controls"
    )
    return (1 + int(np.count_nonzero(np.asarray(controls) >= score))) / (len(controls) + 1)


def classify(row, null, controls):
    if not null["available"] or not row["available"]:
        return "unavailable"
    require(row["site"] == null["site"] and row["bins"] == null["bins"], "mismatched paired support")
    if len(controls) < 19:
        return "uncalibrated"
    row["rank_tail"] = tail(row["score"], controls)
    if tail(null["score"], controls) <= 0.05:
        return "unplanted_alarm"
    if row["rank_tail"] > 0.05:
        return "below_threshold"
    return "recovered" if row["max_error_px"] <= 1.5 else "wrong_path"


def validate_controls(nulls, zero, baseline, inputs):
    """Bind the supplemental run to the same observed pixels and local maxima."""
    require(inputs == baseline["inputs"] and nulls == baseline["nulls"], "changed pixels or controls")
    require([r["site"] for r in zero] == list(HELD), "incomplete zero-flux controls")
    for row in zero:
        require(row["factor"] == 0 and row["truth"] == 0, "incorrect zero-flux control")
        require(all(row[key] == value for key, value in nulls[row["site"]].items()), "zero flux changed the search")


def localization_report(cubes, times, banks, inputs):
    protocol = PROTOCOL.with_name("moving_plants_localization_protocol.json").read_bytes()
    raw = PROTOCOL.with_name("moving_plants_bright.json").read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    require(digest == json.loads(protocol)["bright_sha256"], "changed bright sample")
    original = json.loads(raw)
    require(original["inputs"] == inputs, "changed inputs")
    nulls = original["nulls"]
    controls = [r["score"] for r in nulls if r["available"] and r["site"] not in HELD]
    tasks = []
    for row in original["plants"]:
        i = row["site"]
        detected = row["outcome"] in ("recovered", "wrong_path")
        tasks.append((i, cubes[i], times, banks[i], row["truth"], row["factor"], detected))
    results = parallel.ordered_map(_trial, tasks, min_items=2)
    before = after = accepted = 0
    for row, old in zip(results, original["plants"], strict=True):
        row["outcome"] = classify(row, nulls[row["site"]], controls)
        require({k: v for k, v in row.items() if k != "fit"} == old, "changed Huber result")
        if "fit" in row:
            accepted += 1
            before += int(row["outcome"] == "recovered")
            after += int(row["fit"]["max_error_px"] <= 1.5)
    return {
        "protocol_sha256": hashlib.sha256(protocol).hexdigest(),
        "bright_sha256": digest,
        "scheduled": len(results),
        "detected": accepted,
        "before": before,
        "after": after,
        "plants": results,
    }


def run(root, *, bright=False, localize=False):
    protocol = PROTOCOL.read_bytes()
    digest = hashlib.sha256((root / "stage2/19/tess-vectors.json").read_bytes()).hexdigest()
    require(digest == json.loads(protocol)["vectors_sha256"], "observer table changed")
    times, cubes, wcs, inputs = read_pixels(root)
    sys.path.insert(0, str(EVIDENCE))
    search_s19 = importlib.import_module("blind_search_s19")
    xyz = search_s19.tess_positions(root / "stage2", 19, np.r_[times, (times[0] + times[-1]) / 2])
    # The first measurement uses the original WCS. The supplemental workers
    # receive its FITS serialization, which moves paths by up to 1.1e-11 pixel.
    # Reproduce each representation independently of the pool size. Direct
    # projection of all 40 sites takes 89.1 ms on the replay host.
    if bright or localize:
        wcs = frame_wcs(wcs.to_header(relax=True))
    banks = [paths_at_site(center, wcs=wcs, times=times, xyz=xyz) for center in SITES]
    if localize:
        return localization_report(cubes, times, banks, inputs)
    tasks = [(i, cubes[i], times, banks[i], None, None) for i in range(len(SITES))]
    print("Searching unplanted fields", file=sys.stderr, flush=True)
    nulls = parallel.ordered_map(_trial, tasks, min_items=2)
    controls = [r["score"] for r in nulls if r["available"] and r["site"] not in HELD]
    supplement = {}
    factors = FACTORS
    if bright:
        extra = PROTOCOL.with_name("moving_plants_bright_protocol.json").read_bytes()
        raw = PROTOCOL.with_name("moving_plants.json").read_bytes()
        baseline_hash = hashlib.sha256(raw).hexdigest()
        require(baseline_hash == json.loads(extra)["baseline_sha256"], "changed baseline")
        zero = parallel.ordered_map(_trial, [(i, cubes[i], times, banks[i], 0, 0.0) for i in HELD], min_items=2)
        validate_controls(nulls, zero, json.loads(raw), inputs)
        supplement = {
            "supplement_sha256": hashlib.sha256(extra).hexdigest(),
            "baseline_sha256": baseline_hash,
            "zero_flux": zero,
        }
        factors = (32.0,)
    print(f"{len(controls)} available controls. Searching planted copies.", file=sys.stderr, flush=True)
    planted = parallel.ordered_map(
        _trial,
        [(i, cubes[i], times, banks[i], m, f) for i, m, f in product(HELD, range(len(MOTIONS)), factors)],
        min_items=2,
    )
    for row in planted:
        row["outcome"] = classify(row, nulls[row["site"]], controls)
    cells = []
    for m, factor in product(range(len(MOTIONS)), factors):
        group = [r for r in planted if r["truth"] == m and r["factor"] == factor]
        require(sorted(r["site"] for r in group) == sorted(HELD), "missing or repeated scheduled trial")
        cells.append(
            {
                "distance_au": MOTIONS[m][0],
                "east_escape_fraction": MOTIONS[m][1],
                "factor": factor,
                "flux_e_s": factor * UNIT_FLUX,
                "scheduled": len(group),
                "available": sum(r["available"] and nulls[r["site"]]["available"] for r in group),
                "recovered": sum(r["outcome"] == "recovered" for r in group) if len(controls) >= 19 else None,
            }
        )
    alarms = [
        i for i in HELD if nulls[i]["available"] and len(controls) >= 19 and tail(nulls[i]["score"], controls) <= 0.05
    ]
    return {
        **supplement,
        "protocol_sha256": hashlib.sha256(protocol).hexdigest(),
        "vectors_sha256": digest,
        "inputs": inputs,
        "sites": SITES,
        "held": HELD,
        "motions": MOTIONS,
        "trials_per_search": len(MOTIONS) * len(OFFSETS),
        "calibration_count": len(controls),
        "held_alarms": alarms if len(controls) >= 19 else None,
        "cells": cells,
        "nulls": nulls,
        "plants": planted,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    study = parser.add_mutually_exclusive_group()
    study.add_argument("--bright", action="store_true", help="Run the registered bright and zero-flux supplement")
    study.add_argument("--localize", action="store_true", help="Refit positions of frozen bright detections")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    args = parser.parse_args()
    payload = (
        json.dumps(run(args.data, bright=args.bright, localize=args.localize), allow_nan=False, indent=1) + "\n"
    ).encode()
    if args.check:
        require(args.check.read_bytes() == payload, "replay differs")
    else:
        with args.out.open("xb") as out:
            out.write(payload)


if __name__ == "__main__":
    main()
