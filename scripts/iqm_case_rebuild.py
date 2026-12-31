"""The check of a retained IQM case against its rebuild, for compiles that follow the host.

The seeded transpile and the angle of a rotation at +-pi depend on the processor and the C library, so a rebuild can
hold another circuit for the same experiment (docs/PYTHON.md, "IQM case bytes"). The build then takes each retained
circuit in place of its own once retained_circuit accepts it, and the digests and the prediction follow from the
retained circuits. check_files compares every file byte for byte. The numbers of prediction.json agree to TOLERANCE
where cases.json binds the retained prediction by its digest.
"""

from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
from iqm_jobs import dump, first_difference
from iqm_platform import sha256

# Two units of the ninth digit, to which the cases round a probability.
TOLERANCE = 2e-9
# The circuit files round an angle to ten digits, so a sum over about a hundred gates stays far below this.
ANGLE_TOLERANCE = 1e-9
PREDICTION = "prediction.json"


def outcomes(circuit: dict[str, Any]) -> np.ndarray:
    """The noiseless probability of each outcome from the zero state, bit q read from the q-th measured qubit."""
    qubits = sorted({qubit for op in circuit["instructions"] for qubit in op["locus"]})
    state = np.zeros((2,) * len(qubits), dtype=complex)
    state[(0,) * len(qubits)] = 1
    measured: list[int] = []
    for op in circuit["instructions"]:
        axes = [qubits.index(qubit) for qubit in op["locus"]]
        if measured:
            raise ValueError(f"{circuit['name']}: an instruction follows the measurement")
        if op["name"] == "prx":
            half, phase = op["args"]["angle"] / 2, op["args"]["phase"]
            off = -1j * math.sin(half)
            matrix = np.array([[math.cos(half), off * np.exp(-1j * phase)], [off * np.exp(1j * phase), math.cos(half)]])
            state = np.moveaxis(np.tensordot(matrix, state, axes=(1, axes[0])), 0, axes[0])
        elif op["name"] == "cz":
            both = tuple(1 if axis in axes else slice(None) for axis in range(len(qubits)))
            state[both] *= -1
        elif op["name"] == "measure":
            measured = axes
        else:
            raise ValueError(f"{circuit['name']}: no rule for the instruction {op['name']}")
    if not measured:
        raise ValueError(f"{circuit['name']} measures no qubit")
    probabilities = np.abs(state) ** 2
    rest = tuple(axis for axis in range(len(qubits)) if axis not in measured)
    order = np.argsort(np.argsort(measured))
    return np.asarray(probabilities.sum(axis=rest).transpose(order[::-1]).reshape(-1))


def same_up_to_turns(first: dict[str, Any], second: dict[str, Any]) -> bool:
    """Whether two circuits agree gate by gate, with the phase of a prx read modulo 2 pi."""
    if len(first["instructions"]) != len(second["instructions"]):
        return False
    for a, b in zip(first["instructions"], second["instructions"], strict=True):
        if a["name"] != "prx" or b["name"] != "prx":
            if a != b:
                return False
            continue
        if a["locus"] != b["locus"] or abs(a["args"]["angle"] - b["args"]["angle"]) > ANGLE_TOLERANCE:
            return False
        if abs(math.remainder(a["args"]["phase"] - b["args"]["phase"], 2 * math.pi)) > ANGLE_TOLERANCE:
            return False
    return True


def pulses(circuit: dict[str, Any]) -> Counter[str]:
    """The number of prx on each qubit."""
    return Counter(op["locus"][0] for op in circuit["instructions"] if op["name"] == "prx")


def retained_circuit(built: dict[str, Any], directory: Path, *, synthesized: bool = False) -> dict[str, Any]:
    """The retained circuit of the built one's name, once the two agree gate by gate up to full turns of a phase.

    A synthesized circuit comes from the seeded transpile. It may hold other single-qubit gates, on the same qubits and
    at most one more or less on each, if the CZ sequence, the measurement and the outcome distribution from the zero
    state agree.
    """
    path = directory / "circuits" / f"{built['name']}.json"
    if not path.is_file():
        raise ValueError(f"{path} is absent and the build holds it")
    retained: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    if retained["name"] != built["name"]:
        raise ValueError(f"{path} holds a circuit named {retained['name']}")
    if same_up_to_turns(built, retained):
        return retained
    if not synthesized:
        raise ValueError(f"{path}: a gate differs from the build")
    fixed = [[op for op in circuit["instructions"] if op["name"] != "prx"] for circuit in (built, retained)]
    if fixed[0] != fixed[1]:
        raise ValueError(f"{path}: the CZ sequence or the measurement differs from the build")
    counts = pulses(built), pulses(retained)
    if counts[0].keys() != counts[1].keys() or any(abs(counts[0][qubit] - counts[1][qubit]) > 1 for qubit in counts[0]):
        raise ValueError(f"{path}: the prx counts {dict(counts[1])} differ from {dict(counts[0])} of the build")
    distance = float(np.max(np.abs(outcomes(built) - outcomes(retained))))
    if distance > TOLERANCE:
        raise ValueError(f"{path}: an outcome probability differs from the build by {distance:.3g}")
    return retained


def numbers_agree(first: Any, second: Any) -> Any:
    """The first value with each number replaced by that of the second where the two lie within TOLERANCE."""
    if isinstance(first, dict) and isinstance(second, dict):
        return {key: numbers_agree(value, second[key]) if key in second else value for key, value in first.items()}
    if isinstance(first, list) and isinstance(second, list) and len(first) == len(second):
        return [numbers_agree(a, b) for a, b in zip(first, second, strict=True)]
    if isinstance(first, float) and isinstance(second, float) and abs(first - second) <= TOLERANCE:
        return second
    return first


def check_files(directory: Path, files: dict[str, str], copied: set[str]) -> None:
    """Refuse a directory whose files are not the built ones beside the copied ones."""
    present = {p.relative_to(directory).as_posix() for p in directory.rglob("*") if p.is_file()}
    if present != set(files) | copied:
        raise ValueError(f"{directory}: files differ from the build: {sorted(present ^ (set(files) | copied))}")
    retained = (directory / PREDICTION).read_text(encoding="utf-8")
    expected = dict(files)
    built, bound = sha256(files[PREDICTION].encode()), sha256(retained.encode())
    # The tolerance holds where cases.json binds the prediction by its digest; elsewhere an edit would pass unseen.
    if built != bound and built in files["cases.json"]:
        close = dump(numbers_agree(json.loads(files[PREDICTION]), json.loads(retained)))
        if close != retained:
            found = first_difference(json.loads(retained), json.loads(close))
            raise ValueError(f"{directory}/{PREDICTION} differs from the build: {found}")
        expected |= {PREDICTION: retained, "cases.json": files["cases.json"].replace(built, bound)}
    for rel, text in expected.items():
        if (directory / rel).read_text(encoding="utf-8") != text:
            raise ValueError(f"{directory}/{rel} differs from the build")
