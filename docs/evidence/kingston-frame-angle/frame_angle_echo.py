"""The one-angle search of frame_angle.py on the earlier job of ibm_kingston, on other placements.

The job of 2026-12-26 (kernel_echo_frames) ran the complex circuit of e1pie26 in one identity frame four times and in
eight random frames once each, without and with echo pulses, on five placements. None of them holds the coupler
53-39. For each placement and echo setting the angle and its size are chosen on three quarters of the random frames and
scored on the rest, as frame_angle.py does; the identity frame takes no part in a choice. The primary reading is the
echo setting on. The model holds no phase of a wait, so echo off is reported and decides nothing.

A placement carries one angle if R2 on the frames left out is at least R2_LEAST, at least three of the four folds choose
the same angle, and R2 of the control, in which every random frame holds the shots of another, is at most CONTROL_MOST.

--simulate draws jobs of this design, with and without a planted phase, before the shots are read.

Usage: "$PYTHON" docs/evidence/kingston-frame-angle/frame_angle_echo.py [--simulate | --write | --check]
"""

from __future__ import annotations

import argparse
import collections
import functools
import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import frame_angle as first  # noqa: E402
import kernel_echo_frames_rule as echo_rule  # noqa: E402
import kernel_label_shifts_rule as rule  # noqa: E402

import kernel_echo_frames as family  # noqa: E402
import parallel  # noqa: E402
import qrng_seeds  # noqa: E402

Array = np.ndarray[Any, np.dtype[Any]]
Key = tuple[str, int]  # sign and form; form 0 is the identity frame, 1 to 8 are the random frames
RUN = ROOT / "results/live/2026-12-26T055754.280399Z"
RESULT = HERE / "result_echo.json"
POWER = HERE / "power_echo.json"
FORMS, FOLDS, TURN = 1 + family.FRAMES, 4, 3
R2_LEAST, CONTROL_MOST = 0.3, 0.1
TRIALS = 200
SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-27T195709Z.json#0"
ECHOES = ("on", "off")


def names(sign: str, echo: str, form: int) -> list[str]:
    head = f"{family.label('e1pie26', 'cplx', sign, echo, '')}"
    return [f"{head}c{n}" for n in range(family.COPIES)] if form == 0 else [f"{head}f{form - 1}"]


@functools.cache
def programs() -> dict[Key, tuple[list[tuple[str, tuple[int, ...], float]], dict[int, int], Array]]:
    rows = {c.name: c for c in family.circuits()}
    out = {}
    for sign in family.SIGNS:
        ideal = family.law(family.source_of("cplx", sign).circuit)
        for form in range(FORMS):
            circuit = rows[names(sign, "on", form)[0]]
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


def table(key: Key) -> Array:
    """Shifts by name, size and label."""
    angles = np.zeros((len(first.NAMES) * len(first.GRID), len(first.NAMES)))
    for row, (name, size) in enumerate((n, v) for n in range(len(first.NAMES)) for v in first.GRID):
        angles[row, name] = size
    program = programs()[key]
    parts = [first.shifts(program, angles[n : n + 93]) for n in range(0, len(angles), 93)]
    return np.concatenate(parts).reshape(len(first.NAMES), len(first.GRID), -1)


@functools.cache
def tables() -> dict[Key, Array]:
    keys = list(programs())
    return dict(zip(keys, parallel.ordered_map(table, keys, min_items=1), strict=True))


def shifted(right: Array, wrong: Array) -> tuple[Array, float]:
    """Contrast by label over its mean and the shot variance, from counts by copy and label."""
    contrast = (right - wrong) / (right + wrong)
    noise = (1 - contrast**2) / (right + wrong - 1)
    mean = contrast.mean(0)
    return mean / mean.mean(), float(noise.mean()) / len(right) / float(mean.mean()) ** 2


def turned(seen: dict[Key, tuple[Array, float]]) -> dict[Key, tuple[Array, float]]:
    return {(s, f): seen[(s, 1 + (f - 1 + TURN) % family.FRAMES) if f else (s, f)] for s, f in seen}


def scored(seen: dict[Key, tuple[Array, float]], target: dict[Key, tuple[Array, float]]) -> dict[str, Any]:
    """R2 on the random frames left out, and the angle each fold chose."""
    laws = tables()
    errors = {key: ((laws[key] - target[key][0]) ** 2).mean(2) for key in laws}
    picks, missed, total = [], 0.0, 0.0
    for fold in range(FOLDS):
        train = np.sum([e for (_, form), e in errors.items() if form and (form - 1) % FOLDS != fold], axis=0)
        name, size = np.unravel_index(int(train.argmin()), train.shape)
        picks.append([first.NAMES[name], first.GRID[size]])
        for (sign, form), e in errors.items():
            if form and (form - 1) % FOLDS == fold:
                shift, shots = target[(sign, form)]
                missed += float(e[name, size]) - shots
                total += float(((shift - 1) ** 2).mean()) - shots
    agree = collections.Counter(p[0] for p in picks).most_common(1)[0]
    return {"r2_left_out": round(1 - missed / total, 3) if total > 0 else None, "chosen": picks, "agree": list(agree)}


def one_placement(seen: dict[Key, tuple[Array, float]]) -> dict[str, Any]:
    fit, control = scored(seen, seen), scored(seen, turned(seen))
    laws = tables()
    random = [k for k in laws if k[1]]
    whole = np.sum([((laws[k] - seen[k][0]) ** 2).mean(2) - seen[k][1] for k in random], axis=0)
    spread = sum(float(((seen[k][0] - 1) ** 2).mean()) - seen[k][1] for k in random)
    name, size = np.unravel_index(int(whole.argmin()), whole.shape)
    plain = [k for k in laws if not k[1]]
    own = sum(float(((seen[k][0] - 1) ** 2).mean()) - seen[k][1] for k in plain)
    left = sum(float(((laws[k][name, size] - seen[k][0]) ** 2).mean()) - seen[k][1] for k in plain)
    carries = (
        fit["r2_left_out"] is not None
        and fit["r2_left_out"] >= R2_LEAST
        and fit["agree"][1] >= 3
        and (control["r2_left_out"] is None or control["r2_left_out"] <= CONTROL_MOST)
    )
    return {
        "variance_of_the_shifts": round(spread / len(random), 4),
        "identity_variance": round(own / len(plain), 4),
        "identity_r2": round(1 - left / own, 3) if own > 0 else None,
        "best_on_all_random": [first.NAMES[name], first.GRID[size]],
        "fit": fit,
        "control": control,
        "carries_one_angle": carries,
    }


def read() -> tuple[str, list[dict[str, Any]], list[list[int]]]:
    data = (RUN / "collect.json").read_bytes()
    head, entry = json.loads(data)
    if void := echo_rule.custody(head, entry["executed"]):
        raise ValueError(f"void: {'; '.join(void)}")
    counts = echo_rule.collected(entry, {c.name for c in family.circuits()})
    group = json.loads((RUN / "record.json").read_text(encoding="utf-8"))["groups"][0]
    return hashlib.sha256(data).hexdigest(), counts, [r["initial_layout"] for r in group["replicas"]]


def record() -> dict[str, Any]:
    digest, counts, layouts = read()
    out = {}
    for place, qubits in enumerate(layouts):
        cells = {}
        for echo in ECHOES:
            seen = {}
            for sign, form in programs():
                stack = np.array([counts[place][n] for n in names(sign, echo, form)])
                seen[(sign, form)] = shifted(*rule.signed(stack, programs()[(sign, form)][2]))
            cell = one_placement(seen)
            for key in ("best_on_all_random",):
                kind, _, pair = cell[key][0].rpartition(" ")
                if "-" in pair:
                    a, b = (int(v) for v in pair.split("-"))
                    cell["physical_coupler_of_best"] = [qubits[a], qubits[b]]
                else:
                    cell.pop("physical_coupler_of_best", None)
            cells[f"echo {echo}"] = cell
        out[f"center {qubits[0]}"] = {"qubit_of_wire": qubits, **cells}
    return {"schema": "kingston-frame-angle-echo-v1", "run": RUN.name, "collect_sha256": digest, "placements": out}


# Planted phase: Z on the first at CZ 0-1, -0.14 rad, on the model's shifts; the rest of each random frame's variance is
# drawn anew per frame and label.
PLANT_NAME, PLANT_SIZE = first.NAMES.index("Z on the first at CZ 0-1"), first.GRID.index(-0.14)
SHOTS_PER_LABEL = family.SHOTS // 32
LEVEL = 0.36  # contrast of the echo job with an echo


def drawn(item: tuple[int, float, bool]) -> dict[str, Any]:
    seed, residual, planted = item
    draws = np.random.default_rng(seed)
    laws = tables()
    seen = {}
    for sign, form in laws:
        copies = family.COPIES if form == 0 else 1
        clean = laws[(sign, form)][PLANT_NAME, PLANT_SIZE] if planted else np.ones(32)
        clean = clean + math.sqrt(residual) * draws.normal(size=32)
        p = np.clip((1 + LEVEL * clean) / 2, 0, 1)
        right = draws.binomial(SHOTS_PER_LABEL, p, size=(copies, 32))
        seen[(sign, form)] = shifted(right, SHOTS_PER_LABEL - right)
    cell = one_placement(seen)
    return {"carries": cell["carries_one_angle"], "r2": cell["fit"]["r2_left_out"], "agree": cell["fit"]["agree"]}


def simulate() -> dict[str, Any]:
    draws = np.random.default_rng(qrng_seeds.resolve(SEED)[0])
    model = float(np.mean([((tables()[k][PLANT_NAME, PLANT_SIZE] - 1) ** 2).mean() for k in tables() if k[1]]))
    # The job of 2026-12-27 had a variance of 0.079 at 53, of which the one phase left 0.45.
    cases = {
        "planted, no rest": (0.0, True),
        "planted, rest 0.036": (0.036, True),
        "nothing fixed, variance 0.008": (0.008, False),
        "nothing fixed, variance 0.04": (0.04, False),
        "nothing fixed, variance 0.079": (0.079, False),
    }
    out: dict[str, Any] = {"model_variance_of_the_plant": round(model, 4), "trials": TRIALS, "cases": {}}
    for title, (residual, planted) in cases.items():
        items = [(int(v), residual, planted) for v in draws.integers(2**31, size=TRIALS)]
        rows = parallel.ordered_map(drawn, items, min_items=1)
        r2 = sorted(r["r2"] for r in rows if r["r2"] is not None)
        out["cases"][title] = {
            "carries_one_angle": round(sum(r["carries"] for r in rows) / TRIALS, 3),
            "r2_quantiles_5_50_95": [r2[int(q * (len(r2) - 1))] for q in (0.05, 0.5, 0.95)],
            "without_a_variance_beyond_shots": TRIALS - len(r2),
        }
    return {"schema": "kingston-frame-angle-echo-power-v1", "seed": SEED, **out}


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    choice = parser.add_mutually_exclusive_group()
    for flag in ("--write", "--check"):
        choice.add_argument(flag, action="store_true")
    parser.add_argument("--simulate", action="store_true")
    args = parser.parse_args()
    path = POWER if args.simulate else RESULT
    text = json.dumps(simulate() if args.simulate else record(), indent=1) + "\n"
    if args.check:
        if path.read_text(encoding="utf-8") != text:
            print(f"{path.name}: differs from the shots", file=sys.stderr)
            return 1
        print(f"{path.name}: recomputed")
    elif args.write or args.simulate:
        path.write_text(text, encoding="utf-8")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
