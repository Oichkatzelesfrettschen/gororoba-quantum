"""Translate one motion over a full detector, replay the catalog veto and predict stellar stamps."""

import csv
import gzip
import json
import sys
from pathlib import Path

import numpy as np
from astropy.io import fits
from scipy.ndimage import gaussian_filter, maximum_filter
from scipy.spatial import cKDTree
from sky import HERE, horizons, search, verify

import parallel
from tess import blind_search as blind
from tess.detector_controls import encounters, phase_model, profiles, sign_maxima
from tess.ffi_field import frame_wcs

NAMES = (
    "84922",
    "19521",
    "143991",
    "757460",
    "1998WS31",
    "2004TE282",
    "2004TX357",
    "2010VE253",
    "2010WD81",
    "2018RW137",
)


def catalog(root, field):
    t = np.load(field / "binned/time.npy")
    w = frame_wcs(fits.Header.fromstring((field / "binned/wcs.txt").read_text()))
    paths = []
    for name in NAMES:
        times, ra, dec = horizons(root / f"track-{name}.json")
        if times[0] > t[0] or times[-1] < t[-1] or np.diff(times).max() > 0.126:
            raise ValueError("incomplete catalog")
        paths.append(w.all_world2pix(np.interp(t, times, ra), np.interp(t, times, dec), 1))
    return t, w, np.asarray(paths).transpose(0, 2, 1)


def peaks(mode):
    source = HERE.parent / "blind-s19-ccd" / f"peaks-{mode}.tsv.gz"
    with gzip.open(source, "rt") as stream:
        rows = [row for row in csv.DictReader(stream, delimiter="\t") if row["statistic"] == "robust"]
    if len({r["core"] for r in rows}) != 64:
        raise ValueError("missing detector core")
    return rows


def screen(t, w, tracks, field):
    mid = (t[0] + t[-1]) / 2
    xyz = search.tess_positions(field / "stage2", 19, np.r_[t, mid])
    high = max(float(r["value"]) for r in peaks("reverse"))
    selected = [r for r in peaks("forward") if float(r["value"]) > high]
    hits = []
    for row in selected:
        col, y, dist, ve, vn = [float(row[k]) for k in ("column", "row", "delta_au", "v_east_au_day", "v_north_au_day")]
        a, d = np.deg2rad(w.all_pix2world([[col, y]], 1)[0])
        n = np.array([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)])
        e, b = blind.tangent_basis(n)
        sky = blind.apparent_radec(t, xyz[:-1], mid, xyz[-1], n, dist, ve * e + vn * b)
        p = w.all_world2pix(sky, 1)
        mask = encounters(t, p, t, tracks)
        hits.append(
            dict(
                column=col,
                row=y,
                score=float(row["value"]),
                veto=bool(mask.any()),
                bins={name: int(m.sum()) for name, m in zip(NAMES, mask, strict=True) if m.any()},
            )
        )
    positive = encounters(t, tracks[0], t, tracks)
    displaced = encounters(t, tracks[0] + [0, 10], t, tracks)
    if not positive[0].all() or displaced.any():
        raise ValueError("catalog controls disagree")
    return dict(reverse=high, above=hits, epochs=len(t), objects=len(tracks))


def images(field):
    f, s = [np.load(field / "binned" / (key + ".npy"), mmap_mode="r") for key in ("flux", "saturated")]
    if f.shape != (190, 2048, 2048) or s.shape != f.shape or s.dtype != bool:
        raise ValueError("wrong field")
    return f, s


def stars(field, epoch):
    f, s = images(field)
    image = f[epoch].astype(float)
    good = np.isfinite(image) & ~s[epoch]
    a = np.where(good, image, 0)
    yy, xx = np.nonzero((maximum_filter(a, 5) == a) & good & (a > np.quantile(a[good], 0.99)))
    gap = cKDTree(np.column_stack((yy, xx))).query(np.column_stack((yy, xx)), k=2)[0][:, 1]
    ok = (gap > 10) & (xx >= 4) & (xx < 2044) & (yy >= 4) & (yy < 2044)
    yy, xx = yy[ok], xx[ok]
    y, x = np.indices((9, 9)) - 4
    pos = (yy[:, None, None] + y, xx[:, None, None] + x)
    a = a[pos]
    ok = good[pos].all((1, 2)) & (a[:, 4, 4] > np.median(a, axis=(1, 2)))
    a, xx, yy = a[ok], xx[ok], yy[ok]
    _, phase = profiles(a)
    stable = (np.abs(phase) < 0.5).all(axis=1)
    if epoch == 95:
        left, right = stable & (xx < 1020), stable & (xx >= 1028)
    else:
        ok = stable & (xx % 64 >= 5) & (yy % 64 >= 5) & (xx % 64 < 59) & (yy % 64 < 59)
        parity = (xx // 64 + yy // 64) % 2
        left, right = ok & (parity == 0), ok & (parity == 1)
    train, test = a[left], a[right]
    light, phase = profiles(test)
    pred = phase_model(train, phase)
    dx, dy = phase.T[:, :, None, None]
    model = np.exp(-((x - dx) ** 2 + (y - dy) ** 2) / (2 * 0.8**2))
    model /= model.sum((1, 2), keepdims=True)
    loss = ((light - model) ** 2).sum((1, 2))
    empirical = ((light - pred) ** 2).sum((1, 2))
    pos = np.column_stack((xx, yy))
    local = phase_model(train, phase, positions=(pos[left], pos[right]))
    return dict(
        local=float(np.median(((light - local) ** 2).sum((1, 2)))),
        train=len(train),
        test=len(test),
        gaussian=float(np.median(loss)),
        empirical=float(np.median(empirical)),
        wins=int((empirical < loss).sum()),
    )


def star_job(job):
    return stars(*job)


def difference(job):
    field, i, j = job
    f, s = images(field)
    diff = f[j].astype(float) - f[i]
    bad = ~np.isfinite(diff) | s[i] | s[j]
    sm = gaussian_filter(np.where(bad, 0, diff), 0.8, radius=3)
    sm[maximum_filter(bad, 7, mode="constant", cval=1)] = np.nan
    return sm.astype("f4")


def chunk(job):
    path, start, end, shifts = job
    fields = np.load(path, mmap_mode="r")
    rows, cols = np.indices((end - start, 2048))
    rows += start
    valid = np.ones(rows.shape, bool)

    def read(i, delta):
        dx, dy = delta
        y, x = rows + dy, cols + dx
        val = fields[i, y.clip(0, 2047), x.clip(0, 2047)]
        valid[:] &= (x >= 0) & (y >= 0) & (x < 2048) & (y < 2048) & np.isfinite(val)
        return val.astype(float)

    arms = []
    for steps in (shifts, shifts[::-1]):
        arms.append(np.array([read(k, b) - read(k, a) for k, (a, b) in enumerate(steps.reshape(9, 2, 2))]))
    norms = [np.linalg.norm(a, axis=0) for a in arms]
    valid &= np.minimum(*norms) > 0
    if not valid.any():
        return 0, None
    return int(valid.sum()), np.array(
        [sign_maxima(a[:, valid] / scale[valid]) for a, scale in zip(arms, norms, strict=True)]
    )


def scan(field, track):
    from tempfile import TemporaryDirectory

    idx = np.rint(np.linspace(0, 189, 18)).astype(int)
    shifts = np.rint(track[idx] - track[95]).astype(int)
    with TemporaryDirectory() as folder:
        path = Path(folder) / "blocks.npy"
        blocks = parallel.ordered_map(difference, [(field, i, j) for i, j in idx.reshape(9, 2)], min_items=2)
        np.save(path, blocks)
        del blocks
        rows = parallel.ordered_map(chunk, [(path, i, i + 4, shifts) for i in range(0, 2048, 4)], min_items=2)
    maxima = np.maximum.reduce([m for _, m in rows if m is not None])
    return dict(
        support=sum(n for n, _ in rows),
        bins=idx.tolist(),
        assignments=maxima.shape[1],
        forward_reverse=maxima[:, 0].tolist(),
        at_least_as_high=(maxima >= maxima[:, :1]).sum(1).tolist(),
        joint_at_least_as_high=int((maxima.max(0) >= maxima[:, 0].max()).sum()),
    )


def run(root, field):
    verify(root, field)
    t, w, tracks = catalog(root, field)
    return dict(
        catalog=screen(t, w, tracks, field),
        stars=parallel.ordered_map(star_job, [(field, i) for i in (95, 124)], min_items=2),
        detector=scan(field, tracks[0]),
    )


if __name__ == "__main__":
    print(json.dumps(run(Path(sys.argv[1]), Path(sys.argv[2])), indent=2, allow_nan=False))
