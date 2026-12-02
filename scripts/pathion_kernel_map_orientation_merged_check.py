"""Mechanical admission check of a pathion_kernel_map_orientation_merged plan, the --check of scripts/approved_run.sh.

Successor of scripts/pathion_kernel_map_orientation_check.py, whose approved constants stay. The merged case
(docs/design/pathion-kernel-map-orientation-merged.md) admits a fresh plan only when the group places on ibm_kingston at
replica floor 0.5, both arms of every unit route to one CZ count, the moved, exchanged and swap members of each operand
route within 20 percent of that operand's control, at least MIN_REGIONS disjoint regions are placed, no region touches
the excluded qubits, the estimated charge stays within CEILING_SECONDS, and the compiled xtwin member of each
operand and arm keeps the non-rz gate sequence of its control (the statistic D = control minus exchange cancels
errors that act before the frame only on equal sequences), and the compiled swap member of each operand and arm
measures data bit 4 on another physical qubit than its control in every region (the swap exists to read bit 4 on a
second qubit; role_template builds it as the control with wires 1 and 4 relabeled, and although every member compiles
from the control's initial layout, every retained orientation compile ended the swap's bit 4 on the control's qubit in
every region). The readout sites come from each member's own registers (registers_by_replica of its component).
The arm, exclusion and charge rules are those of scripts/pathion_kernel_map_check.py; the ratio rule is that of the
retained orientation check.

CEILING_SECONDS is 1.5 times the model charge of the design (11.2 s at 11 regions): the retained case set its 18 s
ceiling at 1.5 times its 12.0 s expected charge.

Usage: RUN=DRY_RUN_DIR "$PYTHON" scripts/pathion_kernel_map_orientation_merged_check.py [MIN_REGIONS [CEILING_SECONDS]]
"""

from __future__ import annotations

import importlib.util
import json
import os
import sys
from pathlib import Path
from types import ModuleType

from qiskit import QuantumCircuit, qpy

GROUP = "pathion_kernel_map_orientation_merged"
BACKEND = "ibm_kingston"
REPLICA_FLOOR = 0.5
MIN_REGIONS = 11
CEILING_SECONDS = 16.8


def _load(name: str) -> ModuleType:
    path = Path(__file__).with_name(f"{name}.py")
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise SystemExit(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def gate_sequence_failures(sequences: dict[str, list]) -> list[str]:
    """Members of an xtwin role whose non-rz gate sequence differs from, or lacks, its control's."""
    found: list[str] = []
    for name in sorted(sequences):
        if not name.startswith("kmo_ctrl_"):
            continue
        twin = "kmo_xtwin_" + name[len("kmo_ctrl_") :]
        if twin not in sequences:
            found.append(f"{twin}: missing from the compiled plan")
        elif sequences[twin] != sequences[name]:
            found.append(f"{twin}: non-rz gate sequence differs from {name}")
    if not any(name.startswith("kmo_ctrl_") for name in sequences):
        found.append("no control member in the compiled plan")
    return found


def compiled_circuits(run: Path) -> dict[str, QuantumCircuit]:
    """The packed circuits of a plan by PUB name, read from the archive that isa.qpy.sha256 names in
    results/live/archives beside the run directory."""
    digest = (run / "isa.qpy.sha256").read_text().strip()
    with (run.parent / "archives" / f"{digest}.qpy").open("rb") as handle:
        return {circuit.name: circuit for circuit in qpy.load(handle)}


def member_components(record: dict, circuits: dict[str, QuantumCircuit]) -> dict[str, tuple[QuantumCircuit, list]]:
    """The packed circuit and the component record of each member: a PUB holds one member of the group, and the
    isolated reference of the control is no member of the comparison."""
    found: dict[str, tuple[QuantumCircuit, list]] = {}
    for pub in record["execution_pubs"]:
        components = [c for c in pub["components"] if c["group"] == GROUP]
        if len(components) != 1 or components[0]["member"].endswith("_isolated"):
            continue
        found[components[0]["member"]] = (circuits[pub["name"]], components[0]["registers_by_replica"])
    return found


def member_circuits(record: dict, circuits: dict[str, QuantumCircuit]) -> dict[str, QuantumCircuit]:
    """The packed circuit of each member (member_components without the registers)."""
    return {member: circuit for member, (circuit, _) in member_components(record, circuits).items()}


def non_rz_sequences(record: dict, run: Path, circuits: dict[str, QuantumCircuit] | None = None) -> dict[str, list]:
    """The non-rz gate sequence of each member's packed circuit (circuits, or the archive of run)."""
    sequences: dict[str, list] = {}
    for member, circuit in member_circuits(record, circuits or compiled_circuits(run)).items():
        sequences[member] = [
            (op.operation.name, tuple(circuit.find_bit(q).index for q in op.qubits))
            for op in circuit.data
            if op.operation.name != "rz"
        ]
    return sequences


def bit_sites(circuit: QuantumCircuit, registers_by_replica: list, bit: int) -> dict[int, int]:
    """Per replica of one member, the physical qubit measured into data bit `bit` of that replica's own register.

    Only the member's registers count, so another component fused into the same PUB cannot supply a site; a replica
    whose register holds no single measurement of the bit raises."""
    owner = {name: replica for replica, names in enumerate(registers_by_replica) for name in names}
    sites: dict[int, list[int]] = {}
    for instruction in circuit.data:
        if instruction.operation.name == "measure":
            register, index = circuit.find_bit(instruction.clbits[0]).registers[0]
            if index == bit and register.name in owner:
                sites.setdefault(owner[register.name], []).append(circuit.find_bit(instruction.qubits[0]).index)
    for replica in range(len(registers_by_replica)):
        if len(sites.get(replica, [])) != 1:
            raise ValueError(f"replica {replica} measures data bit {bit} {len(sites.get(replica, []))} times")
    return {replica: qubits[0] for replica, qubits in sorted(sites.items())}


def readout_sites(record: dict, circuits: dict[str, QuantumCircuit]) -> dict[str, dict[int, int]]:
    """Per member, the physical qubit of each replica that measures data bit 4."""
    return {
        member: bit_sites(circuit, registers, 4)
        for member, (circuit, registers) in member_components(record, circuits).items()
    }


def swap_site_failures(sites: dict[str, dict[int, int]]) -> list[str]:
    """Swap members that measure data bit 4 on their control's qubit in some region, or that lack a control."""
    found: list[str] = []
    for name in sorted(sites):
        if not name.startswith("kmo_swap_"):
            continue
        control = "kmo_ctrl_" + name[len("kmo_swap_") :]
        if control not in sites:
            found.append(f"{name}: no control member in the compiled plan")
            continue
        regions = sorted(sites[name])
        if not regions or sorted(sites[control]) != regions:
            found.append(f"{name}: measures data bit 4 in other regions than {control}")
            continue
        same = [r for r in regions if sites[name][r] == sites[control][r]]
        if same:
            found.append(
                f"{name}: measures data bit 4 on the qubit of {control} in {len(same)} of {len(regions)} regions"
            )
    return found


def failures(record: dict, min_regions: int, ceiling: float, run: Path | None = None) -> list[str]:
    base = _load("pathion_kernel_map_check")
    for attr, value in (("GROUP", GROUP), ("MIN_REPLICAS", min_regions), ("CEILING_SECONDS", ceiling)):
        setattr(base, attr, value)
    found: list[str] = list(base.failures(record))
    groups = [g for g in record["groups"] if g["group"] == GROUP]
    if len(groups) == 1:
        group = groups[0]
        if group["backend"] != BACKEND:
            found.append(f"placed on {group['backend']}, not {BACKEND}")
        if group.get("replica_floor") != REPLICA_FLOOR:
            found.append(f"replica floor {group.get('replica_floor')}, not {REPLICA_FLOOR}")
        found += _load("pathion_kernel_map_orientation_check").ratio_failures(group["members"])
        tile = group.get("tile_template") or {}
        assignments = tile.get("assignments") or []
        if not assignments or not all(a.get("template_on_couplers") is True for a in assignments):
            found.append("a placed region does not carry the tile template on device couplers")
        if run is not None:
            try:
                circuits = compiled_circuits(run)
                found += gate_sequence_failures(non_rz_sequences(record, run, circuits))
                found += swap_site_failures(readout_sites(record, circuits))
            except (OSError, KeyError, ValueError) as error:
                found.append(f"compiled plan unreadable: {type(error).__name__}: {error}")
    return found


def main() -> int:
    min_regions = int(sys.argv[1]) if len(sys.argv) > 1 else MIN_REGIONS
    ceiling = float(sys.argv[2]) if len(sys.argv) > 2 else CEILING_SECONDS
    record = json.loads((Path(os.environ["RUN"]) / "record.json").read_text())
    found = failures(record, min_regions, ceiling, Path(os.environ["RUN"]))
    for line in found:
        print(f"{GROUP} check: {line}", file=sys.stderr)
    if not found:
        print(f"{GROUP} check: plan admitted")
    return 1 if found else 0


if __name__ == "__main__":
    raise SystemExit(main())
