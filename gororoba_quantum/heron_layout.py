"""Calibrated Heron crossover placements from the retained common routed pattern."""

from __future__ import annotations

import hashlib
import io
import json
import math
from pathlib import Path
from typing import Any

from qiskit import QuantumCircuit, qpy

import heron_crossover as hc
import packing

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "results/live/2026-11-30T191214.401663Z"
RECORD_DIGEST = "5fda4666e016303f4a4d563b4c48471a3024795ac54ff2625345404a026bdb76"
ISA_DIGEST = "8b96eaa6ccdc6a3dac6a2b60fbbe034aa7fe5d33179faf99d7a78755e8c92fd9"
OPERANDS = ("e1pe3", "e1pie3", "e1pe26", "e1pie26")


def checked(path: Path, digest: str) -> bytes:
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"digest mismatch: {path.name}")
    return data


def routed() -> tuple[dict[str, Any], dict[str, QuantumCircuit]]:
    """Retain the same physical fork and each member's own selector and output order."""
    record = json.loads(checked(SOURCE / "record.json", RECORD_DIGEST))
    circuits = qpy.load(io.BytesIO(checked(SOURCE / "isa.qpy", ISA_DIGEST)))
    members = {f"ckmap_{operand}_{sign}": None for operand in OPERANDS for sign in ("minus", "plus")}
    parts: dict[str, QuantumCircuit] = {}
    for pub, circuit in zip(record["execution_pubs"], circuits, strict=True):
        (component,) = pub["components"]
        name = component["member"]
        if name not in members:
            continue
        (register,) = component["registers_by_replica"][0]
        if name in parts or circuit.name != pub["name"] or circuit.cregs[0].name != register:
            raise ValueError("ambiguous routed member")
        wires, part = next(iter(hc.regions(circuit).items()))
        hc.require_fork(part)
        parts[name] = packing.split(circuit, register, wires, name)
    if parts.keys() != members.keys():
        raise ValueError("missing routed member")
    return record["policy"], {name: parts[name] for name in members}


def placements(
    runtime: Any, snap: Any, bodies: dict[str, QuantumCircuit], floor: float
) -> tuple[dict[str, Any], list[packing.Replica]]:
    """Apply the runner's primary-member score before optimizing on the complete physical graph."""
    reason = snap.ineligible_reason(None)
    if reason:
        raise ValueError(reason)
    if not 0 < floor <= 1:
        raise ValueError("invalid relative score")
    _, candidates, width = runtime._replica_candidates(snap, list(bodies.values()), 0.0)
    if width != 6 or not candidates or any(not math.isfinite(r.score) or r.score < 0 for r in candidates):
        raise ValueError("no scored six-wire candidates")
    graph = runtime.physical_cz_graph(snap)
    physical = {tuple(sorted(e)) for e in graph.edge_list()}
    candidates = sorted(candidates, key=lambda r: -r.score)
    best = candidates[0].score
    if best <= 0:
        raise ValueError("no positive layout score")
    ranked: dict[tuple[int, ...], packing.Replica] = {}
    for candidate in candidates:
        ranked.setdefault(tuple(candidate.qubits), candidate)

    def select(cut: float) -> list[tuple[int, ...]]:
        return hc.buffered_selection(
            snap.backend.num_qubits, physical, sorted(tile for tile, c in ranked.items() if c.score >= cut * best)
        )

    before = select(0)
    after = select(floor)
    picked = sorted((ranked[t] for t in after), key=lambda r: -r.score)
    return {
        "backend": snap.name,
        "calibration": snap.calibration,
        "pending": snap.pending_jobs,
        "operational": snap.operational,
        "before_floor": len(before),
        "after_floor": len(after),
        "best": best,
        "relative_floor": floor,
        "witness": [{"wires": r.qubits, "relative_score": r.score / best} for r in picked],
    }, picked
