"""The bit-4 measured qubit of each member of the merged ibm_kingston orientation run, and its readout error.

For every PUB of results/live/2026-11-28T053047.595383Z/isa.qpy the script reads which physical qubit each
replica measures into data bit 4, then writes readout_errors.json beside it: one list per operand, the calibration
readout error (record.json placed_qubit_calibration) of the qubit the operand's control measures into bit 4 in each
region. It also checks two compile properties the merged design doc states: the e1 + e18 control measures bit 4 on
another qubit than the e1 + e26 control in every region, and each swap member measures bit 4 on its control's qubit in
every region.

Usage: "$PYTHON" -B readout_qubits.py (--out | --check)
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from qiskit import QuantumCircuit, qpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
from parallel import ordered_map  # noqa: E402

RUN = ROOT / "results/live/2026-11-28T053047.595383Z"
OUT = HERE / "readout_errors.json"
OPERANDS = ("e1pe26", "e1pe18")
REGIONS = 11


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"readout_qubits: {message}")


def pub_bit4(item: tuple[str, QuantumCircuit]) -> tuple[str, dict[str, int]]:
    """The member name and, per classical register, the physical qubit measured into its bit 4."""
    member, circuit = item
    found: dict[str, int] = {}
    for instruction in circuit.data:
        if instruction.operation.name == "measure":
            register, index = circuit.find_bit(instruction.clbits[0]).registers[0]
            if index == 4:
                found[register.name] = circuit.find_bit(instruction.qubits[0]).index
    return member, found


def bit4_sites() -> dict[str, list[int]]:
    """Per member, the physical qubit each region measures into data bit 4, in region order."""
    record = json.loads((RUN / "record.json").read_text(encoding="utf-8"))
    with (RUN / "isa.qpy").open("rb") as handle:
        circuits = qpy.load(handle)
    items = [(pub["components"][0]["member"], c) for pub, c in zip(record["execution_pubs"], circuits, strict=True)]
    sites: dict[str, list[int]] = {}
    for member, found in ordered_map(pub_bit4, items, min_items=1):
        if member.endswith("_isolated"):
            continue  # the one-replica packing reference, outside the region comparison
        sites[member] = [found[f"g0_r{i}_c"] for i in range(REGIONS)]
    return sites


def build() -> dict[str, Any]:
    record = json.loads((RUN / "record.json").read_text(encoding="utf-8"))
    calibration = record["groups"][0]["placed_qubit_calibration"]
    sites = bit4_sites()
    ctrl = {t: sites[f"kmo_ctrl_{t}_plus"] for t in OPERANDS}
    for t in OPERANDS:
        require(sites[f"kmo_ctrl_{t}_minus"] == ctrl[t], f"{t}: the two control arms measure bit 4 on different qubits")
        for arm in ("plus", "minus"):
            require(sites[f"kmo_swap_{t}_{arm}"] == ctrl[t], f"{t}: a swap member moved the bit-4 measurement")
    require(
        all(a != b for a, b in zip(ctrl["e1pe26"], ctrl["e1pe18"], strict=True)), "the operands share a bit-4 qubit"
    )
    return {t: [calibration[str(q)]["readout_error"] for q in ctrl[t]] for t in OPERANDS}


def render(errors: dict[str, Any]) -> str:
    return json.dumps(errors, indent=1) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    text = render(build())
    if args.out:
        OUT.write_text(text, encoding="utf-8")
        return 0
    require(OUT.read_text(encoding="utf-8") == text, "readout_errors.json differs from a fresh read")
    print(
        "readout_qubits: readout_errors.json matches; swap members measure bit 4 on the control's readout qubit"
        " in 11 of 11 regions"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
