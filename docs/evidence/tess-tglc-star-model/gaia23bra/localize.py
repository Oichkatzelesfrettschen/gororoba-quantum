"""Conditional pixel likelihood for the pinned Sector 64 stamp. No timing search."""

import csv
import io
import sys
import zipfile
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from crossing import CORE, EXIT, X, Y, basis, controls, inputs, pinned, require
from scipy.ndimage import map_coordinates


def catalog(root: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    rows = list(
        csv.DictReader(
            pinned(
                (root / "motion.csv").read_bytes(), "497630b46f76e05bf1d9556078c86f19933797442232ac3423f731cbffef01a7"
            )
            .decode()
            .splitlines()
        )
    )
    rows.sort(key=lambda r: r["source_id"] != "5252141822116891648")
    require(len(rows) == 21 and rows[1]["source_id"] == "5252141822134176896", "cone order")
    with zipfile.ZipFile(root / "s64.zip") as z, fits.open(io.BytesIO(z.read(z.namelist()[0]))) as h:
        w = WCS(h[2].header)
    ra, dec, pmra, pmdec, ea, ed, era, edec = np.array(
        [
            [
                float(row[k] or "nan")
                for k in ("ra", "dec", "pmra", "pmdec", "pmra_error", "pmdec_error", "ra_error", "dec_error")
            ]
            for row in rows
        ]
    ).T
    dt = 7.31
    base = np.array(w.all_world2pix(ra, dec, 0)).T
    moved = np.array(
        w.all_world2pix(
            ra + dt * np.nan_to_num(pmra) / 3.6e6 / np.cos(np.radians(dec)), dec + dt * np.nan_to_num(pmdec) / 3.6e6, 0
        )
    ).T
    print("missing motions", np.isnan(pmra).sum(), "xy", moved[:2], "displacement", moved[:2] - base[:2])
    require(np.isfinite([pmra[:2], pmdec[:2], ea[:2], ed[:2]]).all(), "motions")
    print("rough radial catalog errors pix", (np.sqrt(era**2 + edec**2 + dt**2 * (ea**2 + ed**2)) / 21000)[:2])

    def read(name: str, digest: str) -> np.ndarray:
        return fits.getdata(io.BytesIO(pinned((root / name).read_bytes(), digest)))

    p00 = read("1025-col0557.fits", "7b2c8d3c74260054016920e44fe09ebff3e7c682723de102d8dba2afeb6d2b4e")
    p01 = read("1025-col1069.fits", "a4a924076876a86b27be5932cb8fa4c1baf5839a1f7413ee642b2f9ca849bac1")
    p10 = read("prf.fits", "c3bccc818b85581d0cf4698b49d5cc1a2492a80ba53f60f5ed2b55b33b089123")
    p11 = read("1536-col1069.fits", "bb22da3b17afe24776ab961b62c766b5f2ddc5211e0ec3c33068c1eace4ac7b4")
    x, y = (562 + moved[0, 0] - 557) / 512, (1382 + moved[0, 1] - 1025) / 511
    return base, moved, (1 - y) * ((1 - x) * p00 + x * p01) + y * ((1 - x) * p10 + x * p11), p10


def templates(psf: np.ndarray, xy: np.ndarray) -> np.ndarray:
    img = map_coordinates(psf, [58 + 9 * (Y - xy[:, 1, None, None]), 58 + 9 * (X - xy[:, 0, None, None])], order=1)
    return basis(img)


def kernel(
    images: np.ndarray, train: np.ndarray, xy: np.ndarray, n: int, k: int
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    low = images[train]
    ref = np.median(low[np.argsort(np.median(low, axis=(1, 2)))[:n]], axis=0)
    x, y = X[CORE].ravel(), Y[CORE].ravel()
    mask = np.hypot(x - xy[0], y - xy[1]) > 3
    design = np.vstack((basis(ref)[0, :k], np.ones_like(x), x - 6, y - 6))
    regression = np.zeros((121, k + 3))
    regression[mask] = np.linalg.pinv(design[:, mask])
    remove = np.eye(121) - regression @ design
    frames = images[:, 1:-1, 1:-1].reshape(-1, 121)
    return frames @ remove, frames @ regression[:, :k], remove


def covariance(t: np.ndarray, d: np.ndarray) -> tuple[float, np.ndarray]:
    ok = controls(t)
    adj = ok[:-1] & ok[1:] & (np.diff(t) < 0.003)
    a, b = d[:-1][adj], d[1:][adj]
    a = a - a.mean(axis=0)
    b = b - b.mean(axis=0)
    rho = float(np.clip((a * b).sum() / (a * a).sum(), -0.95, 0.95))
    cov = np.cov((b - rho * a).T)
    cov = 0.8 * cov + 0.2 * np.diag(cov.diagonal())
    whitener = np.linalg.inv(np.linalg.cholesky(cov)).T
    print("rho, covariance condition", rho, np.linalg.cond(cov))
    return rho, whitener


def window(
    t: np.ndarray, d: np.ndarray, coef: np.ndarray, rho: float, W: np.ndarray, center: float, direction: int = -1
) -> tuple[np.ndarray, np.ndarray]:
    use = abs(t - center) < 0.6
    dt = t[use] - center
    require(len(dt) >= 300, "support")

    def white(v: np.ndarray) -> np.ndarray:
        w = v * np.sqrt(1 - rho**2)
        adjacent = np.diff(dt) < 0.003
        w[1:][adjacent] = (v[1:] - rho * v[:-1])[adjacent]
        return w

    q, _ = np.linalg.qr(white(np.column_stack([np.ones_like(dt), dt])))

    def project(v: np.ndarray) -> np.ndarray:
        z = white(v)
        return z - q @ (q.T @ z)

    tail = np.where(direction * dt >= 0, np.exp(-abs(dt) / 0.20), 0.0)
    return project(d[use]) @ W, project(tail[:, None] * coef[use])


def design_rows(time: np.ndarray, prfs: np.ndarray, remove: np.ndarray, W: np.ndarray) -> np.ndarray:
    # Account for signal lost to the exterior kernel fit, including off-axis injections.
    matched = prfs[:, : time.shape[1]] @ (remove @ W)
    return np.einsum("nk,skp->snp", time, matched).reshape(len(prfs), -1)


def fit(name: str, rows: np.ndarray, y: np.ndarray, extra: int = 0, details: bool = False) -> None:
    h = rows[:6].copy()
    if extra:
        nuisance = rows[6 : 6 + extra]
        q, s, _ = np.linalg.svd(nuisance.T, full_matrices=False)
        print("nuisance condition", s[0] / s[-1])
        require(s[-1] > 1e-10 * s[0], "rank loss")
        h -= (h @ q) @ q.T
        y = y - (y @ q) @ q.T
    a = h[:2]
    gram = a @ a.T
    cov = np.linalg.inv(gram)
    beta = cov @ (a @ y)
    u = h / np.linalg.norm(h, axis=1)[:, None]
    z = u @ y
    err = np.sqrt(cov.diagonal())
    gap = (beta[0] - beta[1]) / np.sqrt(cov[0, 0] + cov[1, 1] - 2 * cov[0, 1])
    partial = beta / err
    passed = gap > 3 and partial[0] > 3 and abs(partial[1]) < 3 and z[0] > max(0.0, *z[1:])
    print(
        name,
        "beta",
        beta,
        "SE",
        err,
        "z",
        partial,
        "delta",
        round(gap, 3),
        "single",
        z[:2],
        "max off",
        round(max(z[2:]), 3),
        "pass",
        bool(passed),
    )
    if details:
        corr = u[0] @ u[1]
        print("Gram", gram, "det", np.linalg.det(gram), "corr", corr, "unit det", 1 - corr**2, "VIF", 1 / (1 - corr**2))
        print(
            "raw and unit singular values", np.linalg.svd(a, compute_uv=False), np.linalg.svd(u[:2], compute_uv=False)
        )
        print("formal amplitude covariance", cov, "single log gains", 0.5 * np.maximum(z, 0) ** 2)
        compress(a, y, beta)
        inject(a, h[2], cov)


def compress(a: np.ndarray, y: np.ndarray, beta: np.ndarray) -> None:
    q, r = np.linalg.qr(a.T)
    z = q.T @ y
    trial = np.vstack((beta, np.eye(2), [1, 1], [-1, 0]))
    direct = trial @ a
    reduced = trial @ r.T
    ll = direct @ y - 0.5 * np.sum(direct**2, axis=1)
    ll2 = reduced @ z - 0.5 * np.sum(reduced**2, axis=1)
    require(np.max(abs(ll - ll2)) < 1e-7, "likelihood")
    print(
        "QR coordinates",
        z,
        "log gain",
        ll[0],
        "max error",
        np.max(abs(ll - ll2)),
        "orthogonal data norm",
        np.linalg.norm(y - q @ z),
    )
    h = a[0] - a[1] * (a[1] @ a[0]) / (a[1] @ a[1])
    h /= np.linalg.norm(h)

    def pair(x: np.ndarray) -> np.ndarray:
        pixels = x.reshape(-1, 121)
        p = pixels.copy()
        m = len(p) // 2 * 2
        p[:m:2] = p[1:m:2] = (pixels[:m:2] + pixels[1:m:2]) / 2
        return p.ravel()

    ph, py = pair(h), pair(y)
    full = h @ y
    approx = ph @ py
    bound = np.linalg.norm(h - ph) * np.linalg.norm(y - py)
    require(abs(full - approx) <= bound + 1e-8, "bound")
    print(
        "conditional full, pair, omitted, bound, flip",
        full,
        approx,
        full - approx,
        bound,
        bool((full > 3) != (approx > 3)),
    )
    # Deterministic counterexample using a scaled template at the same cadence.
    keep = ph @ ph
    require(0 < keep < 1, "loss")
    scale = 6 / (1 + keep)
    require(scale > 3 > scale * keep, "counterexample")
    print("synthetic threshold flip", scale, scale * keep)


def inject(a: np.ndarray, off: np.ndarray, cov: np.ndarray) -> None:
    # Differences between injected and original windows under the frozen linear response.
    truth = np.array([[12.0, 0.0], [0.0, 12.0], [6.0, 6.0]])
    x = np.vstack((truth @ a, 12 * off))
    got = (x @ a.T) @ cov
    require(np.allclose(got[:3], truth, atol=1.2), "injection")
    bank = np.vstack((a, off))
    matched = x @ (bank / np.linalg.norm(bank, axis=1)[:, None]).T
    require(np.array_equal(matched.argmax(axis=1)[[0, 1, 3]], [0, 1, 2]), "swapped")
    require(abs(got[2, 0] - got[2, 1]) < 1e-7, "mixture")
    print("pure, mixed, offset increments", got)


def replay_pixels(
    t: np.ndarray,
    images: np.ndarray,
    prfs: np.ndarray,
    remove: np.ndarray,
    W: np.ndarray,
    rho: float,
    rows: np.ndarray,
    original: np.ndarray,
) -> None:
    # Add fixed optical profiles to the raw exposure, before subtraction.
    # Unlike the algebra check, these do not follow the fitted jitter kernel.
    use = abs(t - EXIT) < 0.6
    dt = t[use] - EXIT
    frames = images[use, 1:-1, 1:-1].reshape(-1, 121)
    bank = prfs[:3, 0]
    add = np.array([[12.0, 0, 0], [0, 12.0, 0], [6.0, 6.0, 0], [0, 0, 12.0]]) @ bank
    tail = np.where(dt <= 0, np.exp(-abs(dt) / 0.20), 0.0)
    injected = frames[:, None, :] + tail[:, None, None] * add
    residual = injected @ remove
    # Process each injection as another block of columns in the same window.
    coef = np.zeros((len(dt), 1))
    out, _ = window(t[use], residual.reshape(len(dt), -1), coef, rho, np.kron(np.eye(4), W), EXIT)
    delta = (out.reshape(len(dt), 4, 121) - original[:, None, :]).transpose(1, 0, 2).reshape(4, -1)
    a = rows[:2]
    beta = (delta @ a.T) @ np.linalg.inv(a @ a.T)
    winners = (delta @ (rows[:6] / np.linalg.norm(rows[:6], axis=1)[:, None]).T).argmax(axis=1)
    good = np.allclose(beta[:3], [[12, 0], [0, 12], [6, 6]], atol=1.2, rtol=0)
    print("fixed PRF increments", beta, "winners", winners)
    print(
        "recovery",
        good,
        "position",
        np.array_equal(winners[[0, 1, 3]], [0, 1, 2]),
        "mixed",
        abs(beta[2, 0] - beta[2, 1]) <= 1.2,
    )


def main(root: Path) -> None:
    t, images, _, target = inputs(root)
    base, xy, grid, node = catalog(root)
    offsets = xy[0] + np.array([[3, 0], [-3, 0], [0, 3], [0, -3]])
    positions = np.vstack((xy[:2], offsets, xy[2:]))
    psf = templates(grid, positions)
    d, c, m = kernel(images, controls(t), target, 20, 4)
    rho, W = covariance(t, d)
    data, time = window(t, d, c, rho, W, EXIT)
    y = data.ravel()
    rows = design_rows(time, psf, m, W)
    fit("nominal", rows, y, details=True)
    replay_pixels(t, images, psf, m, W, rho, rows, data)
    print("full field condition", np.linalg.cond(np.vstack((rows[:2], rows[6:]))))
    fit("bright-four", rows, y, 2)
    fit("all-21", rows, y, 19)
    fit("node", design_rows(time, templates(node, positions[:6]), m, W), y)
    fit("no-motion", design_rows(time, templates(grid, np.vstack((base[:2], offsets))), m, W), y)
    for shift in (-0.005, 0.005):
        image, weights = window(t, d, c, rho, W, EXIT + shift)
        fit(f"time{shift}", design_rows(weights, psf[:6], m, W), image.ravel())

    def variant(n: int, k: int) -> None:
        diff, coef, remove = kernel(images, controls(t), target, n, k)
        image, weights = window(t, diff, coef, rho, W, EXIT)
        fit(f"ref{n}k{k}", design_rows(weights, psf[:6], remove, W), image.ravel())

    variant(80, 4)
    variant(20, 3)
    for label, which in (("target", slice(0, 1)), ("neighbor", slice(1, 2)), ("both", slice(0, 2))):
        for dx, dy in ((0.05, 0.0), (-0.05, 0.0), (0.0, 0.05), (0.0, -0.05)):
            pos = positions[:6].copy()
            pos[which] += [dx, dy]
            fit(f"{label}:{dx},{dy}", design_rows(time, templates(grid, pos), m, W), y)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
