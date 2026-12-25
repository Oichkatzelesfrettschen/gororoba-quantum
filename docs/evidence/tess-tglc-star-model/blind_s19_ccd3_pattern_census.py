"""Member-weighted mean shift-class size of a cross-sector family from a uniform lattice sample; score-free.

A pattern-stack scorer pays one correlation image per distinct shift-normalized pattern (the census of
blind-s19-ccd3-narrow-census-results.md), so its gain over the gather scorer is bounded by the class sizes. This script
estimates K_w = sum_c k_c^2 / N, the class size seen by a uniformly chosen member, without enumerating the family.

Sampling: a draw u uniform in the slab's unit cube widened by half a lattice cell along each axis, rounded to the slab
lattice in lattice coordinates, lands on each lattice point of the unit cube with probability q = |det G| / volume,
since the cell of every such point lies inside the widened box. Draws outside the cube, the affine prefilter, the
sector 19 admission or both later sectors are dropped, exactly as enumerate_slab admits a single cell, so the distinct
surviving points are a sample of the family with inclusion probability pi_s = 1 - (1 - q)^M per point. Within a slab the
draws are multinomial, so a pair of distinct points enters with probability 1 - 2(1 - q)^M + (1 - 2q)^M, about
M(M - 1) q^2, which is below pi_a pi_b by a relative 1/M: at most 3.0e-7 in the wide slabs and 3.2e-6 in the narrow
calibration.

Estimator: a class of k sampled-from members holds k(k - 1) ordered pairs, and an ordered pair of distinct points
enters the sample with probability pi_a pi_b up to that factor, so sum over sampled ordered same-class pairs of
1 / (pi_a pi_b) estimates sum_c k_c (k_c - 1) with a relative bias of 1/M or less,
and sum of 1 / pi over the sample estimates N (Horvitz-Thompson).

With --family, every sampled point is also checked against that family's lattice keys, and the family's members are
hashed in full, so the sampled K_w meets the exact one on a family where both exist.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "gororoba_quantum"))
import blind_s19_ccd3_cross_score as cs  # noqa: E402

import qrng_seeds  # noqa: E402

REALIZATIONS = 1000
NULL_MAX_BOX = (2 * cs.NULL_MAX_PX + 1) ** 2
UNCOVERED = -(1 << 40)


def _signed(v: int) -> int:
    return v - (1 << 64) if v >= 1 << 63 else v


MULT = (_signed(0x9E3779B97F4A7C15), _signed(0xC2B2AE3D27D4EB4F))
INIT = (_signed(0xCBF29CE484222325), _signed(0x84222325CBF29CE4))


def class_moments(classes: np.ndarray, weights: np.ndarray) -> dict[str, Any]:
    """Horvitz-Thompson moments of a sample: classes is one id per sampled member, weights its 1 / pi.

    Returns n (sampled members), n_hat (estimated members), pairs_hat (estimated sum of k(k - 1)), k_w (estimated
    sum k^2 / N), colliding (sampled classes holding two or more members) and pairs (sampled unordered pairs)."""
    classes, weights = np.asarray(classes), np.asarray(weights, np.float64)
    if classes.shape != weights.shape or classes.ndim != 1:
        raise ValueError("classes and weights must be equal one-dimensional arrays")
    if not len(classes):
        raise ValueError("an empty sample estimates nothing")
    if (weights < 1.0).any() or not np.isfinite(weights).all():
        raise ValueError("a weight 1 / pi is finite and at least 1")
    order = np.argsort(classes, kind="stable")
    c, w = classes[order], weights[order]
    starts = np.flatnonzero(np.concatenate([[True], c[1:] != c[:-1]]))
    s1 = np.add.reduceat(w, starts)
    s2 = np.add.reduceat(w * w, starts)
    sizes = np.diff(np.concatenate([starts, [len(c)]]))
    pairs_hat = float((s1 * s1 - s2).sum())
    n_hat = float(w.sum())
    return {
        "n": int(len(c)),
        "n_hat": n_hat,
        "pairs_hat": pairs_hat,
        "k_w": (pairs_hat + n_hat) / n_hat,
        "colliding": int((sizes >= 2).sum()),
        "pairs": int((sizes * (sizes - 1) // 2).sum()),
        "largest": int(sizes.max()),
        "classes": int(len(starts)),
    }


def interval(draws: list[float], colliding: int) -> list[float | None]:
    """(2.5, 50, 97.5) percentiles of bootstrap draws of K_w. A sample with no class of two sampled members resamples
    nothing, so every draw reads 1; the upper end is then unbounded (None), since a family of large classes can leave
    every pair unsampled."""
    lo, mid, hi = (float(x) for x in np.percentile(draws, [2.5, 50.0, 97.5]))
    return [lo, mid, hi if colliding else None]


def require_finite_model(slab: int, offset: np.ndarray, response: np.ndarray) -> None:
    """Refuse a slab whose affine prefilter model is not finite: every comparison with NaN fails, so the slab would read
    as empty when it went unsampled."""
    if not (np.isfinite(offset).all() and np.isfinite(response).all()):
        raise SystemExit(f"slab {slab}: the prefilter model is not finite; leave the slab out of --slabs")


def bootstrap_k_w(classes: np.ndarray, weights: np.ndarray, rng: np.random.Generator, reps: int) -> list[float | None]:
    """Poisson bootstrap over the sampled classes of K_w: (2.5, 50, 97.5) percentiles."""
    order = np.argsort(classes, kind="stable")
    c, w = np.asarray(classes)[order], np.asarray(weights, np.float64)[order]
    starts = np.flatnonzero(np.concatenate([[True], c[1:] != c[:-1]]))
    s1, s2 = np.add.reduceat(w, starts), np.add.reduceat(w * w, starts)
    per = s1 * s1 - s2
    hit = np.flatnonzero(per > 0)
    n_hat = float(w.sum())
    draws = [((rng.poisson(1.0, len(hit)) * per[hit]).sum() + n_hat) / n_hat for _ in range(reps)]
    return interval(draws, len(hit))


def speedup_bound(k_w: float, k_star: float) -> float:
    """Largest gain of any mix of per-pattern images (cost k_star member gathers each) and gathers over gathers alone.

    The cost of a class of k is at least min(k, k_star) >= k k_star / (k + k_star), so each member costs at least
    k_star / (k + k_star), which is convex in k; averaged over members (who see class size k with weight k / N), Jensen
    over a uniformly chosen member the mean cost per member is at least k_star / (K_w + k_star)."""
    return (k_w + k_star) / k_star


def pattern_hashes(tr, ny: int, nx: int):
    """Two 64-bit hashes of each track's shift-normalized rounded pattern (the narrow census rule)."""
    import torch

    cover = (tr[..., 0] >= -1.5) & (tr[..., 0] <= nx - 1 + 1.5) & (tr[..., 1] >= -1.5) & (tr[..., 1] <= ny - 1 + 1.5)
    x = torch.round(torch.where(cover, tr[..., 0], 0.0)).to(torch.int64)
    y = torch.round(torch.where(cover, tr[..., 1], 0.0)).to(torch.int64)
    first = torch.argmax(cover.to(torch.int8), dim=1)
    x0, y0 = torch.gather(x, 1, first[:, None]), torch.gather(y, 1, first[:, None])
    flat = torch.where(cover, (y - y0) * 8192 + (x - x0), torch.full_like(x, UNCOVERED))
    out = []
    for m, h0 in zip(MULT, INIT, strict=True):
        h = torch.full((flat.shape[0],), h0, dtype=torch.int64, device=flat.device)
        for b in range(flat.shape[1]):
            h = h * m + flat[:, b]
            h = h ^ (h >> 29)
        out.append(h)
    return out


def strip_patterns(world, P, device, store, extra=None, on_device=False):
    """Append per tested strip the pattern hashes of members P (rows already admitted) and whether the member is
    tested in both sectors; returns the member mask (tested in either sector, the family rule)."""
    import torch

    if not len(P):
        return np.zeros(0, bool)
    tr = cs.all_tracks(world, P, device)
    codes = cs.strip_codes(world, tr)
    member = (codes[59] > 0) | (codes[73] > 0)
    both = (codes[59] > 0) & (codes[73] > 0)
    for sector, keys in world.space.strips.items():
        for i, key in enumerate(keys):
            rows = np.flatnonzero(member & (codes[sector] == i + 1))
            if not len(rows):
                continue
            ny, nx = world.skies[key].shape
            h1, h2 = pattern_hashes(torch.as_tensor(tr[key][rows], device=device), ny, nx)
            if on_device:
                store[key]["h1"].append(h1)
                store[key]["h2"].append(h2)
                store[key]["b"].append(torch.as_tensor(both[rows], device=device))
            else:
                store[key]["h1"].append(h1.cpu().numpy())
                store[key]["h2"].append(h2.cpu().numpy())
                store[key]["b"].append(both[rows])
            if extra is not None:
                store[key]["w"].append(torch.as_tensor(extra[rows], device=device) if on_device else extra[rows])
    return member


def sample_slab(world, slab, rate, gen_t, device, chunk, log, max_draws, admit_chunk=8192):
    """Distinct admitted family points of one slab drawn at inclusion rate about rate: (params, lattice n, pi, info)."""
    import torch

    frame, sky19, space = world.frame, world.sky19, world.space
    ref = sky19.track(frame, cs.reference_params(frame), device)[0]
    later = [world.skies[space.strips[s][-1]] for s in (59, 73)]
    G, _, _ = cs.generators(frame, slab, later, device)
    G = np.asarray(G, np.float64)
    cs.require_finite_generators(G)
    dims = G.shape[0]
    half = 0.5 * np.abs(G).sum(axis=1)
    box = 2.0 * (1.0 + half)
    q = abs(float(np.linalg.det(G))) / float(np.prod(box))
    draws = int(np.ceil(rate / q))
    log(f"slab {slab}: q {q:.3e}, rate {rate:.3e}, {draws} draws")
    if draws > max_draws:
        raise SystemExit(f"slab {slab}: {draws} draws exceed --max-draws {max_draws}")
    bins, offset, response = cs.prefilter_model(frame, slab, sky19, ref, device)
    require_finite_model(slab, offset, response)
    Gt = torch.as_tensor(G.T, device=device)
    Ginv_t = torch.as_tensor(np.linalg.inv(G).T, device=device)
    resp = torch.as_tensor(response, device=device)
    off = torch.as_tensor(offset, device=device)
    scale = torch.as_tensor(1.0 + half, device=device)
    radius = cs.ADMIT_PX + cs.PREFILTER_SLACK_PX
    kept, done, passes, started = [], 0, 0, time.time()
    while done < draws:
        c = min(chunk, draws - done)
        u = (torch.rand((c, dims), generator=gen_t, device=device, dtype=torch.float64) * 2.0 - 1.0) * scale
        n = torch.round(u @ Ginv_t)
        uu = n @ Gt
        ok = (uu.abs() <= 1.0 + 1e-12).all(dim=1)
        pre = torch.linalg.norm((uu @ resp + off).reshape(c, len(bins), 2), dim=2).amax(dim=1)
        ok &= pre <= radius
        cand = n[ok].to(torch.int64).cpu().numpy()
        done += c
        passes += len(cand)
        if not len(cand):
            continue
        # Exact admission per chunk keeps only admitted points on the host; a point drawn twice is merged below.
        cand = np.unique(cand, axis=0)
        adm = cs.admit(
            frame, sky19, ref, frame.params_from_unit(slab, cand.astype(np.float64) @ G.T), device, chunk=admit_chunk
        )
        kept.append(cand[adm])
    n = np.unique(np.concatenate(kept), axis=0) if kept else np.zeros((0, dims), np.int64)
    P = frame.params_from_unit(slab, n.astype(np.float64) @ G.T) if len(n) else np.zeros((0, dims))
    pi = -np.expm1(draws * np.log1p(-q))
    info = {"draws": draws, "q": q, "pi": pi, "prefilter_pass": passes, "admitted": int(len(n))}
    log(f"slab {slab}: {draws} draws, {passes} prefilter, {len(n)} admitted, {time.time() - started:.0f} s")
    return P, n, pi, info, G


def exact_moments(h) -> dict[str, Any]:
    """Class moments of a whole population from its hashes on the device: n, classes, largest, sum k^2 and K_w."""
    import torch

    _, counts = torch.unique(h, return_counts=True)
    counts = counts.to(torch.float64)
    n, s2 = float(counts.sum()), float((counts * counts).sum())
    return {"n": int(n), "classes": int(len(counts)), "largest": int(counts.max()), "k_w": s2 / n}


def exact_summary(store, world) -> dict[str, dict[str, Any]]:
    """Per strip the exact moments over members tested in either sector and in both, from hashes kept on the device."""
    import torch

    out: dict[str, dict[str, Any]] = {}
    for key, s in store.items():
        if not s["h1"]:
            out[key] = {"tested": 0}
            continue
        h1, h2, b = torch.cat(s["h1"]), torch.cat(s["h2"]), torch.cat(s["b"])
        s.clear()
        ny, nx = world.skies[key].shape
        m1, m2 = exact_moments(h1), exact_moments(h2)
        out[key] = {**m1, "k_w_h2": m2["k_w"], "classes_h2": m2["classes"], "strip_pixels": ny * nx}
        if bool(b.any()):
            e1, e2 = exact_moments(h1[b]), exact_moments(h2[b])
            out[key]["both"] = {**e1, "k_w_h2": e2["k_w"], "classes_h2": e2["classes"]}
        else:
            out[key]["both"] = {"tested": 0}
        del h1, h2, b
    return out


def sorted_member(sorted_keys, keys) -> np.ndarray:
    """Membership of keys in an ascending (memory-mapped) key array by binary search, without loading it."""
    if not len(sorted_keys):
        return np.zeros(len(keys), bool)
    idx = np.minimum(np.searchsorted(sorted_keys, keys), len(sorted_keys) - 1)
    return np.asarray(sorted_keys[idx] == keys)


def device_class_moments(h, w) -> tuple[dict[str, Any], np.ndarray]:
    """class_moments on the device for hashes h and weights w (torch tensors); also returns, per sampled class holding
    two or more members, s1^2 - s2 (its pair term) on the host, which is all bootstrap_terms needs."""
    import torch

    if h.ndim != 1 or h.shape != w.shape or not len(h):
        raise ValueError("hashes and weights must be equal non-empty one-dimensional tensors")
    if bool((w < 1.0).any()) or not bool(torch.isfinite(w).all()):
        raise ValueError("a weight 1 / pi is finite and at least 1")
    _, inverse, sizes = torch.unique(h, return_inverse=True, return_counts=True)
    w = w.to(torch.float64)
    s1 = torch.zeros(len(sizes), dtype=torch.float64, device=h.device).scatter_add_(0, inverse, w)
    s2 = torch.zeros(len(sizes), dtype=torch.float64, device=h.device).scatter_add_(0, inverse, w * w)
    per = s1 * s1 - s2
    pairs_hat, n_hat = float(per.sum()), float(w.sum())
    m = {
        "n": int(len(h)),
        "n_hat": n_hat,
        "pairs_hat": pairs_hat,
        "k_w": (pairs_hat + n_hat) / n_hat,
        "colliding": int((sizes >= 2).sum()),
        "pairs": int((sizes * (sizes - 1) // 2).sum()),
        "largest": int(sizes.max()),
        "classes": int(len(sizes)),
    }
    return m, per[sizes >= 2].cpu().numpy()


def bootstrap_terms(per: np.ndarray, n_hat: float, rng: np.random.Generator, reps: int) -> list[float | None]:
    """Poisson bootstrap over sampled classes of K_w from the per-class pair terms (classes of one member add none)."""
    draws = [((rng.poisson(1.0, len(per)) * per).sum() + n_hat) / n_hat for _ in range(reps)]
    return interval(draws, len(per))


def device_summary(store, world, rng, reps) -> dict[str, dict[str, Any]]:
    """Per strip the sampled moments over members tested in either sector and in both, from tensors on the device."""
    import torch

    out: dict[str, dict[str, Any]] = {}
    for key, s in store.items():
        if not s["h1"]:
            out[key] = {"tested": 0}
            continue
        h1, h2, b, w = torch.cat(s["h1"]), torch.cat(s["h2"]), torch.cat(s["b"]), torch.cat(s["w"])
        s.clear()
        ny, nx = world.skies[key].shape
        k_strip, k_box = ny * nx / REALIZATIONS, NULL_MAX_BOX / REALIZATIONS
        for name, mask in (("either", None), ("both", b)):
            if mask is not None and not bool(mask.any()):
                out[key]["both"] = {"tested": 0}
                continue
            x1, x2, ww = (h1, h2, w) if mask is None else (h1[mask], h2[mask], w[mask])
            m1, per = device_class_moments(x1, ww)
            m2, _ = device_class_moments(x2, ww)
            row = {
                **m1,
                "k_w_h2": m2["k_w"],
                "classes_h2": m2["classes"],
                "strip_pixels": ny * nx,
                "k_star_strip": k_strip,
                "k_star_box": k_box,
                "speedup_bound_strip": speedup_bound(m1["k_w"], k_strip),
                "speedup_bound_box": speedup_bound(m1["k_w"], k_box),
                "k_w_95": bootstrap_terms(per, m1["n_hat"], rng, reps),
            }
            if name == "either":
                out[key] = row
            else:
                out[key]["both"] = row
        del h1, h2, b, w
    return out


def new_store(keys) -> dict[str, dict[str, list[np.ndarray]]]:
    """Per strip key the hash, both-sector flag and weight lists that strip_patterns appends to."""
    return {k: {"h1": [], "h2": [], "b": [], "w": []} for k in keys}


def strip_summary(h1, h2, w, shape) -> dict[str, Any]:
    m1, m2 = class_moments(h1, w), class_moments(h2, w)
    ny, nx = shape
    k_strip, k_box = ny * nx / REALIZATIONS, NULL_MAX_BOX / REALIZATIONS
    return {
        **m1,
        "k_w_h2": m2["k_w"],
        "classes_h2": m2["classes"],
        "strip_pixels": ny * nx,
        "k_star_strip": k_strip,
        "k_star_box": k_box,
        "speedup_bound_strip": speedup_bound(m1["k_w"], k_strip),
        "speedup_bound_box": speedup_bound(m1["k_w"], k_box),
    }


def finish(store, world, rng=None, reps=0, sampled=True) -> dict[str, dict[str, Any]]:
    """Per strip the moments over members tested in either sector (the family) and over members tested in both
    (the scoring population of the gather cost)."""
    out: dict[str, dict[str, Any]] = {}
    for key, s in store.items():
        if not s["h1"]:
            out[key] = {"tested": 0}
            continue
        h1, h2, b = np.concatenate(s["h1"]), np.concatenate(s["h2"]), np.concatenate(s["b"])
        w = np.concatenate(s["w"]) if sampled else np.ones(len(h1))
        shape = world.skies[key].shape
        out[key] = strip_summary(h1, h2, w, shape)
        out[key]["both"] = strip_summary(h1[b], h2[b], w[b], shape) if b.any() else {"tested": 0}
        if reps:
            out[key]["k_w_95"] = bootstrap_k_w(h1, w, rng, reps)
            if b.any():
                out[key]["both"]["k_w_95"] = bootstrap_k_w(h1[b], w[b], rng, reps)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("root", type=Path, help="strip root (one directory per strip key)")
    ap.add_argument("field", type=Path, help="directory with field19.npz and the Horizons tables of the record")
    ap.add_argument("out", type=Path)
    ap.add_argument("--space", choices=sorted(cs.SPACES), required=True)
    ap.add_argument("--rate", type=float, required=True, help="inclusion rate per lattice point")
    ap.add_argument("--slab-rate", action="append", default=[], help="SLAB=RATE for one slab")
    ap.add_argument("--family", type=Path, help="family directory: membership check and exact K_w")
    ap.add_argument("--slabs", help="comma-separated slab indices (default: every slab)")
    ap.add_argument("--max-draws", type=float, default=2e10, help="refuse a slab that needs more uniform draws")
    ap.add_argument("--chunk", type=int, default=1 << 21)
    ap.add_argument("--on-device", action="store_true", help="keep the sampled hashes on the GPU (large samples)")
    ap.add_argument("--track-chunk", type=int, default=4096, help="members per track batch (host memory bound)")
    ap.add_argument("--reps", type=int, default=200)
    qrng_seeds.add_seed_argument(ap, "--seed", required=True, help="sampling seed, qrng:<draw>#<index>")
    qrng_seeds.add_seed_argument(ap, "--boot-seed", required=True, help="bootstrap seed, qrng:<draw>#<index>")
    a = ap.parse_args(argv)
    if not 0.0 < a.rate <= 1.0:
        ap.error("--rate lies in (0, 1]")
    import torch

    torch.set_num_threads(4)
    device = cs.torch_device()
    if device is None:
        raise SystemExit("a CUDA device is required")
    started = time.time()
    a.out.mkdir(parents=True, exist_ok=True)
    space = cs.SPACES[a.space]
    world = cs.World(a.root, None, space, a.field, fetch=False)
    rates = {i: a.rate for i in range(len(space.slabs))}
    for item in a.slab_rate:
        i, r = item.split("=")
        rates[int(i)] = float(r)
    family = cs.Family(a.family) if a.family else None
    gen_t = torch.Generator(device=device)
    gen_t.manual_seed(int(a.seed))
    store = new_store(world.skies)
    chosen = [int(x) for x in a.slabs.split(",")] if a.slabs else list(range(len(space.slabs)))
    slabs, members_sampled = [], 0
    for slab in chosen:
        try:
            P, n, pi, info, G = sample_slab(world, slab, rates[slab], gen_t, device, a.chunk, print, a.max_draws)
        except cs.InfeasibleSlab:
            slabs.append({"slab": slab, "infeasible": True})
            continue
        member = np.zeros(0, bool)
        for b in range(0, len(P), a.track_chunk):
            rows = P[b : b + a.track_chunk]
            weights = np.full(len(rows), 1.0 / pi)
            member = np.concatenate([member, strip_patterns(world, rows, device, store, weights, a.on_device)])
        info.update(slab=slab, rate=rates[slab], members=int(member.sum()), n_hat=float(member.sum() / pi))
        if family is not None:
            fam = [s for s in family.slabs if s["slab"] == slab]
            if fam:
                lat = fam[0]["lat"]
                info["generators_equal_family"] = bool(np.array_equal(lat.gen, G))
                info["generators_max_difference"] = float(np.abs(np.asarray(lat.gen) - G).max())
                inside = lat.inside(n[member])
                keys = lat.encode(n[member][inside])
                info["sampled_outside_family_box"] = int((~inside).sum())
                info["sampled_in_family_keys"] = int(sorted_member(fam[0]["keys"], keys).sum())
                info["family_members"] = int(len(fam[0]["keys"]))
        members_sampled += int(member.sum())
        slabs.append(info)
    result = {
        "space": a.space,
        "seed": a.seed_source,
        "boot_seed": a.boot_seed_source,
        "realizations": REALIZATIONS,
        "slabs": slabs,
        "members_sampled": members_sampled,
        "strips": (device_summary if a.on_device else finish)(
            store, world, np.random.default_rng(int(a.boot_seed)), a.reps
        ),
        "moments_on_device": bool(a.on_device),
        "seconds_sample": round(time.time() - started, 1),
    }
    if family is not None:
        exact = new_store(world.skies)
        for s, lo, hi in family.chunks(a.track_chunk):
            strip_patterns(world, np.array(s["params"][lo:hi]), device, exact, on_device=True)
        result["exact"] = exact_summary(exact, world)
    result["seconds"] = round(time.time() - started, 1)
    (a.out / "pattern-census.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps({k: [v.get("k_w"), v.get("both", {}).get("k_w")] for k, v in result["strips"].items()}))


if __name__ == "__main__":
    main()
