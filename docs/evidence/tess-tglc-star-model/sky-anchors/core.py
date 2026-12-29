"""Calibrate photocenters and forward stamps against spatially withheld DR3 coordinates."""

import json
import os
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.time import Time
from scipy.ndimage import maximum_filter
from scipy.spatial import cKDTree

import parallel
from tess.detector_controls import profiles
from tess.ffi_field import frame_wcs


def core(stamps, x, y):
    z = stamps[:, 2:7, 2:7].reshape(len(stamps), 25)
    u = x[2:7, 2:7].reshape(1, 25)
    v = y[2:7, 2:7].reshape(1, 25)
    a = np.zeros((len(z), 2))
    for _ in range(6):
        dx = u - a[:, 0, None]
        dy = v - a[:, 1, None]
        m = np.exp(-(dx * dx + dy * dy) / 1.28)
        h = np.stack(np.broadcast_arrays(m, 1.0, u, v, m * dx / 0.64, m * dy / 0.64), axis=-1)
        ht = h.swapaxes(1, 2)
        est = np.linalg.solve(ht @ h, ht @ z[:, :, None])[:, :, 0]
        a += np.clip(est[:, 4:6] / np.maximum(est[:, 0, None], 1e-7), -0.4, 0.4)
        a = np.clip(a, -1, 1)
    return a


def fit(job):
    b, cat = job
    base = Path(os.environ["S"]) / "binned"
    time = Time(2457000 + np.load(base / "time.npy")[b], format="jd", scale="tdb").jyear
    ra, de, ma, md, g, r, plx, col = cat.T
    coords = np.column_stack(
        [ra + (time - 2016) * ma / (3600000 * np.cos(np.deg2rad(de))), de + (time - 2016) * md / 3600000]
    )
    w = frame_wcs(fits.Header.fromstring((base / "wcs.txt").read_text()))
    px = w.all_world2pix(coords, 1) - [45, 1]
    ok = np.isfinite(px).all(1) & (r < 1.4) & (abs(plx) < 10) & (g >= 9) & (g < 13)
    near = cKDTree(px).query(px, k=2)[0][:, 1]
    sel = ok & (near > 5)
    tab = px[sel]
    flux = np.load(base / "flux.npy", mmap_mode="r")[b].astype(float)
    valid = np.isfinite(flux) & ~np.load(base / "saturated.npy", mmap_mode="r")[b]
    flux[~valid] = 0
    peaks = np.argwhere((maximum_filter(flux, 5) == flux) & valid & (flux > np.median(flux[valid])))[:, ::-1]
    sep, idx = cKDTree(peaks).query(tab)
    keep = (sep < 1.25) & (peaks[idx] >= 4).all(1) & (peaks[idx] < 2044).all(1)
    pts = peaks[idx[keep]]
    gaia = tab[keep]
    y, x = np.indices((9, 9)) - 4
    p = pts[:, 1, None, None] + y, pts[:, 0, None, None] + x
    use = valid[p].all((1, 2)) & (flux[p][:, 4, 4] > np.median(flux[p], axis=(1, 2)))
    pts, gaia, stamps = pts[use], gaia[use], flux[p][use]
    light, wide = profiles(stamps)
    phase = core(stamps, x, y)
    guard = ((pts % 64 >= 5) & (pts % 64 < 59)).all(1)
    even = (pts // 64).sum(1) % 2 == 0
    tr, te = guard & even, guard & ~even
    if min(tr.sum(), te.sum()) < 40:
        raise ValueError("insufficient spatial support")
    design = np.column_stack((np.ones(len(pts)), (gaia - 1024) / 1024))

    def harmonics(offset):
        return np.column_stack((np.ones(len(offset)), np.sin(2 * np.pi * offset), np.cos(2 * np.pi * offset)))

    def calibrate(phase):
        centers = pts + phase
        good = tr.copy()
        for _ in range(4):
            coef, _, rank, _ = np.linalg.lstsq(design[good], (centers - gaia)[good], rcond=None)
            if rank != 3:
                raise ValueError("bad plate")
            target = gaia + design @ coef
            resid = centers - target
            good = tr & (np.linalg.norm(resid, axis=1) < 0.4)

        h = harmonics(phase)
        beta, _, rank, _ = np.linalg.lstsq(h[good], resid[good], rcond=None)
        if rank != 5 or good.sum() < 40:
            raise ValueError("invalid phase fit")
        corr = h[te] @ beta
        return good, target, resid, resid[te] - corr, coef, beta

    good, target, resid, e, plate, phase_coef = calibrate(phase)

    # Define the denominator in catalog space before checking image support.
    tiles = np.floor(tab / 64)
    odd = (tiles.sum(1) % 2 == 1) & ((tab % 64 >= 5) & (tab % 64 < 59)).all(1)
    held = tab[odd]
    if len(held) < 40:
        raise ValueError("insufficient reference positions")
    if cKDTree(gaia[tr]).query(held)[0].min() <= 5:
        raise ValueError("training overlap")
    # Keep full nine-pixel stamps inside the withheld tiles.
    candidates = peaks[((peaks // 64).sum(1) % 2 == 1) & ((peaks % 64 >= 4) & (peaks % 64 < 60)).all(1)]
    tree = cKDTree(candidates)

    def frozen(shift):
        ref = held + [shift, 0]
        projected = ref + np.column_stack((np.ones(len(ref)), (ref - 1024) / 1024)) @ plate
        anchor = candidates[tree.query(projected)[1]]
        ij = anchor[:, 1, None, None] + y, anchor[:, 0, None, None] + x
        patch = flux[ij]
        supported = valid[ij].all((1, 2)) & (patch[:, 4, 4] > np.median(patch, axis=(1, 2)))
        supported &= ((anchor // 64) == tiles[odd]).all(1)
        offset = core(patch[supported], x, y)
        measured = anchor[supported] + offset
        raw_error = measured - ref[supported]
        calibrated = measured - harmonics(offset) @ phase_coef - projected[supported]

        def quantiles(error):
            ordered = np.full(len(held), np.inf)
            ordered[supported] = np.linalg.norm(error, axis=1)
            vals = np.percentile(ordered, [50, 95], method="inverted_cdf")
            return [float(v) if np.isfinite(v) else None for v in vals]

        return dict(
            total=len(held), supported=int(supported.sum()), raw=quantiles(raw_error), corrected=quantiles(calibrated)
        )

    ext = target - pts
    features = np.column_stack([ext, pts / 1024])
    nearest = cKDTree(features[good]).query(features[te], k=16)[1]
    # Use published sky coordinates, registration and observed peak index for the forward comparison.
    pred = np.median(light[good][nearest], axis=1)
    pred /= pred.sum((1, 2), keepdims=True)
    dx, dy = ext[te].T[:, :, None, None]
    gaussian = np.exp(-((x - dx) ** 2 + (y - dy) ** 2) / (2 * 0.8**2))
    gaussian /= gaussian.sum((1, 2), keepdims=True)

    def q(z):
        return np.percentile(np.linalg.norm(z, axis=1), [50, 68, 95]).tolist()

    def compare(offset):
        retained, _, _, other, _, _ = calibrate(offset)
        return dict(
            retained=int(retained.sum()),
            corrected=q(other),
            core_closer=int((np.linalg.norm(e, axis=1) < np.linalg.norm(other, axis=1)).sum()),
        )

    light5 = light[:, 2:7, 2:7]
    light5 = light5 / light5.sum((1, 2), keepdims=True)
    narrow = np.column_stack([(light5 * z[2:7, 2:7]).sum((1, 2)) for z in (x, y)])
    bins = np.floor(((target[te] + 0.5) % 1) * 4).astype(int)
    cells = bins[:, 0] + 4 * bins[:, 1]
    return dict(
        bin=b,
        width=5,
        eligible=len(tab),
        frozen=frozen(0),
        frozen_shifted=frozen(0.6),
        matched=len(pts),
        train=int(tr.sum()),
        retained=int(good.sum()),
        test=int(te.sum()),
        raw=q((pts + phase - gaia)[te]),
        centroid5=compare(narrow),
        centroid9=compare(wide),
        affine=q(resid[te]),
        corrected=q(e),
        axis_bias=np.median(e, axis=0).tolist(),
        shifted=q(e + [1, 0]),
        phase_counts=np.bincount(cells, minlength=16).tolist(),
        phase_medians=[q(e[cells == k])[0] if np.any(cells == k) else None for k in range(16)],
        shape_loss=[float(np.median(((light[te] - m) ** 2).sum((1, 2)))) for m in (gaussian, pred)],
    )


if __name__ == "__main__":
    lines = [r for r in Path("center.tsv").read_text().splitlines() if r.strip() and not r.startswith("#")]
    if len(lines) != 9761 or not (
        lines[0].startswith("Source") and all(len(row.split("\t")) == 9 for row in lines[3:])
    ):
        raise ValueError("invalid Gaia export")
    cat = np.genfromtxt(lines[3:], delimiter="\t", usecols=range(1, 9))
    cat = cat[np.isfinite(cat).all(1)]
    print(
        json.dumps(
            parallel.ordered_map(fit, [(b, cat) for b in (11, 177)], min_items=2),
            indent=2,
            allow_nan=False,
        )
    )
