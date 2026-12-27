"""IQM Garnet case: does QB8, the center of the first star, leave its two qubit levels early in a circuit?

A reanalysis of the coupler check of 2026-12-25 (scripts/iqm_center_dropout.py) needs a share near 0.1 of the shots in
which QB8 ignores its pulses. The jobs return 0 or 1 alone, so a third level was never seen. This case reads it: after
each preparation QB8 is read as it stands, after a swap of levels 0 and 1 (prx), after a swap of levels 1 and 2
(prx_12), and after both. The four shares of ones give the populations of the three levels and a share that no swap
moves. Preparations: none, quarter turns that cancel, CZ gates on qubits in 0 and in 1, and the star circuits in which
the reanalysis found the share.

Usage: "$PYTHON" scripts/iqm_level2_case.py build DIR (--calibration SRC | --live)
       "$PYTHON" scripts/iqm_level2_case.py check DIR
       "$PYTHON" scripts/iqm_level2_case.py plan [--out FILE]
       "$PYTHON" scripts/iqm_level2_case.py analyze RUN_DIR [--out FILE [--replay]]
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_complex_kernel_case as base  # noqa: E402
import iqm_complex_kernel_star as star  # noqa: E402
import iqm_sim  # noqa: E402
from iqm_jobs import CASE_SCHEMA, ceiling_credits, ceiling_seconds, dump  # noqa: E402
from iqm_platform import sha256  # noqa: E402

import iqm_records  # noqa: E402

Array = np.ndarray[Any, np.dtype[Any]]
Step = dict[str, Any]
CASE = "qb8-level-check-garnet"
CASE_DIR = ROOT / "results/iqm/cases" / CASE
JOB = "levels"
CENTER = 2  # QB8 in the patch QB13, QB3, QB8, QB9
SHOTS = 4000
KEPT = 0.78  # share that the zeros herald kept on 2026-12-25
MAX_CREDITS = 6.0
OVERRUN = 1.5
COPIES = 2  # the copies differ by a quarter turn in the phase of every pulse
READINGS = ("as-is", "swap01", "swap12", "both")  # both: levels 1 and 2 first, then 0 and 1
# Level that each level is in when it is read, per reading.
READ_AS = {"as-is": (0, 1, 2), "swap01": (1, 0, 2), "swap12": (0, 2, 1), "both": (1, 2, 0)}
PHI = 1.54  # scatter of repeated circuits over shot noise on this chip, as in the coupler check
PRESENT, ABSENT = 0.05, 0.03
SIGMAS = 3.0
SEPARATION = 0.6  # least difference between the shares of ones read from levels 0 and 1
STAR = "star-18cz"
QUESTION = (
    "After which operation, if any, does QB8 of the first Garnet star hold population outside its two qubit levels, "
    "and does that share reach the 0.1 that the reanalysis of the coupler check needs?"
)


def swap12(qubit: str, phase: float) -> Step:
    return {**star.prx(qubit, 1.0, phase), "name": "prx_12"}


def preparations(patch: tuple[str, ...], phase: float) -> dict[str, list[Step]]:
    """Steps after which QB8 is in 0 on a chip without errors (in 2 for level-2). The pulses of QB8 and of the leaves
    share the phase of the copy."""
    center, leaf = patch[CENTER], patch[0]
    half = math.pi

    def cz(*leaves: int) -> list[Step]:
        return [{"name": "cz", "locus": [center, patch[n]], "args": {}} for n in leaves]

    def pairs(count: int) -> list[Step]:
        return [star.prx(center, 0.5, phase), star.prx(center, 0.5, phase + half)] * count

    def excited(count: int) -> list[Step]:
        ends = [star.prx(q, 1.0, phase) for q in (center, leaf)]
        return [*ends, *cz(*[0] * count), *ends]

    def round_star(rounds: int) -> list[Step]:
        first = [star.prx(q, 0.5, phase) for q in patch]
        last = [star.prx(q, 0.5, phase + half) for q in patch]
        return [*first, *cz(*(0, 1, 3) * rounds), *last]

    return {
        "none": [],
        "pulses-2": pairs(1),
        "pulses-16": pairs(8),
        "cz-1-zeros": cz(0),
        "cz-4-zeros": cz(*[0] * 4),
        "cz-16-zeros": cz(*[0] * 16),
        "ones": excited(0),
        "cz-2-ones": excited(2),
        "cz-16-ones": excited(16),
        "star-6cz": round_star(2),
        STAR: round_star(6),
        "level-2": [star.prx(center, 1.0, phase), swap12(center, phase)],
    }


def reading(kind: str, qubit: str, phase: float) -> list[Step]:
    first = [swap12(qubit, phase)] if kind in ("swap12", "both") else []
    return first + ([star.prx(qubit, 1.0, phase)] if kind in ("swap01", "both") else [])


def circuits(patch: tuple[str, ...]) -> list[dict[str, Any]]:
    """Every preparation with every reading in two copies, in an order that puts neighbors of the table far apart."""
    rows = []
    for copy in range(COPIES):
        phase = copy * math.pi / 2
        for name, steps in preparations(patch, phase).items():
            for kind in READINGS:
                rows.append(
                    {
                        "name": f"{name}-{kind}-c{copy}",
                        "instructions": [*steps, *reading(kind, patch[CENTER], phase), star.measure(patch)],
                    }
                )
    stride = 37
    if math.gcd(stride, len(rows)) != 1 or len(rows) > base.MAX_CIRCUITS:
        raise ValueError(f"{len(rows)} circuits do not fit the order or the limit")
    return [rows[n * stride % len(rows)] for n in range(len(rows))]


def as_priced(circuit: dict[str, Any]) -> dict[str, Any]:
    """The circuit with prx_12 priced as two prx: its pulse length is not published with the calibration set."""
    steps: list[Step] = []
    for step in circuit["instructions"]:
        steps += [{**step, "name": "prx"}] * 2 if step["name"] == "prx_12" else [step]
    return {**circuit, "instructions": steps}


def solve(ones: Array, errors: Array, levels: Array) -> dict[str, Any]:
    """Populations of level 1, level 2 and of a share that reads 1 after every swap, from the four shares of ones.

    levels holds the share of ones read from each level. The rest of the shots are in level 0."""
    table = np.array([[levels[READ_AS[k][n]] for n in range(3)] for k in READINGS])
    design = np.column_stack([table[:, 1] - table[:, 0], table[:, 2] - table[:, 0], 1 - table[:, 0]])
    weighted = design / errors[:, None]
    inverse = np.linalg.inv(weighted.T @ weighted)
    found = inverse @ weighted.T @ ((ones - table[:, 0]) / errors)
    rest = (ones - table[:, 0] - design @ found) / errors
    return {"value": found, "error": np.sqrt(np.diag(inverse)), "chi_square": float(rest @ rest)}


def assess(shares: dict[tuple[str, str], tuple[float, float]]) -> dict[str, Any]:
    """The verdict from the share of ones and its error, by preparation and reading.

    Level 0 and level 1 are read from the empty preparation, level 2 from its own preparation, the mean over the two
    readings that leave it in 2."""

    def one(prep: str, kind: str) -> tuple[float, float]:
        return shares[prep, kind]

    levels = np.array(
        [
            (one("none", "as-is")[0] + one("none", "swap12")[0]) / 2,
            one("none", "swap01")[0],
            (one("level-2", "as-is")[0] + one("level-2", "swap01")[0]) / 2,
        ]
    )
    swap = (
        (one("level-2", "both")[0] - levels[2]) / (levels[0] - levels[2]) if abs(levels[0] - levels[2]) > 0.1 else 0.0
    )
    if swap == 0.0:  # level 2 reads like level 0, so the swap shows on the other reading
        swap = (one("level-2", "swap12")[0] - levels[2]) / (levels[1] - levels[2])
    rows = {}
    for prep in sorted({p for p, _ in shares} - {"none", "level-2"}):
        ones, errors = np.array([one(prep, k) for k in READINGS]).T
        rows[prep] = solve(ones, np.asarray(errors), levels)
    main = rows[STAR]
    second, stuck = main["value"][1:]
    spread = main["error"][1:]
    if levels[1] - levels[0] < SEPARATION or not 0.7 <= swap <= 1.3:
        outcome = "unread"
    elif second >= PRESENT and second - SIGMAS * spread[0] > ABSENT:
        outcome = "level 2"
    elif stuck >= PRESENT and stuck - SIGMAS * spread[1] > ABSENT:
        outcome = "outside, not level 2"
    elif max(second + SIGMAS * spread[0], stuck + SIGMAS * spread[1]) < PRESENT:
        outcome = "absent"
    else:
        outcome = "undecided"
    present = [p for p, r in rows.items() if r["value"][1] - SIGMAS * r["error"][1] > ABSENT]
    return {
        "outcome": outcome,
        "ones_read_from_level": [round(float(v), 4) for v in levels],
        "swap_of_1_and_2": round(float(swap), 3),
        "preparations_with_level_2": present,
        "rows": {
            p: {
                "level_1": round(float(r["value"][0]), 4),
                "level_2": round(float(r["value"][1]), 4),
                "unmoved": round(float(r["value"][2]), 4),
                "error": [round(float(v), 4) for v in r["error"]],
                "chi_square_1_degree": round(r["chi_square"], 2),
            }
            for p, r in rows.items()
        },
    }


# Shares (level 1, level 2, unmoved and read as 1) that each cause leaves on QB8 after a preparation, from the counts of
# its pulses and CZ gates. The sizes are those of the reanalysis; loss is the common decay toward an even mixture.
COUNTS = {
    "none": (0, 0, 0),
    "pulses-2": (2, 0, 0),
    "pulses-16": (16, 0, 0),
    "cz-1-zeros": (0, 1, 0),
    "cz-4-zeros": (0, 4, 0),
    "cz-16-zeros": (0, 16, 0),
    "ones": (4, 0, 0),
    "cz-2-ones": (4, 2, 2),
    "cz-16-ones": (4, 16, 16),
    "star-6cz": (2, 6, 1.5),
    STAR: (2, 18, 4.5),
}  # pulses on QB8, CZ gates, mean count of CZ gates that act on two qubits in 1
CAUSES: dict[str, Any] = {
    "no share outside": lambda pulses, cz, ones: (0.0, 0.0),
    "first pulse, level 2": lambda pulses, cz, ones: (0.110 * (pulses > 0), 0.0),
    "first pulse, level 2, half the size": lambda pulses, cz, ones: (0.055 * (pulses > 0), 0.0),
    "first CZ, level 2": lambda pulses, cz, ones: (0.110 * (cz > 0), 0.0),
    "CZ on two ones, level 2": lambda pulses, cz, ones: (0.17 * (1 - (1 - 0.024) ** (2 * ones)), 0.0),
    "first pulse, a state no swap moves": lambda pulses, cz, ones: (0.0, 0.110 * (pulses > 0)),
}
DEVICES: dict[str, tuple[tuple[float, float, float], float]] = {
    "level 2 reads 1 in 0.75": ((0.01, 0.95, 0.75), 1.0),
    "level 2 reads 1 in 0.5": ((0.01, 0.95, 0.5), 1.0),
    "level 2 reads 0": ((0.01, 0.95, 0.05), 1.0),
    "swap of 1 and 2 moves 0.9": ((0.01, 0.95, 0.75), 0.9),
}


def planned(cause: str, device: str) -> dict[tuple[str, str], tuple[float, float]]:
    """Expected shares of ones and their errors at the planned shots."""
    levels, moved = DEVICES[device]
    out = {}
    for prep in [*COUNTS, "level-2"]:
        if prep == "level-2":
            start, unmoved = np.array([0.02, 0.98 * (1 - moved), 0.98 * moved]), 0.0
        else:
            pulses, cz, ones = COUNTS[prep]
            second, unmoved = CAUSES[cause](pulses, cz, ones)
            lost = (1 - 0.98**cz * 0.999**pulses) / 2
            start = (1 - second - unmoved) * np.array([1 - lost, lost, 0.0]) + np.array([0, 0, second])
        for kind in READINGS:
            level = start.copy()
            if kind in ("swap12", "both"):
                level[1:] = moved * level[[2, 1]] + (1 - moved) * level[1:]
            if kind in ("swap01", "both"):
                level[:2] = level[[1, 0]]
            share = float(level @ np.array(levels)) + unmoved
            out[prep, kind] = share, PHI * math.sqrt(max(share * (1 - share), 1e-4) / (KEPT * SHOTS * COPIES))
    return out


def plan() -> dict[str, Any]:
    return {
        "schema": "iqm-level2-plan-v1",
        "shots": SHOTS,
        "kept": KEPT,
        "expected": {
            f"{cause}; {device}": {
                "outcome": row["outcome"],
                "star": row["rows"][STAR],
                "preparations_with_level_2": row["preparations_with_level_2"],
            }
            for cause in CAUSES
            for device in DEVICES
            for row in [assess(planned(cause, device))]
        },
    }


def build_from(calibration_dir: Path) -> tuple[dict[str, str], dict[str, Any]]:
    calibration = iqm_sim.Calibration.from_directory(calibration_dir)
    patch = star.source_patch()
    architecture = json.loads((calibration_dir / "dynamic-quantum-architecture.json").read_text(encoding="utf-8"))
    loci = [q for i in architecture["gates"]["prx_12"]["implementations"].values() for q in i["loci"]]
    if [patch[CENTER]] not in loci:
        raise ValueError(f"{patch[CENTER]} has no prx_12 in this calibration set")
    price = float(base.sizing.load_inputs()["price_garnet"])
    rows = circuits(patch)
    sized = base.size_job([as_priced(c) for c in rows], SHOTS)["adopted"]
    runtime, expected = sized["expected_runtime_seconds"], round(sized["expected_execution_seconds"], 3)
    if ceiling_credits(expected, price) > MAX_CREDITS:
        raise ValueError(f"the expected runtime prices above {MAX_CREDITS} credits")
    if OVERRUN * runtime > ceiling_seconds(MAX_CREDITS, price) - base.CANCEL_MARGIN:
        raise ValueError(f"an overrun of {OVERRUN} times {runtime:.2f} s reaches the cancel threshold")
    files, listed = dict[str, str](), []
    for circuit in rows:
        file = f"circuits/{circuit['name']}.json"
        files[file] = dump(circuit)
        listed.append({"file": file, "sha256": sha256(files[file].encode())})
    prediction = {
        "calibration_set": calibration.set_id,
        "patch": list(patch),
        "expected_runtime": round(runtime, 3),
        "decision": {"present": PRESENT, "absent": ABSENT, "sigmas": SIGMAS, "phi": PHI, "separation": SEPARATION},
        "plan": plan(),
        "cost": {"adopted": {"max_credits": MAX_CREDITS}},
    }
    files["prediction.json"] = dump(prediction)
    files["cases.json"] = dump(
        {
            "schema": CASE_SCHEMA,
            "case": CASE,
            "prediction_sha256": sha256(files["prediction.json"].encode()),
            "question": QUESTION,
            "qcs": base.QCS,
            "jobs": [
                {
                    "job": JOB,
                    "circuits": listed,
                    "shots": SHOTS,
                    "options": {**base.OPTIONS, "calibration_set_id": {"garnet": calibration.set_id}},
                    "expected_seconds": expected,
                    "max_credits": {"garnet": MAX_CREDITS, "garnet:mock": 0.0},
                }
            ],
        }
    )
    return files, prediction


def analyze(directory: Path, case_dir: Path) -> dict[str, Any]:
    run = iqm_records.read_run(directory)
    if run.submission["qc"] != "garnet" or run.results["status"] != "completed":
        raise iqm_records.RecordError(f"{directory.name}: not a completed Garnet run")
    for file in ("cases.json", "prediction.json"):
        if (directory / file).read_bytes() != (case_dir / file).read_bytes():
            raise iqm_records.RecordError(f"{directory.name}/{file} differs from the case")
    counts: dict[tuple[str, str], list[int]] = {}
    for row, measured in zip(run.row["circuits"], run.completed_measurements(), strict=True):
        name = Path(row["file"]).stem[: -len("-c0")]
        kind = next(k for k in READINGS if name.endswith(f"-{k}"))
        read = np.asarray(measured["m"])[:, CENTER]
        total = counts.setdefault((name[: -len(kind) - 1], kind), [0, 0])
        total[0] += int(read.sum())
        total[1] += len(read)
    shares = {
        key: (n / total, PHI * math.sqrt(max(n / total * (1 - n / total), 1e-4) / total))
        for key, (n, total) in counts.items()
    }
    return {
        "schema": "iqm-level2-analysis-v1",
        "run": directory.name,
        "billed_seconds": run.billed_seconds,
        **assess(shares),
        "ones": {f"{p} {k}": round(v, 4) for (p, k), (v, _) in sorted(shares.items())},
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    build = sub.add_parser("build")
    build.add_argument("directory", type=Path)
    group = build.add_mutually_exclusive_group(required=True)
    group.add_argument("--calibration", type=Path)
    group.add_argument("--live", action="store_true")
    sub.add_parser("check").add_argument("directory", type=Path)
    sub.add_parser("plan").add_argument("--out", type=Path)
    reader = sub.add_parser("analyze")
    reader.add_argument("run_dir", type=Path)
    reader.add_argument("--case-dir", type=Path, default=CASE_DIR)
    reader.add_argument("--out", type=Path)
    reader.add_argument("--replay", action="store_true", help="compare with --out instead of writing it")
    args = parser.parse_args()
    if args.command == "build":
        base.write(args.directory, args.calibration, args.live, build_from)
        return 0
    if args.command == "check":
        base.check(args.directory, build_from)
        return 0
    text = json.dumps(plan() if args.command == "plan" else analyze(args.run_dir, args.case_dir), indent=1) + "\n"
    if getattr(args, "replay", False):
        if args.out is None or args.out.read_text(encoding="utf-8") != text:
            raise SystemExit("the analysis differs from the record named by --out")
    elif args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
