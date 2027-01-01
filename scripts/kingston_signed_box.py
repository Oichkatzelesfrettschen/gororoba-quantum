"""Offline only. Replay a signed two-coordinate interferometer against a historical Kingston instruction table."""

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from astropy.io import fits
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
from calibration_snapshot import build_target  # noqa: E402

CAL = ROOT / "docs/evidence/calibration/history/ibm_kingston/20261229T1814020800.json"
CASE = ROOT / "docs/evidence/tess-tglc-star-model/kingston.json"
FITS_HASH = "7577c14d6eef06d5c09c0f3d9521e8e756eea584bcc91ac407fd3d090e5979a1"
CAL_HASH = "6d0fa6e4961f071c67fcf5769338c208f4cac527e4eff3cf57412e93879a8e5b"
SHOTS = 256
CASE_HASH = "c0f2ad3e08bcbd5999fffb9fb766efe4f56092178a611b16bb159872bd3eb629"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def unit(v: np.ndarray) -> np.ndarray:
    n = np.linalg.norm(v)
    if not np.isfinite(n) or n < 1e-10:
        raise ValueError("no identifiable contrast")
    return v / n


def load_bins(path: Path) -> list[list[float]]:
    if digest(path.read_bytes()) != FITS_HASH:
        raise ValueError("wrong TESS fixture")
    data = fits.getdata(path, 1)
    y, e = (data[key].astype(float) for key in ("SAP_FLUX", "SAP_FLUX_ERR"))
    keep = (data["QUALITY"] == 0) & np.isfinite(y) & np.isfinite(e) & (e > 0)
    if int(keep.sum()) != 99:
        raise ValueError("quality mask changed")
    w = e[keep].reshape(3, 33) ** -2
    return np.column_stack((w.sum(axis=1), (w * y[keep].reshape(3, 33)).sum(axis=1))).tolist()


def contrasts(bins: list[list[float]]) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    w, s = np.array(bins).T
    mean = s / w
    root = np.sqrt(w)
    constant = unit(root)
    center = np.array([0.0, 1.0, 0.0])
    axis = unit(root * center - constant * (constant @ (root * center)))
    basis = np.stack([axis, np.cross(constant, axis)])
    z = basis @ (root * (mean - s.sum() / w.sum()))
    h = np.array([1.0, 0.0])
    shift = unit(basis @ (root * np.array([1.0, 0.0, 0.0])))
    null = unit(np.array([-z[1], z[0]]))
    return {"center": (z, h), "shift": (z, shift), "null": (z, null), "plant": (h, h)}


def circuit(z: np.ndarray, h: np.ndarray, wait: int, basis: str, phase: float = 0.0) -> QuantumCircuit:
    """Local wires 0 and 1 denote selector and data. Lower directly to native gates."""
    a, b = (2 * math.atan2(float(v[1]), float(v[0])) for v in (unit(z), unit(h)))
    qc = QuantumCircuit(2, 1)

    def hadamard() -> None:
        qc.rz(math.pi / 2, 0)
        qc.sx(0)
        qc.rz(math.pi / 2, 0)

    def ry(angle: float) -> None:
        qc.sx(1)
        qc.rz(math.pi + angle, 1)
        qc.sx(1)
        qc.rz(math.pi, 1)

    hadamard()
    ry((a + b) / 2)
    qc.cz(0, 1)
    ry((a - b) / 2)
    qc.cz(0, 1)
    if wait:
        qc.delay(wait, 0, "dt")
        qc.delay(wait, 1, "dt")
    if phase:
        qc.rz(phase, 0)
    if basis == "Y":
        qc.rz(-math.pi / 2, 0)
    hadamard()
    qc.measure(0, 0)
    return qc


def audit(bins: list[list[float]]) -> dict[str, Any]:
    raw = CAL.read_bytes()
    if digest(raw) != CAL_HASH:
        raise ValueError("wrong calibration")
    cal = json.loads(raw)
    target = build_target(cal)
    durations = {
        (name, tuple(row["qargs"])): row["duration"] for name, rows in cal["instructions"].items() for row in rows
    }
    rows: list[list[Any]] = []
    models = {}
    for label, (z, h) in contrasts(bins).items():
        cosine = float(unit(z) @ unit(h))
        models[label] = {
            "z": z.tolist(),
            "h": h.tolist(),
            "cosine": cosine,
            "squared": cosine**2,
            "log_lr_plus": float(z @ h - h @ h / 2),
            "log_lr_minus": float(-z @ h - h @ h / 2),
        }
        for wait in (0, 310):
            for basis in ("X", "Y"):
                for sign in (1, -1):
                    qc = circuit(z, sign * h, wait, basis)
                    state = Statevector.from_instruction(qc.remove_final_measurements(inplace=False))
                    ideal = float(2 * state.probabilities([0])[0] - 1)
                    expected = sign * cosine if basis == "X" else 0.0
                    if abs(ideal - expected) > 1e-9 or qc.count_ops()["cz"] != 2:
                        raise ValueError("signed ideal or CZ count differs")
                    faulty = circuit(z, sign * h, wait, basis, 0.2).remove_final_measurements(inplace=False)
                    observed = float(2 * Statevector.from_instruction(faulty).probabilities([0])[0] - 1)
                    for layout in ((151, 138), (138, 151)):
                        physical_circuit = QuantumCircuit(target.num_qubits, 1)
                        physical_circuit.compose(qc, qubits=list(layout), clbits=[0], inplace=True)
                        ops = []
                        seconds = sum(durations["reset", (q,)] for q in layout)
                        for item in physical_circuit.data:
                            gate = item.operation
                            physical = tuple(physical_circuit.find_bit(q).index for q in item.qubits)
                            if not target.instruction_supported(operation_name=gate.name, qargs=physical):
                                raise ValueError("not supported by retained target")
                            seconds += wait * cal["dt"] if gate.name == "delay" else durations[gate.name, physical]
                            ops.append([gate.name, physical, [round(float(x), 12) for x in gate.params]])
                        q = cal["qubits"][layout[0]]
                        gain = 1 - q["e01"] - q["e10"]
                        offset = q["e01"] - q["e10"]
                        plant = sign * cosine * (math.cos(0.2) if basis == "X" else math.sin(0.2))
                        if abs(observed - plant) > 1e-9:
                            raise ValueError("phase fault not detected")
                        rows.append(
                            [
                                label,
                                wait,
                                basis,
                                sign,
                                layout[0],
                                qc.depth(),
                                round(seconds * 1e9),
                                round(expected, 10),
                                round(offset + gain * expected, 10),
                                round(offset + gain * plant, 10),
                                digest(json.dumps(ops).encode()),
                            ]
                        )
    rows += rows[::-1]
    seconds = 2.3 + SHOTS * sum(250e-6 + row[6] * 1e-9 for row in rows)
    if len(rows) != 128 or SHOTS * len(rows) > 32768 or seconds > 20 or seconds / 60 > 0.34:
        raise ValueError("outside offline budget")
    for model in models.values():
        for key, val in model.items():
            model[key] = [round(v, 10) for v in val] if isinstance(val, list) else round(val, 10)
    return {
        "schema": "kingston-signed-box-v1",
        "submission": False,
        "fits": FITS_HASH,
        "calibration": CAL_HASH,
        "bins": bins,
        "models": models,
        "shots_each": SHOTS,
        "seconds": round(seconds, 8),
        "standard_ru_scenario": round(seconds / 60, 8),
        "columns": "pair wait_dt basis sign selector depth reset_plus_serial_ns ideal readout phase_fault isa_sha256",
        "schedule": rows,
    }


def decide(plan: dict[str, Any], zeros: list[int]) -> dict[str, Any]:
    """Synthetic replay only. Each list entry counts selector zeros in one ordered PUB."""
    if len(zeros) != 128 or any(type(n) is not int or not 0 <= n <= SHOTS for n in zeros):
        raise ValueError("invalid counts")
    effects = []
    valid = True
    for start in (0, 64):
        table = {
            tuple(row[:5]): 2 * zeros[j] / SHOTS - 1
            for j, row in enumerate(plan["schedule"][start : start + 64], start)
        }

        def odd(label: str, wait: int, axis: str, selector: int, values: dict[tuple[Any, ...], float] = table) -> float:
            return (values[label, wait, axis, 1, selector] - values[label, wait, axis, -1, selector]) / 2

        differences = []
        for selector in (151, 138):
            valid &= odd("plant", 0, "X", selector) > 0.8 and abs(odd("null", 0, "X", selector)) < 0.15
            differences.append(odd("plant", 310, "Y", selector) - odd("plant", 0, "Y", selector))
        effects.append(differences[0] - differences[1])
    passed = abs(sum(effects) / 2) > 4 / math.sqrt(SHOTS) and effects[0] * effects[1] > 0
    return {"effects": effects, "verdict": "invalid" if not valid else "contrast" if passed else "unresolved"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--fits", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not args.fits and not args.check:
        parser.error("supply --fits or --check")
    if args.check and digest(CASE.read_bytes()) != CASE_HASH:
        raise ValueError("manifest changed")
    bins = load_bins(args.fits) if args.fits else json.loads(CASE.read_text())["bins"]
    result = audit(bins)
    if args.check:
        if result != json.loads(CASE.read_text()):
            raise ValueError("manifest mismatch")
        print("128 offline circuits verified, no submission")
    else:
        print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
