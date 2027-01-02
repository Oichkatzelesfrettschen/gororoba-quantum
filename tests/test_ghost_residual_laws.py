"""The laws of scripts/ghost_residual.py keep their bits with the channel cache, and its pool keeps its workers."""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import ghost_residual  # noqa: E402

import calibration_snapshot  # noqa: E402
import parallel  # noqa: E402

require = ghost_residual.require
ITEM: Any = (b"", b"", [], {}, {})
pytestmark = pytest.mark.xdist_group("ghost-residual-laws")


def plain_noise(snapshot: dict[str, Any], qubits: list[dict[str, Any]]) -> Any:
    return calibration_snapshot.noise_model(dict(snapshot, qubits=qubits))[1]


@pytest.mark.audit
def test_cached_laws_equal_the_uncached_ones(monkeypatch: pytest.MonkeyPatch) -> None:
    models = ghost_residual.load_models()
    base: dict[tuple[Any, ...], float] = {("c",): 2.0, ("r",): 1.5, ("kappa",): 1.5, ("m",): 0.02}
    moves = [{}, {("c",): 2.5}, {("r",): 0.5}, {("kappa",): 0.5}, {("m",): 0.0}, {}]
    items = []
    for name, replica in ((ghost_residual.CONTROL_RUN, 1), (ghost_residual.SOURCE_RUN, 13)):
        items += [models[name].item(replica, base | move, False)[1] for move in moves]
    cached = [ghost_residual.law(item) for item in items]
    require(bool(ghost_residual.CHANNELS), "no channel was kept")
    monkeypatch.setattr(ghost_residual, "noise_of", plain_noise)
    fresh = []
    for item in items:
        ghost_residual.CHANNELS.clear()
        fresh.append(ghost_residual.law(item))
    require(cached == fresh, "a cached law differs from the uncached one")
    require(cached[0] == cached[5], "equal parameters give two laws")
    require(len({tuple(law) for law in cached[:5]}) == 5, "a move left the law unchanged")


def test_an_error_is_known_by_its_content() -> None:
    from qiskit_aer.noise import coherent_unitary_error, pauli_error, thermal_relaxation_error

    def rotation(angle: float) -> np.ndarray:
        return np.diag(np.exp([-0.5j * angle, 0.5j * angle]))

    errors = [
        thermal_relaxation_error(100.0, 80.0, 1.0),
        thermal_relaxation_error(100.0, 80.0, np.nextafter(1.0, 2.0) + 1e-12),
        pauli_error([("X", 0.1), ("I", 0.9)]),
        pauli_error([("Z", 0.1), ("I", 0.9)]),
        pauli_error([("XI", 0.1), ("II", 0.9)]),
        pauli_error([("IX", 0.1), ("II", 0.9)]),
        coherent_unitary_error(rotation(0.1)),
        coherent_unitary_error(rotation(0.2)),
    ]
    require(
        len({ghost_residual.channel_key(error) for error in errors}) == len(errors), "two different errors share a key"
    )
    again = thermal_relaxation_error(100.0, 80.0, 1.0)
    require(ghost_residual.channel_key(again) == ghost_residual.channel_key(errors[0]), "equal errors have two keys")


def test_a_custom_gate_is_refused() -> None:
    from qiskit import QuantumCircuit
    from qiskit.circuit import Gate
    from qiskit_aer.noise import QuantumError

    gate = Gate("foo", 1, [])
    gate.definition = QuantumCircuit(1)
    gate.definition.x(0)
    circuit = QuantumCircuit(1)
    circuit.append(gate, [0])
    with pytest.raises(SystemExit, match="custom"):
        ghost_residual.channel_key(QuantumError([(circuit, 1.0)]))


def worker_of(_: Any) -> int:
    time.sleep(0.05)
    return os.getpid()


def test_the_pool_keeps_its_workers_when_the_number_of_laws_changes(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GOROROBA_WORKERS", "2")
    monkeypatch.setattr(parallel, "available_cpus", lambda: 2)
    monkeypatch.setattr(ghost_residual, "law", worker_of)
    parallel._shutdown()
    try:
        seen = [set(ghost_residual.pooled_laws([ITEM] * count)) for count in (2, 7, 3, 8)]
        require(len(set().union(*seen)) <= 2, "the pool started new workers")
        require(os.getpid() not in set().union(*seen), "a law ran in the parent")
    finally:
        parallel._shutdown()
