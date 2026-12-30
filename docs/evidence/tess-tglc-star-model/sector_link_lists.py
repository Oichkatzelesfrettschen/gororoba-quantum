"""Link the blind lists of sector 19 to that of sector 45, and count the links that chance makes.

  sector_link_lists.py inputs WORK3 WORK4      the lists of sector 19 camera 1 CCDs 3 and 4 and the places of TESS;
                                               needs the wcs.txt of both CCDs and, once, JPL Horizons
  sector_link_lists.py rehearse                chance links expected, from false lists of sector 19 alone
  sector_link_lists.py add EVIDENCE            the lists of sector 45, from the tables that admit3 wrote to EVIDENCE
  sector_link_lists.py run                     link, and write sector-45/links.tsv, linked.tsv and links.txt
  sector_link_lists.py check                   the same, compared with the retained text

The record is PREDICTIONS-second-sector-search.md. A list holds the TOP highest peaks of one pass by the normalized
score. The solver and its limits are those of sector-linking/. Nothing here draws a random number.
"""

from __future__ import annotations

import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "gororoba_quantum")]
import sector_link_control as control  # noqa: E402

import parallel  # noqa: E402
from tess import sector_link  # noqa: E402
from tess.ffi_field import frame_wcs  # noqa: E402

OUT = HERE / "sector-45"
OBSERVER, FIRST, SECOND = OUT / "observer.json", OUT / "lists-19.tsv", OUT / "lists-45.tsv"
FIELD = json.loads((OUT / "field.json").read_text())
MIDDLE = {"19": control.MIDDLE["19"], "45": round(FIELD["times"][2], 3)}
KEEP = ("column", "row", "value", "delta_au", "v_east_au_day", "v_north_au_day")
CCDS = ("ccd3", "ccd4")
NEAR = 2.0  # pixels from the place of a catalogued body
Listed = tuple[np.ndarray, np.ndarray]


def observer() -> dict[str, sector_link.Sector]:
    """TESS from the barycenter at the five times of each sector."""
    if not OBSERVER.exists():
        moments = np.concatenate([MIDDLE[s] + control.STEPS for s in MIDDLE])
        query = {
            "format": "json",
            "COMMAND": "'-95'",
            "OBJ_DATA": "NO",
            "MAKE_EPHEM": "YES",
            "EPHEM_TYPE": "VECTORS",
            "CENTER": "'500@0'",
            "TLIST": " ".join(f"'{2457000.0 + t:.4f}'" for t in moments),
            "REF_PLANE": "FRAME",
            "OUT_UNITS": "AU-D",
            "VEC_TABLE": "1",
            "CSV_FORMAT": "YES",
        }
        request = urllib.request.Request(
            f"{control.HORIZONS}?{urllib.parse.urlencode(query)}", headers={"User-Agent": "sector-link/1"}
        )
        with urllib.request.urlopen(request, timeout=120) as answer:
            text = json.loads(answer.read())["result"]
        lines = text.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()
        OBSERVER.write_text(json.dumps([[float(v) for v in line.split(",")[2:5]] for line in lines]) + "\n")
    held = np.array(json.loads(OBSERVER.read_text())).reshape(2, 5, 3)
    return {s: sector_link.Sector(MIDDLE[s] + control.STEPS, held[k]) for k, s in enumerate(MIDDLE)}


def top(folder: Path, name: str, wcs: Any) -> list[dict[str, Any]]:
    """The highest peaks of both passes, each with its direction."""
    out = []
    for mode in ("forward", "reverse"):
        rows = [r for r in control.table(folder / f"peaks-{mode}.tsv.gz") if r["statistic"] == "snr"]
        rows = sorted(rows, key=lambda r: -float(r["value"]))[: control.TOP]
        world = wcs.all_pix2world(np.array([[float(r["column"]), float(r["row"])] for r in rows]), 1)
        for r, (ra, dec) in zip(rows, world, strict=True):
            out.append({"field": name, "pass": mode, **{k: r[k] for k in KEEP}, "ra": f"{ra:.6f}", "dec": f"{dec:.6f}"})
    return out


def header(path: Path) -> Any:
    from astropy.io import fits

    return frame_wcs(fits.Header.fromstring(path.read_text()))


def lines_and_rates(rows: list[dict[str, str]], sector: sector_link.Sector) -> Listed:
    line = control.unit(*(np.array([float(r[k]) for r in rows]) for k in ("ra", "dec")))
    speed = np.array([[float(r[k]) for k in ("v_east_au_day", "v_north_au_day")] for r in rows])
    return line, control.trial_motion(line, np.array([float(r["delta_au"]) for r in rows]), speed, sector)


def linked(task: tuple[np.ndarray, np.ndarray]) -> np.ndarray:
    lines, rates = task
    held = observer()
    both, out = (held["19"], held["45"]), np.full(len(lines), np.inf)
    with np.errstate(all="ignore"):
        near = np.flatnonzero(sector_link.reach(lines, rates, both) < control.REACH)
        if len(near):
            out[near] = sector_link.link(lines[near], rates[near], control.HAN, both, control.LEVEL)[0]
    return out


def crossed(first: Listed, second: Listed) -> np.ndarray:
    """Chi-square of every pair at the published scatter, [entry of the first list, entry of the second]."""
    n, m = len(first[0]), len(second[0])
    i, j = (v.ravel() for v in np.meshgrid(np.arange(n), np.arange(m), indexing="ij"))
    u, v = np.stack([first[0][i], second[0][j]], 1), np.concatenate([first[1][i], second[1][j]], 1)
    tasks = [(u[k : k + 100], v[k : k + 100]) for k in range(0, len(u), 100)]
    return np.concatenate(parallel.ordered_map(linked, tasks, min_items=2)).reshape(n, m)


def own_scatter() -> float:
    return float(np.sqrt((control.planted()[:, 2:] ** 2).mean()))


def counts(chi: np.ndarray) -> tuple[int, int]:
    """Links at the published scatter and at that of this search."""
    return int((chi < control.LEVEL).sum()), int((chi * (control.HAN / own_scatter()) ** 2 < control.LEVEL).sum())


def rehearse() -> str:
    """The reversed list of one CCD of sector 19 against that of the other, put on the pixels of sector 45."""
    held, wcs = observer(), header(OUT / "wcs.txt")
    rows = [r for r in control.table(FIRST) if r["pass"] == "reverse"]
    text = []
    for here, there in (CCDS, CCDS[::-1]):
        moved = []
        for r in (r for r in rows if r["field"] == there):
            ra, dec = wcs.all_pix2world([[float(r["column"]), float(r["row"])]], 1)[0]
            moved.append({**r, "ra": str(ra), "dec": str(dec)})
        front = lines_and_rates([r for r in rows if r["field"] == here], held["19"])
        chi = crossed(front, lines_and_rates(moved, held["45"]))
        text.append(f"{here} to {there} on sector 45: {counts(chi)} of {chi.size} by chance")
        print(text[-1], flush=True)
    return "\n".join(text) + "\n"


def body_near(row: dict[str, str], bodies: list[dict[str, str]]) -> str:
    gaps = [float(np.linalg.norm([float(b[k]) - float(row[k]) for k in ("column", "row")])) for b in bodies]
    return bodies[int(np.argmin(gaps))]["name"] if gaps and min(gaps) <= NEAR else "-"


def run() -> tuple[str, list[dict[str, Any]], list[dict[str, Any]]]:
    held, own = observer(), own_scatter()
    first, second = control.table(FIRST), control.table(SECOND)
    known = {"ccd3": "blind-s19-ccd3", "ccd4": "blind-s19-ccd", "sector45": "sector-45"}
    bodies = {k: control.table(HERE / v / "known-bodies.tsv") for k, v in known.items()}
    totals: list[dict[str, Any]] = []
    pairs: list[dict[str, Any]] = []
    for ccd in CCDS:
        for here in ("forward", "reverse"):
            for there in ("forward", "reverse"):
                a = [r for r in first if r["field"] == ccd and r["pass"] == here]
                b = [r for r in second if r["pass"] == there]
                chi = crossed(lines_and_rates(a, held["19"]), lines_and_rates(b, held["45"]))
                wide, narrow = counts(chi)
                base = {"sector19": ccd, "pass19": here, "pass45": there}
                totals.append(base | {"pairs": chi.size, "published": wide, "own": narrow})
                print(totals[-1], flush=True)
                for i, j in zip(*np.nonzero(chi < control.LEVEL), strict=True):
                    entry = base | {f"{k}19": a[i][k] for k in KEEP[:4]} | {f"{k}45": b[j][k] for k in KEEP[:4]}
                    entry |= {"chi_published": f"{chi[i, j]:.3f}"}
                    entry |= {"chi_own": f"{chi[i, j] * (control.HAN / own) ** 2:.3f}"}
                    entry |= {"body19": body_near(a[i], bodies[ccd]), "body45": body_near(b[j], bodies["sector45"])}
                    pairs.append(entry)
    seen = [p for p in pairs if p["pass19"] == p["pass45"] == "forward"]  # a reversed peak holds no body
    same = sorted({p["body19"] for p in seen if p["body19"] != "-" and p["body19"] == p["body45"]})
    text = [
        f"{t['sector19']} {t['pass19']} to sector 45 {t['pass45']}: {t['published']} and {t['own']} of {t['pairs']}"
        for t in totals
    ]
    text.append(f"catalogued bodies linked to themselves: {', '.join(same) or 'none'}")
    return "\n".join(text) + "\n", totals, pairs


def main(argv: list[str]) -> int:
    if argv[:1] == ["inputs"] and len(argv) == 3:
        observer()
        rows = []
        for ccd, work in zip(CCDS, argv[1:], strict=True):
            rows += top(HERE / f"blind-s19-{ccd}" / "V4", ccd, header(Path(work) / "wcs.txt"))
        control.write(FIRST, rows)
    elif argv == ["rehearse"]:
        (OUT / "rehearsal.txt").write_text(rehearse())
    elif argv[:1] == ["add"] and len(argv) == 2:
        control.write(SECOND, top(Path(argv[1]), "sector45", header(OUT / "wcs.txt")))
    elif argv in (["run"], ["check"]):
        text, totals, pairs = run()
        if argv == ["check"]:
            same = text == (OUT / "links.txt").read_text()
            print("the retained text" if same else "NOT the retained text")
            return int(not same)
        control.write(OUT / "links.tsv", totals)
        if pairs:
            control.write(OUT / "linked.tsv", pairs)
        (OUT / "links.txt").write_text(text)
        print(text, end="")
    else:
        raise SystemExit(__doc__)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
