"""Operating characteristics of the three Pauli-frame experiments (exploratory simulation).

garnet and kingston: circuits of the A_5 complex kernel case in one design. Arm O sends s124 and the null operand s808
as compiled, four copies; arm F sends s124 in random frames, one copy each. Reading: 8 + 8 (r(s124) - r(s808)), exact
value 4, with the null of arm O for both arms. If coherent errors displace arm O, the compiled circuit is one more draw
from the distribution over frames, so the displacement O - 4 is judged against sigma, the spread of the frame readings
beyond shot noise and the drift read from the copies of arm O. With O displaced by three standard errors, the verdict is
"frame-dependent" when three times the lower bound of sigma reaches the displacement and the mean over frames keeps less
than half of it, and "shared" when the bound stays below and the mean keeps at least half, three standard errors from 4.
A frame-dependent cause can be a coherent error or leakage; scripts/pauli_frame_fit.py separates them. "coherent" draws
devices whose coherent errors displace arm O by 0.5 to 1.2; "other" adds a displacement of 0.75 to every circuit; "none"
has small errors and no displacement.
grover: one-iteration Grover circuits in random frames, two copies each in two blocks, on the same Kingston placements;
the covariance of the two copies over frames against its permutation distribution within a block.

Usage: "$PYTHON" scripts/pauli_frame_plan.py [--out FILE]
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from qiskit import transpile
from qiskit.transpiler import CouplingMap
from scipy.stats import chi2

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_a5_pulse_model as model  # noqa: E402
import pauli_frames as frames  # noqa: E402

import grover4_depth as grover  # noqa: E402
from parallel import ordered_map  # noqa: E402

FIRST_STAR = "a5-complex-kernel-garnet"
KINGSTON = ROOT / "results/live/2026-12-23T182812.294608Z/record.json"
COPIES = 4  # of the eight compiled circuits of arm O
FRAMES = 16
# frames of arm F and shots per circuit: 4 frames take 16 circuits, and arm O takes 32
PLANS = {"garnet": ((16, 5000), (16, 10000), (16, 15000)), "kingston": ((16, 4096),)}
KEPT = {"garnet": 0.72, "kingston": 1.0}
SIZES = {"coherent": (0.04, 0.06, 0.08), "other": (0.02,), "none": (0.02,)}
DEVICES, TRIALS, GROVER_FRAMES, GROVER_SHOTS = 48, 200, 8, 4096
DISPLACED = 3.0  # standard errors of a displaced reading
OUTLIER = 3.0  # frame spreads at which the compiled circuit stops being one more draw


def kingston_device(placement: int) -> model.Device:
    """The star circuits on one retained Kingston placement, with its calibration and IBM's gate times."""
    device = model.Device(FIRST_STAR)
    group = json.loads(KINGSTON.read_text(encoding="utf-8"))["groups"][0]
    center, *leaves = group["replicas"][placement]["initial_layout"]
    qubits = [leaves[0], leaves[1], center, leaves[2]]
    rows = [group["placed_qubit_calibration"][str(q)] for q in qubits]
    fingerprint = group["calibration_fingerprint"]
    device.prx = [2.5e-4 * 2] * 4
    device.cz = {n: 4 * fingerprint[f"target:cz({center}, {qubits[n]}):error"] / 3 for n in model.LEAVES}
    device.t1, device.t2 = [r["T1"] * 1e-6 for r in rows], [r["T2"] * 1e-6 for r in rows]
    device.readout = [(r["prob_meas1_prep0"], r["prob_meas0_prep1"]) for r in rows]
    device.quarter, device.cz_time = 32e-9, 68e-9
    return device


def device_of(machine: str, index: int) -> model.Device:
    return model.Device(FIRST_STAR) if machine == "garnet" else kingston_device(index % 3)


def errors(size: float, seed: int, loss: float) -> model.Array:
    draws = np.random.default_rng([seed, 7])
    x = np.zeros(model.PARAMETERS)
    x[:4], x[4:13], x[13] = 0.3 * size * draws.normal(size=4), size * draws.normal(size=9), math.log(loss)
    return x


def selector_zero(device: model.Device, key: model.Key, circuit: frames.Instructions, x: model.Array) -> float:
    device.circuits[key] = circuit
    law = device.law(key, x, "compiler")
    return float(law[: len(law) // 2].sum())


def kernel_device(item: tuple[str, float, int]) -> dict[str, Any]:
    """Selector-zero probabilities on one simulated device: the eight compiled circuits, then s124 in every frame."""
    machine, size, seed = item
    device = device_of(machine, seed)
    keys = sorted(k for k in device.circuits if k[0] in ("s124", "s808"))
    source = {k: device.circuits[k] for k in keys}
    x, draws = errors(size, seed, 2.5 if machine == "garnet" else 1.5), np.random.default_rng([seed, 11])
    compiled = np.array([selector_zero(device, k, source[k], x) for k in keys])
    framed = np.array(
        [
            [selector_zero(device, k, frames.frame(source[k], device.patch, draws), x) for k in keys[:4]]
            for _ in range(FRAMES)
        ]
    )
    return {"O": compiled, "F": framed, "original": float(8 + 8 * (ratio(compiled[:4]) - ratio(compiled[4:])))}


def ratio(p: model.Array) -> model.Array:
    """r of one operand from its selector-zero probabilities in sorted key order: cplx minus, plus, real minus, plus."""
    c, a = p[..., 1] - p[..., 0], p[..., 3] - p[..., 2]
    return np.asarray((c - a) / (c + a))


def ratio_variance(p: model.Array, kept: int, excess: model.Array | float = 0.0) -> model.Array:
    c, a = p[..., 1] - p[..., 0], p[..., 3] - p[..., 2]
    shot = p * (1 - p) / kept + excess
    return np.asarray(4 * (a**2 * shot[..., :2].sum(-1) + c**2 * shot[..., 2:].sum(-1)) / (c + a) ** 4)


def kernel_trials(item: tuple[dict[str, Any], int, int, float, float, int]) -> dict[str, float]:
    device, count, shots, share, shift, seed = item
    draws, kept = np.random.default_rng([seed, 13]), round(shots * share)

    def sample(table: model.Array) -> model.Array:
        drift = 0.005 * draws.normal(size=(TRIALS, len(table), 1))
        return np.asarray(draws.binomial(kept, np.clip(table + drift, 0, 1), size=(TRIALS, *table.shape)) / kept)

    copies = sample(np.repeat(device["O"][None], COPIES, 0))
    pooled = copies.mean(1)
    excess = (copies.var(1, ddof=1) - pooled * (1 - pooled) / kept).mean(1).clip(min=0)[:, None]
    framed = sample(device["F"][:count])
    null, null_var = ratio(pooled[:, 4:]), 64 * ratio_variance(pooled[:, 4:], COPIES * kept, excess / COPIES)
    o = 8 + 8 * (ratio(pooled[:, :4]) - null) + shift
    se_o = np.sqrt(64 * ratio_variance(pooled[:, :4], COPIES * kept, excess / COPIES) + null_var)
    single = 8 + 8 * (ratio(framed) - null[:, None]) + shift
    f, scatter = single.mean(1), single.var(1, ddof=1)
    shot = 64 * ratio_variance(framed, kept, excess[:, None]).mean(1)
    se_f = np.sqrt(scatter / count + null_var)
    low = np.sqrt(np.maximum(0, scatter * (count - 1) / chi2.ppf(0.975, count - 1) - shot))
    side, size = np.sign(o - 4), np.abs(o - 4)
    kept_by_frames = side * (f - 4)
    displaced = size >= DISPLACED * se_o
    enough = OUTLIER * low >= size
    back, stays = kept_by_frames < size / 2, (kept_by_frames >= size / 2) & (kept_by_frames >= DISPLACED * se_f)
    return {
        "o": float(np.median(o)),
        "se_o": float(np.median(se_o)),
        "f": float(np.median(f)),
        "se_f": float(np.median(se_f)),
        "sigma": float(np.median(np.sqrt(np.maximum(0, scatter - shot)))),
        "se_frame": float(np.median(np.sqrt(shot))),
        "not_displaced": float((~displaced).mean()),
        "frame_dependent": float((displaced & enough & back).mean()),
        "shared": float((displaced & ~enough & stays).mean()),
    }


def star_circuit(mark: str) -> frames.Instructions:
    """The one-iteration Grover circuit on a star with wire 0 at the center, as prx, cz and measure."""
    names = ("QB13", "QB3", "QB8", "QB9")
    wires = [2, 0, 1, 3]
    logical = grover.logical(mark, 1)
    logical.remove_final_measurements()
    edges = [(0, n) for n in (1, 2, 3)] + [(n, 0) for n in (1, 2, 3)]
    compiled = transpile(
        logical,
        basis_gates=["cz", "rz", "sx", "x"],
        coupling_map=CouplingMap(edges),
        initial_layout=[0, 1, 2, 3],
        optimization_level=3,
        seed_transpiler=7,
    )
    turned, out = [0.0] * 4, []
    for step in compiled.data:
        qubits = [compiled.find_bit(q).index for q in step.qubits]
        locus = [names[wires[q]] for q in qubits]
        if step.operation.name == "cz":
            out.append({"name": "cz", "locus": locus, "args": {}})
        elif step.operation.name == "rz":
            turned[qubits[0]] += float(step.operation.params[0])
        elif step.operation.name in ("sx", "x"):
            angle = math.pi if step.operation.name == "x" else math.pi / 2
            out.append({"name": "prx", "locus": locus, "args": {"angle": angle, "phase": -turned[qubits[0]]}})
    final = compiled.layout.final_index_layout()
    out.append({"name": "measure", "locus": [names[wires[q]] for q in final], "args": {}})
    return out


def grover_device(item: tuple[float, int]) -> list[list[float]]:
    """Marked probability per mark and frame on one simulated Kingston placement."""
    size, seed = item
    device, x = kingston_device(seed % 3), errors(size, seed, 1.5)
    draws, rows = np.random.default_rng(17), []
    for mark in grover.MARKS:
        source, row = star_circuit(mark), []
        for _ in range(GROVER_FRAMES):
            device.circuits[("grover", mark, "plus")] = frames.frame(source, device.patch, draws)
            row.append(float(device.law(("grover", mark, "plus"), x, "compiler")[grover.outcome(mark)]))
        rows.append(row)
    return rows


def grover_trials(p: model.Array, seed: int) -> dict[str, float]:
    """The share of runs in which fewer than 0.5 percent of the permutations of the frame labels within a block give a
    covariance of the two copies as large as the observed one."""
    draws, hits, spread = np.random.default_rng([seed, 19]), 0, []
    placements, marks, count = p.shape
    for _ in range(TRIALS // 4):
        wander = np.cumsum(draws.normal(scale=0.002, size=(placements, 1, 2 * count)), 2)
        time = np.broadcast_to(wander.reshape(placements, 1, 2, count), (placements, marks, 2, count))
        order = np.argsort(draws.random((1, marks, 2, count)), 3).repeat(placements, 0)
        level = np.clip(p[:, :, None, :] + np.take_along_axis(time, order, 3), 0, 1)
        y = draws.binomial(GROVER_SHOTS, level) / GROVER_SHOTS
        y -= y.mean(3, keepdims=True)
        observed = float((y[:, :, 0] * y[:, :, 1]).sum())
        shuffled = draws.permuted(np.broadcast_to(y[:, :, 1], (400, placements, marks, count)).copy(), axis=3)
        null = (y[None, :, :, 0] * shuffled).sum((1, 2, 3))
        hits += int((null >= observed).mean() < 0.005)
        spread.append(observed / (placements * marks * (count - 1)))
    middle = float(np.median(spread))
    return {"detected": hits / (TRIALS // 4), "spread": math.copysign(math.sqrt(abs(middle)), middle)}


def summary(rows: list[dict[str, float]]) -> dict[str, float]:
    return {k: round(float(np.mean([r[k] for r in rows])), 4) for k in rows[0]}


def plan() -> dict[str, Any]:
    out: dict[str, Any] = {}
    for machine, options in PLANS.items():
        out[machine] = {}
        for case, sizes in SIZES.items():
            found = ordered_map(kernel_device, [(machine, s, n) for s in sizes for n in range(DEVICES)], min_items=1)
            if case == "coherent":
                found = [d for d in found if 0.5 <= d["original"] - 4 <= 1.2]
            shift = 0.75 if case == "other" else 0.0
            out[machine][case] = {"devices": len(found)}
            for count, shots in options:
                items = [(d, count, shots, KEPT[machine], shift, n) for n, d in enumerate(found)]
                out[machine][case][f"{count} frames, {shots} shots"] = summary(ordered_map(kernel_trials, items))
    out["grover"] = {}
    for size in (0.0, 0.005, 0.01, 0.02, 0.04):
        table = np.array(ordered_map(grover_device, [(size, n) for n in range(24)], min_items=1))
        rows = [grover_trials(table[n : n + 3], n) for n in range(0, 24, 3)]
        spread = round(float(np.sqrt(table.var(2, ddof=1).mean())), 4)
        out["grover"][f"{size:g}"] = {"true_spread": spread} | summary(rows)
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    text = json.dumps(plan(), indent=1) + "\n"
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
