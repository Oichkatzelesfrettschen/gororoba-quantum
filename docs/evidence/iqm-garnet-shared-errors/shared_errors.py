"""Errors that several qubits of the first Garnet star share in one shot, and what the loss of its center explains.

Everything is read from two retained coupler checks of 2026-12-25 and the level check of 2026-12-27; no shots were
taken. Three parts, each deterministic:

  joint    for circuits whose noiseless outcome is one bit string: the connected correlation of the errors of each
           pair, the shots with all four bits wrong beside the number that independent errors give, and G2 per degree
           of freedom against independence.
  start    the wrong share of QB8 in the 32 circuits on basis states, fitted by a loss at each CZ that finds QB8 in 1,
           by leaf, with and without a share of the shots lost whatever the gates. A lost excitation is followed
           through the later flips, so the wrong share saturates. Scored on circuits left out by cell.
  kernel   the log loss of contrast that the fitted loss alone gives the framed and compiled kernel circuits.

Usage: "$PYTHON" docs/evidence/iqm-garnet-shared-errors/shared_errors.py [--write | --check]
"""

from __future__ import annotations

import argparse
import collections
import itertools
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_gate_loss_case as gate_loss  # noqa: E402
import iqm_link_check as link_check  # noqa: E402

import iqm_records  # noqa: E402
import parallel  # noqa: E402

Array = np.ndarray[Any, np.dtype[Any]]
RUNS = ROOT / "results/iqm/runs"
LEVELS = "2026-12-27T043837Z-garnet-qb8-level-check-garnet-levels"
RESULT = Path(__file__).with_name("result.json")
CENTER = gate_loss.CENTER
LEAVES = (0, 1, 3)
READ_ONE = (0.008, 0.035)  # wrong share of QB8 in the readout circuits of the two runs, for a prepared 0 and 1
LOST_READS_ONE = 0.75  # reading of a shot of the fixed share, from docs/evidence/iqm-garnet-center-dropout


def shots_of(name: str) -> list[tuple[str, dict[str, Any], Array]]:
    run = iqm_records.read_run(RUNS / name)
    return [
        (
            Path(row["file"]).stem,
            json.loads((RUNS / name / row["file"]).read_text(encoding="utf-8")),
            np.asarray(measured["m"]),
        )
        for row, measured in zip(run.row["circuits"], run.completed_measurements(), strict=True)
    ]


def independent(wrong: Array) -> tuple[Array, Array]:
    """Counts of the 16 error patterns, and the counts that independent errors of the same sizes give."""
    counts = np.bincount(wrong @ [8, 4, 2, 1], minlength=16).astype(float)
    p = wrong.mean(0)
    law = [math.prod(p[q] if bits[q] else 1 - p[q] for q in range(4)) for bits in itertools.product((0, 1), repeat=4)]
    return counts, len(wrong) * np.array(law)


def joint(circuits: list[Array], patch: tuple[str, ...]) -> dict[str, Any]:
    tables = [independent(w) for w in circuits]
    g2 = [2 * float((n[n > 0] * np.log(n[n > 0] / e[n > 0])).sum()) / 11 for n, e in tables]
    pairs = {}
    for a, b in itertools.combinations(range(4), 2):
        values = [float(np.cov(w[:, a], w[:, b])[0, 1]) for w in circuits]
        spread = float(np.std(values, ddof=1)) / math.sqrt(len(values))
        pairs[f"{patch[a]}, {patch[b]}"] = [round(float(np.mean(values)), 5), round(spread, 5)]
    return {
        "circuits": len(circuits),
        "g2_per_degree": round(float(np.mean(g2)), 2),
        "pair_correlation": pairs,
        "all_four_wrong": int(sum(n[15] for n, _ in tables)),
        "all_four_wrong_if_independent": round(float(sum(e[15] for _, e in tables)), 1),
    }


def joint_part(patch: tuple[str, ...], checks: list[tuple[str, dict[str, Any], Array]]) -> dict[str, Any]:
    groups: dict[str, list[Array]] = collections.defaultdict(list)
    for stem, circuit, shots in checks:
        if stem.startswith("read-"):
            name, bits = "2026-12-25, no CZ", [int(b) for b in stem.split("-")[1]]
        elif "-zz-" in stem:
            gates = sum(step["name"] == "cz" for step in circuit["instructions"])
            name = f"2026-12-25, {'6 to 10' if gates <= 10 else '18 to 24'} CZ"
            bits = link_check.ideal_bits(circuit, patch)
        else:
            continue
        groups[name].append((shots != np.array(bits)).astype(int))
    for stem, circuit, shots in shots_of(LEVELS):
        kind = stem.rsplit("-", 1)[0]
        if kind.endswith("-as-is") and not kind.startswith("level-2"):
            bits = link_check.ideal_bits(circuit, patch)
            groups[f"2026-12-27, {kind.removesuffix('-as-is')}"].append((shots != np.array(bits)).astype(int))
    return {name: joint(rows, patch) for name, rows in sorted(groups.items())}


def wrong_share(v: Array, gates: list[tuple[int, int, int]], end: int, start: bool) -> float:
    """Wrong share of QB8 for a loss v[0:3] by leaf and a share v[3] lost whatever the gates."""
    wrong = 0.0
    for leaf, center, _ in gates:
        r = v[LEAVES.index(leaf)]
        wrong = wrong + (1 - wrong) * r if center else wrong - wrong * r
    lost = v[3] if start else 0.0
    kept = READ_ONE[end] + (1 - sum(READ_ONE)) * wrong
    return float((1 - lost) * kept + lost * (1 - LOST_READS_ONE if end else LOST_READS_ONE))


def fit(item: tuple[list[Any], bool]) -> Array:
    """The loss a gate by leaf, and with start the fixed share, from rows of cell, gates, end and wrong share."""
    kept, start = item
    found = least_squares(
        lambda v: [wrong_share(v, g, e, start) - y for _, g, e, y in kept],
        [0.03, 0.03, 0.03, 0.05][: 4 if start else 3],
        bounds=(0, 0.5),
    )
    return np.asarray(found.x)


def start_part(patch: tuple[str, ...], checks: list[tuple[str, dict[str, Any], Array]]) -> dict[str, Any]:
    rows = []
    for stem, circuit, shots in checks:
        if "-zz-" in stem:
            end = link_check.ideal_bits(circuit, patch)[CENTER]
            seen = float((shots[:, CENTER] != end).mean())
            rows.append((stem.rsplit("-", 1)[0], gate_loss.bits_before_gates(circuit, patch), end, seen))
    cells = sorted({row[0] for row in rows})
    out: dict[str, Any] = {"circuits": len(rows), "cells": len(cells)}
    for title, start in {"loss at each gate alone": False, "with a fixed share lost": True}.items():
        # The fit on all rows first, then one for each cell left out.
        v, *without = parallel.ordered_map(fit, [([r for r in rows if r[0] != cell], start) for cell in ("", *cells)])
        left = [
            wrong_share(u, g, e, start) - y
            for cell, u in zip(cells, without, strict=True)
            for name, g, e, y in rows
            if name == cell
        ]
        rest = [wrong_share(v, g, e, start) - y for _, g, e, y in rows]
        out[title] = {
            "loss_a_gate_in_1": {patch[n]: round(float(v[k]), 4) for k, n in enumerate(LEAVES)},
            **({"fixed_share_lost": round(float(v[3]), 3)} if start else {}),
            "rms_fitted": round(float(np.sqrt(np.mean(np.square(rest)))), 4),
            "rms_on_cells_left_out": round(float(np.sqrt(np.mean(np.square(left)))), 4),
        }
    return out


def bare_part(patch: tuple[str, ...], start: dict[str, Any]) -> dict[str, Any]:
    """What the two fits expect of four CZ in a row with QB13 on 2026-12-27, with the reading of QB8 on that day."""
    seen: dict[str, list[float]] = collections.defaultdict(list)
    gates: list[tuple[int, int, int]] = []
    for stem, circuit, shots in shots_of(LEVELS):
        kind = stem.rsplit("-", 1)[0]
        if kind in ("none-as-is", "none-swap01", "pulses-as-is", "cz-ones-as-is"):
            seen[kind].append(float(shots[:, CENTER].mean()))
            gates = gate_loss.bits_before_gates(circuit, patch) if kind == "cz-ones-as-is" else gates
    zero, pulses, ones = (float(np.mean(seen[k])) for k in ("none-as-is", "pulses-as-is", "cz-ones-as-is"))
    span = float(np.mean(seen["none-swap01"])) - pulses
    out = {"no gate": round(zero, 3), "pulses alone": round(pulses, 3), "four CZ in 1": round(ones, 3)}
    for title in ("loss at each gate alone", "with a fixed share lost"):
        wrong = 0.0
        for leaf, _, _ in gates:
            wrong += (1 - wrong) * start[title]["loss_a_gate_in_1"][patch[leaf]]
        lost = start[title].get("fixed_share_lost", 0.0)
        out[f"expected, {title}"] = round(pulses + span * ((1 - lost) * wrong + lost * LOST_READS_ONE), 3)
    out["loss a gate that the four give"] = round(1 - (1 - (ones - pulses) / span) ** (1 / len(gates)), 4)
    return out


def law(circuit: dict[str, Any], patch: tuple[str, ...], loss: dict[int, float]) -> Array:
    """Distribution over the four qubits with a loss of QB8 from 1 to 0 at each CZ, by leaf, and no other error."""
    rho = np.zeros((16, 16), dtype=complex)
    rho[0, 0] = 1
    bits = np.array(list(itertools.product((0, 1), repeat=4)))

    def on(gate: Any, qubit: int) -> Array:
        return np.kron(np.kron(np.eye(2**qubit), np.asarray(gate)), np.eye(2 ** (3 - qubit)))

    for step in circuit["instructions"]:
        places = [patch.index(q) for q in step["locus"]]
        if step["name"] == "prx":
            angle, phase = step["args"]["angle"], step["args"]["phase"]
            c, s = math.cos(angle / 2), -1j * math.sin(angle / 2)
            gate = on([[c, s * np.exp(-1j * phase)], [s * np.exp(1j * phase), c]], places[0])
            rho = gate @ rho @ gate.conj().T
        elif step["name"] == "cz":
            sign = 1 - 2 * bits[:, places[0]] * bits[:, places[1]]
            rho = sign[:, None] * rho * sign[None]
            r = loss[next(p for p in places if p != CENTER)]
            stay, fall = on(np.diag([1, math.sqrt(1 - r)]), CENTER), on([[0, math.sqrt(r)], [0, 0]], CENTER)
            rho = stay @ rho @ stay.T + fall @ rho @ fall.T
    return np.asarray(np.real(np.diag(rho))).reshape(2, 2, 2, 2)


def kernel_part(
    patch: tuple[str, ...], checks: list[tuple[str, dict[str, Any], Array]], rates: dict[str, dict[int, float]]
) -> dict[str, Any]:
    """Log loss of the overlap with the noiseless law, over the flat law."""
    cells: dict[str, list[list[float]]] = collections.defaultdict(list)
    none = dict.fromkeys(LEAVES, 0.0)
    for stem, circuit, shots in checks:
        if not stem.startswith(("s124", "s808")):
            continue
        measured = next(step["locus"] for step in circuit["instructions"] if step["name"] == "measure")
        places = [patch.index(q) for q in measured]
        gone = tuple(k for k in range(4) if k not in places)
        order = [sorted(places).index(p) for p in places]

        def seen(p: Array) -> Array:
            return np.asarray(p.sum(gone).transpose(order).ravel())  # noqa: B023 - called in this turn of the loop

        ideal = seen(law(circuit, patch, none))
        shape = ideal - ideal.mean()
        counts = np.bincount(shots @ (2 ** np.arange(len(places))[::-1]), minlength=len(ideal)) / len(shots)
        cell = f"{stem[:4]}, {stem.split('-')[1]}, {'framed' if '-f' in stem else 'compiled'}"
        cells[cell].append(
            [
                float(p @ shape / (ideal @ shape))
                for p in (counts, *(seen(law(circuit, patch, r)) for r in rates.values()))
            ]
        )
    return {
        cell: {
            "circuits": len(rows),
            **{k: round(-math.log(v), 3) for k, v in zip(["measured", *rates], np.mean(rows, axis=0), strict=True)},
        }
        for cell, rows in sorted(cells.items())
    }


def record() -> dict[str, Any]:
    patch = gate_loss.star.source_patch()
    checks = [row for name in gate_loss.CHECKS for row in shots_of(name)]
    start = start_part(patch, checks)
    rates = {
        title: {n: start[title]["loss_a_gate_in_1"][patch[n]] for n in LEAVES}
        for title in ("loss at each gate alone", "with a fixed share lost")
    }
    return {
        "schema": "iqm-garnet-shared-errors-v1",
        "runs": [*gate_loss.CHECKS, LEVELS],
        "joint": joint_part(patch, checks),
        "start": start,
        "bare_gates": bare_part(patch, start),
        "kernel_log_loss": kernel_part(patch, checks, rates),
    }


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
