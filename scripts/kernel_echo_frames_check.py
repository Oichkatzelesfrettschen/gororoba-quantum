"""Admission check of a kernel plan of one of FAMILIES, the --check of scripts/approved_run.sh.

RUN names the directory of the plan. The plan is admitted if it holds the circuits of the case on its device and delay,
at least FEWEST placements lie on the spider and off the excluded qubits without sharing one, every sx, x and cz they
play takes the time that the circuits assume on the present Target, and the estimated charge stays within
CEILING_SECONDS. A gate of another length would add waits that no echo setting holds. A family with compiled_failures
also reads its own gates in the compiled circuits.
--family names the family of the case. Exit 0 admits the plan, 1 refuses it and names each reason.
"""

from __future__ import annotations

import argparse
import io
import json
import math
import os
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import kernel_echo_frames_rule as rule  # noqa: E402

import kernel_cz_growth  # noqa: E402
import kernel_cz_phase  # noqa: E402
import kernel_cz_rest  # noqa: E402
import kernel_cz_settling  # noqa: E402
import kernel_cz_short_rests  # noqa: E402
import kernel_echo_frames  # noqa: E402
import kernel_label_shifts  # noqa: E402
import kernel_phase_correction  # noqa: E402
import run_archive  # noqa: E402

# Charge of a job beside its shots, and of a shot beside its delay and gates. They meet the charges of 30 retained
# static jobs on ibm_kingston within 0.6 s.
OPENING_SECONDS, SHOT_SECONDS = 2.1, 9.2e-6
WRONG = 0.08  # greatest calibrated share of wrong readings of a bit; the rule excludes a placement at 0.10
Gate = tuple[str, tuple[int, ...]]
FAMILIES: dict[str, Any] = {
    m.FAMILY: m
    for m in (
        kernel_echo_frames,
        kernel_label_shifts,
        kernel_phase_correction,
        kernel_cz_phase,
        kernel_cz_growth,
        kernel_cz_rest,
        kernel_cz_settling,
        kernel_cz_short_rests,
    )
}


def failures(
    record: dict[str, Any], length: dict[Gate, int], dt: float, names: set[str], family: Any = kernel_echo_frames
) -> list[str]:
    """length: time in dt by gate name and qubits, a cz under both orders; names: the circuits of the case."""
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
    policy = record["policy"]
    if policy["dd"] or policy["twirl"]:
        found.append("the runner adds pulses to the circuits")
    ceilings = (policy["max_execution_seconds"], policy["design"]["max_total_execution_seconds"])
    if set(ceilings) != {family.CEILING_SECONDS} or policy["design"]["reserve_seconds"] != family.RESERVE_SECONDS:
        found.append(f"ceilings {ceilings} and reserve {policy['design']['reserve_seconds']} beside the case")
    if {(p["backend"], p["kind"]) for p in record["execution_pubs"]} != {("ibm_kingston", "static")}:
        found.append("a circuit runs on another backend or with feedback")
    members = [c["member"] for p in record["execution_pubs"] for c in p["components"]]
    if sorted(members) != sorted(names) or len(record["execution_pubs"]) != len(names):
        found.append(f"{len(set(members) & names)} of the {len(names)} circuits in {len(record['execution_pubs'])}")
    times = {
        pub["target_gate_lower_bound_dt"]
        for pub in record["execution_pubs"]
        if not pub["components"][0]["member"].startswith((family.READ, *getattr(family, "UNTIMED", ())))
    }
    if len(times) > 1 or (not times and set(getattr(family, "KINDS", ())) != set(getattr(family, "UNTIMED", ()))):
        found.append(f"circuits of {len(times)} lengths")
    assignments = groups[0]["tile_template"]["assignments"]
    layouts = [row["initial_layout"] for row in assignments]
    # The analysis reads the replicas, this check the assignments of the template.
    if [row["initial_layout"] for row in groups[0].get("replicas", [])] != layouts:
        found.append("the replicas lie elsewhere than the template")
    if policy.get("pub_shots"):
        found.append("some circuits have their own number of shots")
    if not all(row["template_on_couplers"] for row in assignments):
        found.append("a placement lies off the couplers")
    placed = sorted(q for layout in layouts for q in layout)
    if any(sorted(c["physical_qubits"]) != placed for p in record["execution_pubs"] for c in p["components"]):
        found.append("a circuit plays on other qubits than the placements")
    calibration = groups[0]["calibration_fingerprint"]
    for q in placed:
        wrong = max(calibration.get(f"{side}:{q}", 1.0) for side in ("e01", "e10"))
        if wrong > WRONG:
            found.append(f"qubit {q} reads a prepared bit wrong in {wrong:.3f} of the shots")
    if not math.isclose(dt, rule.DT, rel_tol=1e-9):
        found.append(f"a dt of {dt} s")
    fewest = getattr(family, "FEWEST", rule.FEWEST)
    if len(layouts) < fewest:
        found.append(f"{len(layouts)} placements, fewer than {fewest}")
    match = getattr(family, "placed", None)
    if match and match(layouts) is None:
        found.append(f"placements {layouts}, not those of the case")
    if len({q for layout in layouts for q in layout}) != sum(map(len, layouts)):
        found.append("two placements share a qubit")
    for layout in layouts:
        if set(layout) & family.EXCLUDED:
            found.append(f"placement {layout} holds an excluded qubit")
        played: list[tuple[str, tuple[int, ...], int]] = [
            (name, (q,), family.SX_DT) for name in ("sx", "x") for q in layout
        ]
        lengths = getattr(family, "CZ_LENGTHS", {})
        played += [
            ("cz", (layout[a], layout[b]), lengths.get(frozenset((layout[a], layout[b])), family.CZ_DT))
            for a, b in family.EDGES
        ]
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
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--family", choices=sorted(FAMILIES), default=kernel_echo_frames.FAMILY)
    family = FAMILIES[parser.parse_args().family]
    from qiskit import qpy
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
    found = failures(record, length, target.dt, {c.name for c in family.circuits()}, family)
    if hasattr(family, "compiled_failures"):
        found += family.compiled_failures(
            record, qpy.load(io.BytesIO(run_archive.read_archive(Path(os.environ["RUN"]))))
        )
    for line in found:
        print(f"{family.FAMILY} check: {line}", file=sys.stderr)
    if not found:
        print(f"{family.FAMILY} check: plan admitted")
    return 1 if found else 0


if __name__ == "__main__":
    raise SystemExit(main())
