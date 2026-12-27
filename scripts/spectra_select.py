"""Draw the development and held-out SDSS spectrum lists for the layered analyzer.

The rule reads no spectrum: SkyServer rows with zwarning = 0 of the legacy programme, thinned by
specObjID modulo 997, ordered by the sha256 of specObjID. The first 10 of each class are the
development set and the next 20 the held-out set. Run with --out to write the list.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import urllib.parse
import urllib.request
from pathlib import Path

ENDPOINT = "https://skyserver.sdss.org/dr17/SkyServerWS/SearchTools/SqlSearch"
QUERY = (
    "select specObjID,plate,mjd,fiberid,class,z from specObj "
    "where zwarning=0 and programname='legacy' and plate between 266 and 3000 "
    "and class='{cls}' and specObjID % 997 = 0"
)
CLASSES = ("STAR", "GALAXY", "QSO")
DEVELOPMENT, HELD_OUT = 10, 20


def candidates(cls: str) -> list[dict[str, str]]:
    url = ENDPOINT + "?" + urllib.parse.urlencode({"cmd": QUERY.format(cls=cls), "format": "csv"})
    request = urllib.request.Request(url, headers={"User-Agent": "generic-client"})
    with urllib.request.urlopen(request, timeout=300) as response:
        text = response.read().decode()
    rows = list(csv.DictReader(io.StringIO(text.split("\n", 1)[1])))
    return sorted(rows, key=lambda row: hashlib.sha256(row["specObjID"].encode()).hexdigest())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    spectra = []
    for cls in CLASSES:
        rows = candidates(cls)
        if len(rows) < DEVELOPMENT + HELD_OUT:
            raise SystemExit(f"{cls}: only {len(rows)} candidates")
        for index, row in enumerate(rows[: DEVELOPMENT + HELD_OUT]):
            spectra.append(
                {
                    "split": "development" if index < DEVELOPMENT else "held_out",
                    "class": cls,
                    "plate": int(row["plate"]),
                    "mjd": int(row["mjd"]),
                    "fiber": int(row["fiberid"]),
                    "z": float(row["z"]),
                }
            )
    record = {"release": "SDSS DR17", "query": QUERY, "order": "sha256 of specObjID", "spectra": spectra}
    args.out.write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
