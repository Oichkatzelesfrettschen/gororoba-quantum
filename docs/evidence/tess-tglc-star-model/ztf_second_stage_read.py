"""Read the ZTF stacks of the admitted TESS places: flags, pooled null, depth, and the target cells last.

Usage: ztf_second_stage_read.py flags BINNED3 BINNED4 TABLES
       ztf_second_stage_read.py masks STORE
       ztf_second_stage_read.py nulls BINNED3 BINNED4 STORE
       ztf_second_stage_read.py bodies STORE
       ztf_second_stage_read.py sample
       ztf_second_stage_read.py open BINNED3 BINNED4 STORE
       ztf_second_stage_read.py report [--check]

flags   the brightest star and galaxy near each place's TESS track, from Gaia DR3 and the 2MASS extended sources at
        IRSA; writes ztf-second-stage/places-flags.tsv. TABLES holds ccd3 and ccd4, each with its tess-vectors.json
masks   the band of masked pixels of every cutout, by place, and the pixels that crowd at the least value left once
        it is masked; writes ztf-second-stage/places-masks.tsv
nulls   every null cell of every place with its coverage, from STORE, less the cells near another place's target;
        writes ztf-second-stage/places-nulls.tsv.gz
sample  the places that take injections, printed for ztf_second_stage_stack.py
bodies  the injected bodies of those places; writes ztf-second-stage/places-bodies.tsv
open    the target cell of every place, computed for the first time; writes ztf-second-stage/places-targets.tsv. It
        stops unless the prediction, the flags, the nulls, the bodies and the code are committed as they stand, and
        when the nulls refute the pool; a place whose own null cannot be read stays closed
report  the reading of those tables; writes ztf-second-stage/places.txt, or with --check compares it

The record is PREDICTIONS-ztf-second-stage-places.md.
"""

from __future__ import annotations

import bisect
import csv
import gzip
import hashlib
import io
import math
import statistics
import subprocess
import sys
import time
import urllib.parse
from dataclasses import dataclass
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

import parallel  # noqa: E402
from tess import orbit_family, orbit_scan  # noqa: E402

TABLES = depth.TABLES
FLAGS, NULLS, MASKS = (TABLES / f"places-{n}" for n in ("flags.tsv", "nulls.tsv.gz", "masks.tsv"))
FOUND, TARGETS = TABLES / "places-bodies.tsv", TABLES / "places-targets.tsv"
RECORD = HERE / "PREDICTIONS-ztf-second-stage-places.md"
CODE = [Path(str(m.__file__)) for m in (stack, checks, depth, driver, driver.fetch, tail, orbit_family, orbit_scan)]
TAP = "https://irsa.ipac.caltech.edu/TAP/sync"
STAR_G, GALAXY_K, NEAR_PX = 12.0, 12.0, 2.0
PIXEL = 21.0
FAMILY = 0.05
COVERED, WELL_COVERED = 0.5, 0.8
SLOPE_ERRORS = 3.0  # a slope of the scores on coverage past so many standard errors keeps the well covered cells alone
CELLS = 60  # a place with fewer covered null cells has too few of its own to scale its target by
RING, RING_ERRORS = 110.0, 3.0  # the eight cells about a target must pass the pool's 0.1 bar as often as the others do
LOW, STRAY = (
    50,
    9,
)  # pixels of a masked cutout within 1.0 of its least, or of its tenth least, that betray a band missed
CLEAR = 60.0  # arcsec at T0 from another place's target to the middle of a null cell: two discs of 24 and 12 more
EVERY = 12  # one place in so many takes injections, in order of depth
CROWD, CROWDED = 7, 5  # cells of a place over the pool's 1 percent bar that make its null unlike; most such places
DEPTH_MAG = 0.2
TRIES, WAIT_S = 6, 20.0

Pool = dict[str, list[tuple[float, float, bool]]]  # each null cell's coverage and score, and whether it is in the ring


@dataclass(frozen=True)
class Nulls:
    """The null cells as the record reads them."""

    least: float  # the coverage a cell needs
    errors: float  # the slope of the scaled scores on coverage, in its standard errors
    scores: dict[str, list[float]]  # by place, those with enough cells
    pool: list[float]  # each cell scaled by the others of its place
    over: dict[str, int]  # cells of a place over the pool's bar at 0.01
    thin: list[str]  # places with too few cells
    unlike: list[str]  # places with too many cells over that bar
    unmasked: list[str]  # places with a cutout whose masked pixels were missed, or with no audit of their cutouts
    ring: tuple[int, int]  # cells beside a target over the pool's bar at 0.1, and all of them
    ring_errors: float  # their excess over the other cells of the same places, in standard errors

    @property
    def closed(self) -> set[str]:
        return {*self.thin, *self.unlike, *self.unmasked}

    def refusal(self) -> str:
        """Why no target is read, or nothing."""
        try:
            level_bar(self.pool, FAMILY / len(new_places()))
        except ValueError as error:
            return f"no target could pass: {error}"
        if len(self.unlike) > CROWDED:
            return f"{len(self.unlike)} places have a null unlike the others'"
        if not self.ring[1]:
            return "no cell beside a target is covered"
        if abs(self.ring_errors) > RING_ERRORS:
            return f"the cells beside the targets stand {self.ring_errors:+.1f} standard errors off the others"
        return ""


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
    held = np.array(values)
    n = len(held)
    rest = np.broadcast_to(held, (n, n))[~np.eye(n, dtype=bool)].reshape(n, n - 1)
    out: list[float] = ((held - rest.mean(1)) / rest.std(1, ddof=1)).tolist()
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
    """The null cells of each place covered at COVERED."""
    out: Pool = {}
    with gzip.open(NULLS, "rt") as handle:
        for r in csv.DictReader(handle, delimiter="\t"):
            if float(r["coverage"]) >= COVERED:
                ring = math.hypot(float(r["cell_x"]), float(r["cell_y"])) <= RING
                out.setdefault(r["place"], []).append((float(r["coverage"]), float(r["largest_S"]), ring))
    return out


def slope_errors(pairs: list[tuple[float, float]]) -> float:
    """The slope of the second on the first over its standard error; 0 where the first does not vary."""
    x, y = np.array(pairs).T
    if np.ptp(x) == 0:
        return 0.0
    r = float(np.corrcoef(x, y)[0, 1])
    return r * math.sqrt((len(x) - 2) / (1 - r * r))


def ring_excess(places: list[list[tuple[bool, bool]]]) -> float:
    """How far the cells beside the targets pass a bar more often than the others of their places, in standard errors.

    Each place gives [beside, over] of its cells. The error comes from the spread over places, since neighboring cells
    share pixels and are no independent draws."""
    excess = []
    for cells in places:
        beside, others = ([over for ring, over in cells if ring == want] for want in (True, False))
        if beside and others:
            excess.append(sum(beside) - len(beside) * sum(others) / len(others))
    if len(excess) < 2 or np.ptp(excess) == 0:
        return 0.0 if not any(excess) else math.inf
    return float(np.sum(excess) / (np.std(excess, ddof=1) * math.sqrt(len(excess))))


def judged() -> Nulls:
    """The pool under the record's rules: masks, coverage, cells a place, and places unlike the others."""
    audited = {r["place"] for r in checks.read(MASKS) if int(r["images"]) and int(r["most_low"]) <= LOW}
    unmasked = [p for p in new_places() if p not in audited]
    cells, least, errors = {p: some for p, some in read_nulls().items() if p in audited}, COVERED, 0.0
    for least in (COVERED, WELL_COVERED):
        kept = {p: [cell for cell in some if cell[0] >= least] for p, some in cells.items()}
        kept = {p: some for p, some in kept.items() if len(some) >= CELLS}
        scaled = {p: without_each([cell[1] for cell in some]) for p, some in kept.items()}
        pairs = [(cell, z) for p in kept for cell, z in zip(kept[p], scaled[p], strict=True)]
        if not pairs:
            raise SystemExit(f"no place has {CELLS} null cells covered at {least}")
        if least == COVERED:
            errors = slope_errors([(cell[0], z) for cell, z in pairs])
            if abs(errors) <= SLOPE_ERRORS:
                break
    pool = [z for _, z in pairs]
    one, tenth = level_bar(pool, 0.01), level_bar(pool, 0.1)
    beside = [[(cell[2], z > tenth) for cell, z in zip(kept[p], scaled[p], strict=True)] for p in kept]
    ring = [over for some in beside for near, over in some if near]
    over = {p: sum(z > one for z in some) for p, some in scaled.items()}
    return Nulls(
        least,
        errors,
        {p: [cell[1] for cell in some] for p, some in kept.items()},
        pool,
        over,
        [p for p in new_places() if p not in kept and p not in unmasked],
        [p for p, n in over.items() if n >= CROWD],
        unmasked,
        (sum(ring), len(ring)),
        ring_excess(beside),
    )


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


def targets_near(geo: Any, others: list[Any]) -> np.ndarray:
    """Where the targets of other places stand at T0 in this place's cells, in arcsec from its own."""
    now = np.array([stack.T0])
    sky = np.concatenate([stack.unit(*o.radec(o.ground(o.reference, now))) for o in others])
    here: np.ndarray = geo.plane(sky[sky @ geo.n0 > 0.99]) - geo.ground(geo.reference, now)
    return here


def nulls_stage(binned: dict[str, Path], store: Path) -> None:
    lines = ["place\tcell_x\tcell_y\tcoverage\tlargest_S"]
    geos = {label: driver.geometry(label, store, binned) for label in new_places()}
    dropped = 0
    for label, geo in geos.items():
        folder = store / label
        near = targets_near(geo, [g for p, g in geos.items() if p != label])
        cells = [r for r in checks.read(folder / "place-cells.tsv") if (r["cell_x"], r["cell_y"]) != ("0", "0")]
        clear = [r for r in cells if not is_near((float(r["cell_x"]), float(r["cell_y"])), near)]
        dropped, cells = dropped + len(cells) - len(clear), clear
        rows = [r for r in checks.read(folder / "place-frames.csv", ",") if stacked(folder / "frames", r)]
        covered = tail.coverage(geo, rows, [(float(r["cell_x"]), float(r["cell_y"])) for r in cells])
        for r, c in zip(cells, covered, strict=True):
            if r["largest_S"] != "uncovered":
                lines.append(f"{label}\t{r['cell_x']}\t{r['cell_y']}\t{c:.3f}\t{r['largest_S']}")
    # no time stamp, so that the same cells give the same bytes
    NULLS.write_bytes(gzip.compress(("\n".join(lines) + "\n").encode(), mtime=0))
    print(f"{len(lines) - 1} cells of {len(geos)} places; {dropped} left out near the target of another place")


def is_near(cell: tuple[float, float], targets: np.ndarray) -> bool:
    return bool((np.hypot(*(targets - cell).T) <= CLEAR).any())


def stacked(frames: Path, row: dict[str, str]) -> bool:
    """Whether the stack reads this image: it needs the PSF file as well."""
    return all((frames / name).exists() for name in stack.names(row)[1])


def low_left(data: np.ndarray) -> int:
    """The pixels that crowd within 1.0 of the least value, or of the tenth least, whichever holds more.

    It knows nothing of the rule that finds the band. A band that rule missed leaves hundreds here; the second start
    looks past a few stray pixels below such a band."""
    seen = data[np.isfinite(data)]
    if len(seen) <= STRAY:
        return 0
    ranked = np.partition(seen, (0, STRAY))
    return max(int(((seen >= start) & (seen <= start + 1.0)).sum()) for start in (ranked[0], ranked[STRAY]))


def band_of(path: Path) -> tuple[float, float, float, int]:
    """Width of the band of masked pixels of a cutout, the gap above it, the share it fills, and low_left without it."""
    with stack.fits.open(path) as hdus:
        data = next(np.array(h.data) for h in hdus if h.data is not None and h.data.ndim == 2)
    after = driver.without_fill(data)
    masked, left = np.isnan(after) & np.isfinite(data), low_left(after)
    if not masked.any():
        return 0.0, math.inf, 0.0, left
    band = data[masked]
    gap = math.inf if masked.all() else float(np.nanmin(data[~masked]) - band.max())
    return float(np.ptp(band)), gap, float(masked.mean()), left


def masks_stage(store: Path) -> None:
    out = []
    for label in new_places():
        images = [n for n in sorted((store / label / "frames").glob("*scimrefdiffimg*")) if n.suffix != ".part"]
        bands = parallel.ordered_map(band_of, images)
        with_band = [b for b in bands if b[2]]
        widest, least = max((b[0] for b in with_band), default=0.0), min((b[1] for b in with_band), default=math.inf)
        entry = {"place": label, "images": len(images), "with_band": len(with_band), "widest": f"{widest:.4f}"}
        share, left = max((b[2] for b in bands), default=0.0), max((b[3] for b in bands), default=0)
        out.append({**entry, "least_gap": f"{least:.3f}", "most_masked": f"{share:.3f}", "most_low": left})
    depth.write(MASKS, out)
    held, total = (sum(int(str(r[k])) for r in out) for k in ("with_band", "images"))
    print(f"{held} of {total} cutouts carry a band")


def sample() -> list[str]:
    """One place in EVERY, from the shallowest to the deepest by the depth tables."""
    ranked = sorted(new_places(), key=lambda p: (float(row_of(p, "depth-{}.tsv")["limit_r"]), p))
    return ranked[::EVERY]


def bodies_stage(store: Path) -> None:
    out = []
    for label in sample():
        for magnitude in driver.BODIES:
            rows = checks.read(driver.output((label, magnitude), store))
            scores = " ".join(r["largest_S"] for r in rows)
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
    lists = [TABLES / name.format(ccd) for ccd in checks.KNOWN for name in ("depth-{}.tsv", "places-{}-forward.tsv")]
    if missing := committed([RECORD, FLAGS, MASKS, NULLS, FOUND, *lists, Path(__file__).resolve(), *CODE]):
        raise SystemExit(f"the target cells stay closed: {', '.join(missing)} not committed as it stands")
    nulls = judged()
    labels, out = [label for label in new_places() if label not in nulls.closed], []
    if why := nulls.refusal():
        raise SystemExit(f"the target cells stay closed: {why}")
    for (label, _), _, refits in driver.prepared([(label, None) for label in labels], store, binned):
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
        if found[a] >= 0.5 >= found[b] and found[a] > found[b]:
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
    nulls = judged()
    pool, everything, places = nulls.scores, nulls.pool, new_places()
    level = FAMILY / len(places)
    bar, one = level_bar(everything, level), level_bar(everything, 0.01)
    lines = [
        f"{len(places)} places, {len(pool)} of them in the pool with {len(everything)} null cells "
        f"covered at {nulls.least}",
        f"slope of the scores on coverage: {nulls.errors:+.1f} standard errors",
        f"places with a missed band of masked pixels or no audit: {', '.join(nulls.unmasked) or 'none'}",
        f"places with fewer than {CELLS} such cells: {', '.join(nulls.thin) or 'none'}",
        f"pooled bar at {FAMILY} / {len(places)}: {bar:.2f} sd over a place's mean; at 0.01: {one:.2f}",
        f"highest pooled cells: {', '.join(f'{z:.2f}' for z in sorted(everything)[:-7:-1])}",
    ]
    images = {r["place"]: int(r["images"]) for r in checks.read(MASKS)}
    listed = {p: sum(int(row_of(p, "depth-{}.tsv")[f"{b}_images"]) for b in "rg") for p in places}
    short = [f"{p} by {listed[p] - images.get(p, 0)}" for p in places if images.get(p, 0) != listed[p]]
    lines.append(
        f"cutouts: {sum(images.values())} of {sum(listed.values())} listed; short: {', '.join(short) or 'none'}"
    )
    lines.append(
        f"most cells of a place over the bar at 0.01: {max(nulls.over.values())}; places with {CROWD} or more: "
    )
    lines[-1] += ", ".join(nulls.unlike) or "none"
    beside = f"{nulls.ring[0]} of {nulls.ring[1]} over the bar at 0.1, {nulls.ring_errors:+.1f} standard errors off"
    lines.append(f"cells beside a target: {beside}")
    lines.append(f"targets: {nulls.refusal() or 'may be opened'}")
    raw = {p: statistics.fmean(v) + bar * statistics.stdev(v) for p, v in pool.items()}
    low, middle, high = min(raw.values()), statistics.median(raw.values()), max(raw.values())
    lines.append(f"bar in S: least {low:.2f}, median {middle:.2f}, most {high:.2f}")
    if FOUND.exists():
        lines.append("injected bodies over the place's bar, and the magnitude of half against the one from metadata")
        share_of: dict[str, dict[float, float]] = {}
        half_of: dict[str, tuple[float | None, float]] = {}
        limit_of: dict[str, float] = {}
        for r in (r for r in checks.read(FOUND) if r["place"] in pool):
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
        flags = {r["place"]: r for r in checks.read(FLAGS)}
        rows, bare = [], []
        for r in checks.read(TARGETS):
            if r["largest_S"] == "uncovered":
                bare.append(r["place"])
                continue
            some = pool[r["place"]]
            z = (float(r["largest_S"]) - statistics.fmean(some)) / statistics.stdev(some)
            rows.append((z, r, share(everything, z)))
        rows.sort(key=lambda t: -t[0])
        passed = [t for t in rows if t[2] <= level]
        lines.append(
            f"target cells open: {len(rows)}; over the bar: {len(passed)}; uncovered: {', '.join(bare) or 'none'}"
        )
        tenth = level_bar(everything, 0.1)
        high = sum(t[0] > tenth for t in rows)
        lines.append(f"  over the pool's bar at 0.1: {high}, where {0.1 * len(rows):.1f} are expected of noise")
        groups = {
            name: [t for t in rows if flags[t[1]["place"]]["flagged"] == flag]
            for name, flag in (("no star or galaxy near", "0"), ("star or galaxy near", "1"))
        }
        groups["  a star"] = [t for t in groups["star or galaxy near"] if flags[t[1]["place"]]["star_G"] != "-"]
        groups["  a galaxy alone"] = [t for t in groups["star or galaxy near"] if t not in groups["  a star"]]
        for name, group in groups.items():
            highest = f", highest {group[0][0]:.2f}" if group else ""
            lines.append(f"  {name}: {len(group)} places, {sum(t in passed for t in group)} over the bar{highest}")
        lines.append("the ten highest: place, S, sd over the place's mean, share of the pool, distance in au")
        lines += [f"  {r['place']} {r['largest_S']} {z:.2f} {p:.1e} {r['distance_au']}" for z, r, p in rows[:10]]
    depths = [TABLES / f"depth-{ccd}.tsv" for ccd in checks.KNOWN]
    lines.append("sha256 of the tables read")
    lines += [
        f"  {t.name} {hashlib.sha256(t.read_bytes()).hexdigest()}"
        for t in (*depths, FLAGS, MASKS, NULLS, FOUND, TARGETS)
        if t.exists()
    ]
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    if argv[:1] == ["sample"] and len(argv) == 1:
        print(*sample())
    elif argv[:1] in (["bodies"], ["masks"]) and len(argv) == 2:
        (bodies_stage if argv[0] == "bodies" else masks_stage)(Path(argv[1]))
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
