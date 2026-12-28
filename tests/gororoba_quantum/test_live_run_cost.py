"""The fast paths of a dry run return what the general paths return, and keep the work they save saved."""

import io
import sys
from pathlib import Path

import pytest
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister, qpy
from qiskit.circuit import CircuitInstruction, Delay
from qiskit.circuit.classical import types
from qiskit.circuit.library import XGate
from qiskit_aer.noise import NoiseModel, depolarizing_error
from qiskit_aer.noise.passes import RelaxationNoisePass

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "gororoba_quantum"))

import experiments
import live_run
import local_compute
import packing
from gram_decoder import require


def component(qubits: tuple[int, int], register: str, angle: float) -> QuantumCircuit:
    circuit = QuantumCircuit(QuantumRegister(6, "q"), ClassicalRegister(2, register), name=register)
    a, b = qubits
    circuit.global_phase = angle / 3
    circuit.sx(a)
    circuit.rz(angle, b)
    circuit.cz(a, b)
    circuit.delay(160, a, unit="dt")
    circuit.delay(160, b, unit="dt")
    circuit.delay(320, a, unit="dt")
    circuit.barrier(a, b)
    circuit.measure([a, b], [1, 0])
    return circuit


def archived(circuit: QuantumCircuit) -> bytes:
    buffer = io.BytesIO()
    qpy.dump(circuit, buffer)
    return buffer.getvalue()


def test_direct_fusion_writes_the_composed_circuit(monkeypatch: pytest.MonkeyPatch) -> None:
    parts = [component((0, 1), "c", 0.25), component((3, 4), "c", 1.5)]
    direct = packing.fuse(parts, ["g0_", "g1_"], "pub")
    monkeypatch.setattr(packing, "_moves_natively", lambda circuit, first: False)
    require(
        archived(direct) == archived(packing.fuse(parts, ["g0_", "g1_"], "pub")),
        "the direct fusion differs from the composed one",
    )


@pytest.mark.parametrize(("kind", "direct"), [("delay", False), ("gate", True)])
def test_a_label_fuses_as_compose_writes_it(kind: str, direct: bool, monkeypatch: pytest.MonkeyPatch) -> None:
    circuit = component((0, 1), "c", 0.25)
    if kind == "delay":
        delay = Delay(10, unit="ns")
        delay.label = "wait"
        circuit.append(delay, [2])
    else:
        circuit.append(XGate(label="flip"), [2])
    require(packing._moves_natively(circuit, circuit) == direct, "the label took the wrong path")
    fused = packing.fuse([circuit], ["g0_"], "pub")
    monkeypatch.setattr(packing, "_moves_natively", lambda circuit, first: False)
    require(archived(fused) == archived(packing.fuse([circuit], ["g0_"], "pub")), "the labels differ")


def test_a_fused_delay_is_no_object_of_its_source() -> None:
    circuit = QuantumCircuit(QuantumRegister(2, "q"), ClassicalRegister(1, "c"))
    circuit.append(Delay(16, unit="dt"), [0])
    circuit.measure(0, 0)
    fused = packing.fuse([circuit], ["g0_"], "pub")
    circuit.data[0].operation.duration = 999
    require(fused.data[0].operation.duration == 16, "a change of the source reached the fused circuit")


def test_a_declared_stretch_or_variable_takes_the_composed_path() -> None:
    stretched, declared = component((0, 1), "c", 0.25), component((0, 1), "c", 0.25)
    stretched.add_stretch("s")
    declared.add_input("x", types.Bool())
    require(not packing._moves_natively(stretched, stretched), "a stretch would be dropped")
    require(not packing._moves_natively(declared, declared), "a variable would be dropped")


def test_a_branch_takes_the_composed_path() -> None:
    circuit = component((0, 1), "c", 0.25)
    with circuit.if_test((circuit.clbits[0], True)):
        circuit.x(0)
    require(not packing._moves_natively(circuit, circuit), "a branch took the direct path")
    fused = packing.fuse([circuit], ["g0_"], "pub")
    require(fused.data[-1].is_control_flow(), "the fused circuit lost its branch")


def test_walks_build_no_gate_object_for_a_native_gate(monkeypatch: pytest.MonkeyPatch) -> None:
    built = []
    kind = type(component((0, 1), "c", 0.25).data[1].operation)
    original = kind.__init__

    def counting(self: object, *args: object, **kwargs: object) -> None:
        built.append(1)
        original(self, *args, **kwargs)

    circuit = component((0, 1), "c", 0.25)
    monkeypatch.setattr(kind, "__init__", counting)
    require(circuit.data[1].operation.name == "rz", "the fixture holds no rz")
    require(bool(built), "the counter missed a built gate")
    built.clear()
    require(("rz", (1,)) in live_run._ops(circuit), "the walk lost the rz")
    require(not local_compute.is_dynamic(circuit), "a static circuit read as dynamic")
    packing.fuse([circuit], ["g0_"], "pub")
    require(not built, "a walk built a gate object")


def relaxing_model() -> NoiseModel:
    model = NoiseModel(basis_gates=["sx", "rz", "cz", "x"])
    model.add_all_qubit_quantum_error(depolarizing_error(0.02, 1), ["sx"])
    model._custom_noise_passes.append(RelaxationNoisePass([5e-5] * 6, [4e-5] * 6, dt=4e-9, op_types=Delay))
    return model


def test_equal_delays_share_one_relaxation_error_and_counts_ignore_the_thread_split() -> None:
    circuits = [component((0, 1), "c", 0.1 * k) for k in range(5)]
    counts = {}
    for slots in (0, 1):
        simulator = local_compute.SerializedNoiseSimulator(noise_model=relaxing_model())
        policy = local_compute.settings() | {"mode": "cpu", "threads": 2, "parallel_experiments": slots}
        local_compute.configure(simulator, policy)
        result = local_compute.run(simulator, circuits, 500, live_run.SEED_SIMULATOR)
        counts[slots] = [result.get_counts(k) for k in range(len(circuits))]
    require(counts[0] == counts[1], "the thread split changed the counts")
    passes = local_compute._memoized_passes(relaxing_model())
    if passes is None:
        raise RuntimeError("the model has no noise pass")
    noisy = passes.run(circuits, num_processes=1)
    channels = [
        instruction.operation._quantum_error.id
        for circuit in noisy
        for instruction in circuit.data
        if isinstance(instruction, CircuitInstruction) and instruction.name == "quantum_channel"
    ]
    require(len(channels) == 15, "a delay lost its relaxation error")
    require(len(set(channels)) == 3, "equal delays hold different errors")


@pytest.mark.parametrize(
    ("device", "method", "slots", "expected"),
    [
        ("CPU", "density_matrix", 0, 4),
        ("CPU", "density_matrix", 1, 1),
        ("CPU", "statevector", 0, 1),
        ("GPU", "density_matrix", 0, 1),
    ],
)
def test_only_a_cpu_density_batch_runs_circuits_side_by_side(
    device: str, method: str, slots: int, expected: int
) -> None:
    policy = {"parallel_experiments": slots, "threads": 4}
    circuits = [component((0, 1), "c", 0.1)] * 9
    require(
        local_compute.circuit_slots(policy, device, method, circuits) == expected,
        "wrong number of side-by-side circuits",
    )


def test_parameters_equal_the_operation_s_for_every_kind_of_instruction() -> None:
    circuit = QuantumCircuit(1, 1)
    circuit.unitary([[0, 1], [1, 0]], 0)
    circuit.rz(0.5, 0)
    circuit.delay(16, 0, unit="dt")
    circuit.measure(0, 0)
    for instruction in circuit.data:
        read, built = live_run._params(instruction), instruction.operation.params
        require(len(read) == len(built), f"{instruction.name}: the parameter count differs")
        require(repr(read) == repr(list(built)), f"{instruction.name}: the parameters differ")


def test_a_named_group_builds_alone(monkeypatch: pytest.MonkeyPatch) -> None:
    built: list[str] = []
    build = experiments._build

    def recorded(name: str) -> experiments.Group:
        built.append(name)
        return build(name)

    monkeypatch.setattr(experiments, "_build", recorded)
    groups = experiments.all_experiment_groups(["qubit_baseline", "readout_delay", "absent"])
    require([group.name for group in groups] == ["qubit_baseline", "readout_delay"], "the named groups differ")
    require(built == ["qubit_baseline", "readout_delay"], "an unnamed group was built")


def test_a_builder_must_return_its_registered_name(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(experiments.STANDALONE_CAMPAIGNS, "readout_delay", ("qubit_baseline", "qubit_baseline_group"))
    with pytest.raises(ValueError, match="registered as readout_delay"):
        experiments.all_experiment_groups(["readout_delay"])


def test_a_record_names_the_groups_its_collection_builds() -> None:
    require(live_run._recorded_group_names({"groups": [{"group": "design_a"}]}) == {"design_a"}, "a group was lost")
    require(live_run._recorded_group_names({}) is None, "a record without groups must build every group")
