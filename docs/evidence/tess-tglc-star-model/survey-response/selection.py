"""Replay the listed and forced recoveries in record 25 of background-box-size.

Read the retained grid7 peaks, forced reads and reversed maxima. Fit in binary64,
count in integers and check each cell against the independently recorded table.
The 95% Wilson intervals condition on the fitted thresholds and assume independent
Bernoulli draws of common probability. They describe a reference model for this
fixed lattice. Paired omissions measure sensitivity to core choice and refitting.
Neither calculation draws random numbers or estimates a sky population.

Run selection.py --out selection.json, then selection.py --check selection.json.
Use --tables-root to select a directory containing the three tables directories.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import sys
from itertools import product
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "gororoba_quantum"))
from parallel import ordered_map  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent / "background-box-size"
FIELDS = {"1/3": "tables", "1/4": "tables-ccd4", "3/2": "tables-cam3-ccd2"}
SIZES = (15, 9, 7)
FACTORS = (0.55, 0.65, 0.75, 0.85)
DISTANCES = (33, 45, 60, 80)
ROUNDING = 0.00055
CORES = tuple(f"{c % 8},{c // 8}" for c in range(64))
FACTOR = "factor_of_0.91_e_s"
EXPECTED = (452, 498, 492)
Record = dict[str, Any]
Key = tuple[int, int, float, float]


def require(ok: object, reason: str) -> None:
    if not ok:
        raise ValueError(reason)


def lattice() -> tuple[Key, ...]:
    """Generate the paired sites from blind_search_ccd.grid7_injections and the faint factor ladder."""
    return tuple(
        (45 + c % 8 * 256 + x, 1 + c // 8 * 256 + y, FACTORS[(m + c // 4) % 4], DISTANCES[(m + c) % 4])
        for c in range(64)
        for m, (x, y) in enumerate(((40, 128), (128, 40), (216, 128), (128, 216)))
    )


def fit(maxima: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Fit each row of reversed maxima by the Gumbel likelihood equations.

    For x shifted to start at zero, the weighted mean with weights exp(-x/b)
    increases with b. Thus b + weighted mean - mean has one root in (0, range).
    All rows reduce over the same contiguous last axis as a single fit.
    """
    require(maxima.ndim >= 1 and maxima.shape[-1] >= 2 and np.isfinite(maxima).all(), "invalid maxima")
    maxima = np.ascontiguousarray(maxima, dtype=np.float64)
    origin = maxima.min(axis=-1, keepdims=True)
    x = maxima - origin
    hi = x.max(axis=-1, keepdims=True)
    require((hi > 0).all(), "constant maxima")
    lo = np.zeros_like(hi)
    mean = x.mean(axis=-1, keepdims=True)
    for _ in range(56):
        b = (lo + hi) / 2
        w = np.exp(-x / b)
        above = b + (x * w).sum(axis=-1, keepdims=True) / w.sum(axis=-1, keepdims=True) > mean
        lo, hi = np.where(above, lo, b), np.where(above, b, hi)
    scale = (lo + hi) / 2
    location = origin - scale * np.log(np.exp(-x / scale).mean(axis=-1, keepdims=True))
    require(np.isfinite(location).all() and (scale > 0).all(), "invalid Gumbel fit")
    return location[..., 0], scale[..., 0]


def threshold(location: np.ndarray, scale: np.ndarray, cores: int) -> np.ndarray:
    """T solves F(T)**cores = 1/2 under independent identically distributed maxima."""
    return location + scale * math.log(cores / math.log(2))


def wilson(k: int, n: int) -> list[float]:
    require(0 <= k <= n and n > 0, "invalid binomial count")
    z = 1.959963984540054
    center = k + z * z / 2
    radius = z * math.sqrt(k * (n - k) / n + z * z / 4)
    return [round(max(0.0, min(1.0, bound / (n + z * z))), 6) for bound in (center - radius, center + radius)]


def key(r: dict[str, str]) -> Key:
    return int(r["column"]), int(r["row"]), float(r[FACTOR]), float(r["delta_au"])


def peaks(rows: list[dict[str, str]], sites: tuple[Key, ...]) -> np.ndarray:
    indexed = {key(r): r["peak_score"] for r in rows}
    require(len(rows) == len(indexed) and set(indexed) == set(sites), "missing, duplicate or shifted grid7 site")
    require(all(v == "nan" or math.isfinite(float(v)) for v in indexed.values()), "invalid peak")
    return np.array([float(indexed[s]) for s in sites])


def reversed_maxima(rows: list[dict[str, str]]) -> np.ndarray:
    by_core = {r["core"]: float(r["value"]) for r in rows}
    require(len(rows) == 64 and set(by_core) == set(CORES), "missing or duplicate reversed core")
    for r in rows:
        i = (int(r["column"]) - 45) // 256
        j = (int(r["row"]) - 1) // 256
        require(f"{i},{j}" == r["core"], "reversed peak outside its core")
    return np.array([by_core[c] for c in CORES])


def forced_scores(rows: list[dict[str, str]], sites: tuple[Key, ...]) -> np.ndarray:
    injected = [r for r in rows if r["kind"] == "injected"]
    indexed = {(int(r["box_px"]), key(r)): r for r in injected}
    require(len(injected) == len(indexed) and set(indexed) == set(product(SIZES, sites)), "forced lattice differs")
    scores = np.empty((len(SIZES), len(sites)))
    for i, size in enumerate(SIZES):
        for j, site in enumerate(sites):
            r = indexed[size, site]
            require(
                r["core"] == CORES[j // 4]
                and (int(r["read_column"]), int(r["read_row"])) == site[:2]
                and r["covered"] == "True",
                "forced read outside its planted site or missing coverage",
            )
            scores[i, j] = float(r["snr"])
    require(np.isfinite(scores).all(), "missing forced score")
    return scores


def cells(sites: tuple[Key, ...], listed: np.ndarray, forced: np.ndarray, missing: np.ndarray) -> list[Record]:
    """Retain unlisted sites in the denominator. Pool by stacking detectors only at a fixed size."""
    factor, distance = np.array(sites).T[2:]
    rows = []
    for f, d in product((*FACTORS, None), (*DISTANCES, None)):
        take = ((f is None) | (factor == f)) & ((d is None) | (distance == d))
        n = listed[..., take].size
        a, b = int(listed[..., take].sum()), int(forced[..., take].sum())
        rows.append(
            {
                "factor": f,
                "au": d,
                "planted": n,
                "unlisted": int(missing[..., take].sum()),
                "listed": a,
                "listed_95": wilson(a, n),
                "forced": b,
                "forced_95": wilson(b, n),
            }
        )
    return rows


def check_reference(rows: list[dict[str, str]], law: list[dict[str, str]] | None, by_size: dict[int, Record]) -> None:
    """Match the original print precision in every cell, including all margins."""
    expected = {
        (size, c["factor"], c["au"]): (c["planted"], c["listed"], c["forced"], round(data["T"], 3))
        for size, data in by_size.items()
        for c in data["cells"]
    }
    actual = {}
    for r in rows:
        f = None if r[FACTOR] == "all" else float(r[FACTOR])
        d = None if r["delta_au"] == "all" else float(r["delta_au"])
        actual[int(r["box_px"]), f, d] = (
            int(r["injections"]),
            int(r["listed"]),
            int(r["forced"]),
            float(r["threshold"]),
        )
    require(len(rows) == len(expected) and actual == expected, "record 25 cell or threshold mismatch")
    if law is not None:
        selected = [r for r in law if int(r["box_px"]) in SIZES]
        check = {int(r["box_px"]): (int(r["cores"]), int(r["recovered_at_T"]), float(r["T"])) for r in selected}
        totals = {s: (64, expected[s, None, None][1], expected[s, None, None][3]) for s in SIZES}
        require(len(selected) == 3 and check == totals, "record 19 threshold law mismatch")


def omitted(maxima: np.ndarray, scores: np.ndarray) -> Record:
    """Delete one core and its four sites in all arms. Refit each size on the remaining 63 cores."""
    keep = ~np.eye(64, dtype=bool)
    samples = maxima[:, np.nonzero(keep)[1].reshape(64, 63)]
    loc, scale = fit(samples)
    retained = keep.repeat(4, axis=1)
    result = {}
    for n in (63, 64):
        cut = threshold(loc, scale, n)
        found = (scores[:, None, :] - cut[..., None] > ROUNDING) & retained
        counts = found.sum(axis=-1)
        gain = counts - counts[0]
        result[f"threshold_for_{n}_cores"] = {
            size: {
                "T_range": [round(float(cut[i].min()), 6), round(float(cut[i].max()), 6)],
                "listed_range": [int(counts[i].min()), int(counts[i].max())],
                "gain_over_15_range": [int(gain[i].min()), int(gain[i].max())],
                "nonpositive_gain_omissions": [CORES[j] for j in np.flatnonzero(gain[i] <= 0)] if i else [],
            }
            for i, size in enumerate(SIZES)
        }
    return result


def pilot() -> Record:
    """Cross paired sites and displaced phases with source motion independent of observer reflex."""
    # Same nominal solar GM, au and escape disk as tess.blind_search.velocity_grid.
    sites = [{"edge_column": 85, "interior_column": 853, "row": 129 + 256 * j} for j in range(8)]
    tracks = []
    for au, sign in product((33, 60), (-1, 0, 1)):
        east = sign * 0.5 * math.sqrt(2 * 1.32712440018e11 / ((au + 1) * 149597870.7)) * 86400 / 149597870.7
        tracks.append(
            {
                "au": au,
                "east_au_per_day": round(east, 12),
                "intrinsic_east_arcsec_per_day": round(math.degrees(east / au) * 3600, 6),
            }
        )
    factors = [0.65, 0.75]
    phases = [[0, 0], [0.5, 0.5]]
    return {
        "status": "design only",
        "pair_by": "same detector and core row at t0",
        "sites": sites,
        "flux_factors_of_0.91_e_s": factors,
        "offsets_xy_px": phases,
        "tracks": tracks,
        "sites_x_factors_x_phases_x_tracks_per_detector": 2 * len(sites) * len(factors) * len(phases) * len(tracks),
        "rate_frame": "ICRF transverse motion before observer reflex, zero north",
        "pair_across": {
            "size_px": SIZES,
            "stage": ["before star subtraction", "after star subtraction"],
            "psf": ["matched template", "held-out stellar PSF sampled at the moving phase"],
        },
        "control": "Unmodified exposures at the same sites pass through the same blind decisions.",
        "execution": "Plant each alternative separately. Keep the identical source and control for each box size.",
        "first_loss_or_outcome": [
            "outside coverage",
            "masked after star subtraction",
            "unlisted",
            "below threshold or in rounding band",
            "vetting failed",
            "follow-up not selected",
            "follow-up inconclusive",
            "follow-up rejected",
            "confirmed",
        ],
        "denominator": "Keep every plant once per arm. Missing execution records invalidate the comparison.",
        "contrast": "(interior minus edge recovery at 33 au) minus (interior minus edge recovery at 60 au)",
    }


def detector(job: tuple[Path, str]) -> tuple[Record, dict[str, str], np.ndarray]:
    root, field = job
    folder = FIELDS[field]
    digests = {}

    def read(name: str) -> list[dict[str, str]]:
        path = Path(folder) / name
        raw = (root / path).read_bytes()
        digests[path.as_posix()] = hashlib.sha256(raw).hexdigest()
        table = csv.DictReader(raw.decode().splitlines(), delimiter="\t")
        require(table.fieldnames and len(set(table.fieldnames)) == len(table.fieldnames), f"{path}: invalid header")
        rows = list(table)
        require(rows and all(None not in row and None not in row.values() for row in rows), f"{path}: invalid rows")
        return rows

    sites = lattice()
    maxima = np.array([reversed_maxima(read(f"reverse-core-maxima-b{s}.tsv")) for s in SIZES])
    score = np.array([peaks(read(f"injections-grid7-b{s}.tsv"), sites) for s in SIZES])
    own = forced_scores(read("forced-tracks.tsv"), sites)
    cut = threshold(*fit(maxima), 64)
    margin = score - cut[..., None]
    listed = margin > ROUNDING
    forced = own > cut[..., None]
    missing = np.isnan(score)
    by_size = {}
    for j, size in enumerate(SIZES):
        by_size[size] = {
            "T": round(float(cut[j]), 8),
            "cells": cells(sites, listed[j], forced[j], missing[j]),
            "rounding_band": int((np.abs(margin[j]) <= ROUNDING).sum()),
            "below_rounding_band": int((margin[j] < -ROUNDING).sum()),
            "gained_over_15": int((listed[j] & ~listed[0]).sum()),
            "lost_from_15": int((~listed[j] & listed[0]).sum()),
        }
    law = read("threshold-law.tsv") if field.startswith("1/") else None
    check_reference(read("completeness.tsv"), law, by_size)
    field_data = {"box_px": by_size, "omit_one_core": omitted(maxima, score)}
    return field_data, digests, np.stack([listed, forced, missing])


def build_result(root: Path = ROOT) -> Record:
    jobs = [(root, field) for field in FIELDS]
    records = ordered_map(detector, jobs, min_items=2)
    fields = {field: r[0] for field, r in zip(FIELDS, records, strict=True)}
    digests = {key: val for _, d, _ in records for key, val in d.items()}
    listed, forced, missing = np.stack([r[2] for r in records], axis=1)
    sites = lattice()
    totals = listed.sum(axis=(0, 2)).tolist()
    require(tuple(totals) == EXPECTED, f"record 25 listed totals differ: {totals}")
    camera1 = [fields[f]["omit_one_core"]["threshold_for_63_cores"][9] for f in ("1/3", "1/4")]
    return {
        "inputs_sha256": digests,
        "sector": 19,
        "camera_ccd": fields,
        "all_detectors_by_box_px": {
            s: cells(sites, listed[:, j], forced[:, j], missing[:, j]) for j, s in enumerate(SIZES)
        },
        "rule": "Printed peak minus fitted median maximum T > 0.00055. Forced score > T separately.",
        "intervals": "95% Wilson reference under independent common-probability trials at fixed T.",
        "omissions": "64 paired refits per detector on 252 retained sites. Also report T for a 64-core footprint.",
        "camera1_9_over_15_positive_every_omission": all(a["gain_over_15_range"][0] > 0 for a in camera1),
        "selection": {
            "scope": "Fixed grid after star subtraction. Zero intrinsic velocity. Matched PSF. Integer sites.",
            "flux_unit_e_s": 0.91,
            "endpoint": "listed peak within two pixels at t0",
            "density": None,
            "unmeasured": ["pre-subtraction losses", "area and rate weights", "vetting", "follow-up selection"],
        },
        "matched_pilot": pilot(),
    }


def validate(result: Record) -> None:
    for data in result["camera_ccd"].values():
        for arm in data["box_px"].values():
            c = arm["cells"][-1]
            require(
                c["unlisted"] + c["listed"] + arm["below_rounding_band"] + arm["rounding_band"] == c["planted"],
                "peak outcomes do not partition the injections",
            )
    selection = result["selection"]
    require(selection["density"] is None and selection["unmeasured"], "incomplete policy cannot support a density")
    require(result["matched_pilot"]["sites_x_factors_x_phases_x_tracks_per_detector"] == 384, "pilot design differs")


def self_test() -> None:
    values = np.arange(5.0)
    cut = threshold(*fit(values), 5)
    require(abs(threshold(*fit(values + 10), 5) - cut - 10) < 1e-12, "threshold translation")
    try:
        fit(np.ones(5))
    except ValueError as exc:
        require(str(exc) == "constant maxima", "wrong failure on a constant fit")
    else:
        raise ValueError("accepted constant maxima")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tables-root", type=Path, default=ROOT)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--check", type=Path)
    modes.add_argument("--out", type=Path)
    modes.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    result = build_result(args.tables_root)
    validate(result)
    encoded = (json.dumps(result, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    if args.check:
        require(args.check.read_bytes() == encoded, "selection record differs from its recomputation")
    else:
        args.out.write_bytes(encoded)


if __name__ == "__main__":
    main()
