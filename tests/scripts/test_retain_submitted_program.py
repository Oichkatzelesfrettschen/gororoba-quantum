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


def run_main(tmp_path, record, monkeypatch, files=()):  # noqa: ANN001, ANN201
    import json
    import sys

    run = tmp_path / "run"
    run.mkdir()
    if record is not None:
        (run / "record.json").write_text(json.dumps(record))
    for name, data in files:
        (run / name).write_bytes(data)
    monkeypatch.setattr(sys, "argv", ["retain_submitted_program.py", str(run)])
    return run, program.main


def test_a_run_without_a_record_is_skipped(tmp_path, monkeypatch) -> None:
    _, main = run_main(tmp_path, None, monkeypatch)
    if main() != 0:
        raise AssertionError("a recovered or actor run without record.json passes unchanged")


def test_a_retained_program_is_validated_and_skipped(tmp_path, monkeypatch) -> None:
    import hashlib
    import json

    import pytest

    record = {"policy": {"dd": "XX"}}
    run, main = run_main(tmp_path, record, monkeypatch, [(program.TEMPLATES, b"templates")])
    files = {"templates": {"file": program.TEMPLATES, "sha256": hashlib.sha256(b"templates").hexdigest()}}
    (run / program.PROGRAM).write_text(json.dumps({"files": files}))
    if main() != 0:
        raise AssertionError("a finished retention validates and passes")
    (run / program.TEMPLATES).write_bytes(b"changed")
    with pytest.raises(program.RetentionError, match="differs from"):
        main()


def test_an_interrupted_retention_fails(tmp_path, monkeypatch) -> None:
    import pytest

    _, main = run_main(tmp_path, {"policy": {"twirl": True}}, monkeypatch, [(program.TEMPLATES, b"partial")])
    with pytest.raises(program.RetentionError, match="interrupted retention"):
        main()
