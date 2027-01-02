"""One fixed phase on a qubit before its last sx, refitted with the combination of ghost_residual.py.

The term is exploratory: a review of the retained fits proposed the angle on the run that this script fits. It writes
and checks docs/evidence/ghost-error-residual/phase.json; coherent-phase.md beside it states the predictions and reads
the result.

  python3 scripts/ghost_phase.py --check docs/evidence/ghost-error-residual/phase.json
  python3 scripts/ghost_phase.py --self-test
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import TYPE_CHECKING, Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]

import ghost_residual  # noqa: E402

import parallel  # noqa: E402

if TYPE_CHECKING:
    from qiskit import QuantumCircuit

QUBIT = 93
SOURCE = ROOT / "docs/evidence/ghost-error-residual/result.json"
RUNS = {"055624": (0.0, -0.1, -0.2, -0.3, -0.4, -0.5, 0.35), "020454": (0.0, -0.3, -0.4)}
SCAN_RUN = "152922"
SCAN = tuple(k / 10 for k in range(-6, 7))
TOLERANCE = 1e-9


def with_phase(circuit: QuantumCircuit, qubit: int | None, phi: float) -> QuantumCircuit:
    """The circuit with RZ(phi) before the last sx of one qubit."""
    last = [
        k
        for k, instruction in enumerate(circuit.data)
        if instruction.operation.name == "sx" and circuit.find_bit(instruction.qubits[0]).index == qubit
    ][-1:]
    if not last or phi == 0.0:
        return circuit
    out = circuit.copy_empty_like()
    for k, instruction in enumerate(circuit.data):
        if k == last[0]:
            out.rz(phi, instruction.qubits[0])
        out.append(instruction)
    return out


def phase_law(item: Any) -> list[float]:
    """ghost_residual.law on a circuit with the phase; the snapshot carries the qubit and the angle."""
    plain, padded, positions, snapshot, model = item
    reduced = dict(snapshot)
    qubit, phi = reduced.pop("phase")
    original = ghost_residual.kappa_circuit
    ghost_residual.kappa_circuit = lambda padded, positions, kappa: with_phase(
        original(padded, positions, kappa), qubit, phi
    )
    try:
        return PLAIN_LAW((plain, padded, positions, reduced, model))
    finally:
        ghost_residual.kappa_circuit = original


PLAIN_LAW = ghost_residual.law


def phased(replicas: list[dict[str, Any]], phi: float) -> Any:
    """A model whose every replica carries the phase on physical qubit QUBIT."""
    marked = []
    for replica in replicas:
        qubit = replica["qubits"].index(QUBIT) if QUBIT in replica["qubits"] else None
        marked.append(dict(replica, snapshot=dict(replica["snapshot"], phase=(qubit, phi))))
    return ghost_residual.Model(marked)


def score(model: Any, params: list[Any]) -> dict[str, Any]:
    laws = model.laws([(k, p, False) for k, p in enumerate(params)])
    pairs = list(zip(model.replicas, laws, strict=True))
    held = [ghost_residual.held_distance(model, k, law) for k, law in enumerate(laws)]
    return {
        "log_likelihood": sum(ghost_residual.log_likelihood(r["fit"], law) for r, law in pairs),
        "held": float(np.mean(held)),
        "held_per_replica": held,
    }


def vertex(rows: list[dict[str, Any]]) -> tuple[float, float]:
    """Maximum and standard error from the parabola through the best grid point and its neighbors."""
    ordered = sorted((r for r in rows if r["phi"] <= 0), key=lambda r: r["phi"])
    k = max(range(len(ordered)), key=lambda i: ordered[i]["log_likelihood"])
    if not 0 < k < len(ordered) - 1:
        raise ValueError("the best angle lies at the end of the grid")
    left, mid, right = (ordered[i]["log_likelihood"] for i in (k - 1, k, k + 1))
    step = ordered[k]["phi"] - ordered[k - 1]["phi"]
    bend = (left - 2 * mid + right) / step**2
    return ordered[k]["phi"] - (right - left) / (2 * step) / bend, (-1 / bend) ** 0.5


def refit(item: tuple[str, float]) -> dict[str, Any]:
    """The combination of one run refitted at one angle; the pool computes its laws."""
    name, phi = item
    ghost_residual.law = phase_law
    row = json.loads(SOURCE.read_text(encoding="utf-8"))["runs"][name]["rungs"]["5"]
    model = phased(ghost_residual.worker_models()[name].replicas, phi)
    params = ghost_residual.fit_ladder(model, row["rungs"], start=[ghost_residual.decode(p) for p in row["params"]])
    return {"phi": phi, "params": [ghost_residual.encode(p) for p in params], **score(model, params)}


def scan(model: Any, row: dict[str, Any]) -> dict[str, Any]:
    """Log-likelihood of all counts against the angle, over that at 0, for each replica that measures QUBIT.

    The retained parameters stay fixed, so both halves of the counts enter.
    """
    chosen = [k for k, replica in enumerate(model.replicas) if QUBIT in replica["measured_qubits"]]
    params = [ghost_residual.decode(p) for p in row["params"]]
    items = [phased(model.replicas, phi).item(k, params[k], False)[1] for k in chosen for phi in SCAN]
    laws = iter(parallel.ordered_map(phase_law, items, min_items=2))
    gains = []
    for k in chosen:
        values = [ghost_residual.log_likelihood(model.replicas[k]["counts"], np.asarray(next(laws))) for _ in SCAN]
        gains.append([value - values[SCAN.index(0.0)] for value in values])
    return {
        "phi": list(SCAN),
        "replicas": chosen,
        "gain": gains,
        "sum": [sum(column) for column in zip(*gains, strict=True)],
    }


def run(path: Path) -> None:
    fitted = json.loads(SOURCE.read_text(encoding="utf-8"))["runs"]
    items = [(name, phi) for short, grid in RUNS.items() for name in fitted if short in name for phi in grid]
    # One angle at a time, since the number of steps to a maximum differs tenfold between angles and each fit fills the
    # pool with the laws of its 16 replicas.
    # Each finished angle is kept beside the record, so a run that is stopped resumes. Its key binds the fits it starts
    # from and every module that computes a law or a fit, so an edit to one of them discards the kept angles.
    import dynamic_density  # noqa: F401  (a law loads it, and its bytes belong to the key)

    files = {Path(f).resolve() for m in list(sys.modules.values()) if (f := getattr(m, "__file__", None))}
    read = [SOURCE, *sorted(f for f in files if f.is_relative_to(ROOT))]
    source = hashlib.sha256(b"".join(hashlib.sha256(f.read_bytes()).digest() for f in read)).hexdigest()
    kept = path.with_suffix(".rows.jsonl")
    lines = [json.loads(line) for line in kept.read_text(encoding="utf-8").splitlines()] if kept.exists() else []
    done = {(line["run"], line["row"]["phi"]): line["row"] for line in lines if line["source"] == source}
    runs: dict[str, Any] = {}
    for name, phi in items:
        row = done.get((name, phi))
        if row is None:
            row = refit((name, phi))
            with kept.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps({"source": source, "run": name, "row": row}) + "\n")
        runs.setdefault(name, {"rungs": fitted[name]["rungs"]["5"]["rungs"], "rows": []})["rows"].append(row)
        print(f"{name} phi {row['phi']}: {row['log_likelihood']:.1f} held {row['held']:.5f}", flush=True)
    name = next(name for name in fitted if SCAN_RUN in name)
    found = scan(ghost_residual.load_models()[name], fitted[name]["rungs"]["5"])
    path.write_text(json.dumps({"qubit": QUBIT, "runs": runs, "scan": found}) + "\n", encoding="utf-8")
    kept.unlink(missing_ok=True)


def check(path: Path) -> None:
    ghost_residual.law = phase_law
    models = ghost_residual.load_models()
    fitted = json.loads(SOURCE.read_text(encoding="utf-8"))["runs"]
    retained = json.loads(path.read_text(encoding="utf-8"))
    name = next(name for name in models if SCAN_RUN in name)
    found = scan(models[name], fitted[name]["rungs"]["5"])
    if [found["phi"], found["replicas"]] != [retained["scan"]["phi"], retained["scan"]["replicas"]]:
        raise ValueError("the scan covers other angles or replicas")
    for key in ("gain", "sum"):
        if np.abs(np.subtract(found[key], retained["scan"][key])).max() > 1e-4:
            raise ValueError(f"the scan of {SCAN_RUN} differs in {key}")
    print(f"{SCAN_RUN}: the scan at fixed parameters reproduces")
    for name, kept in retained["runs"].items():
        if kept["rungs"] != fitted[name]["rungs"]["5"]["rungs"]:
            raise ValueError(f"{name}: the combination differs from result.json")
        short = next(s for s in RUNS if s in name)
        if tuple(r["phi"] for r in kept["rows"]) != RUNS[short]:
            raise ValueError(f"{short}: the grid differs")
        for row in kept["rows"]:
            found = score(phased(models[name].replicas, row["phi"]), [ghost_residual.decode(p) for p in row["params"]])
            if abs(found["log_likelihood"] - row["log_likelihood"]) > 1e-4:
                raise ValueError(f"{short} phi {row['phi']}: log-likelihood {found['log_likelihood']}")
            gaps = np.abs(np.subtract(found["held_per_replica"], row["held_per_replica"]))
            if gaps.max() > TOLERANCE or abs(found["held"] - row["held"]) > TOLERANCE:
                raise ValueError(f"{short} phi {row['phi']}: held-out distances differ by {gaps.max()}")
        print(f"{short}: {len(kept['rows'])} angles reproduce")
        if short == "055624":
            print("055624 maximum at {:.4f} +- {:.4f} rad".format(*vertex(kept["rows"])))


def self_test() -> None:
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Operator

    circuit = QuantumCircuit(2)
    circuit.sx(0)
    circuit.cz(0, 1)
    circuit.sx(0)
    circuit.sx(1)
    moved = with_phase(circuit, 0, 0.3)
    names = [(i.operation.name, moved.find_bit(i.qubits[0]).index) for i in moved.data]
    if names != [("sx", 0), ("cz", 0), ("rz", 0), ("sx", 0), ("sx", 1)]:
        raise ValueError(names)
    if Operator(moved).equiv(Operator(circuit)) or not Operator(with_phase(moved, 0, -0.3)).equiv(Operator(circuit)):
        raise ValueError("the phase must change the unitary, and its opposite must undo it")
    if with_phase(circuit, None, 0.3) is not circuit:
        raise ValueError("a circuit without the qubit must stay as it is")
    rows = [{"phi": x / 10, "log_likelihood": -200 * (x / 10 + 0.23) ** 2} for x in range(-5, 1)]
    top, error = vertex(rows)
    if abs(top + 0.23) > 1e-9 or abs(error - 0.05) > 1e-9:
        raise ValueError((top, error))
    print("ghost_phase self-test: pass")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        self_test()
    elif args.check:
        check(args.check)
    else:
        run(args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
