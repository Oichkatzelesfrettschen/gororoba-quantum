#!/usr/bin/env python3
"""Compare the affine sector 19 prefilter of the cross-sector scorer with the exact admission test, slab by slab.

Usage: blind_s19_ccd3_prefilter_check.py STRIPS WORLD_OUT JSON_OUT [--space wide] [--samples 200000]
STRIPS holds the strip directories and WORLD_OUT the saved sector 19 field and Horizons table of a family run. Each slab
draws the same Halton points in its unit cube. An admitted point is lost when its affine deviation exceeds the prefilter
radius, or when its slab has no finite lattice generators. The member estimate is the cube's lattice points times the
admitted fraction."""

from __future__ import annotations

import argparse
import functools
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "gororoba_quantum"))
import blind_s19_ccd3_cross_score as cs  # noqa: E402

import parallel  # noqa: E402


def check_slab(frame, slab, sky19, ref, later, samples, device=None, scorable=None):
    """One slab's row: admitted points, points the affine model would drop, and its largest error over admitted ones."""
    dims = frame.space.dims
    row = {"distance_au": list(frame.space.slabs[slab]), "samples": samples}
    row["center_feasible"] = bool(np.isfinite(frame.params_from_unit(slab, np.zeros((1, dims)))).all())
    u = cs.halton(samples, dims)
    P = frame.params_from_unit(slab, u)
    ok = cs.admit(frame, sky19, ref, P, device)
    row.update(finite=int(np.isfinite(P).all(axis=1).sum()), admitted=int(ok.sum()))
    try:
        gen, _, _ = cs.generators(frame, slab, later, device)
    except cs.InfeasibleSlab:
        return {**row, "infeasible": True} | ({"lost_without_lattice": row["admitted"]} if ok.any() else {})
    bins, offset, response = cs.prefilter_model(frame, slab, sky19, ref, device)
    row["model_finite"] = bool(np.isfinite(offset).all() and np.isfinite(response).all())
    row["generators_finite"] = bool(np.isfinite(gen).all())
    # A corner probe far off a strip overflows its pixel polynomial, so the slab has no lattice count.
    cells = float(2.0**dims / abs(np.linalg.det(gen))) if row["generators_finite"] else None
    row["lattice_points_in_cube"] = cells
    row["admitted_members_estimate"] = None if cells is None else cells * row["admitted"] / samples
    if ok.any() and not row["generators_finite"]:
        row["lost_without_lattice"] = row["admitted"]
    if ok.any():
        affine = (u[ok] @ response + offset[None, :]).reshape(-1, len(bins), 2)
        exact = cs.to_numpy(sky19.track(frame, P[ok], device))[:, bins, :] - ref[None, bins, :]
        reach = np.linalg.norm(affine, axis=2).max(axis=1)
        row["dropped_by_prefilter"] = int((~(reach <= cs.ADMIT_PX + cs.PREFILTER_SLACK_PX)).sum())
        row["largest_affine_reach_px"] = float(reach.max())
        row["largest_affine_error_px"] = float(np.linalg.norm(affine - exact, axis=2).max())
        if scorable is not None:
            s59, s73 = scorable(P[ok])
            row.update(tested_59=int(s59.sum()), tested_73=int(s73.sum()), tested_both=int((s59 & s73).sum()))
    return row


def lost_points(rows) -> int:
    """Admitted points the family build would lose: dropped by the prefilter, or in a slab without a usable lattice."""
    return sum(r.get("lost_without_lattice", r.get("dropped_by_prefilter", 0)) for r in rows)


@functools.lru_cache(maxsize=1)
def load_world(strips: Path, world_out: Path, space: str, device):
    """The retained world with its reference track and later skies; a pool worker opens the files itself, once."""
    world = cs.World(strips, None, cs.SPACES[space], world_out, fetch=False)
    ref = cs.to_numpy(world.sky19.track(world.frame, cs.reference_params(world.frame), device))[0]
    return world, ref, [world.skies[world.space.strips[s][-1]] for s in (59, 73)]


def slab_row(task):
    """check_slab on one (strips, world_out, space, samples, device, slab) of the retained world."""
    strips, world_out, space, samples, device, slab = task
    world, ref, later = load_world(strips, world_out, space, device)
    return check_slab(
        world.frame, slab, world.sky19, ref, later, samples, device, lambda Q: cs.scorable_flags(world, Q, device)
    )


def slab_rows(strips: Path, world_out: Path, space: str, samples: int, device=None):
    """Every slab's row in slab order: worker processes on the CPU path, one after another on a CUDA device."""
    tasks = [(strips, world_out, space, samples, device, s) for s in range(len(cs.SPACES[space].slabs))]
    if device is not None:
        return [slab_row(task) for task in tasks]
    return parallel.ordered_map(slab_row, tasks, min_items=2)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("strips", type=Path)
    parser.add_argument("world_out", type=Path)
    parser.add_argument("json_out", type=Path)
    parser.add_argument("--space", choices=sorted(cs.SPACES), default="wide")
    parser.add_argument("--samples", type=int, default=200_000)
    args = parser.parse_args(argv)
    device = cs.torch_device()
    rows = slab_rows(args.strips, args.world_out, args.space, args.samples, device)
    result = {
        "space": args.space,
        "radius_px": cs.ADMIT_PX + cs.PREFILTER_SLACK_PX,
        "device": device or "numpy",
        "slabs": rows,
    }
    args.json_out.write_text(json.dumps(result, indent=1, allow_nan=False) + "\n")
    lost = lost_points(rows)
    for s, r in enumerate(rows):
        print(s, json.dumps(r))
    print(f"admitted points lost: {lost}")
    return 1 if lost else 0


if __name__ == "__main__":
    raise SystemExit(main())
