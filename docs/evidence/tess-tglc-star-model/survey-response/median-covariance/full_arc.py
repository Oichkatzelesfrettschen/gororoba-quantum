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
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import UTC, datetime
from functools import partial
from http.client import HTTPException
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any, NamedTuple, TypeGuard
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
FITS_CARD = 80
RAW_SHAPE = (2136, 2078)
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


def real_value(value: object) -> TypeGuard[int | float]:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def int_card(value: object, expected: int) -> bool:
    return type(value) is int and value == expected


def observation_row(reply: object, obs_id: str) -> dict[str, Any] | None:
    if not isinstance(reply, dict):
        raise ValueError("MAST observation reply is not an object")
    rows, paging = reply.get("data"), reply.get("paging")
    if (
        reply.get("status") != "COMPLETE"
        or not isinstance(rows, list)
        or not isinstance(paging, dict)
        or not int_card(paging.get("rowsFiltered"), len(rows))
        or len(rows) > 1
    ):
        raise ValueError("MAST observation reply is incomplete or ambiguous")
    if not rows:
        return None
    row = rows[0]
    identity = {"obs_id": obs_id, "obs_collection": "TESS", "dataproduct_type": "image"}
    if (
        not isinstance(row, dict)
        or any(row.get(name) != value for name, value in identity.items())
        or not int_card(row.get("calib_level"), 3)
    ):
        raise ValueError("MAST returned a different observation or product")
    start, stop = row.get("t_min"), row.get("t_max")
    if not real_value(start) or not real_value(stop) or stop <= start or not math.isfinite(stop - start):
        raise ValueError("MAST observation timing is invalid")
    return {**identity, "calib_level": 3, "t_min": start, "t_max": stop, "span_days": stop - start}


def optional_sector(header: Any, sector: int) -> bool:
    return "SECTOR" not in header or int_card(header["SECTOR"], sector)


def structural_cards(header: Any, expected: dict[str, int]) -> bool:
    return all(int_card(header.get(name), value) for name, value in expected.items())


def header_only(acquire: Any, sector: int, key: str) -> Frame:
    match = ARCHIVE_KEY.fullmatch(key)
    if not match or int(match[1]) != sector:
        raise ValueError(f"Unexpected S3 key for sector {sector}: {key}")
    fits = importlib.import_module("astropy.io.fits")
    raw = bytearray()
    primary_checked = False
    # For a valid image, the extension's last header block precedes every pixel.
    for _ in range(64):
        start = len(raw)
        raw.extend(acquire.byte_range(key, start, FITS_BLOCK))
        if not primary_checked:
            if not any(raw[i : i + 8] == b"END     " for i in range(start, len(raw), FITS_CARD)):
                continue
            try:
                primary = fits.Header.fromstring(raw.decode("ascii"))
            except fits.VerifyError as error:
                raise ValueError(f"Invalid primary FITS cards for {key}") from error
            if (
                primary.get("SIMPLE") is not True
                or not int_card(primary.get("NAXIS"), 0)
                or not int_card(primary.get("PCOUNT", 0), 0)
                or not int_card(primary.get("GCOUNT", 1), 1)
                or not optional_sector(primary, sector)
            ):
                raise ValueError(f"Unexpected primary FITS header for {key}")
            primary_checked = True
            continue
        try:
            parsed = acquire.parse_headers(raw)
        except fits.VerifyError as error:
            raise ValueError(f"Invalid FITS cards for {key}") from error
        if parsed is not None:
            header, offset = parsed
            if (
                offset != len(raw)
                or not optional_sector(header, sector)
                or header.get("XTENSION") != "IMAGE"
                or not structural_cards(
                    header,
                    {
                        "CAMERA": 1,
                        "CCD": 4,
                        "BITPIX": -32,
                        "NAXIS": 2,
                        "PCOUNT": 0,
                        "GCOUNT": 1,
                    },
                )
                or type(header.get("DQUALITY")) is not int
                or header["DQUALITY"] < 0
            ):
                raise ValueError(f"Unexpected FITS image extension for {key}")
            return Frame(key, header["DQUALITY"], header, offset)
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
        start, stop, exposure = (header.get(name) for name in ("TSTART", "TSTOP", "EXPOSURE"))
        if (
            not all(real_value(number) for number in (start, stop, exposure))
            or not 199 <= (stop - start) * SECONDS_PER_DAY <= 201
            or exposure <= 0
        ):
            raise Rejected(f"Invalid cadence or timing for {frame.key}")
        scale, zero = header.get("BSCALE", 1), header.get("BZERO", 0)
        if not real_value(scale) or not real_value(zero) or (scale, zero) != (1, 0):
            raise Rejected(f"Unsupported FITS image scaling for {frame.key}")
        unit = header.get("BUNIT")
        if not isinstance(unit, str) or unit.strip().lower() not in {"electrons/s", "electron/s", "e-/s"}:
            raise Rejected(f"Unexpected detector units for {frame.key}")
        if (
            not structural_cards(header, dict(zip(("NAXIS1", "NAXIS2"), RAW_SHAPE, strict=True)))
            or RAW_SHAPE[0] < max(acquire.COLUMNS) + acquire.SIZE - 1
            or RAW_SHAPE[1] < acquire.ROW + acquire.SIZE - 1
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
        names = source.namelist()
        if any(Path(name).stem in sys.modules for name in names) or "parallel" in sys.modules:
            raise ValueError("Frozen replay module is already loaded")
        for name in names:
            with (experiment / name).open("xb") as stream:
                stream.write(source.read(name))
    shared_modules = root / "gororoba_quantum"
    frozen_parallel = verified["read"]("calibration200.json.gz")["sources"]["parallel.py"]
    if verified["digest"]((shared_modules / "parallel.py").read_bytes()) != frozen_parallel:
        raise ValueError("Pinned shared parallel module differs")
    sys.path[:0] = [str(experiment), str(shared_modules)]
    return experiment


@contextmanager
def replay_tree(verified: dict[str, Any]) -> Iterator[Path]:
    original_path = sys.path.copy()
    with TemporaryDirectory(prefix="tess-full-arc-") as temporary:
        root = Path(temporary)
        try:
            yield unpack(root, verified)
        finally:
            sys.path[:] = original_path
            for name, module in list(sys.modules.items()):
                filename = getattr(module, "__file__", None)
                if isinstance(filename, str) and Path(filename).is_relative_to(root):
                    sys.modules.pop(name, None)


def frozen_cutoffs(verified: dict[str, Any]) -> dict[str, float]:
    calibration = verified["read"]("calibration200.json.gz")
    opened = verified["read"]("test200.json.gz")["records"]
    if calibration["donor_sector"] != FROZEN_DONOR:
        raise ValueError("Frozen donor identity differs")
    strict = max(verified["max_score"](row, "finite-covariance") for row in opened)
    return {**calibration["cutoffs"], STRICT_LANE: strict}


def frozen_scores(verified: dict[str, Any], directory: Path, sector: int, donor: Path) -> dict[str, Any]:
    experiment = importlib.import_module("median_experiment")
    prospective = importlib.import_module("prospective")
    calibration = verified["read"]("calibration200.json.gz")
    cuts = frozen_cutoffs(verified)
    if cuts != {**prospective.CUTS, STRICT_LANE: prospective.STRICT}:
        raise ValueError("Frozen scorer cutoffs differ")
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
    result["source_identity"] = receipt["source_identity"]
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
    cuts = frozen_cutoffs(verified)
    receipt: dict[str, Any] = {
        "started_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "mode": "expanded-arc-diagnostic" if expanded else "fresh-transfer",
        "sector": sector,
        "camera": 1,
        "ccd": 4,
        "minimum_midpoint_span_days": MIN_DAYS,
        "cutoffs": cuts,
        "donor_sector": FROZEN_DONOR,
        "source_identity": {
            "driver_sha256": verified["digest"](Path(__file__).read_bytes()),
            "replay_sources_sha256": verified["digest"](verified["read_bytes"]("replay-sources.zip")),
            "shared_commit": SHARED_COMMIT,
            "parallel_sha256": verified["read"]("calibration200.json.gz")["sources"]["parallel.py"],
        },
        "mast_endpoint": MAST,
    }
    try:
        coverage = observation(sector)
        receipt["mast_observation"] = coverage
        if coverage is None:
            raise Rejected("MAST has no released Camera 1 CCD 4 observation for this sector")
        if coverage["span_days"] < MIN_DAYS:
            raise Rejected(f"MAST coverage {coverage['span_days']:.6f} days is below {MIN_DAYS} days")

        calibration = verified["read"]("calibration200.json.gz")
        if score:
            verified["check_pixels"](FROZEN_DONOR, calibration["records"][0]["donor_manifest_sha256"])
        original_manifest = None
        reference = None
        if expanded:
            reference = verified["read"]("sector111.json")
            original_manifest = verified["read"]("s111.json")
            if verified["digest"](verified["read_bytes"]("s111.json")) != reference["record"]["manifest_sha256"]:
                raise ValueError("Original short-arc manifest differs")
        with replay_tree(verified) as experiment_dir:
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
                    if original_manifest is not None and reference is not None:
                        receipt["short_arc_overlap"] = diagnostic_overlap(selected, original_manifest)
                        receipt["short_arc_midpoint_span_days"] = reference["record"]["span_days"]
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
    except (ValueError, OSError, KeyError, subprocess.CalledProcessError, HTTPException) as error:
        cli.exit(1, f"Full-arc run failed: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
