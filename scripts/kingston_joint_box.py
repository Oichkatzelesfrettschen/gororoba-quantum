"""Offline within-shot selector distributions. No provider or hardware entry point."""

import argparse
import itertools
import json
import math
from typing import Any

import kingston_box_blocks as blocks
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

box = blocks.box
FILE = box.CASE.with_name("kingston-joint.json")
EDGES = ((151, 138), (109, 118), (67, 66), (53, 52))
ROLES = ("center", "shift", "null", "plant")
WORDS = np.arange(16)
SIGNS = 1 - 2 * ((WORDS[:, None] >> np.arange(4)) & 1)
N = next(n for n in (256, 512, 1024) if math.sqrt(2 * math.log(3200) / n) < 0.13)


def independent(means: np.ndarray) -> np.ndarray:
    return np.prod((1 + SIGNS * means) / 2, axis=1)


def summary(p: np.ndarray) -> dict[str, Any]:
    if p.shape != (16,) or not np.isfinite(p).all() or min(p) < 0 or abs(sum(p) - 1) > 1e-9:
        raise ValueError("invalid law")
    m = p @ SIGNS
    cov = p @ (SIGNS[:, 0] * SIGNS[:, 1]) - m[0] * m[1]
    separate = (2 - m[0] ** 2 - m[1] ** 2) / 4
    lower = -1 + abs(m[0] + m[1]) - m[0] * m[1]
    upper = 1 - abs(m[0] - m[1]) - m[0] * m[1]
    return {
        "bounds": [round(float(lower), 8), round(float(upper), 8)],
        "means": m.round(8).tolist(),
        "covariance": round(float(cov), 8),
        "separate_variance": round(float(separate), 8),
        "paired_variance": round(float(separate - cov / 2), 8),
        "readable": bool(m[0] > 0.15 and m[1] < -0.75 and abs(m[2]) < 0.20 and m[3] > 0.75),
        "flag": bool(abs(cov) > 0.05),
    }


def faults(p: np.ndarray) -> dict[str, Any]:
    # An extra flip on each primary selector has probability 0.08 in all three channels.
    out = {}
    for name, both in (("independent", 0.08**2), ("shared", 0.08), ("exclusive", 0.0)):
        law = (0.84 + both) * p + (0.08 - both) * (p[WORDS ^ 1] + p[WORDS ^ 2]) + both * p[WORDS ^ 3]
        out[name] = summary(law)
    swap = WORDS ^ (((WORDS ^ (WORDS >> 1)) & 1) * 3)
    copied = (WORDS & 11) | ((WORDS & 1) << 2)
    out["null_copy"] = summary(np.bincount(copied, weights=p, minlength=16))
    out["swap"] = summary(p[swap])
    out["erased"] = summary(np.full(16, 1 / 16))
    return out


def read_counts(counts: list[int]) -> dict[str, Any]:
    """Cells indexed by the integer value of the four-bit word, with center in bit zero."""
    if len(counts) != 16 or any(type(x) is not int or x < 0 for x in counts) or sum(counts) != N:
        raise ValueError("missing selector counts")
    return {"counts": counts, **summary(np.array(counts) / N)}


def capture(timing: str) -> list[int]:
    """Require one common scheduled capture interval on the four selector wires."""
    names = {f"measure_{q}" for q, _ in EDGES}
    entries = [line.split(",") for line in timing.splitlines() if line.endswith(",capture")]
    taken = [row for row in entries if row[1] in names]
    windows = {(int(row[3]), int(row[4])) for row in taken}
    if len(taken) != 4 or {row[1] for row in taken} != names or len(windows) != 1:
        raise ValueError("unmatched capture")
    start, length = windows.pop()
    if start < 0 or length <= 0:
        raise ValueError("invalid capture")
    return [start, length]


def history() -> list[dict[str, Any]]:
    out = []
    for i in (6, 11, 33, 57, 78, 91, 98, 113):
        raw = (blocks.RAW / f"pub_{i:02}.json").read_bytes()
        pub = json.loads(raw)
        if pub["pub_index"] != i:
            raise ValueError("wrong historical PUB")
        bits = []
        for r in range(4):
            reg = pub["registers"][f"g0_r{r}_c"]
            seq = np.asarray(reg["bitstrings"], dtype="S6")
            if reg["num_bits"] != 6 or reg["num_shots"] != 4096 or seq.shape != (4096,):
                raise ValueError("wrong historical shape")
            bits.append(seq.view("u1").reshape(-1, 6)[:, -1].astype(int) - 48)
        words = np.stack(bits, axis=1) @ (1 << np.arange(4))
        hist = np.bincount(words, minlength=16)
        matrix = np.cov(SIGNS[words], rowvar=False, ddof=0)
        out.append(
            {
                "pub": i,
                "capture_dt": capture(pub["metadata"]["compilation"]["scheduler_timing"]["timing"]),
                "sha256": box.digest(raw),
                "cells": hist.tolist(),
                "covariances": matrix[np.triu_indices(4, 1)].round(8).tolist(),
            }
        )
    return out


def compile_case() -> dict[str, Any]:
    case = blocks.focus.replay()
    cal = json.loads(box.CAL.read_bytes())
    target = box.build_target(cal)
    vectors = box.contrasts(case["bins"])
    means = np.array([box.unit(z) @ box.unit(h) for z, h in (vectors[key] for key in ROLES)])
    logical = QuantumCircuit(8, 4)
    for r, key in enumerate(ROLES):
        arm = box.circuit(*vectors[key], 0, "X").remove_final_measurements(inplace=False)
        logical.compose(arm, qubits=[2 * r, 2 * r + 1], inplace=True)
    p = Statevector.from_instruction(logical).probabilities([0, 2, 4, 6])
    if np.max(abs(p - independent(means))) > 1e-9:
        raise ValueError("product law mismatch")
    logical.barrier()
    logical.measure([0, 2, 4, 6], range(4))
    rows = []
    for j in range(4):
        edges = EDGES[j:] + EDGES[:j]
        layout = list(itertools.chain.from_iterable(edges))
        physical = QuantumCircuit(target.num_qubits, 4)
        physical.compose(logical, qubits=layout, clbits=list(range(4)), inplace=True)
        serial = sum(target["reset"][(q,)].duration for q in layout)
        ops = []
        for item in physical.data:
            name = item.operation.name
            wires = tuple(physical.find_bit(q).index for q in item.qubits)
            bits = [physical.find_bit(c).index for c in item.clbits]
            if name != "barrier":
                if not target.instruction_supported(operation_name=name, qargs=wires):
                    raise ValueError("unsupported layout")
                serial += target[name][wires].duration
            ops.append([name, wires, bits, [round(float(x), 12) for x in item.operation.params]])
        predicted = []
        for m, (q, _) in zip(means, edges, strict=True):
            read = cal["qubits"][q]
            predicted.append(read["e01"] - read["e10"] + (1 - read["e01"] - read["e10"]) * m)
        law = independent(np.array(predicted))
        rows.append(
            {
                "layout": layout,
                "isa": blocks.focus.binding(ops),
                "serial_ns": round(serial * 1e9),
                "depth": physical.depth(),
                "law": law.round(10).tolist(),
                "assignment": summary(law),
                "faults": faults(law),
            }
        )
    # Count resets, serial gate durations, 250 us repetition, five seconds fixed and the entire
    # prior chunk residual per item amortized over its 138 items as extra stress.
    timing = blocks.archive()
    stress = (
        5
        + len(rows) * timing["residual_ns"] / timing["pubs"] / 1e9
        + N * sum(250000 + r["serial_ns"] for r in rows) / 1e9
    )
    if (
        len(rows) != 4
        or len(set(layout)) != 8
        or N * len(rows) > 4096
        or logical.count_ops()["cz"] != 8
        or stress > 7
        or stress / 60 > 0.12
    ):
        raise ValueError("over budget")
    return {
        "schema": "kingston-joint-v1",
        "live_ceiling": 0,
        "shots_per_placement": N,
        "archive": box.CASE_HASH,
        "roles": list(ROLES),
        "ideal": independent(means).round(10).tolist(),
        "gate_counts": dict(logical.count_ops()),
        "stress_s": round(stress, 8),
        "standard_ru": round(stress / 60, 8),
        "placements": rows,
        "historical": history(),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = compile_case()
    if args.check:
        if json.loads(FILE.read_bytes()) != data:
            raise ValueError("case differs")
        print("Four offline placements verified. No acquisition.")
    else:
        print(json.dumps(data, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
