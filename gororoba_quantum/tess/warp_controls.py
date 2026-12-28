"""Independent stellar zero points, masked sky apertures and matched track ranks for PS1 warps."""

import hashlib
from pathlib import Path

import numpy as np


def verified(root, name, digests):
    if not name or Path(name).name != name or name not in digests:
        raise ValueError("unregistered input")
    path = (root / name).resolve(strict=True)
    if path.parent != root or hashlib.sha256(path.read_bytes()).hexdigest() != digests[name]:
        raise ValueError("changed input")
    return path


def photometry(data, mask, variance, xy):
    """Use complete six-pixel apertures and local ten-to-sixteen pixel sky annuli."""
    if data.shape != mask.shape or data.shape != variance.shape or data.ndim != 2 or not np.isfinite(xy).all():
        raise ValueError("invalid image geometry")
    dx, dy = np.mgrid[-16:17, -16:17]
    x = np.rint(xy[:, :1]).astype(int) + dx.ravel()
    y = np.rint(xy[:, 1:]).astype(int) + dy.ravel()
    inside = (x >= 0) & (y >= 0) & (x < data.shape[1]) & (y < data.shape[0])
    ij = np.where(inside, y, 0), np.where(inside, x, 0)
    a = data[ij].astype(float)
    good = inside & (mask[ij] == 0) & np.isfinite(variance[ij]) & (variance[ij] > 0) & np.isfinite(a)
    d2 = (x - xy[:, :1]) ** 2 + (y - xy[:, 1:]) ** 2
    core = d2 <= 36
    ring = (d2 >= 100) & (d2 <= 256)
    ok = (~core | good).all(1) & ((ring & good).sum(1) * 2 >= ring.sum(1))
    flux = np.full(len(xy), np.nan)
    if ok.any():
        sky = np.nanmedian(np.where(ring & good, a, np.nan)[ok], axis=1)
        flux[ok] = np.where(core[ok], a[ok] - sky[:, None], 0).sum(1)
    return flux


def scatter(x):
    return float(1.4826 * np.median(abs(x - np.median(x))))


def project(root, row, digests, offsets):
    from astropy.io import fits
    from astropy.wcs import WCS

    image = row["image"]
    ra, dec = row["radec_deg"]
    arrays = []
    origin = None
    for suffix in [".fits", ".mask.fits", ".wt.fits"]:
        with fits.open(verified(root, image + suffix, digests)) as hdus:
            h = hdus[1].header
            timing = h["MJD-OBS"] + h["EXPTIME"] / 172800
            if h["FPA.FILTER"] != "y.00000" or abs(timing - row["mjd"]) * 86400 > 1:
                raise ValueError("warp exposure mismatch")
            # The archive uses the older zero-padded FITS matrix convention.
            for i in (1, 2):
                for j in (1, 2):
                    old = f"PC{i:03d}{j:03d}"
                    new = f"PC{i}_{j}"
                    if old in h:
                        if new in h and h[old] != h[new]:
                            raise ValueError("conflicting WCS matrices")
                        h[new] = h.pop(old)
            w = WCS(h, fix=False)
            angles = np.array([ra, dec]) + offsets / [3600 * np.cos(np.deg2rad(dec)), 3600]
            grid = w.all_world2pix(angles, 0)
            if origin is None:
                center = grid[0].round().astype(int)
                origin = np.maximum(0, center - 1216)
                stop = np.minimum([h["NAXIS1"], h["NAXIS2"]], center + 1217)
                xy = grid - origin
                sky = w
                zp = h["FPA.ZP"] + 2.5 * np.log10(h["EXPTIME"])
            if not np.allclose(grid - origin, xy, atol=1e-5, rtol=0):
                raise ValueError("misregistered mask or weights")
            if np.any(stop <= origin):
                raise ValueError("off-frame extraction")
            values = hdus[1].section[origin[1] : stop[1], origin[0] : stop[0]]
            if "BSOFTEN" in h and suffix != ".mask.fits":
                values = h["BOFFSET"] + 2 * h["BSOFTEN"] * np.sinh(values.astype(float) * 0.4 * np.log(10))
            arrays.append(values)
    return arrays, xy, sky, origin, zp


def measure(job):
    root, row, digests, offsets = job
    arrays, xy, w, origin, zp = project(root, row, digests, offsets)
    stars = np.genfromtxt(verified(root, row["image"] + ".csv", digests), names=True, delimiter=",", ndmin=1)
    mags = stars["yMeanPSFMag"]
    use = (
        (mags >= 15.5)
        & (mags <= 19)
        & (abs(mags - stars["yMeanKronMag"]) < 0.1)
        & (stars["yMeanPSFMagErr"] > 0)
        & (stars["yMeanPSFMagErr"] < 0.1)
    )
    pos = w.all_world2pix(np.c_[stars["raMean"][use], stars["decMean"][use]], 0) - origin
    counts = photometry(*arrays, pos)
    good = np.isfinite(counts) & (counts > 0)
    zero = mags[use][good] + 2.5 * np.log10(counts[good])
    flux = photometry(*arrays, xy)
    info = dict(
        image=row["image"],
        mjd=row["mjd"],
        stars=len(zero),
        header_zp=round(float(zp), 5),
        complete_controls=int(np.isfinite(flux[1:]).sum()),
        target_complete=bool(np.isfinite(flux[0])),
    )
    if len(zero) < 5:
        return dict(info, status="too few stars"), None
    fit = float(np.median(zero))
    info.update(stellar_zp=round(fit, 5), star_mad=round(scatter(zero), 5))
    if not np.isfinite(flux[0]):
        return dict(info, status="incomplete aperture"), None
    flux *= 10 ** (0.4 * (22.5 - fit))
    controls = flux[1:][np.isfinite(flux[1:])]
    if len(controls) < 2 or not scatter(controls) > 0:
        return dict(info, status="unresolved noise"), None
    sigma = scatter(controls)
    info.update(
        status="usable",
        target_nmgy=round(float(flux[0]), 6),
        noise_nmgy=round(sigma, 6),
        aperture_5sigma_y=round(float(22.5 - 2.5 * np.log10(5 * sigma)), 4),
    )
    return info, (flux, sigma)


def summarize(measured):
    rows = [(int(info["mjd"]), pair) for info, pair in measured if pair is not None]
    if len(rows) < 5:
        return dict(status="insufficient epochs", epochs=len(rows))
    epochs = np.array([night for night, _ in rows])
    flux = np.stack([pair[0] for _, pair in rows])
    weight = np.array([pair[1] ** -2 for _, pair in rows])
    if not np.isfinite(flux[:, 0]).all() or not np.isfinite(weight).all() or not (weight > 0).all():
        raise ValueError("invalid target or noise")
    valid = np.isfinite(flux).all(0)
    out = dict(epochs=len(rows), nights=len(np.unique(epochs)), controls=int(valid.sum() - 1))
    if valid.sum() < 100 or len(np.unique(epochs)) < 2:
        return dict(out, status="insufficient matched support")

    def stack(take):
        f = np.average(flux[take][:, valid], axis=0, weights=weight[take])
        excess = f[0] - np.median(f[1:])
        scale = scatter(f[1:])
        if not scale > 0:
            raise ValueError("degenerate stack")
        return dict(
            s=float(excess / scale),
            net_nmgy=float(excess),
            sigma_nmgy=scale,
            rank=(1 + int((f[1:] >= f[0]).sum())) / len(f),
        )

    all_epochs = stack(np.ones(len(rows), bool))
    halves = [stack(np.isin(epochs, np.unique(epochs)[k::2])) for k in [0, 1]]
    candidate = all_epochs["s"] >= 4 and all_epochs["rank"] <= 0.01 and min(f["s"] for f in halves) > 0
    return dict(out, status="evaluated", full=all_epochs, halves=halves, passes=candidate)
