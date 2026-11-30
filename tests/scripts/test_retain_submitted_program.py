"""The program rebuild's item comparison: parameters match by name, since Parameter equality compares a UUID."""

from __future__ import annotations

import retain_submitted_program as program


def template(angle_name: str = "p00000"):  # noqa: ANN201
    from qiskit import QuantumCircuit
    from qiskit.circuit import Parameter

    circuit = QuantumCircuit(1)
    circuit.rz(Parameter(angle_name), 0)
    circuit.sx(0)
    return circuit


def test_two_builds_of_one_template_are_the_same_circuit() -> None:
    first, second = template(), template()
    if first == second:
        raise AssertionError("separate Parameter objects of one name compare unequal; the control must fail")
    if not program.same_circuit(first, second):
        raise AssertionError("one template rebuilt must match by parameter name")


def test_a_renamed_parameter_differs() -> None:
    if program.same_circuit(template("p00000"), template("p00001")):
        raise AssertionError("a template with another parameter name must differ")


def test_a_changed_gate_differs() -> None:
    other = template()
    other.x(0)
    if program.same_circuit(template(), other):
        raise AssertionError("a template with another gate must differ")


def test_a_policy_without_dd_or_twirl_is_unrewritten() -> None:
    if program.rewrites({"policy": {"dd": None, "twirl": False}}) or not program.rewrites({"policy": {"dd": "XX"}}):
        raise AssertionError("rewrites follows the record's dd and twirl")


def test_arguments_compare_by_bound_value() -> None:
    import numpy as np
    from samplomatic.tensor_interface import TensorInterface, TensorSpecification

    spec = TensorSpecification("parameter_values", (1,), np.dtype("float64"), broadcastable=True)
    one = TensorInterface([spec]).bind(parameter_values=np.array([1.0]))
    two = TensorInterface([spec]).bind(parameter_values=np.array([2.0]))
    if repr(one) != repr(two):
        raise AssertionError("the control: repr shows specifications alone")
    if program.same_arguments(one, two) or not program.same_arguments(
        one, TensorInterface([spec]).bind(parameter_values=np.array([1.0]))
    ):
        raise AssertionError("arguments must compare by their bound values")
