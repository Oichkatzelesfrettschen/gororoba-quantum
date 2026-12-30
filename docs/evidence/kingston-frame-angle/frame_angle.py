"""One fixed phase error of one CZ gate explains half of the frame shifts on a placement of ibm_kingston.

The job of 2026-12-27 found that a random Pauli frame redraws the error of the sign contrast by label and named no
source. The frames are known, so a fixed angle error of one gate predicts the shift of every label in every frame. This
script simulates each of the 24 circuits (twelve frames, two signs) with one extra angle at a time: a ZZ phase or a Z
phase on either qubit at each CZ of a coupler, or an angle on every sx of a wire. An angle on the x gates is not
modeled: a pair of equal x pulses adds it up. For each placement the angle and its size are chosen on three quarters of
the eleven random frames and scored on the rest, four times over. The identity frame takes no part in a choice and is
scored by itself.

R2 is the part of the variance of the shifts beyond the shots that the model predicts, over the random frames left out.
The control gives every frame the shots of another.

Usage: "$PYTHON" docs/evidence/kingston-frame-angle/frame_angle.py [--write | --check]
"""

from __future__ import annotations

import argparse
import functools
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import kernel_label_shifts_rule as rule  # noqa: E402

import kernel_echo_frames as earlier  # noqa: E402
import kernel_label_shifts as family  # noqa: E402
import parallel  # noqa: E402

Array = np.ndarray[Any, np.dtype[Any]]
Key = tuple[str, int]
RUN = ROOT / "results/live/2026-12-27T044443.777443Z"
RESULT = Path(__file__).with_name("result.json")
WIRES, FOLDS, TURN = 6, 4, 5
GRID = tuple(round(0.02 * n, 2) for n in range(-15, 16))
COUPLERS = ((0, 1), (0, 2), (0, 3), (1, 4), (2, 5))
KINDS = ("ZZ", "Z on the first", "Z on the second")
NAMES = [f"{kind} at CZ {a}-{b}" for kind in KINDS for a, b in COUPLERS] + [f"sx on wire {q}" for q in range(WIRES)]
SIGN = np.array([1.0, -1.0])


@functools.cache
def programs() -> dict[Key, tuple[list[tuple[str, tuple[int, ...], float]], dict[int, int], Array]]:
    """Gates, measured bit of each wire and noiseless law of the first copy of every frame."""
    rows = {c.name: c for c in family.design()}
    out = {}
    for sign in family.SIGNS:
        ideal = earlier.law(earlier.source_of(family.KIND, sign).circuit)
        for form in range(family.FORMS):
            circuit = rows[family.name_of(sign, "on", form, 0)]
            gates, bits = [], {}
            for step in circuit.data:
                wires = tuple(circuit.find_bit(q).index for q in step.qubits)
                name = step.operation.name
                if name == "measure":
                    bits[wires[0]] = circuit.find_bit(step.clbits[0]).index
                elif name in ("rz", "sx", "x", "cz"):
                    gates.append((name, wires, float(step.operation.params[0]) if name == "rz" else 0.0))
                elif name not in ("delay", "barrier"):
                    raise ValueError(f"{circuit.name}: gate {name}")
            out[(sign, form)] = (gates, bits, ideal)
    return out


def shifts(program: tuple[list[tuple[str, tuple[int, ...], float]], dict[int, int], Array], angles: Array) -> Array:
    """Contrast by label over its mean, for each row of extra angles in the order of NAMES."""
    gates, bits, ideal = program
    many, pairs = len(angles), len(COUPLERS)
    state = np.zeros((many, *(2,) * WIRES), dtype=complex)
    state.reshape(many, -1)[:, 0] = 1

    def shape(*wires: int) -> list[int]:
        return [2 if q in wires else 1 for q in range(WIRES)]

    def turn_z(state: Array, wire: int, angle: Array) -> Array:
        return np.asarray(state * np.exp(-0.5j * np.outer(angle, SIGN)).reshape([len(angle), *shape(wire)]))

    def turn_x(state: Array, wire: int, angle: Array) -> Array:
        c, s = (v.reshape((many, *(1,) * (WIRES - 1))) for v in (np.cos(angle / 2), -1j * np.sin(angle / 2)))
        zero, one = np.take(state, 0, wire + 1), np.take(state, 1, wire + 1)
        return np.stack([c * zero + s * one, s * zero + c * one], wire + 1)

    for name, wires, angle in gates:
        if name == "rz":
            state = turn_z(state, wires[0], np.array([angle]))
        elif name in ("sx", "x"):
            extra = angles[:, 3 * pairs + wires[0]] if name == "sx" else np.zeros(many)
            state = turn_x(state, wires[0], (math.pi / 2 if name == "sx" else math.pi) + extra)
        else:
            a, b = sorted(wires)
            k = COUPLERS.index((a, b))
            state = state * np.array([[1, 1], [1, -1]]).reshape(shape(a, b))
            both = np.exp(-0.5j * angles[:, k, None, None] * np.outer(SIGN, SIGN))
            state = state * both.reshape([many, *shape(a, b)])
            state = turn_z(turn_z(state, a, angles[:, pairs + k]), b, angles[:, 2 * pairs + k])
    order = [0] * WIRES
    for wire, bit in bits.items():
        order[WIRES - 1 - bit] = wire + 1
    law = np.transpose(np.abs(state) ** 2, [0, *order]).reshape(many, -1)
    right, wrong = rule.signed(law, ideal)
    contrast = (right - wrong) / (right + wrong)
    return np.asarray(contrast / contrast.mean(1, keepdims=True))


def table(key: Key) -> Array:
    """Shifts by name, size and label."""
    angles = np.zeros((len(NAMES) * len(GRID), len(NAMES)))
    for row, (name, size) in enumerate((n, v) for n in range(len(NAMES)) for v in GRID):
        angles[row, name] = size
    program = programs()[key]
    parts = [shifts(program, angles[n : n + 93]) for n in range(0, len(angles), 93)]
    return np.concatenate(parts).reshape(len(NAMES), len(GRID), -1)


def scored(errors: dict[Key, Array], seen: dict[Key, tuple[Array, float]]) -> dict[str, Any]:
    picks, missed, total = [], 0.0, 0.0
    for fold in range(FOLDS):
        train = np.sum([e for (_, form), e in errors.items() if form and form % FOLDS != fold], axis=0)
        name, size = np.unravel_index(int(train.argmin()), train.shape)
        picks.append([NAMES[name], GRID[size]])
        for (sign, form), e in errors.items():
            if form % FOLDS == fold and form:
                shift, shots = seen[(sign, form)]
                missed += float(e[name, size]) - shots
                total += float(((shift - 1) ** 2).mean()) - shots
    return {"r2_left_out": round(1 - missed / total, 3), "chosen": picks}


def record() -> dict[str, Any]:
    keys = list(programs())
    laws = dict(zip(keys, parallel.ordered_map(table, keys, min_items=1), strict=True))
    clean = max(float(abs(law[:, GRID.index(0.0)] - 1).max()) for law in laws.values())
    if clean > 1e-9:
        raise ValueError("the circuits without an extra angle shift a label")
    kind, digest, counts, _ = rule.read(RUN)
    replicas = json.loads((RUN / "record.json").read_text(encoding="utf-8"))["groups"][0]["replicas"]
    out = {}
    for place, qubits in enumerate(one["initial_layout"] for one in replicas):
        seen = {}
        for sign in family.SIGNS:
            right, wrong = rule.stacked(counts, rule.names_of(kind, sign, "on", range(family.FORMS)), place)
            contrast = (right - wrong) / (right + wrong)
            noise = (1 - contrast**2) / (right + wrong - 1)
            for form in range(family.FORMS):
                mean = contrast[form].mean(0)
                shots = float(noise[form].mean()) / family.COPIES / float(mean.mean()) ** 2
                seen[(sign, form)] = (mean / mean.mean(), shots)
        moved = {(sign, form): seen[(sign, (form + TURN) % family.FORMS)] for sign, form in keys}
        parts: dict[str, Any] = {}
        for title, target in {"fit": seen, "control": moved}.items():
            errors = {key: ((laws[key] - target[key][0]) ** 2).mean(2) for key in keys}
            parts[title] = scored(errors, target)
        whole = np.sum([((laws[k] - seen[k][0]) ** 2).mean(2) - seen[k][1] for k in keys if k[1]], axis=0)
        spread = float(sum(float(((seen[k][0] - 1) ** 2).mean()) - seen[k][1] for k in keys if k[1]))
        best = sorted(range(len(NAMES)), key=lambda n: float(whole[n].min()))[:3]
        plain = [k for k in keys if not k[1]]
        name, size = np.unravel_index(int(whole.argmin()), whole.shape)
        left = sum(float(((laws[k][name, size] - seen[k][0]) ** 2).mean()) - seen[k][1] for k in plain)
        own = sum(float(((seen[k][0] - 1) ** 2).mean()) - seen[k][1] for k in plain)
        parts["identity_frame"] = {"variance": round(own / len(plain), 4), "r2": round(1 - left / own, 3)}
        parts["variance_of_the_shifts"] = round(spread / (len(keys) - len(family.SIGNS)), 4)
        parts["best_on_all_frames"] = [
            [NAMES[n], GRID[int(whole[n].argmin())], round(1 - float(whole[n].min()) / spread, 3)] for n in best
        ]
        out[f"center {qubits[0]}"] = {"qubit_of_wire": qubits, **parts}
    return {"schema": "kingston-frame-angle-v1", "run": RUN.name, "collect_sha256": digest, "placements": out}


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--write", action="store_true")
    choice.add_argument("--check", action="store_true")
    args = parser.parse_args()
    text = json.dumps(record(), indent=1) + "\n"
    if args.write:
        RESULT.write_text(text, encoding="utf-8")
    elif args.check:
        if RESULT.read_text(encoding="utf-8") != text:
            print(f"{RESULT.name}: differs from the shots", file=sys.stderr)
            return 1
        print(f"{RESULT.name}: recomputed")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
