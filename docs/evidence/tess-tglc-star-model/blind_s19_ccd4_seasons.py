"""Other seasons of ZTF on the orbit of the CCD 4 body: does the source of 2019 and 2020 stand where its orbit puts it?

    blind_s19_ccd4_seasons.py orbits  WORK BINNED   # samples bound orbits of the retained 2019-2020 maps
    blind_s19_ccd4_seasons.py frames  WORK          # lists the images that hold the predicted place; fetches no pixel
    blind_s19_ccd4_seasons.py fetch   WORK
    blind_s19_ccd4_seasons.py prepare WORK [--inject R]
    blind_s19_ccd4_seasons.py search  WORK [--inject R] [--unblind]
    blind_s19_ccd4_seasons.py refine  WORK          # after the opening: one orbit fitted to all three seasons

The search has no free parameter beyond the orbit: each trial is one orbit of the sample, carried to both seasons. A
null cell is the whole sample moved by one constant vector on the sky, so it meets the same images with the same trials.
Predictions: PREDICTIONS-blind-s19-ccd4-seasons.md.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import io
import math
import sys
import urllib.parse
from pathlib import Path

import astropy.units as u
import numpy as np
from astropy.coordinates import get_body_barycentric
from astropy.time import Time
from scipy.ndimage import map_coordinates

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import blind_s19_ccd3_ztf_stack as stack  # noqa: E402

import parallel  # noqa: E402
import qrng_seeds  # noqa: E402

T0 = stack.T0
GM = stack.GM * 1.0013418  # the Sun and its planets, about the barycenter
LIGHT = 173.1446327  # au/day
ORBITS = HERE / "blind-s19-ccd4" / "seasons" / "orbits.tsv.gz"
SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-26T190001Z.json"
SAMPLER, BODIES_AT, REFINER = 2, 3, 5
SEASONS = {"before": (T0 - 520.0, T0 - 225.0), "after": (T0 + 225.0, T0 + 520.0)}
KEPT = 2000
STEP, CELLS, MARGIN = 48.0, 4, 14
CLEAR = 10.0
MAGNITUDES = (22.0, 22.4)
SPREAD = 1.14  # standard deviation of S over the null offsets of the 2019-2020 maps


def seed(index):
    return qrng_seeds.resolve(f"{SEED}#{index}", ROOT)[0]


def sun(times):
    t = Time(np.asarray(times) + 2457000.0, format="jd", scale="utc")
    return get_body_barycentric("sun", t).xyz.to_value(u.au).T


def observer(times):
    """Barycentric place of Palomar, au."""
    return stack.palomar(times) + sun(times)


def stumpff(q):
    q = np.asarray(q, float)
    small, safe = q < 1e-6, np.maximum(q, 1e-6)
    root = np.sqrt(safe)
    c = np.where(small, 0.5 - q / 24, (1 - np.cos(root)) / safe)
    return c, np.where(small, 1 / 6 - q / 120, (root - np.sin(root)) / root**3)


def bracketed(r, k, radial, alpha, dt):
    """The universal variables at times within half a period, by bisection of all of them at once.

    The equation rises everywhere, so each time has one root, and within half a period it lies within one turn."""
    low, high = (np.full(dt.shape, sign * 2 * math.pi / math.sqrt(alpha)) for sign in (-1, 1))
    for _ in range(64):
        x = (low + high) / 2
        c, s = stumpff(alpha * x * x)
        under = r * radial / k * x * x * c + (1 - alpha * r) * x**3 * s + r * x < k * dt
        low, high = np.where(under, x, low), np.where(under, high, x)
    return (low + high) / 2


def kepler(place, velocity, dt):
    """Places of a bound orbit after dt days, by universal variables; to 1e-6 of its size within a billion periods."""
    r, k = np.linalg.norm(place), math.sqrt(GM)
    radial, alpha = place @ velocity / r, 2 / r - velocity @ velocity / GM
    if not 0 < alpha < math.inf:
        raise ValueError("the orbit is not bound")
    # Whole periods are taken off, since over many of them the two large terms of the last line cancel.
    dt, period, size = np.asarray(dt, float), 2 * math.pi / (k * alpha**1.5), alpha**-0.5
    dt = dt - period * np.round(dt / period)
    x = k * alpha * dt
    for _ in range(60):
        c, s = stumpff(alpha * x * x)
        f = r * radial / k * x * x * c + (1 - alpha * r) * x**3 * s + r * x - k * dt
        slope = r * radial / k * x * (1 - alpha * x * x * s) + (1 - alpha * r) * x * x * c + r
        x = x - f / slope
        if np.abs(f / slope).max(initial=0.0) < 1e-10 * size:
            break
    else:
        x = bracketed(r, k, radial, alpha, dt)
    c, s = stumpff(alpha * x * x)
    return (1 - x * x * c / r)[:, None] * place + (dt - x**3 * s / k)[:, None] * velocity


def sky(state, times, site):
    """Unit vectors from the site to the body, with the light's travel time."""
    dt = np.asarray(times) - T0
    line = kepler(state[:3], state[3:], dt) - site
    line = kepler(state[:3], state[3:], dt - np.linalg.norm(line, axis=1) / LIGHT) - site
    return line / np.linalg.norm(line, axis=1)[:, None]


def state_of(geo, p):
    """Barycentric state at T0 of (x, y, v_east, v_north, distance, v_radial) in the plane of the 2019-2020 stack."""
    n = geo.n0 + (p[0] * geo.east + p[1] * geo.north) / stack.AS
    n /= np.linalg.norm(n)
    near = sun([T0 - 0.5, T0, T0 + 0.5])
    velocity = p[2] * geo.east + p[3] * geo.north + p[5] * n + near[2] - near[0]
    return np.concatenate([geo.tess0 + p[4] * n + near[1], velocity])


def donors(rng, count, i):
    """Two different walkers beside walker i, whose own place in the difference would break the balance of the moves."""
    a, b = rng.choice(count - 1, 2, replace=False)
    return a + (a >= i), b + (b >= i)


def orbits_stage(work, binned):
    """Differential-evolution sampling of exp(S^2 / 2), S on the retained maps, over bound orbits on the TESS track."""
    geo = stack.Geometry("ccd4", work, binned)
    store = np.load(work / "ccd4-maps.npz")
    times, half, reach = store["times"], store["top"].shape[1] // 2, 140
    cut = np.s_[:, half - reach : half + reach + 1, half - reach : half + reach + 1]
    top, weight = store["top"][cut].astype(float), store["weight"][cut].astype(float)
    site, reference, index = observer(times), geo.ground(geo.reference, times), np.arange(len(times))
    craft = geo.tess(geo.times) + sun(geo.times)

    def logp(p):
        state = state_of(geo, p)
        if not 20 < p[4] < 60 or state[3:] @ state[3:] / 2 >= GM / np.linalg.norm(state[:3]):
            return -math.inf
        at = geo.plane(sky(state, times, site)) - reference + reach
        if at.min() < 3 or at.max() > 2 * reach - 3:
            return -math.inf
        a, q = (map_coordinates(m, [index, at[:, 1], at[:, 0]], order=1) for m in (top, weight))
        s = a.sum() / math.sqrt(max(q.sum(), 1e-30)) / SPREAD
        miss = geo.plane(sky(state, geo.times, craft)) - geo.seen
        # the TESS track places a body to a few arcsec
        return 0.5 * s * s - 0.5 * float((miss**2).mean(0).sum()) / 9.0 if s > 0 else -math.inf

    rng = np.random.default_rng(seed(SAMPLER))
    x, y, d, radial, east, north = stack.read_cells(work / "ccd4-cells.tsv")[0.0, 0.0][1]
    best = np.array(geo.refit(d, radial)[0], float)
    best[:4] += [x + 3.45, y + 0.12, east / stack.AS * d, north / stack.AS * d]
    width, value = np.array([1.0, 1.0, 2e-6, 2e-6, 0.05, 1e-5]), -math.inf
    value = logp(best)
    if not math.isfinite(value):
        raise ValueError("the sampler starts outside the maps")
    for _ in range(3000):
        trial = best + rng.normal(size=6) * width * rng.choice([0.1, 0.5, 2.0, 6.0])
        if (v := logp(trial)) > value:
            best, value = trial, v
    walkers = best + rng.normal(size=(60, 6)) * width
    values = np.array([logp(w) for w in walkers])
    walkers[~np.isfinite(values)], values[~np.isfinite(values)] = best, value
    kept = []
    for step in range(4000):
        for i in range(len(walkers)):
            a, b = donors(rng, len(walkers), i)
            pace = 1.0 if step % 10 == 0 else 2.38 / math.sqrt(12) * rng.choice([0.3, 1.0])
            trial = walkers[i] + pace * (walkers[a] - walkers[b]) + rng.normal(size=6) * width * 1e-3
            if math.log(rng.random()) < (v := logp(trial)) - values[i]:
                walkers[i], values[i] = trial, v
        if step >= 2000 and step % 20 == 0:
            kept.append(walkers.copy())
    sample = np.concatenate(kept)
    drift = (sample[: len(sample) // 2].mean(0) - sample[len(sample) // 2 :].mean(0)) / sample.std(0)
    print("orbits", len(sample), "halves differ by", drift.round(2), "standard deviations")
    chosen = sample[rng.permutation(len(sample))[:KEPT]]
    states = np.array([state_of(geo, p) for p in chosen])
    lines = ["x_au\ty_au\tz_au\tvx_au_day\tvy_au_day\tvz_au_day"] + ["\t".join(f"{v:.12e}" for v in s) for s in states]
    ORBITS.parent.mkdir(parents=True, exist_ok=True)
    ORBITS.write_bytes(gzip.compress(("\n".join(lines) + "\n").encode(), mtime=0))


def elements(state):
    """Barycentric semimajor axis (au), eccentricity, ecliptic inclination (degrees) and perihelion (au)."""
    r, v = state[:3], state[3:]
    a = 1 / (2 / np.linalg.norm(r) - v @ v / GM)
    h = np.cross(r, v)
    e = float(np.linalg.norm(np.cross(v, h) / GM - r / np.linalg.norm(r)))
    tilt = math.radians(23.4392911)
    i = math.degrees(math.acos((math.cos(tilt) * h[2] - math.sin(tilt) * h[1]) / np.linalg.norm(h)))
    return a, e, i, a * (1 - e)


def load_orbits():
    return np.loadtxt(io.StringIO(gzip.decompress(ORBITS.read_bytes()).decode()), skiprows=1)


def middle_orbit(states):
    """The sampled orbit nearest the middle of the sample at the ends of the two seasons."""
    ends = np.array([SEASONS["before"][0], SEASONS["after"][1]])
    site = observer(ends)
    lines = np.array([sky(s, ends, site) for s in states])
    return states[np.argmin(((lines - np.median(lines, 0)) ** 2).sum((1, 2)))]


def frames_stage(work):
    state, rows, seen = middle_orbit(load_orbits()), [], set()
    for season, (start, stop) in SEASONS.items():
        for center in np.arange(start + 5, stop, 10.0):
            n = sky(state, np.array([center]), observer([center]))
            ra, dec = degrees(n)
            query = {"POS": f"{ra[0]:.6f},{dec[0]:.6f}", "SIZE": "0.4", "ct": "csv"}
            query["WHERE"] = f"obsjd>={2457000 + center - 5} AND obsjd<{2457000 + center + 5}"
            query["COLUMNS"] = f"{stack.COLUMNS},{stack.CORNERS}"
            body = stack.get(f"{stack.IRSA}search/ztf/products/sci?{urllib.parse.urlencode(query)}").decode()
            for r in csv.DictReader(io.StringIO(body)):
                key = (r["filefracday"], r["ccdid"], r["qid"])
                if key in seen or int(r["infobits"]) >= stack.USABLE or r["filtercode"] not in ("zg", "zr"):
                    continue
                seen.add(key)
                t = float(r["obsjd"]) - 2457000.0 + 0.5 * float(r["exptime"]) / 86400.0
                ra, dec = degrees(sky(state, np.array([t]), observer([t])))
                if stack.inside(float(ra[0]), float(dec[0]), r):
                    rows.append({**r, "btjd": f"{t:.6f}", "season": season})
    rows.sort(key=lambda r: (float(r["btjd"]), r["field"], r["ccdid"], r["qid"]))
    with (work / "seasons-frames.csv").open("w", newline="") as f:
        out = csv.DictWriter(f, list(rows[0]))
        out.writeheader()
        out.writerows(rows)
    for season in SEASONS:
        part = [r for r in rows if r["season"] == season]
        depth = np.median([float(r["maglimit"]) for r in part]) if part else math.nan
        print(season, "images", len(part), "nights", len({int(float(r["btjd"])) for r in part}), f"depth {depth:.2f}")


def degrees(lines):
    return np.degrees(np.arctan2(lines[:, 1], lines[:, 0])) % 360.0, np.degrees(np.arcsin(lines[:, 2]))


def load_rows(work, season=None):
    with (work / "seasons-frames.csv").open() as f:
        return [r for r in csv.DictReader(f) if season in (None, r["season"])]


def fetch_stage(work):
    import concurrent.futures

    store = work / "frames"
    store.mkdir(exist_ok=True)
    tasks = [(folder + n, store / n) for folder, both in map(stack.names, load_rows(work)) for n in both]
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        done = list(pool.map(stack.fetch_one, tasks))
    lines = ["url\tbytes\tsha256"] + ["\t".join(str(v) for v in d) for d in done]
    (work / "seasons-manifest.tsv").write_text("\n".join(lines) + "\n")
    print("files", len(done), "absent", sum(d[1] is None for d in done), "bytes", sum(d[1] or 0 for d in done))


def paths_of(states, times):
    """The plane of a season (its normal, east, north) and each orbit's track in it, arcsec."""
    site = observer(times)
    lines = np.array(parallel.ordered_map(track, [(s, times, site) for s in states], min_items=64))
    n0 = np.median(lines, 0).mean(0)
    n0 /= np.linalg.norm(n0)
    east, north = stack.basis(n0)
    depth = lines @ n0
    return (n0, east, north), np.stack([lines @ east / depth, lines @ north / depth], -1) * stack.AS


def track(task):
    return sky(*task)


def shifts():
    ticks = np.arange(-CELLS, CELLS + 1) * STEP
    return np.array([(a, b) for b in ticks for a in ticks])


def null_cells(tracks):
    """The shifts under which no orbit of the sample follows another one's track to CLEAR arcsec, in every season."""
    chosen = shifts()
    apart = np.zeros(len(chosen))
    for paths in tracks:
        few = paths[:: max(1, len(paths) // 200)]
        gap = few[:, None] - few[None]
        for k, shift in enumerate(chosen):
            near = np.median(np.hypot(*np.moveaxis(gap - shift, -1, 0)), -1).min()
            apart[k] = max(apart[k], near)
    return apart >= CLEAR


def bodies_for(cells, magnitude, count):
    """One orbit of the sample for each null cell in a random order: (cell, orbit)."""
    rng = np.random.default_rng([seed(BODIES_AT), MAGNITUDES.index(magnitude)])
    order = rng.permutation(np.flatnonzero(cells))
    return [(int(c), int(rng.integers(count))) for c in order]


def tag(inject):
    return f"seasons{f'-inject{inject}' if inject else ''}"


def prepare_stage(work, inject):
    states, rows, tracks = load_orbits(), {}, {}
    corners = {}
    for season in SEASONS:
        rows[season] = load_rows(work, season)
        times = np.array([float(r["btjd"]) for r in rows[season]])
        corners[season], tracks[season] = paths_of(states, times)
    cells = null_cells(list(tracks.values()))
    planted = bodies_for(cells, inject, len(states)) if inject else []
    out = {"cells": cells}
    for season, paths in tracks.items():
        times = np.array([float(r["btjd"]) for r in rows[season]])
        centers = np.median(paths, 0)
        half = int(np.abs(paths - centers).max() + CELLS * STEP + MARGIN)
        half += half % 2
        tasks = [
            (
                work / "frames",
                r,
                centers[i],
                half,
                corners[season],
                [(paths[o, i] + shifts()[c], inject) for c, o in planted],
            )
            for i, r in enumerate(rows[season])
        ]
        maps = stack.all_maps(tasks)
        tops, weights, offsets, used = [], [], [], 0
        for group in stack.nights_of(rows[season]):
            have = [i for i in group if maps[i] is not None and maps[i][2] > 0]
            if have:
                w = np.array([maps[i][2] for i in have])
                tops.append(sum(maps[i][0] for i in have))
                weights.append(sum(maps[i][1] for i in have))
                offsets.append(np.einsum("i,nik->nk", w / w.sum(), (paths - centers)[:, have]))
                used += len(have)
        out |= {f"{season}_top": np.stack(tops), f"{season}_weight": np.stack(weights)}
        out[f"{season}_offsets"] = np.stack(offsets, 1).astype(np.float32)
        print(f"{tag(inject)} {season}: images {used} of {len(times)}, nights {len(tops)}, half {half} arcsec")
    np.savez(work / f"{tag(inject)}-maps.npz", **out)
    print("null cells", int(cells.sum()))


def sums(store, season, shift):
    """Numerator and weight of every orbit of the sample, moved by the shift."""
    top, weight, offsets = (store[f"{season}_{n}"] for n in ("top", "weight", "offsets"))
    at = offsets + np.asarray(shift, np.float32) + top.shape[1] // 2
    index = np.broadcast_to(np.arange(top.shape[0]), at.shape[:2])
    where = [index.ravel(), at[..., 1].ravel(), at[..., 0].ravel()]
    return [map_coordinates(m, where, order=1).reshape(at.shape[:2]).sum(1) for m in (top, weight)]


def ratio(a, q):
    """S of each trial; a trial without weight has no reading and stands below every other."""
    return np.where(q > 0, a / np.sqrt(np.maximum(q, 1e-30)), -np.inf)


def search_stage(work, inject, unblind):
    data = np.load(work / f"{tag(inject)}-maps.npz")
    store = {k: data[k] for k in data.files}
    lines = ["shift_x\tshift_y\tkind\tS\torbit\tS_before\tS_after\tflux"]
    value, home = {}, None
    for k, shift in enumerate(shifts()):
        at_home = not shift.any()
        if at_home and not unblind:
            lines.append("0\t0\twithheld" + "\t-" * 5)
            continue
        if not at_home and not store["cells"][k]:
            continue
        parts = {season: sums(store, season, shift) for season in SEASONS}
        a, q = (sum(p[i] for p in parts.values()) for i in (0, 1))
        s = ratio(a, q)
        if not np.isfinite(s).any():
            lines.append(f"{shift[0]:.0f}\t{shift[1]:.0f}\tuncovered\t-\t-\t-\t-\t-")
            continue
        best = int(np.argmax(s))
        each = [float(ratio(*parts[season])[best]) for season in SEASONS]
        value[k] = float(s[best])
        row = [f"{shift[0]:.0f}", f"{shift[1]:.0f}", "home" if at_home else "null", f"{s[best]:.3f}", str(best)]
        lines.append("\t".join([*row, *(f"{e:.3f}" for e in each), f"{a[best] / q[best]:.3f}"]))
        if at_home:
            home = value.pop(k), best, each, a[best] / q[best], SPREAD / math.sqrt(q[best])
    (work / f"{tag(inject)}-cells.tsv").write_text("\n".join(lines) + "\n")
    null = np.array(list(value.values()))
    if inject:
        bar = max(float(r["S"]) for r in read_cells(work) if r["kind"] == "null")
        print(
            f"r {inject}: recovered {(null > bar).sum()} of {len(null)}, median S {np.median(null):.2f}, bar {bar:.2f}"
        )
        return
    print(f"null cells {len(null)} median {np.median(null):.2f} largest {null.max():.2f}")
    if home is None:
        print("home cell uncovered" if unblind else "home cell withheld")
        return
    s, best, each, flux, error = home
    print(f"home cell S {s:.2f} on orbit {best}; before {each[0]:.2f}, after {each[1]:.2f}")
    print(f"tail p {stack.tail_probability(null, s):.2e}; flux {flux:.2f} +- {error:.2f} in units of r = 22.5")
    print("elements a, e, i, q of that orbit:", *(f"{v:.3f}" for v in elements(load_orbits()[best])))
    print("reading:", reading(s, float(null.max()), stack.tail_probability(null, s), each))


def refine_stage(work):
    """Sample the orbits that all images of three seasons allow, starting at the search's best orbits."""
    states = load_orbits()
    best = int(next(r for r in read_cells(work) if r["kind"] == "home")["orbit"])
    with (work / "ccd4-frames.csv").open() as f:
        middle = [{**r, "season": "middle"} for r in csv.DictReader(f) if r["forward"] == "1"]
    rows, planes, kept, half = [*load_rows(work), *middle], {}, [], 40
    for season in ("before", "middle", "after"):
        part = [r for r in rows if r["season"] == season]
        times = np.array([float(r["btjd"]) for r in part])
        corner, paths = paths_of(states[best][None], times)
        tasks = [(work / "frames", r, paths[0, i], half, corner, []) for i, r in enumerate(part)]
        maps = stack.all_maps(tasks)
        have = [i for i, m in enumerate(maps) if m is not None and m[2] > 0]
        planes[season] = {
            "corner": corner,
            "center": paths[0, have],
            "times": times[have],
            "site": observer(times[have]),
            "top": np.stack([maps[i][0] for i in have]).astype(float),
            "weight": np.stack([maps[i][1] for i in have]).astype(float),
            "red": np.array([part[i]["filtercode"] == "zr" for i in have]),
        }

    def read(state, season):
        p = planes[season]
        n0, east, north = p["corner"]
        line = sky(state, p["times"], p["site"])
        depth = line @ n0
        at = np.stack([line @ north / depth, line @ east / depth]) * stack.AS - p["center"].T[::-1] + half
        if at.min() < 1 or at.max() > 2 * half - 1:
            return None
        where = [np.arange(len(p["times"])), *at]
        return [map_coordinates(p[m], where, order=1) for m in ("top", "weight")]

    def logp(state):
        if state[3:] @ state[3:] / 2 >= GM / np.linalg.norm(state[:3]):
            return -math.inf
        parts = [read(state, season) for season in planes]
        if any(p is None for p in parts):
            return -math.inf
        a, q = (sum(float(p[i].sum()) for p in parts) for i in (0, 1))
        return 0.5 * a * a / q / SPREAD**2 if a > 0 else -math.inf

    rng = np.random.default_rng(seed(REFINER))
    values = np.array([logp(s) for s in states])
    order = np.argsort(-values)[:60]
    walkers, values = states[order].copy(), values[order]
    print("S over all seasons of the search's orbit, before the fit:", f"{math.sqrt(2 * values[0]) * SPREAD:.2f}")
    for step in range(8000):
        for i in range(len(walkers)):
            a, b = donors(rng, len(walkers), i)
            pace = 1.0 if step % 10 == 0 else 2.38 / math.sqrt(12) * rng.choice([0.2, 1.0])
            trial = walkers[i] + pace * (walkers[a] - walkers[b]) * (1 + 1e-3 * rng.normal(size=6))
            if math.log(rng.random()) < (v := logp(trial)) - values[i]:
                walkers[i], values[i] = trial, v
        if step >= 4000 and step % 20 == 0:
            kept.append((walkers.copy(), values.copy()))
    sample, value = np.concatenate([k[0] for k in kept]), np.concatenate([k[1] for k in kept])
    drift = (sample[: len(sample) // 2].mean(0) - sample[len(sample) // 2 :].mean(0)) / sample.std(0)
    print("orbits", len(sample), "halves differ by", drift.round(2), "standard deviations")
    top = sample[np.argmax(value)]
    print(f"S over all seasons {math.sqrt(2 * value.max()) * SPREAD:.2f}")
    for season, p in planes.items():
        a, q = read(top, season)
        print(f"{season}: images {len(a)} S {a.sum() / math.sqrt(q.sum()):.2f} flux {a.sum() / q.sum():.3f}")
        for name, on in (("r", p["red"]), ("g", ~p["red"])):
            size = 22.5 + (0.0 if name == "r" else stack.G_MINUS_R) - 2.5 * math.log10(a[on].sum() / q[on].sum())
            error = 1.0857 * SPREAD * math.sqrt(q[on].sum()) / a[on].sum()
            print(f"  {name}: S {a[on].sum() / math.sqrt(q[on].sum()):.2f} magnitude {size:.2f} +- {error:.2f}")
    table = np.array([elements(s) for s in sample])
    for name, column in zip(("a au", "e", "i deg", "q au"), table.T, strict=True):
        print(name, *(f"{v:.4f}" for v in np.quantile(column, (0.025, 0.16, 0.5, 0.84, 0.975))))
    for day in (-3500.0, -2800.0, -2100.0, -1400.0, 700.0, 1100.0, 1500.0, 2200.0, 2563.0):
        line = np.array([sky(s, np.array([T0 + day]), observer([T0 + day]))[0] for s in sample[::12]])
        n = line.mean(0) / np.linalg.norm(line.mean(0))
        axes = np.stack([line @ e for e in stack.basis(n)], 1) * stack.AS
        long, short = np.sqrt(np.linalg.eigvalsh(np.cov(axes.T)))[::-1]
        ra, dec = degrees(n[None])
        date = Time(T0 + day + 2457000.0, format="jd").iso[:10]
        print(f"{date} RA {ra[0]:.4f} Dec {dec[0]:.4f} error {long:.2f} by {short:.2f} arcsec")
    chosen = sample[rng.permutation(len(sample))[:KEPT]]
    lines = ["x_au\ty_au\tz_au\tvx_au_day\tvy_au_day\tvz_au_day"] + ["\t".join(f"{v:.12e}" for v in s) for s in chosen]
    text = ("\n".join(lines) + "\n").encode()
    ORBITS.with_name("orbits-three-seasons.tsv.gz").write_bytes(gzip.compress(text, mtime=0))


def read_cells(work):
    with (work / "seasons-cells.tsv").open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def reading(s, bar, chance, each):
    if s <= bar:
        return "not seen"
    return "confirmed in other seasons" if chance <= 1e-3 and min(each) >= 2.5 else "above the null, not confirmed"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("stage", choices=("orbits", "frames", "fetch", "prepare", "search", "refine"))
    parser.add_argument("work", type=Path)
    parser.add_argument("binned", type=Path, nargs="?")
    parser.add_argument("--inject", type=float, choices=MAGNITUDES)
    parser.add_argument("--unblind", action="store_true")
    args = parser.parse_args(argv)
    if args.stage == "orbits":
        orbits_stage(args.work, args.binned)
    elif args.stage in ("frames", "fetch"):
        {"frames": frames_stage, "fetch": fetch_stage}[args.stage](args.work)
    elif args.stage == "refine":
        refine_stage(args.work)
    elif args.stage == "prepare":
        prepare_stage(args.work, args.inject)
    else:
        search_stage(args.work, args.inject, args.unblind)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
