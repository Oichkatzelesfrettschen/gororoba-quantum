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


def disk(task):
    row, geometry = task
    key = row["plateifu"]
    path = Path(key.split("-")[0] + ".fits")
    cube, h = fits.getdata(path, header=True)
    if h["BANDS"] != "grz" or cube.shape != (3, 220, 220) or not np.isfinite(cube).all():
        raise ValueError("unexpected image")
    world = WCS(h, naxis=2, fix=False).celestial
    axis = row["stellar" if geometry == "stellar" else "gas"]
    tilt = row["inc_from_ba_deg"] if geometry == "axis_ratio" else axis["inc_deg"]
    theta, inc = np.deg2rad([axis["pa_deg"], tilt])
    ra, dec = world.wcs.crval

    def sample(logr, mirror=False):
        r = np.exp(logr[:, None])
        u, v = r * np.cos(PHI), r * np.sin(PHI) * np.cos(inc)
        angle = -theta if mirror else theta
        east = u * np.sin(angle) + v * np.cos(angle)
        north = u * np.cos(angle) - v * np.sin(angle)
        if mirror:
            east = -east
        x, y = world.all_world2pix(ra + east / (3600 * np.cos(np.radians(dec))), dec + north / 3600, 0)
        if np.any((np.array([x, y]) < 1) | (np.array([x, y]) > 218)):
            raise ValueError("missing pixels")
        return np.array([map_coordinates(b, [y, x], order=1) for b in cube])

    output = {}
    for lo, hi in ((3, 10), (6, 18)):
        logr = np.linspace(np.log(lo), np.log(hi), 48)
        bands = sample(logr)
        reversed_sky = sample(logr, mirror=True)
        np.testing.assert_allclose(reversed_sky, bands[:, :, (-np.arange(len(PHI))) % len(PHI)], rtol=0, atol=1e-7)
        results = {}
        for name, img, reverse in zip("grz", bands, reversed_sky, strict=True):
            fit = winding(img, logr)
            reflected = winding(reverse, logr)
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
        plus, minus = bands[:, :, 1:64][:, :, side], bands[:, :, 65:128][:, :, side]
        valid = (plus > 0).all(0) & (minus > 0).all(0)
        paired = []
        for j, keep in enumerate(valid):
            if keep.any():
                ratio = 2.5 * np.log10(plus[:, j, keep] / minus[:, j, keep])
                paired.append(np.median(ratio[1:] - ratio[0], axis=1))
        if not paired:
            raise ValueError("no paired colors")
        gr, gz = np.median(paired, axis=0)
        results["paired"] = dict(rings=len(paired), pairs=int(valid.sum()), g_minus_z=float(gz), g_minus_r=float(gr))
        output[str(lo)] = results
    if geometry != "gas":
        output = {
            radius: {
                "g_minus_z": values.get("g_minus_z"),
                "g_minus_r": values.get("g_minus_r"),
                "paired": values["paired"],
                "positive_rings": values["positive_rings"],
                "signed_pitch": [float(np.sign(values[b]["asymmetry"]) * values[b]["pitch"]) for b in "grz"],
            }
            for radius, values in output.items()
        }
    return key, geometry, output


if __name__ == "__main__":
    logr = np.linspace(np.log(3), np.log(10), 48)
    for sign in (1, -1):
        theta, inc = np.deg2rad([37.0, 54.0])
        major = np.cos(PHI)
        minor = np.sin(PHI) * np.cos(inc)
        east = major * np.sin(theta) + minor * np.cos(theta)
        north = major * np.cos(theta) - minor * np.sin(theta)
        for parity in (1, -1):
            x, pa = parity * east, parity * theta
            phase = np.arctan2((x * np.cos(pa) - north * np.sin(pa)) / np.cos(inc), x * np.sin(pa) + north * np.cos(pa))
            pattern = np.cos(2 * (phase - sign * logr[:, None] / np.tan(np.radians(22.0))))
            probe = winding(pattern, logr)
            if parity * sign * probe["asymmetry"] <= 0 or probe["pitch"] != 22:
                raise ValueError("wrong sign control")
    keep = {"10213-1902", "10215-1902", "10217-1902"}
    data = json.loads((ROOT / "signed-field-control/real_record.json").read_text())["galaxies"]
    selected = [r for r in data if r["plateifu"] in keep]
    if len(selected) != 3 or {r["plateifu"] for r in selected} != keep:
        raise ValueError("changed disks")
    tasks = [(row, model) for row in selected for model in ("gas", "stellar", "axis_ratio")]
    records: dict[str, dict] = {}
    for key, model, result in parallel.ordered_map(disk, tasks, min_items=2):
        records.setdefault(key, {})[model] = result
    print(json.dumps(records, indent=2, allow_nan=False))
