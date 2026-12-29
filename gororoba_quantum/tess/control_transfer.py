"""Measure sensitivity to shared background controls on the retained Sector 19 designs."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

import parallel

from . import trajectory_support as ts
from .field_reader import require

ROOT = ts.px.PROTOCOL.parent / "trajectory-support"
SPREAD = "7bae375e029ef47f6f48ee5d663f941063513e2dfb770b060fb316071793fd52"


def disjoint_scores(training, held, controls):
    """Use each common-support patch once. Exclude every evaluation site from the calibration set."""
    positions = [p for p, _ in training]
    require(len(set(positions)) == len(positions) and len(set(held)) == len(held), "duplicate position")
    excluded = set(held)
    scores = []
    for point, site in training:
        if point in excluded or site.get("controls") != controls:
            continue
        require(all(ts.disjoint(point, other) for other in held), "overlapping support")
        scores.append(site["null"]["score"])
    require(len(scores) >= 99 and np.isfinite(scores).all(), "insufficient tail resolution")
    return scores


def extra_fits(pair):
    """Refit only new admissions after omitting the specified background."""
    job, site, controls = pair
    i, _, mask, _, _, labels, t, dt = job
    require(site["site"] == i and ts.mp.tail(site["null"]["score"], controls) > 0.05, "blank veto")
    spans = ts.intervals(labels, len(t))
    live = np.flatnonzero(np.isin(labels, site["bins"]))
    null = dict(bins=site["bins"], available=True, huber=site["null"])
    results = []
    for index, row in enumerate(site["rows"]):
        if "audit" in row or ts.mp.tail(row["score"], controls) > 0.05:
            continue
        item = (row["name"], row["motion"], row["width"], row["flux"])
        extra = ts.injection(
            item,
            job=job,
            detector=ts.footprint if site["expanded"] else ts.gv.detect,
            null=null,
            controls=controls,
            kind="spread",
            spans=spans,
            live=live,
            indices=np.r_[live, len(dt) - 1],
            span=dt[live[-1]] - dt[live[0]],
        )
        require(extra["score"] == row["score"] and extra["outcome"] == "detected", "changed detection")
        results.append([i, index, extra])
    return results


def run(root):
    data = (ROOT / "spread.json").read_bytes()
    require(hashlib.sha256(data).hexdigest() == SPREAD, "spread inputs")
    (group,) = json.loads(data)
    jobs = []
    for job, meta in ts.load(root, group["positions"], ts.MOTIONS):
        require(meta == group["inputs"], "pixel identity")
        jobs.append((job, group["results"][job[0]]))

    def refit(slot):
        work = []
        for job, site in jobs:
            controls = site["controls"].copy()
            controls.pop(slot)
            work.append((job, site, controls))
        return [row for batch in parallel.ordered_map(extra_fits, work, min_items=2) for row in batch]

    result = refit(18)
    require(result == refit(29), "omission changes fitted paths")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    print(json.dumps(run(parser.parse_args().data), allow_nan=False, separators=(",", ":")))
