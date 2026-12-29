"""Contrast projected dust and two-arm winding on an independent imaging grid."""

import json
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import map_coordinates

import parallel

ROOT = Path(__file__).resolve().parents[2]
PITCH = np.arange(8.0, 46.0, 1.0)
K = 1 / np.tan(np.radians(PITCH))
PHI = np.arange(128) * np.pi / 64


def winding(image, logr):
    # Remove the annular pedestal, clip bright knots and equalize annuli.
    signal = image - np.median(image, axis=1, keepdims=True)
    scale = np.median(np.abs(signal), axis=1, keepdims=True)
    if (scale <= 0).any():
        raise ValueError("empty annulus")
    pair = np.clip(signal / scale, -4, 4) @ np.exp(-2j * PHI)
    spectrum = abs(np.exp(2j * np.outer(np.r_[-K, K], logr)) @ pair).reshape(2, -1)
    neg, pos = spectrum.max(1)
    if neg + pos <= 0:
        raise ValueError("no power")
    wide = np.arange(8.0, 90.0)
    wk = 1 / np.tan(np.radians(wide))
    extension = abs(np.exp(2j * np.outer(np.r_[-wk, wk], logr)) @ pair).reshape(2, -1)
    return dict(
        wide_pitch=float(wide[extension.argmax() % len(wide)]),
        wide_sign=int(np.sign(np.diff(extension.max(1))[0])),
        stationary_over_wide=float(abs(pair.sum()) / extension.max()),
        asymmetry=float((pos - neg) / (pos + neg)),
        pitch=float(PITCH[spectrum.argmax() % len(K)]),
        stationary_over_peak=float(abs(pair.sum()) / spectrum.max()),
    )


def disk(row):
    key = row["plateifu"]
    path = Path(key.split("-")[0] + ".fits")
    cube, h = fits.getdata(path, header=True)
    if h["BANDS"] != "grz" or cube.shape != (3, 220, 220) or not np.isfinite(cube).all():
        raise ValueError("unexpected image")
    world = WCS(h, naxis=2, fix=False).celestial
    theta, inc = np.deg2rad([row["gas"]["pa_deg"], row["gas"]["inc_deg"]])
    ra, dec = world.wcs.crval

    def sample(logr):
        r = np.exp(logr[:, None])
        u, v = r * np.cos(PHI), r * np.sin(PHI) * np.cos(inc)
        east = u * np.sin(theta) + v * np.cos(theta)
        north = u * np.cos(theta) - v * np.sin(theta)
        x, y = world.all_world2pix(ra + east / (3600 * np.cos(np.radians(dec))), dec + north / 3600, 0)
        if np.any((np.array([x, y]) < 1) | (np.array([x, y]) > 218)):
            raise ValueError("missing pixels")
        return np.array([map_coordinates(b, [y, x], order=1) for b in cube])

    output = {}
    for lo, hi in ((3, 10), (6, 18)):
        logr = np.linspace(np.log(lo), np.log(hi), 48)
        bands = sample(logr)
        results = {}
        for name, img in zip("grz", bands, strict=True):
            fit = winding(img, logr)
            reflected = winding(img[:, (-np.arange(len(PHI))) % len(PHI)], logr)
            if abs(fit["asymmetry"] + reflected["asymmetry"]) > 1e-10:
                raise ValueError("reflection failed")
            results[name] = fit
        # Compare equal azimuth sectors at opposite ends of each diameter.
        near = PHI[1:64]
        side = np.sin(near) > 0.5
        a, b = [np.median(v[:, :, side], axis=2) for v in (bands[:, :, 1:64], bands[:, :, 65:128])]
        good = (a > 0).all(0) & (b > 0).all(0)
        results["positive_rings"] = int(good.sum())
        if good.any():
            colors = 2.5 * np.log10(a[:, good] / b[:, good])
            results["g_minus_z"] = float(np.median(colors[2] - colors[0]))
            results["g_minus_r"] = float(np.median(colors[1] - colors[0]))
        output[str(lo)] = results
    return key, output


if __name__ == "__main__":
    logr = np.linspace(np.log(3), np.log(10), 48)
    for sign in (1, -1):
        pattern = np.cos(2 * (PHI - sign * logr[:, None] / np.tan(np.radians(22.0))))
        probe = winding(pattern, logr)
        if sign * probe["asymmetry"] <= 0 or probe["pitch"] != 22:
            raise ValueError("wrong sign control")
    keep = {"10213-1902", "10215-1902", "10217-1902"}
    data = json.loads((ROOT / "signed-field-control/real_record.json").read_text())["galaxies"]
    selected = [r for r in data if r["plateifu"] in keep]
    if len(selected) != 3 or {r["plateifu"] for r in selected} != keep:
        raise ValueError("changed disks")
    print(json.dumps(dict(parallel.ordered_map(disk, selected, min_items=2)), indent=2, allow_nan=False))
