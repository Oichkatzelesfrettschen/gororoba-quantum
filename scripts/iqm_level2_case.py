"""Case that reads whether QB8 of the first Garnet star leaves its two qubit levels, and after which operation.

The reanalysis of the coupler check (docs/evidence/iqm-garnet-center-dropout) needs a share of 0.11 of the shots in
which QB8 does not act as a qubit. The readout gives one bit, and level 2 can read as either value. Each preparation
returns QB8 to level 0 on a chip without errors and is therefore read four times: as it is, after a swap of levels 0 and
1, after a swap of levels 1 and 2 (prx_12), and after both. With p the shares of the levels, u a share that no swap
moves, r the shares of ones that the levels read and y the four shares of ones:

  y(swap12) + y(swap01) - y(as-is) - y(both) = (p2 - p1) (r1 - r0)
  y(swap01) - y(as-is)                       = (p0 - p1) (r1 - r0)

Neither holds the reading of level 2 or of the unmoved share. Since p0 + p1 + p2 + u = 1, they give d = p2 - p1 and
w = 1 - (p0 - p1) + 2 d = 3 p2 + u, and so d <= p2 <= w / 3. A share u alone cannot raise d.

Usage: "$PYTHON" scripts/iqm_level2_case.py build DIR (--calibration SRC | --live)
       "$PYTHON" scripts/iqm_level2_case.py check DIR
       "$PYTHON" scripts/iqm_level2_case.py plan [--out FILE]
       "$PYTHON" scripts/iqm_level2_case.py analyze RUN_DIR [--out FILE [--replay]]
"""

from __future__ import annotations

import argparse
import collections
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
import iqm_link_check as link_check  # noqa: E402
import iqm_sim  # noqa: E402
from iqm_jobs import CASE_SCHEMA, ceiling_credits, ceiling_seconds, dump  # noqa: E402
from iqm_platform import sha256  # noqa: E402

import iqm_records  # noqa: E402
import qrng_seeds  # noqa: E402

Array = np.ndarray[Any, np.dtype[Any]]
Step = dict[str, Any]
CASE = "qb8-level-check-garnet"
CASE_DIR = ROOT / "results/iqm/cases" / CASE
JOB = "levels"
CENTER = 2  # QB8 in the patch QB13, QB3, QB8, QB9
SHOTS = 4000
KEPT = 0.73  # lower share that the zeros herald kept in the coupler check
MAX_CREDITS = 6.0
OVERRUN = 1.5
COPIES = 4  # each in its own quarter of the job; the phase of prx_12 turns by a quarter between them
READINGS = ("as-is", "swap01", "swap12", "both")  # both: levels 1 and 2 first, then 0 and 1
READ_AS = {"as-is": (0, 1, 2), "swap01": (1, 0, 2), "swap12": (0, 2, 1), "both": (1, 2, 0)}
PHI = 1.54  # scatter of repeated circuits over shot noise on this chip, as in the coupler check
SCATTER = 0.03  # scatter of the wrong readings of QB8 between the circuits of the coupler check
LEVEL_2 = 0.05  # share of level 2 that the verdicts speak of
OUTSIDE = 0.1  # bound on 3 p2 + u below which nothing of the size that the reanalysis needs is outside
SIGMAS = 3.0
SEPARATION = 0.6  # least difference between the shares of ones read from levels 0 and 1
SWAPPED = 0.7  # least share that prx_12 moves
STAR = "star-framed"
PLAN_SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-23T170048Z.json#63"  # simulated rates of the plan
SOURCE = ROOT / "results/iqm/cases/a5-kernel-link-check-garnet"
STARS = ("check-a/star-eq-6-0", "check-a/star-eq-6-1", "check-b/star-eq-6-0", "check-b/star-eq-6-1")
QUESTION = (
    "After which operation, if any, does QB8 of the first Garnet star hold population outside its two qubit levels, "
    "and does that share reach the 0.1 that the reanalysis of the coupler check needs?"
)


def swap12(qubit: str, phase: float) -> Step:
    return {**star.prx(qubit, 1.0, phase), "name": "prx_12"}


def framed_star(copy: int, patch: tuple[str, ...]) -> list[Step]:
    """A framed star circuit of the coupler check with 18 CZ gates, without its measurement. One pulse more on QB8 when
    its outcome for QB8 is 1."""
    file = f"circuits/{STARS[copy]}.json"
    listed = json.loads((SOURCE / "cases.json").read_text(encoding="utf-8"))["jobs"]
    digest = {row["file"]: row["sha256"] for job in listed for row in job["circuits"]}[file]
    data = (SOURCE / file).read_bytes()
    if sha256(data) != digest:
        raise ValueError(f"{file} differs from the digest of its case")
    circuit = json.loads(data)
    steps = [s for s in circuit["instructions"] if s["name"] != "measure"]
    return [*steps, *[star.prx(patch[CENTER], 1.0, 0.0)] * link_check.ideal_bits(circuit, patch)[CENTER]]


def preparations(patch: tuple[str, ...], copy: int) -> dict[str, list[Step]]:
    """Steps after which QB8 is in 0 on a chip without errors (in 2 for level-2)."""
    center, leaf = patch[CENTER], patch[0]
    cz = [{"name": "cz", "locus": [center, leaf], "args": {}}] * 16

    def excited(*qubits: str) -> list[Step]:
        ends = [star.prx(q, 1.0, 0.0) for q in qubits]
        return [*ends, *cz, *ends]

    return {
        "none": [],
        "pulses-2": [star.prx(center, 0.5, 0.0), star.prx(center, 0.5, math.pi)],
        "cz-16-zeros": cz,
        "cz-16-ones": excited(center, leaf),
        STAR: framed_star(copy, patch),
        "level-2": [star.prx(center, 1.0, 0.0), swap12(center, 0.0)],
    }


def reading(kind: str, qubit: str, phase: float) -> list[Step]:
    first = [swap12(qubit, phase)] if kind in ("swap12", "both") else []
    return first + ([star.prx(qubit, 1.0, 0.0)] if kind in ("swap01", "both") else [])


def circuits(patch: tuple[str, ...]) -> list[dict[str, Any]]:
    """One quarter of the job per copy, the second and fourth in the reverse order of the one before, so that every
    circuit has the same mean position and a steady drift cancels."""
    quarters = []
    for copy in range(COPIES):
        rows = [
            {
                "name": f"{name}-{kind}-c{copy}",
                "instructions": [*steps, *reading(kind, patch[CENTER], copy * math.pi / 2), star.measure(patch)],
            }
            for name, steps in preparations(patch, copy).items()
            for kind in READINGS
        ]
        stride = (11, 7)[copy // 2]
        if math.gcd(stride, len(rows)) != 1:
            raise ValueError(f"the stride {stride} does not order {len(rows)} circuits")
        ordered = [rows[n * stride % len(rows)] for n in range(len(rows))]
        quarters += ordered[::-1] if copy % 2 else ordered
    if len(quarters) > base.MAX_CIRCUITS:
        raise ValueError(f"{len(quarters)} circuits, more than {base.MAX_CIRCUITS}")
    return quarters


def as_priced(circuit: dict[str, Any]) -> dict[str, Any]:
    """The circuit with prx_12 priced as three prx: 40 ns against 16 ns in the calibration set."""
    steps: list[Step] = []
    for step in circuit["instructions"]:
        steps += [{**step, "name": "prx"}] * 3 if step["name"] == "prx_12" else [step]
    return {**circuit, "instructions": steps}


def bounds(ones: Array, reference: Array) -> Array:
    """(d, w) = (p2 - p1, 3 p2 + u) of one preparation from its four shares of ones, in the order of READINGS, and the
    eight of the preparations none and level-2."""
    none, second = reference[:4], reference[4:]
    contrast = none[1] - none[0]
    swapped = max(1 - (second[0] - second[1]) / contrast, 0.01)  # below SWAPPED the verdict is unread
    d = (ones[2] + ones[1] - ones[0] - ones[3]) / contrast / swapped
    return np.array([d, 1 - (ones[1] - ones[0]) / contrast + 2 * d])


def with_errors(ones: Array, reference: Array, error: float) -> tuple[Array, Array]:
    """bounds() and its standard errors, every share of ones with the given error, by finite differences."""
    point, step = np.concatenate([ones, reference]), 1e-6
    middle = bounds(ones, reference)
    slopes = [(bounds(p[:4], p[4:]) - middle) / step for p in point + step * np.eye(12)]
    return middle, error * np.sqrt((np.array(slopes) ** 2).sum(axis=0))


def state_of(value: Array, error: Array) -> str:
    (d, w), (d_error, w_error) = value, SIGMAS * error
    if w - w_error < -OUTSIDE / 2 and w + w_error < 0:
        return "no fit"
    if d - d_error > 0:
        return "level 2"
    if w + w_error < OUTSIDE:
        return "none"
    if w - w_error > 0:
        return "outside, not level 2" if (w + w_error) / 3 < LEVEL_2 else "outside, level open"
    return "undecided"


def assess(shares: dict[tuple[str, str], list[float]], shot: float) -> dict[str, Any]:
    """The states from the share of ones of every copy, by preparation and reading. The error of a mean is the scatter
    of the copies pooled over all cells, and at least the counting error given."""
    cells = np.array(list(shares.values()))
    scatter = float(np.sqrt(cells.var(axis=1, ddof=1).mean()))
    error = max(scatter, shot) / math.sqrt(cells.shape[1])

    def row(prep: str) -> Array:
        return np.array([np.mean(shares[prep, k]) for k in READINGS])

    reference = np.concatenate([row("none"), row("level-2")])
    contrast = float(reference[1] - reference[0])
    swapped = 1 - float(reference[4] - reference[5]) / contrast
    # Level 2 before any pulse would show as a difference that prx_12 makes to the empty preparation.
    start = float(reference[2] - reference[0])
    readable = contrast >= SEPARATION and SWAPPED <= swapped <= 2 - SWAPPED and abs(start) < SIGMAS * 1.5 * error + 0.02
    rows: dict[str, Any] = {}
    states: dict[str, str] = {}
    for prep in sorted({p for p, _ in shares} - {"none", "level-2"}):
        value, sigma = with_errors(row(prep), reference, error)
        states[prep] = state_of(value, sigma)
        rows[prep] = {
            "level_2_minus_level_1": [round(float(value[0]), 4), round(float(sigma[0]), 4)],
            "three_level_2_plus_unmoved": [round(float(value[1]), 4), round(float(sigma[1]), 4)],
        }
    # Level 2 anywhere is level 2. That little is outside is read from the star circuits, which lost contrast before.
    outcome = "level 2" if "level 2" in states.values() else states[STAR]
    return {
        "outcome": outcome if readable else "unread",
        "contrast_of_the_readout": round(contrast, 4),
        "share_that_prx_12_moves": round(swapped, 3),
        "prx_12_on_the_empty_preparation": round(start, 4),
        "scatter_of_the_copies": round(scatter, 4),
        "states": states,
        "rows": rows,
    }


# By preparation: whether QB8 is pulsed, the CZ gates on it, and the share of time it spends in 1 during them.
COUNTS = {
    "none": (False, 0, 0.0),
    "pulses-2": (True, 0, 0.0),
    "cz-16-zeros": (False, 16, 0.0),
    "cz-16-ones": (True, 16, 1.0),
    STAR: (True, 18, 0.5),
}
LEAVES, RETURNS = 0.0241, 0.1716  # per CZ, the best fit with leakage in docs/evidence/iqm-garnet-center-dropout


def leaking(gates: int, excited: float) -> float:
    away = 0.0
    for _ in range(gates):
        away += LEAVES * excited * (1 - away) - RETURNS * away
    return away


# Share outside that each cause leaves, and where it is: in level 2, or unmoved with the given share of ones.
SIZES = {
    "none": lambda pulsed, gates, excited: 0.0,
    "first pulse": lambda pulsed, gates, excited: 0.11 * pulsed,
    "first CZ": lambda pulsed, gates, excited: 0.11 * (gates > 0),
    "leaking model": lambda pulsed, gates, excited: leaking(gates, excited),
}
PLACES = {"level 2": None, "unmoved, reads 0": 0.0, "unmoved, reads 1": 1.0}
SECOND_READS = (0.05, 0.75)  # share of ones that level 2 reads
TRIALS = 200


def planned(size: str, place: str, second: float, scatter: float, draws: np.random.Generator) -> dict[str, Any]:
    """The verdict of one simulated job, with the loss that the circuits had on 2026-12-25."""
    levels, moved, shares = np.array([0.02, 0.97, second]), 0.95, {}
    for prep in (*COUNTS, "level-2"):
        if prep == "level-2":
            p, outside, reads = np.array([0.02, 0.98 * (1 - moved), 0.98 * moved]), 0.0, 0.0
        else:
            share = SIZES[size](*COUNTS[prep])
            fixed = PLACES[place]
            outside, reads = (0.0, 0.0) if fixed is None else (share, fixed)
            loss = 0.004 * COUNTS[prep][1]
            p = (1 - share) * np.array([1 - loss, loss, 0.0]) + np.array([0.0, 0.0, share - outside])
        for kind in READINGS:
            q = p.copy()
            if kind in ("swap12", "both"):
                q[1], q[2] = (1 - moved) * p[1] + moved * p[2], (1 - moved) * p[2] + moved * p[1]
            if kind in ("swap01", "both"):
                q[0], q[1] = q[1], q[0]
            mean = np.clip(q @ levels + outside * reads + scatter * draws.normal(size=COPIES), 0, 1)
            kept = round(KEPT * SHOTS)
            shares[prep, kind] = list(draws.binomial(kept, mean) / kept)
    return assess(shares, PHI * 0.5 / math.sqrt(KEPT * SHOTS) / 2)


def plan() -> dict[str, Any]:
    """How often each verdict falls, over simulated jobs."""
    seed = qrng_seeds.resolve(PLAN_SEED)[0]
    rows: dict[str, dict[str, float]] = {}
    worst = 0.0
    for scatter in (0.0, SCATTER):
        for size in SIZES:
            for place in PLACES if size != "none" else ("level 2",):
                for second in SECOND_READS:
                    draws = np.random.default_rng([seed, len(rows)])
                    found = [planned(size, place, second, scatter, draws) for _ in range(TRIALS)]
                    tally = collections.Counter(row["outcome"] for row in found)
                    where = "" if size == "none" else f", {place}"
                    rows[f"scatter {scatter}: {size}{where}; level 2 reads 1 in {second}"] = {
                        k: round(v / TRIALS, 4) for k, v in sorted(tally.items())
                    }
                    if size == "none" or place != "level 2":
                        worst = max(worst, tally["level 2"] / TRIALS)
    return {
        "schema": "iqm-level2-plan-v2",
        "seed": PLAN_SEED,
        "trials": TRIALS,
        "shots": SHOTS,
        "kept": KEPT,
        "largest_rate_of_a_false_level_2": worst,
        "rates": rows,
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
        "decision": {
            "level_2": LEVEL_2,
            "outside": OUTSIDE,
            "sigmas": SIGMAS,
            "phi": PHI,
            "separation": SEPARATION,
            "swapped": SWAPPED,
        },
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
    if run.job["compilation"]["calibration_set_id"] != run.row["options"]["calibration_set_id"]["garnet"]:
        raise iqm_records.RecordError(f"{directory.name}: the job ran on another calibration set")
    shares: dict[tuple[str, str], list[float]] = {}
    kept = []
    for row, measured in sorted(
        zip(run.row["circuits"], run.completed_measurements(), strict=True), key=lambda pair: str(pair[0]["file"])
    ):
        name = Path(row["file"]).stem[: -len("-c0")]
        kind = next(k for k in READINGS if name.endswith(f"-{k}"))
        read = np.asarray(measured["m"])
        if read.ndim != 2 or read.shape[1] != 4 or not np.isin(read, (0, 1)).all():
            raise iqm_records.RecordError(f"{row['file']}: not four bits per shot")
        shares.setdefault((name[: -len(kind) - 1], kind), []).append(float(read[:, CENTER].mean()))
        kept.append(len(read))
    if {len(v) for v in shares.values()} != {COPIES}:
        raise iqm_records.RecordError(f"{directory.name}: a cell lacks a copy")
    found = [v for row in shares.values() for v in row]
    shot = PHI * math.sqrt(sum(v * (1 - v) for v in found) / len(found) / min(kept))
    return {
        "schema": "iqm-level2-analysis-v2",
        "run": directory.name,
        "billed_seconds": run.billed_seconds,
        "least_shots_kept": min(kept),
        **assess(shares, shot),
        "ones": {f"{p} {k}": [round(v, 4) for v in row] for (p, k), row in sorted(shares.items())},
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
