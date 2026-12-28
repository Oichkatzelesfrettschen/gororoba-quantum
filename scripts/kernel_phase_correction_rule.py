"""Whether one virtual Z removes the frame shifts of the sign contrast on ibm_kingston, and at which size.

The circuits are those of gororoba_quantum/kernel_phase_correction.py. For one placement and one arm, the shift of a
label is its sign contrast over the mean contrast of the circuit, and V is the mean square of the shift less one beyond
the shots, over the random forms and both signs. The verdict rests on V alone: fall is the lesser V of the two middle
arms over V of the arm without correction.

On the placement of qubit 53, in this order:
  no test    V of the arm without correction is below LEAST_V;
  corrects   fall is at most FALL and V at 0.24 rad is at most HALF of the lesser V at 0.24 rad of the controls;
  refuted    V at 0.16 rad is no lower than without correction;
  open       else.
Without a phase the arm of 0.24 rad has the V of the controls, so a fall by unequal noise of the arms alone never
reads corrects.
The control holds if on both other placements V at 0.16 rad is above V without correction. The verdict is the reading if
the control holds, and "control failed" if not.

The phase itself is read by the circuits that repeat the cz 0, 4 and 16 times with the first qubit in a superposition:
the angle per cz, for the second qubit in 0 and in 1. Their mean is the Z phase of the first qubit, and half their
difference the ZZ phase. Its state is "found" at -PRESENT or less, "other sign" at
PRESENT or more, "absent" between them and "not read" without an angle. It separates what a verdict leaves open.

Two sizes of the phase are reported beside it and decide nothing: the least value of a parabola in phi through V, and
theta of a fit of the noiseless model, one Z phase -theta on wire 0 at each cz with wire 1 with a free damping. A second
coherent error moves theta.

--simulate draws jobs: the model's shifts, with or without a second coherent error, a further variance drawn anew for
each form, sign and label, either once for all arms or for each circuit, and binomial shots.

Usage: "$PYTHON" scripts/kernel_phase_correction_rule.py RUN [--out FILE | --check FILE]
       "$PYTHON" scripts/kernel_phase_correction_rule.py --simulate [--out FILE | --check FILE]
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any, NamedTuple

import numpy as np
from qiskit import QuantumCircuit

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [
    str(ROOT / "scripts"),
    str(ROOT / "gororoba_quantum"),
    str(ROOT / "docs/evidence/kingston-frame-angle"),
]
import frame_angle as search  # noqa: E402
import kernel_echo_frames_rule as first_rule  # noqa: E402
import kernel_label_shifts_rule as label_rule  # noqa: E402

import kernel_echo_frames as earlier  # noqa: E402
import kernel_phase_correction as family  # noqa: E402
import parallel  # noqa: E402
import qrng_seeds  # noqa: E402

Array = np.ndarray[Any, np.dtype[Any]]
LEAST_V = 0.03  # at 53 without correction; 0.079 in the job of 2026-12-27
FALL = 0.7
HALF = 0.5
PRESENT = 0.07  # rad per cz, in size; the job of 2026-12-27 fits -0.14, and -0.20 with a free damping
LEAST_LENGTH = 0.1  # of the mean along x and y, below which its angle is not read
VERDICTS = ("corrects", "refuted", "open", "no test", "control failed")
RIVALS = (
    ("Z on the first at CZ 0-2", -0.10),
    ("Z on the first at CZ 0-3", -0.10),
    ("Z on the second at CZ 0-1", -0.10),
    ("ZZ at CZ 0-1", -0.10),
    ("sx on wire 0", 0.05),
)
ASSIGNED, LEAST_CONTRAST = first_rule.ASSIGNED, label_rule.LEAST_CONTRAST
LABELS = 32
DELTAS = np.round(np.arange(-0.40, 0.4501, 0.01), 2)
THETAS = np.round(np.arange(-0.20, 0.3401, 0.01), 2)
PHI = np.array(family.PHASES)
SIGN_NAMES = family.SIGNS
PLAN_SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-27T195713Z.json#3"
TRIALS = 1000


def form_model(item: tuple[QuantumCircuit, Array, str, float]) -> Array:
    """Shifts of one circuit without correction by delta and label; ideal is the noiseless law of its sign."""
    circuit, ideal, rival, size = item
    name = search.NAMES.index("Z on the first at CZ 0-1")
    angles = np.zeros((len(DELTAS), len(search.NAMES)))
    angles[:, name] = DELTAS
    if rival:
        angles[:, search.NAMES.index(rival)] = size
    gates, bits = [], {}
    for step in circuit.data:
        wires = tuple(circuit.find_bit(q).index for q in step.qubits)
        op = step.operation.name
        if op == "measure":
            bits[wires[0]] = circuit.find_bit(step.clbits[0]).index
        elif op in ("rz", "sx", "x", "cz"):
            gates.append((op, wires, float(step.operation.params[0]) if op == "rz" else 0.0))
    return search.shifts((gates, bits, ideal), angles)


@functools.cache
def model(rival: str = "", size: float = 0.0) -> Array:
    """Shifts of the noiseless model by sign, form, delta and label; rival names a second angle of a fixed size."""
    rows = {c.name: c for c in family.design()}
    ideal = {s: earlier.law(earlier.source_of(family.KIND, s).circuit) for s in SIGN_NAMES}
    items = [(rows[family.name_of(s, 0, f)], ideal[s], rival, size) for s in SIGN_NAMES for f in range(family.FORMS)]
    shifts = np.asarray(parallel.ordered_map(form_model, items, min_items=2))
    return shifts.reshape(len(SIGN_NAMES), family.FORMS, *shifts.shape[1:])


def shifted(right: Array, wrong: Array) -> tuple[Array, Array]:
    """Shift and shot variance from counts by sign, form, arm and label."""
    contrast = (right - wrong) / (right + wrong)
    mean = contrast.mean(-1, keepdims=True)
    noise = (1 - contrast**2) / (right + wrong - 1) / mean**2
    return contrast / mean, noise.mean(-1)


def variances(shift: Array, noise: Array) -> Array:
    """V by arm over the random forms and both signs, from arrays by sign, form and arm."""
    v = np.asarray((((shift - 1) ** 2).mean(-1) - noise)[:, 1:].mean((0, 1)))
    if not np.isfinite(v).all():
        raise ValueError(f"V has no value in the arms {np.flatnonzero(~np.isfinite(v)).tolist()}")
    return v


def parabola(v: Array) -> tuple[float | None, float]:
    """(phi of the least value, the value there) of the fit to V by arm; none if the curvature is not positive."""
    c, b, a = np.polyfit(PHI, v, 2)
    if c <= 0:
        return None, float(v.min())
    vertex = float(-b / (2 * c))
    return vertex, float(a + b * vertex + c * vertex**2)


def fitted(shift: Array, weight: Array) -> tuple[float, float]:
    """(theta, damping) of the model fit to the shifts by sign, form, arm and label, weighted by circuit."""
    laws = model()
    seen = shift - 1
    best = (math.inf, 0.0, 0.0)
    for theta in THETAS:
        index = [int(np.argmin(np.abs(DELTAS - (phi - theta)))) for phi in PHI]
        want = laws[:, :, index] - 1
        scale = float(np.clip((weight * want * seen).sum() / max(float((weight * want**2).sum()), 1e-12), 0.0, 1.5))
        miss = float((weight * (scale * want - seen) ** 2).sum())
        if miss < best[0]:
            best = (miss, float(theta), scale)
    return best[1], best[2]


def direct(counts: dict[str, Array]) -> dict[str, Any]:
    """Angle per cz on wire 0 of one placement, from the shots whose wire 1 reads as prepared."""
    index = np.arange(2**earlier.WIRES)
    first, second = (index >> wire & 1 for wire in family.PAIR)
    angles, errors, lengths = [], [], []
    for bit in (0, 1):
        points, spread = [], []
        for repeats in family.REPEATS:
            sides = []
            for axis in "xy":
                law = np.where(second == bit, counts[family.direct_name(bit, repeats, axis)], 0)
                kept = max(float(law.sum()), 1.0)
                sides.append((float((law * (1 - 2 * first)).sum() / kept), kept))
            points.append(complex(sides[0][0], sides[1][0]))
            spread.append(1 / (max(abs(points[-1]), 1e-9) * math.sqrt(min(sides[0][1], sides[1][1]))))
        lengths.append([round(abs(z), 4) for z in points])
        if min(map(abs, points)) < LEAST_LENGTH:
            return {"z": None, "zz": None, "error": None, "length": lengths}
        few, many = (float(np.angle(z / points[0])) for z in points[1:])
        guess = few * family.REPEATS[2] / family.REPEATS[1]
        many += 2 * math.pi * round((guess - many) / (2 * math.pi))
        angles.append(many / family.REPEATS[2])
        errors.append(math.hypot(spread[0], spread[2]) / family.REPEATS[2])
    return {
        "z": round((angles[0] + angles[1]) / 2, 5),
        "zz": round((angles[0] - angles[1]) / 2, 5),
        "error": round(math.hypot(*errors) / 2, 5),
        "length": lengths,
    }


def state_of(z: float | None) -> str:
    """What the direct reading says of the phase found on 2026-12-27."""
    if z is None:
        return "not read"
    return "found" if z <= -PRESENT else "other sign" if z >= PRESENT else "absent"


def placement(right: Array, wrong: Array) -> dict[str, Any]:
    shift, noise = shifted(right, wrong)
    v = variances(shift, noise)
    vertex, least = parabola(v)
    level = ((right - wrong) / (right + wrong)).mean(-1, keepdims=True)
    theta, scale = fitted(shift, level**2)
    identity = (((shift - 1) ** 2).mean(-1) - noise)[:, 0].mean(0)
    return {
        "fall": round(float(min(v[1], v[2]) / v[0]), 6) if v[0] > 0 else None,
        "v_by_arm": [round(float(x), 6) for x in v],
        "contrast_by_arm": [
            round(float(x), 4) for x in ((right - wrong).sum(-1) / (right + wrong).sum(-1)).mean((0, 1))
        ],
        "identity_v_by_arm": [round(float(x), 4) for x in identity],
        "vertex": None if vertex is None else round(vertex, 3),
        "v_at_vertex": round(least, 4),
        "theta": round(theta, 3),
        "damping": round(scale, 3),
    }


def judge(places: list[dict[str, Any]]) -> dict[str, Any]:
    """Reading of the three placements in the order of family.LAYOUTS."""
    own, controls = places[0], places[1:]
    if own["v_by_arm"][0] < LEAST_V:
        reading = "no test"
    elif own["fall"] <= FALL and own["v_by_arm"][3] <= HALF * min(p["v_by_arm"][3] for p in controls):
        reading = "corrects"
    else:
        reading = "refuted" if own["v_by_arm"][2] >= own["v_by_arm"][0] else "open"
    # A placement without the phase takes the correction as an error, which raises V.
    held = all(p["v_by_arm"][2] > p["v_by_arm"][0] for p in controls)
    return {"reading": reading, "control_holds": held, "verdict": reading if held else "control failed"}


def read(run: Path) -> tuple[str, list[tuple[Array, Array] | None], list[int], list[dict[str, Any]]]:
    """The digest of the counts, right and wrong signs per layout by sign, form, arm and label, the layouts left out and
    the phase read directly on each."""
    data = (run / "collect.json").read_bytes()
    head, *groups = json.loads(data)
    if len(groups) != 1 or groups[0]["group"] != family.FAMILY:
        raise ValueError(f"groups {[g['group'] for g in groups]}")
    if void := first_rule.custody(head, groups[0]["executed"]):
        raise ValueError(f"void: {'; '.join(void)}")
    record = json.loads((run / "record.json").read_text(encoding="utf-8"))["groups"][0]
    layouts = tuple(tuple(r["initial_layout"]) for r in record["replicas"])
    index = family.placed(layouts)
    if index is None:
        raise ValueError(f"void: placements {layouts}")
    counts = first_rule.collected(groups[0], {c.name for c in family.design()})
    ideal = {s: earlier.law(earlier.source_of(family.KIND, s).circuit) for s in SIGN_NAMES}
    out: list[tuple[Array, Array] | None] = []
    left_out = []
    for place, found in enumerate(index):
        one = counts[found]
        sides = [
            [
                [label_rule.signed(one[family.name_of(s, arm, f)], ideal[s]) for arm in range(len(PHI))]
                for f in range(family.FORMS)
            ]
            for s in SIGN_NAMES
        ]
        right, wrong = (np.array([[[a[k] for a in f] for f in s] for s in sides]) for k in (0, 1))
        level = float(((right - wrong).sum(-1) / (right + wrong).sum(-1))[..., 0].mean())  # without correction
        thin = float((right + wrong).min()) < 2  # a label whose contrast or variance has no value
        if thin or min(first_rule.assignment(one, 1)) < ASSIGNED or level < LEAST_CONTRAST:
            left_out.append(place)
            out.append(None)
        else:
            out.append((right, wrong))
    if 0 in left_out or len(left_out) > 1:
        raise ValueError(f"void: placements {left_out} left out")
    return hashlib.sha256(data).hexdigest(), out, left_out, [direct(counts[found]) for found in index]


def analyze(run: Path) -> dict[str, Any]:
    digest, counts, left_out, phases = read(run)
    places = [placement(*c) for c in counts if c is not None]
    record = json.loads((run / "record.json").read_text(encoding="utf-8"))["groups"][0]
    layouts = [r["initial_layout"] for r in record["replicas"]]
    order = family.placed(layouts) or []
    named = [layouts[order[n]] for n in range(len(family.LAYOUTS)) if n not in left_out]
    kept = [p for n, p in enumerate(phases) if n not in left_out]
    rows = [{"qubit_of_wire": q, **p, "direct": d} for q, p, d in zip(named, places, kept, strict=True)]
    head = {"run": run.name, "collect_sha256": digest, "excluded_placements": left_out}
    return {
        "schema": "kernel-phase-correction-v1",
        **head,
        "placements": rows,
        **judge(places),
        "phase": state_of(phases[0]["z"]),
    }


class Case(NamedTuple):
    theta: float
    damping: float
    rest: float  # variance beyond the model
    shared: bool  # one draw for all arms of a form and sign
    level: float
    rival: str = ""
    size: float = 0.0
    by_arm: tuple[float, ...] = ()  # rest of each arm in place of one rest, drawn anew for each circuit


# The placement of 53 in the job of 2026-12-27: V 0.079, contrast 0.393. The noiseless fit gave 0.14 and left 0.45 of V.
CENTER = {
    "phase 0.14, rest 0.036 shared": Case(0.14, 1.0, 0.036, True, 0.39),
    "phase 0.14, rest 0.036 anew": Case(0.14, 1.0, 0.036, False, 0.39),
    "phase 0.20 damped 0.75, rest 0.036 shared": Case(0.20, 0.75, 0.036, True, 0.39),
    "phase 0.10, rest 0.036 shared": Case(0.10, 1.0, 0.036, True, 0.39),
    **{f"phase 0.14 with {rival}, {size}": Case(0.14, 1.0, 0.036, True, 0.39, rival, size) for rival, size in RIVALS},
    **{f"{rival}, {size}, alone": Case(0.0, 1.0, 0.036, True, 0.39, rival, size) for rival, size in RIVALS},
    "no phase, variance 0.079 shared": Case(0.0, 1.0, 0.079, True, 0.39),
    "no phase, variance 0.079 anew": Case(0.0, 1.0, 0.079, False, 0.39),
    "no phase, variance 0.10 and 0.03 in turn": Case(0.0, 1.0, 0.0, False, 0.39, by_arm=(0.10, 0.03, 0.10, 0.03)),
    "no phase, variance 0.10 and 0.01 at 0.16": Case(0.0, 1.0, 0.0, False, 0.39, by_arm=(0.10, 0.10, 0.01, 0.10)),
    "phase 0.14, variance 0.03 and 0.10 in turn": Case(0.14, 1.0, 0.0, False, 0.39, by_arm=(0.03, 0.10, 0.03, 0.10)),
    "phase 0.05, rest 0.036 shared": Case(0.05, 1.0, 0.036, True, 0.39),
    "phase 0.20, rest 0.036 shared": Case(0.20, 1.0, 0.036, True, 0.39),
    "phase 0.30, rest 0.036 shared": Case(0.30, 1.0, 0.036, True, 0.39),
    "phase -0.14, rest 0.036 shared": Case(-0.14, 1.0, 0.036, True, 0.39),
    **{
        f"phase {size} on qubit 53 and {turn * size} on 39": Case(
            size, 1.0, 0.036, True, 0.39, "Z on the second at CZ 0-1", -turn * size
        )
        for size, turn in ((0.07, 1), (0.07, -1), (0.10, 1))
    },
}
CONTROLS = {
    "quiet 67": Case(0.0, 1.0, 0.004, True, 0.36),
    "quiet 109": Case(0.0, 1.0, 0.013, True, 0.40),
}
SHOTS_PER_LABEL = family.SHOTS // LABELS


def drawn(case: Case, draws: np.random.Generator) -> dict[str, Any]:
    laws = model(case.rival, case.size)
    index = [int(np.argmin(np.abs(DELTAS - (phi - case.theta)))) for phi in PHI]
    want = 1 + case.damping * (laws[:, :, index] - 1)
    shape = (len(SIGN_NAMES), family.FORMS, 1 if case.shared else len(PHI), LABELS)
    rest = np.sqrt(np.array(case.by_arm or (case.rest,)))[:, None]
    p = np.clip((1 + case.level * (want + rest * draws.normal(size=shape))) / 2, 0, 1)
    right = draws.binomial(SHOTS_PER_LABEL, p)
    return placement(right, SHOTS_PER_LABEL - right)


def trial(item: tuple[str, int]) -> dict[str, Any]:
    name, seed = item
    draws = np.random.default_rng(seed)
    places = [drawn(CENTER[name], draws), *(drawn(c, draws) for c in CONTROLS.values())]
    return {**judge(places), "places": places}


def quantiles(values: list[float]) -> list[float]:
    return [values[int(q * (len(values) - 1))] for q in (0.05, 0.5, 0.95)] if values else []


def simulate(trials: int = TRIALS) -> dict[str, Any]:
    draws = np.random.default_rng(qrng_seeds.resolve(PLAN_SEED)[0])
    out: dict[str, Any] = {}
    for name in CENTER:
        rows = parallel.ordered_map(trial, [(name, int(v)) for v in draws.integers(2**31, size=trials)], min_items=1)
        readings = [r["verdict"] for r in rows]
        fall = sorted(r["places"][0]["fall"] for r in rows if r["places"][0]["fall"] is not None)
        theta = sorted(r["places"][0]["theta"] for r in rows)
        vertex = sorted(r["places"][0]["vertex"] for r in rows if r["places"][0]["vertex"] is not None)
        out[name] = {
            "readings": {k: round(readings.count(k) / trials, 3) for k in VERDICTS},
            "control_holds": round(sum(r["control_holds"] for r in rows) / trials, 3),
            "fall_5_50_95": quantiles(fall),
            "theta_5_50_95": quantiles(theta),
            "vertex_5_50_95": quantiles(vertex),
            "v_by_arm_mean": [round(float(x), 4) for x in np.mean([r["places"][0]["v_by_arm"] for r in rows], 0)],
        }
    experiment = "kingston-kernel-phase-correction-plan"
    frames = ("gororoba_quantum/kernel_phase_correction.py", "FRAME_SEED", experiment, family.FRAME_SEED)
    plan = ("scripts/kernel_phase_correction_rule.py", "PLAN_SEED", experiment, PLAN_SEED)
    return {
        "schema": "kernel-phase-correction-power-v1",
        "seed_source": qrng_seeds.seed_record(*plan),
        "design": {"seed_source": qrng_seeds.seed_record(*frames)},
        "trials": trials,
        "cases": out,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("run", type=Path, nargs="?")
    source.add_argument("--simulate", action="store_true")
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--out", type=Path)
    choice.add_argument("--check", type=Path)
    args = parser.parse_args()
    text = json.dumps(simulate() if args.simulate else analyze(args.run), indent=1) + "\n"
    if args.check:
        if args.check.read_text(encoding="utf-8") != text:
            print(f"{args.check.name}: differs", file=sys.stderr)
            return 1
        print(f"{args.check.name}: recomputed")
    elif args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
