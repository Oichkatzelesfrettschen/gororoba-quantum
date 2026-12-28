"""Compare clipped and unclipped locations at fixed detections under two phase assignments."""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path

import numpy as np

from . import guarded_velocity as gv
from . import moving_plants as mp
from . import pixel_localization as px
from . import position_transfer as pt
from . import velocity_coverage as vc
from . import velocity_refinement as vr
from .field_reader import require

DIGESTS = {
    "fixed": "6e5a93232ab1487aea22b899d8b0479c9980864366b0bdffa12340d666599c45",
    "swapped": "1268560c6dee3f9e406a942ef44a93b66258a0fbc46dca1d2a69d89cca1593bd",
}


def centers():
    """Select evenly spaced ranks after excluding the seven previous patch grids."""
    gv.check_spacing()
    old = mp.SITES + px.SITES + pt.SITES + vc.SITES + vr.SITES + gv.HELD + gv.GUARDED

    def separate(a, b):
        return abs(a[0] - b[0]) > 2 * mp.HALF or abs(a[1] - b[1]) > 2 * (mp.HALF + mp.BLEED_HALF)

    grid = itertools.product(range(150, 1951, 100), repeat=2)
    candidates = [p for p in grid if all(separate(p, q) for q in old)]
    require(len(candidates) >= 36, "insufficient sites")
    chosen = tuple(candidates[j] for j in np.linspace(0, len(candidates) - 1, 36).round().astype(int))
    require(all(separate(p, q) for i, p in enumerate(chosen) for q in chosen[:i]), "overlap")
    return chosen


def path_audit(matched, row, bank, truth, dt, live, use_fit):
    """Measure the selected path and alternatives after the detector and fit have decided."""
    bins, f, w, tracks = matched
    require(
        len(live) >= 2
        and live[0] >= 0
        and live[-1] < len(dt) - 1
        and dt[-1] == 0
        and np.all(np.diff(live) > 0)
        and np.all(np.diff(dt[live]) > 0),
        "native epochs",
    )
    require(bins == row["bins"], "bin mismatch")
    clipped = mp.blind.score_images(f, w)
    scores, idx, paths = mp.bank_scores(clipped, w, tracks)
    weights = w[idx]
    bounded = mp.HUBER_C * np.sqrt(weights)
    saturated = (clipped[idx] == bounded).all(axis=-1)
    ceiling = bounded.sum(axis=-1) / np.sqrt(weights.sum(axis=-1))
    require(np.all(scores <= ceiling + 1e-12), "upper bound")
    require(np.allclose(scores[saturated], ceiling[saturated], atol=1e-12, rtol=0), "equality")
    best = np.unravel_index(scores.argmax(), scores.shape)
    require(int(best[0]) == row["huber"]["motion"] and mp.OFFSETS[best[1]].tolist() == row["huber"]["offset"], "peak")
    require(float(scores[best]) == row["huber"]["score"], "peak score")
    distinct = len(np.unique(paths[saturated].reshape(-1, len(bins) * 2), axis=0))
    scaled = mp.blind.score_images(f, w, c=np.inf)
    require(np.allclose(np.clip(scaled[idx], -bounded, bounded), clipped[idx], atol=1e-12, rtol=1e-12), "frame scale")
    unbounded = px.peak(scaled, w, tracks)[0]
    peaks = dict(robust=row["huber"], unbounded=unbounded, raw=row["raw"])
    indices = np.r_[live, len(dt) - 1]
    estimates = {key: bank[p["motion"], indices] + p["offset"] for key, p in peaks.items()}
    estimates["issued"] = estimates["raw"]
    if use_fit:
        par = np.asarray(row["fit"]["parameters"])
        require(par.ndim == 1 and par.size >= 4 and np.isfinite(par[:4]).all(), "fit parameters")
        estimates["issued"] = estimates["raw"] + par[:2] + dt[indices, None] * par[2:4]
    errors = {key: px.errors(value, truth[indices], dt[live[-1]] - dt[live[0]]) for key, value in estimates.items()}
    for key in ("raw", "issued"):
        require(abs(errors[key]["velocity_error_px_day"] - row[key + "_error"]) < 1e-10, "endpoint")
    return dict(
        saturated=int(saturated.sum()),
        distinct=distinct,
        top_saturated=bool(saturated[best]),
        filled=float(scores[best] / ceiling[best]),
        bins=len(bins),
        **errors,
        epochs=len(live),
    )


def replay(root, name):
    require(name in DIGESTS, "unknown phase assignment")
    phases = pt.PHASES if name == "fixed" else pt.PHASES[::-1]
    data = gv.run_schedule(root, centers(), guarded=True, phases=phases, audit=path_audit)
    return dict(**data, phases=phases, motions=pt.MOTIONS)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("assignment", choices=DIGESTS)
    parser.add_argument("--data", required=True, type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    name = args.assignment
    output = json.dumps(replay(args.data, name), allow_nan=False, indent=2).encode()
    if args.check:
        require(output == gv.frozen(f"phase-{name}.json", DIGESTS[name]), "changed phase replay")
    else:
        sys.stdout.buffer.write(output)


if __name__ == "__main__":
    main()
