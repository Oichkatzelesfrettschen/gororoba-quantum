#!/usr/bin/env python3
"""Catalogued asteroids of sector 19 camera 1 CCD 3 as the calibration set of the search.

  asteroid_scores.py extract --workdir DIR --raw FLUX.npy --cache DIR --extract OUT.npz [--n N] [--cores K]
  asteroid_scores.py tables  --workdir DIR --cache DIR --extract IN.npz --out DIR [--posthoc]

--workdir is the CCD 3 search work directory (binned/ and stage2/mosaic.npy, the star-subtracted cube), --raw the
binned cube before star subtraction, --cache the answers of fetch_tracks.py. extract runs on a CUDA card and writes
F and W of every track and offset place (tess.forced_track, computed per 256-pixel core); tables runs on the CPU and
writes asteroid-scores.tsv and result-tables.md into --out (--posthoc, the retained tables) or
asteroid-scores-a1.tsv and result-tables-a1.md (prediction A1 of PREDICTIONS.md).

The clip of the score is 3 per bin, not the 1.345 of tess.blind_search.score_images, and the frame scale of a bin is
taken over the offset places of all bodies. --n takes the first N bodies of the fetch order.

The loops over the bodies that read and build tracks run through parallel.py (serial: 1.8 s of cache reads and 5.1 s
of tracks for 4,211 bodies on the build host); the predicted z is one array expression over the bodies. The delete-one-
core loop stays serial at 1.3 ms for 64 cores.
"""

from __future__ import annotations

import argparse
import functools
import json
import sys
import time
import warnings
from pathlib import Path
from typing import Any

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.special import ndtr

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[3] / "gororoba_quantum")]

import fetch_tracks  # noqa: E402

import parallel  # noqa: E402
from tess import forced_track as ft  # noqa: E402

SUB, NOFF, CLIP = 9, 48, 3.0
HALF, MINBINS, MINNULL = ft.HALF, ft.MIN_BINS, ft.MIN_PLACES
SETS = ("raw", "star")


def pixel_track(
    cache: Path, day: np.ndarray, frame: Any, origin: list[float], times: np.ndarray, name: str
) -> tuple[np.ndarray, np.ndarray] | str:
    """(bins, SUB, 2) frame pixels and the magnitude of each bin of one body, or why it has no track.

    An instant the frame cannot invert lies at -1e6, outside every stamp.
    """
    found = fetch_tracks.ephemeris(cache, name, day)
    if isinstance(found, str):
        return found
    radec, mag = found
    sub = (times[:, None] + np.linspace(-1, 1, SUB)[None] * 1.5 / 24 * (1 - 1 / SUB)).ravel()
    ra = np.degrees(np.unwrap(np.radians(radec[:, 0])))
    sky = np.stack([CubicSpline(day, ra)(sub) % 360, CubicSpline(day, radec[:, 1])(sub)], 1)
    p = frame.all_world2pix(sky, 0, quiet=True)
    bad = ~(np.abs((frame.all_pix2world(p, 0) - sky + 180) % 360 - 180) < 1e-3).all(1)
    p[bad] = -1e6
    p = p - origin
    p[bad] = -1e6
    return p.reshape(len(times), SUB, 2), np.interp(times, day, mag)


def body_tracks(
    cache: Path, bodies: list[dict[str, Any]], day: np.ndarray, info: dict[str, Any]
) -> tuple[list[str], np.ndarray, np.ndarray, dict[str, list[str]]]:
    """Names, tracks and magnitudes of the bodies with a track, and the others by reason, in the order of bodies."""
    origin = [info["c0"] - 1, info["r0"] - 1]
    one = functools.partial(pixel_track, cache, day, info["frame"], origin, info["times"])
    names, tracks, magnitudes = [], [], []
    skipped: dict[str, list[str]] = {}
    found = parallel.ordered_map(one, [b["name"] for b in bodies])
    for body, track in zip(bodies, found, strict=True):
        if isinstance(track, str):
            skipped.setdefault(track, []).append(body["name"])
            continue
        names.append(body["name"])
        tracks.append(track[0])
        magnitudes.append(track[1])
    return names, np.stack(tracks), np.stack(magnitudes), skipped


def extract(args: argparse.Namespace) -> None:
    import torch

    B, day, info = fetch_tracks.bodies(args.workdir)
    B = B[: args.n]
    n, cores = args.n, args.cores
    ccd = fetch_tracks.g._ccd()
    T = info["times"]
    nb = len(T)
    nx, ny = info["nx"], info["ny"]
    names, TR, V, skipped = body_tracks(args.cache, B, day, info)
    nbody = len(names)
    print(nbody, "bodies with tracks; skipped", {k: len(v) for k, v in skipped.items()}, flush=True)
    OFF = ft.offset_places(NOFF)
    cen = np.rint(np.clip(TR.mean(2), -1e6, 1e6)).astype(np.int64)
    pos = cen[:, None] + OFF[None, :, None]  # (body, offset, bin, xy)
    valid = (pos >= HALF).all(-1) & (pos[..., 0] < nx - HALF) & (pos[..., 1] < ny - HALF)
    F = np.zeros((2, nbody, NOFF + 1, nb))
    W = np.zeros_like(F)
    src = [np.load(args.raw, mmap_mode="r"), np.load(args.workdir / "stage2/mosaic.npy", mmap_mode="r")]
    dev = "cuda"
    off = torch.arange(-HALF, HALF + 1, device=dev, dtype=torch.float64)
    C = ccd.CORE
    yy, xx = torch.meshgrid(off, off, indexing="ij")
    yy, xx = yy.flatten(), xx.flatten()
    iy, ix = yy.long(), xx.long()
    done = 0
    start = time.time()
    for ci in range(8):
        for cj in range(8):
            if done >= cores:
                break
            done += 1
            x0, y0 = ci * C, cj * C
            X0, X1, Y0, Y1 = max(0, x0 - 16), min(nx, x0 + C + 16), max(0, y0 - 16), min(ny, y0 + C + 16)
            inside = valid & (pos[..., 0] >= x0) & (pos[..., 0] < x0 + C) & (pos[..., 1] >= y0) & (pos[..., 1] < y0 + C)
            bi, oi, ti = np.nonzero(inside)
            if not len(bi):
                continue
            R = []
            for c in src:
                a, q = ccd.stage3_background(np.array(c[:, Y0:Y1, X0:X1], np.float64), T, "V4")
                w = np.where(np.isfinite(a) & np.isfinite(q) & (q > 0), 1 / q, 0)
                R.append((torch.from_numpy(np.where(w > 0, a, 0) * w).to(dev), torch.from_numpy(w).to(dev)))
                ccd.release_gpu()
            h, wid = Y1 - Y0, X1 - X0
            # the kernel depends on (body, bin) alone, so it is shared by the offset places of a chunk
            code, inv = np.unique(bi * nb + ti, return_inverse=True)
            frac = torch.from_numpy(TR[code // nb, code % nb] - cen[code // nb, code % nb][:, None]).to(dev)
            kern = torch.empty((len(code), len(xx)), dtype=torch.float64, device=dev)
            for s in range(0, len(code), 4000):
                f = frac[s : s + 4000]
                kern[s : s + 4000] = torch.exp(
                    -((xx[None, None] - f[..., 0:1]) ** 2 + (yy[None, None] - f[..., 1:2]) ** 2) / (2 * ft.SIGMA_PX**2)
                ).mean(1) / (2 * np.pi * ft.SIGMA_PX**2)
            px = torch.from_numpy(pos[bi, oi, ti, 0] - X0).to(dev)
            py = torch.from_numpy(pos[bi, oi, ti, 1] - Y0).to(dev)
            t = torch.from_numpy(ti).to(dev)
            inv = torch.from_numpy(inv.ravel()).to(dev)
            fo = torch.empty((2, len(bi)), dtype=torch.float64, device=dev)
            wo = torch.empty_like(fo)
            for s in range(0, len(bi), 20000):
                r = py[s : s + 20000, None] + iy
                c = px[s : s + 20000, None] + ix
                ok = (r >= 0) & (r < h) & (c >= 0) & (c < wid)
                flat = t[s : s + 20000, None] * h * wid + r.clamp(0, h - 1) * wid + c.clamp(0, wid - 1)
                k = kern[inv[s : s + 20000]] * ok
                for m, (dw, w) in enumerate(R):
                    fo[m, s : s + 20000] = (dw.reshape(-1)[flat] * k).sum(1)
                    wo[m, s : s + 20000] = (w.reshape(-1)[flat] * k * k).sum(1)
            F[:, bi, oi, ti] = fo.cpu().numpy()
            W[:, bi, oi, ti] = wo.cpu().numpy()
            del R, kern
            ccd.release_gpu()
            print(f"core {ci},{cj}: {len(bi)} stamps, {time.time() - start:.0f} s", flush=True)
    np.savez(
        args.extract, F=F.astype(np.float32), W=W.astype(np.float32), V=V, name=names, n=n, skipped=json.dumps(skipped)
    )


def huber_mean(mu):
    """E clip(mu + X, -3, 3), X standard normal."""
    a, b = -3 - mu, 3 - mu

    def phi(x):
        return np.exp(-x * x / 2) / np.sqrt(2 * np.pi)

    return -3 * ndtr(a) + 3 * ndtr(-b) + mu * (ndtr(b) - ndtr(a)) + phi(a) - phi(b)


def crossing(centers, share):
    for i in range(1, len(share)):
        if share[i - 1] >= 0.5 > share[i]:
            step = (share[i - 1] - 0.5) / (share[i - 1] - share[i])
            return f"{centers[i - 1] + step * (centers[i] - centers[i - 1]):.2f}"
    return "not crossed inside the table" if min(share, default=1) >= 0.5 else "below one half from the first bin"


def paired(a, b):
    """Mean ln(b/a) and its standard error; ln(sum b / sum a) and its jackknife standard error."""
    d = np.log(b / a)
    n = len(d)
    j = np.log((b.sum() - b) / (a.sum() - a))
    se = np.sqrt((n - 1) / n * ((j - j.mean()) ** 2).sum())
    return n, d.mean(), d.std(ddof=1) / np.sqrt(n), d.std(ddof=1), np.log(b.sum() / a.sum()), se


def core_labels(args, names, C=256):
    """The 256-pixel core of each body's middle place, the group of the jackknife."""
    _, day, info = fetch_tracks.bodies(args.workdir)
    read = functools.partial(fetch_tracks.ephemeris, args.cache, day=day)
    mid = []
    for nm, found in zip(names, parallel.ordered_map(read, [str(nm) for nm in names]), strict=True):
        if isinstance(found, str):
            raise SystemExit(f"{nm}: {found}")
        mid.append(found[0][len(day) // 2])
    p = info["frame"].all_world2pix(np.array(mid), 0, quiet=True) - [info["c0"] - 1, info["r0"] - 1]
    c = np.clip(np.nan_to_num(p) // C, 0, 7).astype(int)
    return c[:, 0] * 8 + c[:, 1]


def core_errors(a, b, label):
    """Delete-one-core jackknife standard errors of mean ln(b/a) and of ln(sum b / sum a)."""
    mean = ft.paired_change(a, b, label)
    keys = np.unique(label)
    j = np.array([np.log(b[label != c].sum() / a[label != c].sum()) for c in keys])
    return mean.groups, mean.standard_error, np.sqrt((len(keys) - 1) / len(keys) * ((j - j.mean()) ** 2).sum())


def tables(args: argparse.Namespace) -> None:
    """posthoc False: the run of prediction A1. True (A2): flux less the offset-place flux, the offset-place mean score
    inside z predicted, pull on uncapped bodies, core jackknife."""
    posthoc = args.posthoc
    tag = "" if posthoc else "-a1"
    d = np.load(args.extract)
    F, W, Vt, name = d["F"].astype(float), d["W"].astype(float), d["V"], d["name"]
    skipped = json.loads(str(d["skipped"]))
    nbody = len(name)
    ok = W > 0
    Wp = np.where(ok, W, 1.0)
    sc = np.stack([ft.bin_scale(F[m], W[m]) for m in range(2)])  # (set, bin)
    calibrated = ft.calibrated_bins(sc)
    scored = ok & calibrated[:, None, None]
    S, cap, n = (np.stack(x) for x in zip(*(ft.track_scores(F[m], W[m], sc[m], CLIP) for m in range(2)), strict=True))
    zn = np.where(scored, F / np.sqrt(Wp), np.nan) / np.where(calibrated, sc, 1.0)[:, None, None]
    sw = np.where(scored, np.sqrt(W), 0)
    norm = np.sqrt(np.where(n > 0, np.where(scored, W, 0).sum(-1), 1.0))
    use = n[:, :, 0] > MINBINS
    nv = n[:, :, 1:] > MINBINS
    mu, sd = (np.stack(x) for x in zip(*(ft.offset_null(S[m], n[m]) for m in range(2)), strict=True))
    keep = (use & np.isfinite(sd)).all(0)
    on = ok[:, :, 0]
    Et = 10 ** (0.4 * (20.44 - Vt + 0.75))
    E = np.where(keep, (Et * on).sum(-1) / np.maximum(on.sum(-1), 1), np.nan)
    V = np.where(keep, (Vt * on).sum(-1) / np.maximum(on.sum(-1), 1), np.nan)  # per set
    E, V = E[0], V[0]
    z = (S[:, :, 0] - mu) / sd
    med, A = (np.stack(x) for x in zip(*(ft.flux_amplitudes(F[m], W[m], sc[m]) for m in range(2)), strict=True))
    base = np.where(nv, med[:, :, 1:], np.nan)
    with warnings.catch_warnings():
        # A body outside both bin cuts has no offset place; keep drops it from every table.
        warnings.simplefilter("ignore", RuntimeWarning)
        base = np.nanmedian(base, -1) if posthoc else np.zeros((2, nbody))  # offset-place flux
    rm, rw = (med[:, :, 0] - base) / E, (A[:, :, 0] - base) / E
    capped = (((zn[:, :, 0] >= 3) & on).sum(-1) / np.maximum(n[:, :, 0], 1)) > 0.5
    idx = np.nonzero(keep)[0]
    idx = idx[np.lexsort((name[idx], V[idx]))]
    row = np.arange(len(idx))
    even, odd = idx[row % 2 == 0], idx[row % 2 == 1]
    scale = [float(np.median(rm[m, even])) for m in range(2)]

    def zpred(m, s):
        """The predicted z of every body of idx at flux scale s."""
        lit = np.ascontiguousarray(scored[m, idx, 0])
        root = np.ascontiguousarray(sw[m, idx, 0])
        mm = np.where(lit, s * Et[idx] * root / np.where(calibrated[m], sc[m], 1.0), 0)
        if not posthoc:
            return (huber_mean(mm) * root).sum(-1) / norm[m, idx, 0] / sd[m, idx]
        beta = np.where(lit, (mu[m, idx] * norm[m, idx, 0] / root.sum(-1))[:, None], 0)
        return ((huber_mean(mm + beta) * root).sum(-1) / norm[m, idx, 0] - mu[m, idx]) / sd[m, idx]

    zp = np.full((2, nbody), np.nan)
    dz = np.full((2, nbody), np.nan)
    sig = []
    for m in range(2):
        bright = even[V[even] < 20]
        logs = np.log(rm[m, bright][rm[m, bright] > 0])
        sig.append(float(1.4826 * np.median(np.abs(logs - np.median(logs)))))
        zp[m, idx] = zpred(m, scale[m])
        dz[m, idx] = zpred(m, scale[m] * (1 + sig[m])) - zp[m, idx]
    core = np.zeros(nbody, int)
    core[idx] = core_labels(args, name[idx])
    with open(args.out / f"asteroid-scores{tag}.tsv", "w") as f:
        print(
            "row\tname\tV\texpected_e_s",
            *(
                f"{k}_{c}"
                for k in SETS
                for c in (
                    "bins",
                    "places",
                    "flux_ratio_median",
                    "flux_ratio_weighted",
                    "score",
                    "null_mean",
                    "null_sd",
                    "z",
                    "z_predicted",
                    "cap_fraction_of_score",
                    "capped",
                )
            ),
            "core",
            sep="\t",
            file=f,
        )
        for r, b in enumerate(idx):
            print(
                r,
                name[b],
                f"{V[b]:.3f}",
                f"{E[b]:.4f}",
                *(
                    v
                    for m in range(2)
                    for v in (
                        n[m, b, 0],
                        nv[m, b].sum(),
                        f"{rm[m, b]:.4f}",
                        f"{rw[m, b]:.4f}",
                        f"{S[m, b, 0]:.4f}",
                        f"{mu[m, b]:.4f}",
                        f"{sd[m, b]:.4f}",
                        f"{z[m, b]:.4f}",
                        f"{zp[m, b]:.4f}",
                        f"{S[m, b, 0] / cap[m, b, 0]:.3f}",
                        int(capped[m, b]),
                    )
                ),
                core[b],
                sep="\t",
                file=f,
            )
    out: list[str] = []
    say = out.append

    def span(a, c):
        return a if a == "all" else f"{a}-{c}"

    def q(v):
        return "{1:.3f} ({0:.3f} to {2:.3f})".format(*np.nanquantile(v, [0.16, 0.5, 0.84]))

    def head(title, columns):
        say(f"\n## {title}\n\n| {' | '.join(columns)} |\n|{'---|' * len(columns)}")

    edges = np.arange(17, 23.01, 0.5)
    bins = [(a, a + 0.5, idx[(V[idx] >= a) & (V[idx] < a + 0.5)]) for a in edges[:-1]]
    bins = [x for x in bins if len(x[2])]
    rest = idx[(V[idx] < 17) | (V[idx] >= 23)]
    unread = {k: len(v) for k, v in skipped.items()}
    short = int((~use).any(0).sum())
    thin = int((use.all(0) & ~keep).sum())
    say(
        f"Bodies requested {int(d['n'])}, with tracks {nbody}, scored in both image sets {len(idx)}; skipped {unread}; "
        f"dropped by the coverage rule {nbody - len(idx)} ({short} with {MINBINS} bins or fewer on the images, {thin} "
        f"more with fewer than {MINNULL} of {NOFF} offset places of more than {MINBINS} bins). Scored with V outside "
        f"17 to 23, in the rows 'all' and in no magnitude bin: {len(rest)}. Capped: raw "
        f"{int(capped[0, idx].sum())}, star {int(capped[1, idx].sum())}."
    )
    if posthoc:
        say("\nPost hoc (prediction A2): the flux ratios are less the offset-place flux of the same track.")
        head("Offset-place flux over expectation, median (subtracted below)", ["V", "bodies", "raw", "star"])
        for a, c, s in bins + [("all", "", idx)]:
            say(
                f"| {span(a, c)} | {len(s)} | {np.median(base[0, s] / E[s]):.4f} | {np.median(base[1, s] / E[s]):.4f} |"
            )
    head(
        "Table 1. Flux over expectation, median (16 to 84 percent)",
        ["V", "bodies", "raw, median of bins", "star, median of bins", "raw, weighted", "star, weighted"]
        + ["star, offset places"],
    )
    for a, c, s in bins + [("all", "", idx)]:
        offr = ((med[1, s, 1:] - base[1, s, None]) / E[s, None])[nv[1, s]]
        say(f"| {span(a, c)} | {len(s)} | {q(rm[0, s])} | {q(rm[1, s])} | {q(rw[0, s])} | {q(rw[1, s])} | {q(offr)} |")
    say(
        f"\nScale fitted on even rows (median of bins): raw {scale[0]:.4f}, star {scale[1]:.4f}. Robust sd of ln flux "
        f"ratio, even rows V under 20: raw {sig[0]:.3f}, star {sig[1]:.3f}."
    )
    head(
        "Table 2. Score z, median (16 to 84 percent), and offset-place null",
        ["V", "bodies", "raw z", "star z", "raw null mean / sd", "star null mean / sd"],
    )
    for a, c, s in bins:
        say(
            f"| {a}-{c} | {len(s)} | {q(z[0, s])} | {q(z[1, s])} | "
            + " | ".join(f"{np.median(mu[m, s]):.2f} / {np.median(sd[m, s]):.2f}" for m in range(2))
            + " |"
        )
    head(
        "Table 3. Completeness: share of bodies above z",
        ["V", "bodies"] + [f"{k} z>{t}" for k in SETS for t in (5, 4, 3)],
    )
    for a, c, s in bins:
        say(
            f"| {a}-{c} | {len(s)} | "
            + " | ".join(f"{(z[m, s] > t).mean():.3f}" for m in range(2) for t in (5, 4, 3))
            + " |"
        )
    big = [x for x in bins if len(x[2]) >= 20]
    say(
        "\nMagnitude where the share crosses one half (bins of 20 bodies or more, linear between bin centers): "
        + "; ".join(
            f"{SETS[m]} z>{t}: " + crossing([a + 0.25 for a, _, _ in big], [(z[m, s] > t).mean() for _, _, s in big])
            for m in range(2)
            for t in (5, 4, 3)
        )
    )
    head(
        "Table 4. Pull on odd rows, z observed - z predicted",
        ["V", "bodies"]
        + [f"{k} {c}" for k in SETS for c in ("median z predicted", "mean", "sd", "sd after flux scatter")],
    )
    for a, c, s in bins + [("all", "", idx)]:
        s = np.intersect1d(s, odd)
        sets = [s[~capped[m, s]] if posthoc else s for m in range(2)]
        if min(len(x) for x in sets) < 3:
            continue
        cells = []
        for m, s in enumerate(sets):
            r = z[m, s] - zp[m, s]
            cells += [
                f"{np.median(zp[m, s]):.2f}",
                f"{r.mean():.2f}",
                f"{r.std(ddof=1):.2f}",
                f"{(r / np.sqrt(1 + dz[m, s] ** 2)).std(ddof=1):.2f}",
            ]
        say(
            f"| {span(a, c)} | {'/'.join(str(len(x)) for x in sets) if posthoc else len(sets[0])} | "
            + " | ".join(cells)
            + " |"
        )
    head(
        "Table 5. Paired precision, star over raw",
        ["set", "bodies", "left out, z at or under 0", "mean ln ratio", "SE", "sd per body", "ln ratio of sums"]
        + ["jackknife SE"],
    )
    pick = idx[(zp[:, idx] > 5).all(0)]
    unc = ~capped.any(0)
    sel = [
        ("all, z predicted over 5", pick),
        ("V over 20", pick[V[pick] > 20]),
        ("V 20 and under", pick[V[pick] <= 20]),
        ("uncapped", pick[unc[pick]]),
        ("uncapped, V over 20", pick[unc[pick] & (V[pick] > 20)]),
    ]
    for label, s in sel:
        for quantity, val in (("z", z), ("score - null mean", S[:, :, 0] - mu)):
            t = s[(val[:, s] > 0).all(0)]
            if len(t) > 2:
                k, m1, se, spread, ls, jse = paired(val[0, t], val[1, t])
                say(
                    f"| {label}; {quantity} | {k} | {len(s) - len(t)} | {m1:+.4f} | {se:.4f} | {spread:.3f} | "
                    f"{ls:+.4f} | {jse:.4f} |"
                )
    if posthoc:
        say("\nCore jackknife of Table 5 (bodies of one 256-pixel core left out together):\n")
        say("| set | cores | SE of mean ln ratio | SE of ln ratio of sums |\n|---|---|---|---|")
        for lab, s in sel:
            for quantity, val in (("z", z), ("score - null mean", S[:, :, 0] - mu)):
                t = s[(val[:, s] > 0).all(0)]
                if len(t) > 2:
                    g, se1, se2 = core_errors(val[0, t], val[1, t], core[t])
                    say(f"| {lab}; {quantity} | {g} | {se1:.4f} | {se2:.4f} |")
    (args.out / f"result-tables{tag}.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("stage", choices=("extract", "tables"))
    ap.add_argument("--workdir", type=Path, required=True)
    ap.add_argument("--cache", type=Path, required=True)
    ap.add_argument("--extract", type=Path, required=True, help="the .npz that extract writes and tables reads")
    ap.add_argument("--raw", type=Path, help="binned flux cube before star subtraction (extract)")
    ap.add_argument("--out", type=Path, help="directory of the tables (tables)")
    ap.add_argument("--n", type=int, default=4211)
    ap.add_argument("--cores", type=int, default=64)
    ap.add_argument("--posthoc", action="store_true")
    args = ap.parse_args()
    if args.stage == "extract":
        if args.raw is None:
            ap.error("extract needs --raw")
        extract(args)
    else:
        if args.out is None:
            ap.error("tables needs --out")
        args.out.mkdir(parents=True, exist_ok=True)
        tables(args)


if __name__ == "__main__":
    main()
