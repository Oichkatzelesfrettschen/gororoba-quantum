"""Operating characteristics of the three Pauli-frame experiments (exploratory simulation).

garnet and kingston: circuits of the A_5 complex kernel. Every operand is sent as compiled, in copies, and in random
frames; its reading 8 + 8 r is compared with its own exact value, 4 for s124 and 8 for s808, without a subtraction.
The verdict uses no model of the errors. The reading O of the compiled circuits and the mean F over frames are each
displaced when they lie three standard errors and at least 0.3 off that value. O displaced alone is "frame-dependent"
when the frames scatter beyond noise (level 0.005) and "unresolved" when they do not; F on the side of O is "shared";
F displaced without O, or on the other side, is "hidden", a bias that the compiled circuit does not show; neither is
"quiet"; a contrast below five standard errors is "unread". The variance is shot noise times decision.PHI, as in the
retained analyses, which covers the disagreement of the copies seen so far. The planted causes: coherent errors,
leakage that moves population, a ZZ phase between spectator leaves, a displacement of 0.75 common to all circuits,
small errors alone, and coherent errors together with leakage or a common displacement.
retained: the readings before subtraction and the agreement of the copies in the three runs on Garnet.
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

import a5_complex_kernel_decision as decision  # noqa: E402
import grover4_depth as grover  # noqa: E402
from parallel import ordered_map  # noqa: E402

FIRST_STAR = "a5-complex-kernel-garnet"
SENT = "a5-complex-kernel-garnet-replicate"  # the compiled form the frame case sends; s808 differs from FIRST_STAR
RETAINED = {
    "first star, 2026-11-28": "2026-11-28T034418Z-garnet-a5-complex-kernel-garnet-kernel",
    "first star, 2026-11-30": "2026-11-30T212019Z-garnet-a5-complex-kernel-garnet-replicate-kernel",
    "second star, 2026-12-24": "2026-12-24T050250Z-garnet-a5-complex-kernel-garnet-star-kernel",
}
KINGSTON = ROOT / "results/live/2026-12-23T182812.294608Z/record.json"
EXACT = {"s124": 4.0, "s808": 8.0}
# jobs: each holds two copies of the eight compiled circuits and ten random frames of each
JOBS = {"garnet": (2, 4), "kingston": (1,)}
SHOTS, KEPT = {"garnet": 4800, "kingston": 4000}, {"garnet": 0.72, "kingston": 1.0}
COPIES, FRAMES = 2, 10
DRIFT = 0.0045  # spread of a selector probability between copies of one circuit in the first retained run
SIMULATION_SEED = 53923  # index 45 of docs/evidence/anu_qrng/draw-2026-12-23T170048Z.json; the case takes 41 to 44
CAUSES = ("coherent", "leakage", "crosstalk", "shared", "small", "coherent and leakage", "coherent and shared")
SHIFT = {"shared": 0.75, "coherent and shared": 0.4}
VISIBLE = 5.0  # standard errors of the contrast below which a reading is not read
DEVICES, TRIALS, GROVER_FRAMES, GROVER_SHOTS = 48, 200, 8, 4000
DISPLACED, SMALLEST = 3.0, 0.3  # standard errors and size of a displaced reading


def kingston_device(placement: int) -> model.Device:
    """The star circuits on one retained Kingston placement, with its calibration and IBM's gate times."""
    device = model.Device(FIRST_STAR)
    group = json.loads(KINGSTON.read_text(encoding="utf-8"))["groups"][0]
    center, *leaves = group["replicas"][placement]["initial_layout"]
    qubits = [leaves[0], leaves[1], center, leaves[2]]
    rows = [group["placed_qubit_calibration"][str(q)] for q in qubits]
    fingerprint = group["calibration_fingerprint"]
    device.prx = [2 * fingerprint[f"target:sx({q},):error"] for q in qubits]
    device.cz = {n: 4 * fingerprint[f"target:cz({center}, {qubits[n]}):error"] / 3 for n in model.LEAVES}
    device.t1, device.t2 = [r["T1"] * 1e-6 for r in rows], [r["T2"] * 1e-6 for r in rows]
    device.readout = [(r["prob_meas1_prep0"], r["prob_meas0_prep1"]) for r in rows]
    device.quarter, device.cz_time = 32e-9, 68e-9
    return device


def device_of(machine: str, index: int) -> model.Device:
    device = model.Device(SENT) if machine == "garnet" else kingston_device(index % 3)
    device.count_pulses = True
    return device


def errors(size: float, seed: int, loss: float) -> model.Array:
    draws = np.random.default_rng([SIMULATION_SEED, seed, 7])
    x = np.zeros(model.PARAMETERS + 4)
    x[:4], x[4:13], x[13] = 0.3 * size * draws.normal(size=4), size * draws.normal(size=9), math.log(loss)
    return x


def planted(cause: str, seed: int, loss: float) -> model.Array:
    x = errors(0.05 if cause.startswith("coherent") else 0.01, seed, loss)
    if "leakage" in cause:
        x[model.PARAMETERS : model.PARAMETERS + 3] = 0.05 if cause == "leakage" else 0.02
    if cause == "crosstalk":
        x[model.PARAMETERS + 3] = 0.06
    return x


def kernel_device(item: tuple[str, str, int]) -> dict[str, Any]:
    """Selector-zero probabilities on one simulated device: the eight compiled circuits, then the random frames."""
    machine, cause, seed = item
    device = device_of(machine, seed)
    keys = sorted(k for k in device.circuits if k[0] in EXACT)
    source = {k: device.circuits[k] for k in keys}
    x, draws = (
        planted(cause, seed, 2.5 if machine == "garnet" else 1.5),
        np.random.default_rng([SIMULATION_SEED, seed, 11]),
    )

    def row(circuits: dict[model.Key, frames.Instructions]) -> list[float]:
        out = []
        for key in keys:
            device.circuits[key] = circuits[key]
            law = device.law(key, x, "compiler")
            out.append(float(law[: len(law) // 2].sum()))
        return out

    count = FRAMES * max(JOBS[machine])
    framed = [row({k: frames.frame(source[k], device.patch, draws) for k in keys}) for _ in range(count)]
    return {"O": np.array(row(source)), "F": np.array(framed)}


def ratio(p: model.Array) -> model.Array:
    """r of one operand from its selector-zero probabilities in sorted key order: cplx minus, plus, real minus, plus."""
    c, a = p[..., 1] - p[..., 0], p[..., 3] - p[..., 2]
    return np.asarray((c - a) / np.where(c + a == 0, np.nan, c + a))


def ratio_variance(p: model.Array, kept: model.Array | float) -> model.Array:
    c, a = p[..., 1] - p[..., 0], p[..., 3] - p[..., 2]
    shot = decision.PHI * p * (1 - p) / kept
    return np.asarray(
        4 * (a**2 * shot[..., :2].sum(-1) + c**2 * shot[..., 2:].sum(-1)) / np.where(c + a == 0, np.nan, c + a) ** 4
    )


def pooled_error(framed: model.Array, kept: float) -> float:
    """Standard error of the ratio of the pooled frames of one run, (frame, circuit), in units of the reading. The rule
    in verdict takes the error of the plain mean of the single readings, which weights every frame alike."""
    pool = framed.mean(0)
    whole, r = float(contrast(pool)), float(ratio(pool))
    slope = 8 * np.array([-(1 - r), 1 - r, 1 + r, -(1 + r)]) / whole
    scatter = float((framed @ slope).var(ddof=1))
    noise = float((decision.PHI * framed * (1 - framed) / kept @ slope**2).mean())
    return math.sqrt(max(scatter, noise) / len(framed))


def contrast(p: model.Array) -> model.Array:
    return np.asarray(p[..., 1] - p[..., 0] + p[..., 3] - p[..., 2])


def visible(p: model.Array, kept: float) -> model.Array:
    """Whether the contrast under the ratio lies VISIBLE standard errors from zero, on either side."""
    return np.asarray(np.abs(contrast(p)) >= VISIBLE * np.sqrt(decision.PHI * (p * (1 - p)).sum(-1) / kept))


def verdict(
    copies: model.Array,
    framed: model.Array,
    kept: float,
    exact: float,
    kept_framed: float | None = None,
    jobs: int = 1,
) -> dict[str, model.Array]:
    """The rule on one operand: selector-zero frequencies (run, copy or frame, circuit) with kept shots a circuit, and
    kept_framed for the frames where it differs. The frames stand job after job, equally many in each. Whether frames
    differ is read within the jobs, so a change of the chip between two jobs does not count as a difference."""
    number, count, pooled = copies.shape[1], framed.shape[1], copies.mean(1)
    o = 8 + 8 * ratio(pooled) - exact
    se_o = 8 * np.sqrt(ratio_variance(pooled, number * kept))
    single = 8 + 8 * ratio(framed) - exact
    f, scatter = 8 + 8 * ratio(framed.mean(1)) - exact, single.var(1, ddof=1)
    noise = 64 * ratio_variance(framed, kept_framed or kept).mean(1)
    se_f = np.sqrt(np.maximum(scatter, noise) / count)
    moved_o = np.abs(o) >= np.maximum(DISPLACED * se_o, SMALLEST)
    moved_f = np.abs(f) >= np.maximum(DISPLACED * se_f, SMALLEST)
    within = single.reshape(len(single), jobs, count // jobs).var(2, ddof=1).mean(1)
    spread = within * (count - jobs) / noise > chi2.ppf(0.995, count - jobs)
    together = moved_o & moved_f & (o * f > 0)
    # The ratio of the pooled frames stands for the mean of their readings only while every frame has a contrast of one
    # sign; frames of opposite contrast cancel in the pool.
    one_sign = (np.sign(contrast(framed)) == np.sign(contrast(framed.mean(1)))[:, None]).all(1)
    read = visible(pooled, number * kept) & one_sign & visible(framed, kept_framed or kept).all(1)
    return {
        "compiled": o,
        "compiled_se": se_o,
        "frames": f,
        "frames_se": se_f,
        "sigma": np.sqrt(np.maximum(0, within - noise)),
        "spread": spread,
        "mean_biased": moved_f,
        "unread": ~read,
        "quiet": read & ~moved_o & ~moved_f,
        "frame_dependent": read & moved_o & ~moved_f & spread,
        "unresolved": read & moved_o & ~moved_f & ~spread,
        "shared": read & together,
        "hidden": read & moved_f & ~together,
    }


def kernel_trials(item: tuple[dict[str, Any], str, int, float, int]) -> dict[str, dict[str, float]]:
    device, machine, jobs, shift, seed = item
    draws, kept = np.random.default_rng([SIMULATION_SEED, seed, 13]), round(SHOTS[machine] * KEPT[machine])

    def sample(table: model.Array) -> model.Array:
        level = np.clip(table + DRIFT * draws.normal(size=(TRIALS, *table.shape)), 0, 1)
        return np.asarray(draws.binomial(kept, level) / kept)

    copies, framed = sample(np.repeat(device["O"][None], COPIES * jobs, 0)), sample(device["F"][: FRAMES * jobs])
    out = {}
    for n, (operand, exact) in enumerate(EXACT.items()):
        cut = slice(4 * n, 4 * n + 4)
        found = verdict(copies[..., cut], framed[..., cut], kept, exact - shift, jobs=jobs)
        out[operand] = {k: float(np.mean(v**2 if k in ("compiled", "frames") else v)) for k, v in found.items()}
    return out


def retained() -> dict[str, Any]:
    """Each operand of each run on Garnet before any subtraction, and the chi-square of its copies."""
    out: dict[str, Any] = {}
    for name, run in RETAINED.items():
        record = model.iqm_records.read_run(ROOT / "results/iqm/runs" / run)
        tables: dict[tuple[str, ...], list[model.Array]] = {}
        for entry, circuit in zip(record.row["circuits"], record.completed_measurements(), strict=True):
            operand, *rest = Path(entry["file"]).stem.split("-")
            if operand in model.EXACT_READINGS:
                bits = np.array(circuit["m"])
                counts = np.bincount(bits @ (1 << np.arange(bits.shape[1])), minlength=2 ** bits.shape[1])
                tables.setdefault((operand, *rest[:-1]), []).append(counts)
        total, freedom = 0.0, 0
        for copies in tables.values():
            table = np.array(copies, dtype=float)
            table = np.column_stack([table[:, table.sum(0) >= 20], table[:, table.sum(0) < 20].sum(1)])
            table = table[:, table.sum(0) > 0]
            expected = np.outer(table.sum(1), table.sum(0)) / table.sum()
            total += float(((table - expected) ** 2 / expected).sum())
            freedom += (table.shape[0] - 1) * (table.shape[1] - 1)
        readings = {}
        for operand, exact in model.EXACT_READINGS.items():
            keys = [(operand, kind, sign) for kind in ("cplx", "real") for sign in ("minus", "plus")]
            pooled = [np.sum(tables[k], axis=0) for k in keys]
            kept = np.array([c.sum() for c in pooled])
            p = np.array([c[: len(c) // 2].sum() for c in pooled]) / kept
            error = 8 * math.sqrt(float(ratio_variance(p, kept)))
            readings[operand] = {"exact": exact, "reading": round(float(8 + 8 * ratio(p)), 2), "se": round(error, 2)}
        out[name] = readings | {"copies": {"chi_square": round(total), "freedom": freedom}}
    return out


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
        seed_transpiler=29926,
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
    draws, rows = np.random.default_rng(48695), []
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
    draws, hits, spread = np.random.default_rng([SIMULATION_SEED, seed, 19]), 0, []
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


def kernel_summary(rows: list[dict[str, float]]) -> dict[str, float]:
    """Means over devices; the errors of the compiled circuits and of the frame mean are root mean squares."""
    out = summary(rows)
    return out | {k: round(math.sqrt(out[k]), 3) for k in ("compiled", "frames")}


def plan() -> dict[str, Any]:
    out: dict[str, Any] = {"retained": retained()}
    for machine, options in JOBS.items():
        out[machine] = {f"{jobs} jobs": {} for jobs in options}
        for cause in CAUSES:
            found = ordered_map(kernel_device, [(machine, cause, n) for n in range(DEVICES)], min_items=1)
            for jobs in options:
                shift = SHIFT.get(cause, 0.0)
                rows = ordered_map(kernel_trials, [(d, machine, jobs, shift, n) for n, d in enumerate(found)])
                out[machine][f"{jobs} jobs"][cause] = {o: kernel_summary([r[o] for r in rows]) for o in EXACT}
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
