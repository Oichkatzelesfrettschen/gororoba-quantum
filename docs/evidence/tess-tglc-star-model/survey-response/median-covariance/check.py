"""Verify the archived finite-median TESS score and selection decisions."""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
from itertools import product
from pathlib import Path
from statistics import median
from typing import Any
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
FLUXES = (2.6, 5.2, 10.4, 26.0, 100.0)
MOTIONS = ((-12, 0), (0, 12), (12, 12))
MODES = ("median", "finite-diagonal", "finite-covariance")
FROZEN_FILES = (
    "OPENED-PROTOCOL.md",
    "PROTOCOL.md",
    "SHORT-ARC.md",
    "calibration200.json.gz",
    "calibration600.json.gz",
    "donor-and-threshold.json",
    "protocol-time.txt",
    "replay-sources.zip",
    "sector111.json",
    "short-arc-time.txt",
    "test200.json.gz",
    "test600.json.gz",
)
FROZEN_ENTRY_POINTS = {
    "prospective.py": "293ada9cccbe8db5c15e3946d04def072c3d300e68bc74ff9c586e234b1aca8f",
    "short_arc.py": "afb7466ddbe9ea5e5b99ed731d5c425ed5f39cd3f787aafbda558fa1663a0f1a",
}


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


def decisions(rows: list[dict[str, Any]], mode: str, cutoff: float) -> tuple[list[int], dict[str, Any]]:
    flags = [row["sector"] for row in rows if max_score(row, mode) > cutoff]
    recovery = {}
    for flux in FLUXES:
        by_sector = dict.fromkeys((row["sector"] for row in rows), 0)
        margins = []
        below = 0
        lost = 0
        for row in rows:
            for plant in row["plants"]:
                if plant["flux"] != flux:
                    continue
                lane = plant["lanes"][mode]
                margins.append(lane["near"] - cutoff)
                if lane["near"] <= cutoff:
                    below += 1
                elif lane["near"] <= lane["far"]:
                    lost += 1
                else:
                    by_sector[row["sector"]] += 1
        recovery[str(flux)] = {
            "recovered": sum(by_sector.values()),
            "n": len(margins),
            "below_cutoff": below,
            "lost_to_competitor": lost,
            "median_margin": median(margins),
            "recovered_by_sector": {str(sector): count for sector, count in by_sector.items()},
        }
    return flags, recovery


def check_summary(
    rows: list[dict[str, Any]], mode: str, cutoff: float, summary: dict[str, Any]
) -> tuple[list[int], dict[str, Any]]:
    flags, recovery = decisions(rows, mode, cutoff)
    require(flags == summary["flags"] and recovery == summary["recovery"], f"{mode} decision recount differs")
    groups, flagged = len(rows), len(flags)
    bound = summary["upper95_independent_reference"]
    if flagged == groups:
        require(bound == 1.0, f"{mode} upper bound differs")
    else:
        require(0 < bound < 1, f"{mode} upper bound is outside its domain")
        tail = math.fsum(math.comb(groups, k) * bound**k * (1 - bound) ** (groups - k) for k in range(flagged + 1))
        require(math.isclose(tail, 0.05, rel_tol=1e-12), f"{mode} upper bound differs")
    return flags, recovery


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
    require(donor not in training + held and set(training).isdisjoint(held), "opened cohort roles overlap")
    require(
        all(r["trials"] == 8192 and r["donor_sector"] == donor for r in calibration["records"] + result["records"]),
        "survey provenance differs",
    )
    check_case_grid(result["records"])
    require(set(calibration["cutoffs"]) == set(result["summary"]) == set(MODES), "opened score lanes differ")
    for mode, cutoff in calibration["cutoffs"].items():
        require(cutoff == max(max_score(row, mode) for row in calibration["records"]), "cutoff differs from maximum")
        check_summary(result["records"], mode, cutoff, result["summary"][mode])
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
    frozen_sources = calibration["sources"]
    require(digest(read_bytes("OPENED-PROTOCOL.md")) == frozen_sources["PROTOCOL.md"], "opened protocol differs")
    with ZipFile(ROOT / "replay-sources.zip") as source:
        entries = source.namelist()
        require(
            len(entries) == len(set(entries))
            and all(Path(name).name == name and name.endswith(".py") for name in entries),
            "unsafe source archive names",
        )
        for path in ("finite.py", "detector.py", "replay.py", "score.py", "median_experiment.py"):
            name = "experiment.py" if path == "median_experiment.py" else path
            require(digest(source.read(path)) == frozen_sources[name], f"frozen source differs: {path}")
        for name, expected in FROZEN_ENTRY_POINTS.items():
            require(digest(source.read(name)) == expected, f"frozen entry point differs: {name}")
        whole = source.read("prospective.py")
        partial = source.read("short_arc.py")
        require(
            whole.count(b" < 20:") == 1 and whole.replace(b" < 20:", b" < 12:") == partial,
            "short arc changes more than the admission span",
        )


def check_frozen_files() -> None:
    lines = (ROOT / "SHA256SUMS").read_text(encoding="ascii").splitlines()
    require(len(lines) == len(FROZEN_FILES), "incomplete frozen receipt manifest")
    for name, line in zip(FROZEN_FILES, lines, strict=True):
        require(line == f"{digest((ROOT / name).read_bytes())}  {name}", f"frozen receipt differs: {name}")


def same_values(reference: Any, replay: Any) -> bool:
    if type(reference) is not type(replay):
        return False
    if isinstance(reference, dict):
        return reference.keys() == replay.keys() and all(
            same_values(value, replay[key]) for key, value in reference.items()
        )
    if isinstance(reference, list):
        return len(reference) == len(replay) and all(same_values(a, b) for a, b in zip(reference, replay, strict=True))
    if isinstance(reference, float):
        return math.isclose(reference, replay, rel_tol=1e-12, abs_tol=1e-13)
    return bool(reference == replay)


def check_replay(short: dict[str, Any], replay_path: Path) -> None:
    replay = json.loads(replay_path.read_bytes())
    require(short["cutoffs"] == replay["cutoffs"], "pixel replay changed a cutoff")
    require(same_values(short, replay), "pixel replay differs beyond the numerical tolerance")
    reference, observed = short["record"], replay["record"]
    for label, cutoff in short["cutoffs"].items():
        mode = "finite-covariance" if label.endswith("-strict") else label
        require(
            (max_score(reference, mode) > cutoff) == (max_score(observed, mode) > cutoff), "pixel replay changed a flag"
        )
        for a, b in zip(reference["plants"], observed["plants"], strict=True):
            near, far = a["lanes"][mode]["near"], a["lanes"][mode]["far"]
            replay_near, replay_far = b["lanes"][mode]["near"], b["lanes"][mode]["far"]
            require(
                (near <= cutoff, near > max(cutoff, far))
                == (replay_near <= cutoff, replay_near > max(cutoff, replay_far)),
                f"pixel replay changed a {label} plant decision",
            )
    print("Pixel replay agrees within tolerance with identical plant and flag decisions.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compare-replay", type=Path, help="compare a recomputed sector 111 result")
    args = parser.parse_args()
    short = read("sector111.json")
    train200 = [56, 57, 60, 61, 63, 64, 67, 68, 70, 71, 74, 75, 77, 78, 80, 81, 83, 84, 87, 88, 90, 91, 94, 95, 97, 98]
    cal600 = check_opened(
        "600",
        [28, 29, 31, 32, 33, 35, 36, 37, 40, 41, 42, 46, 47, 48, 50, 51, 52, 54, 55],
        [30, 34, 38, 45, 49, 53],
        27,
    )
    cal = check_opened("200", train200, [101, 102, 103, 105, 106, 107, 108, 109, 110], 58)
    require(cal["sources"] == cal600["sources"], "opened cadence comparisons use different sources")
    require(short["training_sha256"] == digest(read_bytes("calibration200.json.gz")), "sector 111 changes calibration")
    require(short["opened_sha256"] == digest(read_bytes("test200.json.gz")), "sector 111 changes prior diagnostic")
    opened = read("test200.json.gz")["records"]
    opened_max = max(max_score(r, "finite-covariance") for r in opened)
    flags, recovery = decisions(opened, "finite-covariance", opened_max)
    require(flags == [] and recovery["10.4"]["recovered"] == 53, "retrospective recovery recount differs")
    require(short["cutoffs"] == {**cal["cutoffs"], "finite-covariance-strict": opened_max}, "frozen cutoffs differ")
    row = short["record"]
    require(row["sector"] == 111 and row["donor_sector"] == 58, "wrong prospective sector")
    duration = check_pixels(111, row["manifest_sha256"])
    check_pixels(58, row["donor_manifest_sha256"])
    require(row["donor_manifest_sha256"] == cal["records"][0]["donor_manifest_sha256"], "sector 111 changes donor")
    require(12 <= duration < 20 and abs(duration - row["span_days"]) < 1e-10, "wrong short-arc status")
    check_case_grid([row])
    check_sources(cal)
    require(set(short["summary"]) == set(short["cutoffs"]), "sector 111 score lanes differ")
    counts = {}
    for label, cutoff in short["cutoffs"].items():
        model = "finite-covariance" if label.endswith("-strict") else label
        flags, recovery = check_summary([row], model, cutoff, short["summary"][label])
        counts[label] = recovery["10.4"], len(flags)
    check_frozen_files()
    for label, (faint, flag_count) in counts.items():
        print(f"{label}: {faint['recovered']}/{faint['n']} at 10.4 electrons/s; {flag_count}/1 flags")
    if args.compare_replay is not None:
        check_replay(short, args.compare_replay)


if __name__ == "__main__":
    main()
