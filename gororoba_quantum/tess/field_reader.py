"""Read four overlapping 84-pixel Tesscut tiles and bin the common square field."""

import zipfile

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import binary_dilation

import parallel

from .paired import on_science_pixels, tile_corner


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def reduce_bin(item):
    """Average a single three-hour bin and retain every saturated pixel."""
    times, images = item
    return times.mean(), images.mean(0), (images >= 80000).any(0)


def bin_edges(t, ok):
    """Three-hour bin label of each exposure, counted from the first accepted one."""
    return np.floor((t - t[ok][0]) * 8)


def read_field(archives, n, cam, ccd, *, size=140, row_offset=None, crop_origin=None, inject=None):
    """Align explicit tile archives. Return None for a crop outside the active detector.

    crop_origin=(left, bottom) places the crop at those one-based raw detector coordinates inside the tile mosaic:
    a TESScut tile lands within one pixel of its requested center, so a planned crop cannot rely on centering.
    inject(cube, t, cadences, ok) returns the exposure cube with flux added, before binning and masking.
    """
    require(type(size) is int and 11 <= size <= 168, "invalid crop size")
    require(len(archives) == 4, "expected four tiles")
    origin = []
    for archive in archives:
        with zipfile.ZipFile(archive) as z, fits.open(z.open(z.namelist()[0])) as h:
            require(
                [h[0].header[k] for k in ("SECTOR", "CAMERA", "CCD")] == [n, cam, ccd], "invalid data or fit support"
            )
            origin.append(tile_corner(h[1].header))
    offsets = np.array(origin) - np.min(origin, axis=0)
    width, height = offsets.max(0) + 84
    require(max(width, height) <= 168, "disconnected tile geometry")
    require(min(width, height) >= size, "invalid data or fit support")
    x0, y0 = (width - size) // 2, (height - size) // 2
    require(row_offset is None or crop_origin is None, "row offset and crop origin are exclusive")
    if crop_origin is not None:
        cx, cy = (int(v) for v in crop_origin)
        x0, y0 = cx - int(np.min(origin, axis=0)[0]), cy - int(np.min(origin, axis=0)[1])
        require(0 <= x0 <= width - size and 0 <= y0 <= height - size, "crop origin outside the tiles")
    if row_offset is not None:
        require(type(row_offset) is int and 0 <= row_offset <= height - size, "invalid row offset")
        y0 = row_offset
    bottom = np.min(origin, axis=0)[1] + y0
    left = np.min(origin, axis=0)[0] + x0
    if not on_science_pixels(int(left), int(bottom), size):
        return None
    cover = np.zeros((height, width), bool)
    for j, (x, y) in enumerate(offsets):
        with zipfile.ZipFile(archives[j]) as z, fits.open(z.open(z.namelist()[0])) as h:
            d = h[1].data
            if j == 0:
                w = WCS(h[2].header)
                w.wcs.crpix += [x - x0, y - y0]
                t = d["TIME"].copy()
                quality = d["QUALITY"].copy()
                cad = d["CADENCENO"].copy()
                cube = np.full((len(t), height, width), np.nan, np.float32)
            require(
                np.array_equal(t, d["TIME"], equal_nan=True)
                and np.array_equal(quality, d["QUALITY"])
                and np.array_equal(cad, d["CADENCENO"]),
                "invalid data or fit support",
            )
            tile = cube[:, y : y + 84, x : x + 84]
            mask = cover[y : y + 84, x : x + 84]
            require(np.array_equal(tile[:, mask], d["FLUX"][:, mask], equal_nan=True), "invalid tile alignment")
            tile[:] = d["FLUX"]
            mask[:] = True
    require(cover[y0 : y0 + size, x0 : x0 + size].all() and w.has_celestial, "invalid data or fit support")
    cube = cube[:, y0 : y0 + size, x0 : x0 + size]
    ok = (quality == 0) & np.isfinite(t)
    require(ok.any(), "no accepted cadences")
    median = np.nanmedian(cube[ok])
    require(median > 0, "nonpositive flux median")
    if inject is not None:
        injected = inject(cube, t, cad, ok)
        require(injected.shape == cube.shape, "injection changed the cube geometry")
        cube = injected
    edges = bin_edges(t, ok)
    items = []
    for i in np.unique(edges[ok]):
        g = (edges == i) & ok
        items.append((t[g], cube[g]))
    times, images, masks = zip(*parallel.ordered_map(reduce_bin, items), strict=True)
    mask = binary_dilation(np.array(masks), structure=np.ones((1, 15, 1)))
    require(np.isfinite(images).all() and not np.all(np.asarray(images) == 0, axis=0).any(), "invalid detector support")
    return dict(time=np.asarray(times), flux=np.asarray(images), mask=mask), w
