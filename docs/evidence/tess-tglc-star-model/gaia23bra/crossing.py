"""Single-stamp, retrospective Gaia23bra contrast. Run with the four pinned files."""

import csv
import hashlib
import io
import sys
import zipfile
from pathlib import Path

import numpy as np
from astropy.coordinates import get_body_barycentric
from astropy.io import fits
from astropy.time import Time
from astropy.wcs import WCS
from scipy.ndimage import map_coordinates

ENTRY, EXIT = 3050.88, 3059.22
RA, DEC = 155.62945, -63.26392
X, Y = np.meshgrid(np.arange(13), np.arange(13))
CORE = np.s_[1:-1, 1:-1]


def require(ok: bool | np.bool_, reason: str) -> None:
    if not ok:
        raise ValueError(reason)


def pinned(raw: bytes, digest: str) -> bytes:
    require(hashlib.sha256(raw).hexdigest() == digest, "input digest")
    return raw


def times(t: np.ndarray, corr: np.ndarray) -> np.ndarray:
    # Approximate the spacecraft with Earth's barycentric position after undoing TIMECORR.
    ra, dec = np.radians([RA, DEC])
    ray = np.array([np.cos(ra) * np.cos(dec), np.sin(ra) * np.cos(dec), np.sin(dec)])
    grid = np.linspace(t.min() - 1, t.max() + 1, 121)
    position = get_body_barycentric("earth", Time(grid + 2457000, format="jd", scale="tdb"))
    return t - corr + np.interp(t - corr, grid, ray @ position.xyz.to_value("au")) * 499.004784 / 86400


def alerts(root: Path) -> tuple[np.ndarray, np.ndarray]:
    raw = pinned((root / "alert.csv").read_bytes(), "40331f4aa5f40de92b94dcd65f9d089c6854596a2fc1448a74a881d8ecb72a97")
    rows = list(csv.reader(raw.decode().splitlines()))
    require(rows[0] == ["Gaia23bra"] and rows[1][1] == "JD(TCB)", "alert identity")
    numbers = np.array(
        [(float(row[1]), float(row[2])) for row in rows[2:] if row and row[2] not in {"null", "untrusted"}]
    )
    gt = Time(numbers[:, 0], format="jd", scale="tcb").tdb.jd - 2457000
    print("Gaia finite, near exit", len(gt), sum(abs(gt - EXIT) <= 1.5))
    return gt, 10 ** (-0.4 * (numbers[:, 1] - 19))


def inputs(root: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    with zipfile.ZipFile(root / "s64.zip") as z:
        (info,) = z.infolist()
        require(info.file_size == 39173760, "unexpected cutout size")
        raw = pinned(z.read(info), "328b023401e499c84e91f6137b0611e80632e0c88620336ffdd06cadc290d457")
    with fits.open(io.BytesIO(raw)) as h:
        a = h[1].data
        w = WCS(h[2].header)
        t = times(a["TIME"], a["TIMECORR"])
        gaps = np.where(np.diff(t) > 0.003)[0]
        require(len(gaps) == 4 and np.all(np.diff(t) > 0), "cadence breaks")
        good = (a["QUALITY"] == 0) & np.isfinite(a["FLUX"]).all((1, 2))
        # Earth-point bits are incomplete. Remove both sides of all breaks and sector edges.
        boundaries = np.r_[t[0], t[gaps], t[gaps + 1], t[-1]]
        good &= np.min(abs(t[:, None] - boundaries), axis=1) > 0.10
        print(
            "cadences, retained, target minus CCD seconds",
            len(t),
            sum(good),
            np.percentile((t - a["TIME"]) * 86400, [0, 100]),
        )
        images = a["FLUX"][good].astype(float)
    close = pinned(
        (root / "close.csv").read_bytes(), "91d03de3be626540c74d7972b01ed03673cfa1219b1571b4ebc1c9b49861b9b0"
    )
    catalog = list(csv.DictReader(close.decode().splitlines()))
    require(any(r["source_id"] == "5252141822116891648" for r in catalog), "target absent")
    bright = catalog[0]
    target = np.array(w.all_world2pix(RA, DEC, 0))
    neighbor = np.array(w.all_world2pix(float(bright["ra"]), float(bright["dec"]), 0))
    print("xy", target, neighbor)
    prf = pinned((root / "prf.fits").read_bytes(), "c3bccc818b85581d0cf4698b49d5cc1a2492a80ba53f60f5ed2b55b33b089123")
    psf = fits.getdata(io.BytesIO(prf))
    centers = np.vstack((target, neighbor, target + np.array([[3, 0], [-3, 0], [0, 3], [0, -3]])))
    # Interleaved 9 by 9 subpixel response, phase 4 at pixel center.
    models = map_coordinates(
        psf, [58 + 9 * (Y - centers[:, 1, None, None]), 58 + 9 * (X - centers[:, 0, None, None])], order=1
    )
    return t[good], images, models, target


def basis(image: np.ndarray) -> np.ndarray:
    mid = image[..., 1:-1, 1:-1]
    left, r = image[..., 1:-1, :-2], image[..., 1:-1, 2:]
    u, d = image[..., :-2, 1:-1], image[..., 2:, 1:-1]
    return np.stack([mid, (r - left) / 2, (d - u) / 2, left + r + u + d - 4 * mid], axis=-3).reshape(-1, 4, 121)


def extract(
    images: np.ndarray, models: np.ndarray, xy: np.ndarray, train: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    subset = images[train]
    ref = np.median(subset[np.argsort(np.median(subset, axis=(1, 2)))[:20]], axis=0)
    field = basis(ref)[0]
    x, y = X[CORE].ravel(), Y[CORE].ravel()
    use = np.hypot(x - xy[0], y - xy[1]) > 3
    design = np.vstack([field, np.ones_like(x), x - 6, y - 6]).T
    frame = images[:, 1:-1, 1:-1].reshape(-1, 121)
    coef = frame[:, use] @ np.linalg.pinv(design[use]).T
    diff = frame - coef @ design.T
    diff -= diff.mean(axis=1, keepdims=True)
    # Apply the identical local kernel to every source template.
    kernels = basis(models)
    kernels -= kernels.mean(axis=-1, keepdims=True)
    p = np.einsum("nk,skj->nsj", coef[:, :4], kernels)
    power = np.einsum("nsj,nsj->ns", p, p)
    rhs = np.einsum("nsj,nj->ns", p, diff)
    cross = np.einsum("nj,nj->n", p[:, 0], p[:, 1])
    conditional = power[:, 0] - cross**2 / power[:, 1]
    require(np.min(conditional) > 0, "singular neighbor")
    print("median PRF cosine", np.median(cross / np.sqrt(power[:, 0] * power[:, 1])))
    joint = (rhs[:, 0] - cross * rhs[:, 1] / power[:, 1]) / conditional
    return np.column_stack([rhs / power, joint]), diff, p


def controls(t: np.ndarray) -> np.ndarray:
    return (abs(t - ENTRY) > 1.5) & (abs(t - EXIT) > 1.5)


def point_lens(t: np.ndarray, flux: np.ndarray) -> np.ndarray:
    # Conditional smooth reference only. Profile offset and nonnegative gain independently per band.
    train = controls(t)
    epoch, u0, scale = np.array(
        np.meshgrid([3052.0, 3057.0, 3062.0, 3067.0], [0.03, 0.1, 0.3], [30.0, 100.0, 300.0])
    ).reshape(3, -1, 1)
    u2 = u0**2 + ((t - epoch) / scale) ** 2
    mag = (u2 + 2) / np.sqrt(u2 * (u2 + 4))
    mag -= mag[:, train].mean(axis=1, keepdims=True)
    a = mag[:, train]
    y = flux[train] - flux[train].mean(axis=0)
    gain = np.maximum(0, a @ y) / (a * a).sum(axis=1)[:, None]
    best = np.argmax(gain**2 * (a * a).sum(axis=1)[:, None], axis=0)
    print("smooth grid", best)
    return flux - flux[train].mean(axis=0) - mag[best].T * gain[best, np.arange(flux.shape[1])]


def noise(t: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    mask = controls(t)
    keep = (np.diff(t) < 0.003) & mask[1:] & mask[:-1]
    prev, nxt = y[:-1][keep], y[1:][keep]
    rho = np.clip((prev * nxt).sum(axis=0) / (prev**2).sum(axis=0), -0.95, 0.95)
    sigma = np.std(nxt - prev * rho, axis=0)
    require(np.all(sigma > 0), "invalid scale")
    return rho, sigma


def score(
    t: np.ndarray, flux: np.ndarray, rho: np.ndarray, sigma: np.ndarray, center: float, width: float, direction: int
) -> np.ndarray:
    keep = abs(t - center) < 0.6
    dt = t[keep] - center
    require(len(dt) >= 300 and min(dt) < -0.35 and max(dt) > 0.35, "missing support")
    shape = np.where(direction * dt >= 0, np.exp(-abs(dt) / width), 0.0)
    raw = np.column_stack([np.ones_like(dt), dt, shape])
    block = np.broadcast_to(raw, (len(rho), *raw.shape))
    z = np.concatenate([block, flux[keep].T[:, :, None]], axis=2)
    # Stationary AR(1) restarted after gaps.
    adjacent = np.r_[False, np.diff(dt) < 0.003]
    white = z * np.sqrt(1 - rho[:, None, None] ** 2)
    white[:, adjacent] = (z[:, 1:] - rho[:, None, None] * z[:, :-1])[:, adjacent[1:]]
    white /= sigma[:, None, None]
    q, _ = np.linalg.qr(white[:, :, :2])
    rem = white[:, :, 2:] - q @ (q.transpose(0, 2, 1) @ white[:, :, 2:])
    h, y = rem[:, :, 0], rem[:, :, 1]
    norm = np.linalg.norm(h, axis=1)
    require(np.all(norm > 0), "null template")
    h = h / norm[:, None]
    full = (h * y).sum(axis=1)
    # Keep the unpaired last element. Orthogonal pair projection retains each mean.
    even = len(dt) // 2 * 2
    dh = (h[:, :even:2] - h[:, 1:even:2]) / np.sqrt(2)
    dy = (y[:, :even:2] - y[:, 1:even:2]) / np.sqrt(2)
    bound = np.linalg.norm(dh, axis=1) * np.linalg.norm(dy, axis=1)
    pair = ((h[:, :even:2] + h[:, 1:even:2]) * (y[:, :even:2] + y[:, 1:even:2])).sum(axis=1) / 2 + (
        h[:, even:] * y[:, even:]
    ).sum(axis=1)
    require(np.allclose(full - pair, (dh * dy).sum(axis=1)), "pair identity")
    require(np.all(abs(pair - full) <= bound + 1e-10), "projection bound")
    print(center, width, direction, len(dt), "full", full, "target pair, bound", pair[0], bound[0])
    return full


def spatial(
    t: np.ndarray, diff: np.ndarray, profiles: np.ndarray, width: float, rho: float, center: float = EXIT
) -> bool:
    # Follow-up diagnostic. Compare both hypotheses in one pixel metric.
    use = abs(t - center) < 0.6
    dt = t[use] - center
    tail = np.where(dt <= 0, np.exp(-abs(dt) / width), 0.0)

    def whiten(a: np.ndarray) -> np.ndarray:
        adj = np.r_[False, np.diff(dt) < 0.003]
        out = a * np.sqrt(1 - rho * rho)
        out[adj] = (a[1:] - rho * a[:-1])[adj[1:]]
        return out

    q, _ = np.linalg.qr(whiten(np.column_stack([np.ones_like(dt), dt])))
    v = whiten(tail)
    v -= q @ (q.T @ v)
    image = v @ whiten(diff[use])
    templates = np.einsum("n,nsj->sj", v, whiten(tail[:, None, None] * profiles[use]))
    templates /= np.linalg.norm(templates, axis=1)[:, None]
    cosines = templates @ image / np.linalg.norm(image)
    print("common image cosines", cosines)

    return bool(np.argmax(cosines) == 0 and cosines[0] > 0)


def main(root: Path) -> None:
    gt, g = alerts(root)
    gy = point_lens(gt, g[:, None])
    print("Gaia training relative rms", np.std(gy[controls(gt)]))
    t, images, models, target = inputs(root)
    light, diff, profiles = extract(images, models, target, controls(t))
    y = point_lens(t, light)
    rho, sigma = noise(t, y)
    print("rho, sigma", rho, sigma)
    widths = (0.04, 0.10, 0.20)
    entry = np.array([score(t, y, rho, sigma, ENTRY, w, 1)[0] for w in widths])
    width = widths[int(entry.argmax())]
    primary = score(t, y, rho, sigma, EXIT, width, -1)
    reverse = score(t, y, rho, sigma, EXIT, width, 1)
    shifts = [score(t, y, rho, sigma, c, width, -1)[0] for c in (EXIT - 0.75, EXIT + 0.75, 3049.05, 3056.01, 3063.15)]
    print("sign mutant", -primary[0], "positive log likelihood gain", 0.5 * max(primary[0], 0.0) ** 2)
    print("diagonal")
    score(t, y, rho * 0, np.std(y[controls(t)], axis=0), EXIT, width, -1)
    passed = entry.max() > 0 and primary[0] > max(3.0, reverse[0], *shifts, *primary[2:6])
    print("candidate", bool(passed), "conditional score above three", bool(primary[6] > 3))
    match = spatial(t, diff, profiles, width, rho[0])
    print("spatial rule", bool(passed and match and primary[6] > 3))
    print("timing sensitivity")
    for center in (EXIT - 0.005, EXIT + 0.005):
        score(t, y, rho, sigma, center, width, -1)
        spatial(t, diff, profiles, width, rho[0], center)
    # Mutations of the withheld data must leave the training photometry untouched.
    hold = abs(t - EXIT) <= 1.5

    def inject(template: np.ndarray) -> float:
        altered = images.copy()
        altered[hold] += 12 * template
        recovered = extract(altered, models, target, controls(t))[0]
        require(np.allclose(recovered[~hold], light[~hold]), "training leakage")
        return float(np.median((recovered - light)[hold, -1]))

    recovered = inject(models[0])
    leaked = inject(models[1])
    print("target and neighbor injections into conditional channel", recovered, leaked)
    require(abs(recovered - 12) < 1 and abs(leaked) < 1, "injection response")
    negative = score(t, -y, rho, sigma, EXIT, width, -1)
    require(np.allclose(negative, -primary), "sign")
    affine = score(t, y + 5 + 2 * (t - EXIT)[:, None], rho, sigma, EXIT, width, -1)
    require(np.allclose(affine, primary), "baseline projection")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
