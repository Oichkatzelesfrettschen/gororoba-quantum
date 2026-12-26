"""Admission check of a kernel_echo_frames plan, the --check of scripts/approved_run.sh.

RUN names the directory of the plan. The plan is admitted if it holds the circuits of the case on its device and delay,
at least FEWEST placements lie on the spider and off the excluded qubits without sharing one, every sx, x and cz they
play takes the time that the circuits assume on the present Target, and the estimated charge stays within
CEILING_SECONDS. A gate of another length would add waits that no echo setting holds.
Exit 0 admits the plan, 1 refuses it and names each reason.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import kernel_echo_frames_rule as rule  # noqa: E402

import kernel_echo_frames as family  # noqa: E402

# Charge of a job beside its shots, and of a shot beside its delay and gates. They meet the charges of 30 retained
# static jobs on ibm_kingston within 0.6 s.
OPENING_SECONDS, SHOT_SECONDS = 2.1, 9.2e-6
CIRCUITS = (
    len(family.EXACT) * len(family.KINDS) * len(family.SIGNS) * len(family.ECHOES) * (family.COPIES + family.FRAMES)
    + 2 * family.COPIES
)
Gate = tuple[str, tuple[int, ...]]


def failures(record: dict[str, Any], length: dict[Gate, int], dt: float) -> list[str]:
    """length: time in dt by gate name and qubits, a cz under both orders."""
    groups = [g for g in record["groups"] if g["group"] == family.FAMILY]
    if len(record["groups"]) != 1 or not groups:
        return [f"the plan holds {[g['group'] for g in record['groups']]}, not {family.FAMILY} alone"]
    found = []
    if record["shots"] != family.SHOTS:
        found.append(f"{record['shots']} shots, not {family.SHOTS}")
    if record["policy"]["rep_delay_seconds"] != family.REP_DELAY_SECONDS:
        return [
            *found,
            f"a repetition delay of {record['policy']['rep_delay_seconds']}, not {family.REP_DELAY_SECONDS}",
        ]
    if record["policy"]["dd"] or record["policy"]["twirl"]:
        found.append("the runner adds pulses to the circuits")
    if {(p["backend"], p["kind"]) for p in record["execution_pubs"]} != {("ibm_kingston", "static")}:
        found.append("a circuit runs on another backend or with feedback")
    members = [c["member"] for p in record["execution_pubs"] for c in p["components"]]
    if not len(set(members)) == len(members) == len(record["execution_pubs"]) == CIRCUITS:
        found.append(f"{len(set(members))} different circuits in {len(record['execution_pubs'])}, not {CIRCUITS}")
    layouts = [row["initial_layout"] for row in groups[0]["tile_template"]["assignments"]]
    if len(layouts) < rule.FEWEST:
        found.append(f"{len(layouts)} placements, fewer than {rule.FEWEST}")
    if len({q for layout in layouts for q in layout}) != sum(map(len, layouts)):
        found.append("two placements share a qubit")
    for layout in layouts:
        if set(layout) & family.EXCLUDED:
            found.append(f"placement {layout} holds an excluded qubit")
        played: list[tuple[str, tuple[int, ...], int]] = [
            (name, (q,), family.SX_DT) for name in ("sx", "x") for q in layout
        ]
        played += [("cz", (layout[a], layout[b]), family.CZ_DT) for a, b in family.EDGES]
        found += [
            f"{name} on {qubits} takes {length.get((name, qubits))} dt, not {want}"
            for name, qubits, want in played
            if length.get((name, qubits)) != want
        ]
    shot = family.REP_DELAY_SECONDS + SHOT_SECONDS
    charge = OPENING_SECONDS + sum(
        record["shots"] * (shot + pub["target_gate_lower_bound_dt"] * dt) for pub in record["execution_pubs"]
    )
    if charge > family.CEILING_SECONDS:
        found.append(f"estimated charge {charge:.1f} s exceeds {family.CEILING_SECONDS} s")
    return found


def main() -> int:
    from qiskit_ibm_runtime import QiskitRuntimeService

    record = json.loads((Path(os.environ["RUN"]) / "record.json").read_text(encoding="utf-8"))
    account = os.environ.get("GOROROBA_IBM_ACCOUNT")
    target = QiskitRuntimeService(name=account or None).backend("ibm_kingston").target
    length = {
        (name, qubits): round(row.duration / target.dt)
        for name in ("sx", "x", "cz")
        for qubits, row in target[name].items()
        if row is not None and row.duration
    }
    length |= {(name, qubits[::-1]): time for (name, qubits), time in length.items() if len(qubits) == 2}
    found = failures(record, length, target.dt)
    for line in found:
        print(f"{family.FAMILY} check: {line}", file=sys.stderr)
    if not found:
        print(f"{family.FAMILY} check: plan admitted")
    return 1 if found else 0


if __name__ == "__main__":
    raise SystemExit(main())
