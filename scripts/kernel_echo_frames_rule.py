"""Decision rule and simulated rates of the echo-by-frame job on ibm_kingston (gororoba_quantum/kernel_echo_frames.py).

The job plays each selector circuit of e1pie26 in one fixed form (four copies) and in eight random Pauli frames, each
without and with echo pulses in the waits, on every placement. Two readings answer two questions.

Waits. A steady phase of a wait lowers the contrast c_C + c_R, and an echo restores it. The waits are read as faulty if
the echo raises the contrast in the fixed form or in the random frames, compared circuit by circuit, by at least
LEAST_GAIN and by more than chance allows (probability CHANCE of a false reading for each test). For the frames the
chance holds the scatter of the eight differences, since every placement plays the same frames.

Gates. A phase error of a gate acts differently in each frame, as does a ZZ phase that an echo leaves. The gates are
read as faulty if the frames with an echo scatter more than the copies of one circuit: the ratio of the two scatters,
each in units of shot noise, exceeds what an F distribution allows. The copies hold all noise of the same job that
does not come from the frames.

simulate plants errors in a density matrix of the six wires: depolarizing gates, dephasing at T2 at all times, a steady
frequency offset per wire and a ZZ coupling per edge (errors of a wait), a phase per cz or a wrong angle of each sx
(errors of a gate), and errors of the x pulses of the echo. One cause plants relaxation.

--run reads a collected job in place of the simulation: the law of each circuit on each placement in collect.json.

Usage: "$PYTHON" scripts/kernel_echo_frames_rule.py [--trials N | --run DIRECTORY] [--out FILE]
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
CHANCE = 0.00135  # one-sided, as three standard errors of a normal law
LEAST_GAIN = 0.02  # of the contrast; the pulses of an echo alone move it by less
FEWEST = 4  # placements
ASSIGNED = 0.9  # least share of right readings of every wire of a placement
SIMULATION_SEED = 46769  # index 59 of docs/evidence/anu_qrng/draw-2026-12-23T170048Z.json
OPERAND = "e1pie26"
KEYS = [(OPERAND, k, s) for k in family.KINDS for s in family.SIGNS]  # complex minus and plus, real minus and plus
FORMS = [*(f"c{n}" for n in range(family.COPIES)), *(f"f{n}" for n in range(family.FRAMES))]


def shares(counts: list[dict[str, Array]]) -> tuple[Array, float]:
    """Share of selector 0 by placement, echo setting, form and selector circuit, and the shots per circuit."""
    wires = family.selector_wires()
    freq = [
        [
            [[family.selector_zero(one[family.label(*k, echo, f)], wires[k]) for k in KEYS] for f in FORMS]
            for echo in family.ECHOES
        ]
        for one in counts
    ]
    return np.array(freq), float(counts[0][family.label(*KEYS[0], "off", "c0")].sum())


def scatter(p: Array, shots: float) -> tuple[Array, int]:
    """Variance between the forms in units of shot noise by echo setting, and the degrees of freedom of each."""
    mean = p.mean(2, keepdims=True)
    if ((mean <= 0) | (mean >= 1)).any():
        raise ValueError("a selector circuit gives one outcome in every shot, so its scatter has no unit")
    freedom = p.shape[0] * p.shape[3] * (p.shape[2] - 1)
    return ((p - mean) ** 2 / (mean * (1 - mean) / shots)).sum((0, 2, 3)) / freedom, freedom


def judge(p: Array, shots: float) -> dict[str, Any]:
    """The reading of the shares p of selector 0, by placement, echo setting, form and selector circuit."""
    from scipy import stats

    if len(p) < FEWEST:
        raise ValueError(f"{len(p)} placements, fewer than {FEWEST}")
    fixed, random = p[:, :, : family.COPIES], p[:, :, family.COPIES :]
    copies, freedom = scatter(fixed, shots)
    frames, own = scatter(random, shots)
    noise = float(copies.mean())
    ratio = frames / noise
    limit = float(stats.f.isf(CHANCE, own, 2 * freedom))

    contrast = p @ np.array([-1, 1, -1, 1])
    # Variance of one circuit set's contrast, summed over the two echo settings.
    counting = max(1.0, noise) * float((p * (1 - p)).mean(2).sum(2).sum(1).mean()) / shots
    sure = float(stats.norm.isf(CHANCE))
    gains, needs = {}, {}
    for form, part in (("fixed", contrast[:, :, : family.COPIES]), ("random", contrast[:, :, family.COPIES :])):
        difference = (part[:, 1] - part[:, 0]).mean(0)  # by copy or frame, over the placements
        gains[form] = float(difference.mean())
        needs[form] = max(LEAST_GAIN, sure * math.sqrt(counting / len(p) / len(difference)))
        if form == "random":
            spread = float(difference.std(ddof=1)) / math.sqrt(len(difference))
            needs[form] = max(needs[form], float(stats.t.isf(CHANCE, len(difference) - 1)) * spread)
    waits, gates = any(gains[f] >= needs[f] for f in gains), bool(ratio[1] >= limit)
    return {
        "reading": "both" if waits and gates else "waits" if waits else "gates" if gates else "none",
        "echo_gain": {f: [round(gains[f], 4), round(needs[f], 4)] for f in gains},
        "frame_scatter": {"off": round(float(ratio[0]), 3), "on": round(float(ratio[1]), 3), "limit": round(limit, 3)},
        "copy_scatter": round(noise, 3),
        "contrast": {
            f"{echo} {form}": round(float(part.mean()), 4)
            for n, echo in enumerate(family.ECHOES)
            for form, part in (("fixed", contrast[:, n, : family.COPIES]), ("random", contrast[:, n, family.COPIES :]))
        },
    }


# Planted errors and the reading they should give: detuning in kHz per wire and zz in kHz per edge, phase in rad per cz
# (leaf, center and conditional), each a standard deviation over devices, drawn anew for each placement; sx and x, an
# angle in rad too much per pulse; turn, a phase in rad per x pulse; loss, a depolarizing share per x pulse;
# t1, a time in seconds.
PLANTED: dict[str, tuple[str, dict[str, float]]] = {
    "none": ("none", {}),
    "waits: offsets of 20 kHz": ("waits", {"detuning": 20.0}),
    "waits: offsets of 10 kHz": ("waits", {"detuning": 10.0}),
    "waits: ZZ of 40 kHz": ("waits", {"zz": 40.0}),
    "waits: ZZ of 20 kHz": ("waits", {"zz": 20.0}),
    "gates: phases of 0.04 rad per cz": ("gates", {"phase": 0.04}),
    "gates: phases of 0.02 rad per cz": ("gates", {"phase": 0.02}),
    "gates: each sx 0.02 rad too long": ("gates", {"sx": 0.02}),
    "offsets of 15 kHz and phases of 0.03 rad": ("both", {"detuning": 15.0, "phase": 0.03}),
    "offsets of 10 kHz and phases of 0.02 rad": ("both", {"detuning": 10.0, "phase": 0.02}),
    "x pulses 0.05 rad too long": ("none", {"x": 0.05}),
    "x pulses with a phase of 0.03 rad": ("none", {"turn": 0.03}),
    "x pulses that lose 0.00065": ("none", {"loss": 0.00065}),
    "relaxation in 80 microseconds": ("none", {"t1": 80e-6}),
    "waits: offsets of 40 kHz": ("waits", {"detuning": 40.0}),
    "gates: phases of 0.04 rad, x pulses with one of 0.03 rad": ("gates", {"phase": 0.04, "turn": 0.03}),
    "offsets of 20 kHz, x pulses 0.05 rad too long": ("waits", {"detuning": 20.0, "x": 0.05}),
    "offsets of 20 kHz, x pulses that lose 0.00065": ("waits", {"detuning": 20.0, "loss": 0.00065}),
}
# Placements read and variance over shot noise: the plan, and a job that lost one and is as noisy as the Garnet runs.
SETTINGS = ((5, 1.0), (4, 1.54))
POOL = 24  # simulated placements per cause, from which each trial draws its placements
T2, GATE_LOSS, CZ_LOSS, WRONG = 150e-6, 2.5e-4, 2.5e-3, 0.008
DT = 4e-9
SIZE = 2**family.WIRES
BITS = np.array([[(i >> q) & 1 for i in range(SIZE)] for q in range(family.WIRES)])
FLIP = [np.arange(SIZE) ^ (1 << q) for q in range(family.WIRES)]
DIFFER = BITS[:, :, None] != BITS[:, None, :]


def gate_on(rho: Array, gate: Array, wire: int) -> Array:
    """A one-qubit gate on a stack of density matrices."""
    low, high = 2**wire, 2 ** (family.WIRES - 1 - wire)
    rho = np.einsum("ij,najb->naib", gate, rho.reshape(-1, high, 2, low * SIZE)).reshape(-1, SIZE * high, 2, low)
    return np.asarray(np.einsum("ij,najb->naib", gate.conj(), rho).reshape(-1, SIZE, SIZE))


def turned(rho: Array, angle: Array) -> Array:
    """A diagonal gate with a phase per state, one row for all devices or one per device."""
    spin = np.exp(1j * np.atleast_2d(angle))
    return np.asarray(rho * (spin[:, :, None] * spin.conj()[:, None, :]))


def mixed(rho: Array, wire: int, share: float) -> Array:
    """Depolarizing share on one wire, written on the blocks of its bit."""
    other = rho[:, FLIP[wire]][:, :, FLIP[wire]]
    return np.asarray((1 - share) * rho + share * np.where(DIFFER[wire], 0, (rho + other) / 2))


def relaxed(rho: Array, share: float) -> Array:
    """Decay of a share of every wire's 1 to 0; the fade at T2 already holds the loss of coherence."""
    for wire in range(family.WIRES):
        other = rho[:, FLIP[wire]][:, :, FLIP[wire]]
        settled = np.where(BITS[wire][:, None] == 1, (1 - share) * rho, rho + share * other)
        rho = np.where(DIFFER[wire], rho, settled)
    return rho


def longer(angle: float) -> Array:
    return np.asarray(math.cos(angle / 2) * np.eye(2) - 1j * math.sin(angle / 2) * family.PAULIS[1])


def noisy_laws(item: tuple[Any, dict[str, Any]]) -> Array:
    """The law of a circuit on every device of errors."""
    circuit, errors = item
    rho = np.zeros((len(errors["detuning"]), SIZE, SIZE), dtype=complex)
    rho[:, 0, 0] = 1
    z = 1 - 2 * BITS
    pairs = np.array([z[a] * z[b] for a, b in family.EDGES])
    rate = errors["detuning"] @ z + errors["zz"] @ pairs / 2
    fade = DIFFER.sum(0) / T2
    # A wire's instruction starts at that wire's clock, so the instructions run in order of their start.
    clock, now = np.zeros(family.WIRES), 0.0
    timed: list[tuple[float, int, str, list[int], Any]] = []
    spent = {"sx": family.SX_DT, "x": family.SX_DT, "cz": family.CZ_DT}
    for step in circuit.data:
        name, wires = step.operation.name, [circuit.find_bit(q).index for q in step.qubits]
        start = float(clock[wires].max())
        timed.append((start, len(timed), name, wires, step.operation))
        clock[wires] = start + (step.operation.duration if name == "delay" else spent.get(name, 0))
    for start, _, name, wires, operation in sorted(timed, key=lambda t: t[:2]):
        if name in ("delay", "measure"):
            continue
        if start > now:
            time = (start - now) * DT
            rho, now = turned(rho, -np.pi * rate * time) * np.exp(-fade * time), start
            if errors["t1"]:
                rho = relaxed(rho, 1 - math.exp(-time / errors["t1"]))
        if name == "barrier":
            continue
        if name == "cz":
            a, b = min(wires), max(wires)
            leaf, center, joint = errors["phase"][:, family.EDGES.index((a, b))].T[:, :, None]
            rho = turned(rho, leaf * BITS[b] + center * BITS[a] + (np.pi + joint) * BITS[a] * BITS[b])
            rho = (1 - CZ_LOSS) * rho + CZ_LOSS * mixed(mixed(rho, a, 1.0), b, 1.0)
            continue
        wire = wires[0]
        if name == "rz":
            rho = turned(rho, float(operation.params[0]) * BITS[wire])
            continue
        rho = gate_on(rho, longer(errors[name]) @ np.asarray(operation.to_matrix()), wire)
        if name == "x":
            rho = turned(rho, errors["turn"] * BITS[wire])
        rho = mixed(rho, wire, GATE_LOSS + (errors["loss"] if name == "x" else 0.0))
    law = np.real(np.einsum("nii->ni", rho))
    for wire in range(family.WIRES):
        law = (1 - WRONG) * law + WRONG * law[:, FLIP[wire]]
    return np.asarray(np.clip(law, 0, None) / law.sum(1, keepdims=True))


def devices(cause: dict[str, float], draws: np.random.Generator) -> dict[str, Any]:
    size = POOL if {"detuning", "zz", "phase"} & set(cause) else 1
    return {
        "detuning": 1e3 * cause.get("detuning", 0.0) * draws.normal(size=(size, family.WIRES)),
        "zz": 1e3 * cause.get("zz", 0.0) * np.abs(draws.normal(size=(size, len(family.EDGES)))),
        "phase": cause.get("phase", 0.0) * draws.normal(size=(size, len(family.EDGES), 3)),
        **{name: cause.get(name, 0.0) for name in ("sx", "x", "turn", "loss", "t1")},
    }


def simulate(trials: int) -> dict[str, Any]:
    rows = [c for c in family.circuits() if not c.name.startswith(family.READ)]
    draws = np.random.default_rng(SIMULATION_SEED)
    planted = [devices(cause, draws) for _, cause in PLANTED.values()]
    laws = parallel.ordered_map(noisy_laws, [(c, errors) for errors in planted for c in rows], min_items=1)
    out = {}
    for n, (name, (expected, _)) in enumerate(PLANTED.items()):
        mine = laws[n * len(rows) : (n + 1) * len(rows)]
        size = len(mine[0])
        truth, _ = shares([{c.name: law[d] for c, law in zip(rows, mine, strict=True)} for d in range(size)])
        found = []
        for placements, excess in SETTINGS:
            readings = collections.Counter[str]()
            for _ in range(trials):
                p = truth[draws.choice(size, placements, replace=size < placements)]
                if excess > 1:
                    weight = (family.SHOTS - 1) / (excess - 1) - 1
                    p = draws.beta(p * weight, (1 - p) * weight)
                readings[judge(draws.binomial(family.SHOTS, p) / family.SHOTS, family.SHOTS)["reading"]] += 1
            found.append({"placements": placements, "noise": excess, "readings": dict(sorted(readings.items()))})
        contrast = (truth @ np.array([-1, 1, -1, 1])).mean(0)
        cells = [round(float(part.mean()), 3) for row in contrast for part in np.split(row, [family.COPIES])]
        out[name] = {"expected": expected, "contrast": cells, "settings": found}
    return {
        "schema": "kernel-echo-frames-simulation-v6",
        "trials": trials,
        "contrast_cells": ["off fixed", "off random", "on fixed", "on random"],
        "planted": out,
    }


def collected(entry: dict[str, Any], names: set[str], each: int = family.SHOTS) -> list[dict[str, Array]]:
    """Outcome counts by circuit name per placement, from the group entry of collect.json."""
    if set(entry["measured"]) != names:
        raise ValueError(f"{len(set(entry['measured']) ^ names)} circuits missing or beside the family")
    laws = {name: [np.asarray(law_encoding.dense(d), dtype=float) for d in entry["measured"][name]] for name in names}
    placements = {len(v) for v in laws.values()}
    if len(placements) != 1:
        raise ValueError(f"placements differ between circuits: {sorted(placements)}")
    shots = {name: int(entry["executed"][name]["shots"]) for name in names}
    if set(shots.values()) != {each}:
        raise ValueError(f"shots {sorted(set(shots.values()))}, not {each}")
    return [{name: np.rint(laws[name][p] * each) for name in names} for p in range(placements.pop())]


def assignment(counts: dict[str, Array], copies: int = family.COPIES) -> list[float]:
    """Share of right readings by wire, the lesser of the two prepared bits."""
    total = [np.sum([counts[f"{family.READ}-{bit}-c{n}"] for n in range(copies)], axis=0) for bit in (0, 1)]
    zero = [[family.selector_zero(t, wire) for wire in range(family.WIRES)] for t in total]
    return [round(min(low, 1 - high), 4) for low, high in zip(*zero, strict=True)]


def custody(head: dict[str, Any], executed: dict[str, Any]) -> list[str]:
    """Reasons to void a collected job: the first entry of collect.json and the execution of every circuit."""
    found = [k for k, v in head.items() if k.endswith(("_recorded_job_id", "_recorded_id")) and v]
    if head["submission_complete"] is not True:
        found.append("the submission is not complete")
    if len(head["jobs"]) != 1:
        found.append(f"{len(head['jobs'])} jobs")
    times = {e["calibration"] for e in executed.values()}
    if None in times:
        found.append("a circuit without a known calibration")
    if (
        len(times) != 1
        or any(e["calibration_changed_during_shots"] for e in executed.values())
        or len({json.dumps(v, sort_keys=True) for v in head.get("pub_calibration", {}).values()}) != 1
    ):
        found.append("the calibration changes within the job")
    return found


def analyze(run: Path) -> dict[str, Any]:
    data = (run / "collect.json").read_bytes()
    head, *groups = json.loads(data)
    if [e["group"] for e in groups] != [family.FAMILY]:
        raise ValueError(f"groups {[e['group'] for e in groups]}, not {family.FAMILY} alone")
    if void := custody(head, groups[0]["executed"]):
        raise ValueError(f"void: {'; '.join(void)}")
    counts = collected(groups[0], {c.name for c in family.circuits()})
    right = [assignment(one) for one in counts]
    kept = [n for n, row in enumerate(right) if min(row) >= ASSIGNED]
    p, shots = shares([counts[n] for n in kept])
    by_form = (p @ np.array([-1, 1, -1, 1])).mean(0)
    return {
        "schema": "kernel-echo-frames-analysis-v2",
        "collect_sha256": hashlib.sha256(data).hexdigest(),
        "job_id": groups[0]["job_id"],
        "right_readings_by_placement_and_wire": right,
        "excluded_placements": [n for n in range(len(counts)) if n not in kept],
        **judge(p, shots),
        "contrast_by_form": {
            echo: dict(zip(FORMS, np.round(by_form[n], 4).tolist(), strict=True))
            for n, echo in enumerate(family.ECHOES)
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--trials", type=int, default=64)
    source.add_argument("--run", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    text = json.dumps(analyze(args.run) if args.run else simulate(args.trials), indent=1) + "\n"
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
