"""Measure the gelsy rank estimate of the vendored tglc fit against the rank cutoff, one JSON line per row.

m1: the weighted design matrix of frame 0 of synthetic cutouts of side 40 and 150 over sky backgrounds and weight
powers. m2gen PATH and m2 KERNEL PATH: matrices of known rank (rank-deficient up to the roundoff of their products),
built once without a forced kernel, then the bracket of the largest cond at which gelsy still returns a rank above
the known rank, under the kernel OPENBLAS_CORETYPE names. Run with OMP_NUM_THREADS=1, OPENBLAS_NUM_THREADS=1 and
GOROROBA_WORKERS=1; README.md, section "Rank cutoff of the linear fit", holds the result.
"""

import json
import sys
from pathlib import Path

import numpy as np
from scipy.linalg import lstsq

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "gororoba_quantum"))
sys.path.insert(0, str(REPO / "scripts"))
EPS = np.finfo(np.float64).eps
# Indices 2 and 3 of docs/evidence/anu_qrng/draw-2026-12-10T023335Z.json; the allocation rows of
# docs/evidence/qrng_seeds/allocations.json bind the values.
DEPENDENT_MATRIX_SEED = 4151
CUTOUT_SEED = 15759


def gelsy_rank(a, cond):
    b = np.zeros(a.shape[0])
    return lstsq(a, b, cond=cond, lapack_driver="gelsy", check_finite=False)[2]


def cond_bracket(a, r):
    """Bracket (low, high) of the largest cond in [1e-20, 1] at which gelsy returns rank > r.

    gelsy returns rank > r at low and rank <= r at high; bisection on log10(cond) to 0.002 decades.
    """
    lo, hi = -20.0, 0.0
    if gelsy_rank(a, 10**lo) <= r:
        return 0.0, 10**lo
    if gelsy_rank(a, 10**hi) > r:
        return 1.0, 1.0
    while hi - lo > 0.002:
        mid = 0.5 * (lo + hi)
        if gelsy_rank(a, 10**mid) > r:
            lo = mid
        else:
            hi = mid
    return 10**lo, 10**hi


def cutout(size, bg, seed):
    import tess_tglc_equivalence as h
    from astropy.table import Table
    from astropy.wcs import WCS, Sip

    rng = np.random.default_rng(seed)
    scale, angle = 21.0 / 3600.0, 0.31
    wcs = WCS(naxis=2)
    wcs.wcs.ctype = ["RA---TAN-SIP", "DEC--TAN-SIP"]
    wcs.wcs.crval = [h.RA0, h.DEC0]
    c = size / 2 + 0.5
    wcs.wcs.crpix = [c, c]
    wcs.wcs.cd = scale * np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])
    shrink = (40 / size) ** 2
    a = np.zeros((3, 3))
    b = np.zeros((3, 3))
    a[2, 0], a[1, 1], a[0, 2] = 2.0e-5 * shrink, -1.5e-5 * shrink, 1.0e-5 * shrink
    b[2, 0], b[1, 1], b[0, 2] = -1.0e-5 * shrink, 2.5e-5 * shrink, 0.5e-5 * shrink
    wcs.sip = Sip(a, b, None, None, wcs.wcs.crpix)
    wcs = WCS(wcs.to_header(relax=True))
    nstar = int(round(150 * (size / 40) ** 2))
    x = rng.uniform(-7.0, size + 6.0, nstar)
    y = rng.uniform(-7.0, size + 6.0, nstar)
    ra, dec = wcs.all_pix2world(x, y, 0)
    g = rng.uniform(9.0, 19.0, nstar)
    bp_rp = rng.normal(1.0, 0.4, nstar)
    cat = Table(
        {
            "DESIGNATION": [f"Gaia DR3 {1000 + i}" for i in range(nstar)],
            "phot_g_mean_mag": g,
            "phot_bp_mean_mag": g + 0.5 * bp_rp,
            "phot_rp_mean_mag": g - 0.5 * bp_rp,
            "ra": ra,
            "dec": dec,
            "pmra": np.zeros(nstar),
            "pmdec": np.zeros(nstar),
            "ref_epoch": np.full(nstar, 2016.0),
        }
    )
    nt = 2
    t = 1990.0 + np.arange(nt) * (200.0 / 86400.0)
    yy, xx = np.mgrid[0:size, 0:size].astype(float)
    scene = np.zeros((size, size))
    sigma = 1.1
    for i in range(nstar):
        amp = 2.0e5 * 10 ** (-0.4 * (g[i] - 9.0)) / (2 * np.pi * sigma**2)
        lo_x, hi_x = int(max(0, x[i] - 8)), int(min(size, x[i] + 9))
        lo_y, hi_y = int(max(0, y[i] - 8)), int(min(size, y[i] + 9))
        if lo_x >= hi_x or lo_y >= hi_y:
            continue
        sx, sy = xx[lo_y:hi_y, lo_x:hi_x], yy[lo_y:hi_y, lo_x:hi_x]
        scene[lo_y:hi_y, lo_x:hi_x] += amp * np.exp(-((sx - x[i]) ** 2 + (sy - y[i]) ** 2) / (2 * sigma**2))
    background = bg * (1.0 + 0.006 * (xx - c) - 0.005 * (yy - c))
    cube = np.empty((nt, size, size))
    for k in range(nt):
        mean = scene + background
        cube[k] = mean + rng.normal(0.0, 1.0, (size, size)) * np.sqrt(np.maximum(mean, 1.0))
    return cat, cube.astype(np.float32), t, np.zeros(nt, dtype=np.int32), wcs


def m1_item(item):
    """One regime (side, background, power): the gelsy estimate of the weighted design matrix of frame 0."""
    import tess_tglc_equivalence as h

    import tess.effective_psf as ep
    from tess.star_source import source_from_arrays

    size, bg, power = item
    captured = {}
    real = ep._fit_linear_model

    def capture(matrix, values):
        captured["a"] = np.array(matrix, dtype=np.float64)
        return real(matrix, values)

    cat, cube, t, q, wcs = cutout(size, bg, CUTOUT_SEED)
    src = source_from_arrays(cat, cube, t, q, wcs, h.SECTOR, size=size)
    A, _, over, _, _ = ep.get_psf(src, factor=2, psf_size=11, edge_compression=1e-4)
    ep._fit_linear_model = capture
    try:
        ep.fit_psf(A, src, over, power=power, time=0, saturation_limit=80000.0, saturation_dilation=1)
    finally:
        ep._fit_linear_model = real
    a = captured["a"]
    a = a[np.isfinite(a).all(axis=1)]
    m, n = a.shape
    s = np.linalg.svd(a, compute_uv=False)
    est_low, est_high = cond_bracket(a, n - 1)
    row = {
        "m1": 1,
        "size": size,
        "bg": bg,
        "power": power,
        "m": m,
        "n": n,
        "gelsy_est_low": est_low,
        "gelsy_est_high": est_high,
        "svd_ratio": float(s[-1] / s[0]),
        "mn_eps": max(m, n) * EPS,
        "full_at_eps": bool(gelsy_rank(a, EPS) == n),
        "full_at_mn_eps": bool(gelsy_rank(a, max(m, n) * EPS) == n),
        "full_at_sqrt_eps": bool(gelsy_rank(a, np.sqrt(EPS)) == n),
    }
    if size == 40 and bg == 60.0:
        z = a.copy()
        z[:, 264] = 0.0
        row["center_zero_rank_at_eps"] = int(gelsy_rank(z, EPS))
        row["center_reg_entry"] = float(A[A.shape[0] - 529 + 264, 264])
    return row


def m1():
    from gororoba_quantum import parallel

    items = [(40, 60.0, 1.4)]
    items += [(size, bg, power) for size in (40, 150) for bg in (5.0, 100.0, 1000.0, 5000.0) for power in (0.8, 1.4)]
    for row in parallel.ordered_map(m1_item, items, min_items=1):
        print(json.dumps(row), flush=True)


def m2gen(path):
    rng = np.random.default_rng(DEPENDENT_MATRIX_SEED)
    cases = [
        ("prop3x2", np.array([[1.0, 2.0], [2.0, 4.0], [3.0, 6.0]]), 1),
        ("ident3x2", np.array([[1.0, 1.0], [2.0, 2.0], [3.0, 3.0]]), 1),
    ]
    for i in range(150):
        m = int(round(np.exp(rng.uniform(np.log(3), np.log(2500)))))
        n = int(rng.integers(2, min(m, 532) + 1))
        r = int(rng.integers(1, n))
        kind = i % 3
        if kind == 0:
            mat = rng.normal(size=(m, r)) @ rng.normal(size=(r, n))
        elif kind == 1:
            v = np.concatenate([np.eye(r), rng.integers(-3, 4, size=(r, n - r)).astype(float)], axis=1)
            mat = (rng.normal(size=(m, r)) @ v)[:, rng.permutation(n)]
        else:
            base = rng.normal(size=(m, r))
            cols = rng.integers(0, r, size=n - r)
            mat = np.concatenate([base, base[:, cols] * rng.choice([1.0, -2.0, 3.0, 0.5], size=n - r)], axis=1)
            mat = mat[:, rng.permutation(n)]
        cases.append((f"k{kind}", mat, r))
    np.savez(path, **{f"{i}_{name}_{r}": mat for i, (name, mat, r) in enumerate(cases)})


def m2_item(case):
    """One rank-deficient matrix: the largest cond at which gelsy returns a rank above its true rank."""
    name, mat, r = case
    m, n = mat.shape
    t_low, t_high = cond_bracket(mat, r)
    scale = max(m, n) * EPS
    return {"case": name, "m": m, "n": n, "r": r, "t_low": t_low, "t_high": t_high, "ratio_high": t_high / scale}


def m2(kernel, path):
    from gororoba_quantum import parallel

    with np.load(path) as z:
        keys = sorted(z.files, key=lambda s: int(s.split("_")[0]))
        cases = [(k.split("_")[1], z[k], int(k.split("_")[2])) for k in keys]
    rows = parallel.ordered_map(m2_item, cases, min_items=1)
    for row in rows:
        if row["case"].startswith(("prop", "ident")) or row["ratio_high"] > 0.2:
            print(json.dumps({"m2": 1, "kernel": kernel, **row}), flush=True)
    worst = max(row["ratio_high"] for row in rows)
    print(json.dumps({"m2": 1, "kernel": kernel, "cases": len(cases), "worst_ratio_high": worst}), flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "m1":
        m1()
    elif sys.argv[1] == "m2gen":
        m2gen(sys.argv[2])
    else:
        m2(sys.argv[2], sys.argv[3])
