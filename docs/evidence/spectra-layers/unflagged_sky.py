#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Thresholds without the sky fibers that the survey flags BADSKYFIBER, and a fresh test of them.

The rules are in the addendum of predictions-sky-and-repeats.md.

  facts --data D      position, object and flagged pixels of each file already read: file-facts.tsv
  calibrate           the candidate thresholds: unflagged-calibration.json
  select              fresh catalog rows and the flag counts of the catalog: unflagged-rows.tsv, unflagged-counts.json
  fetch --data D      the fresh files
  fresh-facts --data D  the same facts of the fresh files: fresh-facts.tsv
  scan --data D       the best fit of each class for each fresh file: fits-unflagged.tsv
  evaluate            the fresh test under the first and the candidate thresholds: unflagged-sky.json
  ship                copy the candidate to gororoba_quantum/spectra/calibration.json if the test passed;
                      quasar_pairs.py ship then sets the quasar error

calibrate and evaluate read the retained tables alone.
"""

from __future__ import annotations

import argparse
import csv
import json
import shutil
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from pathlib import Path

import numpy as np
from astropy.io import fits
from scipy.spatial import cKDTree
from scipy.stats import nbinom

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import sky_and_repeats as study  # noqa: E402
import spectra_sdss as first  # noqa: E402

import parallel  # noqa: E402
from spectra import calibration  # noqa: E402
from spectra.classify import UNDECIDED, decide  # noqa: E402
from spectra.redshift import Template, load_templates  # noqa: E402

Row = study.Row
Key = tuple[int, int, int]
FACTS, CANDIDATE, ROWS, COUNTS, FITS, RESULT = (
    HERE / name
    for name in (
        "file-facts.tsv",
        "unflagged-calibration.json",
        "unflagged-rows.tsv",
        "unflagged-counts.json",
        "fits-unflagged.tsv",
        "unflagged-sky.json",
    )
)
FRESH_FACTS = HERE / "fresh-facts.tsv"
MASKS = ("and_mask", "or_mask")
BADSKYFIBER = 1 << 7  # SPPIXMASK: "Sky fiber shows extreme residuals"
SAME_PLACE_ARCSEC = 2.0
LARGEST_RATE = 0.005
LOW_ROWS = 100


def file_facts(path: Path) -> Row:
    """Position and photometric object of a file, and its pixels with BADSKYFIBER in every and in any exposure."""
    with fits.open(path) as hdus:
        table, line = hdus[1].data, hdus[2].data[0]
        every, one = (int(((np.asarray(table[k], dtype=np.int64) & BADSKYFIBER) != 0).sum()) for k in MASKS)
        place = {"ra": f"{line['PLUG_RA']:.6f}", "dec": f"{line['PLUG_DEC']:.6f}"}
        return place | {"object": str(line["BESTOBJID"]).strip(), "bad_every": every, "bad_any": one}


def fact_row(data: Path, row: Row) -> Row:
    out = {k: row[k] for k in ("set", "plate", "mjd", "fiber")}
    return out | {"sky": int(row["class"] == "SKY")} | file_facts(data / "lite" / first.file_name(row))


def read_table(path: Path, numbers: tuple[str, ...]) -> list[Row]:
    with path.open(newline="") as text:
        return [row | {k: int(row[k]) for k in numbers} for row in csv.DictReader(text, delimiter="\t")]


def facts(path: Path = FACTS) -> dict[Key, Row]:
    numbers = ("plate", "mjd", "fiber", "sky", "bad_every", "bad_any")
    return {study.key(r): r for r in read_table(path, numbers)}


def write_facts(path: Path, data: Path, rows: list[Row]) -> None:
    found = parallel.ordered_map(partial(fact_row, data), rows, min_items=2)
    study.write_table(path, tuple(found[0]), found)


def sphere(rows: list[Row]) -> np.ndarray:
    ra, dec = np.radians(np.array([[float(r["ra"]), float(r["dec"])] for r in rows]).reshape(-1, 2)).T
    return np.column_stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])


def near_any(rows: list[Row], others: list[Row]) -> list[bool]:
    """Whether each row lies within SAME_PLACE_ARCSEC of one of the others."""
    distance, _ = cKDTree(sphere(others)).query(sphere(rows))
    return [bool(d <= np.radians(SAME_PLACE_ARCSEC / 3600)) for d in distance]


def flagged(row: Row) -> bool:
    """The survey judged the fiber unfit as sky in at least one exposure."""
    return bool(row["bad_any"] > 0)


def calibrate(rows: list[Row], known: dict[Key, Row], before: Row) -> Row:
    """The first calibration with thresholds from the calibration fibers that carry no flag and no test position."""
    sky = [r | known[study.key(r)] for r in rows if r["set"] == "sky_calibration"]
    tested = [r for r in known.values() if r["set"] == "sky_test"]
    shared = near_any(sky, tested)
    kept = [r["best"] for r, s in zip(sky, shared, strict=True) if not s and not flagged(r)]
    detect = study.thresholds(kept)
    out: Row = {"detect": detect, "sky_fibers": len(kept), "sky_fibers_flagged": sum(map(flagged, sky))}
    out["sky_fibers_at_a_test_position"] = sum(shared)
    out["sky_fibers_classified"] = sum(decide(b, detect=detect).label != UNDECIDED for b in kept)
    # The offsets, scale and floor were tested on repeat pairs with the first thresholds and keep their values.
    return out | {k: v for k, v in before.items() if k not in out} | {"pairs_detect": before["detect"]}


def select_sky(known: dict[Key, Row], counts: Row) -> list[Row]:
    """Every clear sky fiber on the legacy plates that hold no file read before, one a position."""
    plates = {int(r["plate"]) for r in study.query(
        f"select distinct s.plate as plate from specObjAll s where {study.LEGACY.format('s')} and s.sourceType = 'SKY'"
    )}  # fmt: skip
    fresh = sorted(plates - {k[0] for k in known})
    rows = study.query(
        f"select s.specObjID as id,s.ra as ra,s.dec as dec,{study.FIELDS.format('s')} from specObjAll s "
        f"where {study.LEGACY.format('s')} and s.sourceType = 'SKY' and s.plate in ({','.join(map(str, fresh))})"
    )
    rows.sort(key=lambda r: study.rank(r["id"]))
    state = study.clear_sky(rows)
    clear = [r for r, s in zip(rows, state, strict=True) if s == "clear"]
    old = near_any(clear, [r for r in known.values() if r["sky"]])
    kept: list[Row] = []
    for row, seen in zip(clear, old, strict=True):
        if not seen and not (kept and near_any([row], kept)[0]):
            kept.append(row)
    counts["sky"] = {"plates": len(fresh), "asked": len(rows), **Counter(state), "at_an_earlier_position": sum(old)}
    counts["sky"] |= {"one_a_position": len(kept)}
    return [study.catalog_row("sky_fresh", "SKY", "", r) for r in kept]


def select_low(kind: str, known: dict[Key, Row], counts: Row) -> list[Row]:
    """The next spectra of low signal in the hash order of the first selection, whose own first rows must come back."""
    earlier = study.catalog("calibration") + study.catalog("test")
    pairs = [r for r in earlier if r["set"].startswith("pair")]
    used = {study.key(r) for r in pairs} | {study.key(r) for r in study.earlier_rows()}
    rows = study.science_candidates(kind, "low", used, {r["object"] for r in pairs})
    ranked = [study.catalog_row("science", kind, "low", r, r["object"]) for r in rows]
    taken = [study.key(r) for r in earlier if (r["set"], r["class"], r["signal"]) == ("science", kind, "low")]
    if [study.key(r) for r in ranked[: len(taken)]] != taken:
        raise SystemExit(f"{kind}: the catalog does not give the first selection again")
    objects = {r["object"] for r in known.values() if not r["sky"]} | {"0"}  # 0 names no object
    out: list[Row] = []
    for row in ranked[len(taken) :]:
        if row["object"] not in objects and study.key(row) not in known:
            out.append(row)
            objects.add(row["object"])
    counts[f"low_{kind}"] = {"left": len(out), "taken": len(out[:LOW_ROWS])}
    return out[:LOW_ROWS]


def count_flags(known: dict[Key, Row], counts: Row) -> None:
    """How often the catalog's anyOrMask carries the flag, after a check of that column against the files read."""
    where = study.LEGACY.format("s")
    rows = study.query(
        "select case when s.sourceType = 'SKY' then 1 else 0 end as sky,count(*) as spectra,"
        f"sum(case when s.anyOrMask & {BADSKYFIBER} > 0 then 1 else 0 end) as flagged_any,"
        f"sum(case when s.anyAndMask & {BADSKYFIBER} > 0 then 1 else 0 end) as flagged_every "
        f"from specObjAll s where {where} group by case when s.sourceType = 'SKY' then 1 else 0 end"
    )
    named = study.query(
        f"select s.plate,s.mjd,s.fiberid as fiber from specObjAll s where {where} and s.anyOrMask & {BADSKYFIBER} > 0"
    )
    listed = {(int(r["plate"]), int(r["mjd"]), int(r["fiber"])) for r in named}
    counts["catalog_flags"] = {
        "sky" if int(r["sky"]) else "not sky": {k: int(r[k]) for k in ("spectra", "flagged_any", "flagged_every")}
        for r in rows
    }
    in_files = {k for k, r in known.items() if flagged(r)}
    counts["catalog_flag_agrees_with_files"] = {"files": len(known), "differ": len((listed & set(known)) ^ in_files)}


def select() -> None:
    known = facts()
    counts: Row = {}
    count_flags(known, counts)
    rows = select_sky(known, counts) + [r for kind in study.KINDS for r in select_low(kind, known, counts)]
    if len({study.key(r) for r in rows}) != len(rows) or any(study.key(r) in known for r in rows):
        raise SystemExit("a spectrum is listed twice or was read before")
    study.write_table(ROWS, study.COLUMNS, rows)
    COUNTS.write_text(json.dumps(counts, indent=1) + "\n")
    print(json.dumps(counts, indent=1))


def fresh_rows() -> list[Row]:
    rows = read_table(ROWS, ("plate", "mjd", "fiber"))
    return [row | {k: float(row[k]) for k in ("z", "z_err", "sn")} for row in rows]


def scan_one(data: Path, templates: list[Template], row: Row) -> Row:
    found = file_facts(data / "lite" / first.file_name(row))
    return study.scan_one(data, templates, row) | {k: found[k] for k in ("bad_every", "bad_any")}


def scan(data: Path) -> None:
    work = partial(scan_one, data, load_templates(data / "templates"))
    rows = parallel.ordered_map(work, fresh_rows(), min_items=2)
    study.write_table(FITS, tuple(rows[0]), rows)


def fitted() -> list[Row]:
    lines = {study.key(r): r for r in read_table(FITS, ("plate", "mjd", "fiber", "good", "bad_any"))}
    out = []
    for row in fresh_rows():
        line = lines[study.key(row)]
        out.append(row | {"best": study.best_of(line), "good": line["good"], "bad_any": line["bad_any"]})
    return out


def false_rate(rows: list[Row], detect: dict[str, float]) -> Row:
    """Sky fibers given a class, over the fibers without the flag and over all of them."""
    verdicts = [(r, decide(r["best"], detect=detect)) for r in rows]
    given = [(r, v) for r, v in verdicts if v.label != UNDECIDED]
    out: Row = {}
    for name, use in (("unflagged", [r for r in rows if not flagged(r)]), ("all", rows)):
        hits = sum(name == "all" or not flagged(r) for r, _ in given)
        out[name] = {"fibers": len(use), "classified": hits, "rate": round(hits / len(use), 5)}
        out[name]["passes"] = hits <= LARGEST_RATE * len(use)
    out["answers"] = [
        {k: r[k] for k in ("plate", "mjd", "fiber")}
        | {"flagged": flagged(r), "label": v.label, "z": round(v.best.z, 5), "delta": v.best.delta}
        for r, v in given
        if v.best is not None
    ]
    return out


def at_24(rows: list[Row]) -> Row:
    """Sky fibers given a class at the threshold of independent noise, and the largest gain of any class."""
    given = Counter(r["plate"] for r in rows if decide(r["best"], detect=study.GAUSSIAN_DETECT).label != UNDECIDED)
    out: Row = {"fibers": len(rows), "classified": given.total(), "most_on_one_plate": max(given.values(), default=0)}
    return out | {"largest_gain": max(f.delta for r in rows for f in r["best"].values())}


def evaluate(rows: list[Row], earlier: list[Row], known: dict[Key, Row], before: Row, candidate: Row) -> Row:
    sky = [r for r in rows if r["set"] == "sky_fresh"]
    old = [r | known[study.key(r)] for r in earlier if r["class"] == "SKY"]
    tested = [r for r in old if r["set"] == "sky_test"]
    used = [r for r in old if r["set"] == "sky_calibration"]
    models = {"first": before, "candidate": candidate}
    out: Row = {"detect": {name: m["detect"] for name, m in models.items()}}
    out["files_with_the_flag"] = {
        "sky": {"files": len(old), "any": sum(map(flagged, old)), "every": sum(r["bad_every"] > 0 for r in old)},
        "not sky": {
            "files": sum(not r["sky"] for r in known.values()),
            "any": sum(flagged(r) for r in known.values() if not r["sky"]),
        },
    }
    out["fresh_sky"] = {"plates": len({r["plate"] for r in sky})}
    out["fresh_sky"]["chance_over_limit_before_the_run"] = study.chance_over_limit(candidate["sky_fibers"], len(sky))
    wins = len(study.KINDS) * (study.SKY_ABOVE + 1)
    share = candidate["sky_fibers"] / (candidate["sky_fibers"] + len(sky))
    out["fresh_sky"]["expected"] = round(float(nbinom.mean(wins, share)), 2)
    out["fresh_sky"]["chance_of_none"] = round(float(nbinom.pmf(0, wins, share)), 3)
    out["fresh_sky"] |= {name: false_rate(sky, m["detect"]) for name, m in models.items()}
    apart = [r for r, s in zip(tested, near_any(tested, used), strict=True) if not s]
    out["explored"] = {
        "calibration fibers": {name: false_rate(used, m["detect"]) for name, m in models.items()},
        "first test fibers": {name: false_rate(tested, m["detect"]) for name, m in models.items()},
        "first test fibers away from calibration": {name: false_rate(apart, m["detect"]) for name, m in models.items()},
    }
    # Descriptive: whether these plates are as noisy as the calibration ones, and how far fibers of a plate agree.
    out["fresh_sky"]["at_24"], out["explored"]["calibration fibers at 24"] = at_24(sky), at_24(used)
    # Lower thresholds admit fainter pairs, which the scale and floor were not fitted on.
    model = calibration.parse(candidate)
    out["explored"]["test pairs, candidate"] = {
        kind: {k: v for k, v in study.judge_pairs(earlier, kind, model).items() if k in ("pairs", "used", "stated")}
        for kind in study.KINDS
    }
    out["low_signal"] = {}
    for name, group in (("fresh", rows), ("explored", earlier)):
        for label, m in models.items():
            cells = study.judge_science(group, calibration.parse(m))
            out["low_signal"][f"{name}, {label}"] = {k: v for k, v in cells.items() if k.endswith("low")}
    fresh = out["fresh_sky"]["candidate"]
    out["ship"] = bool(fresh["unflagged"]["passes"] and fresh["all"]["passes"])
    return out


def write_json(path: Path, record: Row) -> None:
    path.write_text(json.dumps(record, indent=1, allow_nan=False) + "\n")
    print(json.dumps(record, indent=1))


def evaluated() -> Row:
    """The fresh test of the candidate thresholds as they stand on disk."""
    records = [json.loads(p.read_text()) for p in (study.CALIBRATION, CANDIDATE)]
    earlier = study.fitted("calibration") + study.fitted("test")
    return evaluate(fitted(), earlier, facts(), *records)


def admitted(again: Row, stored: Row) -> bool:
    """Whether the stored verdict admits the candidate and is the verdict of the candidate now on disk."""
    return bool(again["ship"]) and json.loads(json.dumps(again)) == stored


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    actions = ("facts", "calibrate", "select", "fetch", "fresh-facts", "scan", "evaluate", "ship")
    parser.add_argument("action", choices=actions)
    parser.add_argument("--data", type=Path)
    args = parser.parse_args()
    if args.action == "facts":
        write_facts(FACTS, args.data, study.catalog("calibration") + study.catalog("test"))
    elif args.action == "fresh-facts":
        write_facts(FRESH_FACTS, args.data, fresh_rows())
    elif args.action == "calibrate":
        write_json(
            CANDIDATE, calibrate(study.fitted("calibration"), facts(), json.loads(study.CALIBRATION.read_text()))
        )
    elif args.action == "select":
        select()
    elif args.action == "fetch":
        with ThreadPoolExecutor(4) as pool:  # transfers, not computation
            list(pool.map(partial(study.fetch_one, args.data), fresh_rows()))
    elif args.action == "scan":
        scan(args.data)
    elif args.action == "evaluate":
        write_json(RESULT, evaluated())
    else:
        if not admitted(evaluated(), json.loads(RESULT.read_text())):
            raise SystemExit("the fresh test does not admit the candidate thresholds on disk")
        shutil.copyfile(CANDIDATE, calibration.PATH)


if __name__ == "__main__":
    main()
