"""Admit a 200-second TESS group before invoking the frozen scorer."""

from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import math
import re
import runpy
import shutil
import subprocess
import sys
import tarfile
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from functools import partial
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any, NamedTuple
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[4]
SHARED_COMMIT = "c0c67d19546b1ff0da4256623c4c09baf8b2ae9f"
MAST = "https://mast.stsci.edu/api/v0/invoke"
MIN_DAYS = 20
REJECTED = 3
FITS_BLOCK = 2880
SECONDS_PER_DAY = 86400
DIAGNOSTIC_SECTOR = 111
FROZEN_DONOR = 58
STRICT_LANE = "finite-covariance-strict"
ARCHIVE_KEY = re.compile(
    r"tess/public/ffi/s([0-9]{4})/[0-9]{4}/[0-9]{3}/1-4/(tess[0-9]{13})-s\1-1-4-[0-9]{4}-[a-z]_ffic\.fits"
)


class Rejected(ValueError):
    """The available observing support falls outside the protocol."""


class Frame(NamedTuple):
    key: str
    quality: int
    header: Any
    offset: int


def save(path: Path, data: object) -> None:
    with path.open("x", encoding="utf-8") as stream:
        json.dump(data, stream, indent=2, allow_nan=False)
        stream.write("\n")


def check_cohort(sector: int, expanded: bool) -> None:
    if expanded:
        if sector != DIAGNOSTIC_SECTOR:
            raise ValueError("The expanded-arc diagnostic requires sector 111")
    elif not 112 <= sector <= 9999 or sector == 1751:
        raise ValueError("The fresh test requires a sector beyond the audited roster")


def observation(sector: int) -> dict[str, Any] | None:
    obs_id = f"tess-s{sector:04d}-1-4"
    filters = [
        {"paramName": "obs_collection", "values": ["TESS"]},
        {"paramName": "obs_id", "values": [obs_id]},
    ]
    query = {
        "service": "Mast.Caom.Filtered",
        "params": {
            "columns": "obs_id,obs_collection,dataproduct_type,calib_level,t_min,t_max",
            "filters": filters,
        },
        "format": "json",
        "page": 1,
        "pagesize": 2,
    }
    request = Request(MAST, data=urlencode({"request": json.dumps(query)}).encode())
    with urlopen(request, timeout=22) as response:  # noqa: S310 - fixed HTTPS archive endpoint
        raw = response.read(250_001)
    if len(raw) > 250_000:
        raise ValueError("MAST observation reply exceeds its byte limit")
    return observation_row(json.loads(raw), obs_id)


def observation_row(reply: dict[str, Any], obs_id: str) -> dict[str, Any] | None:
    rows = reply.get("data")
    if (
        reply.get("status") != "COMPLETE"
        or not isinstance(rows, list)
        or reply.get("paging", {}).get("rowsFiltered") != len(rows)
        or len(rows) > 1
    ):
        raise ValueError("MAST observation reply is incomplete or ambiguous")
    if not rows:
        return None
    row = rows[0]
    identity = (row["obs_id"], row["obs_collection"], row["dataproduct_type"], row["calib_level"])
    if identity != (obs_id, "TESS", "image", 3):
        raise ValueError("MAST returned a different observation or product")
    start, stop = row["t_min"], row["t_max"]
    if not all(isinstance(value, (int, float)) and math.isfinite(value) for value in (start, stop)) or stop <= start:
        raise ValueError("MAST observation timing is invalid")
    return {**row, "span_days": stop - start}


def header_only(acquire: Any, sector: int, key: str) -> Frame:
    match = ARCHIVE_KEY.fullmatch(key)
    if not match or int(match[1]) != sector:
        raise ValueError(f"Unexpected S3 key for sector {sector}: {key}")
    raw = bytearray()
    # A FITS header ends at a block boundary. Read only through the image header.
    for _ in range(64):
        raw.extend(acquire.byte_range(key, len(raw), FITS_BLOCK))
        parsed = acquire.parse_headers(raw)
        if parsed is not None:
            header, offset = parsed
            identity = (header["CAMERA"], header["CCD"], header.get("SECTOR", sector))
            if offset != len(raw) or identity != (1, 4, sector):
                raise ValueError(f"Unexpected FITS header identity for {key}")
            return Frame(key, int(header["DQUALITY"]), header, offset)
    raise ValueError(f"FITS header exceeds its block limit for {key}")


def selected_frames(acquire: Any, sampled: list[Frame]) -> tuple[list[Frame], float]:
    if len(sampled) != acquire.HEADER_SAMPLE or len({frame.key for frame in sampled}) != len(sampled):
        raise ValueError("Header sample has the wrong size or duplicate exposure keys")
    eligible = [frame for frame in sampled if frame.quality == 0]
    if len(eligible) < acquire.FRAMES:
        raise Rejected(f"Only {len(eligible)} headers have quality zero")
    selected = [eligible[index] for index in acquire.midpoint_ranks(len(eligible), acquire.FRAMES)]
    bounds = []
    for frame in selected:
        header = frame.header
        start, stop, exposure = (float(header[name]) for name in ("TSTART", "TSTOP", "EXPOSURE"))
        if (
            not all(math.isfinite(number) for number in (start, stop, exposure))
            or not 199 <= (stop - start) * SECONDS_PER_DAY <= 201
            or exposure <= 0
        ):
            raise Rejected(f"Invalid cadence or timing for {frame.key}")
        if (header.get("BSCALE", 1), header.get("BZERO", 0)) != (1, 0):
            raise Rejected(f"Unsupported FITS image scaling for {frame.key}")
        unit = header.get("BUNIT", "").strip().lower()
        if unit not in {"electrons/s", "electron/s", "e-/s"}:
            raise Rejected(f"Unexpected detector units for {frame.key}")
        if (
            header["NAXIS1"] < max(acquire.COLUMNS) + acquire.SIZE - 1
            or header["NAXIS2"] < acquire.ROW + acquire.SIZE - 1
        ):
            raise Rejected(f"Incomplete detector footprint for {frame.key}")
        bounds.append((start, stop))
    if any(left[1] > right[0] for left, right in zip(bounds[:-1], bounds[1:], strict=True)):
        raise Rejected("Selected exposures overlap or are out of order")
    span = sum(bounds[-1]) / 2 - sum(bounds[0]) / 2
    if span < MIN_DAYS:
        raise Rejected(f"Selected midpoint span {span:.6f} days is below {MIN_DAYS} days")
    return selected, span


def diagnostic_overlap(selected: list[Frame], short_manifest: dict[str, Any]) -> dict[str, Any]:
    def cadence(key: str) -> str:
        match = ARCHIVE_KEY.fullmatch(key)
        if not match or int(match[1]) != DIAGNOSTIC_SECTOR:
            raise ValueError(f"Unexpected sector 111 cadence key {key}")
        return match[2]

    prior = {cadence(row["key"]): row["key"] for row in short_manifest["receipts"]}
    current = {cadence(row.key): row.key for row in selected}
    shared = sorted(prior.keys() & current.keys())
    if len(prior) != 48 or len(current) != 48:
        raise ValueError("Unexpected duplicate sector 111 cadence identity")
    return {
        "prior_exposures": len(prior),
        "selected_exposures": len(current),
        "shared_cadences": shared,
        "shared_exact_keys": sum(prior[key] == current[key] for key in shared),
        "changed_versions": [key for key in shared if prior[key] != current[key]],
        "new_to_selected_sample": sorted(current.keys() - prior.keys()),
    }


def unpack(root: Path, verified: dict[str, Any]) -> Path:
    verified["check_frozen_files"]()
    verified["check_sources"](verified["read"]("calibration200.json.gz"))
    shared = root / "shared.tar"
    with shared.open("xb") as stream:
        subprocess.run(
            ["git", "archive", SHARED_COMMIT, "gororoba_quantum"],
            cwd=REPO,
            stdout=stream,
            check=True,
        )  # noqa: S603, S607 - pinned commit and repository directory
    with tarfile.open(shared) as tar:
        tar.extractall(root, filter="data")
    experiment = root / "docs/evidence/tess-tglc-star-model"
    experiment.mkdir(parents=True)
    with ZipFile(ROOT / "replay-sources.zip") as source:
        # The frozen checker admits only distinct direct Python filenames.
        for name in source.namelist():
            with (experiment / name).open("xb") as stream:
                stream.write(source.read(name))
    shared_modules = root / "gororoba_quantum"
    frozen_parallel = verified["read"]("calibration200.json.gz")["sources"]["parallel.py"]
    if verified["digest"]((shared_modules / "parallel.py").read_bytes()) != frozen_parallel:
        raise ValueError("Pinned shared parallel module differs")
    sys.path[:0] = [str(experiment), str(shared_modules)]
    return experiment


def frozen_scores(verified: dict[str, Any], directory: Path, sector: int, donor: Path) -> dict[str, Any]:
    experiment = importlib.import_module("median_experiment")
    prospective = importlib.import_module("prospective")
    prior = verified["read"]("sector111.json")
    calibration = verified["read"]("calibration200.json.gz")
    cuts = {**prospective.CUTS, STRICT_LANE: prospective.STRICT}
    if (
        cuts != prior["cutoffs"]
        or prospective.CUTS != calibration["cutoffs"]
        or calibration["donor_sector"] != FROZEN_DONOR
    ):
        raise ValueError("Frozen donor or cutoffs differ")
    donor_hash = calibration["records"][0]["donor_manifest_sha256"]
    verified["check_pixels"](FROZEN_DONOR, donor_hash)
    row = experiment.sector_run((directory, sector, donor, FROZEN_DONOR, True))
    if row["donor_manifest_sha256"] != donor_hash:
        raise ValueError("Scorer donor manifest differs")
    verified["check_case_grid"]([row])
    summary = experiment.summarize([row], prospective.CUTS)
    summary[STRICT_LANE] = experiment.summarize([row], {"finite-covariance": prospective.STRICT})["finite-covariance"]
    return {
        "cutoffs": cuts,
        "training_sha256": verified["digest"](verified["read_bytes"]("calibration200.json.gz")),
        "opened_sha256": verified["digest"](verified["read_bytes"]("test200.json.gz")),
        "record": row,
        "summary": summary,
    }


def score_admitted(
    acquire: Any,
    verified: dict[str, Any],
    pool: ThreadPoolExecutor,
    experiment_dir: Path,
    out: Path,
    receipt: dict[str, Any],
    sampled: list[Frame],
    selected: list[Frame],
) -> None:
    # The caller seals the admission receipt before this first image-band request.
    admission = out / "admission.json"
    admitted_bytes = admission.read_bytes()
    if json.loads(admitted_bytes) != receipt:
        raise ValueError("Admission receipt differs from the selected observations")
    receipts, tiles = zip(*pool.map(acquire.one_frame, enumerate(selected)), strict=True)
    stage = experiment_dir / "products"
    stage.mkdir()
    sector = receipt["sector"]
    cube = stage / f"s{sector:03d}.npz"
    numpy = importlib.import_module("numpy")
    with cube.open("xb") as stream:
        numpy.savez_compressed(
            stream, cube=numpy.stack(tiles, axis=1), times=numpy.array([row["times"] for row in receipts])
        )
    with cube.open("rb") as stream:
        cube_hash = hashlib.file_digest(stream, "sha256").hexdigest()
    save(
        cube.with_suffix(".json"),
        {
            "sector": sector,
            "camera": acquire.CAMERA,
            "ccd": acquire.CCD,
            "row": acquire.ROW,
            "columns": acquire.COLUMNS,
            "source": acquire.BUCKET,
            "listed": receipt["listed"],
            "sampled_headers": [{"key": frame.key, "quality": frame.quality} for frame in sampled],
            "listing_sha256": receipt["listing_sha256"],
            "cube_sha256": cube_hash,
            "receipts": receipts,
        },
    )
    result = frozen_scores(verified, stage, sector, ROOT)
    if admission.read_bytes() != admitted_bytes:
        raise ValueError("Admission receipt changed during scoring")
    result["mode"] = receipt["mode"]
    result["admission_sha256"] = verified["digest"](admitted_bytes)
    if receipt["mode"] == "expanded-arc-diagnostic":
        result["short_arc_overlap"] = receipt["short_arc_overlap"]
        result["short_arc_reference_sha256"] = verified["digest"](verified["read_bytes"]("sector111.json"))
    save(stage / "result.json", result)
    pending = out / ".products"
    shutil.copytree(stage, pending)
    pending.rename(out / "products")


def run(sector: int, expanded: bool, out: Path, score: bool) -> int:
    check_cohort(sector, expanded)
    out.mkdir()
    verified = runpy.run_path(str(ROOT / "check.py"))
    verified["check_frozen_files"]()
    prior = verified["read"]("sector111.json")
    receipt: dict[str, Any] = {
        "started_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "mode": "expanded-arc-diagnostic" if expanded else "fresh-transfer",
        "sector": sector,
        "camera": 1,
        "ccd": 4,
        "minimum_midpoint_span_days": MIN_DAYS,
        "cutoffs": prior["cutoffs"],
        "donor_sector": FROZEN_DONOR,
        "mast_endpoint": MAST,
    }
    try:
        coverage = observation(sector)
        receipt["mast_observation"] = coverage
        if coverage is None:
            raise Rejected("MAST has no released Camera 1 CCD 4 observation for this sector")
        if coverage["span_days"] < MIN_DAYS:
            raise Rejected(f"MAST coverage {coverage['span_days']:.6f} days is below {MIN_DAYS} days")

        with TemporaryDirectory(prefix="tess-full-arc-") as temporary:
            experiment_dir = unpack(Path(temporary), verified)
            acquire = importlib.import_module("acquire")
            try:
                with ThreadPoolExecutor(max_workers=16) as pool:
                    keys = acquire.list_sector(sector, pool)
                    receipt["listed"] = len(keys)
                    receipt["pixel_transport"] = acquire.BUCKET
                    receipt["listing_sha256"] = verified["digest"]("\n".join(keys).encode())
                    if len(keys) < acquire.HEADER_SAMPLE:
                        raise Rejected(f"S3 lists {len(keys)} files, below the registered header sample")
                    sample_keys = [keys[index] for index in acquire.midpoint_ranks(len(keys), acquire.HEADER_SAMPLE)]
                    sampled = list(pool.map(partial(header_only, acquire, sector), sample_keys))
                    receipt["sampled_headers"] = [{"key": frame.key, "quality": frame.quality} for frame in sampled]
                    selected, span = selected_frames(acquire, sampled)
                    receipt["midpoint_span_days"] = span
                    receipt["selected"] = [
                        {
                            "key": frame.key,
                            "quality": frame.quality,
                            "times": [float(frame.header[name]) for name in ("TSTART", "TSTOP")],
                        }
                        for frame in selected
                    ]
                    if expanded:
                        original_manifest = verified["read"]("s111.json")
                        if (
                            verified["digest"](verified["read_bytes"]("s111.json"))
                            != prior["record"]["manifest_sha256"]
                        ):
                            raise ValueError("Original short-arc manifest differs")
                        receipt["short_arc_overlap"] = diagnostic_overlap(selected, original_manifest)
                        receipt["short_arc_midpoint_span_days"] = prior["record"]["span_days"]
                    receipt.update(state="admitted", admitted_utc=datetime.now(UTC).isoformat(timespec="seconds"))
                    save(out / "admission.json", receipt)
                    if score:
                        score_admitted(acquire, verified, pool, experiment_dir, out, receipt, sampled, selected)
            finally:
                for connection in acquire.CONNECTIONS:
                    connection.close()
    except Rejected as error:
        receipt.update(state="rejected", reason=str(error))
        save(out / "admission.json", receipt)
        print(error)
        return REJECTED
    print("Completed frozen pixel scoring." if score else "Admitted by metadata and headers.")
    return 0


def main() -> int:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("sector", type=int)
    cli.add_argument("--out", type=Path, required=True, help="new directory for the admission receipt and products")
    cli.add_argument("--expanded-111", action="store_true", help="treat sector 111 as a previously opened diagnostic")
    cli.add_argument("--score", action="store_true", help="retrieve pixels and score after admission")
    args = cli.parse_args()
    try:
        return run(args.sector, args.expanded_111, args.out, args.score)
    except (ValueError, OSError, KeyError, subprocess.CalledProcessError, HTTPError, URLError) as error:
        cli.exit(1, f"Full-arc run failed: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
