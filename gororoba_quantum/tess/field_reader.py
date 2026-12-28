"""Read four overlapping 84-pixel Tesscut tiles and bin the common square field."""

import zipfile

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import binary_dilation

import parallel

from .paired import on_science_pixels, tile_corner
from .primitives import BLEED_DILATION_ROWS, SATURATION_LIMIT_E_S


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def reduce_bin(item):
    """Average a single three-hour bin and retain every saturated pixel."""
    times, images = item
    return times.mean(), images.mean(0), (images >= SATURATION_LIMIT_E_S).any(0)


def tile_member(archive, n, cam, ccd):
    """Name of the one member of a TESScut zip from sector N, camera CAM and CCD CCD. A cutout that crosses a CCD
    edge arrives with one member per CCD it touches."""
    names = []
    with zipfile.ZipFile(archive) as z:
        for name in z.namelist():
            with fits.open(z.open(name)) as h:
                if [h[0].header.get(k) for k in ("SECTOR", "CAMERA", "CCD")] == [n, cam, ccd]:
                    names.append(name)
    require(len(names) == 1, "invalid data or fit support")
    return names[0]


def bin_edges(t, ok, *, bin_minutes: float = 180.0):
    """Cadence bin label of each exposure at width `bin_minutes` (default 180.0 = 3 hours), from first accepted."""
    require(
        not isinstance(bin_minutes, (bool, np.bool_))
        and np.isfinite(bin_minutes)
        and 0.0 < float(bin_minutes) <= 1440.0,
        "invalid bin_minutes",
    )
    require(np.any(ok), "no accepted cadences")
    bins_per_day = 1440.0 / float(bin_minutes)
    return np.floor((t - t[ok][0]) * bins_per_day)


def read_field(
    archives,
    n,
    cam,
    ccd,
    *,
    size=140,
    row_offset=None,
    crop_origin=None,
    inject=None,
    bin_minutes: float = 180.0,
):
    """Align explicit tile archives. Return None for a crop outside the active detector.

    crop_origin=(left, bottom) places the crop at those one-based raw detector coordinates inside the tile mosaic:
    a TESScut tile lands within one pixel of its requested center, so a planned crop cannot rely on centering.
    inject(cube, t, cadences, ok) returns the exposure cube with flux added, before binning and masking.
    """
    require(type(size) is int and 11 <= size <= 168, "invalid crop size")
    require(len(archives) == 4, "expected four tiles")
    origin = []
    members = [tile_member(archive, n, cam, ccd) for archive in archives]
    for archive, member in zip(archives, members, strict=True):
        with zipfile.ZipFile(archive) as z, fits.open(z.open(member)) as h:
            origin.append(tile_corner(h[1].header))
    offsets = np.array(origin) - np.min(origin, axis=0)
    width, height = offsets.max(0) + 84
    require(max(width, height) <= 168, "disconnected tile geometry")
    require(min(width, height) >= size, "invalid data or fit support")
    x0, y0 = (width - size) // 2, (height - size) // 2
    require(row_offset is None or crop_origin is None, "row offset and crop origin are exclusive")
    if crop_origin is not None:
        require(all(type(v) is int for v in crop_origin) and len(crop_origin) == 2, "invalid crop origin")
        cx, cy = crop_origin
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
        with zipfile.ZipFile(archives[j]) as z, fits.open(z.open(members[j])) as h:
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
    edges = bin_edges(t, ok, bin_minutes=bin_minutes)
    items = []
    for i in np.unique(edges[ok]):
        g = (edges == i) & ok
        items.append((t[g], cube[g]))
    times, images, masks = zip(*parallel.ordered_map(reduce_bin, items), strict=True)
    mask = binary_dilation(np.array(masks), structure=np.ones((1, BLEED_DILATION_ROWS, 1)))
    require(np.isfinite(images).all() and not np.all(np.asarray(images) == 0, axis=0).any(), "invalid detector support")
    return dict(time=np.asarray(times), flux=np.asarray(images), mask=mask), w
