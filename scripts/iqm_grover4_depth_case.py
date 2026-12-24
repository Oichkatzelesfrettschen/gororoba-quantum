"""IQM Garnet arm of the four-qubit Grover depth law, on the circuits of the Kingston case.

The logical circuits, their names and their mirrored order come from gororoba_quantum/grover4_depth.py, the module the
ibm_kingston case runs (results/live/2026-12-23T182812.294608Z/CASE.md), so the two chips run the same twenty
circuits: marks 1011 and 0100 at zero to three iterations and the readout pair 0000 and 1111, twice each. Each circuit
compiles through qiskit's optimization level 3 onto the star of a degree-three Garnet qubit, wire 0 at its center, and
converts to native prx, cz and measure, with each run of prx between two CZ fused into one
(iqm_garnet_followup.fused). The star is the one of highest predicted mean marked probability at three
iterations over both marks on the building calibration. Every prediction is iqm_garnet_followup.predicted's exact
density matrix (depolarizing PRX and CZ, ASAP idle T1 and T2, herald-conditioned readout), with no coherent error.

The transpiler seed is index 40 of the Kingston case's ANU draw; that case takes indices 0 and 1 and reads its order
from index 2, below index 40.

Usage: "$PYTHON" scripts/iqm_grover4_depth_case.py (build DIR (--calibration SRC | --live) | check DIR
       | analyze RUN_DIR [--case DIR] --out OUT.json | --self-test)
"""

from __future__ import annotations

import argparse
import itertools
import json
import shutil
import sys
from pathlib import Path
from typing import Any

import numpy as np
from qiskit import transpile
from qiskit.exceptions import QiskitError
from qiskit.transpiler import CouplingMap

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_garnet_followup as followup  # noqa: E402
import iqm_grover_line as grover  # noqa: E402
import iqm_measurement_sequence as sequence  # noqa: E402
import iqm_sim  # noqa: E402
from iqm_jobs import CASE_SCHEMA, JOB_SECONDS, ceiling_credits, ceiling_seconds, dump  # noqa: E402
from iqm_platform import sha256  # noqa: E402
from iqm_signed_probe import CALIBRATION_FILES, DURATIONS, OPTIONS  # noqa: E402

import garnet_followup_analysis as job_reader  # noqa: E402
import grover4_depth as design  # noqa: E402
import qrng_seeds  # noqa: E402
from parallel import ordered_map  # noqa: E402

CASE = "grover4-depth-garnet"
CASE_DIR = ROOT / "results" / "iqm" / "cases" / CASE
QCS = ["garnet:mock", "garnet"]
PRICE = grover.PRICE
SHOTS = 20000
SEED_REF = "qrng:docs/evidence/anu_qrng/draw-2026-12-23T170048Z.json#40"
STAR_EDGES = ((0, 1), (0, 2), (0, 3))
# Garnet execution = schedule + excess, both fitted to the sixteen retained Garnet active-reset jobs
# (docs/evidence/iqm-billing-v4/README.md): schedule_model_garnet prices circuit-shots and shots times the summed
# as-soon-as-possible durations, and BILLING_MODELS["v3"] adds a fixed term and a second per-circuit-shot term.
BILLING = ROOT / "docs" / "evidence" / "iqm-billing-v4" / "billing_v4.json"
CEILING_MARGIN_SECONDS = 3
READOUT_FLOOR = 0.90
Z_RESOLVE = 3.0


def execution_seconds(circuit_shots: int, shot_duration_seconds: float) -> float:
    """Predicted Garnet execution of one job; shot_duration_seconds is the shots times the summed circuit durations."""
    schedule = json.loads(BILLING.read_text(encoding="utf-8"))["schedule_model_garnet"]["terms"]
    excess = sequence.BILLING_MODELS["v3"]
    return (
        excess["fixed"]
        + (schedule["per_circuit_shot"] + excess["per_circuit_shot"]) * circuit_shots
        + schedule["per_duration_second"] * shot_duration_seconds
    )


def seed() -> int:
    return qrng_seeds.resolve(SEED_REF)[0]


def stars(calibration: iqm_sim.Calibration) -> list[list[str]]:
    """[center, a, b, c] for every degree-three-or-more qubit and three of its neighbors, neighbors in index order."""
    order = calibration.qubits.index
    adjacent: dict[str, set[str]] = {q: set() for q in calibration.qubits}
    for pair in calibration.cz:
        a, b = tuple(pair)
        adjacent[a].add(b)
        adjacent[b].add(a)
    out = []
    for center in calibration.qubits:
        for leaves in itertools.combinations(sorted(adjacent[center], key=order), 3):
            out.append([center, *leaves])
    return out


def same_law(exact: np.ndarray, law: np.ndarray) -> bool:
    """Equality of two outcome distributions to 1e-9 per outcome, with no relative tolerance."""
    return bool(np.allclose(exact, law, rtol=0.0, atol=1e-9))


def compile_star(cell: tuple[str, str, int], star: list[str], name: str) -> dict[str, Any]:
    """The cell's logical circuit as native Garnet instructions on the star; the measure locus lists the qubit of
    logical bit q at position q."""
    kind, string, k = cell
    logical = design.logical(string, k) if kind == "search" else design.readout(string)
    compiled = transpile(
        logical,
        basis_gates=["r", "cz"],
        coupling_map=CouplingMap([e for a, b in STAR_EDGES for e in ((a, b), (b, a))]),
        initial_layout=[0, 1, 2, 3],
        optimization_level=3,
        seed_transpiler=seed(),
    )
    out: list[dict[str, Any]] = []
    readout: dict[int, str] = {}
    for item in compiled.data:
        op = item.operation
        locus = [star[compiled.find_bit(q).index] for q in item.qubits]
        if op.name == "r":
            theta, phi = (float(p) for p in op.params)
            out.append(
                {"name": "prx", "locus": locus, "args": {"angle": grover.angle(theta), "phase": grover.angle(phi)}}
            )
        elif op.name == "cz":
            out.append({"name": "cz", "locus": locus, "args": {}})
        elif op.name == "measure":
            readout[compiled.find_bit(item.clbits[0]).index] = locus[0]
        elif op.name != "barrier":
            raise ValueError(f"{name}: {op.name} is not a Garnet native operation")
    out.append({"name": "measure", "locus": [readout[q] for q in range(design.N)], "args": {"key": "m"}})
    circuit = followup.fused({"name": name, "instructions": out}, star, name)
    measured = [star[i] for i in range(4)]
    exact = followup.ideal(circuit, measured)
    if not same_law(exact, design.law(logical)):
        raise ValueError(f"{name}: the native circuit's ideal distribution differs from the logical law")
    return circuit


def compile_member(item: tuple[tuple[str, str, int], list[str], str]) -> dict[str, Any]:
    return compile_star(*item)


def duration(circuit: dict[str, Any]) -> float:
    """As-soon-as-possible critical path in seconds under DURATIONS (prx 16 ns, cz 40 ns, measure 480 ns)."""
    free: dict[str, float] = {}
    seconds = {"prx": DURATIONS["r"], "cz": DURATIONS["cz"], "measure": DURATIONS["measure"]}
    for op in circuit["instructions"]:
        start = max((free.get(q, 0.0) for q in op["locus"]), default=0.0)
        for q in op["locus"]:
            free[q] = start + seconds[op["name"]]
    return max(free.values())


def star_score(item: tuple[list[str], str]) -> tuple[list[str], float | None, str | None]:
    star, calibration_dir = item
    try:
        marked = []
        for mark in design.MARKS:
            circuit = compile_star(("search", mark, max(design.DEPTHS)), star, "score")
            marked.append(followup.predicted((dump(circuit), calibration_dir))[mark])
        return star, round(sum(marked) / len(marked), 9), None
    except (KeyError, ValueError, QiskitError) as error:
        return star, None, f"{type(error).__name__}: {error}"


def model_decisions(arms: dict[str, Any]) -> dict[str, Any]:
    """The exact model's f per mark; the model carries no sampling error."""
    out = {}
    for mark in design.MARKS:
        p = {
            k: float(
                np.mean(
                    [a["predicted_marked"] for a in arms.values() if a.get("marked") == mark and a["iterations"] == k]
                )
            )
            for k in design.DEPTHS
        }
        stat = design.depth_statistic(p, dict.fromkeys((1, 2, 3), 10**12))
        out[mark] = {"lambda": [stat[f"lambda_{k}"] for k in (1, 2, 3)], "f_model": stat["f"]}
    return {
        "model": out,
        "rule": (
            "per mark: |f - f_model| > Z_RESOLVE * se rejects the calibrated incoherent model; a difference of the two "
            "marks' f beyond Z_RESOLVE combined se marks a mark-dependent effect; a wire whose readout-pair assignment "
            "falls below READOUT_FLOOR voids the job"
        ),
        "z_resolve": Z_RESOLVE,
        "readout_floor": READOUT_FLOOR,
    }


def build_from(calibration_dir: Path) -> tuple[dict[str, str], dict[str, Any]]:
    calibration = iqm_sim.Calibration.from_directory(calibration_dir)
    scored = ordered_map(star_score, [(s, str(calibration_dir)) for s in stars(calibration)], min_items=1)
    usable = sorted(((v, s) for s, v, _ in scored if v is not None), key=lambda item: (-item[0], item[1]))
    if not usable:
        raise ValueError("no star of the calibration compiles and predicts")
    star = usable[0][1]
    cells = design.order()
    names = [m.name for m in design.members()]
    circuits = ordered_map(
        compile_member, [(cell, star, name) for cell, name in zip(cells, names, strict=True)], min_items=1
    )
    files = {f"circuits/{c['name']}.json": dump(c) for c in circuits}
    distributions = ordered_map(
        followup.predicted, [(files[f"circuits/{n}.json"], str(calibration_dir)) for n in names], min_items=1
    )
    arms: dict[str, Any] = {}
    for position, (cell, circuit, dist) in enumerate(zip(cells, circuits, distributions, strict=True)):
        kind, string, k = cell
        record: dict[str, Any] = {
            "job": "grover",
            "position": position,
            "locus": circuit["instructions"][-1]["locus"],
            "cz": followup.count(circuit, "cz"),
            "prx": followup.count(circuit, "prx"),
            "duration_seconds": round(duration(circuit), 12),
            "predicted": dist,
        }
        if kind == "search":
            record |= {
                "marked": string,
                "iterations": k,
                "ideal_marked": design.ideal_marked(k),
                "predicted_marked": dist[string],
            }
        else:
            record |= {"prepared": string}
        arms[circuit["name"]] = record
    summed = sum(a["duration_seconds"] for a in arms.values())
    expected = round(execution_seconds(len(circuits) * SHOTS, SHOTS * summed), 3)
    ceiling = {qc: ceiling_credits(expected, PRICE[qc], JOB_SECONDS) for qc in QCS}
    max_credits = {
        qc: (ceiling_seconds(ceiling[qc], PRICE[qc]) + CEILING_MARGIN_SECONDS) * PRICE[qc] if PRICE[qc] else 0.0
        for qc in QCS
    }
    job = {
        "job": "grover",
        "circuits": [
            {"file": rel, "sha256": sha256(files[rel].encode())} for rel in (f"circuits/{n}.json" for n in names)
        ],
        "shots": SHOTS,
        "options": {**OPTIONS, "calibration_set_id": {"garnet": calibration.set_id}},
        "expected_seconds": expected,
        "max_credits": max_credits,
    }
    prediction = {
        "calibration_set": calibration.set_id,
        "star": star,
        "stars_scored": [{"star": s, "score": round(v, 4)} for v, s in usable],
        "stars_skipped": [{"star": s, "reason": r} for s, v, r in scored if v is None],
        "seed_source": qrng_seeds.seed_record("scripts/iqm_grover4_depth_case.py", "SEED_REF", CASE, SEED_REF),
        "arms": arms,
        "decisions": model_decisions(arms),
        "model": (
            "exact density matrix: iqm_sim depolarizing PRX and CZ, ASAP idle T1/T2, herald-conditioned readout "
            "assignment; no coherent error, leakage or crosstalk"
        ),
    }
    files["prediction.json"] = dump(prediction)
    files["cases.json"] = dump(
        {
            "schema": CASE_SCHEMA,
            "case": CASE,
            "prediction_sha256": sha256(files["prediction.json"].encode()),
            "question": (
                "On one Garnet calibration, does the depth statistic f of the four-qubit Grover retention of marks "
                "1011 and 0100 differ from the calibrated incoherent noise model's f, on the twenty logical circuits "
                "the ibm_kingston case runs?"
            ),
            "qcs": QCS,
            "jobs": [job],
        }
    )
    return files, prediction


def write(directory: Path, source: Path | None, live: bool = False) -> None:
    if live == (source is not None):
        raise ValueError("build takes exactly one of --calibration and --live")
    calibration_dir = directory / "calibration"
    calibration_dir.mkdir(parents=True, exist_ok=True)
    if live:
        from iqm_cancellation_probe import fetch_calibration

        fetch_calibration(calibration_dir)
    elif source is not None:
        for name in CALIBRATION_FILES:
            shutil.copyfile(source / name, calibration_dir / name)
    files, prediction = build_from(calibration_dir)
    for stale in (directory / "circuits").glob("*.json"):
        if stale.relative_to(directory).as_posix() not in files:
            stale.unlink()
    for rel, text in files.items():
        path = directory / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    case = json.loads(files["cases.json"])
    print(
        json.dumps(
            {
                "star": prediction["star"],
                "expected_seconds": case["jobs"][0]["expected_seconds"],
                "max_credits": case["jobs"][0]["max_credits"],
                "decisions": prediction["decisions"],
            },
            indent=1,
        )
    )


def check(directory: Path) -> None:
    files, _ = build_from(directory / "calibration")
    present = {p.relative_to(directory).as_posix() for p in directory.rglob("*") if p.is_file() and p.name != "CASE.md"}
    expected = set(files) | {f"calibration/{name}" for name in CALIBRATION_FILES}
    if present != expected:
        raise ValueError(f"{directory}: files differ from the build: {sorted(present ^ expected)}")
    for rel, text in files.items():
        if (directory / rel).read_text(encoding="utf-8") != text:
            raise ValueError(f"{directory}/{rel} differs from the build")


def pooled(counts: dict[str, np.ndarray], stem: str, outcome: int) -> tuple[float, int]:
    rows = [c for name, c in counts.items() if name.rsplit("_", 1)[0] == stem]
    hits = sum(int(c[outcome]) for c in rows)
    total = sum(int(c.sum()) for c in rows)
    return hits / total, total


def analyze(run_dir: Path, case_dir: Path = CASE_DIR) -> dict[str, Any]:
    """The preregistered readings of one collected Garnet run; a mock run is refused by the shared reader."""
    job = job_reader.read_job(run_dir, case_dir, case=CASE, jobs=("grover",))
    decisions = job.prediction["decisions"]
    assignment = {}
    for bits in design.READOUT:
        rows = [c for name, c in job.counts.items() if name.startswith(f"ro{bits}_")]
        total = sum(c.sum() for c in rows)
        per_wire = []
        for q in range(design.N):
            right = sum(c[i] for c in rows for i in range(2**design.N) if ((i >> q) & 1) == int(bits[q]))
            per_wire.append(float(right / total))
        assignment[bits] = per_wire
    void = min(min(v) for v in assignment.values()) < READOUT_FLOOR
    marks = {}
    for mark in design.MARKS:
        p, n = {}, {}
        for k in design.DEPTHS:
            p[k], n[k] = pooled(job.counts, f"m{mark}_k{k}", design.outcome(mark))
        stat = design.depth_statistic(p, n)
        f_model = decisions["model"][mark]["f_model"]
        marks[mark] = {
            "p": p,
            "n": n,
            **stat,
            "f_model": f_model,
            "z": (stat["f"] - f_model) / stat["se"],
            "counting": design.counting_estimate(p, n),
        }
    for v in marks.values():
        v["z_geometric"] = v["f"] / v["se"]
    a, b = (marks[m] for m in design.MARKS)
    z_marks = (a["f"] - b["f"]) / float(np.hypot(a["se"], b["se"]))
    return {
        "case": CASE,
        "void": void,
        "readout_assignment": assignment,
        "marks": marks,
        "mark_difference_z": z_marks,
        "verdicts": None
        if void
        else {
            m: ("bend beyond the model" if abs(v["z"]) > Z_RESOLVE else "no bend beyond the model")
            for m, v in marks.items()
        }
        | {"marks": "mark-dependent" if abs(z_marks) > Z_RESOLVE else "mark-independent"},
    }


def self_test() -> str:
    source = ROOT / "results" / "iqm" / "cases" / "grover-fourth-depth-mirrored" / "calibration"
    calibration = iqm_sim.Calibration.from_directory(source)
    found = stars(calibration)
    if not found or any(len(set(s)) != 4 for s in found):
        raise ValueError("star enumeration")
    star = found[0]
    for cell, name in zip(design.order(), [m.name for m in design.members()], strict=True):
        circuit = compile_star(cell, star, name)
        if any(q not in star for op in circuit["instructions"] for q in op["locus"]):
            raise ValueError(f"{name} leaves its star")
    bad = dict(compile_star(("search", design.MARKS[0], 1), star, "bad"))
    bad["instructions"] = [op for op in bad["instructions"] if op["name"] != "cz"][:-1] + [bad["instructions"][-1]]
    if same_law(followup.ideal(bad, star), design.law(design.logical(design.MARKS[0], 1))):
        raise ValueError("a circuit with its CZ removed passes the ideal check")
    return f"self-test ok: {len(found)} stars; 20 circuits verified on {star}; mutated circuit refused"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command")
    b = sub.add_parser("build")
    b.add_argument("directory", type=Path)
    b.add_argument("--calibration", type=Path)
    b.add_argument("--live", action="store_true", help="read Garnet's current calibration (network, read-only)")
    c = sub.add_parser("check")
    c.add_argument("directory", type=Path)
    a = sub.add_parser("analyze")
    a.add_argument("run", type=Path)
    a.add_argument("--case", type=Path, default=CASE_DIR)
    a.add_argument("--out", type=Path, required=True)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        print(self_test())
    elif args.command == "build":
        write(args.directory, args.calibration, args.live)
    elif args.command == "check":
        check(args.directory)
        print("check ok")
    elif args.command == "analyze":
        args.out.write_text(dump(analyze(args.run, args.case)), encoding="utf-8")
    else:
        parser.error("name a command or --self-test")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
