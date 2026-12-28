#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Two checks of the spectrum analyzer on files it has not read: empty-sky fibers, and one velocity offset a template.

  fresh_checks.py select                    write fresh-selection.json from catalog rows alone
  fresh_checks.py evaluate --data DIR       fetch the files into DIR, print the result, write fresh-checks.json

The offset of a template is the median velocity difference of the held-out spectra it fitted best (held_out.json).
"""

import argparse
import csv
import hashlib
import io
import json
import sys
import urllib.parse
import urllib.request
from functools import partial
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import spectra_sdss as s  # noqa: E402

import parallel  # noqa: E402
from spectra.classify import UNDECIDED  # noqa: E402

LIGHT = 299792.458
QUERY = (
    "select specObjID,plate,mjd,fiberid,class,z from {table} where programname='legacy' "
    "and plate between 266 and 3000 and {rule}"
)
# kind: table, rule, first rank kept, count. Ranks 0 to 29 of stars and galaxies are the first study's.
KINDS = {
    "STAR": ("specObj", "specObjID % 997 = 0 and zwarning=0 and class='STAR'", 30, 60),
    "GALAXY": ("specObj", "specObjID % 997 = 0 and zwarning=0 and class='GALAXY'", 30, 30),
    "SKY": ("specObjAll", "specObjID % 97 = 0 and sourceType='SKY'", 0, 200),
}


def select() -> None:
    out = []
    for kind, (table, rule, first, count) in KINDS.items():
        text = urllib.parse.urlencode({"cmd": QUERY.format(table=table, rule=rule), "format": "csv"})
        address = "https://skyserver.sdss.org/dr17/SkyServerWS/SearchTools/SqlSearch?" + text
        request = urllib.request.Request(address, headers={"User-Agent": "generic-client"})
        with urllib.request.urlopen(request, timeout=300) as answer:
            rows = list(csv.DictReader(io.StringIO(answer.read().decode().split("\n", 1)[1])))
        rows.sort(key=lambda row: hashlib.sha256(row["specObjID"].encode()).hexdigest())
        print(kind, len(rows), "rows")
        if len(rows) < first + count:
            raise SystemExit(f"{kind}: too few rows")
        out += [
            {"class": kind, "plate": int(r["plate"]), "mjd": int(r["mjd"]), "fiber": int(r["fiberid"])}
            | {"z": float(r["z"])}
            for r in rows[first : first + count]
        ]
    (HERE / "fresh-selection.json").write_text(json.dumps(out, indent=0) + "\n")


def with_pixels(data: Path, templates: list[Any], row: dict[str, Any]) -> dict[str, Any]:
    """The analysis of a file, with its count of pixels that the reader keeps and of all pixels."""
    weight = s.read(data, row).weight
    return {**s.analyze(data, templates, row), "good_pixels": int((weight > 0).sum()), "pixels": len(weight)}


def velocity(row: dict[str, Any]) -> tuple[float, float]:
    """Difference from the reference and its stated error, km/s."""
    verdict = row["verdict"]
    return tuple(LIGHT * v / (1 + row["z"]) for v in (verdict["z"] - row["z"], verdict["z_error"]))


def offsets() -> dict[str, float]:
    """Median velocity difference of each star or galaxy template with at least two right held-out answers."""
    found: dict[str, list[float]] = {}
    for row in json.loads((HERE / "held_out.json").read_text())["spectra"]:
        if row["class"] != "QSO" and row["verdict"]["label"] == row["class"]:
            found.setdefault(row["verdict"]["template"], []).append(velocity(row)[0])
    return {name: float(np.median(v)) for name, v in found.items() if len(v) > 1}


def evaluate(data: Path) -> None:
    rows = json.loads((HERE / "fresh-selection.json").read_text())
    s.rows = lambda split: rows
    s.fetch(data, "fresh")
    templates = s.load_templates(data / "templates")
    results = parallel.ordered_map(partial(with_pixels, data, templates), rows, min_items=2)
    known, record = offsets(), {}
    sky = [r for r in results if r["class"] == "SKY"]
    named = [r["verdict"]["label"] for r in sky if r["verdict"]["label"] != UNDECIDED]
    delta = [max(fit["delta"] for fit in r["best"].values()) for r in sky]
    record["sky"] = {
        "n": len(sky),
        "classified": len(named),
        "under_2500_good_pixels": sum(r["good_pixels"] < 2500 for r in sky),
        "classified_under_2500_good_pixels": sum(
            r["good_pixels"] < 2500 and r["verdict"]["label"] != UNDECIDED for r in sky
        ),
        "as": {k: named.count(k) for k in sorted(set(named))},
        "chi_square_gain_percentiles_50_90_99": [round(float(v), 1) for v in np.percentile(delta, [50, 90, 99])],
    }
    for kind in ("STAR", "GALAXY"):
        chosen = [r for r in results if r["class"] == kind]
        right = [r for r in chosen if r["verdict"]["label"] == kind]
        used = [r for r in right if r["verdict"]["template"] in known]
        miss, error = np.array([velocity(r) for r in used]).T
        after = miss - np.array([known[r["verdict"]["template"]] for r in used])
        record[kind.lower()] = {"n": len(chosen), "class_right": len(right), "template_known": len(used)}
        for name, v in (("before", miss), ("after", after)):
            record[kind.lower()][name] = {
                "median_abs_kms": round(float(np.median(abs(v))), 1),
                "median_abs_in_errors": round(float(np.median(abs(v) / error)), 2),
            }
    record["offsets_kms"] = {k: round(v, 1) for k, v in sorted(known.items())}
    print(json.dumps(record, indent=1))
    (HERE / "fresh-checks.json").write_text(
        json.dumps({"summary": record, "spectra": results}, indent=1, allow_nan=False) + "\n"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", choices=("select", "evaluate"))
    parser.add_argument("--data", type=Path)
    args = parser.parse_args()
    select() if args.action == "select" else evaluate(args.data)


if __name__ == "__main__":
    main()
