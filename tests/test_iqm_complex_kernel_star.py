"""Second-star Garnet case of the A_5 complex kernel map: moved circuits, probe readings and the s124 rule."""

import json
from pathlib import Path
from typing import Any

import iqm_complex_kernel_case as base
import iqm_complex_kernel_star as star
import iqm_sim
import numpy as np
import pytest

import a5_complex_kernel_decision as decision
from gram_decoder import require

ROOT = Path(__file__).resolve().parent.parent
CALIBRATION = star.CASE_DIR / "calibration"
PREDICTION = json.loads((star.CASE_DIR / "prediction.json").read_text(encoding="utf-8"))
PATCH = tuple(PREDICTION["patch"])
KEPT = 18_000


def device_counts(
    errors: dict[str, Any],
) -> tuple[dict[str, dict[str, decision.Counts]], dict[tuple[str, int], tuple[int, int]]]:
    """Kernel and probe counts of a device that follows the calibration model with the given coherent errors."""
    keys = [(op.name, kind, plus) for op in base.OPERANDS for kind in op.kinds for plus in (True, False)]
    zero: dict[str, dict[str, dict[str, float]]] = {}
    for name, kind, plus in keys:
        value = star.zero_of((name, kind, plus, errors, str(CALIBRATION), PATCH))
        zero.setdefault(name, {}).setdefault(kind, {})["plus" if plus else "minus"] = value
    calibration = iqm_sim.Calibration.from_directory(CALIBRATION)
    ones = {}
    for name, circuit in star.probe_circuits(PATCH).items():
        law = base.exact_law(star.on_patch(circuit, PATCH), calibration, PATCH, errors=errors)
        for position in range(4 if name == "cal_prx" else 1):
            ones[(name, position)] = (round(star.one_probability(law, position) * 2 * KEPT), 2 * KEPT)
    return base.counts_from_zero(zero, KEPT), ones


def pair(leaf: int) -> frozenset[str]:
    return frozenset((PATCH[star.CENTER], PATCH[leaf]))


def test_the_star_shares_no_qubit_with_the_first_and_the_pulses_are_the_same() -> None:
    require(
        not set(PATCH) & set(star.source_patch()),
        "a star apart from the first",
    )
    for name in ("s124-cplx-plus-02", "s412-plain-minus-01"):
        ran = json.loads((star.SOURCE / f"circuits/{name}.json").read_text(encoding="utf-8"))["instructions"]
        sent = json.loads((star.CASE_DIR / f"circuits/{name}.json").read_text(encoding="utf-8"))["instructions"]
        require(
            [(op["name"], op["args"]) for op in ran] == [(op["name"], op["args"]) for op in sent],
            "the same gates, angles and phases",
        )
        require(
            [[star.source_patch().index(q) for q in op["locus"]] for op in ran]
            == [[PATCH.index(q) for q in op["locus"]] for op in sent],
            "the same local qubits",
        )


def test_probes_mirror_about_the_center_of_the_job() -> None:
    order = PREDICTION["order"]
    require(
        len(order) == base.MAX_CIRCUITS,
        "one full job",
    )
    require(
        {name for name in order if name.startswith("cal_")} == {*order[:10], *order[-10:]},
        "probes sit at the two ends",
    )
    for n in range(10):
        require(
            order[n].removesuffix("-00") == order[-1 - n].removesuffix("-01"),
            "the ends mirror each other",
        )


def test_a_circuit_without_a_cz_fails_the_exact_check(monkeypatch: pytest.MonkeyPatch) -> None:
    whole = star.source_circuit

    def cut(name: str, kind: str, plus: bool, patch: tuple[str, ...]) -> dict[str, Any]:
        circuit = whole(name, kind, plus, patch)
        first = next(n for n, op in enumerate(circuit["instructions"]) if op["name"] == "cz")
        del circuit["instructions"][first]
        return circuit

    monkeypatch.setattr(star, "source_circuit", cut)
    with pytest.raises(ValueError, match="noiseless circuit reads"):
        star.moved_operand(base.operand_named("s124"), CALIBRATION, PATCH)


def test_the_model_device_reads_no_displacement() -> None:
    counts, ones = device_counts({})
    out = star.decide(counts, ones, PREDICTION, CALIBRATION)
    require(
        out["s124"]["verdict"] == "does not recur; within the measured errors",
        "the model device shows no displacement",
    )
    require(
        max(abs(row["size"]) for row in out["probes"]) < 1e-3,
        "the probes of a clean device read zero",
    )


def test_planted_gate_errors_are_measured_and_account_for_the_displacement() -> None:
    planted = {
        "prx_scale": {PATCH[0]: -0.025, PATCH[1]: -0.02, PATCH[2]: -0.02, PATCH[3]: -0.025},
        "cphase": {pair(0): -0.02},
        "zres": {(pair(3), PATCH[star.CENTER]): 0.01, (pair(1), PATCH[1]): -0.015},
    }
    counts, ones = device_counts(planted)
    out = star.decide(counts, ones, PREDICTION, CALIBRATION)
    measured, _ = star.coherent_errors(PREDICTION["probes"]["readings"], ones, PATCH)
    for qubit, size in planted["prx_scale"].items():
        require(
            measured["prx_scale"][qubit] == pytest.approx(size, abs=0.003),
            "the PRX error is recovered",
        )
    require(
        measured["cphase"][pair(0)] == pytest.approx(-0.02, abs=0.004),
        "the conditional phase is recovered",
    )
    require(
        measured["zres"][(pair(3), PATCH[star.CENTER])] == pytest.approx(0.01, abs=0.004),
        "the Z error of the center is recovered",
    )
    require(
        measured["zres"][(pair(1), PATCH[1])] == pytest.approx(-0.015, abs=0.004),
        "the Z error of a leaf is recovered",
    )
    require(
        out["s124"]["verdict"] == "recurs; within the measured errors",
        "the measured errors account for the displacement",
    )


def test_a_displacement_without_gate_errors_reads_beyond_them() -> None:
    counts, ones = device_counts({})
    k_plus, n_plus, k_minus, n_minus = counts["s124"]["cplx"]
    counts["s124"]["cplx"] = (k_plus + round(0.05 * n_plus), n_plus, k_minus, n_minus)
    out = star.decide(counts, ones, PREDICTION, CALIBRATION)
    require(
        out["s124"]["verdict"] == "recurs; beyond the measured errors",
        "a displacement beyond the errors",
    )


def test_a_failed_null_gives_no_reading() -> None:
    counts, ones = device_counts({})
    k_plus, n_plus, k_minus, n_minus = counts["s808"]["cplx"]
    counts["s808"]["cplx"] = (k_plus + round(0.12 * n_plus), n_plus, k_minus, n_minus)
    require(
        star.decide(counts, ones, PREDICTION, CALIBRATION)["s124"]["verdict"] == "no reading",
        "a moved null gives no reading",
    )


def test_split_counts_pools_probe_copies_and_refuses_a_wrong_width() -> None:
    names = PREDICTION["order"]
    widths = {
        n: len(
            json.loads((star.CASE_DIR / f"circuits/{n}.json").read_text(encoding="utf-8"))["instructions"][-1]["locus"]
        )
        for n in names
    }
    measurements = [{"m": np.eye(widths[n], dtype=int).tolist()} for n in names]
    _, ones, kept = star.split_counts(names, measurements, PREDICTION)
    require(
        ones[("cal_prx", 3)] == (2, 8) and ones[("cal_leaf0_c0", 0)] == (2, 4),
        "ones and shots of both copies",
    )
    require(
        kept == sum(widths.values()),
        "every kept shot is counted",
    )
    measurements[0] = {"m": [[0, 1]]}
    with pytest.raises(star.iqm_records.RecordError, match="not 4 bits"):
        star.split_counts(names, measurements, PREDICTION)
