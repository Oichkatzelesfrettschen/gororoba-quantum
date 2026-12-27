"""Image side of the (2015 AB309) ZTF region search: grid, resampling, filter, scores, veto and vetting.

A library of ab309_ztf_region.py. Frames are resampled by header WCS to one 1.012 arcsec grid rotated to the region's
axis, scaled by MAGZP, background-subtracted in 64 px boxes, differenced against the median of up to 20 other frames,
masked at Gaia DR3 stars to G 19.5, and matched-filtered with a Gaussian of the frame seeing. A track's statistic is
sum(f w) / sqrt(sum w) over the frames, g scaled to r at g - r 0.7, with a per-frame clip of 5 sigma, and needs 0.8 of
the total median weight. Arrays of family places are (track, frame, 2) in grid px about the nominal place.
"""

from __future__ import annotations

import importlib
from concurrent.futures import ThreadPoolExecutor
from typing import Any

import numpy as np
from ab309_ztf_family import ARCSEC_PER_RADIAN, radec_of, tangent, unit
from astropy.io import fits
from astropy.wcs import WCS
from matplotlib.path import Path as Polygon
from scipy.ndimage import binary_dilation, convolve1d, map_coordinates

from parallel import workers

numba: Any  # typed alike whether or not numba is installed
try:
    numba = importlib.import_module("numba")
except ImportError:  # the Python source of each kernel is its definition; numba compiles it where present
    numba = None

SCALE, GR, PADA = 1.012, 0.7, 8.0
# Control translates across the strip: k * STEP arcsec, k = +-1 to +-NSIDE. The "odd" half sets the threshold: the
# halves alternate along the list of nonzero k, so ODD holds k = -13, -11, -9, -7, -5, -3, -1, 2, 4, 6, 8, 10, 12, 14
# and the "even" half k = -14, -12, -10, -8, -6, -4, -2, 1, 3, 5, 7, 9, 11, 13.
STEP, NSIDE = 32.0, 14
KS = [k for k in range(-NSIDE, NSIDE + 1) if k]
ODD = KS[1::2]
# The veto drops samples within VETO arcsec of a named or listed track; LIMIT bounds the listed places.
VETO, LIMIT = 6.0, 40


def compiled(function):
    return function if numba is None else numba.njit(nogil=True, cache=False, fastmath=False)(function)


@compiled
def accumulate(fw, w, p, bx, by, s, t):
    ny, nx = fw.shape
    for k in range(p.shape[0]):
        x = p[k, 0] + bx
        y = p[k, 1] + by
        if not (x >= 0 and x < nx - 1 and y >= 0 and y < ny - 1):
            continue
        ix = int(x)
        iy = int(y)
        fx = x - np.float32(ix)
        fy = y - np.float32(iy)
        one = np.float32(1.0)
        a = (fw[iy, ix] * (one - fx) + fw[iy, ix + 1] * fx) * (one - fy) + (
            fw[iy + 1, ix] * (one - fx) + fw[iy + 1, ix + 1] * fx
        ) * fy
        b = (w[iy, ix] * (one - fx) + w[iy, ix + 1] * fx) * (one - fy) + (
            w[iy + 1, ix] * (one - fx) + w[iy + 1, ix + 1] * fx
        ) * fy
        if a * a <= np.float32(25.0) * b:
            s[k] += a
            t[k] += b


@compiled
def accumulate_veto(fw, w, p, bx, by, v, r2, s, t):
    ny, nx = fw.shape
    for k in range(p.shape[0]):
        x = p[k, 0] + bx
        y = p[k, 1] + by
        if not (x >= 0 and x < nx - 1 and y >= 0 and y < ny - 1):
            continue
        hit = False
        for m in range(v.shape[0]):
            if (x - v[m, 0]) * (x - v[m, 0]) + (y - v[m, 1]) * (y - v[m, 1]) < r2:
                hit = True
        if hit:
            continue
        ix = int(x)
        iy = int(y)
        fx = x - np.float32(ix)
        fy = y - np.float32(iy)
        one = np.float32(1.0)
        a = (fw[iy, ix] * (one - fx) + fw[iy, ix + 1] * fx) * (one - fy) + (
            fw[iy + 1, ix] * (one - fx) + fw[iy + 1, ix + 1] * fx
        ) * fy
        b = (w[iy, ix] * (one - fx) + w[iy, ix + 1] * fx) * (one - fy) + (
            w[iy + 1, ix] * (one - fx) + w[iy + 1, ix + 1] * fx
        ) * fy
        if a * a <= np.float32(25.0) * b:
            s[k] += a
            t[k] += b


def sky_of_offsets(center, xy_arcsec):
    c0 = unit(np.asarray(center, float))
    e = np.cross([0, 0, 1.0], c0)
    e /= np.linalg.norm(e)
    n = np.cross(c0, e)
    v = c0 + (xy_arcsec[..., 0:1] * e + xy_arcsec[..., 1:2] * n) / ARCSEC_PER_RADIAN
    return radec_of(v / np.linalg.norm(v, axis=-1, keepdims=True))


def load_tile(path):
    with fits.open(path) as h:
        a = h[0].data.astype(np.float32)
        header = h[0].header
        saturate = float(header.get("SATURATE", 50000.0))
        a[~np.isfinite(a) | (a >= 0.9 * saturate)] = np.nan
        return a, WCS(header), float(header["MAGZP"])


def box_stat(a, n=64):
    """Clipped median and MAD sigma in n px boxes, interpolated back bilinearly."""
    height, width = a.shape
    ny, nx = -(-height // n), -(-width // n)
    p = np.full((ny * n, nx * n), np.nan, np.float32)
    p[:height, :width] = a
    b = p.reshape(ny, n, nx, n).swapaxes(1, 2).reshape(ny, nx, -1)

    def med(x):
        s = np.sort(x, -1)
        c = np.isfinite(s).sum(-1)
        k = np.maximum(c - 1, 0) // 2
        return np.where(c >= 200, np.take_along_axis(s, k[..., None], -1)[..., 0], np.nan)

    m = med(b)
    s = 1.4826 * med(np.abs(b - m[..., None]))
    b = np.where(np.abs(b - m[..., None]) < 3 * s[..., None], b, np.nan)
    m = med(b)
    s = 1.4826 * med(np.abs(b - m[..., None]))
    for g in (m, s):
        g[~np.isfinite(g)] = np.nanmedian(g)
    yi = np.clip((np.arange(height) - (n - 1) / 2) / n, 0, ny - 1)
    xi = np.clip((np.arange(width) - (n - 1) / 2) / n, 0, nx - 1)
    out = []
    for g in (m, s):
        y0 = np.maximum(np.minimum(yi.astype(int), ny - 2), 0)
        x0 = np.maximum(np.minimum(xi.astype(int), nx - 2), 0)
        y1 = np.minimum(y0 + 1, ny - 1)
        x1 = np.minimum(x0 + 1, nx - 1)
        fy = (yi - y0)[:, None]
        fx = (xi - x0)[None]
        out.append(
            (
                g[y0][:, x0] * (1 - fy) * (1 - fx)
                + g[y1][:, x0] * fy * (1 - fx)
                + g[y0][:, x1] * (1 - fy) * fx
                + g[y1][:, x1] * fy * fx
            ).astype(np.float32)
        )
    return out


class Grid:
    """Frames, nominal places and the rotated grid. old_box is (lo, hi), (frame, 2) arcsec about each frame center."""

    def __init__(self, frames, nom, ell, *, old_box, tiles=None, gaia=None, half=None):
        self.frames = frames
        self.NF = len(frames)
        self.ell = np.asarray(ell, float)
        self.TH = float(np.radians(np.median(self.ell[:, 2])))
        self.ROT = np.array([[np.cos(self.TH), np.sin(self.TH)], [-np.sin(self.TH), np.cos(self.TH)]])
        self.NOM = np.asarray(nom, float)
        self.T = np.array([m["t"] for m in frames])
        self.CEN = np.array([m["center"] for m in frames])
        self.C0 = self.NOM.mean(0)
        self.FILT = np.array([m["filtercode"] for m in frames])
        self.COLOR = np.where(self.FILT == "zg", 10 ** (0.4 * GR), 1.0)
        self.SEEP = np.array([float(m["seeing"]) / SCALE for m in frames])
        self.NIGHT = np.array([m["filefracday"][:8] for m in frames])
        self.NIGHTS = sorted(set(self.NIGHT))
        self.MEMBERS = [np.nonzero(self.NIGHT == n)[0] for n in self.NIGHTS]
        if half is None:
            half = (int(np.ceil((self.ell[:, 0].max() + 45) / SCALE)), int(np.ceil(610 / SCALE)))
        hx, hy = half
        self.NX, self.NY = 2 * hx + 1, 2 * hy + 1
        self.CG = np.array([self.gxy(c) for c in self.NOM])
        self.ORG = np.floor(self.CG).astype(int) - [hx, hy]
        # The reference rule reads the frame centers, not the grid, so each frame keeps its reference set.
        c = self.CEN.mean(0)
        self.CG_OLD = np.array([tangent(x, c) / SCALE for x in self.CEN])
        self.LO, self.HI = old_box
        self.TILES = tiles
        self.gaia = np.empty((0, 3)) if gaia is None else np.asarray(gaia)

    def gxy(self, radec):
        return tangent(radec, self.C0) @ self.ROT.T / SCALE

    def sky_of_global(self, xy):
        return sky_of_offsets(self.C0, np.asarray(xy) @ self.ROT * SCALE)

    def base(self, k=0.0):
        """Grid px of each frame's nominal place, the family translated k * STEP arcsec across the strip."""
        return (self.CG - self.ORG).astype(np.float32) + np.array([0.0, k * STEP / SCALE], np.float32)

    def refs_of(self, i):
        d = np.linalg.norm(self.CG_OLD - self.CG_OLD[i], axis=1)
        c = [j for j in range(self.NF) if abs(self.T[j] - self.T[i]) > 1.5 and d[j] < 800]
        return sorted(c, key=lambda j: (self.FILT[j] != self.FILT[i], d[j], j))[:20]

    def old_box_grid(self, j):
        """Grid px corners of the earlier blank box of frame j (its bounding rectangle on the earlier axes)."""
        a, b = self.LO[j] - PADA, self.HI[j] + PADA
        corners = np.array([[a[0], a[1]], [b[0], a[1]], [b[0], b[1]], [a[0], b[1]]])
        return self.gxy(sky_of_offsets(self.CEN[j], corners)) - self.ORG[j]

    def region_mask(self, j, rel_j):
        """The 3 sigma region of frame j (family places and the ellipse, 8 arcsec pad) less the earlier blank box."""
        ny, nx = self.NY, self.NX
        pos = rel_j + (self.CG[j] - self.ORG[j]).astype(np.float32)
        m = np.zeros((ny, nx), bool)
        ix, iy = np.floor(pos[:, 0]).astype(int), np.floor(pos[:, 1]).astype(int)
        for dx in (0, 1):
            for dy in (0, 1):
                m[np.clip(iy + dy, 0, ny - 1), np.clip(ix + dx, 0, nx - 1)] = True
        r = int(np.ceil(PADA / SCALE))
        yy, xx = np.mgrid[-r : r + 1, -r : r + 1]
        ys, xs = np.nonzero(m)
        y0, y1 = max(ys.min() - r - 1, 0), min(ys.max() + r + 2, ny)
        x0, x1 = max(xs.min() - r - 1, 0), min(xs.max() + r + 2, nx)
        m[y0:y1, x0:x1] = binary_dilation(m[y0:y1, x0:x1], structure=xx * xx + yy * yy <= r * r)
        yy, xx = np.mgrid[0:ny, 0:nx]
        qx = (xx + self.ORG[j, 0] - self.CG[j, 0]) * SCALE
        qy = (yy + self.ORG[j, 1] - self.CG[j, 1]) * SCALE
        a = np.radians(self.ell[j, 2]) - self.TH
        u, v = qx * np.cos(a) + qy * np.sin(a), -qx * np.sin(a) + qy * np.cos(a)
        m |= (np.abs(u) <= self.ell[j, 0] + PADA) & (np.abs(v) <= self.ell[j, 1] + PADA)
        box = self.old_box_grid(j)
        x0, y0 = np.clip(np.floor(box.min(0)).astype(int), 0, [nx, ny])
        x1, y1 = np.clip(np.ceil(box.max(0)).astype(int) + 1, 0, [nx, ny])
        if x1 > x0 and y1 > y0:
            by, bx = np.mgrid[y0:y1, x0:x1]
            inside = Polygon(box).contains_points(np.stack([bx.ravel(), by.ravel()], 1))
            m[y0:y1, x0:x1] &= ~inside.reshape(bx.shape)
        return m

    def star_mask(self):
        g = self.gaia
        xy = self.gxy(g[:, :2]) if len(g) else np.empty((0, 2))
        lo = self.ORG.min(0)
        hi = self.ORG.max(0) + [self.NX, self.NY]
        stars = np.zeros((hi[1] - lo[1], hi[0] - lo[0]), bool)
        for (x, y), m in zip(xy, g[:, 2], strict=True):
            r = (30 if m < 11 else 15 if m < 13 else 9 if m < 15 else 6 if m < 17 else 4) / SCALE
            ix, iy, k = int(round(x)) - lo[0], int(round(y)) - lo[1], int(r) + 1
            if -k < ix < stars.shape[1] + k and -k < iy < stars.shape[0] + k:
                x0, x1 = max(0, ix - k), min(stars.shape[1], ix + k + 1)
                y0, y1 = max(0, iy - k), min(stars.shape[0], iy + k + 1)
                yy, xx = np.mgrid[y0:y1, x0:x1]
                stars[y0:y1, x0:x1] |= (xx + lo[0] - x) ** 2 + (yy + lo[1] - y) ** 2 <= r * r
        return stars, lo

    def tile_map(self, j, shape, wcs):
        """Grid window of a tile and the raw pixel coordinates of its grid pixels (nodes every 25 px)."""
        h, w = shape
        xs, ys = np.linspace(0, w - 1, 9), np.linspace(0, h - 1, 9)
        edge = np.concatenate(
            [
                np.stack([xs, 0 * xs], 1),
                np.stack([xs, 0 * xs + h - 1], 1),
                np.stack([0 * ys, ys], 1),
                np.stack([0 * ys + w - 1, ys], 1),
            ]
        )
        q = self.gxy(wcs.all_pix2world(edge, 0)) - self.ORG[j]
        x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 2, 0)
        x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 3, [self.NX, self.NY])
        if x1 <= x0 or y1 <= y0:
            return None
        xn = np.arange(x0 // 25 * 25, x1 + 25, 25)
        yn = np.arange(y0 // 25 * 25, y1 + 25, 25)
        xx, yy = np.meshgrid(xn + self.ORG[j, 0], yn + self.ORG[j, 1])
        s = self.sky_of_global(np.stack([xx, yy], -1)).reshape(-1, 2)
        px, py = wcs.all_world2pix(s[:, 0], s[:, 1], 0)
        gy, gx = np.meshgrid((np.arange(y0, y1) - yn[0]) / 25.0, (np.arange(x0, x1) - xn[0]) / 25.0, indexing="ij")
        coords = [map_coordinates(c.reshape(xx.shape), [gy, gx], order=1).astype(np.float32) for c in (py, px)]
        return (slice(y0, y1), slice(x0, x1)), coords

    def stamp_into(self, raw, wcs, zp, j, adds, psf):
        """Add one PSF source per row (ra, dec, r mag) of adds to the raw pixels of frame j."""
        if not len(adds):
            return
        px, py = wcs.all_world2pix(adds[:, 0], adds[:, 1], 0, quiet=True)
        mags = adds[:, 2] + (GR if self.FILT[j] == "zg" else 0.0)
        for x, y, mag in zip(px, py, mags, strict=True):
            if not (np.isfinite(x) and -11 < x < raw.shape[1] + 11 and -11 < y < raw.shape[0] + 11):
                continue
            ix, iy, h = int(round(float(x))), int(round(float(y))), 11
            x0, x1 = max(0, ix - h), min(raw.shape[1], ix + h + 1)
            y0, y1 = max(0, iy - h), min(raw.shape[0], iy + h + 1)
            if x0 >= x1 or y0 >= y1:
                continue
            yy, xx = np.mgrid[y0:y1, x0:x1]
            stamp = map_coordinates(psf[j], [yy - y + 10, xx - x + 10], order=3, mode="constant", cval=0.0)
            raw[y0:y1, x0:x1] += 10 ** (-0.4 * (mag - zp)) * stamp


class Route:
    """The images of one pass. mask (frame, ny, nx): True pixels are NaN before background, reference and filter."""

    def __init__(self, grid, rel):
        self.grid = grid
        self.stars, self.slo = grid.star_mask()
        self.mask = np.zeros((grid.NF, grid.NY, grid.NX), bool)
        with ThreadPoolExecutor(workers()) as ex:
            masks = ex.map(lambda j: grid.region_mask(j, np.asarray(rel[:, j])), range(grid.NF))
            for j, m in enumerate(masks):
                self.mask[j] = m

    def stars_of(self, j):
        ox, oy = self.grid.ORG[j] - self.slo
        return self.stars[oy : oy + self.grid.NY, ox : ox + self.grid.NX]

    def resample(self, j, adds=None, psf=None):
        g = self.grid
        out = np.full((g.NY, g.NX), np.nan, np.float32)
        for path in g.TILES[j]:
            raw, wcs, zp = load_tile(path)
            if adds is not None:
                g.stamp_into(raw, wcs, zp, j, adds, psf)
            got = g.tile_map(j, raw.shape, wcs)
            if got is None:
                continue
            win, coords = got
            ok = np.isfinite(raw)
            v = map_coordinates(np.where(ok, raw, 0), coords, order=1, cval=0)
            w = map_coordinates(ok.astype(np.float32), coords, order=1, cval=0)
            a = np.where(w > 0.99, v, np.nan).astype(np.float32) * np.float32(10 ** (-0.4 * (zp - 25)))
            sub = out[win]
            np.copyto(sub, a, where=np.isnan(sub))
        have = np.isfinite(out)  # pixels with data before any mask: geometry only
        out[self.mask[j]] = np.nan
        bg, _ = box_stat(np.where(self.stars_of(j), np.nan, out))
        return out - bg, have

    def filtered(self, images, i):
        g = self.grid
        ny, nx = g.NY, g.NX
        js = g.refs_of(i)
        stack = np.full((max(len(js), 1), ny, nx), np.nan, np.float32)
        for n, j in enumerate(js):
            dx, dy = g.ORG[j] - g.ORG[i]
            x0, x1, y0, y1 = max(0, dx), min(nx, nx + dx), max(0, dy), min(ny, ny + dy)
            if x0 < x1 and y0 < y1:
                stack[n, y0:y1, x0:x1] = images[j][y0 - dy : y1 - dy, x0 - dx : x1 - dx]
        stack.sort(0)
        c = np.isfinite(stack).sum(0)
        lo = np.take_along_axis(stack, (np.maximum(c - 1, 0) // 2)[None], 0)[0]
        hi = np.take_along_axis(stack, np.minimum(c // 2, len(stack) - 1)[None], 0)[0]
        del stack
        r = images[i] - np.where(c >= 3, 0.5 * (lo + hi), 0.0).astype(np.float32)
        r[self.stars_of(i)] = np.nan
        b, _ = box_stat(r)
        r = r - b
        m = np.isfinite(r)
        sig = g.SEEP[i] / 2.3548
        x = np.arange(-6, 7)
        k = np.exp(-0.5 * (x / sig) ** 2)
        k = (k / k.sum()).astype(np.float32)
        k2 = k * k

        def conv(a, q):
            return convolve1d(convolve1d(a, q, 0, mode="constant"), q, 1, mode="constant")

        num = conv(np.where(m, r, 0).astype(np.float32), k)
        den = conv(m.astype(np.float32), k2)
        full = float(k2.sum()) ** 2
        f = np.where(den > 0.5 * full, num / np.maximum(den, 1e-12), np.nan)
        _, s = box_stat(np.where(den > 0.9 * full, f, np.nan))
        var = s * s * full / np.maximum(den, 1e-12)
        good = np.isfinite(f) & np.isfinite(var) & (var > 0)
        w = np.where(good, 1 / np.where(good, var, 1), 0) / (g.COLOR[i] ** 2)
        fw = np.where(good, f, 0) * g.COLOR[i] * w
        return fw.astype(np.float32), w.astype(np.float32)

    def process(self, adds=None, psf=None, note=print):
        """(fw, w, finite pixels as packed bits, median weight) of every frame. adds: frame -> rows (ra, dec, mag)."""
        g = self.grid
        images = np.empty((g.NF, g.NY, g.NX), np.float32)
        have = np.empty((g.NF, (g.NY * g.NX + 7) // 8), np.uint8)

        def one(i):
            images[i], h = self.resample(i, None if adds is None else adds[i], psf)
            have[i] = np.packbits(h)

        with ThreadPoolExecutor(workers()) as ex:
            list(ex.map(one, range(g.NF)))
        note("resampled")
        self.mask = None  # not read after resampling
        fw = np.empty((g.NF, g.NY, g.NX), np.float32)
        w = np.empty((g.NF, g.NY, g.NX), np.float32)

        def two(i):
            fw[i], w[i] = self.filtered(images, i)

        with ThreadPoolExecutor(workers()) as ex:
            list(ex.map(two, range(g.NF)))
        note("filtered")
        images = None  # frees the frame stack before the pass is read
        wbar = np.array([np.median(w[i][w[i] > 0]) if (w[i] > 0).any() else 0 for i in range(g.NF)])
        return fw, w, have, wbar


def require_weight(wbar):
    """Refuse frames without one usable pixel: the weight bar of every track would be 0 and each would pass it."""
    if not float(np.sum(wbar)) > 0.0:
        raise ValueError("no frame holds a usable pixel, so no track was read")


def scores(grid, maps, rel, k=0.0, tracks=None, cols=None, chunk=65536):
    """Statistic of every track (or of tracks) of the family translated k steps across the strip; -inf under 0.8 weight.

    cols permutes the frames of the family places (the night null). The untranslated region is refused unless tracks
    names what is read.
    """
    fw, w, _, wbar = maps
    if k == 0.0 and tracks is None:
        raise ValueError("zero offset over the region is read only by naming its tracks")
    require_weight(wbar)
    idx = np.arange(len(rel)) if tracks is None else np.asarray(tracks)
    cols = np.arange(grid.NF) if cols is None else cols
    base = grid.base(k)

    def one(a):
        ids = idx[a : a + chunk]
        block = rel[ids[0] : ids[-1] + 1] if ids[-1] - ids[0] + 1 == len(ids) else rel[ids]
        block = np.ascontiguousarray(block, np.float32)
        s = np.zeros(len(ids))
        t = np.zeros(len(ids))
        for i in range(grid.NF):
            accumulate(fw[i], w[i], block[:, cols[i]], base[i, 0], base[i, 1], s, t)
        return np.where(t >= 0.8 * wbar.sum(), s / np.sqrt(np.maximum(t, 1e-30)), -np.inf).astype(np.float32)

    with ThreadPoolExecutor(workers()) as ex:
        return np.concatenate(list(ex.map(one, range(0, len(idx), chunk))))


def veto_scores(grid, maps, rel, k, named, cols=None, chunk=65536, *, armed):
    """Statistic of every track of translate k with the samples within VETO arcsec of any track in named dropped.

    The dropped samples stay at the named track's own place in each frame when cols permutes the family. The
    untranslated region is refused unless armed.
    """
    if k == 0.0 and not armed:
        raise ValueError("zero offset over the region is read only when armed")
    cols = np.arange(grid.NF) if cols is None else cols
    fw, w, _, wbar = maps
    require_weight(wbar)
    base = grid.base(k)
    r2 = np.float32((VETO / SCALE) ** 2)

    def one(a):
        block = np.ascontiguousarray(rel[a : a + chunk], np.float32)
        s = np.zeros(len(block))
        t = np.zeros(len(block))
        for i in range(grid.NF):
            own = np.ascontiguousarray(rel[named, i] + base[i], np.float32)
            accumulate_veto(fw[i], w[i], block[:, cols[i]], base[i, 0], base[i, 1], own, r2, s, t)
        return np.where(t >= 0.8 * wbar.sum(), s / np.sqrt(np.maximum(t, 1e-30)), -np.inf).astype(np.float32)

    with ThreadPoolExecutor(workers()) as ex:
        return np.concatenate(list(ex.map(one, range(0, len(rel), chunk))))


def night_perms(grid, seed, n=200):
    """Frame permutations that move whole nights: frame i takes the family places of a frame of another night."""
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n):
        pi = rng.permutation(len(grid.NIGHTS))
        idx = np.arange(grid.NF)
        for k, m in enumerate(grid.MEMBERS):
            src = grid.MEMBERS[pi[k]]
            idx[m] = src[np.arange(len(m)) % len(src)]
        out.append(idx)
    return out


def samples_of(grid, maps, pos):
    """(f w, w) per frame of one track at positions pos (frame, 2) in frame grid px."""
    fw, w, _, _ = maps
    a = np.zeros(grid.NF)
    b = np.zeros(grid.NF)
    for i in range(grid.NF):
        x, y = pos[i]
        if not (0 <= x < grid.NX - 1 and 0 <= y < grid.NY - 1):
            continue
        ix, iy = int(x), int(y)
        fx, fy = x - ix, y - iy

        def bil(g, ix=ix, iy=iy, fx=fx, fy=fy):
            return (g[iy, ix] * (1 - fx) + g[iy, ix + 1] * fx) * (1 - fy) + (
                g[iy + 1, ix] * (1 - fx) + g[iy + 1, ix + 1] * fx
            ) * fy

        a[i], b[i] = bil(fw[i]), bil(w[i])
    return a, b


def vet(grid, maps, pos, drop=None):
    """The vetting lines of rules.md for one track. drop: frames removed by the veto."""
    have = maps[2]
    a, b = samples_of(grid, maps, pos)
    ok = (a * a <= 25 * b) & (b > 0)
    if drop is not None:
        ok &= ~drop
    a = np.where(ok, a, 0)
    b = np.where(ok, b, 0)

    def score(m):
        return float(a[m].sum() / np.sqrt(b[m].sum())) if b[m].sum() > 0 else None

    big = np.argsort(a)[::-1]
    keep = np.ones(grid.NF, bool)
    keep[big[:2]] = False
    night_sum = np.array([a[m].sum() for m in grid.MEMBERS])
    sampled = np.array([b[m].sum() > 0 for m in grid.MEMBERS])
    top = int(np.argmax(np.where(sampled, night_sum, -np.inf)))
    stars = grid.gxy(grid.gaia[:, :2]) if len(grid.gaia) else np.empty((0, 2))
    hits = []
    for i in big[:5]:
        if not len(stars):
            break
        d = np.linalg.norm(stars - (pos[i] + grid.ORG[i]), axis=1) * SCALE
        if d.min() <= 2:
            hits.append({"frame": int(i), "G": float(grid.gaia[d.argmin(), 2]), "arcsec": float(d.min())})
    few = np.zeros(grid.NF, bool)
    for i in np.nonzero(b > 0)[0]:
        q = np.rint(pos[i]).astype(int)
        c = 0
        for j in grid.refs_of(i):
            x, y = q - (grid.ORG[j] - grid.ORG[i])
            if 0 <= x < grid.NX and 0 <= y < grid.NY:
                n = y * grid.NX + x
                c += int(have[j, n >> 3] >> (7 - (n & 7)) & 1)
        few[i] = c < 3
    used = b > 0
    cut = np.median(grid.T[used])
    return {
        "frames_used": int(used.sum()),
        "score": score(np.ones(grid.NF, bool)),
        "without_two_largest_frames": score(keep),
        "largest_night": str(grid.NIGHTS[top]),
        "without_largest_night": score(grid.NIGHT != grid.NIGHTS[top]),
        "first_half_by_date": score(grid.T < cut),
        "second_half_by_date": score(grid.T >= cut),
        "g_only": score(grid.FILT == "zg"),
        "r_only": score(grid.FILT == "zr"),
        "share_of_weighted_sum_under_3_references": float(a[few].sum() / a.sum()) if a.sum() else None,
        "nights_positive": int(((night_sum > 0) & sampled).sum()),
        "nights_sampled": int(sampled.sum()),
        "gaia_within_2arcsec_in_five_largest_frames": hits,
    }


def passes(v, threshold):
    """The vetting verdict of rules.md."""
    required = ("without_two_largest_frames", "without_largest_night")
    positive = ("first_half_by_date", "second_half_by_date", "g_only", "r_only")
    return bool(
        all(v[k] is not None and v[k] > threshold for k in required)
        and all(v[k] is not None and v[k] > 0 for k in positive)
        and not v["gaia_within_2arcsec_in_five_largest_frames"]
        and v["share_of_weighted_sum_under_3_references"] <= 0.6
    )


def analyze(grid, maps, rel, k, v, threshold, nullmax, *, armed, named=None, limit=LIMIT):
    """The analysis of one translate: maximum, veto of the named track, distinct places above the bar and vetting.

    v holds the statistics of translate k; named is the track whose source is set aside (the maximum when None).
    """
    base = grid.base(k)
    j = int(np.argmax(v))
    out = {
        "translate": k,
        "maximum": float(v[j]),
        "track": j,
        "above_threshold": bool(v[j] > threshold),
        "above_night_nulls": bool(v[j] > nullmax),
        "vetting": vet(grid, maps, rel[j] + base),
    }
    out["vetting_passed"] = passes(out["vetting"], threshold)
    name = j if named is None else named
    taken = [name]
    out["set_aside_track"] = name
    out["places_after_veto"] = []
    while True:
        vv = veto_scores(grid, maps, rel, k, taken, armed=armed)
        i = int(np.argmax(vv))
        if len(taken) == 1:
            out["tracks_above_after_first_veto"] = int((vv > threshold).sum())
        if len(out["places_after_veto"]) >= limit or not vv[i] > threshold:
            break
        near = np.zeros(grid.NF, bool)
        for n in taken:
            near |= np.linalg.norm(rel[i] - rel[n], axis=1) * SCALE < VETO
        w = vet(grid, maps, rel[i] + base, drop=near)
        out["places_after_veto"].append(
            {
                "track": i,
                "value": float(vv[i]),
                "above_night_nulls": bool(vv[i] > nullmax),
                "frames_dropped_by_veto": int(near.sum()),
                "vetting": w,
                "vetting_passed": passes(w, threshold),
            }
        )
        taken.append(i)
    out["largest_left"] = float(vv.max())
    return out
