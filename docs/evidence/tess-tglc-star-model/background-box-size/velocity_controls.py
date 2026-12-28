"""Test field and local extrema on the retained four-track phase diagnostics."""

import argparse
import csv
import json
import re
from pathlib import Path

import numpy as np

FIELDS = ("13", "14", "32")


def reduce_draws(rows):
    """Collapse four tracks to one maximum per core. Separate the white control."""
    names = ["data", "white", *(f"phase{i:02}" for i in range(1, 20))]
    if [r["kind"] for r in rows] != names:
        raise ValueError("incomplete or reordered images")
    phases = [r["phase"] for r in rows[2:]]
    if any(r["phase"] is not None for r in rows[:2]):
        raise ValueError("unexpected phase on data or white image")
    if (
        any(not isinstance(tag, str) or not re.fullmatch("[0-9a-f]{64}", tag) for tag in phases)
        or len(set(phases)) != 19
    ):
        raise ValueError("invalid phase identifiers")
    for r in rows:
        if type(r["finite"]) is not int or r["finite"] <= 0 or any(type(c) is not int for c in r["coverage"]):
            raise ValueError("invalid support counts")
        if r["coverage"] != rows[0]["coverage"] or r["finite"] != rows[0]["finite"]:
            raise ValueError("changed support")
    coverage = np.asarray(rows[0]["coverage"])
    if coverage.shape != (4,) or not np.all((coverage > 0) & (coverage <= 2048**2)):
        raise ValueError("empty support")
    maxima = np.asarray([r["core_max"] for r in rows], dtype=float)
    if maxima.shape != (21, 4, 8, 8) or not np.isfinite(maxima).all():
        raise ValueError("invalid core maxima")
    if not np.array_equal(maxima.max(axis=(2, 3)), [r["maxima"] for r in rows]):
        raise ValueError("inconsistent maximum")
    if np.unique(maxima, axis=0).shape[0] != 21:
        raise ValueError("duplicate diagnostic image")
    return maxima.max(axis=1).reshape(21, 64)


def spatial_ranks(images):
    """Compare complete images symmetrically. A tied core maximum has no unique winner."""
    images = np.asarray(images, dtype=float)
    if images.shape != (20, 64) or not np.isfinite(images).all():
        raise ValueError("expected one data image and 19 complete phase fields")
    high = (images[:, None, :] > images[None, :, :]).sum(axis=1) == 19
    low = (images[:, None, :] < images[None, :, :]).sum(axis=1) == 19
    counts = (high | low).sum(axis=1)
    maxima = images.max(axis=1)
    return {
        "field_rank": int(np.count_nonzero(maxima >= maxima[0])),
        "high": int(high[0].sum()),
        "low": int(low[0].sum()),
        "outside": int(counts[0]),
        "phase_min": int(counts[1:].min()),
        "phase_max": int(counts[1:].max()),
        "outside_rank": int(np.count_nonzero(counts >= counts[0])),
    }


def extract(root):
    used = set()
    for field in FIELDS:
        path = root / f"sim{field}" / "draws.jsonl"
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        values = reduce_draws(rows)
        for r, cores in zip(rows, values, strict=True):
            if r["phase"]:
                if r["phase"] in used:
                    raise ValueError("repeated phase across detectors")
                used.add(r["phase"])
            yield [field, r["kind"], *cores]


def check_maxima(field, images):
    source = Path(__file__).resolve().parent / "whole-ccd" / "phase.tsv"
    with source.open() as handle:
        (ref,) = [r for r in csv.DictReader(handle, delimiter="\t") if r["metric"] == "maximum" and r["ccd"] == field]
    data, white, *phases = images.max(axis=1)
    values = data, white, min(phases), np.median(phases), max(phases)
    if any(
        float(f"{value:.7g}") != float(ref[key])
        for key, value in zip(("observed", "white", "min", "median", "max"), values, strict=True)
    ):
        raise ValueError("phase maxima disagree")
    if sum(v >= data for v in phases) != int(ref["n_ge_observed"]):
        raise ValueError("changed field rank")


def summarize(path):
    with path.open() as source:
        rows = list(csv.reader(source, delimiter="\t"))
    names = ["data", "white", *(f"phase{i:02}" for i in range(1, 20))]
    if [r[:2] for r in rows] != [[f, name] for f in FIELDS for name in names]:
        raise ValueError("incomplete control table")
    for field in FIELDS:
        images = np.array([r[2:] for r in rows if r[0] == field], float)
        if images.shape != (21, 64) or not np.isfinite(images).all():
            raise ValueError("incomplete control rows")
        check_maxima(field, images)
        values = np.delete(images, 1, axis=0)
        print(field, spatial_ranks(values), "white maximum", images[1].max())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    parser.add_argument("--extract", type=Path)
    args = parser.parse_args()
    if args.extract:
        records = list(extract(args.extract))
        with args.table.open("x") as out:
            csv.writer(out, delimiter="\t", lineterminator="\n").writerows(records)
    summarize(args.table)
