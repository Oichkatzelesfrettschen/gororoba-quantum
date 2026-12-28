"""Checks asked for in review: the noise at the edge, clipping after planting, the fixed source masked, a third band.

    checks.py SDSS_WORK

SDSS_WORK also holds i.fits.bz2 and ps1-i.fits here. The i image was read by another study before this one.
"""

import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import map_coordinates

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import blind_s19_ccd4_sdss as d  # noqa: E402

FIXED = (-1.3, -1.7)


def main(work):
    d.MAGNITUDE["i"] = d.MAGNITUDE["r"] - 0.25
    spots = np.loadtxt(Path(__file__).parent / "sdss-places.tsv", skiprows=1)
    slope = np.cos(np.radians(spots[0, 1]))
    held, tracks = [], []
    # Between the r and g places by time: i follows r by 72 of 287 seconds.
    third = spots[0] + (spots[1] - spots[0]) * 71.6 / 286.6
    for band, middle in (("r", spots[0]), ("g", spots[1]), ("i", third)):
        one = d.maps_of(work, band)
        held.append(one)
        ra, dec = spots[2:].T + (middle - spots[0])[:, None]
        tracks.append(np.stack(one[5].all_world2pix(ra, dec, 0), 1))
    plain = [d.layers(one) for one in held]
    rows = held[0][0].shape[0]
    for (top, weight), track, name in zip(plain, tracks, "rgi", strict=True):
        lines = np.arange(20.0, rows - 20, 7)
        for label, x in (("edge", track[:, 0].mean()), ("inside", 40.0)):
            at = [lines, np.full(len(lines), x)]
            w = map_coordinates(weight, at, order=1)
            s = map_coordinates(top, at, order=1)[w > 0.1 * weight.max()] / np.sqrt(w[w > 0.1 * weight.max()])
            low, high = np.percentile(s, [16, 84])
            print(
                f"{name} {label}: {len(s)} places, spread {s.std():.2f}, middle 68 percent {(high - low) / 2:.2f},",
                end=" ",
            )
            print(f"above 3: {(s > 3).sum()}")
    home = tracks[0][:, 1].mean()
    downs = [v for v in np.arange(-1500, 1500, 25.0) if 40 < home + v < rows - 40 and abs(v) >= 50]

    def report(label, use, maps):
        s = d.score([maps[k] for k in use], [tracks[k] for k in use], 0.0)[0]
        null = np.array([d.score([plain[k] for k in use], [tracks[k] for k in use], v) for v in downs])
        null = null[null[:, 2] > 0.2, 0]
        print(f"{label}: S {s:.2f}, {len(null)} null places, largest {null.max():.2f}")

    report("i alone", [2], plain)
    report("r, g and i", [0, 1, 2], plain)
    masked = []
    for one, middle in zip(held, (spots[0], spots[1], third), strict=True):
        value, good, *rest = one
        x, y = one[5].all_world2pix(middle[0] + FIXED[0] / 3600 / slope, middle[1] + FIXED[1] / 3600, 0)
        yy, xx = np.mgrid[: value.shape[0], : value.shape[1]]
        masked.append(d.layers((value, good & (np.hypot(xx - x, yy - y) * d.SCALE > 1.0), *rest)))
    report("r and g, the fixed source masked to 1 arcsec", [0, 1], masked)
    report("r, g and i, the same mask", [0, 1, 2], masked)
    kept = []
    for v in downs:
        clipped = []
        for one, track in zip(held[:2], tracks[:2], strict=True):
            value, good, psf, unit, scatter, wcs, sigma = one
            yy, xx = np.mgrid[: value.shape[0], : value.shape[1]]
            x, y = track[100, 0], track[100, 1] + v
            full = value + unit / (2 * np.pi * sigma**2) * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / 2 / sigma**2)
            clipped.append(d.layers((full, good & (np.abs(full) < d.CLIP * scatter), psf, unit, scatter, wcs, sigma)))
        kept.append(d.score(clipped, tracks[:2], v)[0])
    print(
        f"planted bodies clipped after planting: median S {np.median(kept):.2f},",
        f"above 3.81 {(np.array(kept) > 3.81).mean():.2f}",
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
