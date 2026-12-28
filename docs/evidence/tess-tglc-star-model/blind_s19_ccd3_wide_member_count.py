"""Admitted lattice-point count of each slab of a cross-sector family, coarse axes enumerated by plane; score-free.

The record's sizing counts a slab's admitted lattice points as the cube volume over |det G| times the admitted fraction
of continuum Halton points, so it treats every lattice axis as a continuum. Along an axis whose cube extent spans few
lattice planes that integral differs from the count of the planes themselves. Here each coarse coordinate takes every
integer value whose plane meets the cube, and within each plane the fine lattice coordinates are integrated by Halton
points over their bounding box: a point's weight is the box volume in lattice coordinates over the sample count, since
the fine lattice has one point per unit volume there. With no coarse axis the estimate is the sizing's integral; with
every axis coarse it is an exact count. The standard error is the binomial error of each plane's admitted fraction,
as for independent points, summed in quadrature; Halton points usually beat it, unproven here, and a plane that admits
no sample reports zero error.

    python3 blind_s19_ccd3_wide_member_count.py ROOT FIELD --space wide --out count.json
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import blind_s19_ccd3_cross_score as cs  # noqa: E402


def lattice_extent(G: np.ndarray) -> np.ndarray:
    """Half-width of the unit cube |u| <= 1 along each lattice coordinate n = G^-1 u."""
    return np.abs(np.linalg.inv(G)).sum(axis=1)


def coarse_axes(extent: np.ndarray, coarse_planes: float) -> np.ndarray:
    """Axes whose cube extent spans fewer than coarse_planes lattice planes."""
    return np.flatnonzero(2.0 * extent < coarse_planes)


def plane_values(extent: np.ndarray, coarse: np.ndarray, limit: int) -> list[tuple[int, ...]]:
    """Every integer assignment of the coarse coordinates inside the cube's extent; ValueError above limit planes."""
    ranges = [range(-int(np.floor(extent[k])), int(np.floor(extent[k])) + 1) for k in coarse]
    total = math.prod(len(r) for r in ranges)
    if total > limit:
        raise ValueError(f"{total} planes exceed {limit}")
    return [tuple(c) for c in itertools.product(*ranges)]


def plane_count(
    world, slab, G, ref, coarse, fine, values, extent, x, device, admit=None
) -> tuple[float, float, int, int]:
    """Admitted-point estimate of one plane from the slab's points x in [-1, 1]^len(fine): (count, standard error,
    in-cube samples, admitted samples). admit replaces cs.admit (geometry_admit)."""
    frame, sky19 = world.frame, world.sky19
    dims, samples = G.shape[0], len(x)
    n = np.zeros((samples, dims))
    n[:, coarse] = np.asarray(values, np.float64)[None, :]
    n[:, fine] = x * extent[fine][None, :]
    u = n @ G.T
    inside = (np.abs(u) <= 1.0).all(axis=1)
    if not inside.any():
        return 0.0, 0.0, 0, 0
    ok = (admit or cs.admit)(frame, sky19, ref, frame.params_from_unit(slab, u[inside]), device)
    k = int(ok.sum())
    volume = float(np.prod(2.0 * extent[fine])) if len(fine) else 1.0
    p = k / samples
    if not len(fine):
        return float(k > 0), 0.0, int(inside.sum()), k
    return volume * p, volume * float(np.sqrt(p * (1.0 - p) / samples)), int(inside.sum()), k


def geometry_admit(lib: Path, device, guard: float | None = None):
    """cs.admit through geometry.cu: Kepler nodes, interpolation, projection and each member's largest distance from
    the reference track in one launch. The wide fused unit's geometry records hold its decisions equal to cs.admit's
    on slabs 2 and 4; rows with a non-finite parameter fail, as in cs.admit, and never reach the kernel. With GUARD, the
    float32 kernels run first and a member within GUARD px of ADMIT_PX, or with a large Kepler residual, reruns in
    float64."""
    import blind_s19_ccd3_wide_fused_unit as fu
    import torch

    geo, state = fu.load_geometry(lib), dict[str, Any]()

    def admit(frame, sky19, ref, P, device_=None, chunk=1 << 16):
        P = np.asarray(P, np.float64)
        finite = np.isfinite(P).all(axis=1)
        key = np.asarray(ref, np.float64).tobytes()
        if state.get("key") != key:
            sky19.torch_track(frame, P[finite][:1], device)
            state.update(key=key, tracker=fu.GeometryTracker(geo, sky19.tracker))
            state["ref"] = torch.as_tensor(np.asarray(ref, np.float64), device=device)
        rows = np.flatnonzero(finite)
        ok = np.zeros(len(P), bool)
        for a in range(0, len(rows), chunk):
            r = rows[a : a + chunk]
            Pr = torch.as_tensor(P[r], device=device)
            if guard is None:
                worst = state["tracker"].run(frame, Pr, state["ref"])
            else:
                worst, _ = state["tracker"].run_guarded(frame, Pr, state["ref"], guard)
            ok[r] = cs.to_numpy(worst <= cs.ADMIT_PX)
        return ok

    return admit


def slab_count(world, slab, coarse_planes, samples, device, max_planes, log, admit=None) -> dict[str, Any]:
    frame, sky19, space = world.frame, world.sky19, world.space
    ref = sky19.track(frame, cs.reference_params(frame), device)[0]
    later = [world.skies[space.strips[s][-1]] for s in (59, 73)]
    G, sing, steps = cs.generators(frame, slab, later, device)
    G = np.asarray(G, np.float64)
    if not np.isfinite(G).all():
        raise SystemExit(f"slab {slab}: the lattice generators are not finite")
    extent = lattice_extent(G)
    coarse = coarse_axes(extent, coarse_planes)
    fine = np.setdiff1d(np.arange(G.shape[0]), coarse)
    try:
        values = plane_values(extent, coarse, max_planes)
    except ValueError as err:
        raise SystemExit(f"slab {slab}: {err} (--max-planes)") from None
    started = time.time()
    # One point set serves every plane: the fine coordinates do not depend on the plane.
    x = cs.halton(samples, max(len(fine), 1), 1)[:, : len(fine)]  # in [-1, 1]
    total, var, planes = 0.0, 0.0, []
    for c in values:
        count, se, inside, k = plane_count(world, slab, G, ref, coarse, fine, c, extent, x, device, admit)
        total += count
        var += se * se
        planes.append({"coarse": list(c), "count": count, "se": se, "inside": inside, "admitted_samples": k})
    info = {
        "slab": slab,
        "unit_steps": [float(s) for s in steps],
        "planes_spanned": [float(2.0 * e) for e in extent],
        "coarse_axes": [int(k) for k in coarse],
        "det_G": float(abs(np.linalg.det(G))),
        "samples_per_plane": samples,
        "count": total,
        "se": float(np.sqrt(var)),
        "planes": planes,
        "sec": round(time.time() - started, 1),
    }
    log(f"slab {slab}: coarse axes {info['coarse_axes']}, {len(values)} planes, count {total:.4e} +- {info['se']:.2e}")
    return info


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("root", type=Path, help="strip root (one directory per strip key)")
    ap.add_argument("field", type=Path, help="directory with field19.npz and the Horizons tables of the record")
    ap.add_argument("--space", choices=sorted(cs.SPACES), required=True)
    ap.add_argument("--slabs", help="comma-separated slab indices (default: every slab)")
    ap.add_argument("--coarse-planes", type=float, default=8.0, help="an axis spanning fewer planes is enumerated")
    ap.add_argument("--samples", type=int, default=400_000, help="Halton points per plane")
    ap.add_argument("--max-planes", type=int, default=256)
    ap.add_argument("--geometry", type=Path, help="directory holding libgeometry.so: admission through geometry.cu")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    if a.samples < 1 or a.coarse_planes < 0:
        ap.error("--samples is positive and --coarse-planes non-negative")
    import torch

    torch.set_num_threads(4)
    device = cs.torch_device()
    space = cs.SPACES[a.space]
    world = cs.World(a.root, None, space, a.field, fetch=False)
    chosen = [int(x) for x in a.slabs.split(",")] if a.slabs else list(range(len(space.slabs)))
    admit = geometry_admit(a.geometry, device) if a.geometry else None
    started, slabs = time.time(), []
    for slab in chosen:
        try:
            slabs.append(slab_count(world, slab, a.coarse_planes, a.samples, device, a.max_planes, print, admit))
        except cs.InfeasibleSlab:
            slabs.append({"slab": slab, "infeasible": True})
    out = {"space": a.space, "coarse_planes": a.coarse_planes, "geometry_kernel": a.geometry is not None}
    out |= {"slabs": slabs, "sec": round(time.time() - started, 1)}
    a.out.write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
