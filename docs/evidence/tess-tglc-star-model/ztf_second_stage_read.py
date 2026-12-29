"""Read the ZTF stacks of the admitted TESS places: flags, pooled null, depth, and the target cells last.

Usage: ztf_second_stage_read.py flags BINNED3 BINNED4 TABLES
       ztf_second_stage_read.py nulls BINNED3 BINNED4 STORE
       ztf_second_stage_read.py bodies STORE
       ztf_second_stage_read.py sample
       ztf_second_stage_read.py open BINNED3 BINNED4 STORE
       ztf_second_stage_read.py report [--check]

flags   the brightest star and galaxy near each place's TESS track, from Gaia DR3 and the 2MASS extended sources at
        IRSA; writes ztf-second-stage/places-flags.tsv. TABLES holds tess-vectors.json
nulls   every null cell of every place with its coverage, from STORE; writes ztf-second-stage/places-nulls.tsv.gz
sample  the places that take injections, printed for ztf_second_stage_stack.py
bodies  the injected bodies of those places; writes ztf-second-stage/places-bodies.tsv
open    the target cell of every place, computed for the first time; writes ztf-second-stage/places-targets.tsv. It
        stops unless the prediction, the flags, the nulls and the bodies are committed as they stand
report  the reading of those tables; writes ztf-second-stage/places.txt, or with --check compares it

The record is PREDICTIONS-ztf-second-stage-places.md.
"""

from __future__ import annotations

import bisect
import csv
import gzip
import io
import math
import statistics
import subprocess
import sys
import time
import urllib.parse
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import blind_s19_ccd3_ztf_stack as stack  # noqa: E402
import ztf_second_stage_checks as checks  # noqa: E402
import ztf_second_stage_depth as depth  # noqa: E402
import ztf_second_stage_stack as driver  # noqa: E402
import ztf_second_stage_tail as tail  # noqa: E402

TABLES = depth.TABLES
FLAGS, NULLS = TABLES / "places-flags.tsv", TABLES / "places-nulls.tsv.gz"
FOUND, TARGETS = TABLES / "places-bodies.tsv", TABLES / "places-targets.tsv"
RECORD = HERE / "PREDICTIONS-ztf-second-stage-places.md"
TAP = "https://irsa.ipac.caltech.edu/TAP/sync"
STAR_G, GALAXY_K, NEAR_PX = 12.0, 12.0, 2.0
PIXEL = 21.0
FAMILY = 0.05
COVERED = 0.5
EVERY = 12  # one place in so many takes injections, in order of depth
CROWD = 7  # null cells of one place over the pool's 1 percent bar at which its null is unlike the others'
DEPTH_MAG = 0.2
TRIES, WAIT_S = 6, 20.0

Pool = dict[str, list[float]]


def new_places() -> list[str]:
    """The labels of the places in reach that no earlier stack has read, in the order of the lists."""
    out = []
    for ccd in checks.KNOWN:
        rows = checks.read(TABLES / f"depth-{ccd}.tsv")
        out += [f"{ccd}-{k:03d}" for k, r in enumerate(rows) if k and r["in_reach"] == "1"]
    return out


def row_of(label: str, table: str) -> dict[str, str]:
    ccd, number = label.split("-")
    return checks.read(TABLES / table.format(ccd))[int(number)]


def without_each(values: list[float]) -> list[float]:
    """Each value on the scale of the others of its place: less their mean, over their standard deviation."""
    n, mean, variance = len(values), statistics.fmean(values), statistics.variance(values)
    out = []
    for v in values:
        rest = ((n - 1) * variance - n / (n - 1) * (v - mean) ** 2) / (n - 2)
        out.append((v - mean) * n / (n - 1) / math.sqrt(rest))
    return out


def level_bar(pool: list[float], level: float) -> float:
    """The score a target has to exceed for its share of the pool, itself counted, to be level or less."""
    allowed = math.floor(level * (len(pool) + 1) + 1e-9)
    if allowed < 1:
        raise ValueError(f"{len(pool)} cells cannot certify {level:.2e}")
    return sorted(pool, reverse=True)[allowed - 1]


def share(pool: list[float], score: float) -> float:
    """The share of the pool, with the target counted in it, that scores as high as the target."""
    ranked = sorted(pool)
    return (1 + len(ranked) - bisect.bisect_left(ranked, score)) / (1 + len(ranked))


def read_nulls() -> Pool:
    """The covered null scores of each place."""
    out: Pool = {}
    with gzip.open(NULLS, "rt") as handle:
        for r in csv.DictReader(handle, delimiter="\t"):
            if float(r["coverage"]) >= COVERED:
                out.setdefault(r["place"], []).append(float(r["largest_S"]))
    return out


def catalog(table: str, columns: str, cut: str, sky: np.ndarray) -> list[dict[str, str]]:
    """The rows of an IRSA table in the box of the tracks, 0.02 degrees wider; the fields lie far from RA 0."""
    (a0, d0), (a1, d1) = sky.min(0) - 0.02, sky.max(0) + 0.02
    where = f"{cut} AND ra BETWEEN {a0:.4f} AND {a1:.4f} AND dec BETWEEN {d0:.4f} AND {d1:.4f}"
    query = {"QUERY": f"SELECT {columns} FROM {table} WHERE {where}", "FORMAT": "csv", "MAXREC": "500000"}
    for attempt in range(TRIES):
        try:
            answer = stack.get(f"{TAP}?{urllib.parse.urlencode(query)}", timeout=600).decode()
            break
        except OSError as error:
            print(f"{table}: {error}")
            time.sleep(WAIT_S * (attempt + 1))
    else:
        raise SystemExit(f"{table} did not answer")
    rows = list(csv.DictReader(io.StringIO(answer)))
    if not rows or "ra" not in rows[0]:
        raise SystemExit(f"{table} answered without rows")
    return rows


def brightest(geo: Any, rows: list[dict[str, str]], key: str) -> tuple[str, str]:
    """Magnitude and distance in TESS pixels of the brightest entry within NEAR_PX of the track, or two dashes."""
    sky = stack.unit(np.array([float(r["ra"]) for r in rows]), np.array([float(r["dec"]) for r in rows]))
    ahead = sky @ geo.n0 > 0.99
    gap = np.full(len(rows), np.inf)
    # a track's 27 samples lie less than a pixel apart
    apart = geo.plane(sky[ahead])[:, None] - geo.seen[None]
    gap[ahead] = np.hypot(apart[..., 0], apart[..., 1]).min(1) / PIXEL
    close = [(float(rows[k][key]), float(gap[k])) for k in np.flatnonzero(gap <= NEAR_PX)]
    if not close:
        return "-", "-"
    magnitude, distance = min(close)
    return f"{magnitude:.2f}", f"{distance:.2f}"


def flags_stage(binned: dict[str, Path], work: Path) -> None:
    out: list[dict[str, Any]] = []
    for ccd in checks.KNOWN:
        labels = [label for label in new_places() if label.startswith(ccd)]
        # the geometry of 97 places takes under a second
        geos = [driver.fetch.geometry(row_of(p, "places-{}-forward.tsv"), work / ccd, binned[ccd]) for p in labels]
        sky = np.concatenate([np.stack(g.radec(g.seen), -1) for g in geos])
        stars = catalog("gaia_dr3_source", "ra,dec,phot_g_mean_mag", f"phot_g_mean_mag<={STAR_G}", sky)
        galaxies = catalog("fp_xsc", "ra,dec,k_m_ext", f"k_m_ext<={GALAXY_K}", sky)
        print(f"{ccd}: {len(stars)} stars, {len(galaxies)} galaxies in the box of {len(labels)} tracks")
        for label, geo in zip(labels, geos, strict=True):
            star, galaxy = brightest(geo, stars, "phot_g_mean_mag"), brightest(geo, galaxies, "k_m_ext")
            entry = {"place": label, "star_G": star[0], "star_px": star[1], "galaxy_K": galaxy[0]}
            out.append({**entry, "galaxy_px": galaxy[1], "flagged": int(star[0] != "-" or galaxy[0] != "-")})
    depth.write(FLAGS, out)
    print(f"{sum(r['flagged'] for r in out)} of {len(out)} places flagged")


def nulls_stage(binned: dict[str, Path], store: Path) -> None:
    lines = ["place\tcell_x\tcell_y\tcoverage\tlargest_S"]
    for label in new_places():
        folder = store / label
        geo = driver.geometry(label, store, binned)
        cells = [r for r in checks.read(folder / "place-cells.tsv") if (r["cell_x"], r["cell_y"]) != ("0", "0")]
        rows = [r for r in checks.read(folder / "place-frames.csv", ",") if (folder / "frames" / image_of(r)).exists()]
        covered = tail.coverage(geo, rows, [(float(r["cell_x"]), float(r["cell_y"])) for r in cells])
        for r, c in zip(cells, covered, strict=True):
            if r["largest_S"] != "uncovered":
                lines.append(f"{label}\t{r['cell_x']}\t{r['cell_y']}\t{c:.3f}\t{r['largest_S']}")
    # no time stamp, so that the same cells give the same bytes
    NULLS.write_bytes(gzip.compress(("\n".join(lines) + "\n").encode(), mtime=0))
    print(f"{len(lines) - 1} cells of {len(new_places())} places")


def image_of(row: dict[str, str]) -> str:
    name: str = stack.names(row)[1][0]
    return name


def sample() -> list[str]:
    """One place in EVERY, from the shallowest to the deepest by the depth tables."""
    ranked = sorted(new_places(), key=lambda p: (float(row_of(p, "depth-{}.tsv")["limit_r"]), p))
    return ranked[::EVERY]


def bodies_stage(store: Path) -> None:
    out = []
    for label in sample():
        for magnitude in driver.BODIES:
            rows = checks.read(driver.output((label, magnitude), store))
            scores = " ".join(f"{float(r['largest_S']):.2f}" for r in rows)
            out.append({"place": label, "r": magnitude, "largest_S": scores})
    depth.write(FOUND, out)
    print(f"{len(out)} sets of bodies")


def committed(paths: list[Path]) -> list[str]:
    """The names of the files that HEAD does not hold as they stand."""
    out = []
    for path in paths:
        held = subprocess.run(["git", "show", f"HEAD:./{path.name}"], cwd=path.parent, capture_output=True, check=False)
        if held.returncode or not path.exists() or held.stdout != path.read_bytes():
            out.append(path.name)
    return out


def open_stage(binned: dict[str, Path], store: Path) -> None:
    if missing := committed([RECORD, FLAGS, NULLS, FOUND]):
        raise SystemExit(f"the target cells stay closed: {', '.join(missing)} not committed as it stands")
    out = []
    for (label, _), _, refits in driver.prepared([(label, None) for label in new_places()], store, binned):
        with driver.once():
            geo = driver.geometry(label, store, binned)
            driver.REFITS[geo.field, str(geo.work)] = refits
            out.append({"place": label, **driver.home(geo)})
    depth.write(TARGETS, out)
    print(f"{len(out)} target cells open")


def half_found(found: dict[float, float]) -> float | None:
    """The magnitude at which half of the bodies are found, on straight lines between the magnitudes tried."""
    tried = sorted(found)
    for a, b in zip(tried, tried[1:], strict=False):
        if found[a] >= 0.5 > found[b]:
            return a + (b - a) * (found[a] - 0.5) / (found[a] - found[b])
    return None


def depth_agrees(half: tuple[float | None, float], limit: float) -> bool:
    """Whether the injections and the metadata put the limit at one magnitude; half is the magnitude of half and the
    share found at the faintest one tried. A limit past the magnitudes tried agrees when both say so."""
    magnitude, faintest = half
    if magnitude is not None:
        return abs(magnitude - limit) <= DEPTH_MAG
    return faintest >= 0.5 and limit >= max(driver.BODIES) - DEPTH_MAG


def report_text() -> str:
    pool = read_nulls()
    scaled = {p: without_each(v) for p, v in pool.items()}
    everything = [z for some in scaled.values() for z in some]
    places = new_places()
    level = FAMILY / len(places)
    bar, one = level_bar(everything, level), level_bar(everything, 0.01)
    lines = [
        f"{len(places)} places, {len(everything)} null cells covered at {COVERED}",
        f"pooled bar at {FAMILY} / {len(places)}: {bar:.2f} sd over a place's mean; at 0.01: {one:.2f}",
        f"highest pooled cells: {', '.join(f'{z:.2f}' for z in sorted(everything)[:-7:-1])}",
    ]
    over = {p: sum(z > one for z in some) for p, some in scaled.items()}
    unlike = [p for p, n in over.items() if n >= CROWD]
    lines.append(f"most cells of a place over the bar at 0.01: {max(over.values())}; places with {CROWD} or more: ")
    lines[-1] += ", ".join(unlike) or "none"
    raw = {p: statistics.fmean(v) + bar * statistics.stdev(v) for p, v in pool.items()}
    low, middle, high = min(raw.values()), statistics.median(raw.values()), max(raw.values())
    lines.append(f"bar in S: least {low:.2f}, median {middle:.2f}, most {high:.2f}")
    if FOUND.exists():
        lines.append("injected bodies over the place's bar, and the magnitude of half against the one from metadata")
        share_of: dict[str, dict[float, float]] = {}
        half_of: dict[str, tuple[float | None, float]] = {}
        limit_of: dict[str, float] = {}
        for r in checks.read(FOUND):
            scores = [float(s) for s in r["largest_S"].split()]
            share_of.setdefault(r["place"], {})[float(r["r"])] = sum(s > raw[r["place"]] for s in scores) / len(scores)
        for p, found in share_of.items():
            limit = float(row_of(p, "depth-{}.tsv")["limit_r"]) - 2.5 * math.log10(raw[p] / 5)
            half = half_found(found)
            half_of[p], limit_of[p] = (half, found[max(found)]), limit
            got = ", ".join(f"{found[r]:.2f} at {r}" for r in sorted(found))
            gap = "outside the magnitudes tried" if half is None else f"{half:.2f}, off by {half - limit:+.2f}"
            lines.append(f"  {p}: {got}; half {gap} from {limit:.2f}")
        agree = sum(map(depth_agrees, half_of.values(), limit_of.values(), strict=True))
        lines.append(f"  within {DEPTH_MAG} mag: {agree} of {len(half_of)}")
    if TARGETS.exists():
        flagged = {r["place"]: r["flagged"] == "1" for r in checks.read(FLAGS)}
        rows = []
        for r in checks.read(TARGETS):
            some = pool[r["place"]]
            z = (float(r["largest_S"]) - statistics.fmean(some)) / statistics.stdev(some)
            rows.append((z, r, share(everything, z)))
        rows.sort(key=lambda t: -t[0])
        passed = [t for t in rows if t[2] <= level and t[1]["place"] not in unlike]
        lines.append(f"target cells open: {len(rows)}; over the bar: {len(passed)}")
        tenth = level_bar(everything, 0.1)
        high = sum(t[0] > tenth for t in rows)
        lines.append(f"  over the pool's bar at 0.1: {high}, where {0.1 * len(rows):.1f} are expected of noise")
        for name, want in (("no star or galaxy near", False), ("star or galaxy near", True)):
            group = [t for t in rows if flagged[t[1]["place"]] == want]
            count = sum(t in passed for t in group)
            lines.append(f"  {name}: {len(group)} places, {count} over the bar, highest {group[0][0]:.2f}")
        lines.append("the ten highest: place, S, sd over the place's mean, share of the pool, distance in au")
        lines += [f"  {r['place']} {r['largest_S']} {z:.2f} {p:.1e} {r['distance_au']}" for z, r, p in rows[:10]]
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    if argv[:1] == ["sample"] and len(argv) == 1:
        print(*sample())
    elif argv[:1] == ["bodies"] and len(argv) == 2:
        bodies_stage(Path(argv[1]))
    elif argv[:1] == ["report"] and argv[1:] in ([], ["--check"]):
        text, path = report_text(), TABLES / "places.txt"
        if argv[1:]:
            return int(text != path.read_text())
        path.write_text(text)
        print(text, end="")
    elif len(argv) == 4 and argv[0] in ("flags", "nulls", "open"):
        stage = {"flags": flags_stage, "nulls": nulls_stage, "open": open_stage}[argv[0]]
        stage({"ccd3": Path(argv[1]), "ccd4": Path(argv[2])}, Path(argv[3]))
    else:
        raise SystemExit(__doc__)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
