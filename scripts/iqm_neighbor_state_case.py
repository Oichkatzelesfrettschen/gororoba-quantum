"""IQM Garnet case: does the state of QB13 change how often QB8 reads wrong, and in the gates or in the readout?

In the coupler check of 2026-12-25 circuits that should read alike scatter by 0.03 to 0.05 on QB8. Read again, twelve
pairs of Z-basis circuits agree in all but the outcome of the leaves, and QB8 reads wrong more often when QB13 ends in
1: by 0.054 +- 0.010, in 11 of 12 pairs. It is the largest of twelve such effects and was found by looking (seen). The
four readout patterns of that check give QB13 and QB8 the same bit, so they cannot tell crosstalk of the readout from
an error of the gates.

The job holds, in two blocks with their own random order:

read    all 16 patterns of the four qubits, one pulse for each 1
trains  four trains of CZ gates in the Z basis, each with QB8 ending in 0 and in 1, in two draws of the Pauli frame and
        of the other leaves; the two circuits of a pair differ in the final bit of QB13 alone

assess compares QB8 between the circuits of each pair. The two copies of a circuit give the part of the scatter that
changes with time.

Usage: "$PYTHON" scripts/iqm_neighbor_state_case.py build DIR (--calibration SRC | --live)
       "$PYTHON" scripts/iqm_neighbor_state_case.py check DIR
       "$PYTHON" scripts/iqm_neighbor_state_case.py (plan | seen) [--out FILE]
       "$PYTHON" scripts/iqm_neighbor_state_case.py analyze RUN_DIR [--case-dir DIR] [--out FILE [--replay]]
"""

from __future__ import annotations

import argparse
import collections
import itertools
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_a5_pulse_model as model  # noqa: E402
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
CASE = "qb8-neighbor-state-garnet"
CASE_DIR = ROOT / "results/iqm/cases" / CASE
JOB = "neighbor"
NEIGHBOR, CENTER = 0, model.CENTER  # QB13 and QB8 in the patch QB13, QB3, QB8, QB9
SHOTS = 4000
KEPT = 0.6  # share that the zeros herald keeps
MAX_CREDITS = 6.0
OVERRUN = 1.5
COPIES, FRAMES = 2, 2
TRAINS = {
    "link0-2": link_check.train(0, 2),
    "link1-2": link_check.train(1, 2),
    "link3-16": link_check.train(3, 16),
    "star-2": list(model.LEAVES) * 2,
}
EFFECT = 0.02  # least difference of the wrong share that the verdicts speak of
SIGMAS = 3.5  # standard errors; with 7 and 15 degrees of freedom a chance of 0.005 and 0.0016 on one side
READ_CONTRAST = 0.92  # least 1 - e01 - e10 of QB8 and QB13 in the calibration set
LEAKAGE = 0.05  # greatest leakage of their readout in the calibration set
CONTRAST = 0.85  # least contrast of QB8 in the readout circuits of the job
DRAW = "qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json"
SEED, PLAN_SEED = f"{DRAW}#906", f"{DRAW}#907"
TRIALS = 1000
CHECKS = (
    "2026-12-25T183454Z-garnet-a5-kernel-link-check-garnet-check-a",
    "2026-12-25T183907Z-garnet-a5-kernel-link-check-garnet-check-b",
)
QUESTION = (
    "Does QB8 of the first Garnet star read wrong more often when its neighbor QB13 ends in 1, and does that arise in "
    "the gates or in the readout?"
)


def circuits(patch: tuple[str, ...], seed: int) -> list[dict[str, Any]]:
    """Names: read-PATTERN-cN and TRAIN-b(bit of QB8)-f(draw)-n(bit of QB13)-cN."""
    draws = np.random.default_rng(seed)
    rows = []
    for bits in itertools.product((0, 1), repeat=len(patch)):
        steps = [star.prx(q, 1.0, 0.0) for q, bit in zip(patch, bits, strict=True) if bit]
        rows.append(("read-" + "".join(map(str, bits)), [*steps, star.measure(patch)], bits))
    for (name, order), bit, frame in itertools.product(TRAINS.items(), (0, 1), range(FRAMES)):
        flips = draws.integers(2, size=len(patch))
        own = int(draws.integers(2**31))
        for neighbor in (0, 1):
            flips[CENTER], flips[NEIGHBOR] = bit, neighbor
            made = link_check.probe(patch, order, "zz", flips, 0, np.random.default_rng(own))
            rows.append((f"{name}-b{bit}-f{frame}-n{neighbor}", made["instructions"], tuple(int(v) for v in flips)))
    for name, steps, bits in rows:
        if link_check.ideal_bits({"name": name, "instructions": steps}, patch) != list(bits):
            raise ValueError(f"{name}: the noiseless outcome is not the planned one")
    if len(rows) * COPIES > base.MAX_CIRCUITS:
        raise ValueError(f"{len(rows) * COPIES} circuits, more than {base.MAX_CIRCUITS}")
    return [
        {"name": f"{rows[n][0]}-c{copy}", "instructions": rows[n][1]}
        for copy in range(COPIES)
        for n in draws.permutation(len(rows))
    ]


def readout_faults(calibration_dir: Path, patch: tuple[str, ...]) -> list[str]:
    """What makes the readout of QB8 or QB13 in a calibration set worse than the plan allows."""
    metrics = json.loads((calibration_dir / "metrics.json").read_text(encoding="utf-8"))
    values = {o["dut_field"]: float(o["value"]) for o in metrics["observations"]}
    out = []
    for qubit in (patch[NEIGHBOR], patch[CENTER]):
        head = f"metrics.ssro.measure.constant.{qubit}"
        contrast = 1 - values[f"{head}.error_0_to_1"] - values[f"{head}.error_1_to_0"]
        leakage = values[f"metrics.rrc.measure.constant.{qubit}.leakage"]
        if contrast < READ_CONTRAST:
            out.append(f"{qubit}: contrast {contrast:.3f} of the readout, below {READ_CONTRAST}")
        if leakage > LEAKAGE:
            out.append(f"{qubit}: leakage {leakage:.3f} of the readout, above {LEAKAGE}")
    return out


def compared(wrong: Array) -> tuple[float, float]:
    """Mean difference between QB13 in 1 and in 0, and its standard error from the scatter of the pairs. wrong is by
    pair, bit of QB13 and copy."""
    gaps = wrong.mean(2)[:, 1] - wrong.mean(2)[:, 0]
    return float(gaps.mean()), float(gaps.std(ddof=1) / len(gaps) ** 0.5)


def state_of(gap: float, error: float) -> str:
    if gap - SIGMAS * error > 0 and gap >= EFFECT:
        return "present"
    return "absent" if abs(gap) + SIGMAS * error < EFFECT else "undecided"


def verdict(trains: str, read: str) -> str:
    if trains == "present":
        return {"present": "in the readout at least", "absent": "in the gates"}.get(read, "present, place undecided")
    return "no effect of this size" if trains == read == "absent" else "undecided"


def assess(trains: Array, read: Array, shot: float) -> dict[str, Any]:
    """Wrong shares of QB8 by pair, bit of QB13 and copy; shot is the mean variance that the shots give."""
    found = {"trains": compared(trains), "read": compared(read)}
    states = {k: state_of(*v) for k, v in found.items()}
    copies = trains - trains.mean((0, 1))  # a step between the blocks is no scatter
    circuits_ = trains.shape[0] * trains.shape[1]
    within = float(((copies[..., 0] - copies[..., 1]) ** 2).sum() / 2 / (circuits_ - 1))
    return {
        "outcome": verdict(states["trains"], states["read"]),
        "states": states,
        "wrong_share_at_1_less_at_0": {k: [round(x, 4) for x in v] for k, v in found.items()},
        "scatter_between_copies_beyond_the_shots": round(max(within - shot, 0.0) ** 0.5, 4),
    }


def planned(item: tuple[float, float, float, float, tuple[int, ...]]) -> str:
    """Outcome of one simulated job with the given effects in trains and readout, scatter of the effect between pairs,
    and scatter between copies, a fifth of it in the readout circuits, whose copies agreed to 0.002 on 2026-12-25."""
    trains, read, pairs, copies, seed = item
    draws = np.random.default_rng(seed)
    out = []
    kept = int(SHOTS * KEPT)
    for effect, level, spread, count, share in (
        (trains, 0.2, pairs, len(TRAINS) * 2 * FRAMES, 1.0),
        (read, 0.03, 0.1 * read, 2 ** len(model.LEAVES), 0.2),
    ):
        base_level = level + draws.normal(0, pairs if level > 0.1 else 0.003, (count, 1, 1))
        gap = np.stack([np.zeros(count), draws.normal(effect, spread, count)], 1)[..., None]
        shares = np.clip(base_level + gap + draws.normal(0, copies * share, (count, 2, COPIES)), 0.001, 0.999)
        out.append(draws.binomial(kept, shares) / kept)
    shot = float((out[0] * (1 - out[0])).mean() / kept)
    return str(assess(out[0], out[1], shot)["outcome"])


def plan() -> dict[str, Any]:
    seed = qrng_seeds.resolve(PLAN_SEED)[0]
    settings = [
        (trains, read, pairs, copies)
        for trains, read in ((0.0, 0.0), (0.05, 0.0), (0.05, 0.05), (0.03, 0.0), (0.05, 0.015))
        for pairs in (0.015, 0.035)
        for copies in (0.002, 0.015)
    ]
    items = [(*row, (seed, n, trial)) for n, row in enumerate(settings) for trial in range(TRIALS)]
    outcomes = parallel.ordered_map(planned, items)
    rates = {}
    for n, (trains, read, pairs, copies) in enumerate(settings):
        found = collections.Counter(outcomes[n * TRIALS : (n + 1) * TRIALS])
        name = f"effect {trains} in trains, {read} in readout; scatter {pairs} of pairs, {copies} of copies"
        rates[name] = {k: round(v / TRIALS, 3) for k, v in sorted(found.items())}
    return {
        "schema": "iqm-neighbor-state-plan-v1",
        "seed_source": qrng_seeds.seed_record("scripts/iqm_neighbor_state_case.py", "PLAN_SEED", CASE, PLAN_SEED),
        "trials": TRIALS,
        "kept": KEPT,
        "rates": rates,
    }


def seen() -> dict[str, Any]:
    """The effects in the retained coupler check that led to this case: for every ordered pair of qubits, the wrong
    share of the first where the second ends in 1 less that where it ends in 0, over pairs of Z-basis circuits of the
    two jobs with the same train and the same bit of the first."""
    patch = star.source_patch()
    cells: dict[tuple[str, int, int], list[tuple[list[int], Array]]] = {}
    for name in CHECKS:
        run = iqm_records.read_run(ROOT / "results/iqm/runs" / name)
        for row, measured in zip(run.row["circuits"], run.completed_measurements(), strict=True):
            stem = Path(row["file"]).stem
            if "-zz-" not in stem:
                continue
            circuit = json.loads((ROOT / "results/iqm/runs" / name / row["file"]).read_text(encoding="utf-8"))
            bits = link_check.ideal_bits(circuit, patch)
            wrong = np.abs(np.asarray(measured["m"], dtype=float) - np.array(bits)).mean(0)
            for n, bit in enumerate(bits):
                cells.setdefault((stem.rsplit("-", 1)[0], n, bit), []).append((bits, wrong))
    out = {}
    for n, other in itertools.permutations(range(len(patch)), 2):
        gaps = []
        for (_, qubit, _), pair in cells.items():
            if qubit == n and len(pair) == 2 and pair[0][0][other] != pair[1][0][other]:
                low, high = sorted(pair, key=lambda item: item[0][other])
                gaps.append(high[1][n] - low[1][n])
        gap = np.array(gaps)
        out[f"{patch[n]} with {patch[other]}"] = {
            "pairs": len(gap),
            "mean": round(float(gap.mean()), 4),
            "error": round(float(gap.std(ddof=1) / len(gap) ** 0.5), 4),
            "above_0": int((gap > 0).sum()),
        }
    return {"schema": "iqm-neighbor-state-seen-v1", "runs": list(CHECKS), "effects": out}


def build_from(calibration_dir: Path) -> tuple[dict[str, str], dict[str, Any]]:
    calibration = iqm_sim.Calibration.from_directory(calibration_dir)
    patch = star.source_patch()
    linearity, _ = base.parallel_train_linearity()
    if frozenset(patch) not in {frozenset(row["patch"]) for row in base.rank_stars(calibration, linearity)}:
        raise ValueError("the first star is not among the usable stars of this calibration set")
    faults = readout_faults(calibration_dir, patch)
    if faults:
        raise ValueError("; ".join(faults))
    price = float(base.sizing.load_inputs()["price_garnet"])
    rows = circuits(patch, qrng_seeds.resolve(SEED)[0])
    sized = base.size_job(rows, SHOTS)["adopted"]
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
        "expected_outcome": "in the gates",
        "seed_source": qrng_seeds.seed_record("scripts/iqm_neighbor_state_case.py", "SEED", CASE, SEED),
        "decision": {
            "effect": EFFECT,
            "sigmas": SIGMAS,
            "least_contrast_of_the_readout_in_the_job": CONTRAST,
            "least_contrast_of_the_readout_in_the_set": READ_CONTRAST,
            "greatest_leakage_in_the_set": LEAKAGE,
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
    patch = star.source_patch()
    shares: dict[str, tuple[float, int, int]] = {}
    for row, measured in zip(run.row["circuits"], run.completed_measurements(), strict=True):
        circuit = json.loads((directory / row["file"]).read_text(encoding="utf-8"))
        bits = link_check.ideal_bits(circuit, patch)
        read = np.asarray(measured["m"])
        if read.ndim != 2 or read.shape[1] != len(patch) or not np.isin(read, (0, 1)).all():
            raise iqm_records.RecordError(f"{row['file']}: not four bits per shot")
        shares[circuit["name"]] = (float((read[:, CENTER] != bits[CENTER]).mean()), len(read), bits[CENTER])
    trains = np.array(
        [
            [[shares[f"{t}-b{b}-f{f}-n{n}-c{c}"][0] for c in range(COPIES)] for n in (0, 1)]
            for t, b, f in itertools.product(TRAINS, (0, 1), range(FRAMES))
        ]
    )
    rest = list(itertools.product((0, 1), repeat=len(patch) - 1))  # the bits after that of QB13
    read_ = np.array(
        [
            [[shares[f"read-{n}{''.join(map(str, bits))}-c{c}"][0] for c in range(COPIES)] for n in (0, 1)]
            for bits in rest
        ]
    )
    shot = float(np.mean([w * (1 - w) / k for name, (w, k, _) in shares.items() if not name.startswith("read")]))
    errors = [
        np.mean([w for name, (w, _, b) in shares.items() if name.startswith("read") and b == bit]) for bit in (0, 1)
    ]
    contrast = float(1 - sum(errors))
    out = assess(trains, read_, shot)
    if contrast < CONTRAST:
        out["outcome"] = "void: the readout of the job is too poor"
    return {
        "schema": "iqm-neighbor-state-analysis-v1",
        "run": directory.name,
        "billed_seconds": run.billed_seconds,
        "contrast_of_the_readout": round(contrast, 4),
        "least_shots_kept": min(k for _, k, _ in shares.values()),
        **out,
        "wrong_shares": {name: round(w, 4) for name, (w, _, _) in sorted(shares.items())},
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
