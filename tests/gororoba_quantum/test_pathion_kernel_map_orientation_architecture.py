"""The placement and score model of the orientation-architecture analysis on bounded fixtures, and the merged diagonal
is the retained operator (docs/design/pathion-kernel-map-orientation-architecture.md). The replay of the three retained
dry runs against their historical calibrations is the on-demand gate
core-pathion-kernel-map-orientation-architecture-replay of ci/gates.json."""

from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

EVIDENCE = Path(__file__).resolve().parents[2] / "docs" / "evidence" / "pathion-kernel-map" / "orientation-architecture"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def _load() -> ModuleType:
    sys.path.insert(0, str(EVIDENCE))
    spec = importlib.util.spec_from_file_location("orientation_architecture", EVIDENCE / "orientation_architecture.py")
    if spec is None or spec.loader is None:
        raise ImportError(str(EVIDENCE))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def analysis() -> ModuleType:
    return _load()


def _line_device(model: ModuleType, n: int, faulty: tuple[int, ...] = ()) -> Any:
    """A uniform n-qubit line: one error on every qubit and coupler, so scores tie and only geometry decides."""
    gate = {"error": 1e-4, "length": 3.2e-8}
    qubit = {"t1": 2e-4, "t2": 1e-4, "readout_error": 0.01, "readout_length": 1.6e-6, "sx": gate, "x": gate, "rz": gate}
    cz = {}
    for a in range(n - 1):
        cz[f"{a}-{a + 1}"] = {"error": 4e-3, "length": 6.8e-8}
        cz[f"{a + 1}-{a}"] = {"error": 4e-3, "length": 6.8e-8}
    return model.Dev(
        {
            "num_qubits": n,
            "qubits": {str(q): qubit for q in range(n)},
            "cz": cz,
            "faulty_qubits": list(faulty),
            "faulty_other": [],
            "faulty_cz": [],
        }
    )


PATH3 = [["cz", [0, 1]], ["cz", [1, 2]], ["measure", [0]], ["measure", [1]], ["measure", [2]]]


def _placed_starts(model: ModuleType, dev: Any, guard: int) -> list[list[int]]:
    ex_q, ex_e = dev.exclusions([])
    cands = model.candidates(PATH3, [0, 1, 2], {(0, 1), (1, 2)}, dev, ex_q, ex_e, 0.0)
    return [[m[0], m[1], m[2]] for _, m in model.place(cands, dev, guard)]


def test_placement_packs_a_uniform_line_by_geometry(analysis: ModuleType) -> None:
    """Bounded synthetic fixture: a 14-qubit line holds three guard-separated and four touching three-qubit paths."""
    model = analysis.M
    dev = _line_device(model, 14)
    require(_placed_starts(model, dev, 1) == [[0, 1, 2], [4, 5, 6], [8, 9, 10]], "guard 1 packing")
    require(_placed_starts(model, dev, 0) == [[0, 1, 2], [3, 4, 5], [6, 7, 8], [9, 10, 11]], "guard 0 packing")
    ex_q, ex_e = dev.exclusions([])
    cands = model.candidates(PATH3, [0, 1, 2], {(0, 1), (1, 2)}, dev, ex_q, ex_e, 0.0)
    require(len(cands) == 24, f"{len(cands)} candidates against 12 windows x 2 orientations")
    require(model.max_packing(cands, dev, 1) == 3 and model.max_packing(cands, dev, 0) == 4, "exact packing maxima")


def test_placement_respects_excluded_qubits(analysis: ModuleType) -> None:
    """A faulty qubit splits the line: no region spans it and the packing restarts on the far segment."""
    model = analysis.M
    dev = _line_device(model, 14, faulty=(5,))
    ex_q, _ = dev.exclusions([])
    require(ex_q == {5: "faulty"}, f"exclusions {ex_q}")
    require(_placed_starts(model, dev, 1) == [[0, 1, 2], [6, 7, 8], [10, 11, 12]], "packing around a faulty qubit")


def test_score_matches_the_closed_form_on_a_uniform_device(analysis: ModuleType) -> None:
    """ln score = ln ESP + coherence term, with the critical path 2 CZ lengths + one readout length."""
    model = analysis.M
    dev = _line_device(model, 14)
    terms = model.score_terms(PATH3, {0: 3, 1: 4, 2: 5}, dev)
    seconds = 2 * 6.8e-8 + 1.6e-6
    expected = 2 * math.log1p(-4e-3) + 3 * math.log1p(-0.01) - seconds * 3 / 1e-4
    require(abs(terms["seconds"] - seconds) < 1e-15, f"duration {terms['seconds']}")
    require(abs(terms["ln_score"] - expected) < 1e-12, f"ln score {terms['ln_score']} against {expected}")


def test_verdicts_see_errors_that_five_decimal_rounding_erases(
    analysis: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """build() hands verdicts() unrounded values: a 2e-6 ln-ESP error exceeds the 1e-6 tolerance, rnd() erases it."""
    row = {
        "exclusions_match": True,
        "candidates_at_floor": 5,
        "record_floor_candidates": 5,
        "placed": 3,
        "record_placed": 3,
        "max_score_error": 2e-6,
        "max_ln_esp_error": 2e-6,
        "max_ln_coherence_error": 0.0,
        "max_duration_error_s": 0.0,
        "max_pub_duration_error_s": 0.0,
    }
    stubs: dict[str, Any] = {
        "validation_and_decomposition": lambda: ({"ibm_x": row}, {}),
        "design_tables": dict,
        "device_tables": dict,
        "ledger": lambda: {"reproduction": {}},
        "operator_invariants": lambda: {"all_equal": True},
        "current_calibration_prediction": dict,
        "coset_tables": dict,
        "invariants": lambda designs: {},
        "power_by_regions": dict,
    }
    for name, stub in stubs.items():
        monkeypatch.setattr(analysis, name, stub)
    res = analysis.build()
    require(res["validation"]["ibm_x"]["max_ln_esp_error"] == 2e-6, "build() rounded a validation value")
    require(len(analysis.verdicts(res)) == 1, f"verdicts {analysis.verdicts(res)}")
    require(analysis.verdicts(analysis.rnd(res)) == [], "a rounded record passes: the error is hidden by rounding")
    require(analysis.rnd(res)["validation"]["ibm_x"]["max_ln_esp_error"] == 0.0, "the record rounds to 5 decimals")


def _line_target(n: int) -> Any:
    from qiskit.circuit import Measure, Parameter
    from qiskit.circuit.library import CZGate, RZGate, SXGate, XGate
    from qiskit.transpiler import InstructionProperties, Target

    target = Target(num_qubits=n)
    for gate in (SXGate(), XGate(), Measure()):
        target.add_instruction(gate, {(q,): InstructionProperties(error=1e-3) for q in range(n)})
    target.add_instruction(RZGate(Parameter("theta")), {(q,): InstructionProperties(error=0.0) for q in range(n)})
    couplers = {(a, a + 1): InstructionProperties(error=5e-3) for a in range(n - 1)}
    couplers.update({(b, a): InstructionProperties(error=5e-3) for (a, b) in list(couplers)})
    target.add_instruction(CZGate(), couplers)
    return target


def test_confirmation_stage_flattens_in_the_serial_order(analysis: ModuleType) -> None:
    """confirm_counts maps one flat item list and cuts it back into [layout][seed][unit] per search key."""
    from qiskit import QuantumCircuit

    sys.path.insert(0, str(EVIDENCE.parents[3] / "gororoba_quantum"))
    import orientation_circuits as circuits
    import orientation_recompute as recompute

    def template(pairs: list[tuple[int, int]]) -> Any:
        qc = QuantumCircuit(4)
        for a, b in pairs:
            qc.cx(a, b)
        qc.measure_all()
        return qc

    kinds = {
        "a": {"u0": template([(0, 3), (1, 2), (0, 2)]), "u1": template([(0, 1), (2, 3), (0, 3), (1, 3)])},
        "b": {"u0": template([(0, 2), (1, 3)]), "u1": template([(0, 3), (0, 2), (0, 1), (1, 3)])},
    }
    units = ["u0", "u1"]
    pending: dict[str, tuple[str, list[tuple[int, ...]]]] = {
        "a:x": ("a", [(0, 1, 2, 3), (3, 1, 0, 2), (2, 0, 3, 1)]),
        "b:y": ("b", [(1, 0, 3, 2), (0, 2, 1, 3)]),
    }
    target = _line_target(4)
    serial = {
        key: [
            [[circuits.Compile(target, kinds[kind], s)((u, lay)) for u in units] for s in recompute.CONFIRM_SEEDS]
            for lay in layouts
        ]
        for key, (kind, layouts) in pending.items()
    }
    flat = recompute.confirm_counts(target, kinds, pending, units, min_items=10**6)
    require(flat == serial, f"flattened {flat} against serial {serial}")
    require(len({c for rows in serial.values() for lay in rows for seed in lay for c in seed}) > 1, "constant counts")


def test_merged_diagonal_is_the_retained_operator(analysis: ModuleType) -> None:
    require(analysis.operator_invariants()["all_equal"], "merged or sparse circuit departs from its retained operator")


def test_model_rejects_a_perturbed_calibration(analysis: ModuleType) -> None:
    """Known-bad input: one raised CZ error changes the score, so the equalities above are not vacuous."""
    model = analysis.M
    pattern = model.patterns()["ibm_kingston"]
    dev = model.Dev(model.device("ibm_kingston", "dry"))
    ops = pattern["members"]["kmo_ctrl_e1pe26_plus"]["ops"]
    identity = {q: q for q in pattern["replica0"]}
    base = model.score_terms(ops, identity, dev)["ln_score"]
    edge = next(e for e in dev.cz if e[0] in identity and e[1] in identity)
    dev.cz[edge] = {**dev.cz[edge], "error": dev.cz[edge]["error"] + 0.01}
    require(model.score_terms(ops, identity, dev)["ln_score"] < base - 1e-4, "score ignores the CZ error")
