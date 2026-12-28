"""Factors of the scores of injected bodies, raw and star-subtracted, in sectors 19, 59 and 73.

  score_factors.py s19|strips SCRATCH OUT.tsv CONES [VARIANT,...]
  score_factors.py table OUT.tsv

SCRATCH holds s19-ccd13 (binned, stage2) and s19-wide (strips 59-1-4 and 73-1-3). motions.npz beside this file holds
the pixel motions of six retained test orbits in each strip. s19 takes 6 cores of CCD 3 and injects after the star
model; strips takes 4 tiles of 140 px a strip, injects before it and queries Gaia DR3 for one cone a tile, kept under
CONES. Every body has 0.91 e/s and a Gaussian of 0.8 px. The columns are those of tess.score_budget, rounded to four
decimals; the identity is checked at full precision for every row. increase is the change of the track's own
score, which the response equals when the injection leaves the weights unchanged. The scoring modes need a GPU."""

import json
import sys
import time
import warnings
from pathlib import Path

import numpy as np

warnings.simplefilter("ignore")
sys.dont_write_bytecode = True
EV = Path(__file__).resolve().parents[1]
COL = "field tile body images background score Z0 c v r h s bins_used bins increase".split()


def table(path):
    """Geometric means of the score and its factors by sector, images and background."""
    import csv

    with open(path) as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    groups = {}
    for r in rows:
        groups.setdefault((r["field"][:9], r["images"], r["background"]), []).append([float(r[c]) for c in COL[5:12]])
    print("| Sector | Images | Background | Bodies | Score | Z0 | c | v | r | h | s |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for (field, images, background), x in sorted(groups.items()):
        mean = np.exp(np.log(np.array(x)).mean(0))
        print(f"| {field[7:]} | {images} | {background} | {len(x)} |", " | ".join(f"{m:.2f}" for m in mean), "|")
    print()
    print("| Sector | Background | Star model over raw, summed score | Smallest and largest tile or core |")
    print("|---|---|---|---|")
    sums = {}
    for r in rows:
        key = (r["field"][7:9], r["background"], r["field"] + "/" + r["tile"])
        sums.setdefault(key, {"raw": 0.0, "star model": 0.0})[r["images"]] += float(r["score"])
    for sector, background in sorted({k[:2] for k in sums}):
        every = [v for k, v in sums.items() if k[:2] == (sector, background)]
        parts = [v for v in every if v["raw"] > 0]
        if len(parts) < len(every):
            print(f"| {sector} | {background} | left out, no positive raw score: {len(every) - len(parts)} tiles | |")
        if not parts:
            continue
        whole = sum(v["star model"] for v in parts) / sum(v["raw"] for v in parts)
        each = [v["star model"] / v["raw"] for v in parts]
        print(f"| {sector} | {background} | {whole:.2f} | {min(each):.2f} to {max(each):.2f} |")
    if rows and "increase" in rows[0]:
        ratio = np.array([float(r["increase"]) / float(r["score"]) for r in rows if float(r["score"]) > 0])
        low, mid, high = np.quantile(ratio, [0.05, 0.5, 0.95])
        print()
        print(f"Increase of the own score over the response: median {mid:.3f}, 5 to 95 percent {low:.3f} to {high:.3f}")


if len(sys.argv) == 3 and sys.argv[1] == "table":
    table(sys.argv[2])
    raise SystemExit(0)
if len(sys.argv) < 5:
    raise SystemExit(__doc__)
SC = Path(sys.argv[2])
H = SC
WK = SC / "s19-ccd13"
sys.path[:0] = [str(EV), str(EV / "search-limits"), str(EV.parents[2] / "gororoba_quantum")]
import blind_s19_cross_search as xs  # noqa: E402
import blind_search_ccd as ccd  # noqa: E402

from tess.blind_search import huber_kappa, matched_filter, score_images  # noqa: E402

A, KER, kap, TILE = 0.91, xs.gaussian_kernel(0.8), huber_kappa(), ccd.TILE
GOLDEN = (0.7548776662466927, 0.5698402909980532)
out = Path(sys.argv[3])
CONES = Path(sys.argv[4])
VAR = tuple(sys.argv[5].split(",")) if len(sys.argv) > 5 else ("V2k30", "V4")
new = not out.exists()
fh = open(out, "a")
if new:
    print(*COL, sep="\t", file=fh, flush=True)


def noise(c):
    ok = np.isfinite(c).any((1, 2))
    return 1.4826 * np.nanmedian(np.abs(np.diff(c[ok], axis=0)), 0) / 2**0.5


def measure(field, tile, name, plain, inj, times, pos, tr, places):
    from scipy.ndimage import correlate

    d = noise(plain)
    w0 = correlate(np.nan_to_num(1 / d**2, nan=0, posinf=0), KER**2, mode="constant")
    nb = len(times)
    b = np.arange(nb)
    rows = []
    for v in VAR:
        P = []
        for data in (plain, inj):
            a, q = ccd.stage3_background(data, times, v)
            f, w = matched_filter(a, q, KER)
            P.append((f, w, score_images(f, w)))
        (f0, w1, u0), (f1, w2, u1) = P
        cu = np.concatenate([np.stack([u0, w1], -1).reshape(-1, 2), np.zeros((1, 2))])
        ny, nx = d.shape
        for q, (p, t) in enumerate(zip(pos, tr, strict=True)):
            x, y = np.rint(t[:, 0]).astype(int), np.rint(t[:, 1]).astype(int)
            use = (w2[b, y, x] > 0) & (w1[b, y, x] > 0)
            if use.sum() < 0.3 * nb:
                continue
            W, W0u = w2[b, y, x][use].sum(), w0[y, x][use].sum()
            W0a = w0[y, x].sum()
            dF = (f1 - f0)[b, y, x][use].sum()
            dU = (u1 - u0)[b, y, x][use].sum()
            off = places - np.rint(p).astype(int)
            X, Y = x[None] + off[:, :1], y[None] + off[:, 1:]
            g = cu[(b[None] * ny + Y) * nx + X]
            n = g[..., 0].sum(1) / np.sqrt(kap * g[..., 1].sum(1))
            n = n[np.isfinite(n)]
            s = n.std(ddof=1)
            Z0 = A * W0a**0.5
            c = (W0u / W0a) ** 0.5
            vv = (W / W0u) ** 0.5
            r = dF / (A * W)
            h = dU / dF
            z = dU / (kap * W) ** 0.5 / s
            own = (
                u1[b, y, x][use].sum() / (kap * W) ** 0.5
                - u0[b, y, x][use].sum() / (kap * w1[b, y, x][use].sum()) ** 0.5
            )
            if abs(z - Z0 * c * vv * r * h / (s * kap**0.5)) > 1e-6 * abs(z) + 1e-9:
                raise ValueError("the factors do not multiply to the score")
            print(
                field,
                tile,
                q,
                name,
                v,
                *(f"{k:.4f}" for k in (z, Z0, c, vv, r, h, s)),
                int(use.sum()),
                nb,
                f"{own / s:.4f}",
                sep="\t",
                file=fh,
                flush=True,
            )
            rows.append((v, z, Z0, c, vv, r, h, s))
    for v in VAR:
        R = np.array([k[1:] for k in rows if k[0] == v])
        len(R) and print(field, tile, name, v, "score Z0 c v r h s", R.mean(0).round(2).tolist(), flush=True)


def spread(count, first=1):
    """Points of the unit square from the additive recurrence of the plastic number: an even, fixed cover."""
    k = np.arange(first, first + count)[:, None]
    return (0.5 + k * np.array(GOLDEN)[None, :]) % 1.0


def setup(nx, ny, motions):
    """Six body positions on a 3 by 2 grid with fixed subpixel phases, their tracks, and 1,000 places without a body."""
    lo, hi = np.array([m.min(0) for m in motions]), np.array([m.max(0) for m in motions])
    a, b = 6 - lo.min(0), np.array([nx, ny]) - 7 - hi.max(0)
    if not (b - a > 20).all():
        raise ValueError(f"the motions leave no room in the window: {a} to {b}")
    grid = np.array([a + (b - a) * [(i + 0.5) / 3, (j + 0.5) / 2] for j in range(2) for i in range(3)])
    pos = grid + 6.0 * (spread(6) - 0.5)
    places = np.floor(a + (b - a) * spread(6000, first=7)).astype(np.int64)
    far = (np.hypot(*(places[:, None] - pos[None]).transpose(2, 0, 1)) > 8).all(1)
    return pos, np.stack([p + m for p, m in zip(pos, motions, strict=True)]), places[far][:1000]


if sys.argv[1] == "s19":
    import in_grid_forced_scores as g

    ccd.set_ccd(3)
    info = g.field(WK)
    times = info["times"]
    src = {
        "raw": np.load(SC / "s19-ccd13/binned/flux.npy", mmap_mode="r"),
        "star model": np.load(WK / "stage2/mosaic.npy", mmap_mode="r"),
    }
    for i, j in ((0, 1), (1, 4), (2, 6), (4, 3), (5, 1), (7, 5)):
        cx0, cy0, sx0, sx1, sy0, sy1 = ccd.core_geometry(i, j, info["nx"], info["ny"])
        built = g.core_job((WK, i, j, [], []))
        ok = np.flatnonzero((built["deltas"] > 36) & (built["deltas"] < 49))
        mo = [np.asarray(built["shifts"][q], float) for q in ok[np.linspace(0, len(ok) - 1, 6).astype(int)]]
        pos, tr, pl = setup(sx1 - sx0, sy1 - sy0, mo)
        for n, c in src.items():
            c = np.array(c[:, sy0:sy1, sx0:sx1], np.float64)
            measure("sector 19", f"{i},{j}", n, c, xs.gaussian_inject(c, tr, A, 0.8), times, pos, tr, pl)
            ccd.release_gpu()
else:
    import remote_field_photometry as rfp
    from astropy.io import fits

    from tess.ffi_field import frame_wcs

    MO = np.load(Path(__file__).with_name("motions.npz"))
    cones = CONES
    (cones / "queries").mkdir(parents=True, exist_ok=True)
    for k in ("59-1-4", "73-1-3"):
        D = SC / "s19-wide" / k
        cube = np.load(D / "cube.npy", mmap_mode="r")
        o = json.loads((D / "origin.json").read_text())
        times = np.load(D / "time.npy")
        ny, nx = cube.shape[1:]
        wcs = frame_wcs(fits.Header.fromstring((D / "wcs.txt").read_text()))
        live = np.isfinite(cube[:, ::7, ::7]).any((1, 2))
        times = times[live]
        if len(times) != MO[k].shape[1]:
            raise ValueError(f"{k}: the motions hold other bins than the cube")
        mo = list(MO[k])
        for u, (fx, fy) in enumerate(((0.15, 0.3), (0.4, 0.7), (0.6, 0.3), (0.85, 0.7))):
            x0, y0 = int(fx * (nx - TILE)), int(fy * (ny - TILE))
            raw = np.array(cube[:, y0 : y0 + TILE, x0 : x0 + TILE], np.float64)[live]
            pos, tr, pl = setup(TILE, TILE, mo)
            inj = xs.gaussian_inject(raw, tr, A, 0.8)
            measure(f"sector {k}", u, "raw", raw, inj, times, pos, tr, pl)
            ccd.release_gpu()
            L, B = o["column0"] + x0, o["row0"] + y0
            ra, dec = wcs.all_pix2world([[L - 1 + (TILE - 1) / 2, B - 1 + (TILE - 1) / 2]], 0)[0]
            from_ = f"{k}-{u}"
            if not (cones / f"{from_}-full.csv").exists():
                print(from_, "cone", rfp.assemble_cone(cones, from_, float(ra), float(dec))[0], "stars", flush=True)
            from astropy.table import Table

            cat = Table.read(cones / f"{from_}-full.csv", format="ascii.csv")
            cat.rename_column("designation", "DESIGNATION")
            crop = wcs.slice((slice(B - 1, B - 1 + TILE), slice(L - 1, L - 1 + TILE)))
            res = []
            for data in (raw, inj):
                fl = data.astype(np.float32)
                m = np.zeros(fl.shape, bool)
                hot = fl >= 6e4
                if hot.any():
                    from scipy.ndimage import binary_dilation

                    m = binary_dilation(hot, structure=np.ones((1, 15, 1)))
                s0 = time.time()
                a, _ = ccd.gpu_residual(
                    rfp.built_source(cat.copy(), {"time": times, "flux": fl, "mask": m}, crop, int(k[:2]))
                )
                res.append(a)
                print(
                    from_, "star model", round(time.time() - s0), "s", "masked", round(float(m.mean()), 4), flush=True
                )
                ccd.release_gpu()
            measure(f"sector {k}", u, "star model", res[0], res[1], times, pos, tr, pl)
            ccd.release_gpu()
