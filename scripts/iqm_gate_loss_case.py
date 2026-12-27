"""IQM Garnet case: what a CZ costs the center QB8 while it is in 1, and where the lost shots go.

In the Z-basis circuits of the coupler check of 2026-12-25 the wrong readings of QB8 follow its own history (seen, by
looking): each CZ gate that finds QB8 in 1 costs 0.013 +- 0.002 of the shots with the partner in 0 and 0.018 +- 0.004
with the partner in 1, and a gate that finds QB8 in 0 costs nothing that shows. T1 gives 0.003 over the 74 ns a gate
took there. docs/evidence/iqm-garnet-center-dropout names a fit in which QB8 leaves its two levels at the gates and says
that fresh shots have to test it.

The circuits hold no Pauli frame. QB8 starts in 1, takes n CZ gates with one leaf, which stays in 0 or in 1, and is
read as it stands and after a half turn. As it stands a shot reads 0 if it fell to level 0. After the half turn a shot
reads 1 if it fell to level 0 or left the two levels. The difference is what left. Beside these stand:

- the starts without gates, and a start in the third level, whose reading must differ from that of level 0
- trains with QB8 in 0
- trains with a pair of quarter turns of QB8 before each gate, which tell a cost of the gates from one of the pulses

Usage: "$PYTHON" scripts/iqm_gate_loss_case.py build DIR (--calibration SRC | --live)
       "$PYTHON" scripts/iqm_gate_loss_case.py check DIR
       "$PYTHON" scripts/iqm_gate_loss_case.py (plan | seen) [--out FILE]
       "$PYTHON" scripts/iqm_gate_loss_case.py analyze RUN_DIR [--case-dir DIR] [--out FILE [--replay]]
"""

from __future__ import annotations

import argparse
import collections
import itertools
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_a5_pulse_model as model  # noqa: E402
import iqm_complex_kernel_case as base  # noqa: E402
import iqm_complex_kernel_star as star  # noqa: E402
import iqm_level2_case as level2  # noqa: E402
import iqm_link_check as link_check  # noqa: E402
import iqm_sim  # noqa: E402
from iqm_jobs import CASE_SCHEMA, ceiling_credits, ceiling_seconds, dump  # noqa: E402
from iqm_platform import sha256  # noqa: E402

import iqm_records  # noqa: E402
import parallel  # noqa: E402
import qrng_seeds  # noqa: E402

Array = np.ndarray[Any, np.dtype[Any]]
CASE = "qb8-gate-loss-garnet"
CASE_DIR = ROOT / "results/iqm/cases" / CASE
JOB = "loss"
CENTER = model.CENTER  # QB8 in the patch QB13, QB3, QB8, QB9
SHOTS = 4000
KEPT = 0.6  # share that the zeros herald keeps
MAX_CREDITS = 6.0
OVERRUN = 1.5
COPIES = 2
GATES = (8, 16, 24)
SIDE = 16  # gates of the trains with QB8 in 0 and of those with pulses
READINGS = ("as-is", "swap01")
LEAK = 0.003  # least share a gate that leaves the two levels, for the verdicts
DECAY = 0.004  # least share a gate that falls to 0, for the verdicts: twice what T1 gives over the 41 ns of a gate
SIGMAS = 4.0  # standard errors; with 5 degrees of freedom a chance of 0.005 on one side
READ_CONTRAST = 0.92  # least 1 - e01 - e10 of QB8 in the calibration set
LEAKAGE = 0.05  # greatest leakage of its readout in the calibration set
CONTRAST = 0.85  # least contrast of QB8 in the job
THIRD = 0.8  # least share of ones after the swap of levels 1 and 2; below it a leak passes for a fall
DRAW = "qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json"
SEED, PLAN_SEED = f"{DRAW}#906", f"{DRAW}#907"
TRIALS = 1000
CHECKS = (
    "2026-12-25T183454Z-garnet-a5-kernel-link-check-garnet-check-a",
    "2026-12-25T183907Z-garnet-a5-kernel-link-check-garnet-check-b",
)
QUESTION = (
    "How much of level 1 does the center QB8 of the first Garnet star lose at a CZ gate, and does it fall to level 0 "
    "or leave its two levels?"
)


def circuits(patch: tuple[str, ...], seed: int) -> list[dict[str, Any]]:
    """Names: ARM-READING-cN with the arms start0, start1, start2, LEAF-tT-nN, LEAF-t1-zero and LEAF-tT-pulsed."""

    def steps(center: int, leaf: str, state: int, gates: int, pulsed: bool = False) -> list[dict[str, Any]]:
        out = [star.prx(patch[CENTER], 1.0, 0.0)] * center + [star.prx(leaf, 1.0, 0.0)] * state
        turn = [star.prx(patch[CENTER], 0.5, 0.0), star.prx(patch[CENTER], 0.5, math.pi)] * pulsed
        return out + [*turn, {"name": "cz", "locus": [patch[CENTER], leaf], "args": {}}] * gates

    leaves = [patch[n] for n in model.LEAVES]
    arms = {f"start{n}": steps(n, leaves[0], 0, 0) for n in (0, 1)}
    for leaf, state, gates in itertools.product(leaves, (0, 1), GATES):
        arms[f"{leaf}-t{state}-n{gates}"] = steps(1, leaf, state, gates)
    arms |= {f"{leaf}-t1-zero": steps(0, leaf, 1, SIDE) for leaf in leaves}
    arms |= {f"{leaves[0]}-t{state}-pulsed": steps(1, leaves[0], state, SIDE, pulsed=True) for state in (0, 1)}
    del arms["start0"]  # its one reading stands below
    rows = {
        f"{name}-{reading}": [
            *made,
            *([star.prx(patch[CENTER], 1.0, 0.0)] if reading == "swap01" else []),
            star.measure(patch),
        ]
        for name, made in arms.items()
        for reading in READINGS
    }
    rows["start0-as-is"] = [star.measure(patch)]
    for name, made in rows.items():
        bit = link_check.ideal_bits({"name": name, "instructions": made}, patch)[CENTER]
        if bit != (name.startswith("start0") or "-zero-" in name) ^ name.endswith("as-is"):
            raise ValueError(f"{name}: the noiseless reading of {patch[CENTER]} is not the planned one")
    third = [*steps(1, leaves[0], 0, 0), level2.swap12(patch[CENTER], 0.0), star.measure(patch)]
    rows["start2-as-is"] = third
    if len(rows) * COPIES > base.MAX_CIRCUITS:
        raise ValueError(f"{len(rows) * COPIES} circuits, more than {base.MAX_CIRCUITS}")
    draws, names = np.random.default_rng(seed), list(rows)
    return [
        {"name": f"{names[n]}-c{copy}", "instructions": rows[names[n]]}
        for copy in range(COPIES)
        for n in draws.permutation(len(names))
    ]


def readout_faults(calibration_dir: Path, qubit: str) -> list[str]:
    """What makes the readout of a qubit in a calibration set worse than the plan allows."""
    metrics = json.loads((calibration_dir / "metrics.json").read_text(encoding="utf-8"))
    values = {o["dut_field"]: float(o["value"]) for o in metrics["observations"]}
    head = f"metrics.ssro.measure.constant.{qubit}"
    contrast = 1 - values[f"{head}.error_0_to_1"] - values[f"{head}.error_1_to_0"]
    leakage = values[f"metrics.rrc.measure.constant.{qubit}.leakage"]
    out = []
    if contrast < READ_CONTRAST:
        out.append(f"{qubit}: contrast {contrast:.3f} of the readout, below {READ_CONTRAST}")
    if leakage > LEAKAGE:
        out.append(f"{qubit}: leakage {leakage:.3f} of the readout, above {LEAKAGE}")
    return out


def state_of(rate: float, error: float, least: float) -> str:
    if rate - SIGMAS * error > 0 and rate >= least:
        return "present"
    return "absent" if rate + SIGMAS * error < least else "undecided"


def assess(ones: dict[str, list[float]], leaves: tuple[str, ...], kept: int) -> dict[str, Any]:
    """Shares of ones of QB8 by arm and reading, one entry per copy."""
    mean = {k: float(np.mean(v)) for k, v in ones.items()}
    contrast = mean["start1-as-is"] - mean["start0-as-is"]
    weights = np.array(GATES) / float(np.square(GATES).sum())  # slope of a line through the start
    start = {r: mean[f"start1-{r}"] for r in READINGS}
    shared = {r: math.sqrt(p * (1 - p) / kept / COPIES) * weights.sum() / contrast for r, p in start.items()}
    third = mean["start2-as-is"]
    out: dict[str, Any] = {
        "contrast_of_the_readout": round(contrast, 4),
        "ones_after_the_swap_of_levels_1_and_2": round(third, 4),
        "partner": {},
    }
    for state in (0, 1):
        fell, gone, curve = [], [], {}
        for leaf, copy in itertools.product(leaves, range(COPIES)):
            low = [(start["as-is"] - ones[f"{leaf}-t{state}-n{n}-as-is"][copy]) / contrast for n in GATES]
            high = [(ones[f"{leaf}-t{state}-n{n}-swap01"][copy] - start["swap01"]) / contrast for n in GATES]
            fell.append(float(weights @ low))
            gone.append(float(weights @ high))
        for n in GATES:
            low_ = start["as-is"] - np.mean([mean[f"{leaf}-t{state}-n{n}-as-is"] for leaf in leaves])
            high_ = np.mean([mean[f"{leaf}-t{state}-n{n}-swap01"] for leaf in leaves]) - start["swap01"]
            curve[str(n)] = [round(float(low_) / contrast, 4), round(float(high_ - low_) / contrast, 4)]
        left = np.array(gone) - np.array(fell)
        many = math.sqrt(len(fell))
        decay = (float(np.mean(fell)), math.hypot(np.std(fell, ddof=1) / many, shared["as-is"]))
        leak = (float(left.mean()), math.hypot(left.std(ddof=1) / many, shared["as-is"], shared["swap01"]))
        out["partner"][f"in {state}"] = {
            "falls_to_0_per_gate": [round(v, 5) for v in decay],
            "leaves_the_levels_per_gate": [round(v, 5) for v in leak],
            "fall": state_of(*decay, DECAY),
            "leak": state_of(*leak, LEAK),
            "fallen_and_left_after": curve,
        }

    def lost(name: str, sign: int) -> float:
        """Share a gate that does not read the noiseless value in the reading that sees every loss."""
        from_ = mean["start1-swap01"] if sign > 0 else mean["start0-as-is"]
        return round((mean[name] - from_) / contrast / SIDE, 5)

    out["with_qb8_in_0_per_gate"] = {leaf: lost(f"{leaf}-t1-zero-as-is", -1) for leaf in leaves}
    out["lost_per_gate_of_16"] = {
        f"partner in {state}": {
            "gates alone": lost(f"{leaves[0]}-t{state}-n{SIDE}-swap01", 1),
            "with quarter turns": lost(f"{leaves[0]}-t{state}-pulsed-swap01", 1),
        }
        for state in (0, 1)
    }
    if contrast < CONTRAST:
        out["outcome"] = "void: the readout of the job is too poor"
    elif third < THIRD:
        out["outcome"] = "void: the third level reads too much like level 0"
    else:
        out["outcome"] = {k: f"leak {v['leak']}, fall {v['fall']}" for k, v in out["partner"].items()}
    return out


# Planted devices: share a gate that falls to 0, that leaves the levels, and that comes back.
PLANTED = {
    "T1 alone": (0.0018, 0.0, 0.0),
    "falls at 0.013": (0.013, 0.0, 0.0),
    "leaves at 0.013": (0.0018, 0.011, 0.0),
    "leaves at 0.024, comes back at 0.17": (0.0018, 0.024, 0.17),
    "leaves at 0.005": (0.0018, 0.005, 0.0),
    "falls and leaves at 0.006": (0.006, 0.006, 0.0),
}


def planned(item: tuple[str, float, float, tuple[int, ...]]) -> str:
    """Verdicts on one state of the partner in one simulated job, with the reading of the third level and the scatter
    between circuits given."""
    name, third, scatter, seed = item
    fall, leave, back = PLANTED[name]
    draws, kept = np.random.default_rng(seed), int(SHOTS * KEPT)
    gate = np.array([[1, fall, 0], [0, 1 - fall - leave, back], [0, leave, 1 - back]])
    read = np.array([0.006, 0.97, third])
    turned = read[[1, 0, 2]]

    def shares(level: int, gates: int, reading: str) -> list[float]:
        law = np.linalg.matrix_power(gate, gates)[:, level] @ (read if reading == "as-is" else turned)
        level_ = np.clip(law + draws.normal(0, scatter, COPIES), 0, 1)
        return [float(v) for v in draws.binomial(kept, level_) / kept]

    moved = 0.2 * read[1] + 0.8 * third  # as the job of 2026-12-27 moved 0.78 of level 1
    leaves = ("a", "b", "c")
    ones = {f"start{n}-{r}": shares(n, 0, r) for n in (0, 1) for r in READINGS}
    ones["start2-as-is"] = [float(v) for v in draws.binomial(kept, moved, COPIES) / kept]
    for leaf, state, reading in itertools.product(leaves, (0, 1), READINGS):
        ones |= {f"{leaf}-t{state}-n{n}-{reading}": shares(1, n, reading) for n in GATES}
        ones[f"{leaf}-t{state}-pulsed-{reading}"] = shares(1, SIDE, reading)
        ones[f"{leaf}-t1-zero-{reading}"] = shares(0, SIDE, reading)
    outcome = assess(ones, leaves, kept)["outcome"]
    return outcome if isinstance(outcome, str) else str(outcome["in 1"])


def plan() -> dict[str, Any]:
    seed = qrng_seeds.resolve(PLAN_SEED)[0]
    settings = list(itertools.product(PLANTED, (0.92, 0.6), (0.004, 0.015)))
    items = [(*row, (seed, n, trial)) for n, row in enumerate(settings) for trial in range(TRIALS)]
    outcomes = parallel.ordered_map(planned, items)
    rates = {}
    for n, (name, third, scatter) in enumerate(settings):
        found = collections.Counter(outcomes[n * TRIALS : (n + 1) * TRIALS])
        rates[f"{name}; the third level reads 1 in {third}; scatter {scatter}"] = {
            k: round(v / TRIALS, 3) for k, v in sorted(found.items())
        }
    return {
        "schema": "iqm-gate-loss-plan-v1",
        "seed_source": qrng_seeds.seed_record("scripts/iqm_gate_loss_case.py", "PLAN_SEED", CASE, PLAN_SEED),
        "trials": TRIALS,
        "kept": KEPT,
        "rates": rates,
    }


def bits_before_gates(circuit: dict[str, Any], patch: tuple[str, ...]) -> list[tuple[int, int]]:
    """Bits of the center and of its partner before each CZ gate of a circuit on basis states."""
    state = {q: np.array([1, 0], dtype=complex) for q in patch}
    out = []
    for step in circuit["instructions"]:
        if step["name"] == "prx":
            angle, phase = step["args"]["angle"], step["args"]["phase"]
            c, s = math.cos(angle / 2), -1j * math.sin(angle / 2)
            turn = np.array([[c, s * np.exp(-1j * phase)], [s * np.exp(1j * phase), c]])
            state[step["locus"][0]] = turn @ state[step["locus"][0]]
        elif step["name"] == "cz":
            partner = next(q for q in step["locus"] if q != patch[CENTER])
            ones = [float(abs(state[q][1]) ** 2) for q in (patch[CENTER], partner)]
            if any(min(v, 1 - v) > 1e-3 for v in ones):
                raise ValueError("a qubit is in no basis state before a CZ gate")
            out.append((round(ones[0]), round(ones[1])))
    return out


def seen() -> dict[str, Any]:
    """The regularity in the retained coupler check that led to this case: a line for the wrong share of QB8 in the 32
    circuits on basis states, in the number of CZ gates by the state of QB8 and of its partner before the gate."""
    patch, rows, wrong = star.source_patch(), [], []
    for name in CHECKS:
        run = iqm_records.read_run(ROOT / "results/iqm/runs" / name)
        for row, measured in zip(run.row["circuits"], run.completed_measurements(), strict=True):
            if "-zz-" not in Path(row["file"]).stem:
                continue
            circuit = json.loads((ROOT / "results/iqm/runs" / name / row["file"]).read_text(encoding="utf-8"))
            bit = link_check.ideal_bits(circuit, patch)[CENTER]
            count = collections.Counter(bits_before_gates(circuit, patch))
            rows.append([count[1, 0], count[1, 1], count[0, 1], count[0, 0], bit, 1])
            wrong.append(float((np.asarray(measured["m"])[:, CENTER] != bit).mean()))
    x, y = np.array(rows, dtype=float), np.array(wrong)
    fitted = np.linalg.lstsq(x, y, rcond=None)[0]
    rest = y - x @ fitted
    freedom = len(y) - x.shape[1]
    error = np.sqrt(np.diag(np.linalg.inv(x.T @ x)) * (rest @ rest) / freedom)
    names = ("QB8 in 1, partner in 0", "both in 1", "QB8 in 0, partner in 1", "both in 0", "QB8 ends in 1", "constant")
    return {
        "schema": "iqm-gate-loss-seen-v1",
        "runs": list(CHECKS),
        "circuits": len(y),
        "share_of_the_variance": round(float(1 - (rest @ rest) / ((y - y.mean()) ** 2).sum()), 2),
        "wrong_share_per_gate": {
            n: [round(float(a), 4), round(float(e), 4)] for n, a, e in zip(names, fitted, error, strict=True)
        },
    }


def build_from(calibration_dir: Path) -> tuple[dict[str, str], dict[str, Any]]:
    calibration = iqm_sim.Calibration.from_directory(calibration_dir)
    patch = star.source_patch()
    linearity, _ = base.parallel_train_linearity()
    if frozenset(patch) not in {frozenset(row["patch"]) for row in base.rank_stars(calibration, linearity)}:
        raise ValueError("the first star is not among the usable stars of this calibration set")
    architecture = json.loads((calibration_dir / "dynamic-quantum-architecture.json").read_text(encoding="utf-8"))
    loci = [q for i in architecture["gates"]["prx_12"]["implementations"].values() for q in i["loci"]]
    if [patch[CENTER]] not in loci:
        raise ValueError(f"{patch[CENTER]} has no prx_12 in this calibration set")
    faults = readout_faults(calibration_dir, patch[CENTER])
    if faults:
        raise ValueError("; ".join(faults))
    price = float(base.sizing.load_inputs()["price_garnet"])
    rows = circuits(patch, qrng_seeds.resolve(SEED)[0])
    sized = base.size_job([level2.as_priced(c) for c in rows], SHOTS)["adopted"]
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
        "expected": {
            "partner in 1": "leak present",
            "either partner": "falls_to_0 and leaves together at least 0.008 a gate",
        },
        "seed_source": qrng_seeds.seed_record("scripts/iqm_gate_loss_case.py", "SEED", CASE, SEED),
        "decision": {
            "leak": LEAK,
            "decay": DECAY,
            "sigmas": SIGMAS,
            "least_contrast_of_the_readout_in_the_job": CONTRAST,
            "least_contrast_of_the_readout_in_the_set": READ_CONTRAST,
            "greatest_leakage_in_the_set": LEAKAGE,
            "least_ones_after_the_swap_of_levels_1_and_2": THIRD,
        },
        "seen": seen(),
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
    patch = star.source_patch()
    ones: dict[str, list[float]] = {}
    kept = []
    for row, measured in sorted(
        zip(run.row["circuits"], run.completed_measurements(), strict=True), key=lambda pair: str(pair[0]["file"])
    ):
        read = np.asarray(measured["m"])
        if read.ndim != 2 or read.shape[1] != len(patch) or not np.isin(read, (0, 1)).all():
            raise iqm_records.RecordError(f"{row['file']}: not four bits per shot")
        ones.setdefault(Path(row["file"]).stem[: -len("-c0")], []).append(float(read[:, CENTER].mean()))
        kept.append(len(read))
    if {len(v) for v in ones.values()} != {COPIES}:
        raise iqm_records.RecordError(f"{directory.name}: a circuit lacks a copy")
    return {
        "schema": "iqm-gate-loss-analysis-v1",
        "run": directory.name,
        "billed_seconds": run.billed_seconds,
        "least_shots_kept": min(kept),
        **assess(ones, tuple(patch[n] for n in model.LEAVES), min(kept)),
        "ones": {k: [round(v, 4) for v in row] for k, row in sorted(ones.items())},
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
    for name in ("plan", "seen"):
        sub.add_parser(name).add_argument("--out", type=Path)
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
    made = (
        {"plan": plan, "seen": seen}[args.command]()
        if args.command != "analyze"
        else analyze(args.run_dir, args.case_dir)
    )
    text = json.dumps(made, indent=1) + "\n"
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
