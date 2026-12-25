"""Loss on the center qubit of the first Garnet star, fitted to its coupler circuits and scored on its kernel circuits.

Reads the two retained jobs of the coupler check (scripts/iqm_link_check.py). Each model is fitted to the 64 coupler and
star circuits alone, by the full outcome distributions, and then scored on the 80 framed kernel circuits:

- couplers: loss and dephasing per CZ, and T1 and T2 of the three leaves;
- center pulses: also a loss per quarter turn of the center;
- center dropout: also a share of shots in which the center has left its two qubit levels before the first CZ;
- dropout and leakage: also a move of the center out of |11> at each CZ, and a return.

A center outside the qubit levels reads 1, ignores its pulses, and a CZ with it leaves the neighbor dephased. The start
is a stand-in for an early event: these circuits do not place it in time, and the readout circuits exclude it before the
first pulse. A loss per center pulse and a loss of the center per CZ enter all circuits in nearly one ratio and are not
separable.

Usage: "$PYTHON" scripts/iqm_center_dropout.py (--fit | --check) [--out FILE]
--fit fits the models and writes the record; --check recomputes every figure of the record from its parameters.
"""

from __future__ import annotations

import argparse
import copy
import json
import math
import sys
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_link_check as link  # noqa: E402

import coupler_probe_analysis as probe  # noqa: E402
import parallel  # noqa: E402

Array = np.ndarray[Any, np.dtype[Any]]
Circuit = dict[str, Any]
RUNS = [
    ROOT / "results/iqm/runs/2026-12-25T183454Z-garnet-a5-kernel-link-check-garnet-check-a",
    ROOT / "results/iqm/runs/2026-12-25T183907Z-garnet-a5-kernel-link-check-garnet-check-b",
]
RECORD = ROOT / "docs/evidence/iqm-garnet-center-dropout/result.json"
SCHEMA = "iqm-center-dropout-v1"
CENTER, LEAVES = 2, (0, 1, 3)
SLOT = {0: 0, 1: 1, 3: 2}  # bit of each leaf in the block of the absent center
BITS = np.array([[i >> q & 1 for i in range(16)] for q in range(4)])
LEAF_BITS = np.array([[i >> n & 1 for i in range(8)] for n in range(3)])
TO_LEAVES = np.array([sum((i >> q & 1) << SLOT[q] for q in LEAVES) for i in range(16)])
READS_ONE = np.array([sum((i >> SLOT[q] & 1) << q for q in LEAVES) + (1 << CENTER) for i in range(8)])

BOUNDS = {  # start, least, greatest; times in microseconds, dephasing as 1 - kept coherence
    "cz": (0.02, 0.0, 0.3),
    "t1": (15.0, 0.5, 200.0),
    "t2": (8.0, 0.3, 200.0),
    "leaf": (0.005, 0.0, 0.3),
    "center": (0.005, 0.0, 0.3),
    "pair": (0.005, 0.0, 0.3),
    "pulse": (0.002, 0.0, 0.2),
    "dropout": (0.05, 0.0, 0.9),
    "leak": (0.02, 0.0, 0.5),
    "return": (0.05, 0.0, 0.9),
}
COUPLERS = [f"{kind}:{q}" for kind in ("cz", "t1", "t2", "leaf", "center", "pair") for q in LEAVES]
MODELS = {
    "couplers": COUPLERS,
    "center pulses": [*COUPLERS, "pulse"],
    "center dropout": [*COUPLERS, "pulse", "dropout"],
    "dropout and leakage": [*COUPLERS, "pulse", "dropout", *(f"leak:{q}" for q in LEAVES), "return"],
}


@dataclass
class Errors:
    """Errors of one star; the lists run over QB13, QB3, QB8 (center), QB9."""

    t1: list[float]
    t2: list[float]
    prx: list[float]
    cz: dict[int, float]
    readout: list[tuple[float, float]]
    quarter: float
    cz_time: float
    dropout: float = 0.0
    back: float = 0.0
    leak: dict[int, float] = field(default_factory=lambda: dict.fromkeys(LEAVES, 0.0))
    kept: dict[int, list[float]] = field(default_factory=lambda: {q: [1.0, 1.0, 1.0] for q in LEAVES})

    def with_values(self, values: dict[str, float]) -> Errors:
        out = copy.deepcopy(self)
        for name, value in values.items():
            kind, _, where = name.partition(":")
            q = int(where) if where else CENTER
            if kind in ("t1", "t2"):
                getattr(out, kind)[q] = value * 1e-6
            elif kind in ("leaf", "center", "pair"):
                out.kept[q][("leaf", "center", "pair").index(kind)] = 1 - value
            elif kind == "pulse":
                out.prx[CENTER] = value
            elif kind == "dropout":
                out.dropout = value
            elif kind == "return":
                out.back = value
            else:
                {"cz": out.cz, "leak": out.leak}[kind][q] = value
        return out


def turned(rho: Array, gate: Array, bit: int) -> Array:
    """A gate per circuit on one bit; the first axis runs over circuits."""
    batch, size, low = rho.shape[0], rho.shape[1], 2**bit
    high = size // (2 * low)
    rho = np.einsum("bij,bajck->baick", gate, rho.reshape(batch, high, 2, low, size)).reshape(batch, size, size)
    rho = np.einsum("bij,bkajc->bkaic", gate.conj(), rho.reshape(batch, size, high, 2, low))
    return np.asarray(rho.reshape(batch, size, size))


def mixed(rho: Array, bit: int, share: float) -> Array:
    index = np.arange(rho.shape[1])
    flip, value = index ^ (1 << bit), index >> bit & 1
    same = value[:, None] == value[None, :]
    return np.asarray((1 - share) * rho + share * np.where(same, (rho + rho[:, flip][:, :, flip]) / 2, 0))


def waited(rho: Array, bit: int, time: float, t1: float, t2: float) -> Array:
    value = np.arange(rho.shape[1]) >> bit & 1
    low = np.flatnonzero(value == 0)
    high = low + 2**bit
    fall = 1 - math.exp(-time / t1)
    out = rho * np.where(value[:, None] != value[None, :], math.exp(-time / min(t2, 2 * t1)), 1.0)
    out[:, low[:, None], low] += fall * rho[:, high[:, None], high]
    out[:, high[:, None], high] *= 1 - fall
    return np.asarray(out)


def differ(bits: Array, kept: float) -> Array:
    return np.where(bits[:, None] != bits[None, :], kept, 1.0)


def distributions(steps: Sequence[tuple[str, tuple[int, ...]]], gates: list[Array | None], errors: Errors) -> Array:
    """Outcome shares over the 16 states, by circuit, of circuits with one sequence of steps.

    rho holds the shots with the center in its qubit levels, away (over the leaves alone) the others."""
    batch = next(g.shape[0] for g in gates if g is not None)
    rho, away = np.zeros((batch, 16, 16), dtype=complex), np.zeros((batch, 8, 8), dtype=complex)
    rho[:, 0, 0], away[:, 0, 0] = 1 - errors.dropout, errors.dropout
    clock = [0.0] * 4

    def until(q: int, time: float) -> None:
        nonlocal rho, away
        if time - clock[q] > 1e-12:
            rho = waited(rho, q, time - clock[q], errors.t1[q], errors.t2[q])
            if q != CENTER:
                away = waited(away, SLOT[q], time - clock[q], errors.t1[q], errors.t2[q])
        clock[q] = time

    for (name, qubits), gate in zip(steps, gates, strict=True):
        start = max(clock[q] for q in qubits)
        for q in qubits:
            until(q, start)
        if gate is not None:
            q = qubits[0]
            rho = mixed(turned(rho, gate, q), q, errors.prx[q])
            if q != CENTER:
                away = mixed(turned(away, gate, SLOT[q]), SLOT[q], errors.prx[q])
            clock[q] = start + errors.quarter
            continue
        if name != "cz":
            raise ValueError(f"no rule for {name}")
        q = qubits[0] if qubits[1] == CENTER else qubits[1]
        x, c, alone = BITS[q], BITS[CENTER], LEAF_BITS[SLOT[q]]
        sign = 1.0 - 2.0 * (x * c)
        rho = rho * np.outer(sign, sign)
        away = away * differ(alone, 0.0)
        if errors.leak[q] > 0:
            both = np.flatnonzero(x * c == 1)
            target = TO_LEAVES[both - 2**q]
            moved = errors.leak[q] * rho[:, both[:, None], both]
            stay = np.where(x * c == 1, math.sqrt(1 - errors.leak[q]), 1.0)
            rho = rho * np.outer(stay, stay)
            away[:, target[:, None], target] += moved
        if errors.leak[q] > 0 or errors.back > 0:
            share = 1 - math.exp(-2 * errors.cz_time / errors.t1[CENTER]) + errors.back
            rho[:, READS_ONE[:, None], READS_ONE] += share * away
            away = (1 - share) * away
        rho = (1 - errors.cz[q]) * rho + errors.cz[q] * mixed(mixed(rho, q, 1.0), CENTER, 1.0)
        away = mixed(away, SLOT[q], errors.cz[q])
        for bits, kept in zip((x, c, x ^ c), errors.kept[q], strict=True):
            rho = rho * differ(bits, kept)
        away = away * differ(alone, errors.kept[q][0] * errors.kept[q][2])
        for z in qubits:
            clock[z] = start + errors.cz_time
    end = max(clock)
    for q in range(4):
        until(q, end)
    law = np.real(np.einsum("bii->bi", rho)).copy()
    law[:, READS_ONE] += np.real(np.einsum("bii->bi", away))
    for q in range(4):
        up, down = errors.readout[q]
        other = law[:, np.arange(16) ^ (1 << q)]
        law = np.where(BITS[q] == 0, (1 - up) * law + down * other, (1 - down) * law + up * other)
    return np.asarray(law)


@dataclass
class Family:
    """Circuits with one sequence of steps."""

    steps: tuple[tuple[str, tuple[int, ...]], ...]
    gates: list[Array | None]
    names: list[str]
    measured: list[tuple[int, ...]]


def families(circuits: list[Circuit], patch: Sequence[str]) -> list[Family]:
    grouped: dict[Any, list[Circuit]] = {}
    for circuit in circuits:
        steps = tuple(
            (s["name"], tuple(patch.index(q) for q in s["locus"]))
            for s in circuit["instructions"]
            if s["name"] != "measure"
        )
        grouped.setdefault(steps, []).append(circuit)
    out = []
    for steps, rows in grouped.items():
        plays = [[s for s in c["instructions"] if s["name"] != "measure"] for c in rows]
        gates: list[Array | None] = []
        for n, (name, _) in enumerate(steps):
            if name != "prx":
                gates.append(None)
                continue
            angle = np.array([p[n]["args"]["angle"] for p in plays])
            phase = np.array([p[n]["args"]["phase"] for p in plays])
            off = -1j * np.exp(-1j * phase) * np.sin(angle / 2)
            gates.append(np.array([[np.cos(angle / 2), off], [-off.conj(), np.cos(angle / 2)]]).transpose(2, 0, 1))
        read = [
            tuple(patch.index(q) for s in c["instructions"] if s["name"] == "measure" for q in s["locus"]) for c in rows
        ]
        out.append(Family(steps, gates, [c["name"] for c in rows], read))
    return out


def shares(rows: list[Family], errors: Errors) -> dict[str, Array]:
    out = {}
    for one in rows:
        for name, law, read in zip(one.names, distributions(one.steps, one.gates, errors), one.measured, strict=True):
            out[name] = np.bincount(
                sum(BITS[q] << n for n, q in enumerate(read)), weights=law, minlength=2 ** len(read)
            )
    return out


@dataclass
class Data:
    counts: dict[str, Array]
    order: list[list[str]]
    probes: list[Circuit]
    kernel: list[Circuit]
    patch: tuple[str, ...]
    errors: Errors  # published loss, measured readout


def load(runs: list[Path] | None = None) -> Data:
    runs = runs or RUNS
    found = link.read_runs(runs, link.CASE_DIR)
    device = link.device_of(runs[0])
    counts: dict[str, Array] = {}
    probes: list[Circuit] = []
    kernel: list[Circuit] = []
    order: list[list[str]] = []
    for n, job in enumerate(link.JOBS):
        table, circuits = found[job][:2]
        counts |= {f"{name}@{n}": value for name, value in table.items()}
        named = [{**c, "name": f"{c['name']}@{n}"} for c in circuits]
        order.append([c["name"] for c in named])
        probes += [c for c in named if c["name"].startswith(("link", "star"))]
        kernel += [c for c in named if probe.is_kernel(c["name"]) and "-f" in c["name"]]
    readout = [(float(up), float(down)) for up, down in probe.readout_of(counts, 4)]
    times = (list(device.t1), list(device.t2), list(device.prx))
    errors = Errors(*times, dict(device.cz), readout, device.quarter, device.cz_time)
    return Data(counts, order, probes, kernel, tuple(device.patch), errors)


def fit(item: tuple[Data, str]) -> dict[str, float]:
    from scipy.optimize import least_squares

    data, model = item
    names = MODELS[model]
    start, least, greatest = np.array([BOUNDS[n.partition(":")[0]] for n in names]).T
    rows = families(data.probes, data.patch)

    def residual(x: Array) -> Array:
        errors = data.errors.with_values(dict(zip(names, x * start, strict=True)))
        parts = []
        for name, law in shares(rows, errors).items():
            shots = data.counts[name].sum()
            seen = data.counts[name] / shots
            parts.append((seen - law) / np.sqrt(np.maximum(seen, 2 / shots) / shots))
        return np.concatenate(parts)

    bounds = (least / start, greatest / start)
    found = least_squares(residual, np.ones(len(names)), bounds=bounds, diff_step=1e-3, max_nfev=150, ftol=1e-5)
    if found.status <= 0:
        raise RuntimeError(f"{model}: no convergence after {found.nfev} evaluations")
    return {n: round(float(v), 5) for n, v in zip(names, found.x * start, strict=True)}


def pearson(counts: Array, law: Array) -> float:
    return float(((counts - counts.sum() * law) ** 2 / (counts.sum() * np.maximum(law, 1e-9))).sum())


def center_excess(data: Data, laws: dict[str, Array]) -> list[Array]:
    """Per job, in the order played, the seen less the modeled share of wrong readings of the center."""
    out = []
    ideal = {c["name"]: probe.ideal_bits(c, data.patch)[CENTER] for c in data.probes}
    for names in data.order:
        rows = []
        for name in names:
            if name in ideal:
                wrong = BITS[CENTER] != ideal[name]
                rows.append(float((data.counts[name] / data.counts[name].sum() - laws[name])[wrong].sum()))
        out.append(np.array(rows))
    return out


def scored(data: Data, parameters: dict[str, dict[str, float]]) -> dict[str, Any]:
    probes, kernel = families(data.probes, data.patch), families(data.kernel, data.patch)
    out: dict[str, Any] = {"models": {}, "cells": {}}
    sums: dict[str, dict[str, float]] = {}
    for model, values in parameters.items():
        errors = data.errors.with_values(values)
        near, far = shares(probes, errors), shares(kernel, errors)
        sums[model] = {n: pearson(data.counts[n], law) for n, law in far.items()}
        remainder = []
        for n in range(len(link.JOBS)):
            mine = {k: v for k, v in far.items() if k.endswith(f"@{n}")}
            law = probe.kernel_contrast(mine, "f")
            seen = probe.kernel_contrast({k: data.counts[k] / data.counts[k].sum() for k in mine}, "f")
            remainder.append({o: round(math.log(law[o] / seen[o]), 3) for o in sorted(law)})
        excess = center_excess(data, near)
        out["models"][model] = {
            "parameters": values,
            "probe_sum": round(sum(pearson(data.counts[n], law) for n, law in near.items())),
            "probe_freedom": 15 * len(near) - len(values),
            "kernel_log_loss_left": remainder,
            "center_scatter": [round(float(e.std()), 3) for e in excess],
            "center_neighbor_correlation": [round(float(np.corrcoef(e[:-1], e[1:])[0, 1]), 2) for e in excess],
        }
    zeros = [v for k, v in data.counts.items() if k.startswith("read-") and k.split("-")[1][CENTER] == "0"]
    ones = [float(v[BITS[CENTER] == 1].sum() / v.sum()) for v in zeros]
    out["center_reads_one_without_cz"] = [round(float(np.mean(ones)), 4), round(max(ones), 4)]
    ranked = list(parameters)
    for operand in ("s124", "s808"):
        for n in range(len(link.JOBS)):
            names = [k for k in sums[ranked[0]] if k.startswith(operand) and k.endswith(f"@{n}")]
            table = {m: np.array([sums[m][k] for k in names]) for m in ranked}
            falls = {}
            for before, after in zip(ranked[:-1], ranked[1:], strict=True):
                step = table[before] - table[after]
                falls[f"{before} to {after}"] = [round(step.sum()), round(step.std() * math.sqrt(len(step)))]
            totals = {m: round(v.sum()) for m, v in table.items()}
            out["cells"][f"{operand} {list(link.JOBS)[n]}"] = {"circuits": len(names), "sums": totals, "falls": falls}
    return out


def record(parameters: dict[str, dict[str, float]], data: Data) -> str:
    body = {"schema": SCHEMA, "runs": [str(r.relative_to(ROOT)) for r in RUNS], **scored(data, parameters)}
    return json.dumps(body, indent=1) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--fit", action="store_true")
    action.add_argument("--check", action="store_true")
    parser.add_argument("--out", type=Path, default=RECORD)
    args = parser.parse_args()
    data = load()
    if args.fit:
        found = parallel.ordered_map(fit, [(data, model) for model in MODELS], min_items=1)
        args.out.write_text(record(dict(zip(MODELS, found, strict=True)), data), encoding="utf-8")
        return 0
    held = args.out.read_text(encoding="utf-8")
    if record({m: row["parameters"] for m, row in json.loads(held)["models"].items()}, data) != held:
        print(f"{args.out}: differs from the recomputation", file=sys.stderr)
        return 1
    print(f"{args.out.name}: every figure recomputed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
