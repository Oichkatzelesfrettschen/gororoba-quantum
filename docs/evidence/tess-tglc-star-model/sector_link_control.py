"""Test the linking of two TESS sectors on catalogued bodies, and count how often false peaks link by chance.

  sector_link_control.py inputs BINNED3 BINNED4   fetch the tracks from JPL Horizons and derive the lists; needs the
                                                  network and the wcs.txt of both CCDs of sector 19 camera 1
  sector_link_control.py run                link and write sector-linking/links.tsv and links.txt
  sector_link_control.py check              the same, compared with the retained files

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
TOP = 250
EVEN = 1.1673039782614187 ** -np.arange(1.0, 5.0)  # the steps of an even spread in four dimensions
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


def linked(task: tuple[np.ndarray, np.ndarray, str]) -> np.ndarray:
    """Chi-square at one arcsec a day of each pair, infinite where the ladder is out of reach."""
    lines, rates, other = task
    held = sectors()
    both = (held["19"], held[other])
    out = np.full(len(lines), np.inf)
    with np.errstate(all="ignore"):
        near = np.flatnonzero(sector_link.reach(lines, rates, both) < REACH)
        if len(near):
            out[near] = sector_link.link(lines[near], rates[near], 1.0, both)[0]
    return out


def link_all(lines: np.ndarray, rates: np.ndarray, other: str) -> np.ndarray:
    size = 100
    tasks = [(lines[i : i + size], rates[i : i + size], other) for i in range(0, len(lines), size)]
    return np.concatenate(parallel.ordered_map(linked, tasks, min_items=2))


def moved(line: np.ndarray, off: np.ndarray) -> np.ndarray:
    """A direction moved by arcsec east and north."""
    east, north = sector_link.frame(line)
    out = line + (off[..., :1] * east + off[..., 1:] * north) / sector_link.AS
    return np.asarray(out / np.linalg.norm(out, axis=-1, keepdims=True))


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


def run() -> tuple[str, list[dict[str, Any]]]:
    names, lines, rates = known()
    errors = np.array([[float(r[k]) for k in ("d_column", "d_row", "d_east", "d_north")] for r in table(ERRORS)])
    own = float(np.sqrt((errors[:, 2:] ** 2).mean()))
    text = [f"{len(names)} bodies with an allowed orbit; {len(errors)} errors, {own:.3f} arcsec a day a component"]
    held = sectors()
    peaks = {c: [r for r in table(PEAKS) if r["ccd"] == c] for c in ("ccd3", "ccd4")}

    def false_list(ccd: str, sector: sector_link.Sector) -> tuple[np.ndarray, np.ndarray]:
        got = peaks[ccd]
        line = unit(*(np.array([float(r[k]) for r in got]) for k in ("ra_deg", "dec_deg")))
        speed = np.array([[float(r[k]) for k in ("v_east_au_day", "v_north_au_day")] for r in got])
        return line, trial_motion(line, np.array([float(r["delta_au"]) for r in got]), speed, sector)

    rows: list[dict[str, Any]] = []
    for other in PAIRS:
        k = list(MIDDLE).index(other)
        n, m = len(names), len(errors)
        i, e = (v.ravel() for v in np.meshgrid(np.arange(n), np.arange(m), indexing="ij"))
        first, second = errors[e], errors[(e + SHIFT) % m]
        # a planted body sits on a whole pixel and a real one anywhere in it: an even spread of places in the pixel
        within = np.mod(np.arange(len(i))[:, None] * EVEN, 1.0) - 0.5
        true_lines = np.stack(
            [
                moved(lines[i, 0], (first[:, :2] + within[:, :2]) * PIXEL),
                moved(lines[i, k], (second[:, :2] + within[:, 2:]) * PIXEL),
            ],
            1,
        )
        true_rates = np.concatenate([rates[i, 0] + first[:, 2:], rates[i, k] + second[:, 2:]], 1)
        a, b = (v.ravel() for v in np.meshgrid(np.arange(n), np.arange(n), indexing="ij"))
        a, b = a[a != b], b[a != b]
        front, back = false_list("ccd3", held["19"]), false_list("ccd4", held[other])
        p, q = (v.ravel() for v in np.meshgrid(np.arange(len(front[0])), np.arange(len(back[0])), indexing="ij"))
        sets = {
            "same body": (true_lines, true_rates),
            "two bodies": (np.stack([lines[a, 0], lines[b, k]], 1), np.concatenate([rates[a, 0], rates[b, k]], 1)),
            "two false peaks": (np.stack([front[0][p], back[0][q]], 1), np.concatenate([front[1][p], back[1][q]], 1)),
        }
        for kind, (u, v) in sets.items():
            chi = link_all(u, v, other)
            for name, sigma in (("published", HAN), ("own", own)):
                hits = int((chi / sigma**2 < LEVEL).sum())
                rows.append(
                    {
                        "sector": other,
                        "pairs": kind,
                        "scatter": name,
                        "count": len(chi),
                        "linked": hits,
                        "share": f"{hits / len(chi):.2e}",
                    }
                )
            if kind == "same body":
                missed = (chi / HAN**2 >= LEVEL).reshape(n, m).sum(1)
                worst = sorted(zip(missed, names, strict=True), reverse=True)[:3]
                text.append(
                    f"sector {other}: bodies missed most at the published scatter: "
                    + ", ".join(f"{x} {w}/{m}" for w, x in worst)
                )
            print(rows[-2], rows[-1], flush=True)
    for r in rows:
        text.append(
            f"19 to {r['sector']}, {r['pairs']}, {r['scatter']} scatter: "
            f"{r['linked']} of {r['count']} linked, {r['share']}"
        )
    return "\n".join(text) + "\n", rows


def main(argv: list[str]) -> int:
    if argv[:1] == ["inputs"] and len(argv) == 3:
        inputs({"ccd3": Path(argv[1]), "ccd4": Path(argv[2])})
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
