"""Predict each 2021-25 ZTF season from the other seven, then read fixed offsets on every night."""

import csv
import hashlib
import json
import sys
from functools import cache
from pathlib import Path

import numpy as np
from astropy.coordinates import EarthLocation
from astropy.time import Time
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import blind_s19_ccd4_astrometry as a  # noqa: E402

z = a.stack
HALF = 96
AXIS = np.arange(-80, 81, 10)
Y, X = (v.ravel() + HALF for v in np.meshgrid(AXIS, AXIS))
CENTER = len(X) // 2


def orbit(omit):
    """Fit the six state coordinates using only retained seasonal positions outside the test season."""
    lines = (ROOT / "blind-s19-ccd4/astrometry/fit-orbit.txt").read_text().splitlines()
    rows = [r for r in csv.DictReader(lines[1:10], delimiter="\t") if r["season"] != omit]
    if len(rows) != 7 or len({r["season"] for r in rows}) != 7:
        raise ValueError("expected seven independent season labels")

    def col(name):
        return np.array([float(r[name]) for r in rows])

    t = col("epoch_btjd")
    site = a.seasons.observer(t)
    unit = z.unit(col("ra"), col("dec"))
    basis = np.array([z.basis(v) for v in unit])
    errors = np.column_stack([col("error_east"), col("error_north")])
    start, scale = np.median(a.sample(), 0), a.sample().std(0)

    def residual(p):
        lines = a.sky(start + scale * p, t, site)
        return (np.einsum("ij,ikj->ik", lines - unit, basis) * z.AS / errors).ravel()

    fit = least_squares(residual, np.zeros(6), method="lm", diff_step=1e-3, x_scale=1.0)
    if not fit.success or np.linalg.matrix_rank(fit.jac) != 6:
        raise ValueError("orbit fit failed")
    return start + scale * fit.x


@cache
def manifest():
    with (ROOT / "blind-s19-ccd4/astrometry/astrometry-manifest.tsv").open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    out = {r["url"]: r["sha256"] for r in rows}
    if len(rows) != len(out) or not out:
        raise ValueError("invalid exposure manifest")
    return out


def verify(store, row):
    folder, names = z.names(row)
    for name in names:
        if name != Path(name).name or folder + name not in manifest():
            raise ValueError("unlisted archive file")
        path = (store / name).resolve(strict=True)
        if path.parent != store or hashlib.sha256(path.read_bytes()).hexdigest() != manifest()[folder + name]:
            raise ValueError("archive identity mismatch")


def read_frame(task):
    verify(task[0], task[1])
    maps = z.frame_maps(task)
    if maps is None:
        raise ValueError("missing exposure")
    # Additional samples at one arcsecond measure the signed gradient around the forced position.
    y = np.r_[Y, HALF, HALF, HALF + 1, HALF - 1]
    x = np.r_[X, HALF + 1, HALF - 1, HALF, HALF]
    return np.array([v[y, x] for v in maps[:2]], float)


def score(maps):
    top, weight = maps.sum(0)
    out = np.full_like(weight, np.nan)
    return np.divide(top, np.sqrt(weight), out=out, where=weight > 0)


def maximum(nights):
    """Compare maxima only on common support. Alternating exposures share the night's reference image."""
    if not nights:
        raise ValueError("empty night series")
    values = np.array([n[0] for n in nights])
    common = np.isfinite(values).all(0)
    if not common[CENTER]:
        raise ValueError("target missing")
    common[CENTER] = False
    i = int(values[:, CENTER].argmax())
    best = float(values[i, CENTER])
    null = values[:, common].max(0)
    rank = (1 + int((null >= best).sum())) / (1 + len(null))
    halves = nights[i][1]
    return dict(
        nights=len(nights),
        controls=len(null),
        max_S=best,
        btjd=nights[i][2],
        halves=halves,
        images=nights[i][3],
        rank=rank,
        null_ge=int((null >= best).sum()),
        positive_split=len(halves) == 2 and min(halves) > 0,
        tail_resolved=len(null) >= 99,
    )


def rank_bounds(nights):
    """Bound the full-lattice rank for every completion of missing track-night scores."""
    values = np.array(nights)
    if values.ndim != 2 or values.shape[1] != len(X) or not len(values) or not np.isfinite(values[:, CENTER]).all():
        raise ValueError("invalid night matrix")
    best = float(values[:, CENTER].max())
    controls = np.delete(values, CENTER, axis=1)
    winners = (np.isfinite(controls) & (controls >= best)).any(axis=0)
    unknown = (~np.isfinite(controls)).any(axis=0)
    return dict(
        nights=len(values),
        target=best,
        known_ge=int(winners.sum()),
        unresolved=int((unknown & ~winners).sum()),
        denominator=len(X),
        best_possible=(1 + int(winners.sum())) / len(X),
        worst_possible=(1 + int((winners | unknown).sum())) / len(X),
    )


def scaled_maximum(balanced):
    """Use one permutation-invariant noise scale across all positions of a complete night."""
    normalized = []
    scales = []
    for v, halves, t, n in balanced:
        if not np.isfinite(v).all():
            raise ValueError("incomplete lattice")
        scale = max(float(np.std(v)), 1.0)
        scales.append(scale)
        normalized.append((v / scale, [x / scale for x in halves], t, n))
    result = maximum(normalized)
    result["scale_at_max"] = scales[int(np.argmax([row[0][CENTER] for row in normalized]))]
    return result


def read_year(work, year):
    rows = sorted(a.load_rows(ROOT / "blind-s19-ccd4/astrometry", year), key=lambda r: float(r["btjd"]))
    t = np.array([float(r["btjd"]) for r in rows])
    corner, _ = a.track(t)
    n0, east, north = corner
    line = a.sky(orbit(year), t, a.seasons.observer(t))
    xy = z.AS * np.column_stack([line @ east, line @ north]) / (line @ n0)[:, None]
    store = (work / "frames").resolve(strict=True)
    if store.parent != work.resolve():
        raise ValueError("unexpected frames directory")
    tasks = [(store, r, xy[i], HALF, corner, []) for i, r in enumerate(rows)]
    raw = a.parallel.ordered_map(read_frame, tasks, min_items=2)
    maps = np.stack(raw)
    site = EarthLocation.from_geodetic(-116.865, 33.3563, 1712)
    up = site.get_gcrs_posvel(Time(t + 2457000, format="jd", scale="utc"))[0].xyz.value.T
    projection = np.column_stack([up @ east, up @ north]) / (up * line).sum(1)[:, None]
    valid = (maps[:, 1, CENTER] > 0) & np.isfinite(maps[:, 0, CENTER])
    nights, data, balanced, strict = [], [], [], []
    for group in z.nights_of(rows):
        h = [k for k in group if valid[k]]
        if not h:
            continue
        halves = [float(score(maps[part])[CENTER]) for part in (h[::2], h[1::2]) if part]
        nights.append((score(maps[h])[: len(X)], halves, float(t[h].mean()), len(h)))
        # Omit a track-night if even one target exposure has no weight there.
        full = ((maps[h, 1, : len(X)] > 0) & np.isfinite(maps[h, 0, : len(X)])).all(axis=0)
        strict.append(np.where(full, nights[-1][0], np.nan))
        good = [k for k in h if (maps[k, 1, : len(X)] > 0).all() and np.isfinite(maps[k, 0, : len(X)]).all()]
        if good:
            parts = [float(score(maps[part])[CENTER]) for part in (good[::2], good[1::2]) if part]
            balanced.append((score(maps[good])[: len(X)], parts, float(t[good].mean()), len(good)))
        for band in ("zg", "zr"):
            ix = [k for k in h if rows[k]["filtercode"] == band]
            if ix:
                top, q = maps[ix, :, CENTER].sum(0)
                p = np.average(projection[ix], 0, weights=maps[ix, 1, CENTER])
                side = maps[ix, :, -4:].sum(0)
                gradient = None
                if (side[1] > 0).all():
                    f = side[0] / side[1]
                    gradient = ((f[::2] - f[1::2]) / 2).tolist()
                data.append([year, float(t[h].mean()), band, len(ix), float(top), float(q), *p.tolist(), gradient])
    return (
        nights,
        balanced,
        strict,
        data,
        dict(
            listed=len(rows), readable=sum(m is not None for m in raw), supported=int(valid.sum()), nights=len(nights)
        ),
    )


def main(work):
    nights, balanced, strict, data, counts = [], [], [], [], {}
    for year in a.YEARS:
        group, complete, matched, records, counts[year] = read_year(work, year)
        strict.extend(matched)
        balanced.extend(complete)
        nights.extend(group)
        data.extend(records)
    bands = {}
    for band in ("zg", "zr"):
        subset = [r for r in data if r[2] == band]
        q = np.array([r[5] for r in subset])
        f = np.array([r[4] for r in subset]) / q
        flux = float(np.average(f, weights=q))
        se = float(np.linalg.norm(q * (f - flux)) / q.sum())
        bands[band] = dict(
            signed_flux=flux,
            night_sandwich_se=se,
            magnitude=(22.5 + (z.G_MINUS_R if band == "zg" else 0) - 2.5 * np.log10(flux)) if flux > 0 else None,
            mean_zenith_projection=np.average([r[6:8] for r in subset], 0, weights=q).tolist(),
        )
    return dict(
        support=counts,
        maximum=maximum(nights),
        exploratory_rank_bounds=rank_bounds(strict),
        exploratory_scaled_lattice=scaled_maximum(balanced) if balanced else None,
        exploratory_full_lattice=maximum(balanced) if balanced else None,
        header_zero_points=bands,
        fields="season night_btjd band images numerator weight tan_z_east tan_z_north signed_gradient".split(),
        records=data,
    )


if __name__ == "__main__":
    print(json.dumps(main(Path(sys.argv[1])), allow_nan=False, indent=1))
