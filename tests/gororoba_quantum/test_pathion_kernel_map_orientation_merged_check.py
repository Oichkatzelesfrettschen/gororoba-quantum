"""Contract of the compiled-plan guards of scripts/pathion_kernel_map_orientation_merged_check.py: the xtwin
gate-sequence guard and the swap readout-site guard.

The statistic D (control minus exchange) cancels errors that act before the xtwin frame only when both members
compile to one non-rz gate sequence, so the admission check refuses a plan whose xtwin member diverges
(docs/design/pathion-kernel-map-orientation-merged.md, "Gate order of the exchange member").
"""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
from pathlib import Path
from types import ModuleType

import pytest
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister, qpy

ROOT = Path(__file__).resolve().parents[2]


def _expect(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def _require[T](value: T | None, message: str) -> T:
    if value is None:
        raise AssertionError(message)
    return value


def _check_module() -> ModuleType:
    path = ROOT / "scripts" / "pathion_kernel_map_orientation_merged_check.py"
    spec = importlib.util.spec_from_file_location("pathion_kernel_map_orientation_merged_check", path)
    spec = _require(spec, f"cannot load {path}")
    loader = _require(spec.loader, f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


def test_guard_admits_equal_xtwin_and_control_sequences_and_rejects_a_divergent_plan() -> None:
    check = _check_module()
    sx = ("sx", (3,))
    cz = ("cz", (3, 4))
    names = [
        f"kmo_{role}_{tag}_{arm}"
        for role in ("ctrl", "xtwin")
        for tag in ("e1pe26", "e1pe18")
        for arm in ("plus", "minus")
    ]
    equal = {name: [sx, cz, sx] for name in names}
    _expect(check.gate_sequence_failures(equal) == [], "equal sequences were refused")
    divergent = dict(equal)
    divergent["kmo_xtwin_e1pe26_minus"] = [cz, sx, sx]
    found = check.gate_sequence_failures(divergent)
    _expect(
        found == ["kmo_xtwin_e1pe26_minus: non-rz gate sequence differs from kmo_ctrl_e1pe26_minus"],
        f"the divergent xtwin member was not named: {found}",
    )
    missing = {name: seq for name, seq in equal.items() if name != "kmo_xtwin_e1pe18_plus"}
    _expect(
        check.gate_sequence_failures(missing) == ["kmo_xtwin_e1pe18_plus: missing from the compiled plan"],
        "a missing xtwin member was not named",
    )


def test_tile_guard_rejects_a_region_off_the_template() -> None:
    check = _check_module()
    run = ROOT / "results" / "live" / "2026-11-28T041415.297826Z"
    record = json.loads((run / "record.json").read_text())
    message = "a placed region does not carry the tile template on device couplers"
    _expect(
        message not in check.failures(record, check.MIN_REGIONS, check.CEILING_SECONDS),
        "the retained pinned record carries the template on every region",
    )
    broken = copy.deepcopy(record)
    group = next(g for g in broken["groups"] if g["group"] == check.GROUP)
    group["tile_template"]["assignments"][3]["template_on_couplers"] = False
    _expect(
        message in check.failures(broken, check.MIN_REGIONS, check.CEILING_SECONDS),
        "a region off the template passes the admission check",
    )


def test_swap_guard_admits_a_separated_swap_and_names_one_on_its_control_qubit() -> None:
    check = _check_module()
    control = {0: 10, 1: 20}
    separated = {"kmo_ctrl_e1pe26_plus": control, "kmo_swap_e1pe26_plus": {0: 11, 1: 21}}
    _expect(check.swap_site_failures(separated) == [], "a swap on another qubit in every region was refused")
    one_back = {**separated, "kmo_swap_e1pe26_plus": {0: 11, 1: 20}}
    _expect(
        check.swap_site_failures(one_back)
        == ["kmo_swap_e1pe26_plus: measures data bit 4 on the qubit of kmo_ctrl_e1pe26_plus in 1 of 2 regions"],
        f"a swap on its control's qubit was not named: {check.swap_site_failures(one_back)}",
    )
    orphan = {"kmo_swap_e1pe18_minus": control}
    _expect(
        check.swap_site_failures(orphan) == ["kmo_swap_e1pe18_minus: no control member in the compiled plan"],
        "a swap without its control was not named",
    )


def test_readout_sites_read_only_the_member_registers_of_a_fused_pub() -> None:
    """Another component fused into the PUB measures its own bit 4 on the control's qubit; the swap member's own
    register measures bit 4 elsewhere, so the guard admits the swap."""
    check = _check_module()
    qubits = QuantumRegister(8, "q")
    own, other = ClassicalRegister(6, "g0_r0_c"), ClassicalRegister(5, "g1_r0_c")
    circuit = QuantumCircuit(qubits, own, other)
    for j in range(6):
        circuit.measure(qubits[j], own[j])  # the member's bit 4 on qubit 4
    circuit.measure(qubits[7], other[4])  # another component's bit 4 on qubit 7
    control = QuantumCircuit(qubits, ClassicalRegister(6, "g0_r0_c"))
    for j, q in enumerate([0, 1, 2, 3, 7, 5]):
        control.measure(qubits[q], control.clbits[j])  # the control's bit 4 on qubit 7
    record = {
        "execution_pubs": [
            {
                "name": "c",
                "components": [
                    {"group": check.GROUP, "member": "kmo_ctrl_e1pe26_plus", "registers_by_replica": [["g0_r0_c"]]}
                ],
            },
            {
                "name": "s",
                "components": [
                    {"group": check.GROUP, "member": "kmo_swap_e1pe26_plus", "registers_by_replica": [["g0_r0_c"]]},
                    {"group": "other", "member": "x", "registers_by_replica": [["g1_r0_c"]]},
                ],
            },
        ]
    }
    sites = check.readout_sites(record, {"c": control, "s": circuit})
    _expect(sites == {"kmo_ctrl_e1pe26_plus": {0: 7}, "kmo_swap_e1pe26_plus": {0: 4}}, f"wrong sites: {sites}")
    _expect(check.swap_site_failures(sites) == [], "a swap separated in its own register was refused")


@pytest.mark.audit
def test_swap_guard_refuses_the_retained_merged_compile() -> None:
    """The submitted merged run holds the compile of its binding dry run (one isa.qpy digest); every swap member of
    that compile measures bit 4 on its control's qubit in all 11 regions, which the readout-site guard refuses."""
    check = _check_module()
    run = ROOT / "results" / "live" / "2026-11-28T053047.595383Z"
    isa = run / "isa.qpy"
    digest = hashlib.sha256(isa.read_bytes()).hexdigest()
    admitted = (ROOT / "results" / "live" / "2026-11-28T052940.223096Z" / "isa.qpy.sha256").read_text().strip()
    _expect(digest == admitted, "the tracked compile is not the admitted dry run's compile")
    with isa.open("rb") as handle:
        circuits = {circuit.name: circuit for circuit in qpy.load(handle)}
    record = json.loads((run / "record.json").read_text())
    found = check.swap_site_failures(check.readout_sites(record, circuits))
    expected = [
        f"kmo_swap_{tag}_{arm}: measures data bit 4 on the qubit of kmo_ctrl_{tag}_{arm} in 11 of 11 regions"
        for tag in ("e1pe18", "e1pe26")
        for arm in ("minus", "plus")
    ]
    _expect(found == expected, f"the retained swap members were not all refused: {found}")
