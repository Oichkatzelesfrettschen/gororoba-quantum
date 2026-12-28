"""IQM Garnet case of the A_5 complex kernel map on a second star, with in-job probes of the gate errors.

The two retained Garnet readings of ledger row A5-669 ran on one star of four qubits, and both read the operand s124
above its exact nullity 4. This case sends the 80 circuits of the replicate, moved qubit for qubit onto a star that
shares no qubit with the first one, so the qubits change and the pulses do not. The rule decides one question: whether
the s124 reading lies above 4 there too.

Twenty probe circuits, ten at each end of the job in mirrored order, are reported and decide nothing: a train of
quarter-turn PRX pulses on the four qubits, and a train of CZ gates per coupler with one qubit of the pair in
superposition (the leaf with the center in 0 and in 1, the center with the leaf in 0). They read the over-rotation of
each qubit's SX pulse and, per CZ, the residual Z rotation of each qubit and the conditional phase of each coupler. The
two copies of a probe carry opposite signs of the error, so their difference cancels a readout offset.

Star rule: of the stars that share no qubit with the first star, the one whose null-subtracted s124 reading has the
smallest planned standard error under the calibration model, then the patch names.

Usage: "$PYTHON" scripts/iqm_complex_kernel_star.py build DIR (--calibration SRC | --live)
       "$PYTHON" scripts/iqm_complex_kernel_star.py check DIR
       "$PYTHON" scripts/iqm_complex_kernel_star.py analyze RUN_DIR [--case-dir DIR] [--out FILE]
"""

from __future__ import annotations

import argparse
import copy
import json
import math
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import RGate
from qiskit.quantum_info import Statevector

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_complex_kernel_analyze as reader  # noqa: E402
import iqm_complex_kernel_case as base  # noqa: E402
import iqm_sim  # noqa: E402
from iqm_jobs import dump  # noqa: E402
from iqm_platform import sha256  # noqa: E402

import a5_complex_kernel_decision as decision  # noqa: E402
import iqm_records  # noqa: E402
from parallel import ordered_map  # noqa: E402

CASE = "a5-complex-kernel-garnet-star"
CASE_DIR = ROOT / "results/iqm/cases" / CASE
SOURCE = ROOT / "results/iqm/cases/a5-complex-kernel-garnet-replicate"
SHOTS = 5000
CENTER = 2
LEAVES = (0, 1, 3)
PRX_PULSES = (21, 23)  # 1 and 3 modulo 4 quarter turns: both end on the equator, with opposite signs of the error
CZ_GATES = 16  # an even count is the identity up to the errors the train reads
LOSS_FACTOR = 3.0  # the CZ loss at which a probe amplitude is recomputed, for the bound of its estimate
RECUR = 3.0
ABSENT = 2.0
OPERAND = "s124"
IDEAL = decision.IDEAL_COMPLEX[OPERAND]
STAR_RULE = (
    "of the stars of four usable qubits (a center and three neighbors on calibrated couplers) that share no qubit with "
    "the star of the replicate, the smallest planned standard error of the null-subtracted s124 reading with the "
    "replicate's circuits, then the patch names; the first row is the patch"
)
QUESTION = (
    "On a Garnet star that shares no qubit with the first one, do the same circuits read the complex nullity 4 of "
    "e_1 + i e_18 above its exact value again?"
)
Errors = dict[str, Any]


def source_patch() -> tuple[str, ...]:
    return tuple(json.loads((SOURCE / "prediction.json").read_text(encoding="utf-8"))["patch"])


def source_circuit(name: str, kind: str, plus: bool, patch: tuple[str, ...]) -> dict[str, Any]:
    """The replicate's circuit with qubit n of its star replaced by qubit n of the patch; the four copies are one
    circuit, and each file matches the digest of the replicate's cases.json."""
    listed = json.loads((SOURCE / "cases.json").read_text(encoding="utf-8"))["jobs"][0]["circuits"]
    digests = {row["file"]: row["sha256"] for row in listed}
    copies = []
    for number in range(4):
        file = f"circuits/{base.circuit_name(name, kind, 'plus' if plus else 'minus', number)}.json"
        data = (SOURCE / file).read_bytes()
        if sha256(data) != digests[file]:
            raise ValueError(f"{file}: differs from the digest of the replicate's case")
        copies.append(json.loads(data)["instructions"])
    if any(instructions != copies[0] for instructions in copies):
        raise ValueError(f"{name}-{kind}: the copies of the replicate differ")
    moved = dict(zip(source_patch(), patch, strict=True))
    return {
        "name": f"{name}-{kind}",
        "instructions": [{**op, "locus": [moved[q] for q in op["locus"]]} for op in copies[0]],
    }


def on_patch(circuit: dict[str, Any], patch: tuple[str, ...]) -> QuantumCircuit:
    """The native circuit on local qubits 0 to 3 of the patch."""
    width = len(circuit["instructions"][-1]["locus"])
    out = QuantumCircuit(len(patch), width)
    for op in circuit["instructions"]:
        qubits = [patch.index(q) for q in op["locus"]]
        if op["name"] == "prx":
            out.append(RGate(op["args"]["angle"], op["args"]["phase"]), qubits)
        elif op["name"] == "cz":
            out.cz(*qubits)
        elif op["name"] == "measure":
            out.measure(qubits, range(width))
        else:
            raise ValueError(f"{circuit['name']}: {op['name']} is not a Garnet native operation")
    return out


def noiseless_law(circuit: QuantumCircuit) -> np.ndarray:
    measured = {
        circuit.find_bit(i.clbits[0]).index: circuit.find_bit(i.qubits[0]).index for i in circuit.data if i.clbits
    }
    body = circuit.remove_final_measurements(inplace=False)
    return np.asarray(Statevector(body).probabilities([measured[c] for c in sorted(measured)]))


def moved_operand(operand: base.Operand, _calibration_dir: Path, patch: tuple[str, ...]) -> dict[str, Any]:
    """The record iqm_complex_kernel_case.build_operand returns, from the replicate's circuits in place of a compile;
    the noiseless selector difference of every kind equals its exact value."""
    block = base.block_of(operand)
    row = json.loads((SOURCE / "prediction.json").read_text(encoding="utf-8"))["operands"][operand.name]
    if row["block"] != {"basis": list(block.basis), "coset": block.coset, "data_qubits": block.d}:
        raise ValueError(f"{operand.name}: the replicate ran another block")
    circuits = {
        (k, plus): source_circuit(operand.name, k, plus, patch) for k in operand.kinds for plus in (True, False)
    }
    bound = {key: on_patch(circuit, patch) for key, circuit in circuits.items()}
    for kind in operand.kinds:
        zero = [base.selector_zero(noiseless_law(bound[(kind, plus)]), block.d) for plus in (True, False)]
        ideal = base.ideal_difference(block, "real" if kind == "sent" else kind)
        if abs(zero[0] - zero[1] - ideal) > 1e-9:
            raise ValueError(f"{operand.name}-{kind}: the noiseless circuit reads {zero[0] - zero[1]}, not {ideal}")
    return {
        "operand": operand,
        "block": block,
        "layout_trials": [],
        "seed_trials": [],
        "chosen": {"layout": row["layout"], "seed": row["chosen_seed"]},
        "bound": bound,
        "circuits": circuits,
        "cz": {kind: base.cz_of(bound[(kind, True)]) for kind in operand.kinds},
        "plain_gap": base.plain_gap(block) if "plain" in operand.kinds else None,
    }


def zero_of(item: tuple[str, str, bool, Errors, str, tuple[str, ...]]) -> float:
    """Selector-zero probability of one circuit on the patch under the calibration model and the given errors."""
    name, kind, plus, errors, calibration_dir, patch = item
    calibration = iqm_sim.Calibration.from_directory(Path(calibration_dir))
    law = base.exact_law(on_patch(source_circuit(name, kind, plus, patch), patch), calibration, patch, errors=errors)
    return base.selector_zero(law, base.block_of(base.operand_named(name)).d)


def modeled_s124(
    kept: int, calibration_dir: Path, patches: list[tuple[str, ...]], errors: Errors
) -> list[dict[str, float]]:
    """Per patch, the s124 reading before and after the null subtraction, with standard errors at kept shots."""
    keys = [(n, k, plus) for n in (OPERAND, decision.NULL_OPERAND) for k in ("real", "cplx") for plus in (True, False)]
    tasks = [(*key, errors, str(calibration_dir), patch) for patch in patches for key in keys]
    values = iter(ordered_map(zero_of, tasks, min_items=1))
    out = []
    for _ in patches:
        zero: dict[str, dict[str, dict[str, float]]] = {}
        for name, kind, plus in keys:
            zero.setdefault(name, {}).setdefault(kind, {})["plus" if plus else "minus"] = next(values)
        counts = base.counts_from_zero(zero, kept)
        rows = {name: decision.operand_estimates(c["real"], c["cplx"]) for name, c in counts.items()}
        out.append(both_readings(rows[OPERAND], rows[decision.NULL_OPERAND]))
    return out


def both_readings(estimate: dict[str, float | None], null: dict[str, float | None]) -> dict[str, float]:
    n_sub, se_sub = decision.subtracted(estimate, null)
    raw, se_raw = estimate["n_c"], estimate["se_n_c"]
    if raw is None or se_raw is None or n_sub is None or se_sub is None:
        raise ValueError("a visibility of s124 or of the null operand is unresolved")
    return {"raw": raw, "se_raw": se_raw, "subtracted": n_sub, "se_subtracted": se_sub}


def kept_per_orientation() -> int:
    return int(base.PLANNING_RETENTION * SHOTS * 4)


def free_stars(
    calibration_dir: Path, calibration: iqm_sim.Calibration, linearity: dict[str, bool]
) -> list[dict[str, Any]]:
    """The stars that share no qubit with the replicate's, by STAR_RULE."""
    first = set(source_patch())
    rows = [row for row in base.rank_stars(calibration, linearity) if not first & set(row["patch"])]
    modeled = modeled_s124(kept_per_orientation(), calibration_dir, [tuple(row["patch"]) for row in rows], {})
    for row, reading in zip(rows, modeled, strict=True):
        row["planned_se_s124_subtracted"] = round(reading["se_subtracted"], 6)
    return sorted(rows, key=lambda row: (row["planned_se_s124_subtracted"], row["patch"]))


def prx(qubit: str, turns: float, phase: float) -> dict[str, Any]:
    return {"name": "prx", "locus": [qubit], "args": {"angle": round(turns * math.pi, 10), "phase": round(phase, 10)}}


def probe_circuits(patch: tuple[str, ...]) -> dict[str, tuple[dict[str, Any], dict[str, Any]]]:
    """name -> the two native circuits of opposite error sign: PRX trains of the two lengths, and CZ trains whose last
    quarter turn has opposite phases. A CZ train reads out its target first, then the other qubit of the pair."""

    def train(pulses: int) -> dict[str, Any]:
        body = [prx(q, 0.5, 0.0) for _ in range(pulses) for q in patch]
        return {"name": "cal_prx", "instructions": [*body, measure(patch)]}

    def echo(name: str, target: int, other: int, excited: bool, phase: float) -> dict[str, Any]:
        t, o = patch[target], patch[other]
        body = [prx(o, 1.0, 0.0)] if excited else []
        body += [prx(t, 0.5, 0.0), *({"name": "cz", "locus": [t, o], "args": {}} for _ in range(CZ_GATES))]
        return {"name": name, "instructions": [*body, prx(t, 0.5, phase), measure((t, o))]}

    out = {"cal_prx": (train(PRX_PULSES[0]), train(PRX_PULSES[1]))}
    for leaf in LEAVES:
        for name, target, other, excited in (
            (f"cal_leaf{leaf}_c0", leaf, CENTER, False),
            (f"cal_leaf{leaf}_c1", leaf, CENTER, True),
            (f"cal_center{leaf}_c0", CENTER, leaf, False),
        ):
            first, second = (echo(name, target, other, excited, sign * math.pi / 2) for sign in (1, -1))
            out[name] = (first, second)
    return out


def measure(qubits: tuple[str, ...]) -> dict[str, Any]:
    return {"name": "measure", "locus": list(qubits), "args": {"key": "m"}}


def probe_error(name: str, position: int, size: float, patch: tuple[str, ...]) -> Errors:
    """The error a probe reads, at the given size: over-rotation of the SX pulse of the qubit at the position (every
    pulse a train repeats is one SX), or a Z rotation of the target per CZ (with the other qubit in 1, the conditional
    phase adds to it)."""
    if name == "cal_prx":
        return {"prx_scale": {patch[position]: size}}
    leaf = int(name.split("_")[1][-1])
    pair = frozenset((patch[CENTER], patch[leaf]))
    if name.endswith("c1"):
        return {"cphase": {pair: size}}
    return {"zres": {(pair, patch[CENTER] if name.startswith("cal_center") else patch[leaf]): size}}


def angle_per_size(name: str) -> float:
    """Rotation of the target at the end of a train per unit of the error the probe reads (the mean of both lengths)."""
    return sum(PRX_PULSES) / 2 * math.pi / 2 if name == "cal_prx" else float(CZ_GATES)


def lossier(calibration: iqm_sim.Calibration, factor: float) -> iqm_sim.Calibration:
    out = copy.copy(calibration)
    out.cz = {pair: 1 - factor * (1 - fidelity) for pair, fidelity in calibration.cz.items()}
    return out


def one_probability(law: np.ndarray, position: int) -> float:
    """P(bit = 1) of the measured bit at the position."""
    return float(sum(p for index, p in enumerate(law) if index >> position & 1))


def probe_row(item: tuple[str, int, str, tuple[str, ...]]) -> dict[str, Any]:
    """The amplitude of one probe under the calibration model: half the difference of P(1) between the two signs at the
    size that turns the target by a quarter turn, and half their sum without an error."""
    name, position, calibration_dir, patch = item
    calibration = iqm_sim.Calibration.from_directory(Path(calibration_dir))
    pair = [on_patch(circuit, patch) for circuit in probe_circuits(patch)[name]]

    def read(device: iqm_sim.Calibration, size: float) -> tuple[float, float]:
        errors = probe_error(name, position, size, patch) if size else {}
        first, second = (
            one_probability(base.exact_law(circuit, device, patch, errors=errors), position) for circuit in pair
        )
        return first, second

    def amplitude(device: iqm_sim.Calibration) -> float:
        first, second = read(device, math.pi / 2 / angle_per_size(name))
        return (first - second) / 2

    first, second = read(calibration, 0.0)
    return {
        "probe": name,
        "position": position,
        "center": round((first + second) / 2, 9),
        "amplitude": round(amplitude(calibration), 6),
        "amplitude_at_loss_factor": round(amplitude(lossier(calibration, LOSS_FACTOR)), 6),
    }


def probe_rows(calibration_dir: Path, patch: tuple[str, ...]) -> list[dict[str, Any]]:
    readings = [("cal_prx", n) for n in range(4)] + [(name, 0) for name in probe_circuits(patch) if name != "cal_prx"]
    return ordered_map(probe_row, [(n, p, str(calibration_dir), patch) for n, p in readings], min_items=1)


def build_from(calibration_dir: Path) -> tuple[dict[str, str], dict[str, Any]]:
    def rank(calibration: iqm_sim.Calibration, linearity: dict[str, bool]) -> list[dict[str, Any]]:
        return free_stars(calibration_dir, calibration, linearity)

    files, prediction = base.build_from(calibration_dir, rank=rank, make=moved_operand, shots_per_circuit=SHOTS)
    patch = tuple(prediction["patch"])
    probes = probe_circuits(patch)
    outer = [{**pair[0], "name": f"{name}-00"} for name, pair in probes.items()]
    inner = [{**pair[1], "name": f"{name}-01"} for name, pair in reversed(probes.items())]
    case = json.loads(files["cases.json"])
    case.update(case=CASE, question=QUESTION)
    job = case["jobs"][0]
    circuits = [*outer, *(json.loads(files[row["file"]]) for row in job["circuits"]), *inner]
    if len(circuits) > base.MAX_CIRCUITS:
        raise ValueError(f"{len(circuits)} circuits exceed the job limit {base.MAX_CIRCUITS}")
    sized = base.size_job(circuits, SHOTS)
    for circuit in outer + inner:
        files[f"circuits/{circuit['name']}.json"] = dump(circuit)
    star = prediction["star"]
    star["rule"] = STAR_RULE
    star["first_star"] = list(source_patch())
    for key in ("chosen_rank", "prior_star", "prior_star_rank"):
        del star[key]
    prediction["circuits_from"] = {
        "case": SOURCE.relative_to(ROOT).as_posix(),
        "cases_sha256": sha256((SOURCE / "cases.json").read_bytes()),
    }
    prediction["order"] = [circuit["name"] for circuit in circuits]
    modeled = modeled_s124(kept_per_orientation(), calibration_dir, [patch], {})[0]
    prediction["probes"] = {
        "prx_pulses": list(PRX_PULSES),
        "cz_gates": CZ_GATES,
        "loss_factor": LOSS_FACTOR,
        "readings": probe_rows(calibration_dir, patch),
    }
    prediction["s124"] = {
        "ideal": IDEAL,
        "modeled": {key: round(value, 6) for key, value in modeled.items()},
        "recurs_at_least_se": RECUR,
        "absent_below_se": ABSENT,
        "rule": (
            "both readings (before and after the null subtraction) at least recurs_at_least_se standard errors above "
            "4: recurs; both within absent_below_se of 4: does not recur; else unresolved. A failed null or drift "
            "control, or an unresolved s124 visibility: no reading. The probes decide nothing"
        ),
    }
    prediction["cost"]["adopted"] = {
        k: round(v, 6) if isinstance(v, float) else v for k, v in sized["adopted"].items() if k != "overrun_margins"
    }
    prediction["cost"]["billing_v4"] = {
        k: {kk: round(vv, 6) for kk, vv in row.items()} for k, row in sized["priced"].items()
    }
    prediction["cost"]["overrun_margins"] = sized["ceiling"]["overrun_margins"]
    files["prediction.json"] = dump(prediction)
    job["circuits"] = [
        {"file": f"circuits/{c['name']}.json", "sha256": sha256(files[f"circuits/{c['name']}.json"].encode())}
        for c in circuits
    ]
    job["expected_seconds"] = round(sized["adopted"]["expected_execution_seconds"], 3)
    case["prediction_sha256"] = sha256(files["prediction.json"].encode())
    files["cases.json"] = dump(case)
    return files, prediction


Ones = dict[tuple[str, int], tuple[tuple[int, int], tuple[int, int]]]


def probe_sizes(readings: list[dict[str, Any]], ones: Ones) -> list[dict[str, Any]]:
    """Per probe, the error size from the difference of its two signs (count of ones and kept shots of each), the size
    at the raised CZ loss, and the offset of their mean from the modeled center. A difference at or beyond the modeled
    amplitude has no size."""
    rows = []
    for row in readings:
        (k0, n0), (k1, n1) = ones[(row["probe"], row["position"])]
        p0, p1 = k0 / n0, k1 / n1
        half = (p0 - p1) / 2
        se_half = math.sqrt(decision.PHI * (p0 * (1 - p0) / n0 + p1 * (1 - p1) / n1)) / 2
        turn = angle_per_size(row["probe"])

        def size(amplitude: float, half: float = half, turn: float = turn) -> float | None:
            ratio = half / amplitude
            return round(math.asin(ratio) / turn, 6) if abs(ratio) < 1 else None

        ratio = half / row["amplitude"]
        rows.append(
            {
                "probe": row["probe"],
                "position": row["position"],
                "size": size(row["amplitude"]),
                "se": round(se_half / abs(row["amplitude"]) / turn / math.sqrt(1 - ratio**2), 6)
                if abs(ratio) < 1
                else None,
                "size_at_loss_factor": size(row["amplitude_at_loss_factor"]),
                "center_offset": round((p0 + p1) / 2 - row["center"], 6),
                "center_offset_se": round(se_half, 6),
            }
        )
    return rows


def decide(counts: dict[str, dict[str, decision.Counts]]) -> dict[str, Any]:
    """The s124 verdict of the preregistered rule beside the kernel verdict of the first two runs."""
    result = decision.analyze(counts)
    held = result["controls"]["null_resolved_and_bounded"] and result["controls"]["drift"]
    if not held or result["estimates"][OPERAND]["n_c"] is None:
        return {"analysis": result, "s124": {"verdict": "no reading"}}
    reading = both_readings(result["estimates"][OPERAND], result["estimates"][decision.NULL_OPERAND])
    if min(reading["se_raw"], reading["se_subtracted"]) <= 0:
        return {"analysis": result, "s124": {"verdict": "no reading"}}
    z = {key: (reading[key] - IDEAL) / reading[f"se_{key}"] for key in ("raw", "subtracted")}
    if all(value >= RECUR for value in z.values()):
        verdict = "recurs"
    elif all(abs(value) < ABSENT for value in z.values()):
        verdict = "does not recur"
    else:
        verdict = "unresolved"
    return {
        "analysis": result,
        "s124": {
            "reading": {key: round(value, 6) for key, value in reading.items()},
            "z": {key: round(value, 4) for key, value in z.items()},
            "verdict": verdict,
        },
    }


def split_counts(
    names: list[str], measurements: list[Any], prediction: dict[str, Any]
) -> tuple[dict[str, dict[str, decision.Counts]], Ones, int]:
    """(kernel counts, probe ones, kept shots) of the measurements in circuit order."""
    kernel = [n for n, name in enumerate(names) if not name.startswith("cal_")]
    part = SimpleNamespace(
        row={"circuits": [{"file": f"circuits/{names[n]}.json"} for n in kernel]},
        completed_measurements=lambda: [measurements[n] for n in kernel],
    )
    tallied = reader.tally(part, prediction)  # type: ignore[arg-type]
    signs: dict[tuple[str, int], dict[str, tuple[int, int]]] = {}
    kept = tallied["kept"]
    for name, circuit in zip(names, measurements, strict=True):
        if not name.startswith("cal_"):
            continue
        probe, sign = name.rsplit("-", 1)
        shots = np.asarray(circuit["m"])
        width = 4 if probe == "cal_prx" else 2
        if shots.ndim != 2 or shots.shape[1] != width or not np.isin(shots, (0, 1)).all():
            raise iqm_records.RecordError(f"{name}: the shots are not {width} bits of 0 or 1")
        kept += len(shots)
        for position in range(4 if probe == "cal_prx" else 1):
            signs.setdefault((probe, position), {})[sign] = (int(shots[:, position].sum()), len(shots))
    ones: Ones = {key: (pair["00"], pair["01"]) for key, pair in signs.items()}
    return reader.counts_of(tallied["pooled"]), ones, kept


def analyze_run(run_dir: Path, case_dir: Path = CASE_DIR) -> dict[str, Any]:
    run, prediction, compiled = reader.load_run(run_dir, case_dir)
    names = [Path(row["file"]).stem for row in run.row["circuits"]]
    counts, ones, kept = split_counts(names, list(run.completed_measurements()), prediction)
    return {
        "schema": "iqm-complex-kernel-star-analysis-v1",
        "run": run_dir.name,
        "job_id": run.submission["job_id"],
        "calibration_set": compiled,
        "billed_seconds": run.billed_seconds,
        "kept_fraction": kept / (run.row["shots"] * len(names)),
        "probes": probe_sizes(prediction["probes"]["readings"], ones),
        **decide(counts),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    build = sub.add_parser("build")
    build.add_argument("directory", type=Path)
    group = build.add_mutually_exclusive_group(required=True)
    group.add_argument("--calibration", type=Path)
    group.add_argument("--live", action="store_true")
    sub.add_parser("check").add_argument("directory", type=Path)
    analyze = sub.add_parser("analyze")
    analyze.add_argument("run_dir", type=Path)
    analyze.add_argument("--case-dir", type=Path, default=CASE_DIR)
    analyze.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.command == "analyze":
        text = json.dumps(analyze_run(args.run_dir, args.case_dir), indent=1, sort_keys=True) + "\n"
        if args.out:
            args.out.write_text(text, encoding="utf-8")
        else:
            sys.stdout.write(text)
        return 0
    if args.command == "check":
        base.check(args.directory, build_from)
    else:
        base.write(args.directory, args.calibration, args.live, build_from)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
