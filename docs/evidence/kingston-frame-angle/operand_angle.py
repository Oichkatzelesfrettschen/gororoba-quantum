"""The one-angle and two-angle searches of frame_angle.py on kernel jobs of ibm_kingston without random frames.

The jobs of 2026-11-30 hold five operands in two arms on eight placements. A fixed angle error of one gate predicts the
shift of each of the 32 labels in every one of these ten circuits, so operands take the part that frames have in
frame_angle.py: the angle and its size are chosen on four operands and scored on the fifth, five times over.

- SEARCH: three jobs with an echo, gates not twirled, one compiled program. Their counts are added; the
  second of them twirled its readout.
- TRANSFER: a job 17 hours earlier, in another calibration, with an echo, gates not twirled and another compiled
  program. The angle chosen on all ten circuits of SEARCH is scored there without a new choice. Where both programs
  predict the same shifts for that angle (transfer_prediction_differs_by near 0), this tests the calibration alone.
- TWIRLED: two jobs with the gates twirled, which turns a fixed phase of a gate into a random sign. Reported alone.

The control turns the labels of the measured shifts by 1 to 31 places. A placement carries one angle if R2 on the
operands left out is at least R2_LEAST, at least four of five folds choose the same angle with the same sign, at
most ROLLS_MOST of the 31 turns reach that R2, and R2 on TRANSFER is at least R2_LEAST. A second angle is chosen
with the first held fixed; it adds if R2 on the operands left out grows by GAIN_LEAST and four of five folds agree
on it.

The turns break an error that follows one bit of the label, so they do not exclude such an error when all operands share
it. "after_the_verdict" holds readings added once the verdict was known: the angle by job, and an angle chosen on the
operands of one pair of units and scored on the other pair.

--simulate draws jobs of this design, with and without a planted phase, and reads no shots.

Usage: "$PYTHON" docs/evidence/kingston-frame-angle/operand_angle.py [--simulate | --write | --check]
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
from qiskit import QuantumCircuit, qpy
from qiskit.quantum_info import Statevector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import frame_angle as first  # noqa: E402

import parallel  # noqa: E402
import qrng_seeds  # noqa: E402

Array = np.ndarray[Any, np.dtype[Any]]
Program = tuple[list[tuple[str, tuple[int, ...], float]], dict[int, int], Array]
Key = tuple[str, str]  # operand and arm
Seen = dict[Key, tuple[Array, float]]
LIVE = ROOT / "results/live"
SEARCH = ("2026-11-30T190902.960695Z", "2026-11-30T191025.779596Z", "2026-11-30T191603.857846Z")
TRANSFER = "2026-11-30T014017.250890Z"
TWIRLED = ("2026-11-30T191214.401663Z", "2026-11-30T191420.408613Z")
OPERANDS = ("e1pie3", "e1pie26", "e1mie26", "e1pe3", "e1pe26")
ARMS = ("minus", "plus")
KEYS: tuple[Key, ...] = tuple((o, a) for o in OPERANDS for a in ARMS)
LABELS, SHOTS = 32, 16384
R2_LEAST, ROLLS_MOST, GAIN_LEAST, LEAST_CONTRAST = 0.3, 1, 0.1, 0.15
RESULT, POWER = HERE / "result_operand.json", HERE / "power_operand.json"
SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#924"
TRIALS = 200
ROWS = [(n, v) for n in range(len(first.NAMES)) for v in first.GRID]
ZERO = first.GRID.index(0.0)


@functools.cache
def job(run: str) -> dict[str, Any]:
    group = json.loads((LIVE / run / "record.json").read_text(encoding="utf-8"))["groups"][0]
    if group["group"] != "pathion_complex_kernel_map" or group["backend"] != "ibm_kingston":
        raise ValueError(f"{run}: {group['group']} on {group['backend']}")
    return dict(group)


def layouts(run: str) -> dict[int, list[int]]:
    """Physical qubits by placement, keyed by the qubit of wire 0."""
    return {r["initial_layout"][0]: r["initial_layout"] for r in job(run)["replicas"]}


def star(pairs: set[tuple[int, int]]) -> dict[int, int]:
    """Wire of the program -> wire of the model, with first.COUPLERS: a center, two legs of two, a leaf."""
    near: dict[int, list[int]] = collections.defaultdict(list)
    for a, b in pairs:
        near[a].append(b)
        near[b].append(a)
    if len(pairs) != 5 or len(near) != 6 or sorted(len(v) for v in near.values()) != [1, 1, 1, 2, 2, 3]:
        raise ValueError(f"couplers {sorted(pairs)}")
    center = next(w for w, v in near.items() if len(v) == 3)
    legs = sorted(w for w in near[center] if len(near[w]) == 2)
    if len(legs) != 2:
        raise ValueError(f"couplers {sorted(pairs)}")
    leaf = next(w for w in near[center] if len(near[w]) == 1)
    ends = [next(w for w in near[leg] if w != center) for leg in legs]
    return {center: 0, legs[0]: 1, legs[1]: 2, leaf: 3, ends[0]: 4, ends[1]: 5}


@functools.cache
def programs(run: str) -> dict[tuple[int, str, str], tuple[Program, list[int]]]:
    """Gates, measured bits and noiseless law by placement and circuit, and the physical qubit of each model wire.

    The selector is bit 5 of the register; frame_angle.py reads it as bit 0, so the bits move up by one.
    """
    group = job(run)
    names = [m["name"] for m in group["members"]]
    with (LIVE / run / "isa.qpy").open("rb") as handle:
        circuits = qpy.load(handle)
    registers = {r["initial_layout"][0]: n for n, r in enumerate(group["replicas"])}
    where = {q: c for c, lay in layouts(run).items() for q in lay}
    # The packed circuit of a member measures every placement; its reference copy measures one.
    packed = [c for c in circuits if c.num_clbits == 6 * len(registers)]
    packed = [c for c in packed if c.count_ops().get("measure") == 6 * len(registers)]
    if len(packed) != len(names) - 1:
        raise ValueError(f"{run}: {len(packed)} packed circuits for {len(names)} members")
    out = {}
    ideals = {m["name"]: np.array([float(v) for v in m["ideal"]]) for m in group["members"]}
    wanted = [n for n in names if not n.endswith("_isolated")]
    executed = json.loads((LIVE / run / "collect.json").read_text(encoding="utf-8"))[1]["executed"]
    if [executed[n]["pub"] for n in wanted] != [c.name for c in packed]:
        raise ValueError(f"{run}: the circuits are not in the order of the members")
    for name, circuit in zip(wanted, packed, strict=True):
        _, operand, arm = name.split("_")
        gates: dict[int, list[tuple[str, tuple[int, ...], float]]] = collections.defaultdict(list)
        bits: dict[int, dict[int, int]] = collections.defaultdict(dict)
        for step in circuit.data:
            wires = tuple(circuit.find_bit(q).index for q in step.qubits)
            kind = step.operation.name
            if kind in ("delay", "barrier"):
                continue
            center = where[wires[0]]
            if any(where[w] != center for w in wires):
                raise ValueError(f"{name}: a gate joins two placements")
            if kind == "measure":
                bit = circuit.find_bit(step.clbits[0]).index - 6 * registers[center]
                bits[center][wires[0]] = (bit + 1) % 6
            elif kind in ("rz", "sx", "x", "cz"):
                gates[center].append((kind, wires, float(step.operation.params[0]) if kind == "rz" else 0.0))
            else:
                raise ValueError(f"{name}: gate {kind}")
        ideal = ideals[name].reshape(2, LABELS).T.reshape(-1)
        for center, steps in gates.items():
            to = star({(min(w), max(w)) for k, w, _ in steps if k == "cz"})
            moved = [(k, tuple(to[w] for w in wires), v) for k, wires, v in steps]
            program = (moved, {to[w]: b for w, b in bits[center].items()}, ideal)
            out[(center, operand, arm)] = (program, [q for q, _ in sorted(to.items(), key=lambda p: p[1])])
    return out


def noiseless(program: Program) -> Array:
    """The law of a program by register value, simulated apart from frame_angle.py."""
    gates, bits, _ = program
    circuit = QuantumCircuit(first.WIRES)
    for kind, wires, angle in gates:
        getattr(circuit, kind)(*([angle] if kind == "rz" else []), *wires)
    order = [wire for wire, _ in sorted(bits.items(), key=lambda p: p[1])]
    return np.asarray(Statevector(circuit).probabilities(order))


def table(item: tuple[Program, tuple[int, float] | None]) -> Array:
    """Shifts by name, size and label, with a further fixed angle if one is given."""
    program, held = item
    if held is None and not np.allclose(noiseless(program), program[2], rtol=0, atol=1e-9):
        raise ValueError("a program does not give its ideal law")
    angles = np.zeros((len(ROWS), len(first.NAMES)))
    for row, (name, size) in enumerate(ROWS):
        angles[row, name] = size
    if held:
        angles[:, held[0]] += held[1]
    parts = [first.shifts(program, angles[n : n + 93]) for n in range(0, len(ROWS), 93)]
    return np.concatenate(parts).reshape(len(first.NAMES), len(first.GRID), -1)


def tables(run: str, center: int, held: tuple[int, float] | None = None) -> dict[Key, Array]:
    items = [(programs(run)[(center, *key)][0], held) for key in KEYS]
    out = dict(zip(KEYS, parallel.ordered_map(table, items, min_items=1), strict=True))
    if held is None and not all(np.allclose(t[:, ZERO], 1, rtol=0, atol=1e-9) for t in out.values()):
        raise ValueError(f"{run}, center {center}: the circuits without an extra angle shift a label")
    return out


def shifted(right: Array, wrong: Array) -> tuple[Array, float]:
    """Contrast by label over its mean, and the shot variance of that shift."""
    contrast = (right - wrong) / (right + wrong)
    mean = float(contrast.mean())
    return contrast / mean, float(((1 - contrast**2) / (right + wrong - 1)).mean()) / mean**2


def counts(runs: tuple[str, ...], center: int) -> dict[Key, tuple[Array, Array]]:
    """Counts of right and wrong selectors by label, added over the runs."""
    out = {}
    for operand, arm in KEYS:
        name, total = f"ckmap_{operand}_{arm}", np.zeros(2 * LABELS)
        for run in runs:
            entry = json.loads((LIVE / run / "collect.json").read_text(encoding="utf-8"))[1]
            executed = entry["executed"][name]
            if executed["shots"] != SHOTS or executed["calibration_changed_during_shots"]:
                raise ValueError(f"{run} {name}: {executed['shots']} shots, or two calibrations")
            total += np.rint(np.array(entry["measured"][name])[list(layouts(run)).index(center)] * SHOTS)
        if abs(total.sum() - SHOTS * len(runs)) > LABELS * len(runs):
            raise ValueError(f"{name}: {total.sum()} counts")
        laws = {tuple(m["ideal"]) for run in runs for m in job(run)["members"] if m["name"] == name}
        if len(laws) != 1:
            raise ValueError(f"{name}: the jobs state different ideal laws")
        ideal = np.array([float(v) for v in laws.pop()])
        up = ideal[:LABELS] > ideal[LABELS:]
        zero, one = total[:LABELS], total[LABELS:]
        out[(operand, arm)] = np.where(up, zero, one), np.where(up, one, zero)
    return out


def r2(predicted: dict[Key, Array], seen: Seen) -> float:
    missed = sum(float(((predicted[k] - s) ** 2).mean()) - shots for k, (s, shots) in seen.items())
    total = sum(float(((s - 1) ** 2).mean()) - shots for s, shots in seen.values())
    return 1 - missed / total if total > 0 else float("-inf")


def errors_of(laws: dict[Key, Array], seen: Seen) -> dict[Key, Array]:
    return {k: ((laws[k] - seen[k][0]) ** 2).mean(2) for k in seen}


def least(errors: dict[Key, Array], left: str | None) -> tuple[int, int]:
    total = np.sum([e for (operand, _), e in errors.items() if operand != left], axis=0)
    name, size = np.unravel_index(int(total.argmin()), total.shape)
    return int(name), int(size)


def folds(laws: dict[str, dict[Key, Array]], seen: Seen) -> tuple[float, list[tuple[int, int]]]:
    """R2 over the operands left out and the choice of each fold; laws are given by the operand left out."""
    picks, predicted = [], {}
    for operand in OPERANDS:
        name, size = least(errors_of(laws[operand], seen), operand)
        picks.append((name, size))
        predicted.update({k: laws[operand][k][name, size] for k in KEYS if k[0] == operand})
    return r2(predicted, seen), picks


def digits(value: float) -> float:
    if not math.isfinite(value):
        raise ValueError("no variance beyond the shots, so R2 has no value")
    return round(value, 3)


def spelled(pick: tuple[int, int]) -> list[Any]:
    return [first.NAMES[pick[0]], first.GRID[pick[1]]]


def agreed(picks: list[tuple[int, int]]) -> int:
    """Folds that choose one angle with one sign."""
    return collections.Counter((name, size > ZERO) for name, size in picks).most_common(1)[0][1]


def one_angle(laws: dict[Key, Array], seen: Seen) -> dict[str, Any]:
    same = dict.fromkeys(OPERANDS, laws)
    value, picks = folds(same, seen)
    turned = [folds(same, {k: (np.roll(s, n), v) for k, (s, v) in seen.items()})[0] for n in range(1, LABELS)]
    reach = sum(t >= value for t in turned)
    return {
        "r2_left_out": digits(value),
        "chosen": picks,
        "agree": agreed(picks),
        "turns_that_reach_it": reach,
        "largest_turn": digits(max(turned)),
        "holds_in_search": value >= R2_LEAST and agreed(picks) >= 4 and reach <= ROLLS_MOST,
    }


def physical(pick: tuple[int, int], qubits: list[int]) -> dict[str, Any]:
    kind, _, where = first.NAMES[pick[0]].rpartition(" ")
    if "-" not in where:
        return {"qubit": qubits[int(where)]}
    a, b = (qubits[int(w)] for w in where.split("-"))
    return {"coupler": [a, b], "qubit": {"ZZ at CZ": None, "Z on the first at CZ": a}.get(kind, b)}


def afterwards(center: int, laws: dict[Key, Array], seen: Seen, pick: tuple[int, int]) -> dict[str, Any]:
    by_job = {}
    for run in SEARCH:
        one = {k: shifted(*v) for k, v in counts((run,), center).items()}
        by_job[run] = digits(r2({k: laws[k][pick] for k in KEYS}, one))
    errors, across = errors_of(laws, seen), {}
    for title, there in {"units 1 and 26": True, "units 1 and 3": False}.items():
        scored = [k for k in KEYS if k[0].endswith("26") == there]
        choice = least({k: e for k, e in errors.items() if k not in scored}, None)
        value = r2({k: laws[k][choice] for k in scored}, {k: seen[k] for k in scored})
        across[f"scored on {title}"] = [*spelled(choice), digits(value)]
    return {"r2_by_job": by_job, "chosen_on_the_other_units": across}


def placement(center: int) -> dict[str, Any]:
    found = counts(SEARCH, center)
    level = float(np.mean([((r - w) / (r + w)).mean() for r, w in found.values()]))
    wires = {tuple(programs(run)[(center, *key)][1]) for run in (SEARCH[0], TRANSFER) for key in KEYS}
    if len(wires) != 1:
        raise ValueError(f"center {center}: the circuits use the wires differently")
    qubits = list(wires.pop())
    head = {"qubit_of_model_wire": qubits, "mean_contrast": round(level, 3)}
    if level < LEAST_CONTRAST:
        head["skipped"] = "mean contrast below the least; the readings decide nothing"
    seen = {k: shifted(*v) for k, v in found.items()}
    laws = tables(SEARCH[0], center)
    fit = one_angle(laws, seen)
    pick = least(errors_of(laws, seen), None)
    other = tables(TRANSFER, center)
    kept = {k: shifted(*v) for k, v in counts((TRANSFER,), center).items()}
    random = {k: shifted(*v) for k, v in counts(TWIRLED, center).items()}
    onward = r2({k: other[k][pick] for k in KEYS}, kept)
    held = {p: tables(SEARCH[0], center, (p[0], first.GRID[p[1]])) for p in set(fit["chosen"])}
    single = folds(dict.fromkeys(OPERANDS, laws), seen)[0]
    both, second = folds({o: held[p] for o, p in zip(OPERANDS, fit["chosen"], strict=True)}, seen)
    variance = float(np.mean([((s - 1) ** 2).mean() - v for s, v in seen.values()]))
    return {
        **head,
        "variance_of_the_shifts": round(variance, 4),
        "variance_of_the_shots": round(float(np.mean([v for _, v in seen.values()])), 4),
        "one_angle": {**fit, "chosen": [spelled(p) for p in fit["chosen"]]},
        "chosen_on_all": [*spelled(pick), physical(pick, qubits)],
        "r2_transfer": digits(onward),
        "transfer_prediction_differs_by": round(max(float(abs(laws[k][pick] - other[k][pick]).max()) for k in KEYS), 6),
        "r2_twirled": digits(r2({k: laws[k][pick] for k in KEYS}, random)),
        "variance_twirled": round(float(np.mean([((s - 1) ** 2).mean() - v for s, v in random.values()])), 4),
        "carries_one_angle": "skipped" not in head and fit["holds_in_search"] and onward >= R2_LEAST,
        "two_angles": {
            "r2_left_out": digits(both),
            "second": [spelled(p) for p in second],
            "agree": agreed(second),
            "adds": both - single >= GAIN_LEAST and agreed(second) >= 4,
        },
        "after_the_verdict": afterwards(center, laws, seen, pick),
    }


def record() -> dict[str, Any]:
    if len({hashlib.sha256((LIVE / run / "isa.qpy").read_bytes()).hexdigest() for run in SEARCH + TWIRLED}) != 1:
        raise ValueError("the jobs of the search hold different programs")
    centers = list(layouts(SEARCH[0]))
    if any(layouts(run)[c] != layouts(SEARCH[0])[c] for run in (*SEARCH, *TWIRLED, TRANSFER) for c in centers):
        raise ValueError("the jobs use different placements")
    rows = parallel.ordered_map(placement, centers, min_items=1)
    out = {f"center {c}": row for c, row in zip(centers, rows, strict=True)}
    runs = {
        r: hashlib.sha256((LIVE / r / "collect.json").read_bytes()).hexdigest() for r in (*SEARCH, TRANSFER, *TWIRLED)
    }
    carry = [name for name, row in out.items() if row.get("carries_one_angle")]
    return {"schema": "kingston-operand-angle-v1", "collect_sha256": runs, "carry_one_angle": carry, "placements": out}


PLANT = (first.NAMES.index("Z on the first at CZ 0-1"), first.GRID.index(-0.14))
LEVEL = 0.3


@functools.cache
def model() -> dict[Key, Array]:
    return tables(SEARCH[0], next(iter(layouts(SEARCH[0]))))


def drawn(item: tuple[int, float, bool, dict[Key, Array]]) -> dict[str, Any]:
    seed, rest, planted, laws = item
    draws = np.random.default_rng(seed)
    shots = len(SEARCH) * SHOTS // LABELS
    seen = {}
    for key in KEYS:
        clean = laws[key][PLANT] if planted else np.ones(LABELS)
        clean = clean + math.sqrt(rest) * draws.normal(size=LABELS)
        right = draws.binomial(shots, np.clip((1 + LEVEL * clean) / 2, 0, 1)).astype(float)
        seen[key] = shifted(right, shots - right)
    cell = one_angle(laws, seen)
    return {"holds": cell["holds_in_search"], "r2": cell["r2_left_out"]}


def simulate() -> dict[str, Any]:
    draws = np.random.default_rng(qrng_seeds.resolve(SEED)[0])
    laws = model()
    size = float(np.mean([((t[PLANT] - 1) ** 2).mean() for t in laws.values()]))
    cases = {
        "planted, no rest": (0.0, True),
        "planted, rest as large": (size, True),
        "nothing fixed, variance 0.01": (0.01, False),
        "nothing fixed, variance 0.05": (0.05, False),
    }
    out: dict[str, Any] = {"model_variance_of_the_plant": round(size, 4), "trials": TRIALS, "cases": {}}
    for title, (rest, planted) in cases.items():
        items = [(int(v), rest, planted, laws) for v in draws.integers(2**31, size=TRIALS)]
        rows = parallel.ordered_map(drawn, items, min_items=1)
        values = sorted(r["r2"] for r in rows)
        out["cases"][title] = {
            "holds_in_search": round(sum(r["holds"] for r in rows) / TRIALS, 3),
            "r2_quantiles_5_50_95": [values[int(q * (TRIALS - 1))] for q in (0.05, 0.5, 0.95)],
        }
    return {"schema": "kingston-operand-angle-power-v1", "seed": SEED, **out}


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
    elif args.write:
        path.write_text(text, encoding="utf-8")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
