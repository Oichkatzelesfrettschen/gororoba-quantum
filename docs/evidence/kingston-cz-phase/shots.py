"""Order of the shots, and the schedule the machine reports, in the job of 2026-12-29T20:59Z.

Does the phase of qubit 151 depend on what a qubit read in the shot before, or on the half of the shots? The predictions
stand in PREDICTION_unused.md. The schedule is that of the provider's metadata: for each coupler the wait between the
preparation of the center and the first cz, between two cz, and between the last cz and the next pulse of the center.

Usage: "$PYTHON" docs/evidence/kingston-cz-phase/shots.py [--check]
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import linearity  # noqa: E402
import unused  # noqa: E402

RECORD = HERE / "shots.json"
RUN = linearity.ROOT / "results/live" / linearity.RUN
rule, family = unused.rule, unused.family
CENTER, TARGET = 151, 138
LEAST_SHOTS = 100
Array = np.ndarray[Any, np.dtype[Any]]


def load() -> tuple[dict[str, Array], dict[str, list[list[str]]], list[list[int]]]:
    """Per circuit the bits in shot order, one column for each qubit of the stars, and the rows of the schedule."""
    record = json.loads((RUN / "record.json").read_text(encoding="utf-8"))
    (raw,) = (p for p in (RUN / "raw").iterdir() if p.is_dir())
    shots, rows = {}, {}
    for n, pub in enumerate(record["execution_pubs"]):
        data = json.loads((raw / f"pub_{n:02d}.json").read_text(encoding="utf-8"))
        part = pub["components"][0]
        words = [data["registers"][names[0]]["bitstrings"] for names in part["registers_by_replica"]]
        lines = ["".join(word[::-1] for word in shot) for shot in zip(*words, strict=True)]
        shots[part["member"]] = np.array([[int(bit) for bit in line] for line in lines])
        timing = data["metadata"]["compilation"]["scheduler_timing"]["timing"]
        rows[part["member"]] = [line.split(",") for line in timing.splitlines()]
    return shots, rows, [r["initial_layout"] for r in record["groups"][0]["replicas"]]


def waits(rows: list[list[str]], center: int, near: int) -> list[int]:
    """In dt: preparation to first cz, longest wait between two cz, last cz to the next pulse of the center."""
    played = [(r[1], int(r[3]), int(r[4])) for r in rows if r[2] == f"Qubit {center}" and r[5] == "play"]
    gates = [(at, size) for name, at, size in played if name in (f"cz_{center}_{near}", f"cz_{near}_{center}")]
    pulses = [(at, at + size) for name, at, size in played if name.startswith(("sx_", "x_"))]
    first, last = gates[0][0], sum(gates[-1])
    between = [b[0] - sum(a) for a, b in zip(gates, gates[1:], strict=False)]
    prepared = max(end for _, end in pulses if end <= first)
    return [first - prepared, max(between), min(at for at, _ in pulses if at >= last) - last]


def main() -> int:
    text = json.dumps(compute(), indent=1) + "\n"
    if "--check" in sys.argv[1:]:
        same = RECORD.read_text(encoding="utf-8") == text
        print(f"{RECORD.name}: {'recomputed' if same else 'differs'}")
        return 0 if same else 1
    RECORD.write_text(text, encoding="utf-8")
    return 0


def compute() -> dict[str, Any]:
    shots, rows, layouts = load()
    qubits = [q for layout in layouts for q in layout]
    site = next(n for n, layout in enumerate(layouts) if layout[0] == CENTER)
    wire = layouts[site].index(TARGET)
    a, b = qubits.index(CENTER), qubits.index(TARGET)
    zero, one = (float(np.mean(shots[f"{family.READ}-{bit}-c0"][:, a] == bit)) for bit in (0, 1))

    def point(bit: int, repeats: int, keep: Any) -> tuple[complex, float] | None:
        """Mean of the center over the kept shots, and the error of its parts; None below LEAST_SHOTS on an axis."""
        parts, errors = [], []
        for axis in "xy":
            kind = "gate" if repeats else "zero"
            data = shots[family.name_of(kind, wire if repeats or bit else 0, bit, repeats, axis)]
            chosen = keep(data) & (data[:, b] == bit)
            if chosen.sum() < LEAST_SHOTS:
                return None
            mean = 1 - 2 * float(data[chosen, a].mean())
            parts.append((mean - (zero - one)) / (zero + one - 1))
            errors.append(math.sqrt(max(1 - mean**2, 1e-3) / chosen.sum()) / (zero + one - 1))
        return complex(*parts), max(errors)

    def split(one_side: Any, other: Any) -> dict[str, Any]:
        out = {}
        for bit in (0, 1):
            for repeats in (0, family.FEW, family.MANY):
                ahead, behind = point(bit, repeats, one_side), point(bit, repeats, other)
                if ahead is None or behind is None:
                    continue
                (p, dp), (q, dq) = ahead, behind
                angle = float(np.angle(p / q))
                error = math.hypot(dp / abs(p), dq / abs(q))
                out[f"neighbor_in_{bit}_cz_{repeats}"] = {
                    "angle": round(angle, 3),
                    "in_errors": round(angle / error, 1),
                    "length_in_errors": round((abs(p) - abs(q)) / math.hypot(dp, dq), 1),
                }
        return out

    def before(column: int, value: int) -> Any:
        return lambda data: np.concatenate([[False], data[:-1, column] == value])

    half = np.arange(family.SHOTS) < family.SHOTS // 2
    by_qubit = {str(q): split(before(n, 1), before(n, 0)) for n, q in enumerate(qubits)}
    largest = max(
        ((abs(v["in_errors"]), q, k) for q, rows_ in by_qubit.items() for k, v in rows_.items()), key=lambda t: t[0]
    )
    schedule = {}
    for layout in layouts:
        for w in (1, 2, 3):
            schedule[f"{layout[0]}-{layout[w]}"] = {
                f"cz_{n}": waits(rows[family.name_of("gate", w, 0, n, "x")], layout[0], layout[w])
                for n in (family.FEW, family.MANY)
            }
    return {
        "schema": "kingston-cz-shot-order-v1",
        "run": linearity.RUN,
        "by_the_center_in_the_shot_before": by_qubit[str(CENTER)],
        "splits_by_a_qubit_in_the_shot_before": {
            "qubits": sorted(int(q) for q, found in by_qubit.items() if found),
            "number": sum(map(len, by_qubit.values())),
            "largest": {"in_errors": largest[0], "qubit": int(largest[1]), "circuits": largest[2]},
        },
        "first_half_less_second": split(lambda data: half, lambda data: ~half),
        "wait_before_between_after_the_cz_dt": schedule,
    }


if __name__ == "__main__":
    raise SystemExit(main())
