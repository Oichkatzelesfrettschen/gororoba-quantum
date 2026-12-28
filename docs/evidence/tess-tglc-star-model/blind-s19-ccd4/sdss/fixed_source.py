"""What a faint fixed source near the SDSS place adds to the reading: its place, its rarity, each band's own null.

fixed_source.py SDSS_WORK
"""

import math
import sys
from pathlib import Path

import numpy as np
from astropy.wcs import WCS
from scipy.ndimage import map_coordinates
from scipy.signal import fftconvolve

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import blind_s19_ccd4_sdss as d  # noqa: E402


def main(work):
    spots = np.loadtxt(Path(__file__).parent / "sdss-places.tsv", skiprows=1)
    slope = math.cos(math.radians(spots[0, 1]))
    ticks = np.arange(-3, 3.01, 0.1)
    dx, dy = np.meshgrid(ticks, ticks)
    for k, band in enumerate("rg"):
        deep, header = d.z.ps1.read_image(work / f"ps1-{band}.fits")
        wcs = WCS(header)
        sky, grain = d.robust(deep)
        axis = np.arange(-6, 7)
        psf = np.exp(-(axis**2 + axis[:, None] ** 2) / 2 / 2.1**2)
        psf /= psf.sum()
        flux_map = fftconvolve(np.nan_to_num(deep - sky), psf, mode="same") / (psf**2).sum()
        unit = 10 ** (-0.4 * (d.MAGNITUDE[band] - d.z.ps1.zero_point(header)))
        px, py = wcs.all_world2pix(spots[k, 0] + dx / 3600 / slope, spots[k, 1] + dy / 3600, 0)
        share = map_coordinates(flux_map, [py, px], order=1) / unit
        near = np.hypot(dx + 0.4, dy + 0.5) < 1.5
        y, x = np.unravel_index(int(np.argmax(np.where(near, share, -9))), share.shape)
        # The largest value within 1.5 arcsec of 2000 places on a lattice about the frame's edge.
        cx, cy = (float(v) for v in wcs.all_world2pix(*spots[k], 0))
        ring = np.array([(i, j) for i in range(-6, 7) for j in range(-6, 7) if math.hypot(i, j) <= 6])
        grid = [(cx + 40 * i, cy + 40 * j) for i in range(-22, 23) for j in range(-22, 23) if (i, j) != (0, 0)]
        largest = [
            flux_map[np.round(b + ring[:, 1]).astype(int), np.round(a + ring[:, 0]).astype(int)].max() for a, b in grid
        ]
        rank = (np.array(largest) / unit >= share[y, x]).mean()
        print(
            f"{band}: brightest fixed source {share[y, x]:.2f} of the body's flux",
            f"at {ticks[x]:.1f} {ticks[y]:.1f} arcsec,",
            end=" ",
        )
        print(
            f"noise {grain / math.sqrt((psf**2).sum()) / unit:.3f};",
            f"as bright at {100 * rank:.0f} percent of {len(grid)} other places",
        )
        held = d.maps_of(work, band)
        ra, dec = spots[2:].T + (spots[k] - spots[0])[:, None]
        track = np.vstack([np.stack(held[5].all_world2pix(ra, dec, 0), 1)])
        rows = held[0].shape[0]
        home = track[0, 1]
        downs = [v for v in np.arange(-1500, 1500, 25.0) if 40 < home + v < rows - 40 and abs(v) >= 50]
        plain = d.layers(held)
        null = np.array([d.score([plain], [track], v) for v in downs])
        null = null[null[:, 2] > 0.2, 0]
        fx, fy = held[5].all_world2pix(spots[k, 0] + ticks[x] / 3600 / slope, spots[k, 1] + ticks[y] / 3600, 0)
        size = max(float(share[y, x]), 0.0)
        clean = d.layers(held, [(float(fx), float(fy))])
        less = (plain[0] - size * (clean[0] - plain[0]), plain[1])
        before, after = (d.score([m], [track], 0.0)[0] for m in (plain, less))
        print(
            f"  {band} alone: S {before:.2f}, less the fixed source {after:.2f};",
            f"{len(null)} null places, largest {null.max():.2f}",
        )
        yield plain, less, track, downs


if __name__ == "__main__":
    parts = list(main(Path(sys.argv[1])))
    tracks = [p[2] for p in parts]
    null = np.array([d.score([p[0] for p in parts], tracks, v) for v in parts[0][3]])
    s = d.score([p[1] for p in parts], tracks, 0.0)[0]
    print(f"both bands less the fixed sources: S {s:.2f}, largest null {null[null[:, 2] > 0.2, 0].max():.2f}")
