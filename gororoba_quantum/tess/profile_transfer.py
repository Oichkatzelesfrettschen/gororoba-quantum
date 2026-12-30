"""Separate source profile and flux effects at fixed Sector 19 seeds on paired detections."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

import parallel

from . import trajectory_support as ts
from .field_reader import require

# White background, continuous normalized Gaussians. The cross term scales as (1 + 2**2)**-2.
INFORMATION = 0.7**2 + 2 * 0.7 * 0.3 * (2 / 5) ** 2 + 0.3**2 / 16
DIGEST = "7185eeb5bda3e2e412f1a04f1dd2e4c5f229d48609194dcd1e8d38e856f50f5e"


def experiment(item):
    job, site = item
    ts.check_paths(job, site, "wings")
    i, frames, mask, bank, sources, labels, t, dt = job
    spans = ts.intervals(labels, len(t))
    live = np.flatnonzero(np.isin(labels, site["bins"]))
    use = np.r_[live, len(dt) - 1]
    rows = []
    for row in site["rows"]:
        if row["outcome"] != "detected":
            continue
        name, j, width = row["name"], row["motion"], row["width"]
        truth = sources[j] + ts.pt.PHASES[(j + (name == "swapped")) % 2]
        raw = row["raw"]
        track = bank[raw["motion"]] + raw["offset"]
        seed, path = track[: len(t)], track[len(t) :]
        results = []
        for factor in (1.0, 1 / np.sqrt(INFORMATION)):
            flux = factor * row["flux"]
            core = ts.pt.plant(frames, truth[:-1], 0.7 * flux, width)
            planted = ts.pt.plant(core, truth[:-1], 0.3 * flux, 2 * width)
            cube = ts.combine(planted, spans, mask)
            for matched in (False, True):
                par = ts.refine(cube, seed, t, wings=matched)
                if not matched and factor == 1:
                    require(par == row["par"], "baseline fit drift")
                fitted = path if par is None else path + par[:2] + dt[:, None] * par[2:4]
                radius = np.linalg.norm(fitted[use] - truth[use], axis=1).max()
                results.append([float(radius), None if par is None else par[4] / flux])
        rows.append([name, j, width, results])
    return dict(site=i, rows=rows)


def run(root):
    data = (ts.px.PROTOCOL.parent / "trajectory-support/wings.json").read_bytes()
    require(hashlib.sha256(data).hexdigest() == DIGEST, "wing inputs")
    output = []
    for start, batch in enumerate(json.loads(data)):
        jobs = []
        for job, meta in ts.load(root, batch["positions"]):
            require(meta == batch["inputs"], "pixel identity")
            i = job[0]
            jobs.append(((16 * start + i, *job[1:]), batch["results"][i]))
        output.extend(parallel.ordered_map(experiment, jobs, min_items=2))
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    print(json.dumps(run(parser.parse_args().data), allow_nan=False, separators=(",", ":")))
