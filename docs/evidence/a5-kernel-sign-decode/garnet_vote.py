"""The vote per label on the IQM Garnet jobs of the A_5 kernel circuits (prediction-garnet.md).

The ideal law of every sent circuit follows from its PRX and CZ instructions. The last measured bit is the selector.
Usage: "$PYTHON" docs/evidence/a5-kernel-sign-decode/garnet_vote.py [--out FILE | --check FILE]
"""

from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import parallel  # noqa: E402

RUNS = (
    "2026-11-28T034418Z-garnet-a5-complex-kernel-garnet-kernel",
    "2026-11-30T212019Z-garnet-a5-complex-kernel-garnet-replicate-kernel",
    "2026-12-24T050250Z-garnet-a5-complex-kernel-garnet-star-kernel",
    "2026-12-25T041802Z-garnet-a5-kernel-frames-garnet-first-a",
    "2026-12-25T041816Z-garnet-a5-kernel-frames-garnet-first-b",
)
Array = np.ndarray[Any, np.dtype[Any]]


def law(circuit: dict[str, Any]) -> Array:
    """The ideal probabilities as a table [selector, label]."""
    steps = circuit["instructions"]
    (final,) = [s for s in steps if s["name"] == "measure" and s["args"]["key"] == "m"]
    wires = sorted({q for s in steps for q in s["locus"]})
    order = final["locus"][::-1] + [q for q in wires if q not in final["locus"]]
    state = np.zeros([2] * len(order), complex)
    state[(0,) * len(order)] = 1
    for step in steps:
        axes = [order.index(q) for q in step["locus"]]
        if step["name"] == "prx":
            half, phase = step["args"]["angle"] / 2, step["args"]["phase"]
            c, s = np.cos(half), -1j * np.sin(half)
            gate = np.array([[c, s * np.exp(-1j * phase)], [s * np.exp(1j * phase), c]])
            state = np.moveaxis(np.tensordot(gate, state, axes=(1, axes[0])), 0, axes[0])
        elif step["name"] == "cz":
            index: list[Any] = [slice(None)] * len(order)
            index[axes[0]] = index[axes[1]] = 1
            state[tuple(index)] *= -1
        elif step is not final:
            raise ValueError(f"unexpected instruction {step['name']}")
    table = np.abs(state) ** 2
    bits = len(final["locus"])
    return np.asarray(table.reshape(1 << bits, -1).sum(1).reshape(2, -1))


def counts(shots: list[list[int]]) -> Array:
    """Shots by [selector, label], bit c of a shot weighing 2^c."""
    table = np.array(shots)
    return np.bincount(table @ (1 << np.arange(table.shape[1])), minlength=1 << table.shape[1]).reshape(2, -1)


def exact_vote(found: Array, exact: Array, reach: Array) -> bool:
    """Whether every reachable label was read and its vote is the ideal one; no shot or a tie is no vote."""
    return bool((((found[0] > found[1]) == exact) & (found[0] != found[1]))[reach].all())


def shot_order(measured: list[dict[str, Any]]) -> dict[str, int]:
    """Whether a shot remembers the one before, and whether a circuit drifts: chi-square per degree in hundredths."""
    lag, halves = [], []
    for entry in measured:
        for column in np.array(entry["m"], dtype=float).T:
            spread, n = column.std(), len(column)
            if spread < 0.05:
                continue
            z = (column - column.mean()) / spread
            lag.append(((z[1:] * z[:-1]).mean() + 1 / n) * np.sqrt(n - 1))
            first, second = z[: n // 2], z[n // 2 :]
            halves.append((first.mean() - second.mean()) / np.sqrt(1 / len(first) + 1 / len(second)))
    return {
        "bits": len(lag),
        "next_shot_hundredths": round(100 * float(np.mean(np.square(lag)))),
        "two_halves_hundredths": round(100 * float(np.mean(np.square(halves)))),
    }


def run_record(name: str) -> dict[str, Any]:
    folder = ROOT / "results/iqm/runs" / name
    job = json.loads((folder / "submission.json").read_text(encoding="utf-8"))["job"]
    cases = json.loads((folder / "cases.json").read_text(encoding="utf-8"))["jobs"]
    (listed,) = [j for j in cases if j.get("name", j.get("job", job)) == job] if len(cases) > 1 else cases
    measured = json.loads((folder / "raw/measurements.json").read_text(encoding="utf-8"))
    pooled: dict[str, dict[str, list[Array]]] = collections.defaultdict(lambda: collections.defaultdict(list))
    ideal: dict[tuple[str, str], Array] = {}
    single = [0, 0]
    least: list[int] = []
    references, unfit, shuffled = 0, 0, [0, 0]
    for entry, shots in zip(listed["circuits"], measured, strict=True):
        parts = Path(entry["file"]).stem.split("-")
        if len(parts) != 4 or parts[2] not in ("minus", "plus"):
            references += 1
            continue
        operand, kind, arm, _ = parts
        circuit = json.loads((folder / entry["file"]).read_text(encoding="utf-8"))
        table = law(circuit)
        if bool(((table > 1e-6).sum(0) > 1).any()):
            unfit += 1
            continue
        key = (f"{operand}-{kind}", arm)
        exact = table[0] > table[1]
        reach = table.sum(0) > 1e-6
        if key in ideal and not np.array_equal(ideal[key], np.where(reach, exact, -1)):
            raise ValueError(f"{name}: two circuits of {key} have different ideal values")
        ideal[key] = np.where(reach, exact, -1)
        found = counts(shots["m"])
        pooled[key[0]][arm].append(found)
        single[0] += exact_vote(found, exact, reach)
        single[1] += 1
        least.append(int(found.sum(0)[reach].min()))
        # The control pairs each label with the selector of the next shot, which keeps both marginals.
        moved = np.array(shots["m"])
        moved[:, -1] = np.roll(moved[:, -1], 1)
        control = counts(moved.tolist())
        shuffled[0] += exact_vote(control, exact, reach)
        shuffled[1] += 1
    rows = {}
    for operand, arms in sorted(pooled.items()):
        wrong = labels = 0
        fewest = sum(int(t.sum()) for tables in arms.values() for t in tables)
        for arm, tables in arms.items():
            total = np.sum(tables, axis=0)
            truth = ideal[operand, arm]
            wrong += int((((total[0] > total[1]) != truth) | (total[0] == total[1]))[truth >= 0].sum())
            fewest = min(fewest, int(total.sum(0)[truth >= 0].min()))
            labels += int((truth >= 0).sum())
        rows[operand] = {"wrong_labels": wrong, "labels": labels, "fewest_shots_of_a_label": fewest}
    return {
        "run": name,
        "reference_circuits": references,
        "circuits_whose_selector_is_no_function": unfit,
        "operands": rows,
        "shot_order": shot_order(measured),
        "single_circuits_exact": single,
        "fewest_shots_of_a_label_in_a_circuit": min(least),
        "shuffled_circuits_exact": shuffled,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--check", type=Path)
    args = parser.parse_args()
    text = (
        json.dumps(
            {"schema": "garnet-sign-vote-v1", "runs": parallel.ordered_map(run_record, RUNS, min_items=2)}, indent=1
        )
        + "\n"
    )
    if args.check:
        same = args.check.read_text(encoding="utf-8") == text
        print(f"{args.check.name}: {'recomputed' if same else 'differs'}")
        return 0 if same else 1
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
