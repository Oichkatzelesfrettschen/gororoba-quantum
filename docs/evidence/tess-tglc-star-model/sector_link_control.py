"""Test the linking of two TESS sectors on catalogued bodies, and count how often false peaks link by chance.

  sector_link_control.py inputs BINNED3 BINNED4   fetch the tracks from JPL Horizons and derive the lists; needs the
                                                  network and the wcs.txt of both CCDs of sector 19 camera 1
  sector_link_control.py run                link and write sector-linking/links.tsv and links.txt
  sector_link_control.py check              the same, compared with the retained files
  sector_link_control.py dense              compare the links of a sample with a denser search, and write dense.txt
  sector_link_control.py grid               search the pairs without a link on a plain grid, and write grid.txt
  sector_link_control.py parts              link every eleventh same-body pair with one part of the test left out in
                                            turn, and write parts.txt

The record is sector-linking/PREDICTIONS.md. Nothing here draws a random number: the errors of a detection are those
the search made on its own planted bodies, taken in turn.
"""

from __future__ import annotations

import csv
import gzip
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "gororoba_quantum")]
import parallel  # noqa: E402
from tess import sector_link  # noqa: E402

OUT = HERE / "sector-linking"
TRACKS, PEAKS, ERRORS = OUT / "tracks.json.gz", OUT / "false-peaks.tsv", OUT / "errors.tsv"
HORIZONS = "https://ssd.jpl.nasa.gov/api/horizons.api"
MIDDLE = {"19": 1828.636, "20": 1855.7, "59": 2923.5, "73": 3299.0}  # BTJD; the last three to half a day
STEPS = np.array([-12.0, -6.0, 0.0, 6.0, 12.0])
PAIRS = ("20", "59", "73")
PIXEL = 21.0
HAN = 0.05 * PIXEL  # arcsec a day, the scatter of the published test
LEVEL = 4.0
NEAR_PX, PLANT_SCORE = 2.0, 5.5
SHIFT = 7  # the error of the second sector is that of a planted body so many places down the list
OTHER_SHIFTS = (1, 37)
TOP = 250
EVEN = 1.1673039782614187 ** -np.arange(1.0, 5.0)  # the steps of an even spread in four dimensions
DENSE = sector_link.Search((14.0, 17.0, 20.0, 25.0, 31.0, 38.0, 47.0, 60.0, 80.0, 120.0, 250.0, 600.0), 61, 121)
REACH = 150.0  # arcsec a day; a pair farther than this from every start is not fitted


def table(path: Path) -> list[dict[str, str]]:
    opener: Any = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def write(path: Path, rows: list[dict[str, Any]]) -> None:
    with path.open("w", newline="") as handle:
        out = csv.DictWriter(handle, list(rows[0]), delimiter="\t", lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def moments() -> np.ndarray:
    return np.concatenate([MIDDLE[s] + STEPS for s in MIDDLE])


def horizons(command: str, kind: str, center: str) -> list[list[str]]:
    query = {
        "format": "json",
        "COMMAND": f"'{command}'",
        "OBJ_DATA": "NO",
        "MAKE_EPHEM": "YES",
        "EPHEM_TYPE": kind,
        "CENTER": f"'{center}'",
        "TLIST": " ".join(f"'{2457000.0 + t:.4f}'" for t in moments()),
        "CSV_FORMAT": "YES",
    }
    if kind == "OBSERVER":
        query |= {"TIME_TYPE": "TT", "QUANTITIES": "'1,9,20'", "ANG_FORMAT": "DEG", "EXTRA_PREC": "YES"}
    else:
        query |= {"REF_PLANE": "FRAME", "OUT_UNITS": "AU-D", "VEC_TABLE": "1"}
    request = urllib.request.Request(
        f"{HORIZONS}?{urllib.parse.urlencode(query)}", headers={"User-Agent": "sector-link/1"}
    )
    time.sleep(1.0)
    with urllib.request.urlopen(request, timeout=120) as answer:
        text = json.loads(answer.read())["result"]
    if "$$SOE" not in text:
        raise SystemExit(f"{command}: {text[-300:]}")
    lines = text.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()
    return [[v.strip() for v in line.split(",")] for line in lines]


def sectors() -> dict[str, sector_link.Sector]:
    held = np.array(json.loads(gzip.decompress(TRACKS.read_bytes()))["observer"]).reshape(len(MIDDLE), len(STEPS), 3)
    return {s: sector_link.Sector(MIDDLE[s] + STEPS, held[k]) for k, s in enumerate(MIDDLE)}


def unit(ra: np.ndarray, dec: np.ndarray) -> np.ndarray:
    a, d = np.radians(ra), np.radians(dec)
    return np.stack([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)], -1)


def trial_motion(line: np.ndarray, distance: np.ndarray, speed: np.ndarray, sector: sector_link.Sector) -> np.ndarray:
    """Mean motion of a trial of the search: a distance and a transverse velocity east and north, no radial one."""
    east, north = sector_link.frame(line)
    r = sector.observer[sector.middle] + distance[:, None] * line
    v = speed[:, :1] * east + speed[:, 1:] * north
    return sector_link.motion(sector_link.seen(r, v, sector, distance), sector)


def inputs(frames: dict[str, Path]) -> None:
    from astropy.io import fits
    from astropy.wcs import WCS

    OUT.mkdir(exist_ok=True)
    bodies = {
        r["horizons_command"]: r["name"]
        for d in ("blind-s19-ccd3", "blind-s19-ccd")
        for r in table(HERE / d / "known-bodies.tsv")
    }
    if not TRACKS.exists():
        observer = [[float(v) for v in row[2:5]] for row in horizons("-95", "VECTORS", "500@0")]
        tracks = {}
        for command, name in bodies.items():
            rows = horizons(command, "OBSERVER", "500@-95")
            tracks[name] = [[float(row[3]), float(row[4]), float(row[-3])] for row in rows]
        text = json.dumps({"observer": observer, "tracks": tracks}, separators=(",", ":"))
        TRACKS.write_bytes(gzip.compress(text.encode(), mtime=0))
    first = sectors()["19"]
    out: list[dict[str, Any]] = []
    # the lists of both CCDs take the sky of the first, so that they stand for two searches of one field
    wcs = WCS(fits.Header.fromstring((frames["ccd3"] / "wcs.txt").read_text()))
    for ccd in frames:
        source = HERE / f"blind-s19-{ccd}" / "V4"

        def sky(rows: list[dict[str, str]], wcs: Any = wcs) -> tuple[np.ndarray, np.ndarray]:
            world = wcs.all_pix2world(np.array([[float(r["column"]), float(r["row"])] for r in rows]), 1)
            return world[:, 0], world[:, 1]

        found = [r for r in table(source / "peaks-shells-reverse.tsv.gz") if r["statistic"] == "snr"]
        found = sorted(found, key=lambda r: -float(r["value"]))[:TOP]
        for r, ra, dec in zip(found, *sky(found), strict=True):
            keep = {k: r[k] for k in ("column", "row", "value", "delta_au", "v_east_au_day", "v_north_au_day")}
            out.append({"ccd": ccd, **keep, "ra_deg": f"{ra:.6f}", "dec_deg": f"{dec:.6f}"})
        if ccd == "ccd3":
            write(ERRORS, planted_errors(source, sky, first))
    write(PEAKS, out)
    print(f"{len(bodies)} bodies, {len(out)} false peaks, {len(table(ERRORS))} planted bodies found")


def planted_errors(source: Path, sky: Any, sector: sector_link.Sector) -> list[dict[str, Any]]:
    """What the search got wrong on each planted body it found: its place in pixels and its mean motion."""
    peaks = [
        r
        for r in table(source / "peaks-shells-grid7.tsv.gz")
        if r["statistic"] == "snr" and float(r["value"]) >= PLANT_SCORE
    ]
    spot = np.array([[float(r["column"]), float(r["row"])] for r in peaks])
    out = []
    for r in table(source / "injections-grid7.tsv"):
        gap = np.abs(spot - [float(r["column"]), float(r["row"])]).max(1)
        near = np.flatnonzero(gap <= NEAR_PX)
        if not len(near):
            continue
        best = peaks[max(near, key=lambda k: float(peaks[k]["value"]))]
        line = unit(*sky([r]))
        true = trial_motion(line, np.array([float(r["delta_au"])]), np.zeros((1, 2)), sector)[0]
        speed = np.array([[float(best["v_east_au_day"]), float(best["v_north_au_day"])]])
        read = trial_motion(line, np.array([float(best["delta_au"])]), speed, sector)[0]
        entry: dict[str, Any] = {
            "column": r["column"],
            "row": r["row"],
            "planted_au": r["delta_au"],
            "score": best["value"],
        }
        entry |= {"d_column": int(best["column"]) - int(r["column"]), "d_row": int(best["row"]) - int(r["row"])}
        out.append({**entry, "d_east": f"{read[0] - true[0]:.3f}", "d_north": f"{read[1] - true[1]:.3f}"})
    return out


def linked(task: tuple[np.ndarray, np.ndarray, str, sector_link.Search]) -> np.ndarray:
    """Chi-square at one arcsec a day of each pair, infinite where the ladder is out of reach."""
    lines, rates, other, search = task
    held = sectors()
    both = (held["19"], held[other])
    out = np.full(len(lines), np.inf)
    with np.errstate(all="ignore"):
        near = np.flatnonzero(sector_link.reach(lines, rates, both) < REACH)
        if len(near):
            out[near] = sector_link.link(lines[near], rates[near], HAN, both, LEVEL, search)[0] * HAN**2
    return out


def fitted(task: tuple[np.ndarray, np.ndarray, str, sector_link.Search]) -> tuple[np.ndarray, np.ndarray]:
    lines, rates, other, search = task
    with np.errstate(all="ignore"):
        return sector_link.link(lines, rates, HAN, (sectors()["19"], sectors()[other]), LEVEL, search)


def link_all(
    lines: np.ndarray, rates: np.ndarray, other: str, search: sector_link.Search = sector_link.SEARCH
) -> np.ndarray:
    size = 100 if search == sector_link.SEARCH else 8
    tasks = [(lines[i : i + size], rates[i : i + size], other, search) for i in range(0, len(lines), size)]
    return np.concatenate(parallel.ordered_map(linked, tasks, min_items=2))


def moved(line: np.ndarray, off: np.ndarray) -> np.ndarray:
    """A direction moved by arcsec east and north."""
    east, north = sector_link.frame(line)
    out = line + (off[..., :1] * east + off[..., 1:] * north) / sector_link.AS
    return np.asarray(out / np.linalg.norm(out, axis=-1, keepdims=True))


def turned(line: np.ndarray, angle: float) -> np.ndarray:
    """Directions turned about the pole of the ecliptic by an angle in radians, eastward."""
    pole = sector_link.POLE
    along = (line @ pole)[:, None] * pole
    return np.asarray(line * np.cos(angle) + np.cross(pole, line) * np.sin(angle) + along * (1 - np.cos(angle)))


def longitude(line: np.ndarray) -> np.ndarray:
    """Ecliptic longitude in radians."""
    across = np.cross(sector_link.POLE, [1.0, 0.0, 0.0])
    return np.asarray(np.arctan2(line @ across, line[..., 0]))


def known() -> tuple[list[str], np.ndarray, np.ndarray]:
    """The bodies whose true orbit the linker allows: names, middle directions and motions by sector."""
    held, tracks = sectors(), json.loads(gzip.decompress(TRACKS.read_bytes()))["tracks"]
    table_ = np.array(list(tracks.values())).reshape(len(tracks), len(MIDDLE), len(STEPS), 3)
    lines = unit(table_[..., 0], table_[..., 1])
    rates = np.stack([sector_link.motion(lines[:, k], held[s]) for k, s in enumerate(MIDDLE)], 1)
    middle = lines[:, :, len(STEPS) // 2]
    far = table_[:, :, len(STEPS) // 2, 2]
    r = [held[s].observer[len(STEPS) // 2] + far[:, k, None] * middle[:, k] for k, s in enumerate(MIDDLE)]
    gone = MIDDLE["59"] - MIDDLE["19"] - (far[:, 2] - far[:, 0]) / sector_link.LIGHT
    with np.errstate(all="ignore"):
        good = sector_link.allowed(r[0], sector_link.lambert(r[0], r[2], gone))
    return [n for n, g in zip(tracks, good, strict=True) if g], middle[good], rates[good]


def true_orbit(other: str) -> np.ndarray:
    """The linker's two numbers for each body of known(), [1 / distance, radial speed], from the Horizons distances."""
    tracks = json.loads(gzip.decompress(TRACKS.read_bytes()))["tracks"]
    names, lines, _ = known()
    k, middle = list(MIDDLE).index(other), len(STEPS) // 2
    far = np.array([[tracks[n][len(STEPS) * j + middle][2] for j in (0, k)] for n in names])
    first, second = sectors()["19"], sectors()[other]
    moved_ = second.observer[middle] - first.observer[middle]
    shift = (lines[:, 0] + lines[:, k]) @ moved_ / 2
    speed = (far[:, 1] - far[:, 0] + shift) / (second.times[middle] - first.times[middle])
    return np.stack([1 / far[:, 0], speed], 1)


def planted() -> np.ndarray:
    """The errors of the search, [body, (column, row, east, north)]."""
    return np.array([[float(r[k]) for k in ("d_column", "d_row", "d_east", "d_north")] for r in table(ERRORS)])


def same_body(other: str, shift: int = SHIFT, spread: bool = True, motion: bool = True) -> tuple[Any, Any]:
    """Each body with each error, the second sector taking the error some places down the list. A planted body sits on
    a whole pixel and a real one anywhere in it, so an even spread of places in the pixel is added; `spread` and
    `motion` leave out that and the errors of motion."""
    names, lines, rates = known()
    errors, k = planted(), list(MIDDLE).index(other)
    n, m = len(names), len(errors)
    i, e = (v.ravel() for v in np.meshgrid(np.arange(n), np.arange(m), indexing="ij"))
    within = (np.mod(np.arange(len(i))[:, None] * EVEN, 1.0) - 0.5) * spread
    first, second = errors[e], errors[(e + shift) % m]
    places = (
        moved(lines[i, 0], (first[:, :2] + within[:, :2]) * PIXEL),
        moved(lines[i, k], (second[:, :2] + within[:, 2:]) * PIXEL),
    )
    motions = np.concatenate([rates[i, 0] + first[:, 2:] * motion, rates[i, k] + second[:, 2:] * motion], 1)
    return np.stack(places, 1), motions


def pair_sets(other: str) -> tuple[dict[str, tuple[np.ndarray, np.ndarray]], float]:
    """The sets of pairs of sector 19 with another: directions and motions; and how far the bodies move, in radians."""
    names, lines, rates = known()
    held = sectors()
    peaks = {c: [r for r in table(PEAKS) if r["ccd"] == c] for c in ("ccd3", "ccd4")}

    def false_list(ccd: str, sector: sector_link.Sector, angle: float = 0.0) -> tuple[np.ndarray, np.ndarray]:
        """Places and motions of a list; with an angle, one entry a pixel, turned by it along the ecliptic."""
        got = peaks[ccd]
        if angle:
            got = list({(r["column"], r["row"]): r for r in reversed(got)}.values())
        line = unit(*(np.array([float(r[k]) for r in got]) for k in ("ra_deg", "dec_deg")))
        line = turned(line, angle) if angle else line
        speed = np.array([[float(r[k]) for k in ("v_east_au_day", "v_north_au_day")] for r in got])
        return line, trial_motion(line, np.array([float(r["delta_au"]) for r in got]), speed, sector)

    def crossed(front: tuple[np.ndarray, np.ndarray], back: tuple[np.ndarray, np.ndarray]) -> tuple[Any, Any]:
        p, q = (v.ravel() for v in np.meshgrid(np.arange(len(front[0])), np.arange(len(back[0])), indexing="ij"))
        return np.stack([front[0][p], back[0][q]], 1), np.concatenate([front[1][p], back[1][q]], 1)

    n = len(names)
    k = list(MIDDLE).index(other)
    a, b = (v.ravel() for v in np.meshgrid(np.arange(n), np.arange(n), indexing="ij"))
    a, b = a[a != b], b[a != b]
    step = longitude(lines[:, k]) - longitude(lines[:, 0])
    onward = float(np.median(np.mod(step + np.pi, 2 * np.pi) - np.pi))
    sets = {
        "same body": same_body(other),
        "two bodies": (np.stack([lines[a, 0], lines[b, k]], 1), np.concatenate([rates[a, 0], rates[b, k]], 1)),
        "two false peaks": crossed(false_list("ccd3", held["19"]), false_list("ccd4", held[other])),
    }
    # added after the first run: other pairings of the errors, and false lists without repeated pixels, the second
    # moved on by the median motion of the bodies, which puts more of its pairs on forward orbits
    sets |= {f"same body, errors {shift} apart": same_body(other, shift) for shift in OTHER_SHIFTS}
    sets["two false peaks, moved on"] = crossed(
        false_list("ccd3", held["19"], 1e-12), false_list("ccd4", held[other], onward)
    )
    return sets, onward


def run() -> tuple[str, list[dict[str, Any]]]:
    names, errors = known()[0], planted()
    n, m = len(names), len(errors)
    own = float(np.sqrt((errors[:, 2:] ** 2).mean()))
    text = [f"{n} bodies with an allowed orbit; {m} errors, {own:.3f} arcsec a day a component"]
    rows: list[dict[str, Any]] = []
    for other in PAIRS:
        sets, onward = pair_sets(other)
        text.append(f"sector {other}: the bodies move {np.degrees(onward):.2f} degrees in longitude, the median")
        for kind, (u, v) in sets.items():
            chi = link_all(u, v, other)
            for name, sigma in (("published", HAN), ("own", own)):
                hits = int((chi / sigma**2 < LEVEL).sum())
                share = f"{hits / len(chi):.2e}"
                row = {"sector": other, "pairs": kind, "scatter": name, "count": len(chi), "linked": hits}
                rows.append({**row, "share": share})
            if kind == "same body":
                missed = (chi / HAN**2 >= LEVEL).reshape(n, m).sum(1)
                worst = sorted(zip(missed, names, strict=True), reverse=True)[:3]
                listed = ", ".join(f"{x} {w}/{m}" for w, x in worst)
                text.append(f"sector {other}: bodies missed most at the published scatter: {listed}")
            print(rows[-2], rows[-1], flush=True)
    for r in rows:
        text.append(
            f"19 to {r['sector']}, {r['pairs']}, {r['scatter']} scatter: "
            f"{r['linked']} of {r['count']} linked, {r['share']}"
        )
    return "\n".join(text) + "\n", rows


def dense() -> str:
    """Every 23rd same-body pair, and of every seventh pair of false peaks in reach the 300 of least chi-square and an
    even sample of those without an allowed orbit, each linked twice."""
    text = []
    for other in PAIRS:
        sets = pair_sets(other)[0]
        for kind, stride in (("same body", 23), ("two false peaks", 7)):
            u, v = (s[::stride] for s in sets[kind])
            chi = link_all(u, v, other) / HAN**2
            if kind == "two false peaks":
                with np.errstate(all="ignore"):
                    near = sector_link.reach(u, v, (sectors()["19"], sectors()[other])) < REACH
                order = np.lexsort((np.arange(len(chi)), chi))
                none = np.flatnonzero(near & ~np.isfinite(chi))
                pick = np.r_[order[np.isfinite(chi[order])][:300], none[:: max(1, len(none) // 250)]]
                u, v, chi = u[pick], v[pick], chi[pick]
            fine = link_all(u, v, other, DENSE) / HAN**2
            lower, found = (fine < chi - 0.1) & (fine < 10), np.isfinite(fine) & ~np.isfinite(chi)
            text.append(
                f"19 to {other}, {kind}: {len(chi)} pairs, linked {(chi < LEVEL).sum()} and {(fine < LEVEL).sum()} "
                f"in the denser search, which is lower by over 0.1 below 10 in {lower.sum()} "
                f"and finds an allowed orbit where there was none in {found.sum()}"
            )
            print(text[-1], flush=True)
    return "\n".join(text) + "\n"


def parts() -> str:
    """Every eleventh same-body pair: the share that links as the test runs and with one part left out, and the median
    radial speed of the fits over the escape speed."""
    own, text = float(np.sqrt((planted()[:, 2:] ** 2).mean())), []
    free = sector_link.SEARCH._replace(limits=False)
    for other in PAIRS:
        for name, choice, search in (
            ("as run", {}, sector_link.SEARCH),
            ("no spread in the pixel", {"spread": False}, sector_link.SEARCH),
            ("no errors of motion", {"motion": False}, sector_link.SEARCH),
            ("no orbit limits", {}, free),
        ):
            u, v = (s[::11] for s in same_body(other, **choice))
            tasks = [(u[i : i + 50], v[i : i + 50], other, search) for i in range(0, len(u), 50)]
            found = parallel.ordered_map(fitted, tasks, min_items=2)
            chi, x = np.concatenate([c for c, _ in found]), np.concatenate([y for _, y in found])
            speed = np.nanmedian(np.abs(x[:, 1]) / np.sqrt(2 * sector_link.GM * x[:, 0]))
            shares = [f"{(chi * HAN**2 / s**2 < LEVEL).mean():.3f} at {s:.2f}" for s in (HAN, own)]
            text.append(f"19 to {other}, {name}: {len(chi)} pairs, {' and '.join(shares)}, median speed {speed:.2f}")
            print(text[-1], flush=True)
    return "\n".join(text) + "\n"


def gridded(task: tuple[np.ndarray, np.ndarray, str]) -> float:
    """Least chi-square of an allowed orbit of one pair on 300 distances by 121 radial speeds, then on 41 by 41 about
    the best. It shares the motions and the limits with the solver, and none of its search."""
    line, rate, other = task
    both, best, at = (sectors()["19"], sectors()[other]), np.inf, np.zeros(2)
    inverse, share = np.linspace(1 / sector_link.FAR, 1 / sector_link.NEAR, 300), np.linspace(-1.0, 1.0, 121)
    wide = np.array([inverse[1] - inverse[0], share[1] - share[0]])
    for _ in range(2):
        a, f = (v.ravel() for v in np.meshgrid(inverse, share, indexing="ij"))
        x = np.stack([a, f * np.sqrt(2 * sector_link.GM * a)], 1)
        u = np.broadcast_to(line, (len(x), 2, 3))
        with np.errstate(all="ignore"):
            miss = (sector_link.motions(x, u, both) - rate) / HAN
            r, v, *_ = sector_link.orbit(x, u, both)
            chi = np.where(sector_link.allowed(r, v), (miss * miss).sum(-1), np.inf)
        chi = np.where(np.isfinite(chi), chi, np.inf)
        if chi.min() < best:
            best, at = float(chi.min()), np.array([a[chi.argmin()], f[chi.argmin()]])
        if not np.isfinite(best):
            break
        inverse, share = (at[j] + 1.5 * wide[j] * np.linspace(-1, 1, 41) for j in (0, 1))
        inverse = np.clip(inverse, 1 / sector_link.FAR, 1 / sector_link.NEAR)
    return best


def grid() -> str:
    """The pairs that do not link, against the plain grid: every same-body pair of sector 20 and an even sample of about
    400 false pairs in reach; and about 100 same-body pairs that do link, to show what the grid finds."""
    text = []
    for other in PAIRS:
        sets, both = pair_sets(other)[0], (sectors()["19"], sectors()[other])
        for kind, stride in (("same body", 1 if other == "20" else 23), ("two false peaks", 7)):
            u, v = (s[::stride] for s in sets[kind])
            chi = link_all(u, v, other) / HAN**2
            with np.errstate(all="ignore"):
                near = sector_link.reach(u, v, both) < REACH
            linked_, missed = np.flatnonzero(chi < LEVEL), np.flatnonzero(near & (chi >= LEVEL))
            choices = {"with a link": linked_[:: max(1, len(linked_) // 100)]}
            choices["without"] = missed if kind == "same body" else missed[:: max(1, len(missed) // 400)]
            for name, pick in choices.items():
                tasks = [(u[k], v[k], other) for k in pick]
                least = np.array(parallel.ordered_map(gridded, tasks, min_items=2)) if tasks else np.zeros(0)
                text.append(f"19 to {other}, {kind} {name}: the grid links {(least < LEVEL).sum()} of {len(least)}")
                print(text[-1], flush=True)
    return "\n".join(text) + "\n"


def main(argv: list[str]) -> int:
    if argv[:1] == ["inputs"] and len(argv) == 3:
        inputs({"ccd3": Path(argv[1]), "ccd4": Path(argv[2])})
    elif argv == ["dense"]:
        (OUT / "dense.txt").write_text(dense())
    elif argv == ["grid"]:
        (OUT / "grid.txt").write_text(grid())
    elif argv == ["parts"]:
        (OUT / "parts.txt").write_text(parts())
    elif argv in (["run"], ["check"]):
        text, rows = run()
        if argv == ["check"]:
            same = text == (OUT / "links.txt").read_text()
            print("the retained text" if same else "NOT the retained text")
            return int(not same)
        write(OUT / "links.tsv", rows)
        (OUT / "links.txt").write_text(text)
        print(text, end="")
    else:
        raise SystemExit(__doc__)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
