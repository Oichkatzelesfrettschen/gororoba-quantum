"""Case that reads whether QB8 of the first Garnet star leaves its two qubit levels, and after which operation.

The reanalysis of the coupler check (docs/evidence/iqm-garnet-center-dropout) needs a share of 0.11 of the shots in
which QB8 does not act as a qubit. The readout gives one bit, and level 2 can read as either value. Each preparation
returns QB8 to level 0 on a chip without errors and is therefore read four times: as it is, after a swap of levels 0 and
1, after a swap of levels 1 and 2 (prx_12), and after both. With p the shares of the levels, u a share that no swap
moves, r the shares of ones that the levels read and y the four shares of ones:

  y(swap12) + y(swap01) - y(as-is) - y(both) = (p2 - p1) (r1 - r0)
  y(swap01) - y(as-is)                       = (p0 - p1) (r1 - r0)

Neither holds the reading of level 2 or of the unmoved share. Since p0 + p1 + p2 + u = 1, they give d = p2 - p1 and
w = 1 - (p0 - p1) + 2 d = 3 p2 + u, and so d <= p2 <= w / 3. A share u alone cannot raise d. No set of swaps does
better: equal shares in all three levels read like an unmoved share. The d0 of the empty preparation is subtracted, so
the case reads d - d0, w - 2 d0 and w - 3 d + d0: what a preparation adds, if it leaves a leak of the herald in place.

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
import parallel  # noqa: E402
import qrng_seeds  # noqa: E402

Array = np.ndarray[Any, np.dtype[Any]]
Step = dict[str, Any]
CASE = "qb8-level-check-garnet"
CASE_DIR = ROOT / "results/iqm/cases" / CASE
JOB = "levels"
CENTER = 2  # QB8 in the patch QB13, QB3, QB8, QB9
SHOTS = 4000
TRAIN = 4  # CZ gates; more of them would hide level 2 behind the loss into level 1
KEPT = 0.6  # least share that the zeros herald kept in the coupler check; the median was 0.73
MAX_CREDITS = 6.0
OVERRUN = 1.5
COPIES = 4  # each in its own quarter of the job; the phases of the swaps turn between them
READINGS = ("as-is", "swap01", "swap12", "both")  # both: levels 1 and 2 first, then 0 and 1
READ_AS = {"as-is": (0, 1, 2), "swap01": (1, 0, 2), "swap12": (0, 2, 1), "both": (1, 2, 0)}
PHI = 1.54  # variance of repeated circuits over that of the shots on this chip, as in the coupler check
SCATTER = 0.03  # scatter of the wrong readings of QB8 between the circuits of the coupler check
# Standard deviation of the share of ones between copies of a circuit, and of an offset that a circuit keeps.
NOISES = {"none": (0.0, 0.0), "between copies": (SCATTER, 0.0), "fixed by the circuit": (0.0, SCATTER)}
LEVEL_2 = 0.05  # share of level 2 that the verdicts speak of
OUTSIDE = 0.1  # bound on 3 p2 + u below which nothing of the size that the reanalysis needs is outside
SIGMAS = 3.8  # standard errors; with the 12 degrees of freedom of a preparation, a chance of 0.0013 on one side
SEPARATION = 0.6  # least difference between the shares of ones read from levels 0 and 1
SWAPPED = 0.7  # least share that prx_12 moves
STAR = "star-framed"
PLAN_SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-23T170048Z.json#63"  # simulated rates of the plan
SOURCE = ROOT / "results/iqm/cases/a5-kernel-link-check-garnet"
STAR_FILE = "circuits/check-a/star-eq-6-0.json"
QUESTION = (
    "After which operation, if any, does QB8 of the first Garnet star hold population outside its two qubit levels, "
    "and does that share reach the 0.1 that the reanalysis of the coupler check needs?"
)


def swap12(qubit: str, phase: float) -> Step:
    return {**star.prx(qubit, 1.0, phase), "name": "prx_12"}


def framed_star(patch: tuple[str, ...]) -> list[Step]:
    """One star circuit of the coupler check with 18 CZ gates and Pauli frames, without its measurement."""
    listed = json.loads((SOURCE / "cases.json").read_text(encoding="utf-8"))["jobs"]
    digest = {row["file"]: row["sha256"] for job in listed for row in job["circuits"]}[STAR_FILE]
    data = (SOURCE / STAR_FILE).read_bytes()
    if sha256(data) != digest:
        raise ValueError(f"{STAR_FILE} differs from the digest of its case")
    circuit = json.loads(data)
    if link_check.ideal_bits(circuit, patch)[CENTER] != 0:
        raise ValueError(f"{STAR_FILE} does not return QB8 to 0")
    return [s for s in circuit["instructions"] if s["name"] != "measure"]


def preparations(patch: tuple[str, ...]) -> dict[str, list[Step]]:
    """Steps after which QB8 is in 0 on a chip without errors (in 2 for level-2)."""
    center, leaf = patch[CENTER], patch[0]
    cz = [{"name": "cz", "locus": [center, leaf], "args": {}}] * TRAIN
    half = star.prx(center, 1.0, 0.0)
    ends = [half, star.prx(leaf, 1.0, 0.0)]
    return {
        "none": [],
        "level-2": [half, swap12(center, 0.0)],
        "pulses": [half, half],
        "cz-zeros": cz,
        "cz-ones": [*ends, *cz, *ends],
        STAR: framed_star(patch),
    }


def readings_of(preparation: str) -> tuple[str, ...]:
    return READINGS[:2] if preparation == "level-2" else READINGS


def reading(kind: str, qubit: str, phase: float) -> list[Step]:
    """The phase of the second swap is twice that of the first, so no coherence between two levels survives the mean."""
    first = [swap12(qubit, phase)] if kind in ("swap12", "both") else []
    return first + ([star.prx(qubit, 1.0, 2 * phase)] if kind in ("swap01", "both") else [])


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
            for name, steps in preparations(patch).items()
            for kind in readings_of(name)
        ]
        stride = (5, 7)[copy // 2]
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


def bounds(ones: Array, none: Array, second: Array) -> Array:
    """d = p2 - p1, w = 3 p2 + u and w - 3 d = 3 p1 + u that a preparation adds to the empty one, from its four shares
    of ones in the order of READINGS, the four of the empty one, and the first two of level-2."""
    contrast = none[1] - none[0]
    swapped = max(1 - (second[0] - second[1]) / contrast, 0.01)  # below SWAPPED the verdict is unread
    mine, empty = ((y[2] + y[1] - y[0] - y[3]) / contrast / swapped for y in (ones, none))
    d = mine - empty
    w = 1 - (ones[1] - ones[0]) / contrast + 2 * d
    return np.array([d, w, w - 3 * d])


def with_errors(ones: Array, none: Array, second: Array, errors: Array) -> tuple[Array, Array]:
    """bounds() and its standard errors from those of the ten shares of ones, by finite differences."""
    point, step = np.concatenate([ones, none, second]), 1e-6
    middle = bounds(ones, none, second)
    slopes = [(bounds(p[:4], p[4:8], p[8:]) - middle) / step for p in point + step * np.eye(10)]
    return middle, np.sqrt((np.array(slopes) ** 2 * errors[:, None] ** 2).sum(axis=0))


def state_of(value: Array, error: Array) -> str:
    (d, w, rest), (d_error, w_error, rest_error) = value, SIGMAS * error
    if rest + rest_error < 0:  # 3 p1 + u
        return "no fit"
    if d - d_error > 0 and d >= LEVEL_2:
        return "level 2"
    if w + w_error < 0:
        return "no fit"
    if w - w_error > 0:
        return "outside, not level 2" if (w + w_error) / 3 < LEVEL_2 else "outside, level open"
    return "none" if w + w_error < OUTSIDE else "undecided"


def assess(shares: dict[tuple[str, str], list[float]], shot: dict[str, float]) -> dict[str, Any]:
    """The states from the share of ones of every copy, by preparation and reading. The error of a mean is the scatter
    of the copies pooled over the readings of its preparation, and at least the counting error given."""
    preps = sorted({p for p, _ in shares})
    cells = {p: np.array([shares[p, k] for k in readings_of(p)]) for p in preps}
    scatter = {p: float(np.sqrt(v.var(axis=1, ddof=1).mean())) for p, v in cells.items()}
    error = {p: max(s, shot[p]) / math.sqrt(COPIES) for p, s in scatter.items()}
    none, second = cells["none"].mean(axis=1), cells["level-2"].mean(axis=1)
    contrast = float(none[1] - none[0])
    if contrast < SEPARATION:
        return {"outcome": "unread", "contrast_of_the_readout": round(contrast, 4)}
    swapped = 1 - float(second[0] - second[1]) / contrast
    rows: dict[str, Any] = {}
    states: dict[str, str] = {}
    for prep in preps:
        if prep in ("none", "level-2"):
            continue
        errors = np.repeat([error[prep], error["none"], error["level-2"]], [4, 4, 2])
        value, sigma = with_errors(cells[prep].mean(axis=1), none, second, errors)
        states[prep] = state_of(value, sigma)
        rows[prep] = {
            "level_2_minus_level_1": [round(float(value[0]), 4), round(float(sigma[0]), 4)],
            "three_level_2_plus_unmoved": [round(float(value[1]), 4), round(float(sigma[1]), 4)],
        }
    readable = SWAPPED <= swapped <= 2 - SWAPPED
    outcome: Any = states if readable else "unread"
    if readable and "no fit" in states.values():
        outcome = "no fit"  # no reading counts beside one that no shares can give
    return {
        "outcome": outcome,
        "contrast_of_the_readout": round(contrast, 4),
        "share_that_prx_12_moves": round(swapped, 3),
        "level_2_minus_level_1_of_the_empty_preparation": round(
            float(none[2] + none[1] - none[0] - none[3]) / contrast / max(swapped, 0.01), 4
        ),
        "scatter_of_the_copies": {p: round(s, 4) for p, s in scatter.items()},
        "rows": rows,
    }


# By preparation: whether QB8 is pulsed, the CZ gates on it, and the share of time it spends in 1 during them.
COUNTS = {
    "none": (False, 0, 0.0),
    "pulses": (True, 0, 0.0),
    "cz-zeros": (False, TRAIN, 0.0),
    "cz-ones": (True, TRAIN, 1.0),
    STAR: (True, 18, 0.5),
}
LOSS = 0.022  # share that a CZ gate moves from level 0 to 1, half the depolarizing loss fitted to the coupler check
LEAVES, RETURNS = 0.0241, 0.1716  # per CZ, the best fit with leakage in docs/evidence/iqm-garnet-center-dropout
SHARE = 0.11  # share that the reanalysis of the coupler check needs outside
CAUSES = ("none", "first pulse", "first CZ", "leaking model")
PLACES = {"level 2": None, "unmoved, reads 0": 0.0, "unmoved, reads 1": 1.0}  # an unmoved share reads one value
SECOND_READS = (0.05, 0.75)  # share of ones that level 2 reads
MOVED = 0.95  # share that prx_12 moves
TRIALS = 400


def leaking(gates: int, excited: float) -> float:
    away = 0.0
    for _ in range(gates):
        away += LEAVES * excited * (1 - away) - RETURNS * away
    return away


def share_outside(cause: str, preparation: str) -> float:
    """What the operations of a preparation put outside levels 0 and 1, before its reading."""
    pulsed, gates, excited = COUNTS[preparation]
    if cause == "leaking model":
        return leaking(gates, excited)
    return SHARE * {"none": False, "first pulse": pulsed, "first CZ": gates > 0}[cause]


def law(cause: str, place: str, preparation: str, kind: str) -> Array:
    """Shares of levels 0, 1 and 2 and the unmoved share at the readout. The first pulse on QB8 may stand in the
    preparation or in its reading, so a cause that sits in it acts in the reference circuits too."""
    fresh = cause == "first pulse"
    goes_to = 2 if PLACES[place] is None else 3

    def half_turn(p: Array, *, first: bool) -> Array:
        out = np.array([p[1], p[0], p[2], p[3]])
        if first and fresh:
            lost = SHARE * out[:2].sum()
            out[:2] *= 1 - SHARE
            out[goes_to] += lost
        return out

    def second_swap(p: Array) -> Array:
        return np.array([p[0], (1 - MOVED) * p[1] + MOVED * p[2], (1 - MOVED) * p[2] + MOVED * p[1], p[3]])

    p = np.array([1.0, 0.0, 0.0, 0.0])
    if preparation == "level-2":
        pulsed, p = True, second_swap(half_turn(p, first=True))
    else:
        pulsed, gates, _ = COUNTS[preparation]
        share = share_outside(cause, preparation)
        loss = (1 - (1 - 2 * LOSS) ** gates) / 2
        p = np.array([(1 - share) * (1 - loss), (1 - share) * loss, 0.0, 0.0])
        p[goes_to] += share
    if kind in ("swap12", "both"):
        p = second_swap(p)
    return half_turn(p, first=not pulsed) if kind in ("swap01", "both") else p


def planned(item: tuple[str, str, str, float, tuple[int, ...]]) -> dict[str, str]:
    """The readings of one simulated job."""
    noise, cause, place, second, seed = item
    draws = np.random.default_rng(seed)
    levels, shares = np.array([0.02, 0.97, second, PLACES[place] or 0.0]), {}
    between, kept_offset = NOISES[noise]
    kept = round(KEPT * SHOTS)
    for prep in (*COUNTS, "level-2"):
        for kind in readings_of(prep):
            fixed = float(law(cause, place, prep, kind) @ levels) + kept_offset * draws.normal()
            mean = np.clip(fixed + between * draws.normal(size=COPIES), 0, 1)
            beyond = np.sqrt((PHI - 1) * mean * (1 - mean) / kept) * draws.normal(size=COPIES)
            shares[prep, kind] = list(draws.binomial(kept, np.clip(mean + beyond, 0, 1)) / kept)
    outcome = assess(shares, counting_error(shares, kept))["outcome"]
    return outcome if isinstance(outcome, dict) else {p: outcome for p in COUNTS}


def counting_error(shares: dict[tuple[str, str], list[float]], kept: int) -> dict[str, float]:
    """Of one circuit, by preparation."""
    found: dict[str, list[float]] = {}
    for (prep, _), row in shares.items():
        found.setdefault(prep, []).extend(v * (1 - v) for v in row)
    return {p: math.sqrt(PHI * float(np.mean(v)) / kept) for p, v in found.items()}


def plan() -> dict[str, Any]:
    """How often each reading falls on each preparation, over simulated jobs, and the largest rate of a false one."""
    seed = qrng_seeds.resolve(PLAN_SEED)[0]
    settings = [
        (noise, cause, place, second)
        for noise in NOISES
        for cause in CAUSES
        for place in (PLACES if cause != "none" else ("level 2",))
        for second in SECOND_READS
    ]
    items = [(*row, (seed, n, trial)) for n, row in enumerate(settings) for trial in range(TRIALS)]
    readings = parallel.ordered_map(planned, items)
    rows, false = {}, {noise: {"level 2": 0.0, "outside": 0.0} for noise in NOISES}
    for n, (noise, cause, place, second) in enumerate(settings):
        found = readings[n * TRIALS : (n + 1) * TRIALS]
        where = "" if cause == "none" else f", {place}"
        name = f"scatter {noise}: {cause}{where}; level 2 reads 1 in {second}"
        rows[name] = {
            p: {k: round(v / TRIALS, 4) for k, v in sorted(collections.Counter(s[p] for s in found).items())}
            for p in COUNTS
            if p != "none"
        }
        clean = [p for p in COUNTS if p != "none" and share_outside(cause, p) == 0]
        without = clean if place == "level 2" else [p for p in COUNTS if p != "none"]
        wrong = {
            "level 2": sum(any(s[p] == "level 2" for p in without) for s in found) / TRIALS,
            "outside": sum(any(s[p].startswith(("outside", "level 2")) for p in clean) for s in found) / TRIALS,
        }
        false[noise] = {k: max(v, wrong[k]) for k, v in false[noise].items()}
    return {
        "schema": "iqm-level2-plan-v4",
        "seed_source": qrng_seeds.seed_record("scripts/iqm_level2_case.py", "PLAN_SEED", CASE, PLAN_SEED),
        "trials": TRIALS,
        "shots": SHOTS,
        "kept": KEPT,
        "largest_rate_of_a_false_reading_in_a_job": false,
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
            "qcs": ["garnet"],  # the mock calibrates no prx_12
            "jobs": [
                {
                    "job": JOB,
                    "circuits": listed,
                    "shots": SHOTS,
                    "options": {**base.OPTIONS, "calibration_set_id": {"garnet": calibration.set_id}},
                    "expected_seconds": expected,
                    "max_credits": {"garnet": MAX_CREDITS},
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
    shot = counting_error(shares, min(kept))
    return {
        "schema": "iqm-level2-analysis-v3",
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
