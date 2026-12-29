"""Case and analysis: does a CZ of the center of an IQM Garnet star with one leaf send the center to level 2, in
the shots in which a second leaf, touched by no gate, falls?

In retained shots the center and one waiting leaf read wrong together after a CZ with another leaf, when the center
should end in 0 and hardly when it should end in 1. A center in level 2 whose waiting leaf fell to 0 does this. So does
a last pulse of the center that fails when that leaf fell. Two readings part them:

  reading   pulses on the center   level 2 with the leaf fallen   a last pulse that fails with the leaf fallen
  stay      none                   right                          right
  flip      a half turn 01         wrong                          wrong
  twice     two half turns 01      right                          wrong
  second    half turn 12, then 01  wrong                          right

The verdict rests on second less twice, whose sign differs between the two and which a common drift leaves alone.

A cell plays a number of gates in a setting: the levels of the center, the leaf of the gate, the suspect leaf and the
other leaf before the gate. Two stars play at the same time. Every cell runs in COPIES blocks, each second one reversed.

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
Cell = tuple[str, str, str]  # gates, setting, reading
CASE = "idle-neighbor-level2-garnet"
CASE_DIR = ROOT / "results/iqm/cases" / CASE
JOB = "neighbor"
GATE_LEAF, OTHER, CENTER, SUSPECT = range(4)  # positions in a patch
SHOTS, COPIES, KEPT = 5500, 3, 0.55  # KEPT: share of the shots that the zeros herald kept on 2026-12-28
READINGS = ("stay", "flip", "twice", "second")
ALL_ONE = "c1g1s1o1"
# gates and setting -> circuits a block by reading; wait is a pause as long as a gate
GRID: dict[tuple[str, str], dict[str, int]] = {
    ("1", ALL_ONE): {"stay": 3, "flip": 4, "twice": 5, "second": 5},
    ("wait", ALL_ONE): {"stay": 1, "flip": 1, "twice": 2, "second": 2},
    ("4", ALL_ONE): {"flip": 1, "second": 1, "twice": 1},
    ("1", "c1g0s1o1"): {"stay": 1, "flip": 1},
    ("1", "c1g1s1o0"): {"stay": 1, "flip": 1},
    ("1", "c0g1s1o1"): {"stay": 1, "flip": 1},
}
SIGMAS = 3.0
LEAST_SWAP = 0.65  # least share that the half turn 12 moves
MOST_CREDITS, OVERRUN = 9.0, 1.5
DRAW = "qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json"
SEED, PLAN_SEED = f"{DRAW}#921", f"{DRAW}#922"
TRIALS = 400
QUESTION = (
    "After one CZ of the center of a Garnet star with one leaf, does the center sit in level 2 in the shots in which a "
    "second leaf, which no gate touches, lost its excitation, or does the last pulse of the center fail there?"
)


def reading(kind: str, qubit: str, phase: float) -> list[Step]:
    half = star.prx(qubit, 1.0, phase)
    # The phase of the turn 12 differs by copy, so no coherence between levels 1 and 2 survives the mean.
    second = {**star.prx(qubit, 1.0, 2 * phase), "name": "prx_12"}
    return {"stay": [], "flip": [half], "twice": [half, half], "second": [second, half]}[kind]


def levels(setting: str) -> dict[int, int]:
    """Level of each position before the gate."""
    return {
        place: int(setting[setting.index(letter) + 1])
        for letter, place in zip("cgso", (CENTER, GATE_LEAF, SUSPECT, OTHER), strict=True)
    }


def ideal(setting: str, kind: str) -> list[int]:
    """Bits of a star on a chip without errors. Leaves return to 0. A center of 1 ends in 2 by second and reads 1."""
    bits = [0] * 4
    before = levels(setting)[CENTER]
    bits[CENTER] = {"stay": before, "flip": 1 - before, "twice": before, "second": 1}[kind]
    return bits


def steps_of(patch: tuple[str, ...], gates: str, setting: str, kind: str, phase: float) -> list[Step]:
    level = levels(setting)
    raised = [star.prx(patch[n], 1.0, 0.0) for n in range(4) if level[n]]
    if gates == "wait":
        middle = [{"name": "delay", "locus": list(patch), "args": {"duration": loss.CZ_SECONDS}}]
    else:
        middle = [{"name": "cz", "locus": [patch[CENTER], patch[GATE_LEAF]], "args": {}}] * int(gates)
    back = [star.prx(patch[n], 1.0, 0.0) for n in range(4) if level[n] and n != CENTER]
    return [*raised, *middle, *back, *reading(kind, patch[CENTER], phase)]


def cells() -> list[Cell]:
    return [(gates, setting, kind) for (gates, setting), kinds in GRID.items() for kind in kinds]


def circuits(stars: tuple[tuple[str, ...], ...], seed: int) -> list[Step]:
    """Names GATES-SETTING-READING-rREPEAT-cCOPY."""
    names = [
        f"{gates}-{setting}-{kind}-r{r}"
        for (gates, setting), kinds in GRID.items()
        for kind, repeats in kinds.items()
        for r in range(repeats)
    ]
    if len(names) * COPIES > base.MAX_CIRCUITS:
        raise ValueError(f"{len(names) * COPIES} circuits, more than {base.MAX_CIRCUITS}")
    order = [names[n] for n in np.random.default_rng(seed).permutation(len(names))]
    qubits = tuple(q for patch in stars for q in patch)
    out = []
    for copy in range(COPIES):
        for name in order[:: -1 if copy % 2 else 1]:
            gates, setting, kind, _ = name.split("-")
            phase = 2 * math.pi * copy / COPIES
            steps = [s for patch in stars for s in steps_of(patch, gates, setting, kind, phase)]
            out.append({"name": f"{name}-c{copy}", "instructions": [*steps, star.measure(qubits)]})
    return out


def together(wrong: Array) -> Array:
    """Of one circuit and one star: covariance of the errors of the center with those of the suspect, the other and the
    leaf of the gate, its error from the shots for the suspect, and the wrong share of the center."""
    away = wrong - wrong.mean(0)
    terms = away[:, CENTER, None] * away[:, [SUSPECT, OTHER, GATE_LEAF]]
    return np.array([*terms.mean(0), terms[:, 0].std() / math.sqrt(len(wrong)), wrong[:, CENTER].mean()])


def swap_share(wrong: dict[Cell, float]) -> float:
    """Share of level 1 that the half turn 12 moves, from the readings after a wait: a moved shot reads 1 as level 2
    does, here taken as level 1 does, a shot left behind is turned to 0."""
    stay, flip, second = (wrong["wait", ALL_ONE, k] for k in ("stay", "flip", "second"))
    return (1 - second - flip) / (1 - stay - flip)


def assess(rows: dict[Cell, list[Array]]) -> dict[str, Any]:
    """The verdict on one star from together() of every circuit, by cell."""
    mean = {cell: np.mean(row, axis=0) for cell, row in rows.items()}
    spread = float(np.mean([np.var([v[0] for v in row], ddof=1) for row in rows.values()]))

    def error(cell: Cell) -> float:
        own = [v[0] for v in rows[cell]]
        shots = float(np.mean([v[3] ** 2 for v in rows[cell]]))
        # Few circuits give a poor spread of their own, so the greatest of three counts.
        return math.sqrt(max(shots, spread, float(np.var(own, ddof=1))) / len(own))

    def less(gates: str, a: str, b: str) -> tuple[float, float]:
        one, other = (gates, ALL_ONE, a), (gates, ALL_ONE, b)
        return float(mean[one][0] - mean[other][0]), math.hypot(error(one), error(other))

    moved = swap_share({cell: float(v[4]) for cell, v in mean.items()})
    pattern, pattern_error = less("1", "flip", "stay")
    split, split_error = less("1", "second", "twice")
    idle, idle_error = less("wait", "second", "twice")
    out: dict[str, Any] = {
        "share_moved_by_the_turn_12": round(moved, 3),
        "flip less stay": [round(pattern, 5), round(pattern_error, 5)],
        "second less twice": [round(split, 5), round(split_error, 5)],
        "second less twice after a wait": [round(idle, 5), round(idle_error, 5)],
        "second less twice expected": {
            "level 2": round((2 * moved - 1) * pattern, 5),
            "a pulse that fails": round(-pattern, 5),
        },
    }
    if moved < LEAST_SWAP:
        out["verdict"] = "void: the turn 12 moves too little"
    elif abs(idle) > SIGMAS * idle_error:
        out["verdict"] = "void: the readings part without a gate"
    elif pattern < SIGMAS * pattern_error:
        out["verdict"] = "the pattern does not recur"
    elif abs(split) < SIGMAS * split_error:
        out["verdict"] = "undecided"
    else:
        out["verdict"] = "level 2" if split > 0 else "a pulse that fails"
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


# In a share of the shots the suspect falls, and the center goes to 2 or its next turn 01 fails.
CAUSES = ("neither", "level 2", "a pulse that fails")


def wrong_together(cause: str, kind: str, moved: float) -> float:
    """Chance that the center reads wrong in a shot of the cause, without its readout errors."""
    if cause == "level 2":
        return {"stay": 0.0, "flip": 1.0, "twice": 0.0, "second": moved}[kind]
    if cause == "a pulse that fails":  # the first turn 01 fails, the turn 12 does not
        return {"stay": 0.0, "flip": 1.0, "twice": 1.0, "second": 0.0}[kind]
    return 0.0


def planned(item: tuple[str, float, float, float, tuple[int, ...]]) -> str:
    """The verdict of one simulated star. The share varies by a fifth between circuits, and errors that center and
    suspect share scatter the covariance of each."""
    cause, share, moved, scatter, seed = item
    draws, kept = np.random.default_rng(seed), int(SHOTS * KEPT)
    rows: dict[Cell, list[Array]] = collections.defaultdict(list)
    for (gates, setting), kinds in GRID.items():
        for kind, repeats in kinds.items():
            for _ in range(repeats * COPIES):
                struck = np.zeros(kept, bool)
                if gates != "wait" and setting.startswith("c1") and "s1" in setting:
                    struck = draws.random(kept) < share * draws.normal(1, 0.2)
                chance = wrong_together(cause, kind, moved)
                base_wrong = {"stay": 0.12, "flip": 0.06, "twice": 0.13, "second": 0.07 + 0.8 * (1 - moved)}[kind]
                center = draws.random(kept) < base_wrong + draws.normal(0, 0.01)
                hit = draws.random(kept) < chance
                center = np.where(struck & hit, draws.random(kept) < 0.93, center)
                wrong = np.zeros((kept, 4))
                wrong[:, CENTER] = center
                wrong[:, SUSPECT] = struck & (cause != "neither") | (draws.random(kept) < 0.012)
                shared = draws.random(kept) < abs(draws.normal(0, scatter))
                wrong[shared, SUSPECT] = 1
                wrong[shared, CENTER] = 1
                rows[gates, setting, kind].append(together(wrong))
    return str(assess(rows)["verdict"])


def plan() -> dict[str, Any]:
    entropy = qrng_seeds.resolve(PLAN_SEED)[0]
    settings = [
        (cause, share, moved, scatter)
        for cause in CAUSES
        for share in ((0.0,) if cause == "neither" else (0.006, 0.004, 0.002))
        for moved in (0.78, 0.9)
        for scatter in (0.0, 0.0015)
    ]
    items = [(*row, (entropy, n, t)) for n, row in enumerate(settings) for t in range(TRIALS)]
    made = parallel.ordered_map(planned, items)
    out = {}
    for n, (cause, share, moved, scatter) in enumerate(settings):
        seen = collections.Counter(made[n * TRIALS : (n + 1) * TRIALS])
        out[f"{cause} in {share} of the shots, turn 12 moves {moved}, shared errors {scatter}"] = {
            k: round(v / TRIALS, 4) for k, v in sorted(seen.items())
        }
    return {"trials": TRIALS, "verdicts": out}


def as_priced(circuit: Step) -> Step:
    steps = [{**s, "name": "prx"} if s["name"] == "prx_12" else s for s in circuit["instructions"]]
    return loss.as_priced({**circuit, "instructions": steps})


def build_from(calibration_dir: Path) -> tuple[dict[str, str], dict[str, Any]]:
    calibration = iqm_sim.Calibration.from_directory(calibration_dir)
    first = star.source_patch()
    if poor := loss.faults(calibration_dir, first):
        raise ValueError("; ".join(poor))
    stars = (first, loss.second_star(calibration, calibration_dir))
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
        "expected": {"QB8": "level 2"},
        "seed_source": qrng_seeds.seed_record("scripts/iqm_idle_neighbor_case.py", "SEED", CASE, SEED),
        "decision": {"sigmas": SIGMAS, "least_share_moved_by_the_turn_12": LEAST_SWAP},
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
        gates, setting, kind, _, _ = name.split("-")
        read = np.asarray(measured["m"])
        if read.ndim != 2 or read.shape[1] != 8 or not np.isin(read, (0, 1)).all():
            raise iqm_records.RecordError(f"{name}: not eight bits per shot")
        for n in range(2):
            keys.append((n, (gates, setting, kind)))
            items.append((read[:, 4 * n : 4 * n + 4] != np.array(ideal(setting, kind))).astype(float))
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
