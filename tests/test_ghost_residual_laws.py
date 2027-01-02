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

import ghost_phase  # noqa: E402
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


def test_a_record_resumes_only_under_the_code_that_began_it(tmp_path: Path) -> None:
    path = tmp_path / "result.json"
    path.write_text('{"runs": {"old": {}}}', encoding="utf-8")
    require(ghost_residual.resumable(path, "a") == {"runs": {}}, "a record without a mark was resumed")
    require(ghost_residual.resumable(path, "a") == {"runs": {}}, "a run stopped before its first save kept old fits")
    path.write_text('{"runs": {"new": {}}}', encoding="utf-8")
    require(ghost_residual.resumable(path, "a") == {"runs": {"new": {}}}, "the same code did not resume")
    require(ghost_residual.resumable(path, "b") == {"runs": {}}, "other code resumed the record")


def test_the_phase_run_keeps_each_angle_until_it_ends(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    fitted: list[float] = []

    def stopping(item: tuple[str, float]) -> dict[str, Any]:
        if len(fitted) == 3:
            raise KeyboardInterrupt
        fitted.append(item[1])
        return {"phi": item[1], "log_likelihood": 0.0, "held": 0.0}

    def counting(item: tuple[str, float]) -> dict[str, Any]:
        fitted.append(item[1])
        return {"phi": item[1], "log_likelihood": 0.0, "held": 0.0}

    name = next(name for name in ghost_residual.RUNS if ghost_phase.SCAN_RUN in name)
    monkeypatch.setattr(ghost_phase, "scan", lambda model, row: {})
    monkeypatch.setattr(ghost_residual, "load_models", lambda: {name: None})
    path, digest = tmp_path / "phase.json", "a"
    monkeypatch.setattr(ghost_residual, "code_digest", lambda source: digest)
    total = sum(len(grid) for grid in ghost_phase.RUNS.values())
    for refit, expected in ((stopping, 3), (counting, total), (counting, 2 * total)):
        monkeypatch.setattr(ghost_phase, "refit", refit)
        if refit is stopping:
            with pytest.raises(KeyboardInterrupt):
                ghost_phase.run(path)
        else:
            ghost_phase.run(path)
        require(len(fitted) == expected, f"{len(fitted)} refits, {expected} expected")
    monkeypatch.setattr(ghost_phase, "refit", stopping)
    fitted.clear()
    with pytest.raises(KeyboardInterrupt):
        ghost_phase.run(path)
    digest = "b"
    monkeypatch.setattr(ghost_phase, "refit", counting)
    ghost_phase.run(path)
    require(len(fitted) == 3 + total, "angles of other code were kept")


def test_the_digest_holds_the_law_modules(tmp_path: Path) -> None:
    source = tmp_path / "source"
    source.write_text("a", encoding="utf-8")
    first = ghost_residual.code_digest(source)
    require(first == ghost_residual.code_digest(source), "the digest moves without a change")
    source.write_text("b", encoding="utf-8")
    require(first != ghost_residual.code_digest(source), "the digest ignores its input")
