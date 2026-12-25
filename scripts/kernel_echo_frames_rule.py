"""Decision rule and simulated rates of the echo-by-frame job on ibm_kingston (gororoba_quantum/kernel_echo_frames.py).

Per operand the job crosses echo pulses (off, on) with the form of the circuits (one fixed form, random Pauli frames)
on every placement. The exact reading x fixes the ratio of the complex and the real contrast, so

    e = (1 - t) c_C - (1 + t) c_R,   t = (x - 8) / 8

is 0 without an error that favors one of them; the reading lies 8 e / (c_C + c_R) off x. Such errors change sign from
one placement to the next, and their mean over the placements hides them. The rule therefore reads the mean square of e
over the placements, as the product of e from two halves of the job: the two copies of the fixed form, or four frames
each. Counting noise and the scatter between frames have mean 0 in that product.

The contrast c_C + c_R gives a second reading of the same counts: an error that turns the phases lowers it on every
placement, whatever its sign, and an echo or the mean over frames restores a part of it.

simulate plants errors in a density matrix of the six wires: depolarizing gates, T1 and T2 at all times, a steady
frequency offset per wire and a ZZ coupling per edge (the errors of a wait), and a phase per cz (an error of a gate).
Exploratory.

--run reads a collected job in place of the simulation: the law of each circuit on each placement in collect.json.

Usage: "$PYTHON" scripts/kernel_echo_frames_rule.py [--trials N | --run DIRECTORY] [--placements N] [--out FILE]
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import kernel_echo_frames as family  # noqa: E402
import law_encoding  # noqa: E402
import parallel  # noqa: E402

Array = np.ndarray[Any, np.dtype[Any]]
SEEN, READABLE = 3.0, 0.1  # standard errors of a mean square, and the least contrast of a cell that is read
NOISE = 1.54  # variance of equal circuits over shot noise, as in the Garnet runs
FEWEST = 5  # placements
ASSIGNED = 0.9  # least share of right readings of every wire of a placement
LEAST_GAIN = 0.02  # of the contrast; the pulses of an echo alone move it by less
SIMULATION_SEED = 46769  # index 59 of docs/evidence/anu_qrng/draw-2026-12-23T170048Z.json
CELLS = [(echo, form) for echo in family.ECHOES for form in ("fixed", "random")]
FORMS = {"fixed": [f"c{n}" for n in range(family.COPIES)], "random": [f"f{n}" for n in range(family.FRAMES)]}
DT = 4e-9


def halves(counts: list[dict[str, Array]], operand: str, echo: str, form: str) -> tuple[Array, Array, Array, Array]:
    """The imbalance e of both halves of a cell (placement, half), its variance, and the contrast per placement with
    its variance."""
    wires, t = family.selector_wires(), (family.EXACT[operand] - 8) / 8
    names = np.array(FORMS[form]).reshape(2, -1)
    weights = np.array([1 - t, -(1 - t), -(1 + t), 1 + t])  # complex minus and plus, real minus and plus
    p, shots = [], 0.0
    for one in counts:
        rows = [
            [[one[family.label(operand, k, s, echo, f)] for f in half] for k in family.KINDS for s in family.SIGNS]
            for half in names
        ]
        keys = [(operand, k, s) for k in family.KINDS for s in family.SIGNS]
        p.append(
            [
                [
                    np.mean([family.selector_zero(v, wires[key]) for v in cell])
                    for key, cell in zip(keys, r, strict=True)
                ]
                for r in rows
            ]
        )
        shots = float(np.mean([v.sum() for r in rows for cell in r for v in cell]))
    freq = np.array(p)
    pooled = freq.mean(1, keepdims=True)
    variance = NOISE * (weights**2 * pooled * (1 - pooled)).sum(2) / (shots * names.shape[1])
    signal = freq.mean(1) @ np.array([1, -1, 1, -1])
    spread = NOISE * (pooled * (1 - pooled)).sum((1, 2)) / (2 * shots * names.shape[1])
    return freq @ weights, np.repeat(variance, 2, axis=1), signal, spread


def square(e: Array, variance: Array) -> tuple[float, float]:
    """Mean over the placements of the product of the halves, and its error for these placements."""
    product, v = e.prod(1), variance[:, 0]
    return float(product.mean()), math.sqrt(float((2 * v * np.clip(product, 0, None) + v**2).sum())) / len(e)


def judge(counts: list[dict[str, Array]]) -> dict[str, Any]:
    """counts: one dict of outcome counts by circuit name per placement."""
    if len(counts) < FEWEST:
        raise ValueError(f"{len(counts)} placements, fewer than {FEWEST}")
    out: dict[str, Any] = {}
    for operand in family.EXACT:
        cells = {cell: halves(counts, operand, *cell) for cell in CELLS}
        mean = {cell: square(e, v) for cell, (e, v, _, _) in cells.items()}
        level = {cell: (float(s.mean()), math.sqrt(float(w.sum())) / len(s)) for cell, (_, _, s, w) in cells.items()}
        level = {cell: (abs(value), error) for cell, (value, error) in level.items()}
        contrast = {cell: value for cell, (value, _) in level.items()}
        out[operand] = {
            "verdict": verdict(mean, contrast),
            "gain": gain(level),
            "square": {" ".join(c): [round(x, 6) for x in v] for c, v in mean.items()},
            "contrast": {" ".join(c): [round(x, 4) for x in v] for c, v in level.items()},
        }
    return out


def verdict(mean: dict[tuple[str, str], tuple[float, float]], contrast: dict[tuple[str, str], float]) -> str:
    """What takes away at least half of the mean square of the plain cell (echo off, fixed form), by SEEN errors."""
    plain, error = mean[("off", "fixed")]
    if plain < SEEN * error:
        return "quiet" if contrast[("off", "fixed")] >= READABLE else "unread"

    def removes(cell: tuple[str, str]) -> bool:
        value, own = mean[cell]
        readable = contrast[cell] >= READABLE  # a cell without a signal has no imbalance either
        return readable and plain - value >= SEEN * math.hypot(error, own) and value <= plain / 2

    echo, frames = removes(("on", "fixed")), removes(("off", "random"))
    if echo or frames:
        return "either" if echo and frames else "echo" if echo else "frames"
    return "both together" if removes(("on", "random")) else "neither"


def gain(level: dict[tuple[str, str], tuple[float, float]]) -> str:
    """Which factor alone raises the contrast of the plain cell, by SEEN errors and LEAST_GAIN."""
    plain, error = level[("off", "fixed")]

    def raises(cell: tuple[str, str]) -> bool:
        value, own = level[cell]
        return value - plain >= max(SEEN * math.hypot(error, own), LEAST_GAIN)

    echo, frames = raises(("on", "fixed")), raises(("off", "random"))
    return "both" if echo and frames else "echo" if echo else "frames" if frames else "none"


# Planted errors: detuning in kHz per wire and zz in kHz per edge (standard deviations over devices), phase in rad per
# cz (leaf, center and conditional), all drawn anew for each placement.
PLANTED: dict[str, dict[str, float]] = {
    "gate and relaxation errors alone": {},
    "waits: offsets of 20 kHz": {"detuning": 20.0},
    "waits: ZZ of 40 kHz": {"zz": 40.0},
    "gates: phases of 0.04 rad": {"phase": 0.04},
    "waits and gates": {"detuning": 15.0, "phase": 0.03},
}
POOL = 24  # simulated placements per cause, from which each trial draws its placements
T1, T2, SX_LOSS, CZ_LOSS, READ = 250e-6, 150e-6, 2.5e-4, 2.5e-3, 0.008
SIZE = 2**family.WIRES
BITS = np.array([[(i >> q) & 1 for i in range(SIZE)] for q in range(family.WIRES)])
Z = 1 - 2 * BITS


def gate_on(rho: Array, gate: Array, wire: int) -> Array:
    low, high = 2**wire, 2 ** (family.WIRES - 1 - wire)
    rho = np.einsum("ij,ajb->aib", gate, rho.reshape(high, 2, low * SIZE)).reshape(SIZE * high, 2, low)
    return np.asarray(np.einsum("ij,ajb->aib", gate.conj(), rho).reshape(SIZE, SIZE))


def mixed(rho: Array, wire: int, share: float) -> Array:
    """Depolarizing share on one wire, written on the blocks of its bit."""
    flip = np.arange(SIZE) ^ (1 << wire)
    same = BITS[wire][:, None] == BITS[wire][None, :]
    return np.asarray((1 - share) * rho + share * np.where(same, (rho + rho[np.ix_(flip, flip)]) / 2, 0))


def noisy_law(item: tuple[Any, dict[str, Array]]) -> Array:
    circuit, errors = item
    rho = np.zeros((SIZE, SIZE), dtype=complex)
    rho[0, 0] = 1
    differ = BITS[:, :, None] != BITS[:, None, :]
    rate = (
        Z.T @ errors["detuning"]
        + sum(z * Z[a] * Z[b] for z, (a, b) in zip(errors["zz"], family.EDGES, strict=True)) / 2
    )
    turn = np.pi * (rate[:, None] - rate[None, :])
    fade = differ.sum(0) / T2
    clock = np.zeros(family.WIRES)
    now = 0.0

    def until(time: float) -> None:
        nonlocal rho, now
        if time > now:
            step = (time - now) * DT
            rho = rho * np.exp(-1j * turn * step - fade * step)
            now = time

    # A wire's instruction starts at that wire's clock, so the instructions run in order of their start.
    timed: list[tuple[float, int, str, list[int], Any]] = []
    for step in circuit.data:
        name, wires = step.operation.name, [circuit.find_bit(q).index for q in step.qubits]
        start = float(clock[wires].max())
        timed.append((start, len(timed), name, wires, step.operation))
        spent = {"sx": family.SX_DT, "x": family.SX_DT, "cz": family.CZ_DT}
        clock[wires] = start + (step.operation.duration if name == "delay" else spent.get(name, 0))
    for start, _, name, wires, operation in sorted(timed, key=lambda t: t[:2]):
        if name in ("delay", "measure"):
            continue
        until(start)
        if name == "barrier":
            continue
        if name == "cz":
            a, b = wires
            leaf, center, joint = errors["phase"][family.EDGES.index((min(a, b), max(a, b)))]
            angle = leaf * BITS[max(a, b)] + center * BITS[min(a, b)] + (np.pi + joint) * BITS[a] * BITS[b]
            spin = np.exp(1j * angle)
            rho = rho * np.outer(spin, spin.conj())
            both = mixed(mixed(rho, a, 1.0), b, 1.0)
            rho = (1 - CZ_LOSS) * rho + CZ_LOSS * both
            continue
        rho = gate_on(rho, np.asarray(operation.to_matrix()), wires[0])
        if name != "rz":
            rho = mixed(rho, wires[0], SX_LOSS)
    until(float(clock.max()))
    law = np.real(np.diag(rho)).copy()
    for wire in range(family.WIRES):
        law = (1 - READ) * law + READ * law[np.arange(SIZE) ^ (1 << wire)]
    return np.asarray(np.clip(law, 0, None) / law.sum())


def simulate(trials: int, placements: int) -> dict[str, Any]:
    rows = [c for c in family.circuits() if not c.name.startswith(family.READ)]
    draws = np.random.default_rng(SIMULATION_SEED)
    out = {}
    for name, cause in PLANTED.items():
        placed = [
            {
                "detuning": 1e3 * cause.get("detuning", 0.0) * draws.normal(size=family.WIRES),
                "zz": 1e3 * cause.get("zz", 0.0) * np.abs(draws.normal(size=len(family.EDGES))),
                "phase": cause.get("phase", 0.0) * draws.normal(size=(len(family.EDGES), 3)),
            }
            for _ in range(POOL if cause else 1)
        ]
        laws = parallel.ordered_map(noisy_law, [(c, e) for e in placed for c in rows], min_items=1)
        found: dict[str, list[dict[str, Any]]] = {o: [] for o in family.EXACT}
        for _ in range(trials):
            picked = draws.choice(len(placed), placements, replace=len(placed) < placements)
            counts = [
                {c.name: draws.multinomial(family.SHOTS, laws[p * len(rows) + n]) for n, c in enumerate(rows)}
                for p in picked
            ]
            for operand, row in judge(counts).items():
                found[operand].append(row)
        out[name] = {
            o: {
                "verdicts": dict(sorted(collections.Counter(r["verdict"] for r in found[o]).items())),
                "gains": dict(sorted(collections.Counter(r["gain"] for r in found[o]).items())),
                "square": [round(float(np.mean([r["square"][" ".join(c)][0] for r in found[o]])), 6) for c in CELLS],
                "contrast": [
                    round(float(np.mean([r["contrast"][" ".join(c)][0] for r in found[o]])), 3) for c in CELLS
                ],
            }
            for o in family.EXACT
        }
    order = [" ".join(c) for c in CELLS]
    return {
        "schema": "kernel-echo-frames-simulation-v3",
        "trials": trials,
        "placements": placements,
        "cells": order,
        "planted": out,
    }


def collected(entry: dict[str, Any], names: set[str]) -> list[dict[str, Array]]:
    """Outcome counts by circuit name per placement, from the group entry of collect.json."""
    if set(entry["measured"]) != names:
        raise ValueError(f"{len(set(entry['measured']) ^ names)} circuits missing or beside the family")
    laws = {name: [np.asarray(law_encoding.dense(d), dtype=float) for d in entry["measured"][name]] for name in names}
    placements = {len(v) for v in laws.values()}
    if len(placements) != 1:
        raise ValueError(f"placements differ between circuits: {sorted(placements)}")
    shots = {name: int(entry["executed"][name]["shots"]) for name in names}
    if set(shots.values()) != {family.SHOTS}:
        raise ValueError(f"shots {sorted(set(shots.values()))}, not {family.SHOTS}")
    return [{name: np.rint(laws[name][p] * family.SHOTS) for name in names} for p in range(placements.pop())]


def assignment(counts: dict[str, Array]) -> float:
    """Least share of right readings over the wires and the two prepared bits."""
    least = 1.0
    for bit in (0, 1):
        total = sum(counts[f"{family.READ}-{bit}-c{n}"] for n in range(family.COPIES))
        for wire in range(family.WIRES):
            zero = family.selector_zero(np.asarray(total), wire)
            least = min(least, 1 - zero if bit else zero)
    return least


def analyze(run: Path) -> dict[str, Any]:
    data = (run / "collect.json").read_bytes()
    entries = [e for e in json.loads(data) if e.get("group") == family.FAMILY]
    if len(entries) != 1:
        raise ValueError(f"{len(entries)} entries of {family.FAMILY}")
    counts = collected(entries[0], {c.name for c in family.circuits()})
    least = [assignment(one) for one in counts]
    kept = [one for one, share in zip(counts, least, strict=True) if share >= ASSIGNED]
    return {
        "schema": "kernel-echo-frames-analysis-v1",
        "collect_sha256": hashlib.sha256(data).hexdigest(),
        "job_id": entries[0]["job_id"],
        "assignment": [round(share, 4) for share in least],
        "placements": len(kept),
        "operands": judge(kept),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--trials", type=int, default=64)
    source.add_argument("--run", type=Path)
    parser.add_argument("--placements", type=int, default=6)  # of the dry run of 2026-12-25
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    text = json.dumps(analyze(args.run) if args.run else simulate(args.trials, args.placements), indent=1) + "\n"
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
