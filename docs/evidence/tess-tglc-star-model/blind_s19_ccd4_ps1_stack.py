"""The CCD 4 body in Pan-STARRS1 exposures of 2009 to 2014, on the orbit that three ZTF seasons fix.

    blind_s19_ccd4_ps1_stack.py frames WORK
    blind_s19_ccd4_ps1_stack.py fetch  WORK
    blind_s19_ccd4_ps1_stack.py search WORK [--inject R] [--unblind]

Each trial is one orbit of the sample with a small further offset that grows with the time before 2019, for the
planets' pull (0.25 arcsec in 2010) and the plate errors. A null cell is every trial moved by one constant vector.
Predictions: PREDICTIONS-blind-s19-ccd4-ps1.md.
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
from astropy.coordinates import EarthLocation, get_body_barycentric
from astropy.time import Time

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import blind_s19_ccd3_ztf_stack as stack  # noqa: E402
import blind_s19_ccd4_seasons as seasons  # noqa: E402
import po175_ps1_stack as ps1  # noqa: E402

import parallel  # noqa: E402

ORBITS = seasons.ORBITS.with_name("orbits-three-seasons.tsv.gz")
# Heliocentric osculating elements at JD 2458828.6 for the image search, which carries them by two-body motion
ELEMENTS = {"a": 39.189778, "e": 0.1033914, "i": 16.802172, "longi": 335.624397, "peri": 123.095464, "anom": 343.722465}
BODY = "ccd4"
KEPT, REACH, FINE = 200, 1.5, 0.5
STEP, CELLS, CLEAR = 10.0, 3, 5.0
MAGNITUDES = (22.2, 22.7)
BODIES_AT = 8


def haleakala(times):
    """Barycentric place of Pan-STARRS1, au."""
    t = Time(np.asarray(times) + 2457000.0, format="jd", scale="utc")
    site = EarthLocation.from_geodetic(-156.2559 * u.deg, 20.7075 * u.deg, 3055 * u.m)
    return get_body_barycentric("earth", t).xyz.to_value(u.au).T + site.get_gcrs_posvel(t)[0].xyz.to_value(u.au).T


def load_orbits():
    states = np.loadtxt(io.StringIO(gzip.decompress(ORBITS.read_bytes()).decode()), skiprows=1)
    return states[:: len(states) // KEPT]


def directions(mjd):
    times = np.asarray(mjd, float) + 2400000.5 - 2457000.0
    site = haleakala(times)
    return np.array(parallel.ordered_map(seasons.track, [(s, times, site) for s in load_orbits()], min_items=64))


def frames_stage(work):
    query = {"lang": "en", "search": "orbel", "epoch": "2019 12 11", **ELEMENTS, "epoch1": "2009 01 01"}
    query |= {
        "epoch2": "2016 12 31",
        "eellipse": "",
        "eunits": "arcseconds",
        "extres": "no",
        "xyres": "no",
        "format": "tsv",
    }
    answer = ps1.get(f"{ps1.SSOIS}?{urllib.parse.urlencode(query)}").decode("utf8", "replace")
    listed = [
        r
        for r in csv.DictReader(io.StringIO(answer), delimiter="\t")
        if "Pan-STARRS1" in (r["Telescope/Instrument"] or "") and r["Filter"] in ps1.FILTERS
    ]
    lines = directions([float(r["MJD"]) for r in listed])
    middle = np.median(lines, 0)
    ra, dec = seasons.degrees(middle / np.linalg.norm(middle, axis=1)[:, None])
    out, gaps = ["image\tmjd\tfilter\tra\tdec"], []
    for r, a, d in zip(listed, ra, dec, strict=True):
        gaps.append(
            3600 * math.hypot((a - float(r["Object_RA"])) * math.cos(math.radians(d)), d - float(r["Object_Dec"]))
        )
        out.append(f"{r['Image']}\t{r['MJD']}\t{r['Filter']}\t{a:.7f}\t{d:.7f}")
    if not gaps or max(gaps) > 120.0:
        raise ValueError("the image search lists no exposure or places the body elsewhere")
    (work / f"{BODY}-exposures.tsv").write_text("\n".join(out) + "\n")
    count = len({(r["MJD"], r["Filter"]) for r in listed})
    print("warps", len(listed), "exposures", count, f"largest gap to the image search {max(gaps):.1f} arcsec")


def trials(rows):
    """Offsets (trial, exposure, 2) in arcsec from the places of the exposure list."""
    mjd = np.array([float(r["mjd"]) for r in rows])
    lines = directions(mjd)
    centers = stack.unit(np.array([float(r["ra"]) for r in rows]), np.array([float(r["dec"]) for r in rows]))
    offsets = np.empty((*lines.shape[:2], 2))
    for i, n in enumerate(centers):
        east, north = stack.basis(n)
        depth = lines[:, i] @ n
        offsets[:, i] = np.stack([lines[:, i] @ east / depth, lines[:, i] @ north / depth], -1) * stack.AS
    ticks = np.arange(-REACH, REACH + FINE / 2, FINE)
    disc = np.array([(x, y) for y in ticks for x in ticks if math.hypot(x, y) <= REACH])
    growth = (stack.T0 + 57000.0 - 0.5 - mjd) / (stack.T0 + 57000.0 - 0.5 - 55197.0)
    wide = offsets[:, None] + disc[None, :, None] * growth[None, None, :, None]
    return offsets, wide.reshape(-1, len(rows), 2)


def shifts():
    ticks = np.arange(-CELLS, CELLS + 1) * STEP
    return [np.array([a, b]) for b in ticks for a in ticks]


def null_cells(offsets):
    """The shifts that take no orbit onto another one's track to CLEAR arcsec."""
    gap = offsets[:, None] - offsets[None]
    return [bool(np.median(np.hypot(*np.moveaxis(gap - s, -1, 0)), -1).min() >= CLEAR) for s in shifts()]


def planted(cells, magnitude):
    index = MAGNITUDES.index(magnitude)
    rng = np.random.default_rng([seasons.seed(BODIES_AT), index])
    return [(int(c), int(rng.integers(KEPT))) for c in np.flatnonzero(cells)]


def search_stage(work, inject, unblind):
    rows = [{**r, "placed": "1"} for r in ps1.load_rows(work, BODY)]
    offsets, _ = trials(rows)
    cells = null_cells(offsets)
    bodies = planted(cells, inject) if inject else []
    tasks = [
        (work / "cutouts", r, [(offsets[o, i] + shifts()[c], inject) for c, o in bodies]) for i, r in enumerate(rows)
    ]
    maps = parallel.ordered_map(ps1.exposure_maps, tasks, min_items=2)
    # two warps of one exposure hold the same photons; the fuller one is kept
    best: dict[tuple[str, str], int] = {}
    for i, m in enumerate(maps):
        exposure = rows[i]["mjd"], rows[i]["filter"]
        if m is not None and (exposure not in best or m[1].sum() > maps[best[exposure]][1].sum()):
            best[exposure] = i
    held = sorted(best.values())
    rows, maps = [rows[i] for i in held], [maps[i] for i in held]
    _, tracks = trials(rows)
    half = maps[0][0].shape[0] // 2

    def sums(shift, chosen=None):
        at = np.round((tracks if chosen is None else tracks[chosen : chosen + 1]) + shift, 6) / ps1.STEP
        at = np.round(at).astype(int) + half
        return [np.stack([m[k][at[:, i, 1], at[:, i, 0]] for i, m in enumerate(maps)], 1) for k in (0, 1)]

    every: list[np.ndarray] = []
    lines, null, home = ["shift_x\tshift_y\tkind\tS\ttrial\tflux"], [], None
    for shift, clear in zip(shifts(), cells, strict=True):
        at_home = not shift.any()
        if at_home and not unblind:
            lines.append("0\t0\twithheld\t-\t-\t-")
            continue
        if not at_home and not clear:
            continue
        a, q = (m.sum(1) for m in sums(shift))
        s = seasons.ratio(a, q)
        if not np.isfinite(s).any():
            lines.append(f"{shift[0]:.0f}\t{shift[1]:.0f}\tuncovered\t-\t-\t-")
            continue
        k = int(np.argmax(s))
        lines.append(
            f"{shift[0]:.0f}\t{shift[1]:.0f}\t{'home' if at_home else 'null'}\t{s[k]:.3f}\t{k}\t{a[k] / q[k]:.3f}"
        )
        if at_home:
            home = float(s[k]), k
        else:
            null.append(float(s[k]))
            every.append(s[np.isfinite(s)])
    name = f"{BODY}{f'-inject{inject}' if inject else ''}-cells.tsv"
    (work / name).write_text("\n".join(lines) + "\n")
    bar = max(null)
    print(f"exposures {len(rows)}, null cells {len(null)} median {np.median(null):.2f} largest {bar:.2f}")
    spread = float(np.concatenate(every).std())
    if not inject:
        print(f"  S over all null trials: mean {np.concatenate(every).mean():.2f}, spread {spread:.2f}")
    if inject:
        with (work / f"{BODY}-cells.tsv").open() as f:
            bar = max(float(r["S"]) for r in csv.DictReader(f, delimiter="\t") if r["kind"] == "null")
        print(f"r {inject}: recovered {sum(v > bar for v in null)} of {len(null)}, bar {bar:.2f}")
        return
    if home is None:
        print("home cell uncovered" if unblind else "home cell withheld")
        return
    s, k = home
    print(f"home cell S {s:.2f} on trial {k}; tail p {stack.tail_probability(null, s):.2e}")
    top, weight = (m[0] for m in sums(np.zeros(2), k))
    table = ["image\tmjd\tfilter\ttop\tweight\tspread"]
    table += [
        f"{r['image']}\t{r['mjd']}\t{r['filter']}\t{t:.5f}\t{w:.5f}\t{spread:.3f}"
        for r, t, w in zip(rows, top, weight, strict=True)
    ]
    (work / f"{BODY}-home.tsv").write_text("\n".join(table) + "\n")
    mjd, kind = np.array([float(r["mjd"]) for r in rows]), np.array([r["filter"] for r in rows])
    print(
        "exposures with weight on the track", int((weight > 0).sum()), "nights", len({int(m) for m in mjd[weight > 0]})
    )
    for label, on in [
        *((f, kind == f) for f in ps1.FILTERS),
        ("first half", mjd < np.median(mjd)),
        ("second half", mjd >= np.median(mjd)),
    ]:
        a, q = top[on].sum(), weight[on].sum()
        if q > 0 and a > 0:
            size = 22.5 + ps1.FILTERS.get(label, (0, 0.0))[1] - 2.5 * math.log10(a / q)
            print(
                f"  {label}: S {a / math.sqrt(q):.2f} magnitude {size:.2f} +- {1.0857 * spread * math.sqrt(q) / a:.2f}"
            )
        else:
            print(f"  {label}: no positive flux")
    parts = [seasons.ratio(top[on].sum(), weight[on].sum()) for on in (mjd < np.median(mjd), mjd >= np.median(mjd))]
    print(
        "reading:",
        seasons.reading(s, max(null), stack.tail_probability(null, s), parts).replace("other seasons", "Pan-STARRS1"),
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("stage", choices=("frames", "fetch", "search"))
    parser.add_argument("work", type=Path)
    parser.add_argument("--inject", type=float, choices=MAGNITUDES)
    parser.add_argument("--unblind", action="store_true")
    args = parser.parse_args(argv)
    if args.stage == "frames":
        frames_stage(args.work)
    elif args.stage == "fetch":
        ps1.fetch_stage(args.work, BODY)
    else:
        search_stage(args.work, args.inject, args.unblind)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
