"""IQM Garnet case of the A_5 kernel circuits in random Pauli frames, on two stars (docs/design/pauli-frame-spread.md).

Four jobs, two per star in the order first, second, second, first. A job holds, for each of the eight selector circuits
of the operands s124 and s808, two copies as compiled and ten random
frames, and one frame of s124 a second time, in two blocks shuffled on their own. The
compiled circuits are those of the replicate, moved qubit for qubit onto the second star as in the case of 2026-12-24.
Every noiseless circuit reads the exact selector difference of its operand before the case is written.

analyze applies pauli_frame_plan.verdict to the four runs: per star and operand the reading of the pooled copies, the
mean over the 20 frames, and one of quiet, frame-dependent, unresolved, shared and hidden. Frames are compared within a
job. Copies that disagree beyond the dispersion decision.PHI at level 0.001 void the star.

Usage: "$PYTHON" scripts/iqm_kernel_frames.py build DIR (--calibration SRC | --live)
       "$PYTHON" scripts/iqm_kernel_frames.py check DIR
       "$PYTHON" scripts/iqm_kernel_frames.py analyze RUN_DIR... [--case-dir DIR] [--out FILE]
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import chi2
from scipy.stats import f as fisher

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
import parallel  # noqa: E402
import qrng_seeds  # noqa: E402

CASE = "a5-kernel-frames-garnet"
CASE_DIR = ROOT / "results/iqm/cases" / CASE
SECOND_CASE = ROOT / "results/iqm/cases/a5-complex-kernel-garnet-star"
SEED_FILE = "docs/evidence/anu_qrng/draw-2026-12-23T170048Z.json"
JOBS = {"first-a": ("first", 41), "second-a": ("second", 42), "second-b": ("second", 43), "first-b": ("first", 44)}
OPERANDS = tuple(plan.EXACT)
KINDS, SIGNS = ("cplx", "real"), ("minus", "plus")
BLOCKS = 2
REPEATED = "s124"  # the operand whose frame f00 returns in the second block, as a repeat of one frame
SHOTS = plan.SHOTS["garnet"]
MAX_CREDITS = 6.5  # four ceilings stay within the balance of 27 credits
OVERRUN = 1.5  # of the modeled runtime; 2.3 times the 5.17 s that a job of this size took on 2026-12-24
VOID = 0.001
CELLS = ("unread", "quiet", "frame_dependent", "unresolved", "shared", "hidden")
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
    first: list[dict[str, Any]] = []
    patterns: dict[tuple[str, str, str], Any] = {}
    for block in range(BLOCKS):
        rows = [{"name": c["name"].replace("-f00", "-r00"), "instructions": c["instructions"]} for c in first]
        for number in range(plan.FRAMES // BLOCKS + 1):
            label = f"c{block}" if number == 0 else f"f{block * (plan.FRAMES // BLOCKS) + number - 1:02d}"
            zero = {}
            for key in keys:
                steps = source[key] if number == 0 else rounded(frames.frame(source[key], patch, draws))
                circuit = {"name": "-".join((*key, label)), "instructions": steps}
                zero[key] = checked(circuit, key[0], patch)
                rows.append(circuit)
                if number and patterns.setdefault(key, frames.pulses(steps)) != frames.pulses(steps):
                    raise ValueError(f"{circuit['name']}: another pulse pattern than the first frame")
                if label == "f00" and key[0] == REPEATED:
                    first.append(circuit)
            for (operand, kind), ideal in exact.items():
                found = zero[(operand, kind, "plus")] - zero[(operand, kind, "minus")]
                if abs(found - ideal) > 1e-8:
                    raise ValueError(f"{operand}-{kind}-{label}: the noiseless circuits read {found}, not {ideal}")
        out += [rows[n] for n in draws.permutation(len(rows))]
    return out


def circuits_of(item: tuple[tuple[str, ...], int]) -> list[dict[str, Any]]:
    return job_circuits(*item)


def build_from(calibration_dir: Path) -> tuple[dict[str, str], dict[str, Any]]:
    calibration = iqm_sim.Calibration.from_directory(calibration_dir)
    linearity, _ = base.parallel_train_linearity()
    usable = {frozenset(row["patch"]) for row in base.rank_stars(calibration, linearity)}
    stars, files, jobs, orders = patches(), dict[str, str](), [], {}
    price = float(base.sizing.load_inputs()["price_garnet"])
    items = [(stars[which], qrng_seeds.resolve(seed_ref(index))[0]) for which, index in JOBS.values()]
    built = parallel.ordered_map(circuits_of, items, min_items=2)
    drawn = {name: (seed, rows) for name, (_, seed), rows in zip(JOBS, items, built, strict=True)}
    for name, (which, _) in JOBS.items():
        if frozenset(stars[which]) not in usable:
            raise ValueError(f"the {which} star is not among the usable stars of this calibration set")
        seed, circuits = drawn[name]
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


def disagreement(rows: Any) -> tuple[float, int]:
    """Chi-square of the zeros of equal circuits, (copy, circuit, zeros and shots), against their pooled share, and its
    degrees of freedom. A circuit that reads one value in every shot of every copy tests nothing and adds to neither."""
    p, kept = rows[..., 0] / rows[..., 1], rows[..., 1]
    pooled = rows[..., 0].sum(0) / kept.sum(0)
    varies = (pooled > 0) & (pooled < 1)
    p, kept, pooled = p[:, varies], kept[:, varies], pooled[varies]
    return float((kept * (p - pooled) ** 2 / (pooled * (1 - pooled))).sum()), (len(rows) - 1) * int(varies.sum())


def number(value: Any) -> float | None:
    return round(float(value), 4) if np.isfinite(value) else None


def judge(tables: list[Table]) -> dict[str, Any]:
    """Verdict per operand from the jobs of one star, with the two answers it combines."""
    out: dict[str, Any] = {}
    keys = [(k, s) for k in KINDS for s in SIGNS]
    for operand, exact in plan.EXACT.items():

        def rows(table: Table, letter: str, name: str = operand) -> list[list[tuple[int, int]]]:
            labels = sorted({k[3] for k in table if k[0] == name and k[3][0] == letter})
            return [[table[(name, *c, n)] for c in keys] for n in labels]

        copies = np.array([r for t in tables for r in rows(t, "c")], dtype=float)
        framed = np.array([r for t in tables for r in rows(t, "f")], dtype=float)
        total, freedom = disagreement(copies)
        for table in tables:
            for again in rows(table, "r"):
                value, more = disagreement(np.array([rows(table, "f")[0], again], dtype=float))
                total, freedom = total + value, freedom + more
        if not freedom:
            raise iqm_records.RecordError(f"{operand}: every equal circuit reads one value, so no control exists")
        shots, shots_framed = (float(v[..., 1].size / (1 / v[..., 1]).sum()) for v in (copies, framed))
        # Scatter of equal circuits beyond the assumed noise, such as a drift, widens the noise of both readings.
        stretch = max(1.0, total / freedom / decision.PHI)
        shots, shots_framed = shots / stretch, shots_framed / stretch
        found = plan.verdict(
            (copies[..., 0] / copies[..., 1])[None],
            (framed[..., 0] / framed[..., 1])[None],
            shots,
            exact,
            shots_framed,
            len(tables),
        )
        halves = framed.reshape(len(tables), -1, *framed.shape[1:])
        by_job = 8 + 8 * plan.ratio((halves[..., 0] / halves[..., 1]).mean(1)) - exact
        cells = [c for c in CELLS if found[c][0]]
        void = bool(chi2.sf(total / decision.PHI, freedom) < VOID)
        numbers = {k: number(found[k][0]) for k in ("compiled", "compiled_se", "frames", "frames_se", "sigma")}
        out[operand] = {
            "verdict": "void" if void else cells[0],
            "mean_over_frames_biased": bool(found["mean_biased"][0]),
            "frames_differ": bool(found["spread"][0]),
            **numbers,
            "frames_by_job": [number(v) for v in by_job],
            "equal_circuits": {"chi_square": round(total, 2), "freedom": freedom},
            "repeated_frame": [
                [number(v) for v in 8 + 8 * plan.ratio(pair[..., 0] / pair[..., 1]) - exact]
                for t in tables
                for again in rows(t, "r")
                for pair in [np.array([rows(t, "f")[0], again], dtype=float)]
            ],
            "single_frames": [number(v) for v in 8 + 8 * plan.ratio(framed[..., 0] / framed[..., 1]) - exact],
        }
    return out


def kept_shares(tables: list[Table], shots: int) -> dict[str, float]:
    """Heralded share of the shots, and its variance over the frames of a circuit against that over equal copies.

    The share of a circuit follows the circuit that ran before it, so equal copies set the scale and not shot noise.
    """
    kept, variance = [], {"c": [0.0, 0], "f": [0.0, 0]}
    for table in tables:
        kept.append(np.mean([n for _, n in table.values()]) / shots)
        for letter, found in variance.items():
            for circuit in sorted({k[:3] for k in table}):
                share = np.array([n for k, (_, n) in table.items() if k[:3] == circuit and k[3][0] == letter]) / shots
                found[0] += float(((share - share.mean()) ** 2).sum())
                found[1] += len(share) - 1
    (copies, low), (framed, high) = variance["c"], variance["f"]
    ratio = framed / high / (copies / low) if copies else math.inf
    level = float(fisher.sf(ratio, high, low))
    return {"mean": round(float(np.mean(kept)), 4), "frames_to_copies": round(ratio, 2), "level": round(level, 4)}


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
    stars: dict[str, dict[str, Any]] = {}
    for name, found in tables.items():
        if found:
            whole = len(found) == sum(which == name for which, _ in JOBS.values())
            stars[name] = {"operands": judge(found)} if whole else {"incomplete": "one job of two, no verdict"}
            stars[name]["kept"] = kept_shares(found, SHOTS)
        else:
            stars[name] = {"incomplete": "no job of two, no verdict"}
    return {"schema": "iqm-kernel-frames-analysis-v1", "runs": seen, "stars": stars}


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
    analyze.add_argument("run_dirs", type=Path, nargs="+")
    analyze.add_argument("--case-dir", type=Path, default=CASE_DIR)
    analyze.add_argument("--out", type=Path)
    analyze.add_argument("--replay", action="store_true", help="compare with --out instead of writing it")
    args = parser.parse_args()
    if args.command == "build":
        base.write(args.directory, args.calibration, args.live, build_from)
    elif args.command == "check":
        base.check(args.directory, build_from)
    else:
        text = json.dumps(analyze_runs(args.run_dirs, args.case_dir), indent=1, sort_keys=True) + "\n"
        if args.replay:
            if args.out is None or args.out.read_text(encoding="utf-8") != text:
                raise SystemExit("the analysis differs from the record named by --out")
        elif args.out:
            args.out.write_text(text, encoding="utf-8")
        else:
            sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
