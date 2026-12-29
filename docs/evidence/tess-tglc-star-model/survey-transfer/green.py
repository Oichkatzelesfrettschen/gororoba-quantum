"""Transfer a position selected in one filter to a different exposure."""

import json
from pathlib import Path

import blind_s19_ccd4_joint_orbit as joint
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter, map_coordinates, minimum_filter, spline_filter
from scipy.optimize import minimize

import parallel

sdss = joint.d


def maps(band):
    data, wcs = sdss.frame(Path(f"{band}.fits.bz2"))
    middle, noise = sdss.robust(data[:, :300])
    sigma, count = sdss.width_of_stars(data - middle, noise)
    if count < 5 or not sigma > 0:
        raise ValueError("no stellar support")
    axis = np.arange(-8, 9)
    psf = np.exp(-(axis**2 + axis[:, None] ** 2) / (2 * sigma**2))
    with fits.open(f"ps1-{band}.fits") as hdus:
        image = hdus[1]
        h = image.header.copy()
        deep = np.empty(image.shape, float)
        for i in range(0, len(deep), 256):
            deep[i : i + 256] = sdss.z.ps1.linear(image.section[i : i + 256, :].astype(float), h)
    del image, hdus
    # Translate deprecated FITS PC names before constructing the celestial map.
    for i, j in ((1, 1), (1, 2), (2, 1), (2, 2)):
        h.rename_keyword(f"PC{i:03d}{j:03d}", f"PC{i}_{j}")
    y, x = np.mgrid[: data.shape[0], :60]
    px, py = WCS(h, fix=False).all_world2pix(*wcs.all_pix2world(x, y, 0), 0)
    # Only columns touching the SDSS edge and the convolution halo contribute.
    x0 = max(int(np.floor(px.min())) - 12, 0)
    x1 = int(np.ceil(px.max())) + 13
    kernel = np.exp(-(np.arange(-10, 11) ** 2) / (2 * 2.4**2))
    norm = ((kernel / kernel.sum()) ** 2).sum()
    cut = deep[:, x0:x1].copy()
    low, sky, high = np.nanpercentile(deep, [16, 50, 84], overwrite_input=True)
    del deep
    grain = (high - low) / 2
    full = minimum_filter(np.isfinite(cut), size=21, mode="constant", cval=0)
    cut = np.nan_to_num(cut - sky, copy=False)
    smooth = gaussian_filter(cut, 2.4, radius=10, mode="constant") / (grain * norm)
    screen = map_coordinates(smooth, [py, px - x0], order=1, cval=np.nan)
    covered = map_coordinates(full.astype(float), [py, px - x0], order=1, cval=0.0) >= 1.0 - 1e-14
    missing = int((~covered).sum())
    value = data[:, :60] - middle
    good = covered & (screen <= sdss.STATIC) & (np.abs(value) < sdss.CLIP * noise)
    unit = 10 ** (-0.4 * (sdss.MAGNITUDE[band] - 22.5))
    return (*sdss.layers((value, good, psf / psf.sum(), unit, noise, wcs, sigma)), wcs, missing)


def choose(train, test):
    good = np.isfinite(train)
    if not good.any():
        return None
    index = int(np.argmax(np.where(good, train, -np.inf)))
    score = test[index]
    return (index, float(score) if np.isfinite(score) else None)


def edge():
    spots = np.loadtxt(sdss.HERE / "blind-s19-ccd4/sdss/sdss-places.tsv", skiprows=1)
    # Bound peak memory by reading strips and retaining only the convolution halo.
    grids = parallel.ordered_map(maps, ["r", "g"], min_items=2)
    home = grids[0][2].all_world2pix(*spots[0], 0)[1]
    offsets = np.array(
        [0] + [d for d in range(-1500, 1500, 25) if 40 < home + d < grids[0][0].shape[0] - 40 and abs(d) >= 50]
    )

    def surface(k):
        top, weight, wcs, _ = grids[k]
        coords = np.vstack((spots[k], spots[2:] + (spots[k] - spots[0])))
        x, y = wcs.all_world2pix(coords, 0).T
        at = np.broadcast_arrays(y + offsets[:, None], x)
        a, q = (map_coordinates(m, at, order=1, cval=0.0) for m in (top, weight))
        return np.divide(a, np.sqrt(q), out=np.full_like(a, np.nan), where=q > 0.1 * weight.max())

    red, green = surface(0), surface(1)

    def evaluate(train, test):
        pairs = [choose(a, b) for a, b in zip(train, test, strict=True)]
        if not pairs[0] or pairs[0][1] is None:
            raise ValueError("unsupported target")
        idx, score = pairs[0]
        leaks = 0
        for a, b, pair in zip(train, test, pairs, strict=True):
            expected = None if pair is None else (pair[0], None if pair[1] is None else -pair[1])
            if choose(a, -b) != expected:
                raise ValueError("test band influences selection or fails to reverse")
            # Positive control for leakage on the same common support.
            plus, minus = choose(a + b, b), choose(a - b, -b)
            if plus and minus and plus[0] != minus[0]:
                leaks += 1
        if not leaks:
            raise ValueError("sign test misses the joint-band selector")
        null = [p[1] for p in pairs[1:] if p and p[1] is not None]
        missing = len(offsets) - 1 - len(null)
        if not null:
            raise ValueError("empty control")
        return dict(
            index=idx,
            selector=float(train[0, idx]),
            held=score,
            controls=len(null),
            missing=missing,
            largest=max(null),
            at_least=sum(v >= score for v in null),
        )

    def frozen(grid):
        scores = grid[:, 0]
        null = scores[1:][np.isfinite(scores[1:])]
        if not len(null) or not np.isfinite(scores[0]):
            raise ValueError("empty frozen test")
        return dict(
            score=float(scores[0]),
            controls=len(null),
            missing=len(offsets) - 1 - len(null),
            largest=float(null.max()),
            at_least=int((null >= scores[0]).sum()),
        )

    return dict(
        incomplete_ps1_rg=[g[3] for g in grids],
        frozen_r=frozen(red),
        frozen_g=frozen(green),
        r_to_g=evaluate(red, green),
        g_to_r=evaluate(green, red),
    )


def linear(data, test, shift):
    grid = np.asarray([shift + [east, 0] for east in (0.0, -0.23, 0.23)])
    at = grid / joint.FINE + len(joint.TICKS) // 2
    if np.any((at < 0) | (at > len(joint.TICKS) - 1)):
        return None
    coords = np.broadcast_arrays(np.arange(len(shift)), at[:, :, 1], at[:, :, 0])
    a, w = (map_coordinates(data[k][test], coords, order=1) for k in ("top", "weight"))
    if (w < 0).any() or not np.isfinite([a, w]).all():
        raise ValueError("invalid linear weights")
    ok = (w > 0).all(0)
    if not ok.any():
        return None
    score = a[:, ok].sum(1) / np.sqrt(w[:, ok].sum(1))
    return dict(common=int(ok.sum()), zero=float(score[0]), west=float(score[1]), east=float(score[2]))


def orbit(sites):
    with np.load("stamps.npz", allow_pickle=False) as f:
        names = f["name"]
        group = np.array([n.split("-")[0] for n in names])
        band = np.array([n[-1] for n in names])
        data = {k: f[k] for k in ("change", "top", "weight")}
    if len(names) != 1374 or not all(np.isfinite(v).all() for v in data.values()):
        raise ValueError("invalid stamp data")
    use = np.isin(group, sites) & (band == "r")
    change, top_grid, weight_grid = (data[k][use] for k in ("change", "top", "weight"))
    if (weight_grid < 0).any():
        raise ValueError("negative stamp information")
    masks = [group[use] == s for s in sites]
    cubic = np.stack([spline_filter(m, order=3) for m in top_grid])

    def objective(q, mixed):
        at = change @ q / joint.FINE + len(joint.TICKS) // 2
        if np.any((at < 0) | (at > len(joint.TICKS) - 1)):
            return joint.REFUSED
        coords = [np.arange(len(at)), at[:, 1], at[:, 0]]
        top = (
            joint.orbit_score.each_image(change, cubic, cubic, q, joint.FINE)[0]
            if mixed
            else map_coordinates(top_grid, coords, order=1)
        )
        weight = map_coordinates(weight_grid, coords, order=1)
        top = np.where(weight > 0, top, 0.0)
        if any(weight[m].sum() <= 0 for m in masks):
            return joint.REFUSED
        return -0.5 * sum(max(top[m].sum(), 0.0) ** 2 / weight[m].sum() for m in masks)

    def solve(mixed):
        result = minimize(
            objective, np.zeros(6), args=(mixed,), method="Powell", options={"maxiter": 200, "xtol": 1e-6, "ftol": 1e-9}
        )
        if not result.success or not np.isfinite(result.fun) or result.fun >= 0:
            raise ValueError("red fit failure")
        return result

    matched = solve(False)
    result = solve(True)
    q = result.x
    baseline = objective(np.zeros(6), False)
    matched_green = {}
    rows = {}
    subset = {
        **data,
        "change": np.concatenate((data["change"], np.broadcast_to(np.eye(2), (len(group), 2, 2))), axis=2),
    }
    for name in ("ztf", "ps1", "sdss"):
        test = (group == name) & (band == "g")
        read = joint.Images(subset, test)
        shift = data["change"][test] @ q
        matched_green[name] = linear(data, test, data["change"][test] @ matched.x)
        row = dict(linear=linear(data, test, shift), images=int(test.sum()), max_component=float(np.abs(shift).max()))
        for label, east in (("zero", 0.0), ("west", -0.23), ("east", 0.23)):
            values = read.sums(np.r_[q, east, 0.0])
            if values is None:
                row[label] = None
                continue
            a, w = values
            if not np.isfinite(values).all() or w.sum() <= 0:
                raise ValueError("invalid green information")
            row[label] = dict(
                score=None if (w < 0).any() else float(a.sum() / np.sqrt(w.sum())),
                positive=int((w > 0).sum()),
                negative=int((w < 0).sum()),
            )
        rows[name] = row
    return dict(
        matched=dict(
            gain=float(baseline - matched.fun),
            q=matched.x.tolist(),
            green=matched_green,
            gain_at_mixed=float(baseline - objective(q, False)),
        ),
        gain=float(objective(np.zeros(6), True) - result.fun),
        train=sites,
        images=int(use.sum()),
        q=q.tolist(),
        test=rows,
    )


if __name__ == "__main__":
    print(
        json.dumps(
            dict(
                sdss=edge(),
                red=parallel.ordered_map(orbit, [["ztf"], ["ztf", "ps1"], ["ztf", "ps1", "sdss"]], min_items=2),
            ),
            indent=2,
            allow_nan=False,
        )
    )
