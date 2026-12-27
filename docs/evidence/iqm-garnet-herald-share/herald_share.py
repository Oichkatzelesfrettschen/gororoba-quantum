"""Whether the share of shots that the herald keeps flags the wrong readings of a circuit on IQM Garnet.

The herald stands before the circuit, so the circuit cannot set the share h that it keeps. For the two runs of the
coupler check the script correlates h with the share of wrong readings of each qubit, within groups of circuits that
differ in the last number of their name alone, as PREDICTION.md fixes. For the run that played each circuit in four
copies it gives the same numbers over the copies; those were seen before the prediction and test nothing.

Usage: "$PYTHON" docs/evidence/iqm-garnet-herald-share/herald_share.py [--out FILE | --check FILE]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_link_check as link_check  # noqa: E402

import iqm_records  # noqa: E402
import qrng_seeds  # noqa: E402

Array = np.ndarray[Any, np.dtype[Any]]
QUBITS = ("QB13", "QB3", "QB8", "QB9")
CHECKS = (
    "2026-12-25T183454Z-garnet-a5-kernel-link-check-garnet-check-a",
    "2026-12-25T183907Z-garnet-a5-kernel-link-check-garnet-check-b",
)
COPIED = "2026-12-27T043837Z-garnet-qb8-level-check-garnet-levels"
SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json#905"
PERMUTATIONS = 10_000
SHOTS = 4000


def table(name: str) -> tuple[list[str], Array, Array, Array]:
    """Group, kept share, share of wrong readings by qubit and its variance from the shots, for each circuit."""
    run = iqm_records.read_run(ROOT / "results/iqm/runs" / name)
    groups, kept, wrong, noise = [], [], [], []
    for row, measured in zip(run.row["circuits"], run.completed_measurements(), strict=True):
        circuit = json.loads((ROOT / "results/iqm/runs" / name / row["file"]).read_text(encoding="utf-8"))
        stem = Path(row["file"]).stem
        read = np.asarray(measured["m"], dtype=float)
        if name == COPIED:
            ideal = np.zeros(4)  # the copies are compared with each other, so the reference drops out
        else:
            try:
                ideal = np.array(link_check.ideal_bits(circuit, QUBITS), dtype=float)
            except ValueError:
                continue  # no definite outcome
        share = np.abs(read - ideal).mean(0)
        groups.append(stem.rsplit("-", 1)[0])
        kept.append(len(read) / run.row["shots"])
        wrong.append(share)
        noise.append(share * (1 - share) / len(read))
    many = [groups.count(g) > 1 for g in groups]
    groups = [g for g, keep in zip(groups, many, strict=True) if keep]
    return groups, np.array(kept)[many], np.array(wrong)[many], np.array(noise)[many]


def centered(groups: list[str], values: Array) -> Array:
    out = np.array(values, dtype=float)
    for group in set(groups):
        at = [n for n, g in enumerate(groups) if g == group]
        out[at] -= out[at].mean(0)
    return out


def correlation(x: Array, y: Array) -> float:
    return float((x * y).sum() / np.sqrt((x**2).sum() * (y**2).sum()))


def tested(groups: list[str], kept: Array, wrong: Array, noise: Array, draws: np.random.Generator) -> dict[str, Any]:
    """Correlation within groups, its one-sided p-value, and the share of the variance beyond the shots that a line
    in the kept share takes away."""
    h, e = centered(groups, kept), centered(groups, wrong)
    signals = {**{q: e[:, n] for n, q in enumerate(QUBITS)}, "QB3 and QB9": e[:, [1, 3]].mean(1)}
    found = {k: correlation(h, v) for k, v in signals.items()}
    members = [np.array([n for n, g in enumerate(groups) if g == one]) for one in sorted(set(groups))]
    below = dict.fromkeys(signals, 0)
    for _ in range(PERMUTATIONS):
        mixed = h.copy()
        for at in members:
            mixed[at] = h[draws.permutation(at)]
        for k, v in signals.items():
            below[k] += correlation(mixed, v) <= found[k]
    freedom = len(groups) - len(members)
    spread = {q: float((e[:, n] ** 2).sum()) / freedom for n, q in enumerate(QUBITS)}
    shots = {q: float(noise[:, n].mean()) for n, q in enumerate(QUBITS)}
    slope = {q: float((h * e[:, n]).sum() / (h**2).sum()) for n, q in enumerate(QUBITS)}
    rest = {q: float(((e[:, n] - slope[q] * h) ** 2).sum()) / (freedom - 1) for n, q in enumerate(QUBITS)}
    return {
        "circuits": len(groups),
        "groups": len(members),
        "kept_share_least_median_greatest": [round(float(v), 3) for v in np.quantile(kept, (0, 0.5, 1))],
        "correlation": {k: round(v, 3) for k, v in found.items()},
        "p_one_sided": {k: round((v + 1) / (PERMUTATIONS + 1), 4) for k, v in below.items()},
        "scatter_within_groups": {q: round(v**0.5, 4) for q, v in spread.items()},
        "scatter_of_the_shots": {q: round(v**0.5, 4) for q, v in shots.items()},
        "share_of_the_excess_variance_taken_by_a_line": {
            q: round((spread[q] - rest[q]) / (spread[q] - shots[q]), 3) if spread[q] > shots[q] else None
            for q in QUBITS
        },
    }


def by_qubit(circuit: dict[str, Any], read: Array) -> Array:
    """Columns in the order of QUBITS; a qubit that the circuit does not measure reads nan."""
    (order,) = [step.get("qubits", step.get("locus")) for step in circuit["instructions"] if step["name"] == "measure"]
    out = np.full((len(read), len(QUBITS)), np.nan)
    for column, qubit in enumerate(order):
        out[:, QUBITS.index(qubit)] = read[:, column]
    return out


def equal_circuits(draws: np.random.Generator) -> dict[str, Any]:
    """Differences between the two checks of the circuits that both ran byte for byte: PREDICTION-equal-circuits.md."""
    parts: list[dict[str, tuple[str, Array]]] = []
    for name in CHECKS:
        run = iqm_records.read_run(ROOT / "results/iqm/runs" / name)
        found = {}
        for row, measured in zip(run.row["circuits"], run.completed_measurements(), strict=True):
            circuit = json.loads((ROOT / "results/iqm/runs" / name / row["file"]).read_text(encoding="utf-8"))
            steps = json.dumps(circuit["instructions"], sort_keys=True)
            found[Path(row["file"]).stem] = (steps, by_qubit(circuit, np.asarray(measured["m"], dtype=float)))
        parts.append(found)
    both = [k for k in sorted(parts[0]) if k in parts[1] and parts[0][k][0] == parts[1][k][0]]
    pairs = [(parts[0][k][1], parts[1][k][1]) for k in both]
    kept = np.array([len(y) - len(x) for x, y in pairs]) / SHOTS
    ones = np.array([y.mean(0) - x.mean(0) for x, y in pairs])
    shots = np.array([x.var(0) / len(x) + y.var(0) / len(y) for x, y in pairs])
    read = ~np.isnan(ones)

    def along(h: Array, n: int) -> float:
        at = read[:, n]
        return correlation(h[at] - h[at].mean(), ones[at, n] - ones[at, n].mean())

    def sizes(h: Array) -> Array:
        return np.array([along(h, 1) ** 2 + along(h, 3) ** 2, along(h, 2) ** 2])

    found_sizes = sizes(kept)
    above = np.zeros(2, dtype=int)
    for _ in range(PERMUTATIONS):
        above += sizes(draws.permutation(kept)) >= found_sizes
    excess = {q: float((ones[read[:, n], n] ** 2 - shots[read[:, n], n]).mean() / 2) for n, q in enumerate(QUBITS)}
    return {
        "circuits": len(both),
        "circuits_that_measure": {q: int(read[:, n].sum()) for n, q in enumerate(QUBITS)},
        "correlation": {q: round(along(kept, n), 3) for n, q in enumerate(QUBITS)},
        "p_of_the_squared_correlation": {
            k: round((int(v) + 1) / (PERMUTATIONS + 1), 4) for k, v in zip(("QB3 and QB9", "QB8"), above, strict=True)
        },
        "mean_square_difference_over_shots": {
            q: round(float((ones[read[:, n], n] ** 2 / shots[read[:, n], n]).mean()), 2) for n, q in enumerate(QUBITS)
        },
        "scatter_of_one_circuit_beyond_the_shots": {q: round(max(v, 0.0) ** 0.5, 4) for q, v in excess.items()},
    }


def result() -> dict[str, Any]:
    draws = np.random.default_rng(qrng_seeds.resolve(SEED)[0])
    parts = {name: table(name) for name in (*CHECKS, COPIED)}
    groups = [f"{name} {g}" for name in CHECKS for g in parts[name][0]]
    kept, wrong, noise = (np.concatenate([parts[name][k] for name in CHECKS]) for k in (1, 2, 3))
    return {
        "schema": "iqm-herald-share-v1",
        "seed_source": qrng_seeds.seed_record(
            "docs/evidence/iqm-garnet-herald-share/herald_share.py", "SEED", "iqm-garnet-herald-share", SEED
        ),
        "permutations": PERMUTATIONS,
        "coupler_check": {name: tested(*parts[name], draws) for name in CHECKS},
        "coupler_check_pooled": tested(groups, kept, wrong, noise, draws),
        "copies_seen_before_the_prediction": tested(*parts[COPIED], draws),
        "equal_circuits_of_the_coupler_checks": equal_circuits(draws),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    target = parser.add_mutually_exclusive_group()
    target.add_argument("--out", type=Path)
    target.add_argument("--check", type=Path)
    args = parser.parse_args()
    text = json.dumps(result(), indent=1) + "\n"
    if args.check:
        if args.check.read_text(encoding="utf-8") != text:
            raise SystemExit(f"{args.check} differs from its replay")
    elif args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
