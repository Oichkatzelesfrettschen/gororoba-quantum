#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Thresholds on real empty sky and errors from repeat observations; predictions-sky-and-repeats.md has the rules.

  select                    write catalog-rows.tsv and selection-counts.json from catalog rows alone
  fetch --stage S --data D  the `lite` files of a stage, calibration or test, into D
  scan --stage S --data D   the best fit of each class for each file of a stage: fits-S.tsv
  calibrate                 thresholds, offsets and the error model: sky-calibration.json
  evaluate                  the test stage under that calibration: sky-and-repeats.json

calibrate and evaluate read the retained tables alone, so they replay without the files. unflagged_sky.py sets the
thresholds again without the fibers that the survey flags as bad sky, and writes the calibration the analyzer uses.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import nbinom

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import spectra_sdss as first  # noqa: E402

import parallel  # noqa: E402
from spectra import calibration  # noqa: E402
from spectra.classify import T_MARGIN, UNDECIDED, best_by_class, decide  # noqa: E402
from spectra.record import C_KMS, read_sdss  # noqa: E402
from spectra.redshift import Fit, Template, load_templates  # noqa: E402

Row = dict[str, Any]
KINDS = ("STAR", "GALAXY", "QSO")
STAGES: dict[str, tuple[str, ...]] = {
    "calibration": ("development", "offsets", "sky_calibration", "pair_calibration"),
    "test": ("sky_test", "science", "pair_test"),
}
ROWS, COUNTS, RESULT = (HERE / n for n in ("catalog-rows.tsv", "selection-counts.json", "sky-and-repeats.json"))
CALIBRATION = HERE / "sky-calibration.json"
COLUMNS = ("set", "class", "signal", "object", "plate", "mjd", "fiber", "z", "z_err", "sn")
FEW_PIXELS = 2500
# Transport of a catalog query, seconds; the answer does not depend on them.
QUERY_ATTEMPTS, QUERY_TIMEOUT, QUERY_PAUSE = 30, 120, 5
# Selection sizes and limits.
SKY = {"sky_calibration": 4000, "sky_test": 1000}
SKY_CLEAR_ARCMIN = 1 / 6
PAIRS = {"STAR": 200, "GALAXY": 200, "QSO": 150}  # in each of calibration and test
OFFSET_ROWS = {"STAR": 400, "GALAXY": 100, "QSO": 100}
SCIENCE_ROWS = 100
LOW_SIGNAL = 3.0  # snMedian per pixel
# Calibration rules.
SKY_ABOVE = 2  # calibration sky fibers given each class
SKY_LIMIT = 5  # of 1000 test sky fibers
GAUSSIAN_DETECT = 24.0
LEAST_SPECTRA = 3
NEAR = 0.003  # redshift window of the first study, in units of 1 + z
CORE = 0.9  # share of the error model in the likelihood; the rest is five times as wide
SCALES = np.arange(0.5, 4.001, 0.05)
FLOORS = {"STAR": np.arange(0.0, 40.1, 0.5), "GALAXY": np.arange(0.0, 40.1, 0.5), "QSO": np.arange(0.0, 600.1, 5.0)}


def query(sql: str) -> list[Row]:
    text = urllib.parse.urlencode({"cmd": sql, "format": "csv"})
    address = "https://skyserver.sdss.org/dr17/SkyServerWS/SearchTools/SqlSearch?" + text
    request = urllib.request.Request(address, headers={"User-Agent": "generic-client"})
    for attempt in range(1, QUERY_ATTEMPTS + 1):
        try:
            with urllib.request.urlopen(request, timeout=QUERY_TIMEOUT) as answer:
                body = answer.read().decode()
            break
        except (urllib.error.URLError, TimeoutError) as error:
            # The server leaves some connections unanswered whatever the query. An answered error is no such case.
            if isinstance(error, urllib.error.HTTPError) or attempt == QUERY_ATTEMPTS:
                raise
            time.sleep(QUERY_PAUSE)
    if not body.startswith("#Table"):
        raise SystemExit(f"the catalog answered without a table: {body[:300]}")
    return list(csv.DictReader(io.StringIO(body.split("\n", 1)[1])))


def rank(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


def catalog_row(group: str, kind: str, signal: str, row: Row, obj: str = "") -> Row:
    keep: Row = {"set": group, "class": kind, "signal": signal, "object": obj}
    keep |= {"plate": int(row["plate"]), "mjd": int(row["mjd"]), "fiber": int(row["fiber"])}
    return keep | {k: float(row[k]) for k in ("z", "z_err", "sn")}


def key(row: Row) -> tuple[int, int, int]:
    return row["plate"], row["mjd"], row["fiber"]


LEGACY = "{0}.programname='legacy' and {0}.plate between 266 and 3000"
FIELDS = "{0}.plate,{0}.mjd,{0}.fiberid as fiber,{0}.z,{0}.zErr as z_err,{0}.snMedian as sn"


def earlier_rows() -> list[Row]:
    rows = json.loads((HERE / "selection.json").read_text())["spectra"]
    return rows + json.loads((HERE / "fresh-selection.json").read_text())


def select_pairs(kind: str, used: set[tuple[int, int, int]], counts: Row) -> list[Row]:
    """One pair an object: different plates before one plate on two dates, then hash order; every second one tests."""
    names = ("plate", "mjd", "fiber", "z", "z_err", "sn", "ra", "dec")
    sides = [f"{s}.{'fiberid' if n == 'fiber' else {'z_err': 'zErr', 'sn': 'snMedian'}.get(n, n)} as {s}_{n}"
             for s in "ab" for n in names]  # fmt: skip
    rows = query(
        f"select a.bestObjID as object,{','.join(sides)} from specObjAll a join specObjAll b "
        "on a.bestObjID = b.bestObjID and a.specObjID < b.specObjID where a.bestObjID > 0 "
        f"and {LEGACY.format('a')} and {LEGACY.format('b')} and a.zwarning = 0 and b.zwarning = 0 "
        f"and a.class = '{kind}' and b.class = '{kind}' and (a.plate <> b.plate or a.mjd <> b.mjd)"
    )
    best: dict[str, tuple[tuple[bool, str], list[Row]]] = {}
    for row in rows:
        ends = [{n: row[f"{s}_{n}"] for n in names} for s in "ab"]
        spot = [(float(e["ra"]), float(e["dec"])) for e in ends]
        apart = np.hypot((spot[0][0] - spot[1][0]) * np.cos(np.radians(spot[0][1])), spot[0][1] - spot[1][1]) * 3600
        if apart > 1 or any((int(e["plate"]), int(e["mjd"]), int(e["fiber"])) in used for e in ends):
            continue
        order = (ends[0]["plate"] == ends[1]["plate"], rank("-".join(e[n] for e in ends for n in names[:3])))
        if row["object"] not in best or order < best[row["object"]][0]:
            best[row["object"]] = (order, ends)
    ranked = sorted(best.items(), key=lambda item: (item[1][0][0], rank(item[0])))[: 2 * PAIRS[kind]]
    counts[f"pairs_{kind}"] = {"objects": len(best), "taken": len(ranked)}
    counts[f"pairs_{kind}"]["taken_on_one_plate"] = sum(order[0] for _, (order, _) in ranked)
    return [
        catalog_row("pair_test" if i % 2 else "pair_calibration", kind, "", end, obj)
        for i, (obj, (_, ends)) in enumerate(ranked)
        for end in ends
    ]


def science_candidates(kind: str, signal: str, used: set[tuple[int, int, int]], objects: set[str]) -> list[Row]:
    """Science spectra of a class and signal in hash order, without the spectra and objects of earlier sets."""
    rule, step = {"ordinary": (">=", 97), "low": ("<", 7)}[signal]
    rows = query(
        f"select s.specObjID as id,s.bestObjID as object,{FIELDS.format('s')} from specObj s "
        f"where {LEGACY.format('s')} and s.zwarning = 0 and s.class = '{kind}' "
        f"and s.snMedian {rule} {LOW_SIGNAL} and s.specObjID % {step} = 0"
    )
    rows = [r for r in rows if r["object"] not in objects]
    rows = [r for r in rows if (int(r["plate"]), int(r["mjd"]), int(r["fiber"])) not in used]
    return sorted(rows, key=lambda r: rank(r["id"]))


def select_science(kind: str, used: set[tuple[int, int, int]], objects: set[str], counts: Row) -> list[Row]:
    out = []
    for signal in ("ordinary", "low"):
        rows = science_candidates(kind, signal, used, objects)
        counts[f"science_{kind}_{signal}"] = len(rows)
        cut = OFFSET_ROWS[kind] if signal == "ordinary" else 0
        out += [catalog_row("offsets", kind, signal, r) for r in rows[:cut]]
        out += [catalog_row("science", kind, signal, r) for r in rows[cut : cut + SCIENCE_ROWS]]
    return out


def clear_sky(rows: list[Row]) -> list[str]:
    """What the photometric catalog holds at each sky fiber: "clear", "source" or "no imaging"."""
    count = "(select count(*) from dbo.fGetNearbyObjEq(s.ra,s.dec,{}))"
    found: dict[str, str] = {}
    for start in range(0, len(rows), 50):
        ids = ",".join(r["id"] for r in rows[start : start + 50])
        sql = f"select s.specObjID as id,{count.format(1.0)} as field,{count.format(SKY_CLEAR_ARCMIN)} as near "
        for r in query(sql + f"from specObjAll s where s.specObjID in ({ids})"):
            found[r["id"]] = "no imaging" if int(r["field"]) == 0 else "source" if int(r["near"]) else "clear"
    return [found[r["id"]] for r in rows]


def select_sky(used: set[tuple[int, int, int]], counts: Row) -> list[Row]:
    rows = query(
        f"select s.specObjID as id,{FIELDS.format('s')} from specObjAll s "
        f"where {LEGACY.format('s')} and s.sourceType = 'SKY' and s.specObjID % 5 = 0"
    )
    rows = sorted(rows, key=lambda r: rank(r["id"]))
    rows = [r for r in rows if (int(r["plate"]), int(r["mjd"]), int(r["fiber"])) not in used]
    out = []
    for group, size in SKY.items():
        mine = [r for r in rows if (int(r["plate"]) % 3 == 0) == (group == "sky_test")][: size * 5 // 4]
        state = clear_sky(mine)
        kept = [r for r, s in zip(mine, state, strict=True) if s == "clear"]
        if len(kept) < size:
            raise SystemExit(f"{group}: {len(kept)} clear fibers of {size}")
        counts[group] = {"asked": len(mine), **Counter(state)}
        out += [catalog_row(group, "SKY", "", r) for r in kept[:size]]
    return out


def select() -> None:
    counts: Row = {}
    used = {key(r) for r in earlier_rows()}
    rows = [row for kind in KINDS for row in select_pairs(kind, used, counts)]
    objects = {r["object"] for r in rows}
    used |= {key(r) for r in rows}
    rows += [row for kind in KINDS for row in select_science(kind, used, objects, counts)]
    rows += select_sky(used, counts)
    if len({key(r) for r in rows}) != len(rows):
        raise SystemExit("a spectrum is listed twice")
    counts["rows"] = dict(Counter(f"{r['set']} {r['class']} {r['signal']}".strip() for r in rows))
    write_table(ROWS, COLUMNS, rows)
    COUNTS.write_text(json.dumps(counts, indent=1) + "\n")
    print(json.dumps(counts, indent=1))


def write_table(path: Path, columns: tuple[str, ...], rows: list[Row]) -> None:
    with path.open("w", newline="") as out:
        writer = csv.DictWriter(out, columns, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def catalog(stage: str) -> list[Row]:
    rows: list[Row] = []
    if ROWS.exists():
        with ROWS.open(newline="") as text:
            for row in csv.DictReader(text, delimiter="\t"):
                numbers = {k: int(row[k]) for k in ("plate", "mjd", "fiber")}
                rows.append(row | numbers | {k: float(row[k]) for k in ("z", "z_err", "sn")})
    blank = {"set": "development", "signal": "", "object": "", "z_err": 0.0, "sn": 0.0}
    rows += [blank | {k: r[k] for k in ("class", "plate", "mjd", "fiber", "z")} for r in earlier_rows()]
    return [row for row in rows if row["set"] in STAGES[stage]]


def fetch_one(data: Path, row: Row) -> None:
    path = data / "lite" / first.file_name(row)
    if path.exists():
        return
    url = first.SPECTRUM_URL.format(plate=row["plate"], name=path.name)
    part = path.with_suffix(".part")
    command = ["curl", "-sSfL", "-A", "generic-client", "--connect-timeout", "20", "--max-time", "300"]
    subprocess.run([*command, "--retry", "8", "--retry-all-errors", "-o", str(part), url], check=True)
    part.rename(path)


def fetch(stage: str, data: Path) -> None:
    (data / "lite").mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as pool:  # transfers, not computation
        list(pool.map(partial(fetch_one, data), catalog(stage)))


def scan_one(data: Path, templates: list[Template], row: Row) -> Row:
    path = data / "lite" / first.file_name(row)
    record = read_sdss(path)
    out = {k: row[k] for k in ("plate", "mjd", "fiber")} | {"pixels": len(record.flux)}
    out |= {"good": int((record.weight > 0).sum()), "good_any": int((read_sdss(path, "any").weight > 0).sum())}
    for kind, fit in best_by_class(record, templates).items():
        error = "" if np.isnan(fit.z_error) else f"{fit.z_error:.3g}"
        out |= {f"{kind}_template": fit.template, f"{kind}_delta": f"{fit.delta:.1f}"}
        out |= {f"{kind}_z": f"{fit.z:.8f}", f"{kind}_z_error": error}
    return out


def scan(stage: str, data: Path) -> None:
    work = partial(scan_one, data, load_templates(data / "templates"))
    rows = parallel.ordered_map(work, catalog(stage), min_items=2)
    write_table(HERE / f"fits-{stage}.tsv", tuple(rows[0]), rows)


def best_of(line: Row) -> dict[str, Fit]:
    """The best `Fit` of each class in one line of a table that `scan` wrote."""
    return {
        kind: Fit(
            line[f"{kind}_template"],
            kind,
            float(line[f"{kind}_delta"]),
            float(line[f"{kind}_z"]),
            float(line[f"{kind}_z_error"] or "nan"),
        )
        for kind in KINDS
    }


def fitted(stage: str) -> list[Row]:
    """Catalog rows of a stage, each with its pixel counts and the best `Fit` of each class."""
    with (HERE / f"fits-{stage}.tsv").open(newline="") as text:
        fits = {(int(r["plate"]), int(r["mjd"]), int(r["fiber"])): r for r in csv.DictReader(text, delimiter="\t")}
    out = []
    for row in catalog(stage):
        line = fits[key(row)]
        out.append(row | {"best": best_of(line)} | {k: int(line[k]) for k in ("pixels", "good", "good_any")})
    return out


def thresholds(sky: list[dict[str, Fit]], above: int = SKY_ABOVE) -> dict[str, float]:
    """For each class the least threshold, to 0.1, that gives it to at most `above` of these sky fibers."""
    won: dict[str, list[float]] = {kind: [] for kind in KINDS}
    for best in sky:
        verdict = decide(best, detect=0.0)
        if verdict.label != UNDECIDED and verdict.best is not None:
            won[verdict.label].append(verdict.best.delta)
    out = {}
    for kind, values in won.items():
        values.sort(reverse=True)
        at = values[above] if len(values) > above else 0.0
        out[kind] = max(GAUSSIAN_DETECT, round(at + 0.1, 1))
    return out


def measure_offsets(rows: list[Row]) -> tuple[dict[str, Row], dict[str, float], dict[str, float]]:
    """Median velocity difference of each template, its error, and the error of a template without one."""
    found: dict[str, dict[str, list[float]]] = {kind: defaultdict(list) for kind in KINDS}
    for row in rows:
        fit = max(row["best"].values(), key=lambda f: f.delta)
        if fit.kind == row["class"] and abs(fit.z - row["z"]) < NEAR * (1 + row["z"]):
            found[fit.kind][fit.template].append(C_KMS * (fit.z - row["z"]) / (1 + row["z"]))
    offsets: dict[str, Row] = {}
    unmeasured, scatter = {}, {}
    for kind, templates in found.items():
        enough = {t: np.array(v) for t, v in sorted(templates.items()) if len(v) >= LEAST_SPECTRA}
        middle = {t: float(np.median(v)) for t, v in enough.items()}
        pooled = float(1.4826 * np.median(np.concatenate([abs(v - middle[t]) for t, v in enough.items()])))
        for t, v in enough.items():
            own = float(1.4826 * np.median(abs(v - middle[t])))
            error = 1.2533 * max(own, pooled) / np.sqrt(len(v))  # the error of a median of normal values
            offsets[t] = {"kms": round(middle[t], 2), "error_kms": round(float(error), 2), "spectra": len(v)}
        unmeasured[kind] = round(float(np.sqrt(np.mean(np.square(list(middle.values()))))), 1)
        scatter[kind] = round(pooled, 1)
    return offsets, unmeasured, scatter


def pairs(rows: list[Row], group: str, kind: str, model: calibration.Calibration) -> tuple[list[Row], Row]:
    """Pairs whose two spectra get the reference class, and a count of every pair by what became of it."""
    by_object: dict[str, list[Row]] = defaultdict(list)
    for row in rows:
        if row["set"] == group and row["class"] == kind:
            by_object[row["object"]].append(row)
    used, fate = [], Counter({"pairs": len(by_object)})
    for a, b in by_object.values():
        verdicts = [decide(row["best"], detect=model.detect) for row in (a, b)]
        labels = {v.label for v in verdicts}
        fits = [v.best for v in verdicts if v.best is not None]
        if UNDECIDED in labels:
            fate["undecided_member"] += 1
        elif labels != {kind}:
            fate["another_class"] += 1
        elif any(np.isnan(f.z_error) for f in fits):
            fate["no_error"] += 1
        else:
            fate["used"] += 1
            used.append(
                {"rows": (a, b), "fits": fits, "z": (a["z"] + b["z"]) / 2, "one": fits[0].template == fits[1].template}
            )
    return used, dict(fate)


def fit_errors(used: list[Row], kind: str, model: calibration.Calibration) -> tuple[float, float]:
    """Scale and floor of the largest likelihood; a tenth of the pairs may be five times as wide, as binaries are."""
    bare = calibration.Calibration(model.detect, model.offsets, model.unmeasured, {kind: 1.0}, {kind: 0.0})
    miss, total = np.array([calibration.pair_difference(p["fits"][0], p["fits"][1], p["z"], bare) for p in used]).T
    noise = np.array([sum((C_KMS * f.z_error / (1 + f.z)) ** 2 for f in p["fits"]) for p in used])
    common = np.maximum(total**2 - noise, 0.0)
    scale, floor = np.meshgrid(SCALES, FLOORS[kind], indexing="ij")
    variance = scale[..., None] ** 2 * noise + 2 * floor[..., None] ** 2 + common

    def normal(width: float) -> np.ndarray:
        return np.asarray(np.exp(-0.5 * miss**2 / (width**2 * variance)) / (width * np.sqrt(variance)))

    likelihood = np.log(CORE * normal(1.0) + (1 - CORE) * normal(5.0) + 1e-300).sum(axis=-1)
    at = np.unravel_index(int(np.argmax(likelihood)), likelihood.shape)
    return round(float(scale[at]), 2), round(float(floor[at]), 1)


def calibrate(rows: list[Row]) -> Row:
    sky = [r["best"] for r in rows if r["set"] == "sky_calibration"] or [r["best"] for r in rows if r["class"] == "SKY"]
    detect = thresholds(sky)
    offsets, unmeasured, scatter = measure_offsets(
        [r for r in rows if r["set"] in ("development", "offsets") and r["class"] != "SKY"]
    )
    record: Row = {"detect": detect, "sky_fibers": len(sky)}
    record["sky_fibers_classified"] = sum(decide(b, detect=detect).label != UNDECIDED for b in sky)
    record["unmeasured_kms"], record["scatter_kms"] = unmeasured, scatter
    record["scale"], record["floor_kms"], record["pairs"] = dict.fromkeys(KINDS, 1.0), dict.fromkeys(KINDS, 0.0), {}
    record["offsets"] = offsets
    for kind in KINDS:
        model = calibration.parse(record)
        used, fate = pairs(rows, "pair_calibration", kind, model)
        if used:
            record["scale"][kind], record["floor_kms"][kind] = fit_errors(used, kind, model)
            fate |= coverage(used, calibration.parse(record))
        record["pairs"][kind] = fate
    return record


def coverage(used: list[Row], model: calibration.Calibration | None) -> Row:
    """Share of pairs whose difference lies within one and two combined errors; without a model, those of the scan."""
    if model is None:
        zero = dict.fromkeys(KINDS, 0.0)
        model = calibration.Calibration({}, {}, zero, dict.fromkeys(KINDS, 1.0), zero)
    miss, error = np.array([calibration.pair_difference(p["fits"][0], p["fits"][1], p["z"], model) for p in used]).T
    ratio = abs(miss) / error
    return {
        "within_1": int((ratio <= 1).sum()),
        "within_2": int((ratio <= 2).sum()),
        "share_within_1": round(float(np.mean(ratio <= 1)), 3),
        "share_within_2": round(float(np.mean(ratio <= 2)), 3),
        "median_abs_kms": round(float(np.median(abs(miss))), 1),
        "median_error_kms": round(float(np.median(error)), 1),
    }


def judge_pairs(rows: list[Row], kind: str, model: calibration.Calibration) -> Row:
    used, out = pairs(rows, "pair_test", kind, model)
    out["stated"] = coverage(used, model)
    for name, one in (("one_template", True), ("two_templates", False)):
        part = [p for p in used if p["one"] == one]
        out[name] = {"pairs": len(part)} | (coverage(part, model) if part else {})
    out["scan_error_alone"] = coverage(used, None)
    ends = [(p["rows"][0], p["rows"][1]) for p in used]
    catalog_ratio = [abs(a["z"] - b["z"]) / np.hypot(a["z_err"], b["z_err"]) for a, b in ends]
    out["survey_within_its_own_error"] = round(float(np.mean(np.array(catalog_ratio) <= 1)), 3)
    out["in_window"] = bool(0.55 <= out["stated"]["share_within_1"] <= 0.80)
    return out


def judge_science(rows: list[Row], model: calibration.Calibration) -> Row:
    out: Row = {}
    for kind in KINDS:
        for signal in ("ordinary", "low"):
            mine = [r for r in rows if r["set"] == "science" and (r["class"], r["signal"]) == (kind, signal)]
            verdicts = [decide(r["best"], detect=model.detect) for r in mine]
            right = [(r, v.best) for r, v in zip(mine, verdicts, strict=True) if v.label == kind and v.best]
            states = [(r["z"], calibration.stated(f, model)) for r, f in right]
            near = [abs(s.z - z) < NEAR * (1 + z) for z, s in states]
            cell: Row = {"n": len(mine), "class_right": len(right), "redshift_right": sum(near)}
            cell["undecided"] = sum(v.label == UNDECIDED for v in verdicts)
            cell["other_class"] = dict(Counter(v.label for v in verdicts if v.label not in (kind, UNDECIDED)))
            cell["other_class_redshift_right"] = sum(
                abs(v.best.z - r["z"]) < NEAR * (1 + r["z"])
                for r, v in zip(mine, verdicts, strict=True)
                if v.best is not None and v.label not in (kind, UNDECIDED)
            )
            cell["best_fit_redshift_right"] = sum(
                abs(max(r["best"].values(), key=lambda f: f.delta).z - r["z"]) < NEAR * (1 + r["z"]) for r in mine
            )
            if states:
                miss = [abs(C_KMS * (s.z - z) / (1 + z)) / s.velocity_error for z, s in states]
                cell["share_within_1_error_of_the_reference"] = round(float(np.mean(np.array(miss) <= 1)), 3)
                cell["median_error_kms"] = round(float(np.nanmedian([s.velocity_error for _, s in states])), 1)
            cell["median_sn"] = round(float(np.median([r["sn"] for r in mine])), 2) if mine else None
            out[f"{kind} {signal}"] = cell
    return out


def few_pixels(rows: list[Row]) -> Row:
    out: Row = {}
    for group in ("sky_test", "science", "pair_test"):
        mine = [r for r in rows if r["set"] == group]
        out[group] = {"files": len(mine)} | {k: sum(r[k] < FEW_PIXELS for r in mine) for k in ("good_any", "good")}
    out["all"] = {k: sum(v[k] for v in out.values()) for k in ("files", "good_any", "good")}
    return out


def chance_over_limit(calibration_fibers: int, test_fibers: int) -> float:
    """Chance that more than SKY_LIMIT test fibers pass, if each class wins its own fibers and both sets are alike.

    The test fibers above the r-th largest calibration value follow a negative binomial law, and three classes add."""
    share = calibration_fibers / (calibration_fibers + test_fibers)
    return round(float(nbinom.sf(SKY_LIMIT, len(KINDS) * (SKY_ABOVE + 1), share)), 3)


def evaluate(rows: list[Row], record: Row) -> Row:
    model = calibration.parse(record)
    sky = [r for r in rows if r["set"] == "sky_test"]
    verdicts = [decide(r["best"], detect=model.detect) for r in sky]
    given = [(r, v) for r, v in zip(sky, verdicts, strict=True) if v.label != UNDECIDED and v.best is not None]
    out: Row = {"few_pixels": few_pixels(rows)}
    out["sky"] = {
        "fibers": len(sky),
        "classified": len(given),
        "chance_over_limit_before_the_run": chance_over_limit(record["sky_fibers"], len(sky)),
        "classified_at_24": sum(decide(r["best"], detect=GAUSSIAN_DETECT).label != UNDECIDED for r in sky),
        "answers": [
            {k: r[k] for k in ("plate", "mjd", "fiber", "good")}
            | {"label": v.label, "z": round(v.best.z, 5), "delta": v.best.delta, "margin": round(v.margin, 1)}
            for r, v in given
            if v.best is not None
        ],
    }
    out["science"] = judge_science(rows, model)
    out["pairs"] = {kind: judge_pairs(rows, kind, model) for kind in KINDS}
    out["margin"] = T_MARGIN
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", choices=("select", "fetch", "scan", "calibrate", "evaluate"))
    parser.add_argument("--stage", choices=tuple(STAGES), default="calibration")
    parser.add_argument("--data", type=Path)
    args = parser.parse_args()
    if args.action == "select":
        select()
    elif args.action == "fetch":
        fetch(args.stage, args.data)
    elif args.action == "scan":
        scan(args.stage, args.data)
    elif args.action == "calibrate":
        record = calibrate(fitted("calibration"))
        CALIBRATION.write_text(json.dumps(record, indent=1, allow_nan=False) + "\n")
        print(json.dumps(record, indent=1))
    else:
        result = evaluate(fitted("test"), json.loads(CALIBRATION.read_text()))
        RESULT.write_text(json.dumps(result, indent=1, allow_nan=False) + "\n")
        print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
