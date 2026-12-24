"""Timing units of a fused cross-sector scorer for the wide record (blind-s19-ccd3-wide-fused-scorer.md).

Each subcommand prints one JSON document and writes it to --out. Images are synthetic (sin and cos of the flat index,
no seed) except in "narrow", and shifts are taken at a fixed stride from valid_offsets, so no random draw enters.

  merged  the merged scorer per slab at 1,001 columns, and the device floor (one read a member a realization)
  dense   the gather kernel on a dense lattice block per slab, checked against the merged gather
  e2e     enumeration, admission, strip codes, gather, LOO and maxima on a lattice sub-box of one slab
  geometry  geometry.cu (Kepler, interpolation, projection, admission) against TorchTracker and admit()
  reads  scattered and sorted device read rates, the cache-miss reference for the gather kernel
  narrow  replay of the retained narrow null on real images, checked against null-maxima.tsv

LIB holds libgather.so, libproject.so and libgeometry.so, built from wide-fused-unit/*.cu by
nvcc -O3 -arch=sm_89 -shared -Xcompiler -fPIC -allow-unsupported-compiler -o LIB/libNAME.so
wide-fused-unit/NAME.cu (the flag admits the host GCC that nvcc 13.5 does not list).
"""

from __future__ import annotations

import argparse
import ctypes
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blind_s19_ccd3_cross_score as cs  # noqa: E402

R = 1000
_C = ctypes


def load_geometry(lib: Path):
    geo = _C.CDLL(str(lib / "libgeometry.so"))
    dp, ip = _C.POINTER(_C.c_double), _C.POINTER(_C.c_int)
    geo.set_geo.argtypes = [dp, dp, dp, dp, dp, _C.c_double, _C.c_int, ip, ip, dp, dp, _C.c_int]
    v = _C.c_void_p
    geo.launch_geometry.argtypes = [v, v, _C.c_int, v, _C.c_int, v, v, _C.c_int, v, v, v, v, v, v]
    if hasattr(geo, "launch_geometry_f"):
        geo.set_geo_f.argtypes = geo.set_geo.argtypes
        geo.launch_geometry_f.argtypes = [v, v, _C.c_int, v, _C.c_int, v, v, _C.c_int, v, v, v, v, _C.c_float, v, v]
    return geo


class GeometryTracker:
    """TorchTracker.tracks through geometry.cu: the same nodes, interpolation weights, TESS table and WCS terms."""

    def __init__(self, geo, tk):
        import torch

        self.geo, self.tk, self.torch = geo, tk, torch
        dev = tk.device
        self.dt = tk.nodes.contiguous()
        self.index = tk.index.to(torch.int32).contiguous()
        self.weight = tk.weights.contiguous()
        self.tess = tk.tess.contiguous()
        self.bad = torch.zeros(1, dtype=torch.int32, device=dev)
        ra0, dec0 = tk.ra0, tk.dec0
        self.args = (
            carr([math.cos(dec0) * math.cos(ra0), math.cos(dec0) * math.sin(ra0), math.sin(dec0)]),
            carr([-math.sin(ra0), math.cos(ra0), 0.0]),
            carr([-math.sin(dec0) * math.cos(ra0), -math.sin(dec0) * math.sin(ra0), math.cos(dec0)]),
            carr([tk.cd_inv[0][0], tk.cd_inv[0][1], tk.cd_inv[1][0], tk.cd_inv[1][1]]),
            carr([tk.crpix[0] - 1.0 - tk.crop[0], tk.crpix[1] - 1.0 - tk.crop[1]]),
            float(cs.GM_SUN),
            len(tk.terms),
            carr([int(x[0]) for x in tk.terms], _C.c_int),
            carr([int(x[1]) for x in tk.terms], _C.c_int),
            carr([float(x[2]) for x in tk.terms]),
            carr([float(x[3]) for x in tk.terms]),
            cs.SIP_ITERATIONS,
        )

    def run(self, frame, P, ref=None):
        """Pixels (members, bins, 2), or with REF (bins, 2) each member's largest distance from it."""
        torch, tk = self.torch, self.tk
        rc = self.geo.set_geo(*self.args)
        if rc:
            raise SystemExit(f"set_geo failed: {rc}")
        r0, v0 = states(frame, tk.device, P)
        r0, v0 = r0.contiguous(), v0.contiguous()
        M, nn, nb = len(P), len(self.dt), self.index.shape[1]
        self.bad.zero_()
        body = torch.empty((M, nn, 3), dtype=torch.float64, device=tk.device)
        if ref is None:
            xy = torch.empty((M, nb, 2), dtype=torch.float64, device=tk.device)
            worst, refp = None, None
        else:
            xy = None
            worst = torch.zeros(M, dtype=torch.int64, device=tk.device)
            refp = ref.contiguous()
        rc = self.geo.launch_geometry(
            r0.data_ptr(),
            v0.data_ptr(),
            M,
            self.dt.data_ptr(),
            nn,
            body.data_ptr(),
            self.bad.data_ptr(),
            nb,
            self.index.data_ptr(),
            self.weight.data_ptr(),
            self.tess.data_ptr(),
            0 if refp is None else refp.data_ptr(),
            0 if xy is None else xy.data_ptr(),
            0 if worst is None else worst.data_ptr(),
        )
        if rc:
            raise SystemExit(f"geometry failed: {rc}")
        if int(self.bad.item()):
            raise ValueError("Kepler iteration out of range or not converged")
        return xy if ref is None else worst.view(torch.float64)

    def run32(self, frame, P, ref=None, guard=0.01):
        """The float32 pass: (pixels or largest distances, flagged members). A member is flagged by its Kepler
        residual, by a coordinate within GUARD of a half-integer, or by a largest distance within GUARD of ADMIT_PX."""
        torch, tk = self.torch, self.tk
        if not hasattr(self, "weight32"):
            self.weight32 = self.weight.to(torch.float32).contiguous()
            self.tess32 = self.tess.to(torch.float32).contiguous()
        rc = self.geo.set_geo_f(*self.args)
        if rc:
            raise SystemExit(f"set_geo_f failed: {rc}")
        r0, v0 = states(frame, tk.device, P)
        r0, v0 = r0.contiguous(), v0.contiguous()
        M, nn, nb = len(P), len(self.dt), self.index.shape[1]
        flag = torch.zeros(M, dtype=torch.int32, device=tk.device)
        body = torch.empty((M, nn, 3), dtype=torch.float32, device=tk.device)
        if ref is None:
            xy = torch.empty((M, nb, 2), dtype=torch.float64, device=tk.device)
            worst, refp = None, None
        else:
            xy = None
            worst = torch.zeros(M, dtype=torch.int32, device=tk.device)
            refp = ref.to(torch.float32).contiguous()
        rc = self.geo.launch_geometry_f(
            r0.data_ptr(),
            v0.data_ptr(),
            M,
            self.dt.data_ptr(),
            nn,
            body.data_ptr(),
            flag.data_ptr(),
            nb,
            self.index.data_ptr(),
            self.weight32.data_ptr(),
            self.tess32.data_ptr(),
            0 if refp is None else refp.data_ptr(),
            float(guard),
            0 if xy is None else xy.data_ptr(),
            0 if worst is None else worst.data_ptr(),
        )
        if rc:
            raise SystemExit(f"geometry_f failed: {rc}")
        if ref is None:
            return xy, flag.bool()
        w = worst.view(torch.float32).to(torch.float64)
        return w, flag.bool() | ((w - cs.ADMIT_PX).abs() < guard)

    def run_guarded(self, frame, P, ref=None, guard=0.01):
        """The float32 pass with every flagged member rerun in float64: (result, flagged)."""
        out, flagged = self.run32(frame, P, ref, guard)
        rows = self.torch.nonzero(flagged).flatten()
        if len(rows):
            pick = rows if self.torch.is_tensor(P) else rows.cpu().numpy()
            out[rows] = self.run(frame, P[pick], ref)
        return out, flagged


def load_libs(lib: Path):
    gather = _C.CDLL(str(lib / "libgather.so"))
    gather.launch_gather.argtypes = [
        _C.c_void_p,
        _C.c_int,
        _C.c_void_p,
        _C.c_int,
        _C.c_int,
        _C.c_void_p,
        _C.c_int,
        _C.c_float,
        _C.c_float,
        _C.c_void_p,
    ]
    proj = _C.CDLL(str(lib / "libproject.so"))
    dp, ip = _C.POINTER(_C.c_double), _C.POINTER(_C.c_int)
    proj.set_proj.argtypes = [dp, dp, dp, dp, dp, _C.c_int, ip, ip, dp, dp, _C.c_int]
    proj.launch_project.argtypes = [_C.c_void_p, _C.c_longlong, _C.c_void_p]
    return gather, proj


def carr(xs, t=_C.c_double):
    return (t * len(xs))(*xs)


def wide_world(root: Path, binned: Path):
    space, device = cs.SPACES["wide"], cs.torch_device()
    world = cs.World(root, binned, space, root / "score" / "size-wide", True)
    ref = world.sky19.track(world.frame, cs.reference_params(world.frame), device)[0]
    return space, device, world, ref


def synthetic_scorers(world, device):
    import torch

    scorers = {}
    for key, sky in world.skies.items():
        nb, (ny, nx) = len(sky.times), sky.shape
        i = torch.arange(nb * ny * nx, device=device, dtype=torch.float64)
        uw = torch.stack([torch.sin(i * 0.731), 1.0 + 0.5 * torch.cos(i * 1.37)], 1).float()
        del i
        scorers[key] = cs.Scorer(sky, uw, device)
    return scorers


def stride_shifts(space):
    pool = cs.valid_offsets(space.metric)
    step = len(pool) // R
    s59 = [tuple(int(v) for v in pool[j * step]) for j in range(R)] + [(0, 0)]
    s73 = [tuple(int(v) for v in pool[(j * step + len(pool) // 3) % len(pool)]) for j in range(R)] + [(0, 0)]
    return {59: s59, 73: s73}


def states(frame, device, P):
    """Initial heliocentric state of each parameter row, as in TorchTracker.tracks."""
    import torch

    f64 = {"device": device, "dtype": torch.float64}
    n = torch.as_tensor(frame.n0, **f64)[None, :]
    n = n + P[:, 3:4] * torch.as_tensor(frame.dnx, **f64)[None, :]
    n = n + P[:, 4:5] * torch.as_tensor(frame.dny, **f64)[None, :]
    n = n / torch.linalg.norm(n, dim=1, keepdim=True)
    d = P[:, 0]
    step = (cs.PIXEL_ARCSEC / cs.ARCSEC_PER_RAD) * d / frame.span
    if frame.space.rate_scaled:
        ve, vn = frame.tess_v[0] + frame.rate[0] * d, frame.tess_v[1] + frame.rate[1] * d
    else:
        ve, vn = torch.full_like(d, cs.CANDIDATE_VELOCITY[0]), torch.full_like(d, cs.CANDIDATE_VELOCITY[1])
    ve, vn = ve + P[:, 1] * step, vn + P[:, 2] * step
    r0 = torch.as_tensor(frame.tess0, **f64)[None, :] + d[:, None] * n
    v0 = (
        ve[:, None] * torch.as_tensor(frame.east, **f64)[None, :]
        + vn[:, None] * torch.as_tensor(frame.north, **f64)[None, :]
        + P[:, 5:6] * n
    )
    return r0, v0


def fused_tracks_factory(proj):
    """TorchTracker.tracks with the sky-to-pixel map in project.cu (Kepler and interpolation stay in torch)."""
    import torch

    def tracks(self, frame, P):
        ra0, dec0 = self.ra0, self.dec0
        t = [math.cos(dec0) * math.cos(ra0), math.cos(dec0) * math.sin(ra0), math.sin(dec0)]
        e = [-math.sin(ra0), math.cos(ra0), 0.0]
        n = [-math.sin(dec0) * math.cos(ra0), -math.sin(dec0) * math.sin(ra0), math.cos(dec0)]
        cdi = [self.cd_inv[0][0], self.cd_inv[0][1], self.cd_inv[1][0], self.cd_inv[1][1]]
        off = [self.crpix[0] - 1.0 - self.crop[0], self.crpix[1] - 1.0 - self.crop[1]]
        terms = self.terms
        rc = proj.set_proj(
            carr(t),
            carr(e),
            carr(n),
            carr(cdi),
            carr(off),
            len(terms),
            carr([int(x[0]) for x in terms], _C.c_int),
            carr([int(x[1]) for x in terms], _C.c_int),
            carr([float(x[2]) for x in terms]),
            carr([float(x[3]) for x in terms]),
            cs.SIP_ITERATIONS,
        )
        if rc:
            raise SystemExit(f"set_proj failed: {rc}")
        out = []
        for a in range(0, len(P), self.chunk):
            Pc = P[a : a + self.chunk]
            body = self.kepler(*states(frame, self.device, Pc))
            path = sum(self.weights[k][None, :, None] * body[:, self.index[k], :] for k in range(4)) - self.tess[None]
            path = path.contiguous()
            xy = torch.empty(path.shape[:-1] + (2,), device=self.device, dtype=torch.float64)
            rc = proj.launch_project(path.data_ptr(), path.shape[0] * path.shape[1], xy.data_ptr())
            if rc:
                raise SystemExit(f"project failed: {rc}")
            out.append(xy)
        return torch.cat(out) if len(out) > 1 else out[0]

    return tracks


def device_admit_factory(ref, device):
    """admit() with the ADMIT_PX test on the device; only the boolean returns to the host."""
    import torch

    ref_t = torch.as_tensor(np.asarray(ref, np.float64), device=device)

    def admit(frame, sky19, ref_, P, device_=None, chunk=1 << 16):
        ok = np.zeros(len(P), bool)
        for a in range(0, len(P), chunk):
            if sky19.tracker is None:
                sky19.torch_track(frame, np.asarray(P[a : a + 1]), device)
            tt = sky19.tracker.tracks(frame, torch.as_tensor(np.asarray(P[a : a + chunk], np.float64), device=device))
            dev = torch.linalg.norm(tt - ref_t[None], dim=2).amax(1)
            ok[a : a + chunk] = (torch.nan_to_num(dev, nan=float("inf")) <= cs.ADMIT_PX).cpu().numpy()
        return ok & np.isfinite(P).all(axis=1)

    return admit


def loo_device(X, dtype=None):
    """loo_normalize on the device (float64 by default, the host function's precision)."""
    import torch

    X = X.to(dtype or torch.float64)
    valid = torch.isfinite(X)
    N = valid.sum(1).to(X.dtype)
    mean = torch.where(valid, X, 0.0).sum(1) / N.clamp(min=1)
    c = torch.where(valid, X - mean[:, None], 0.0)
    Q = (c * c).sum(1)
    var = (Q[:, None] - c * c * (N / (N - 1))[:, None]) / (N - 2)[:, None]
    ok = valid & (var > 1e-12) & (N >= cs.STAT_MIN_SAMPLES)[:, None]
    return torch.where(ok, c * (N / (N - 1))[:, None] / torch.sqrt(var.clamp(min=1e-300)), float("nan"))


def gather_rows(gather, sc, base, off, columns, device):
    """Raw scores (len(base) rows, columns) of one strip through gather.cu; base is (members, bins) on the device."""
    import torch

    b = base.to(torch.int32).t().contiguous()
    X = torch.empty((base.shape[0], columns), device=device)
    rc = gather.launch_gather(
        sc.uw.data_ptr(),
        sc.pad,
        b.data_ptr(),
        base.shape[0],
        sc.nb,
        off.data_ptr(),
        columns,
        float(sc.min_cover),
        float(1.0 / math.sqrt(sc.kappa)),
        X.data_ptr(),
    )
    if rc:
        raise SystemExit(f"gather failed: {rc}")
    return X


def offsets_tensor(scorers, world, shifts, device):
    import torch

    return {
        k: torch.tensor(
            [int(dy) * sc.nx + int(dx) for dx, dy in shifts[world.skies[k].sector]], device=device, dtype=torch.int32
        )
        for k, sc in scorers.items()
    }


def both_sector(world, P, device):
    tr = cs.all_tracks(world, P, device)
    codes = cs.strip_codes(world, tr)
    return (codes[59] > 0) & (codes[73] > 0), codes


def merged_cmd(args):
    import torch

    space, device, world, ref = wide_world(args.root, args.binned)
    frame, sync = world.frame, torch.cuda.synchronize
    scorers, shifts = synthetic_scorers(world, device), stride_shifts(space)
    out = {}
    for slab in args.slabs:
        u = cs.halton(args.halton, space.dims)
        P = frame.params_from_unit(slab, u)
        ok = cs.admit(frame, world.sky19, ref, P, device)
        P = P[ok]
        sel, codes = both_sector(world, P, device) if len(P) else (np.zeros(0, bool), None)
        n = int(min(sel.sum(), cs.CHUNK))
        if n < args.min_members:
            out[slab] = {"members": n}
            continue
        P = P[sel][:n]
        packed = cs.pack_codes({k: v[sel][:n] for k, v in codes.items()})
        sync()
        t = time.perf_counter()
        tracks = {key: world.skies[key].track(frame, P, device) for key in world.skies}
        sync()
        tt = time.perf_counter() - t
        t = time.perf_counter()
        X = cs.sector_scores(world, scorers, P, packed, shifts[59], shifts[73], tracks=tracks)
        ts = time.perf_counter() - t
        t = time.perf_counter()
        z59, z73 = cs.loo_normalize(X[59]), cs.loo_normalize(X[73])
        tl = time.perf_counter() - t
        t = time.perf_counter()
        for M in (cs.joint(z59, z73), *cs.single(z59, z73)):
            cs.nanmax_cols(M[:, :R])
        tm = time.perf_counter() - t
        # floor: one image read a member a realization (bin 0), LOO, J and column maxima on the device
        unpacked = cs.unpack_codes(packed)

        def floor(n=n, unpacked=unpacked, tracks=tracks):
            Z = {}
            for sector in (59, 73):
                Xs = torch.full((n, R + 1), float("nan"), device=device)
                for i, key in enumerate(space.strips[sector]):
                    rows = np.flatnonzero(unpacked[sector] == i + 1)
                    if not len(rows):
                        continue
                    sc = scorers[key]
                    tr0 = torch.as_tensor(tracks[key][rows][:, 0, :], device=device)
                    b0 = torch.round(tr0[:, 1]).long() * sc.nx + torch.round(tr0[:, 0]).long()
                    off = torch.tensor([int(dy) * sc.nx + int(dx) for dx, dy in shifts[sector]], device=device)
                    idx = (b0[:, None] + off[None, :]).clamp(0, sc.pad - 1)
                    Xs[torch.as_tensor(rows, device=device)] = sc.uw[idx, 0]
                Z[sector] = loo_device(Xs, torch.float32)
            J = (Z[59] + Z[73]) / math.sqrt(2.0)
            return torch.where(torch.isfinite(J), J, -float("inf"))[:, :R].max(0)

        floor()
        sync()
        t = time.perf_counter()
        for _ in range(5):
            floor()
        sync()
        tf = (time.perf_counter() - t) / 5
        ns = lambda s, n=n: 1e9 * s / (n * (R + 1))  # noqa: E731
        out[slab] = {
            "members": n,
            "tracks_ns": ns(tt),
            "scores_ns": ns(ts),
            "loo_ns": ns(tl),
            "max_ns": ns(tm),
            "merged_total_ns": ns(tt + ts + tl + tm),
            "floor_ns": ns(tf),
        }
    return {"gpu": torch.cuda.get_device_name(), "halton": args.halton, "slabs": out}


def lattice_block(world, space, ref, device, slab, half):
    """Admitted both-sector members of a dense lattice box of half-width HALF about a both-sector Halton seed, in key
    order."""
    frame = world.frame
    later = [world.skies[k] for k in world.skies]
    gen, _, _ = cs.generators(frame, slab, later, device)
    u = cs.halton(200_000, space.dims)
    P = frame.params_from_unit(slab, u)
    ok = cs.admit(frame, world.sky19, ref, P, device)
    sel, _ = both_sector(world, P[ok], device)
    seeds = u[ok][sel]
    if not len(seeds):
        raise SystemExit(f"slab {slab}: no member tested in both sectors among the Halton seeds")
    lat = cs.lattice_for(gen, u[ok])
    n0 = np.rint(seeds[len(seeds) // 2] @ np.linalg.inv(gen).T).astype(np.int64)
    g = np.stack(np.meshgrid(*[np.arange(-half, half + 1)] * space.dims, indexing="ij"), -1).reshape(-1, space.dims)
    n = n0[None, :] + g
    uu = lat.unit(n)
    inside = (np.abs(uu) <= 1.0).all(1)
    n, uu = n[inside], uu[inside]
    P = frame.params_from_unit(slab, uu)
    ok = cs.admit(frame, world.sky19, ref, P, device)
    P, keys = P[ok], lat.encode(n[ok])
    sel, codes = both_sector(world, P, device)
    order = np.argsort(keys[sel])
    return P[sel][order], cs.pack_codes({k: v[sel][order] for k, v in codes.items()})


def dense_cmd(args):
    import torch

    gather, _ = load_libs(args.lib)
    space, device, world, ref = wide_world(args.root, args.binned)
    frame, sync = world.frame, torch.cuda.synchronize
    scorers, shifts = synthetic_scorers(world, device), stride_shifts(space)
    offt = offsets_tensor(scorers, world, shifts, device)
    out = {}
    for slab in args.slabs:
        P, packed = lattice_block(world, space, ref, device, slab, args.half)
        n = len(P)
        codes = cs.unpack_codes(packed)
        tracks = {key: world.skies[key].track(frame, P, device) for key in world.skies}

        def fused(n=n, codes=codes, tracks=tracks):
            Z, kernel = {}, 0.0
            for sector in (59, 73):
                X = torch.full((n, R + 1), float("nan"), device=device)
                for i, key in enumerate(space.strips[sector]):
                    rows = np.flatnonzero(codes[sector] == i + 1)
                    if not len(rows):
                        continue
                    sc = scorers[key]
                    base = sc.base(tracks[key][rows])
                    sync()
                    t = time.perf_counter()
                    X[torch.as_tensor(rows, device=device)] = gather_rows(gather, sc, base, offt[key], R + 1, device)
                    sync()
                    kernel += time.perf_counter() - t
                Z[sector] = (X, loo_device(X, torch.float32))
            J = (Z[59][1] + Z[73][1]) / math.sqrt(2.0)
            torch.where(torch.isfinite(J), J, -float("inf"))[:, :R].max(0)
            return Z, kernel

        Z, _ = fused()
        m = min(n, 2048)
        cols = list(range(40)) + [R]
        ref_X = cs.sector_scores(
            world,
            scorers,
            P[:m],
            packed[:m],
            [shifts[59][c] for c in cols],
            [shifts[73][c] for c in cols],
            tracks={k: v[:m] for k, v in tracks.items()},
        )
        diff, masks = 0.0, True
        for sector in (59, 73):
            a, b = Z[sector][0][:m, cols].cpu().numpy(), ref_X[sector]
            masks &= bool((np.isfinite(a) == np.isfinite(b)).all())
            both = np.isfinite(a) & np.isfinite(b)
            if both.any():
                diff = max(diff, float(np.abs(a[both] - b[both]).max()))
        sync()
        t = time.perf_counter()
        kernel = 0.0
        for _ in range(3):
            kernel += fused()[1]
        sync()
        total = (time.perf_counter() - t) / 3
        ns = lambda s, n=n: 1e9 * s / (n * (R + 1))  # noqa: E731
        out[slab] = {
            "members": n,
            "half_width": args.half,
            "max_abs_diff": diff,
            "nan_masks_equal": masks,
            "kernel_ns": ns(kernel / 3),
            "fused_ns_without_tracks": ns(total),
        }
    return {"gpu": torch.cuda.get_device_name(), "slabs": out}


def e2e_cmd(args):
    import torch

    gather, proj = load_libs(args.lib)
    geo = load_geometry(args.lib) if args.geometry else None
    space, device, world, ref = wide_world(args.root, args.binned)
    frame, sky19, sync = world.frame, world.sky19, torch.cuda.synchronize
    merged_tracks = cs.TorchTracker.tracks
    fused_tracks = fused_tracks_factory(proj)
    trackers = {}

    def geometry_tracks(self, frame_, P_):
        if id(self) not in trackers:
            trackers[id(self)] = GeometryTracker(geo, self)
        return trackers[id(self)].run(frame_, P_)

    candidate_tracks = fused_tracks if geo is None else geometry_tracks
    u = cs.halton(4096, space.dims)
    Ps = frame.params_from_unit(args.slab, u)
    Ps = Ps[np.isfinite(Ps).all(1)]
    changes = {}
    for key, sky in [("19", sky19)] + list(world.skies.items()):
        a = sky.track(frame, Ps, device)
        cs.TorchTracker.tracks = candidate_tracks
        b = sky.track(frame, Ps, device)
        cs.TorchTracker.tracks = merged_tracks
        changes[key] = {
            "rounding_changes": int((np.rint(a) != np.rint(b)).sum()),
            "max_abs_px": float(np.nanmax(np.abs(a - b))),
            "positions": int(a.size // 2),
        }
    later = [world.skies[k] for k in world.skies]
    gen, _, _ = cs.generators(frame, args.slab, later, device)
    u = cs.halton(200_000, space.dims)
    P = frame.params_from_unit(args.slab, u)
    ok = cs.admit(frame, sky19, ref, P, device)
    seeds = u[ok]
    if not len(seeds):
        raise SystemExit(f"slab {args.slab}: no admitted point among the Halton seeds")
    if args.center == "edge":
        # the admitted seed whose sector 19 track comes closest to ADMIT_PX, so the box straddles the admission edge
        t19 = sky19.track(frame, P[ok], device)
        pick = int(np.argmax(np.linalg.norm(t19 - np.asarray(ref)[None], axis=2).max(axis=1)))
    else:
        pick = len(seeds) // 2
    n0 = np.rint(seeds[pick] @ np.linalg.inv(gen).T).astype(np.int64)
    lat = cs.Lattice(gen, n0 - args.box // 2, np.full(space.dims, args.box))
    sync()
    t = time.perf_counter()
    _, keys_ref, _, _ = cs.enumerate_slab(frame, args.slab, lat, sky19, ref, device, lambda *a: None)
    sync()
    t_merged = time.perf_counter() - t
    spent = {"admit_device": 0.0, "tests": 0}
    if geo is None:
        cs.TorchTracker.tracks, inner_admit = fused_tracks, device_admit_factory(ref, device)
    else:
        cs.TorchTracker.tracks = geometry_tracks
        if sky19.tracker is None:
            sky19.torch_track(frame, Ps[:1], device)
        g19 = GeometryTracker(geo, sky19.tracker)
        ref_t = torch.as_tensor(np.asarray(ref, np.float64), device=device)

        def inner_admit(frame_, sky19_, ref_, P_, device_=None, chunk=1 << 16):
            ok_ = np.zeros(len(P_), bool)
            for a0 in range(0, len(P_), chunk):
                w = g19.run(frame_, torch.as_tensor(np.asarray(P_[a0 : a0 + chunk], np.float64), device=device), ref_t)
                ok_[a0 : a0 + chunk] = (w <= cs.ADMIT_PX).cpu().numpy()
            return ok_ & np.isfinite(P_).all(axis=1)

    def timed_admit(*a, **k):
        sync()
        t0 = time.perf_counter()
        r = inner_admit(*a, **k)
        sync()
        spent["admit_device"] += time.perf_counter() - t0
        spent["tests"] += len(a[3])
        return r

    cs.admit = timed_admit
    scorers, shifts = synthetic_scorers(world, device), stride_shifts(space)
    offt = offsets_tensor(scorers, world, shifts, device)
    T = {}
    sync()
    t = time.perf_counter()
    Pm, keys, _, _ = cs.enumerate_slab(frame, args.slab, lat, sky19, ref, device, lambda *a: None)
    sync()
    T["enumerate"] = time.perf_counter() - t
    T.update(tracks=0.0, kernel=0.0, rest=0.0)
    counts = {"both": 0, "59only": 0, "73only": 0}
    for a in range(0, len(Pm), cs.CHUNK):
        p = torch.as_tensor(Pm[a : a + cs.CHUNK], device=device)
        sync()
        t = time.perf_counter()
        Z = {}
        for sector in (59, 73):
            X = torch.full((len(p), R + 1), float("nan"), device=device)
            for key in space.strips[sector]:
                sky, sc = world.skies[key], scorers[key]
                if sky.tracker is None:
                    sky.torch_track(frame, Pm[:1], device)
                xy = sky.tracker.tracks(frame, p)
                ny, nx = sky.shape
                x, y = xy[..., 0], xy[..., 1]
                cover = (x >= -1.5) & (x <= nx - 1 + 1.5) & (y >= -1.5) & (y <= ny - 1 + 1.5)
                m = cs.STRIP_MARGIN
                inside = (x >= m) & (x <= nx - 1 - m) & (y >= m) & (y <= ny - 1 - m)
                rows = torch.nonzero(cover.any(1) & (inside | ~cover).all(1)).flatten()
                if not len(rows):
                    continue
                c = cover[rows]
                xr = torch.where(c, torch.round(x[rows]), 0.0).long()
                yr = torch.where(c, torch.round(y[rows]), 0.0).long()
                flat = torch.arange(sc.nb, device=device)[None, :] * (sc.ny * sc.nx) + yr * sc.nx + xr
                base = torch.where(c, flat, sc.pad)
                sync()
                t1 = time.perf_counter()
                T["tracks"] += t1 - t
                X[rows] = gather_rows(gather, sc, base, offt[key], R + 1, device)
                sync()
                t = time.perf_counter()
                T["kernel"] += t - t1
            t2 = time.perf_counter()
            Z[sector] = loo_device(X)
            sync()
            t = time.perf_counter()
            T["rest"] += t - t2
        f59, f73 = torch.isfinite(Z[59][:, R]), torch.isfinite(Z[73][:, R])
        counts["both"] += int((f59 & f73).sum())
        counts["59only"] += int((f59 & ~f73).sum())
        counts["73only"] += int((~f59 & f73).sum())
        J = torch.where(
            torch.isfinite(Z[59]) & torch.isfinite(Z[73]),
            (torch.nan_to_num(Z[59]) + torch.nan_to_num(Z[73])) / math.sqrt(2.0),
            float("nan"),
        )
        for M in (
            J,
            torch.where(torch.isfinite(Z[73]), float("nan"), Z[59]),
            torch.where(torch.isfinite(Z[59]), float("nan"), Z[73]),
        ):
            torch.where(torch.isfinite(M[:, :R]), M[:, :R], -float("inf")).max(0)
        sync()
        T["rest"] += time.perf_counter() - t
    n = len(Pm)
    ns = {k: 1e9 * v / (n * (R + 1)) if n else None for k, v in T.items()}
    return {
        "gpu": torch.cuda.get_device_name(),
        "slab": args.slab,
        "box": args.box,
        "center": args.center,
        "geometry_kernel": geo is not None,
        "admitted": n,
        "exact_tests": spent["tests"],
        "tests_per_admitted": spent["tests"] / n if n else None,
        "admit_device_s": spent["admit_device"],
        "enumerate_host_s": T["enumerate"] - spent["admit_device"],
        "wall_s": sum(T.values()),
        "tested": counts,
        "seconds": T,
        "ns_member_realization": ns,
        "total_ns": sum(v for v in ns.values() if v is not None) if n else None,
        "keys_identical": bool(np.array_equal(keys, keys_ref)),
        "merged_enumerate_s": t_merged,
        "track_checks": changes,
    }


def narrow_cmd(args):
    import torch

    gather, _ = load_libs(args.lib)
    offs = np.loadtxt(args.offsets, skiprows=1, dtype=np.int64)[:, 1:]
    if len(offs) != R:
        raise SystemExit(f"expected {R} offset pairs, read {len(offs)}")
    started = time.time()
    family, space, world, device = cs.prepare(args.root, args.family)
    scorers = cs.build_scorers(world, device, log=lambda *a: None)
    t_images = time.time() - started
    sync = torch.cuda.synchronize
    shifts = {59: [tuple(o[:2]) for o in offs] + [(0, 0)], 73: [tuple(o[2:]) for o in offs] + [(0, 0)]}
    offt = offsets_tensor(scorers, world, shifts, device)
    best = torch.full((R,), -float("inf"), device=device, dtype=torch.float64)
    at = torch.full((R, 2), float("nan"), device=device, dtype=torch.float64)
    data = (-math.inf, (-1, -1))
    T = dict(tracks=0.0, kernel=0.0, rest=0.0)
    for s, a, b in family.chunks():
        P, packed = np.asarray(s["params"][a:b]), np.asarray(s["codes"][a:b])
        codes = cs.unpack_codes(packed)
        Z = {}
        for sector in (59, 73):
            X = torch.full((len(P), R + 1), float("nan"), device=device)
            for i, key in enumerate(space.strips[sector]):
                rows = np.flatnonzero(codes[sector] == i + 1)
                if not len(rows):
                    continue
                sc = scorers[key]
                t = time.perf_counter()
                base = sc.base(world.skies[key].track(world.frame, P[rows], device))
                sync()
                t1 = time.perf_counter()
                T["tracks"] += t1 - t
                X[torch.as_tensor(rows, device=device)] = gather_rows(gather, sc, base, offt[key], R + 1, device)
                sync()
                T["kernel"] += time.perf_counter() - t1
            Z[sector] = loo_device(X)
        t = time.perf_counter()
        z59, z73 = Z[59], Z[73]
        J = torch.where(
            torch.isfinite(z59) & torch.isfinite(z73),
            (torch.nan_to_num(z59) + torch.nan_to_num(z73)) / math.sqrt(2.0),
            float("nan"),
        )
        v, row = torch.where(torch.isfinite(J[:, :R]), J[:, :R], -float("inf")).max(0)
        idx = torch.nonzero(v > best).flatten()
        best = torch.maximum(best, v)
        at[idx, 0], at[idx, 1] = z59[row[idx], idx], z73[row[idx], idx]
        col = J[:, R]
        if torch.isfinite(col).any():
            i = int(torch.nan_to_num(col, nan=-float("inf")).argmax())
            if float(col[i]) > data[0]:
                data = (float(col[i]), (int(s["slab"]), int(a + i)))
        sync()
        T["rest"] += time.perf_counter() - t
    best, at = best.cpu().numpy(), at.cpu().numpy()
    ref = np.loadtxt(args.offsets.with_name("null-maxima.tsv"), skiprows=1)
    dJ, d59, d73 = np.abs(best - ref[:, 1]), np.abs(at[:, 0] - ref[:, 4]), np.abs(at[:, 1] - ref[:, 5])
    return {
        "gpu": torch.cuda.get_device_name(),
        "members": int(sum(len(x["params"]) for x in family.slabs)),
        "realizations": R,
        "wall_s": time.time() - started,
        "images_s": t_images,
        "phase_s": T,
        "max_abs_dJ": float(dJ.max()),
        "realizations_dJ_above_1e-4": int((dJ > 1e-4).sum()),
        "at_max_within_1e-3": int(((d59 <= 1e-3) & (d73 <= 1e-3)).sum()),
        "data_J": data[0],
        "data_where": data[1],
    }


def geometry_cmd(args):
    """geometry.cu against TorchTracker on every strip and sector 19 (rounding changes, time a member a strip), and the
    admission reduction against admit()."""
    import torch

    geo = load_geometry(args.lib)
    space, device, world, ref = wide_world(args.root, args.binned)
    frame, sky19, sync = world.frame, world.sky19, torch.cuda.synchronize
    u = cs.halton(args.members, space.dims)
    P = frame.params_from_unit(args.slab, u)
    P = P[np.isfinite(P).all(1)]
    Pt = torch.as_tensor(P, device=device)
    out = {}
    for key, sky in [("19", sky19)] + list(world.skies.items()):
        sky.torch_track(frame, P[:1], device)
        tk = sky.tracker
        sync()
        t = time.perf_counter()
        a = tk.tracks(frame, Pt)
        sync()
        t_merged = time.perf_counter() - t
        gt = GeometryTracker(geo, tk)
        gt.run(frame, Pt[:64])
        sync()
        t = time.perf_counter()
        b = gt.run(frame, Pt)
        sync()
        t_fused = time.perf_counter() - t
        out[key] = {
            "bins": int(a.shape[1]),
            "rounding_changes": int((torch.round(a) != torch.round(b)).sum()),
            "max_abs_px": float((a - b).abs().nan_to_num(0.0).max()),
            "merged_us_member": 1e6 * t_merged / len(P),
            "fused_us_member": 1e6 * t_fused / len(P),
        }
    gt = GeometryTracker(geo, sky19.tracker)
    ref_t = torch.as_tensor(np.asarray(ref, np.float64), device=device)
    gt.run(frame, Pt[:64], ref_t)
    sync()
    t = time.perf_counter()
    worst = gt.run(frame, Pt, ref_t)
    sync()
    t_adm = time.perf_counter() - t
    fused_ok = ((worst <= cs.ADMIT_PX).cpu().numpy()) & np.isfinite(P).all(1)
    merged_ok = cs.admit(frame, sky19, ref, P, device)
    out["admission"] = {
        "points": len(P),
        "admitted": int(merged_ok.sum()),
        "decisions_equal": bool(np.array_equal(fused_ok, merged_ok)),
        "fused_us_point": 1e6 * t_adm / len(P),
    }
    return {"gpu": torch.cuda.get_device_name(), "slab": args.slab, "tracks": out}


def geometry32_cmd(args):
    """The float32 geometry with its float64 guard against TorchTracker and against the float64 geometry.cu: rounding
    changes, admission decisions, flagged fractions, the float32 error, and the median of five timed passes of each."""
    import torch

    geo = load_geometry(args.lib)
    space, device, world, ref = wide_world(args.root, args.binned)
    frame, sky19, sync = world.frame, world.sky19, torch.cuda.synchronize
    P = frame.params_from_unit(args.slab, cs.halton(args.members, space.dims))
    P = P[np.isfinite(P).all(1)]
    Pt = torch.as_tensor(P, device=device)

    def timed(fn):
        fn()
        times = []
        for _ in range(5):
            sync()
            t = time.perf_counter()
            fn()
            sync()
            times.append(time.perf_counter() - t)
        return 1e6 * float(np.median(times)) / len(P)

    out = {}
    for key, sky in [("19", sky19)] + list(world.skies.items()):
        sky.torch_track(frame, P[:1], device)
        tk = sky.tracker
        a = tk.tracks(frame, Pt)
        gt = GeometryTracker(geo, tk)
        raw, _ = gt.run32(frame, Pt, None, args.guard)
        b, flagged = gt.run_guarded(frame, Pt, None, args.guard)
        keep = ~flagged
        err = (a[keep] - raw[keep]).abs().nan_to_num(0.0)
        out[key] = {
            "bins": int(a.shape[1]),
            "rounding_changes": int((torch.round(a) != torch.round(b)).sum()),
            "flagged_fraction": float(flagged.float().mean()),
            "float32_max_abs_px": float(err.max()) if keep.any() else None,
            "float64_us_member": timed(lambda gt=gt: gt.run(frame, Pt)),
            "guarded_us_member": timed(lambda gt=gt: gt.run_guarded(frame, Pt, None, args.guard)),
        }
    gt = GeometryTracker(geo, sky19.tracker)
    ref_t = torch.as_tensor(np.asarray(ref, np.float64), device=device)
    w64 = gt.run(frame, Pt, ref_t)
    w32, _ = gt.run32(frame, Pt, ref_t, args.guard)
    wg, flagged = gt.run_guarded(frame, Pt, ref_t, args.guard)
    finite = np.isfinite(P).all(1)
    ok_g = (wg <= cs.ADMIT_PX).cpu().numpy() & finite
    merged_ok = cs.admit(frame, sky19, ref, P, device)
    keep = ~flagged & torch.isfinite(w64) & (w64 < 1e299)
    out["admission"] = {
        "points": len(P),
        "admitted": int(merged_ok.sum()),
        "decisions_equal": bool(np.array_equal(ok_g, merged_ok)),
        "flagged_fraction": float(flagged.float().mean()),
        "float32_max_abs_px": float((w64[keep] - w32[keep]).abs().max()) if keep.any() else None,
        "float64_us_point": timed(lambda: gt.run(frame, Pt, ref_t)),
        "guarded_us_point": timed(lambda: gt.run_guarded(frame, Pt, ref_t, args.guard)),
    }
    return {"gpu": torch.cuda.get_device_name(), "slab": args.slab, "guard_px": args.guard, "tracks": out}


def row_intervals(lat, bins_offset_resp, radius, row_axis=0, tile=5, chunk=1 << 20, device=None):
    """The lattice cells of LAT that pass the census's single-cell affine prefilter, found row by row on the device.

    Tiles of row starts whose census box bound (the row axis spanning the whole box) misses the cube or a bin's radius
    drop first. Along each surviving row, the bins' quadratic inequalities |offset_b + n.resp_b| <= radius and the cube
    half-spaces |gen n| <= 1 + 1e-12 bound one interval of the row coordinate; the interval, widened by one cell at each
    end and clipped to the box, then passes the census's exact single-cell expression.

    Returns (cells, timings, counts)."""
    import itertools

    import torch

    _, offset, response = bins_offset_resp
    dims = lat.gen.shape[0]
    f64 = dict(dtype=torch.float64, device=device)
    gen = torch.as_tensor(lat.gen, **f64)
    nb = len(offset) // 2
    resp = torch.as_tensor(lat.gen.T @ response, **f64).reshape(dims, nb, 2)
    off = torch.as_tensor(offset, **f64).reshape(nb, 2)
    cut = 1.0 + 1e-12
    # The tile and interval stages run on a radius and a cube bound padded far past float64 rounding, so a cell the
    # exact single-cell test admits on a tangent row, at the cube face or at a tile's bound is never cut by rounding.
    pad = 1e-9
    radius_pad = radius * (1.0 + pad) + pad
    cut_pad = cut + pad
    others = [i for i in range(dims) if i != row_axis]
    lo, size = lat.lo, lat.size
    sync = torch.cuda.synchronize if torch.device(device or "cpu").type == "cuda" else (lambda: None)
    sync()
    t0 = time.perf_counter()
    # tiles: the census box test on (whole row axis) x (tile of row starts)
    starts = [np.arange(lo[i], lo[i] + size[i], tile) for i in others]
    tlo = np.array(list(itertools.product(*starts)), np.int64).reshape(-1, len(others))
    text = np.minimum(tlo + tile, (lo + size)[others][None, :]) - tlo
    blo = np.zeros((len(tlo), dims), np.int64)
    bext = np.zeros((len(tlo), dims), np.int64)
    blo[:, others], bext[:, others] = tlo, text
    blo[:, row_axis], bext[:, row_axis] = lo[row_axis], size[row_axis]
    blo_t, bext_t = torch.as_tensor(blo, device=device), torch.as_tensor(bext, device=device)
    half = (bext_t - 1).double() / 2.0
    center = blo_t.double() + half
    keep = ((center @ gen.T).abs() - half @ gen.abs().T <= cut_pad).all(1)
    d = (center @ resp.reshape(dims, -1)).reshape(-1, nb, 2) + off[None]
    dev = torch.sqrt(((half @ resp.abs().reshape(dims, -1)).reshape(-1, nb, 2) ** 2).sum(2))
    keep &= (torch.linalg.norm(d, dim=2) - dev <= radius_pad).all(1)
    blo_t, bext_t = blo_t[keep], bext_t[keep]
    sync()
    t_tiles = time.perf_counter() - t0
    # rows of the surviving tiles
    local = torch.cartesian_prod(*[torch.arange(tile, device=device)] * len(others)).reshape(-1, len(others))
    R = (blo_t[:, None, others] + local[None]).reshape(-1, len(others))
    R = R[(local[None] < bext_t[:, None, others]).all(2).reshape(-1)]
    g_row = resp[row_axis]
    resp_o = resp[others].reshape(len(others), -1)
    gen_row, gen_o = gen[:, row_axis], gen[:, others]
    cells, n_rows, n_candidates = [], len(R), 0
    r2 = radius_pad**2
    for a in range(0, len(R), chunk):
        r = R[a : a + chunk]
        rd = r.double()
        A0 = (rd @ resp_o).reshape(-1, nb, 2) + off[None]
        qa = (g_row**2).sum(1)[None, :]
        qb = (A0 * g_row[None]).sum(2)
        qc = (A0**2).sum(2) - r2
        disc = qb * qb - qa * qc
        empty = (disc < 0).any(1) | ((qa == 0) & (qc > 0)).any(1)
        root = torch.sqrt(disc.clamp(min=0.0))
        qs = torch.where(qa > 0, qa, 1.0)
        tlo_b = torch.where(qa > 0, (-qb - root) / qs, -math.inf)
        thi_b = torch.where(qa > 0, (-qb + root) / qs, math.inf)
        lo_t, hi_t = tlo_b.max(1).values, thi_b.min(1).values
        s = rd @ gen_o.T
        gnz = gen_row != 0
        e1 = (-cut_pad - s) / torch.where(gnz, gen_row, 1.0)[None]
        e2 = (cut_pad - s) / torch.where(gnz, gen_row, 1.0)[None]
        lo_t = torch.maximum(lo_t, torch.where(gnz[None], torch.minimum(e1, e2), -math.inf).max(1).values)
        hi_t = torch.minimum(hi_t, torch.where(gnz[None], torch.maximum(e1, e2), math.inf).min(1).values)
        empty |= ((~gnz)[None] & (s.abs() > cut_pad)).any(1)
        first = torch.clamp(torch.floor(lo_t) - 1, min=float(lo[row_axis]))
        last = torch.clamp(torch.ceil(hi_t) + 1, max=float(lo[row_axis] + size[row_axis] - 1))
        length = torch.where(empty | (last < first), 0.0, last - first + 1).long()
        n_candidates += int(length.sum())
        if not int(length.sum()):
            continue
        which = torch.repeat_interleave(torch.arange(len(r), device=device), length)
        step = torch.arange(len(which), device=device) - torch.repeat_interleave(
            torch.cumsum(length, 0) - length, length
        )
        n = torch.empty((len(which), dims), dtype=torch.int64, device=device)
        n[:, others] = r[which]
        n[:, row_axis] = first.long()[which] + step
        nd = n.double()
        ok = ((nd @ gen.T).abs() <= cut).all(1)
        dd = (nd @ resp.reshape(dims, -1)).reshape(-1, nb, 2) + off[None]
        ok &= (torch.linalg.norm(dd, dim=2) <= radius).all(1)
        cells.append(n[ok])
    out = torch.cat(cells) if cells else torch.zeros((0, dims), dtype=torch.int64, device=device)
    sync()
    return (
        out,
        {"tiles_s": t_tiles, "total_s": time.perf_counter() - t0},
        {
            "tiles": len(tlo),
            "tiles_kept": len(blo_t),
            "rows": n_rows,
            "candidates": n_candidates,
            "passes": len(out),
        },
    )


def rows_cmd(args):
    """Device row intervals against the census's box splitting on one lattice box (the e2e unit's box): the cells that
    pass the single-cell prefilter, the admitted keys, and the time of each enumeration without the exact tests."""
    import torch

    space, device, world, ref = wide_world(args.root, args.binned)
    frame, sky19, sync = world.frame, world.sky19, torch.cuda.synchronize
    later = [world.skies[k] for k in world.skies]
    gen, _, _ = cs.generators(frame, args.slab, later, device)
    u = cs.halton(200_000, space.dims)
    P = frame.params_from_unit(args.slab, u)
    ok = cs.admit(frame, sky19, ref, P, device)
    seeds = u[ok]
    if not len(seeds):
        raise SystemExit(f"slab {args.slab}: no admitted point among the Halton seeds")
    pick = len(seeds) // 2
    if args.center == "edge":
        t19 = sky19.track(frame, P[ok], device)
        pick = int(np.argmax(np.linalg.norm(t19 - np.asarray(ref)[None], axis=2).max(axis=1)))
    n0 = np.rint(seeds[pick] @ np.linalg.inv(gen).T).astype(np.int64)

    class Recording(cs.Lattice):
        def unit(self, n):
            self.seen.append(np.asarray(n))
            return super().unit(n)

    lat = Recording(gen, n0 - args.box // 2, np.full(space.dims, args.box))
    lat.seen = []
    real_admit, spent = cs.admit, {"admit_s": 0.0}

    def timed_admit(*a, **k):
        sync()
        t = time.perf_counter()
        r = real_admit(*a, **k)
        sync()
        spent["admit_s"] += time.perf_counter() - t
        return r

    cs.admit = timed_admit
    sync()
    t = time.perf_counter()
    _, keys_host, cube_points, passes = cs.enumerate_slab(frame, args.slab, lat, sky19, ref, device, lambda *a: None)
    sync()
    host_s = time.perf_counter() - t
    cs.admit = real_admit
    seen = np.concatenate(lat.seen) if lat.seen else np.zeros((0, space.dims), np.int64)
    inside = (np.abs(cs.Lattice.unit(lat, seen)) <= 1.0 + 1e-12).all(axis=1)
    host_cells = np.unique(lat.encode(seen[inside]))
    model = cs.prefilter_model(frame, args.slab, sky19, ref, device)
    radius = cs.ADMIT_PX + cs.PREFILTER_SLACK_PX
    row_intervals(lat, model, radius, args.row_axis, args.tile, device=device)
    cells, times, counts = row_intervals(lat, model, radius, args.row_axis, args.tile, device=device)
    dev_cells = np.unique(lat.encode(cells.cpu().numpy()))
    only_host = np.setdiff1d(host_cells, dev_cells)
    only_dev = np.setdiff1d(dev_cells, host_cells)
    n_dev = lat.decode(dev_cells)
    Pd = frame.params_from_unit(args.slab, lat.unit(n_dev))
    okd = real_admit(frame, sky19, ref, Pd, device)
    keys_dev = np.sort(dev_cells[okd])
    return {
        "gpu": torch.cuda.get_device_name(),
        "slab": args.slab,
        "box": args.box,
        "center": args.center,
        "row_axis": args.row_axis,
        "tile": args.tile,
        "host": {
            "enumerate_s": host_s,
            "admit_s": spent["admit_s"],
            "splitting_s": host_s - spent["admit_s"],
            "cube_points": int(cube_points),
            "prefilter_passes": int(passes),
            "admitted": len(keys_host),
        },
        "device": times | counts | {"admitted": len(keys_dev)},
        "passes_identical": bool(len(only_host) == 0 and len(only_dev) == 0),
        "passes_only_host": len(only_host),
        "passes_only_device": len(only_dev),
        "admitted_keys_identical": bool(np.array_equal(np.sort(keys_host), keys_dev)),
        "speedup_splitting": (host_s - spent["admit_s"]) / times["total_s"],
    }


def reads_cmd(args):
    """Scattered and sorted 8-byte device reads through index_select over a 2 GiB array: the rate the gather kernel's
    reads would reach if each missed the cache."""
    import torch

    device = torch.device("cuda")
    sync = torch.cuda.synchronize
    src = torch.arange(1 << 28, dtype=torch.float64, device=device)
    # an odd multiplier permutes the residues mod 2^28, so the indices scatter without a random draw
    idx = (torch.arange(1 << 26, dtype=torch.int64, device=device) * 2654435761) % (1 << 28)
    out = {}
    for name, ix in (("random", idx), ("sorted", torch.sort(idx).values)):
        torch.index_select(src, 0, ix)
        sync()
        t = time.perf_counter()
        for _ in range(5):
            torch.index_select(src, 0, ix)
        sync()
        out[name] = {"reads_per_s": 5 * len(ix) / (time.perf_counter() - t)}
    return {"gpu": torch.cuda.get_device_name(), "array_bytes": 8 << 28, "reads": 1 << 26, "rates": out}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("merged", "dense", "e2e"):
        p = sub.add_parser(name)
        p.add_argument("root", type=Path, help="the wide strip root (one directory per strip, score/size-wide)")
        p.add_argument("binned", type=Path, help="the binned sector 19 field")
    sub.choices["merged"].add_argument("--slabs", type=int, nargs="+", default=[1, 2, 3, 4, 5])
    sub.choices["merged"].add_argument("--halton", type=int, default=700_000)
    sub.choices["merged"].add_argument("--min-members", type=int, default=1024)
    sub.choices["dense"].add_argument("--slabs", type=int, nargs="+", default=[2, 3, 4])
    sub.choices["dense"].add_argument("--half", type=int, default=4)
    sub.choices["e2e"].add_argument("--slab", type=int, default=3)
    sub.choices["e2e"].add_argument("--box", type=int, default=30)
    sub.choices["e2e"].add_argument("--center", choices=["median", "edge"], default="median")
    sub.choices["e2e"].add_argument("--geometry", action="store_true", help="admission and tracks through geometry.cu")
    p = sub.add_parser("geometry")
    p.add_argument("root", type=Path)
    p.add_argument("binned", type=Path)
    p.add_argument("--slab", type=int, default=3)
    p.add_argument("--members", type=int, default=32768)
    p = sub.add_parser("geometry32")
    p.add_argument("root", type=Path)
    p.add_argument("binned", type=Path)
    p.add_argument("--slab", type=int, default=3)
    p.add_argument("--members", type=int, default=32768)
    p.add_argument("--guard", type=float, default=0.01, help="pixels: the band about a rounding or admission boundary")
    p = sub.add_parser("rows")
    p.add_argument("root", type=Path)
    p.add_argument("binned", type=Path)
    p.add_argument("--slab", type=int, default=3)
    p.add_argument("--box", type=int, default=30)
    p.add_argument("--center", choices=["median", "edge"], default="median")
    p.add_argument("--row-axis", type=int, default=0)
    p.add_argument("--tile", type=int, default=5, help="row starts per tile edge in the tile pass")
    p = sub.add_parser("reads")
    p = sub.add_parser("narrow")
    p.add_argument("root", type=Path)
    p.add_argument("family", type=Path, help="the narrow family directory")
    p.add_argument("offsets", type=Path, help="null-offsets.tsv of the retained narrow null")
    for p in sub.choices.values():
        p.add_argument("--out", type=Path, required=True)
        if p.prog.split()[-1] not in ("merged", "rows"):
            p.add_argument("--lib", type=Path, required=True)
    args = ap.parse_args(argv)
    cmds = {
        "merged": merged_cmd,
        "dense": dense_cmd,
        "e2e": e2e_cmd,
        "geometry": geometry_cmd,
        "geometry32": geometry32_cmd,
        "rows": rows_cmd,
        "reads": reads_cmd,
        "narrow": narrow_cmd,
    }
    result = cmds[args.cmd](args)
    text = json.dumps(result, indent=1, sort_keys=True) + "\n"
    args.out.write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()
