#!/usr/bin/env python3
"""Blind short-window shift-and-add of one core of the star-subtracted sector 19 mosaic.

  search.py CI CJ CCD --out DIR

TESS_EV is the parent directory of this one and TESS_DATA the work directory of the CCD (binned/, stage2/mosaic.npy).
DIR receives search-ccdN-cI-J.json (threshold, peaks, tracks) and maps-ccdN-cI-J.npz (best score per window and pixel,
real and null); the maps are about 24 MB a core. 23 windows of 3 days stepped by 1 day, 9672 rate cells of ecliptic
velocity, a Gaussian kernel smeared along one bin of motion, a clipped matched filter over 12 bins or more, a null that
permutes the bins of each orbit by a fixed stride, the core's null maximum as threshold. Needs one CUDA card.
"""

import argparse
import json
import math
import os
import sys
import time
from functools import partial
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "gororoba_quantum"))

import parallel  # noqa: E402

C, M = 256, 128
NW, WIN, STRIDE, MINB = 23, 3.0, 37, 12
CI, CJ, CCD = 3, 3, 3
STEP = 0.4375
LON = 20 + STEP * np.arange(104)  # westward ecliptic longitude rate, arcsec/h
LAT = STEP * (np.arange(93) - 46)  # ecliptic latitude rate, arcsec/h
NMS_PX, SHARE_PX, LINK_PX = 5.0, 3.0, 2.0
EPS = math.radians(23.4392911)


def jacobian(info):
    """(2, 2) pixel velocity (px/d) of one arcsec/h of westward longitude and of latitude at the core center."""
    x = np.array([CI * C + C / 2 + info["c0"] - 1, CJ * C + C / 2 + info["r0"] - 1])
    ra, dec = np.radians(info["frame"].all_pix2world(x[None], 0)[0])
    R = np.array([[1, 0, 0], [0, math.cos(EPS), math.sin(EPS)], [0, -math.sin(EPS), math.cos(EPS)]])
    v = R @ np.array([math.cos(dec) * math.cos(ra), math.cos(dec) * math.sin(ra), math.sin(dec)])
    lon, lat = math.atan2(v[1], v[0]), math.asin(v[2])

    def pix(lo, la):
        q = R.T @ np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)])
        return info["frame"].all_world2pix(np.degrees([[math.atan2(q[1], q[0]) % (2 * math.pi), math.asin(q[2])]]), 0)[
            0
        ]

    d = math.radians(100 / 3600)
    west = (pix(lon - d / math.cos(lat), lat) - pix(lon + d / math.cos(lat), lat)) / 200
    north = (pix(lon, lat + d) - pix(lon, lat - d)) / 200
    return np.stack([west, north], 1) * 24


def permutation(T, has):
    """Each bin's null partner; the loop over the two orbits runs serially, under 1 ms on the build host."""
    cut = int(np.argmax(np.diff(T))) + 1
    out = np.arange(len(T))
    for a, b in ((0, cut), (cut, len(T))):
        ids = np.arange(a, b)[has[a:b]]
        n = len(ids)
        step = next(s for s in range(STRIDE, STRIDE + n) if math.gcd(s, n) == 1)
        out[ids] = ids[(step * np.arange(n)) % n]
        print(f"orbit bins {a} to {b - 1}: {n} with data, stride {step}", flush=True)
    return out, cut


def kernel(s, dev):
    h = int(math.ceil(np.abs(s).max() / 2)) + 3
    o = np.arange(-h, h + 1)
    tau = (np.arange(41) + 0.5) / 41 - 0.5
    k = np.exp(
        -((o[None, None, :] - tau[:, None, None] * s[0]) ** 2 + (o[None, :, None] - tau[:, None, None] * s[1]) ** 2)
        / 1.28
    ).mean(0) / (2 * math.pi * 0.64)
    return torch.from_numpy(k).float().to(dev), h


def suppress(score, cell, vel, thr):
    y, x = np.nonzero(score > thr)
    s = score[y, x]
    order = np.argsort(-s, kind="stable")
    p = np.stack([x + CI * C, y + CJ * C], 1)[order].astype(float)
    v = vel[cell[y, x]][order]
    s = s[order]
    keep = []
    alive = np.ones(len(s), bool)
    for i in range(len(s)):
        if not alive[i]:
            continue
        keep.append(i)
        dp = p - p[i]
        dv = v - v[i]
        dv2 = (dv**2).sum(1)
        tau = np.clip(-(dp * dv).sum(1) / np.maximum(dv2, 1e-9), -WIN / 2, WIN / 2)
        alive &= ~((np.hypot(*dp.T) <= NMS_PX) | (np.hypot(*(dp + dv * tau[:, None]).T) <= SHARE_PX))
    return [
        {"x": float(p[i, 0]), "y": float(p[i, 1]), "vx": float(v[i, 0]), "vy": float(v[i, 1]), "score": float(s[i])}
        for i in keep
    ]


def suppress_job(job, vel, thr, ci, cj):
    """suppress() of one window's maps on core (ci, cj), for a pool worker that holds no core yet."""
    global CI, CJ
    CI, CJ = ci, cj
    score, cell = job
    return suppress(score, cell, vel, thr)


def link(peaks):
    """Chains of peaks of consecutive windows (centers 1 day apart), one to one, smallest mismatch first.

    The loop over window pairs runs serially: 10 ms at most over the cores of CCDs 3 and 4 on the build host.
    """
    nxt, prv = {}, {}
    for k in range(len(peaks) - 1):
        cand = []
        for i, a in enumerate(peaks[k]):
            for j, b in enumerate(peaks[k + 1]):
                d = max(
                    math.hypot(a["x"] + a["vx"] - b["x"], a["y"] + a["vy"] - b["y"]),
                    math.hypot(b["x"] - b["vx"] - a["x"], b["y"] - b["vy"] - a["y"]),
                )
                if d <= LINK_PX:
                    cand.append((d, i, j))
        for _d, i, j in sorted(cand):
            if (k, i) not in nxt and (k + 1, j) not in prv:
                nxt[k, i] = (k + 1, j)
                prv[k + 1, j] = (k, i)
    tracks = []
    for head in sorted(nxt):
        if head in prv:
            continue
        t = [head]
        while t[-1] in nxt:
            t.append(nxt[t[-1]])
        tracks.append([dict(window=k, **peaks[k][i]) for k, i in t])
    return tracks


def main():
    """One core's search. The 9672 rate cells are built serially, 26 ms on the build host."""
    global CI, CJ, CCD, torch
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("ci", type=int)
    parser.add_argument("cj", type=int)
    parser.add_argument("ccd", type=int)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    CI, CJ, CCD = args.ci, args.cj, args.ccd
    args.out.mkdir(parents=True, exist_ok=True)
    EV, WK = Path(os.environ["TESS_EV"]), Path(os.environ["TESS_DATA"])
    sys.path[:0] = [str(EV), str(EV / "search-limits"), str(EV.parents[2] / "gororoba_quantum")]
    import in_grid_forced_scores as g
    import torch

    t0 = time.time()
    dev = "cuda"
    ccd = g._ccd()
    ccd.set_ccd(CCD)
    ccd.check_field(WK / "binned")
    info = g.field(WK)
    T = info["times"]
    nb = len(T)
    x0, y0 = CI * C - M, CJ * C - M
    R = C + 2 * M
    xa, xb, ya, yb = max(x0, 0), min(x0 + R, info["nx"]), max(y0, 0), min(y0 + R, info["ny"])
    cube = np.array(np.load(WK / "stage2/mosaic.npy", mmap_mode="r")[:, ya:yb, xa:xb], np.float64)
    a, q = ccd.stage3_background(cube, T, "V4")
    del cube
    w = np.where(np.isfinite(a) & np.isfinite(q) & (q > 0), 1 / q, 0)
    wr = (np.where(w > 0, a, 0) * w).astype(np.float32)
    w = w.astype(np.float32)
    del a, q
    pad = ((0, 0), (ya - y0, y0 + R - yb), (xa - x0, x0 + R - xb))  # off the chip: weight zero
    wr = torch.from_numpy(np.pad(wr, pad))
    w = torch.from_numpy(np.pad(w, pad))
    if w.shape != (nb, R, R):
        raise SystemExit(f"cube shape {tuple(w.shape)}")
    ccd.release_gpu()
    print(f"background {time.time() - t0:.0f} s", flush=True)

    J = jacobian(info)
    vel = np.array([J @ [lo, la] for la in LAT for lo in LON])  # (cells, 2) px/d
    if np.abs(vel).max() * WIN / 2 >= M - 1:
        raise SystemExit(f"rate box exceeds the margin: {np.abs(vel).max()} px/d")
    smear = np.rint(vel * 0.125).astype(int)
    groups, inv = np.unique(smear, axis=0, return_inverse=True)
    inv = inv.ravel()
    print("jacobian px/d per arcsec/h", J.tolist(), "cells", len(vel), "smear groups", len(groups), flush=True)
    sfx = f"-ccd{CCD}-c{CI}-{CJ}"
    has = np.ones(nb, bool)
    perm, cut = permutation(T, has)
    print("bins with data", int((w > 0).flatten(1).any(1).sum()), flush=True)
    start = T[0] + np.arange(NW)
    center = start + WIN / 2
    wins = [np.nonzero((T >= s) & (T < s + WIN))[0] for s in start]
    if max(len(x) for x in wins) > 25 or wins[-1][-1] != nb - 1:
        raise SystemExit(f"window bins {[len(x) for x in wins]}")
    best = torch.full((2, NW, C, C), -1e9, device=dev)
    arg = torch.zeros((2, NW, C, C), dtype=torch.int32, device=dev)
    off = torch.arange(C, device=dev)
    base = ((off[:, None] + M) * R + (off[None, :] + M)).reshape(-1)
    P = torch.empty((nb, R * R), device=dev)
    Q = torch.empty((nb, R * R), device=dev)
    for gi, s in enumerate(groups):
        k, h = kernel(s, dev)
        k2 = k * k
        for b in range(0, nb, 16):
            F = torch.nn.functional.conv2d(wr[b : b + 16, None].to(dev), k[None, None], padding=h)[:, 0]
            W = torch.nn.functional.conv2d(w[b : b + 16, None].to(dev), k2[None, None], padding=h)[:, 0]
            ok = W > 0
            sw = torch.where(ok, W, torch.ones_like(W)).sqrt()
            z = (F / sw).flatten(1)
            sc = 1.4826 * torch.where(ok.flatten(1), z.abs(), torch.full_like(z, float("nan"))).nanmedian(1).values
            psi = torch.nan_to_num(z / sc[:, None]).clamp(-3, 3)
            P[b : b + 16] = torch.where(ok.flatten(1), psi * sw.flatten(1), 0)
            Q[b : b + 16] = torch.where(ok.flatten(1), W.flatten(1), 0)
        cells = np.nonzero(inv == gi)[0]
        V = torch.from_numpy(vel[cells]).float().to(dev)
        ids = torch.from_numpy(cells).int().to(dev)
        for null in (0, 1):
            for wi, slots in enumerate(wins):
                src = perm[slots] if null else slots
                dt = torch.from_numpy(T[slots] - center[wi]).float().to(dev)
                Pw = P[torch.from_numpy(src).to(dev)]
                Qw = Q[torch.from_numpy(src).to(dev)]
                for c0 in range(0, len(cells), 48):
                    v = V[c0 : c0 + 48]
                    shift = torch.round(v[:, 1:2] * dt[None]).long() * R + torch.round(v[:, 0:1] * dt[None]).long()
                    num = torch.zeros((len(v), C * C), device=dev)
                    den = torch.zeros_like(num)
                    cnt = torch.zeros_like(num)
                    for t in range(len(slots)):
                        idx = base[None] + shift[:, t : t + 1]
                        qv = Qw[t][idx]
                        num += Pw[t][idx]
                        den += qv
                        cnt += qv > 0
                    S = torch.where(cnt >= MINB, num / den.clamp_min(1e-30).sqrt(), -1e9)
                    m, i = S.max(0)
                    m = m.reshape(C, C)
                    i = ids[c0 : c0 + 48][i].reshape(C, C)
                    up = m > best[null, wi]
                    best[null, wi] = torch.where(up, m, best[null, wi])
                    arg[null, wi] = torch.where(up, i, arg[null, wi])
        print(
            f"group {gi + 1}/{len(groups)} smear {s.tolist()} cells {len(cells)} {time.time() - t0:.0f} s", flush=True
        )
    best = best.cpu().numpy()
    arg = arg.cpu().numpy()
    np.savez(args.out / f"maps{sfx}.npz", best=best, arg=arg, vel=vel, center=center, nbins=[len(x) for x in wins])
    nullmax = best[1].max((1, 2))
    thr = float(nullmax.max())
    one = partial(suppress_job, vel=vel, thr=thr, ci=CI, cj=CJ)
    both = parallel.ordered_map(one, [(best[n, i], arg[n, i]) for n in (0, 1) for i in range(NW)], min_items=1)
    peaks, nullpeaks = both[:NW], both[NW:]
    tracks = link(peaks)
    json.dump(
        {
            "ccd": CCD,
            "core": [CI, CJ],
            "cells": len(vel),
            "jacobian": J.tolist(),
            "orbit_cut": cut,
            "stride": STRIDE,
            "threshold": thr,
            "center": center.tolist(),
            "bins": [len(x) for x in wins],
            "null_max": nullmax.tolist(),
            "real_max": best[0].max((1, 2)).tolist(),
            "peaks": peaks,
            "null_peaks": nullpeaks,
            "tracks": tracks,
            "seconds": time.time() - t0,
        },
        open(args.out / f"search{sfx}.json", "w"),
    )
    print("threshold", thr, "peaks", [len(p) for p in peaks], "tracks", len(tracks))


if __name__ == "__main__":
    main()
