"""IQM Garnet case of the A_5 kernel circuits in random Pauli frames, on two stars (docs/design/pauli-frame-spread.md).

Four jobs, two per star in the order first, second, second, first. A job holds, for each of the eight selector circuits
of the operands s124 and s808, two copies as compiled and ten random frames, in two blocks shuffled on their own. The
compiled circuits are those of the replicate, moved qubit for qubit onto the second star as in the case of 2026-12-24.
Every noiseless circuit reads the exact selector difference of its operand before the case is written.

analyze applies pauli_frame_plan.verdict to the four runs: per star and operand the reading of the pooled copies, the
mean over the 20 frames, and one of quiet, frame-dependent, unresolved, shared and hidden. Copies that disagree beyond
the dispersion decision.PHI at level 0.001 void the star.

Usage: "$PYTHON" scripts/iqm_kernel_frames.py build DIR (--calibration SRC | --live)
       "$PYTHON" scripts/iqm_kernel_frames.py check DIR
       "$PYTHON" scripts/iqm_kernel_frames.py analyze RUN_DIR RUN_DIR RUN_DIR RUN_DIR [--case-dir DIR] [--out FILE]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import chi2

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_complex_kernel_case as base  # noqa: E402
import iqm_complex_kernel_star as star  # noqa: E402
import iqm_sim  # noqa: E402
import pauli_frame_plan as plan  # noqa: E402
import pauli_frames as frames  # noqa: E402
from iqm_jobs import CASE_SCHEMA, ceiling_credits, ceiling_seconds, dump  # noqa: E402
from iqm_platform import sha256  # noqa: E402

import a5_complex_kernel_decision as decision  # noqa: E402
import iqm_records  # noqa: E402
import qrng_seeds  # noqa: E402

CASE = "a5-kernel-frames-garnet"
CASE_DIR = ROOT / "results/iqm/cases" / CASE
SECOND_CASE = ROOT / "results/iqm/cases/a5-complex-kernel-garnet-star"
SEED_FILE = "docs/evidence/anu_qrng/draw-2026-12-23T170048Z.json"
JOBS = {"first-a": ("first", 41), "second-a": ("second", 42), "second-b": ("second", 43), "first-b": ("first", 44)}
OPERANDS = tuple(plan.EXACT)
KINDS, SIGNS = ("cplx", "real"), ("minus", "plus")
BLOCKS = 2
SHOTS = 5000
MAX_CREDITS = 6.5  # four ceilings stay within the balance of 27 credits
OVERRUN = 1.5  # of the modeled runtime; 2.3 times the 5.17 s that a job of this size took on 2026-12-24
VOID = 0.001
QUESTION = (
    "On two Garnet stars, does the bias of the kernel readings s124 and s808 belong to the compiled circuit or to "
    "every Pauli frame of it?"
)


def seed_ref(index: int) -> str:
    return f"qrng:{SEED_FILE}#{index}"


def seed_refs() -> list[str]:
    return [seed_ref(index) for _, index in JOBS.values()]


def patches() -> dict[str, tuple[str, ...]]:
    second = json.loads((SECOND_CASE / "prediction.json").read_text(encoding="utf-8"))["patch"]
    return {"first": star.source_patch(), "second": tuple(second)}


def checked(circuit: dict[str, Any], operand: str, patch: tuple[str, ...]) -> float:
    """Selector-zero probability of the noiseless circuit."""
    block = base.block_of(base.operand_named(operand))
    return float(base.selector_zero(star.noiseless_law(star.on_patch(circuit, patch)), block.d))


def rounded(steps: frames.Instructions) -> frames.Instructions:
    """Angles to ten decimals, as in the retained cases, so every host writes the same bytes."""
    return [{**s, "args": {k: round(v, 10) for k, v in s["args"].items()}} if s["name"] == "prx" else s for s in steps]


def job_circuits(patch: tuple[str, ...], seed: int) -> list[dict[str, Any]]:
    """The circuits of one job in order: two shuffled blocks of one copy and five frames of each selector circuit."""
    draws, out = np.random.default_rng(seed), []
    keys = [(o, k, s) for o in OPERANDS for k in KINDS for s in SIGNS]
    source = {key: star.source_circuit(key[0], key[1], key[2] == "plus", patch)["instructions"] for key in keys}
    exact = {(o, k): base.ideal_difference(base.block_of(base.operand_named(o)), k) for o in OPERANDS for k in KINDS}
    for block in range(BLOCKS):
        rows = []
        for number in range(plan.FRAMES // BLOCKS + 1):
            label = f"c{block}" if number == 0 else f"f{block * (plan.FRAMES // BLOCKS) + number - 1:02d}"
            zero = {}
            for key in keys:
                steps = source[key] if number == 0 else rounded(frames.frame(source[key], patch, draws))
                circuit = {"name": "-".join((*key, label)), "instructions": steps}
                zero[key] = checked(circuit, key[0], patch)
                rows.append(circuit)
            for (operand, kind), ideal in exact.items():
                found = zero[(operand, kind, "plus")] - zero[(operand, kind, "minus")]
                if abs(found - ideal) > 1e-8:
                    raise ValueError(f"{operand}-{kind}-{label}: the noiseless circuits read {found}, not {ideal}")
        out += [rows[n] for n in draws.permutation(len(rows))]
    return out


def build_from(calibration_dir: Path) -> tuple[dict[str, str], dict[str, Any]]:
    calibration = iqm_sim.Calibration.from_directory(calibration_dir)
    linearity, _ = base.parallel_train_linearity()
    usable = {frozenset(row["patch"]) for row in base.rank_stars(calibration, linearity)}
    stars, files, jobs, orders = patches(), dict[str, str](), [], {}
    price = float(base.sizing.load_inputs()["price_garnet"])
    for name, (which, index) in JOBS.items():
        if frozenset(stars[which]) not in usable:
            raise ValueError(f"the {which} star is not among the usable stars of this calibration set")
        seed = qrng_seeds.resolve(seed_ref(index))[0]
        circuits = job_circuits(stars[which], seed)
        sized = base.size_job(circuits, SHOTS)["adopted"]
        runtime, expected = sized["expected_runtime_seconds"], round(sized["expected_execution_seconds"], 3)
        if ceiling_credits(expected, price) > MAX_CREDITS:
            raise ValueError(f"{name}: the expected runtime prices above {MAX_CREDITS} credits")
        if OVERRUN * runtime > ceiling_seconds(MAX_CREDITS, price) - base.CANCEL_MARGIN:
            raise ValueError(f"{name}: an overrun of {OVERRUN} times {runtime:.2f} s reaches the cancel threshold")
        listed = []
        for circuit in circuits:
            file = f"circuits/{name}/{circuit['name']}.json"
            files[file] = dump(circuit)
            listed.append({"file": file, "sha256": sha256(files[file].encode())})
        orders[name] = {"star": which, "seed": seed, "expected_runtime": round(runtime, 3)}
        jobs.append(
            {
                "job": name,
                "circuits": listed,
                "shots": SHOTS,
                "options": {**base.OPTIONS, "calibration_set_id": {"garnet": calibration.set_id}},
                "expected_seconds": expected,
                "max_credits": {"garnet": MAX_CREDITS, "garnet:mock": 0.0},
            }
        )
    prediction = {
        "calibration_set": calibration.set_id,
        "stars": {k: list(v) for k, v in stars.items()},
        "circuits_from": {
            "case": star.SOURCE.relative_to(ROOT).as_posix(),
            "cases_sha256": sha256((star.SOURCE / "cases.json").read_bytes()),
        },
        "jobs": orders,
        "seed_source": qrng_seeds.seed_record("scripts/iqm_kernel_frames.py", "JOBS", CASE, seed_refs()),
        "decision": {
            "exact": plan.EXACT,
            "displaced_standard_errors": plan.DISPLACED,
            "smallest_displacement": plan.SMALLEST,
            "spread_level": 0.005,
            "phi": decision.PHI,
            "void_level": VOID,
            "expected_offset_s124_first_star": [0.3, 0.9],
            "expected_spread": [0.3, 0.5],
        },
        "cost": {"adopted": {"max_credits_per_job": MAX_CREDITS, "max_credits": MAX_CREDITS * len(JOBS)}},
    }
    files["prediction.json"] = dump(prediction)
    files["cases.json"] = dump(
        {
            "schema": CASE_SCHEMA,
            "case": CASE,
            "prediction_sha256": sha256(files["prediction.json"].encode()),
            "question": QUESTION,
            "qcs": base.QCS,
            "jobs": jobs,
        }
    )
    return files, prediction


Table = dict[tuple[str, str, str, str], tuple[int, int]]


def zeros_of(run: iqm_records.Run) -> Table:
    """(selector zeros, kept shots) per (operand, kind, sign, copy or frame)."""
    out: Table = {}
    for row, circuit in zip(run.row["circuits"], run.completed_measurements(), strict=True):
        operand, kind, sign, label = Path(row["file"]).stem.split("-")
        shots = np.asarray(circuit["m"])
        width = base.block_of(base.operand_named(operand)).d + 1
        if shots.ndim != 2 or shots.shape[1] != width or not np.isin(shots, (0, 1)).all():
            raise iqm_records.RecordError(f"{row['file']}: the shots are not {width} bits of 0 or 1")
        out[(operand, kind, sign, label)] = (int((shots[:, -1] == 0).sum()), len(shots))
    return out


def judge(tables: list[Table]) -> dict[str, Any]:
    """Verdict per operand from the jobs of one star."""
    out: dict[str, Any] = {}
    for operand, exact in plan.EXACT.items():
        keys = [(k, s) for k in KINDS for s in SIGNS]

        def rows(letter: str, name: str = operand, columns: list[tuple[str, str]] = keys) -> Any:
            labels = [sorted({k[3] for k in t if k[3][0] == letter}) for t in tables]
            return np.array(
                [[t[(name, *c, n)] for c in columns] for t, names in zip(tables, labels, strict=True) for n in names],
                dtype=float,
            )

        copies, framed = rows("c"), rows("f")
        p, kept = copies[..., 0] / copies[..., 1], copies[..., 1]
        pooled = copies[..., 0].sum(0) / kept.sum(0)
        total = float((kept * (p - pooled) ** 2 / (pooled * (1 - pooled))).sum())
        freedom = (len(copies) - 1) * len(keys)
        shots = float(len(copies) * 4 / (1 / copies[..., 1]).sum())
        shots_framed = float(len(framed) * 4 / (1 / framed[..., 1]).sum())
        found = plan.verdict(p[None], (framed[..., 0] / framed[..., 1])[None], shots, exact, shots_framed)
        cells = [c for c in ("quiet", "frame_dependent", "unresolved", "shared", "hidden") if found[c][0]]
        void = bool(chi2.sf(total / decision.PHI, freedom) < VOID)
        numbers = {k: round(float(found[k][0]), 4) for k in ("compiled", "compiled_se", "frames", "frames_se", "sigma")}
        out[operand] = {
            "verdict": "void" if void else cells[0],
            **numbers,
            "spread": bool(found["spread"][0]),
            "copies": {"chi_square": round(total, 2), "freedom": freedom},
            "single_frames": [round(float(v), 3) for v in 8 + 8 * plan.ratio(framed[..., 0] / framed[..., 1]) - exact],
        }
    return out


def analyze_runs(run_dirs: list[Path], case_dir: Path) -> dict[str, Any]:
    prediction = json.loads((case_dir / "prediction.json").read_text(encoding="utf-8"))
    tables: dict[str, list[Table]] = {"first": [], "second": []}
    seen: dict[str, Any] = {}
    for directory in run_dirs:
        run = iqm_records.read_run(directory)
        name = run.submission["job"]
        if run.submission["qc"] != "garnet" or name in seen or run.results["status"] != "completed":
            raise iqm_records.RecordError(f"{directory.name}: not one completed Garnet run of an unread job")
        for file in ("cases.json", "prediction.json"):
            if (directory / file).read_bytes() != (case_dir / file).read_bytes():
                raise iqm_records.RecordError(f"{directory.name}/{file} differs from the case")
        compiled = run.job["compilation"]["calibration_set_id"]
        if compiled != prediction["calibration_set"]:
            raise iqm_records.RecordError(f"{directory.name}: compiled against another calibration set, {compiled}")
        seen[name] = {"run": directory.name, "job_id": run.submission["job_id"], "billed_seconds": run.billed_seconds}
        tables[JOBS[name][0]].append(zeros_of(run))
    if set(seen) != set(JOBS):
        raise iqm_records.RecordError(f"the four jobs are needed, found {sorted(seen)}")
    return {"schema": "iqm-kernel-frames-analysis-v1", "runs": seen, "stars": {k: judge(t) for k, t in tables.items()}}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    build = sub.add_parser("build")
    build.add_argument("directory", type=Path)
    group = build.add_mutually_exclusive_group(required=True)
    group.add_argument("--calibration", type=Path)
    group.add_argument("--live", action="store_true")
    sub.add_parser("check").add_argument("directory", type=Path)
    analyze = sub.add_parser("analyze")
    analyze.add_argument("run_dirs", type=Path, nargs=4)
    analyze.add_argument("--case-dir", type=Path, default=CASE_DIR)
    analyze.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.command == "build":
        base.write(args.directory, args.calibration, args.live, build_from)
    elif args.command == "check":
        base.check(args.directory, build_from)
    else:
        text = json.dumps(analyze_runs(args.run_dirs, args.case_dir), indent=1, sort_keys=True) + "\n"
        if args.out:
            args.out.write_text(text, encoding="utf-8")
        else:
            sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
