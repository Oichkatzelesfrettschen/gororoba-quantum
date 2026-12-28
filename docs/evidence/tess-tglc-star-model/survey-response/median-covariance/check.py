"""Verify the archived finite-median TESS score and selection decisions."""

from __future__ import annotations

import gzip
import hashlib
import json
import math
from itertools import product
from pathlib import Path
from typing import Any
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
FLUXES = (2.6, 5.2, 10.4, 26.0, 100.0)
MOTIONS = ((-12, 0), (0, 12), (12, 12))
MODES = ("median", "finite-diagonal", "finite-covariance")


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_bytes(name: str) -> bytes:
    data = (ROOT / name).read_bytes()
    return gzip.decompress(data) if name.endswith(".gz") else data


def read(name: str) -> dict[str, Any]:
    result: dict[str, Any] = json.loads(read_bytes(name))
    return result


def max_score(row: dict[str, Any], mode: str) -> float:
    peaks = row["tile_maxima"][mode]
    require(len(peaks) == 4 and all(math.isfinite(value) for value in peaks), "incomplete tile maxima")
    return float(max(peaks))


def count(rows: list[dict[str, Any]], mode: str, cutoff: float) -> tuple[list[int], list[int]]:
    flags = [r["sector"] for r in rows if max_score(r, mode) > cutoff]
    recoveries = [
        sum(
            p["lanes"][mode]["near"] > max(cutoff, p["lanes"][mode]["far"])
            for row in rows
            for p in row["plants"]
            if p["flux"] == flux
        )
        for flux in FLUXES
    ]
    return flags, recoveries


def check_case_grid(rows: list[dict[str, Any]]) -> None:
    expected = set(product(range(4), FLUXES[:3], MOTIONS)) | {(0, f, (12, 12)) for f in FLUXES[3:]}
    for row in rows:
        cases = row["plants"]
        require(row["trials"] == 8192 and len(cases) == len(expected), "changed trial volume")
        require({(p["tile"], p["flux"], tuple(p["motion"])) for p in cases} == expected, "changed plant grid")
        require(
            all(math.isfinite(p["lanes"][m][k]) for p in cases for m in MODES for k in ("near", "far")),
            "nonfinite plant score",
        )


def check_opened(cadence: str, training: list[int], held: list[int], donor: int) -> dict[str, Any]:
    calibration = read(f"calibration{cadence}.json.gz")
    result = read(f"test{cadence}.json.gz")
    require(
        result["calibration_sha256"] == digest(read_bytes(f"calibration{cadence}.json.gz")),
        "calibration reference differs",
    )
    require([r["sector"] for r in calibration["records"]] == training, "training roster differs")
    require([r["sector"] for r in result["records"]] == held, "comparison roster differs")
    require(
        all(r["trials"] == 8192 and r["donor_sector"] == donor for r in calibration["records"] + result["records"]),
        "survey provenance differs",
    )
    check_case_grid(result["records"])
    for mode, cutoff in calibration["cutoffs"].items():
        require(cutoff == max(max_score(row, mode) for row in calibration["records"]), "cutoff differs from maximum")
        flags, recovered = count(result["records"], mode, cutoff)
        stated = result["summary"][mode]
        require(
            flags == stated["flags"] and recovered == [stated["recovery"][str(f)]["recovered"] for f in FLUXES],
            "opened recovery recount differs",
        )
    return calibration


def check_pixels(sector: int, expected_manifest: str) -> float:
    name = f"s{sector:03d}"
    manifest = read(f"{name}.json")
    require(digest(read_bytes(f"{name}.json")) == expected_manifest, "archived exposure manifest differs")
    require(digest(read_bytes(f"{name}.npz")) == manifest["cube_sha256"], "archived pixel bytes differ")
    require(
        (manifest["sector"], manifest["camera"], manifest["ccd"], manifest["row"], manifest["columns"])
        == (sector, 1, 4, 1536, [896, 1184, 1472, 1760]),
        "archived footprint differs",
    )
    frames = manifest["receipts"]
    require(len(frames) == len({r["key"] for r in frames}) == 48, "archive support changes")
    require(
        all(r["quality"] == 0 and 199 <= (r["times"][1] - r["times"][0]) * 86400 <= 201 for r in frames),
        "archive cadence or quality differs",
    )
    first, last = frames[0]["times"], frames[-1]["times"]
    require(
        all(a["times"][1] <= b["times"][0] for a, b in zip(frames[:-1], frames[1:], strict=True)),
        "archive exposures overlap",
    )
    return (last[0] + last[1]) / 2 - (first[0] + first[1]) / 2


def check_sources(calibration: dict[str, Any]) -> None:
    with ZipFile(ROOT / "replay-sources.zip") as source:
        entries = source.namelist()
        require(
            len(entries) == len(set(entries))
            and all(Path(name).name == name and name.endswith(".py") for name in entries),
            "unsafe source archive names",
        )
        for path in ("finite.py", "detector.py", "replay.py", "score.py", "median_experiment.py"):
            name = "experiment.py" if path == "median_experiment.py" else path
            require(digest(source.read(path)) == calibration["sources"][name], "frozen source differs")
        whole = source.read("prospective.py")
        partial = source.read("short_arc.py")
        require(
            whole.count(b" < 20:") == 1 and whole.replace(b" < 20:", b" < 12:") == partial,
            "short arc changes more than the admission span",
        )


def main() -> None:
    short = read("sector111.json")
    train200 = [56, 57, 60, 61, 63, 64, 67, 68, 70, 71, 74, 75, 77, 78, 80, 81, 83, 84, 87, 88, 90, 91, 94, 95, 97, 98]
    check_opened(
        "600",
        [28, 29, 31, 32, 33, 35, 36, 37, 40, 41, 42, 46, 47, 48, 50, 51, 52, 54, 55],
        [30, 34, 38, 45, 49, 53],
        27,
    )
    cal = check_opened("200", train200, [101, 102, 103, 105, 106, 107, 108, 109, 110], 58)
    require(short["training_sha256"] == digest(read_bytes("calibration200.json.gz")), "sector 111 changes calibration")
    require(short["opened_sha256"] == digest(read_bytes("test200.json.gz")), "sector 111 changes prior diagnostic")
    opened = read("test200.json.gz")["records"]
    opened_max = max(max_score(r, "finite-covariance") for r in opened)
    flags, recovered = count(opened, "finite-covariance", opened_max)
    require(flags == [] and recovered[2] == 53, "retrospective recovery recount differs")
    require(short["cutoffs"] == {**cal["cutoffs"], "finite-covariance-strict": opened_max}, "frozen cutoffs differ")
    row = short["record"]
    require(row["sector"] == 111 and row["donor_sector"] == 58, "wrong prospective sector")
    duration = check_pixels(111, row["manifest_sha256"])
    check_pixels(58, row["donor_manifest_sha256"])
    require(row["donor_manifest_sha256"] == cal["records"][0]["donor_manifest_sha256"], "sector 111 changes donor")
    require(12 <= duration < 20 and abs(duration - row["span_days"]) < 1e-10, "wrong short-arc status")
    check_case_grid([row])
    check_sources(cal)
    for label, cutoff in short["cutoffs"].items():
        model = "finite-covariance" if label.endswith("-strict") else label
        flags, recovered = count([row], model, cutoff)
        summary = short["summary"][label]
        require(
            flags == summary["flags"] and recovered == [summary["recovery"][str(f)]["recovered"] for f in FLUXES],
            "sector 111 recovery recount differs",
        )
        print(f"{label}: {recovered[2]}/12 at 10.4 electrons/s; {len(flags)}/1 flags")


if __name__ == "__main__":
    main()
