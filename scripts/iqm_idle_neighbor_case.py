"""Case and analysis: why the center of an IQM Garnet star and a leaf that no gate touches read wrong together.

In retained shots both go wrong after one CZ of the center with another leaf, when the center should end in 0 and
hardly when it should end in 1. The chip plays every pulse as early as it can, so in those circuits the untouched leaf
was turned back to 0 while the gate ran. Three timings part what the pulse and the wait do:

  early     as in the retained circuits: the leaf turns back during the gate, the center is read at once
  overlap   the leaf turns back during the gate, the center is read after all leaves have turned
  held      the leaf stays in 1 through the gate, and the center is read after all leaves have turned

Readings of a center in level 1, and in which of them a shot is wrong whose leaf fell:

  reading   pulses on the center   center in 2   center in 0   its first turn 01 fails
  stay      none                   right         wrong         right
  flip      a half turn 01         wrong         wrong         wrong
  twice     two half turns 01      right         wrong         wrong
  second    half turn 12, then 01  wrong         right         right

Two stars play at the same time. Every circuit runs in COPIES blocks, each second one reversed.

Usage: "$PYTHON" scripts/iqm_idle_neighbor_case.py build DIR (--calibration DIR | --live) | check DIR |
       analyze RUN [--case-dir DIR] [--out FILE]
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
import iqm_loss_setting_case as loss  # noqa: E402
import iqm_sim  # noqa: E402
from iqm_jobs import CASE_SCHEMA, ceiling_credits, ceiling_seconds, dump  # noqa: E402
from iqm_platform import sha256  # noqa: E402

import iqm_records  # noqa: E402
import parallel  # noqa: E402
import qrng_seeds  # noqa: E402

Array = np.ndarray[Any, np.dtype[Any]]
Step = dict[str, Any]
Cell = tuple[str, str]  # timing, reading
CASE = "idle-neighbor-level2-garnet"
CASE_DIR = ROOT / "results/iqm/cases" / CASE
JOB = "neighbor"
GATE_LEAF, OTHER, CENTER, SUSPECT = range(4)  # positions in a patch
SECOND = ("QB11", "QB17", "QB16", "QB20")  # the second star of the job of 2026-12-28
SHOTS, COPIES, KEPT = 5500, 4, 0.55  # KEPT: share of the shots that the zeros herald kept on 2026-12-28
# timing -> circuits a block by reading; wait is held with a pause in place of the gate, and lift the turn 12 alone
GRID: dict[str, dict[str, int]] = {
    "early": {"stay": 2, "flip": 2, "twice": 2, "second": 3},
    "held": {"stay": 2, "flip": 2, "twice": 1, "second": 2},
    "overlap": {"stay": 1, "flip": 2},
    "wait": {"stay": 1, "flip": 1, "twice": 1, "second": 1, "lift": 1},
}
READ = ("early", "held")  # timings with a verdict on the mechanism
SIGMAS = 3.0
LEAST_SWAP = 0.65  # least share that the half turn 12 moves
LEAST = 0.002  # the pattern does not recur if early lies below; the retained one is 0.0044 on QB8
MOST_CREDITS, OVERRUN = 9.0, 1.5
DRAW = "qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json"
SEED, PLAN_SEED = f"{DRAW}#921", f"{DRAW}#922"
TRIALS = 400
QUESTION = (
    "When the center of a Garnet star and a leaf that no gate touches go wrong together, is the center in level 2, and "
    "does it need the pulse that turns the leaf back during the gate?"
)


def reading(kind: str, qubit: str, copy: int) -> list[Step]:
    # Over four copies no coherence between two of the levels 0, 1 and 2 survives the mean.
    half = star.prx(qubit, 1.0, (copy % 2) * math.pi)
    second = {**star.prx(qubit, 1.0, copy * math.pi / 2), "name": "prx_12"}
    return {"stay": [], "flip": [half], "twice": [half, half], "second": [second, half], "lift": [second]}[kind]


def ideal(kind: str) -> list[int]:
    """Bits of a star on a chip without errors: the leaves in 0; after second and lift the center is in 2, read as 1."""
    bits = [0] * 4
    bits[CENTER] = int(kind != "flip")
    return bits


def steps_of(patch: tuple[str, ...], timing: str, kind: str, copy: int) -> list[Step]:
    align = {"name": "barrier", "locus": list(patch), "args": {}}
    center, leaf = patch[CENTER], patch[GATE_LEAF]
    raised = [star.prx(q, 1.0, 0.0) for q in patch]
    gate = {"name": "cz", "locus": [center, leaf], "args": {}}
    if timing == "wait":
        gate = {"name": "delay", "locus": list(patch), "args": {"duration": loss.CZ_SECONDS}}
    back = [star.prx(q, 1.0, 0.0) for q in patch if q != center]
    before, after = {"early": ([], []), "overlap": ([], [align])}.get(timing, ([align], [align]))
    return [*raised, align, gate, *before, *back, *after, *reading(kind, center, copy)]


def cells() -> list[Cell]:
    return [(timing, kind) for timing, kinds in GRID.items() for kind in kinds]


def circuits(stars: tuple[tuple[str, ...], ...], seed: int) -> list[Step]:
    """Names TIMING-READING-rREPEAT-cCOPY."""
    names = [f"{timing}-{kind}-r{r}" for timing, kind in cells() for r in range(GRID[timing][kind])]
    if len(names) * COPIES > base.MAX_CIRCUITS:
        raise ValueError(f"{len(names) * COPIES} circuits, more than {base.MAX_CIRCUITS}")
    order = [names[n] for n in np.random.default_rng(seed).permutation(len(names))]
    qubits = tuple(q for patch in stars for q in patch)
    out = []
    for copy in range(COPIES):
        for name in order[:: -1 if copy % 2 else 1]:
            timing, kind, _ = name.split("-")
            steps = [s for patch in stars for s in steps_of(patch, timing, kind, copy)]
            out.append({"name": f"{name}-c{copy}", "instructions": [*steps, star.measure(qubits)]})
    return out


def together(wrong: Array) -> Array:
    """Of one circuit and one star: covariance of the errors of the center with those of the suspect, the other and the
    leaf of the gate, its error from the shots for the suspect, and the wrong share of the center."""
    away = wrong - wrong.mean(0)
    terms = away[:, CENTER, None] * away[:, [SUSPECT, OTHER, GATE_LEAF]]
    return np.array([*terms.mean(0), terms[:, 0].std() / math.sqrt(len(wrong)), wrong[:, CENTER].mean()])


def swap_share(wrong: dict[Cell, float]) -> float:
    """Share of level 1 that the turn 12 moves. A shot that it leaves behind reads as level 1 after lift and as level 0
    after second, and one that it moves reads alike in both, so what level 2 reads drops out."""
    ones = {kind: 1 - wrong["wait", kind] if kind != "flip" else wrong["wait", kind] for kind in GRID["wait"]}
    return 1 - (ones["lift"] - ones["second"]) / (ones["stay"] - ones["flip"])


def assess(rows: dict[Cell, list[Array]]) -> dict[str, Any]:
    """The verdicts on one star from together() of every circuit, by cell."""
    mean = {cell: np.mean(row, axis=0) for cell, row in rows.items()}
    spread = float(np.mean([np.var([v[0] for v in row], ddof=1) for row in rows.values()]))

    def error(cell: Cell) -> float:
        own = [v[0] for v in rows[cell]]
        shots = float(np.mean([v[3] ** 2 for v in rows[cell]]))
        # Few circuits give a poor spread of their own, so the greatest of three counts.
        return math.sqrt(max(shots, spread, float(np.var(own, ddof=1))) / len(own))

    def of(timing: str, weights: dict[str, float]) -> tuple[float, float]:
        value = sum(w * float(mean[timing, kind][0]) for kind, w in weights.items())
        return value, math.sqrt(sum((w * error((timing, kind))) ** 2 for kind, w in weights.items()))

    moved = swap_share({cell: float(v[4]) for cell, v in mean.items()})
    # A center in 0 is right in second, where a sound shot is wrong in 1 - moved; that much of stay evens it out.
    in_two = {"second": 1.0, "stay": 1.0 - moved}
    contrasts: dict[str, dict[str, float]] = {
        "pattern": {"flip": 1.0, "stay": -1.0},
        "level 2": in_two,
        "first pulse": {"twice": 1.0, "stay": -1.0},
    }
    quiet = {name: of("wait", weights) for name, weights in contrasts.items()}
    out: dict[str, Any] = {
        "share_moved_by_the_turn_12": round(moved, 3),
        "after a wait": {name: [round(v, 5), round(e, 5)] for name, (v, e) in quiet.items()},
        "timings": {},
    }
    usable = moved >= LEAST_SWAP and all(abs(v) <= SIGMAS * e for v, e in quiet.values())
    first, error_of_first = of("early", contrasts["pattern"])
    for timing in ("early", "overlap", "held"):
        pattern, error_of_pattern = of(timing, contrasts["pattern"])
        recurs = "yes" if pattern > SIGMAS * error_of_pattern else "undecided"
        if recurs != "yes":
            gone = first - pattern > SIGMAS * math.hypot(error_of_first, error_of_pattern)
            if gone if timing != "early" else pattern + SIGMAS * error_of_pattern < LEAST:
                recurs = "no"
        row: dict[str, Any] = {"pattern": [round(pattern, 5), round(error_of_pattern, 5)], "recurs": recurs}
        if timing in READ:
            level, error_of_level = of(timing, in_two)
            pulse, error_of_pulse = of(timing, contrasts["first pulse"])
            expected = (2 * moved - 1) * pattern
            state = "undecided"
            if recurs != "yes":
                state = "not asked"
            elif level > SIGMAS * error_of_level:
                # A detuned center lets both pulses fail in part: it shows in twice, and in second above the pattern.
                clean = pulse + SIGMAS * error_of_pulse < pattern
                bounded = level - SIGMAS * error_of_level < pattern
                state = "level 2" if clean and bounded else "level 2 or a detuned center"
            elif level + SIGMAS * error_of_level < expected:
                state = "not level 2"
            row |= {
                "level 2": [round(level, 5), round(error_of_level, 5)],
                "level 2 expected": round(expected, 5),
                "first pulse": [round(pulse, 5), round(error_of_pulse, 5)],
                "mechanism": state,
            }
        out["timings"][timing] = row
    out["verdict"] = verdict(out["timings"]) if usable else "void: a weak turn 12 or a pattern after a wait"
    out["cells"] = {
        "-".join(cell): {
            "suspect": [round(float(v[0]), 5), round(error(cell), 5)],
            "other": round(float(v[1]), 5),
            "leaf of the gate": round(float(v[2]), 5),
            "wrong_center": round(float(v[4]), 4),
        }
        for cell, v in mean.items()
    }
    return out


def verdict(timings: dict[str, dict[str, Any]]) -> str:
    early, overlap, held = (timings[t]["recurs"] for t in ("early", "overlap", "held"))
    if early != "yes":
        return "the pattern does not recur" if early == "no" else "undecided"
    if held == "yes":
        cause = "a waiting leaf is enough"
    elif held == "no":
        cause = {
            "yes": "the pulse on the leaf during the gate",
            "no": "the pulses on the leaves during the reading of the center",
        }.get(overlap, "a pulse on the leaf")
    else:
        cause = "cause undecided"
    return f"{cause}; {timings['early']['mechanism']}"


# In a share of the shots the suspect falls, and the center goes to 2, to 0, or its first turn 01 fails.
WRONG = {  # chance of a wrong reading for a turn 12 that moves m
    "level 2": lambda m: {"stay": 0.0, "flip": 1.0, "twice": 0.0, "second": m, "lift": 0.0},
    "center in 0": lambda _: {"stay": 1.0, "flip": 1.0, "twice": 1.0, "second": 0.0, "lift": 1.0},
    "a pulse that fails": lambda _: {"stay": 0.0, "flip": 1.0, "twice": 1.0, "second": 0.0, "lift": 0.0},
}
NORMAL = {"stay": 0.15, "flip": 0.03, "twice": 0.16, "second": 0.08, "lift": 0.08}  # wrong share of a sound shot
# planted: share of each cause, the timings that hold it, and the verdict it should give
PLANTED: dict[str, tuple[dict[str, float], tuple[str, ...], str]] = {
    "nothing": ({}, (), "the pattern does not recur"),
    "level 2 by the pulse": (
        {"level 2": 0.0045},
        ("early", "overlap"),
        "the pulse on the leaf during the gate; level 2",
    ),
    "level 2 by the wait": ({"level 2": 0.0045}, ("early", "overlap", "held"), "a waiting leaf is enough; level 2"),
    "a failing pulse of the center": (
        {"a pulse that fails": 0.0045},
        ("early",),
        "the pulses on the leaves during the reading of the center; not level 2",
    ),
    "level 2 by the pulse, beside a center in 0": (
        {"level 2": 0.0045, "center in 0": 0.003},
        ("early", "overlap"),
        "the pulse on the leaf during the gate; level 2",
    ),
}


def planned(item: tuple[str, float, float, float, tuple[int, ...]]) -> str:
    """The verdict of one simulated star. The shares are scaled by size and vary by a fifth between circuits, and errors
    that center and suspect share scatter the covariance of each."""
    name, size, moved, scatter, seed = item
    causes, timings, _ = PLANTED[name]
    draws, kept = np.random.default_rng(seed), int(SHOTS * KEPT)
    rows: dict[Cell, list[Array]] = collections.defaultdict(list)
    for timing, kind in cells():
        for _ in range(GRID[timing][kind] * COPIES):
            left = (1 - moved) if kind == "second" else 0.0
            center = draws.random(kept) < NORMAL[kind] + 0.85 * left + draws.normal(0, 0.01)
            suspect = draws.random(kept) < 0.013
            for cause, share in causes.items():
                if timing in timings:
                    struck = draws.random(kept) < max(share * size * draws.normal(1, 0.2), 0)
                    hit = draws.random(kept) < WRONG[cause](moved)[kind]
                    center = np.where(
                        struck, np.where(hit, draws.random(kept) < 0.9, draws.random(kept) < 0.07), center
                    )
                    suspect |= struck
            shared = draws.random(kept) < abs(draws.normal(0, scatter))
            wrong = np.zeros((kept, 4))
            wrong[:, CENTER], wrong[:, SUSPECT] = center | shared, suspect | shared
            rows[timing, kind].append(together(wrong))
    return str(assess(rows)["verdict"])


def plan() -> dict[str, Any]:
    entropy = qrng_seeds.resolve(PLAN_SEED)[0]
    settings = [
        (name, size, moved, scatter)
        for name in PLANTED
        for size in ((1.0,) if name == "nothing" else (1.0, 0.6))
        for moved in (0.78, 0.9)
        for scatter in (0.0, 0.0015)
    ]
    items = [(*row, (entropy, n, t)) for n, row in enumerate(settings) for t in range(TRIALS)]
    made = parallel.ordered_map(planned, items)
    out = {}
    for n, (name, size, moved, scatter) in enumerate(settings):
        seen = collections.Counter(made[n * TRIALS : (n + 1) * TRIALS])
        out[f"{name}, size {size}, turn 12 moves {moved}, shared errors {scatter}"] = {
            "as planted": round(seen[PLANTED[name][2]] / TRIALS, 4),
            "verdicts": {k: round(v / TRIALS, 4) for k, v in seen.most_common()},
        }
    return {"trials": TRIALS, "planted": {k: [v[0], v[2]] for k, v in PLANTED.items()}, "rows": out}


def as_priced(circuit: Step) -> Step:
    steps: list[Step] = []
    for s in circuit["instructions"]:
        if s["name"] == "prx_12":  # as long as a gate
            steps += [{**s, "name": "prx"}] * 3
        elif s["name"] != "barrier":
            steps.append(s)
    return loss.as_priced({**circuit, "instructions": steps})


def build_from(calibration_dir: Path) -> tuple[dict[str, str], dict[str, Any]]:
    calibration = iqm_sim.Calibration.from_directory(calibration_dir)
    first = star.source_patch()
    stars = (first, SECOND)
    for patch in stars:
        base.check_patch(calibration, patch)
    if poor := [fault for patch in stars for fault in loss.faults(calibration_dir, patch)]:
        raise ValueError("; ".join(poor))
    architecture = json.loads((calibration_dir / "dynamic-quantum-architecture.json").read_text(encoding="utf-8"))
    loci = [q for i in architecture["gates"]["prx_12"]["implementations"].values() for q in i["loci"]]
    if missing := [patch[CENTER] for patch in stars if [patch[CENTER]] not in loci]:
        raise ValueError(f"no prx_12 on {missing} in this calibration set")
    price = float(base.sizing.load_inputs()["price_garnet"])
    rows = circuits(stars, qrng_seeds.resolve(SEED)[0])
    sized = base.size_job([as_priced(c) for c in rows], SHOTS)["adopted"]
    runtime, expected = sized["expected_runtime_seconds"], round(sized["expected_execution_seconds"], 3)
    credits = float(sized["max_credits"])
    if max(credits, ceiling_credits(expected, price)) > MOST_CREDITS:
        raise ValueError(f"the ceiling of the job, {credits} credits, is above {MOST_CREDITS}")
    if OVERRUN * runtime > ceiling_seconds(credits, price) - base.CANCEL_MARGIN:
        raise ValueError(f"an overrun of {OVERRUN} times {runtime:.2f} s reaches the cancel threshold")
    files, listed = dict[str, str](), []
    for circuit in rows:
        file = f"circuits/{circuit['name']}.json"
        files[file] = dump(circuit)
        listed.append({"file": file, "sha256": sha256(files[file].encode())})
    prediction = {
        "calibration_set": calibration.set_id,
        "stars": [list(patch) for patch in stars],
        "expected_runtime": round(runtime, 3),
        "expected": {"QB8": "the pulse on the leaf during the gate; level 2"},
        "seed_source": qrng_seeds.seed_record("scripts/iqm_idle_neighbor_case.py", "SEED", CASE, SEED),
        "decision": {"sigmas": SIGMAS, "least_share_moved_by_the_turn_12": LEAST_SWAP, "absent_below": LEAST},
        "plan": plan(),
        "cost": {"adopted": {"max_credits": credits, "expected_credits": ceiling_credits(expected, price)}},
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
                    "max_credits": {"garnet": credits},
                }
            ],
        }
    )
    return files, prediction


def read_shots(names: list[str], shots: list[Any], stars: list[list[str]]) -> dict[str, Any]:
    items, keys = [], []
    for name, measured in zip(names, shots, strict=True):
        timing, kind, _, _ = name.split("-")
        read = np.asarray(measured["m"])
        if read.ndim != 2 or read.shape[1] != 8 or not np.isin(read, (0, 1)).all():
            raise iqm_records.RecordError(f"{name}: not eight bits per shot")
        for n in range(2):
            keys.append((n, (timing, kind)))
            items.append((read[:, 4 * n : 4 * n + 4] != np.array(ideal(kind))).astype(float))
    rows: dict[int, dict[Cell, list[Array]]] = {n: collections.defaultdict(list) for n in range(2)}
    for (n, cell), row in zip(keys, parallel.ordered_map(together, items), strict=True):
        rows[n][cell].append(row)
    if any(set(r) != set(cells()) for r in rows.values()):
        raise iqm_records.RecordError("a cell is missing")
    return {patch[CENTER]: {"suspect": patch[SUSPECT], **assess(rows[n])} for n, patch in enumerate(stars)}


def analyze(run_dir: Path, case_dir: Path) -> dict[str, Any]:
    run = iqm_records.read_run(run_dir)
    if run.submission["qc"] != "garnet" or run.results["status"] != "completed":
        raise iqm_records.RecordError(f"{run_dir.name}: not a completed Garnet run")
    for file in ("cases.json", "prediction.json"):
        if (run_dir / file).read_bytes() != (case_dir / file).read_bytes():
            raise iqm_records.RecordError(f"{run_dir.name}/{file} differs from the case")
    if run.job["compilation"]["calibration_set_id"] != run.row["options"]["calibration_set_id"]["garnet"]:
        raise iqm_records.RecordError(f"{run_dir.name}: the job ran on another calibration set")
    prediction = json.loads((run_dir / "prediction.json").read_text(encoding="utf-8"))
    names = [Path(row["file"]).stem for row in run.row["circuits"]]
    return {
        "schema": "iqm-idle-neighbor-v1",
        "run": run_dir.name,
        "billed_seconds": run.billed_seconds,
        "stars": read_shots(names, run.completed_measurements(), prediction["stars"]),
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
    reader = sub.add_parser("analyze")
    reader.add_argument("run_dir", type=Path)
    reader.add_argument("--case-dir", type=Path, default=CASE_DIR)
    reader.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.command == "build":
        base.write(args.directory, args.calibration, args.live, build_from)
    elif args.command == "check":
        base.check(args.directory, build_from)
    else:
        text = json.dumps(analyze(args.run_dir, args.case_dir), indent=1) + "\n"
        if args.out:
            args.out.write_text(text, encoding="utf-8")
        else:
            sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
