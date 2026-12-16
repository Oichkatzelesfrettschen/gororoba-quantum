"""Challenge the phase sign, joint counts, timing and both archived permutations."""

import hashlib
import json
import math
from pathlib import Path

import numpy as np
import pytest
import selector_check as check
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

import selector_analysis as analysis
import selector_response as d
from gram_decoder import require


def ideal() -> dict[str, np.ndarray]:
    return {m.name: (m.ideal * d.SHOTS).astype(np.int64) for m in d.group(d.FAMILIES[0]).members}


def test_archives() -> None:
    for family, case in zip(d.FAMILIES, check.CASES, strict=True):
        check.custody.verify(case, case, True, family)
    left, right = d.orders()
    require(len(set(left)) == 114 and set(left) == set(right) and left != right, "orders")


@pytest.mark.parametrize("prep_error", [False, True])
@pytest.mark.parametrize("arm", d.DRIVES)
@pytest.mark.parametrize("word", [0, 1])
def test_signed_rotation(arm: str, word: int, prep_error: bool) -> None:
    m = d.build((arm, 16, word, "y"))
    qc = QuantumCircuit(3)
    count = 0
    for inst in m.circuit.data:
        qs = [m.circuit.find_bit(q).index for q in inst.qubits]
        if inst.operation.name == "barrier":
            count += 1
        elif inst.operation.name == "x" and (count or prep_error):
            qc.rx(math.pi + 0.01, 0)
        elif inst.operation.name not in ("delay", "measure"):
            qc.append(inst.operation, qs)
    actual = 2 * Statevector.from_instruction(qc).probabilities()[word ^ 1] - 1
    require(
        abs(actual - math.sin((0.32 if arm == "same" else 0) + (0.01 if prep_error and word else 0))) < 1e-10, "Y sign"
    )


def test_channels() -> None:
    hist = ideal()
    result = analysis.analyze(hist)
    require(all(v[1] == 0 for v in result["intervals"].values()), "ideal")
    for w in range(8):
        for k in d.LENGTHS:
            row = hist[f"reverse_{k}_{w}_z"]
            row[w ^ 1] = round(d.SHOTS * (1 - 0.96**k) / 2)
            row[w] -= row[w ^ 1]
        if w % 2:
            row = hist[f"idle_500_{w}_z"]
            row[w] -= 800
            row[w ^ 1] += 800
    hist["same_1_0_z"][:4] = [7692, 0, 0, 500]
    hist["same_16_0_y"][:2] = [3000, 5192]
    hist["same_16_1_y"][:2] = [5192, 3000]
    result = analysis.analyze(hist)
    v = result["intervals"]
    require(v["relaxation"][0] > 0 and v["signed_phase_16"][0] > 0, "direction")
    require(result["covariance"]["same_1_0_z"][0][0] > 0, "joint dependence")
    require(abs(v["flip_residual_16"][1]) < 0.001, "geometric")
    hist["reverse_16_0_z"][:2] = [0, d.SHOTS]
    require(analysis.analyze(hist)["intervals"]["flip_residual_16"][2] < 0, "nongeometric")
    hist.pop("idle_0_0_z")
    with pytest.raises(ValueError, match="roster"):
        analysis.analyze(hist)


def test_overlap() -> None:
    a = dict(
        family=d.FAMILIES[0],
        job="a",
        health="pass",
        intervals={},
        covariance={},
        calibration="one",
        timing=dict(windows={"x": ["2026-01-01T00:00:00Z", "2026-01-01T00:00:01Z"]}),
    )
    b = dict(a, family=d.FAMILIES[1], job="b")
    with pytest.raises(ValueError, match="overlap"):
        analysis.compare(a, b)
    b["timing"] = dict(windows={"y": ["2026-01-01T00:00:02Z", "2026-01-01T00:00:03Z"]})
    require(analysis.compare(a, b)["gap_seconds"] == 1, "gap")


def test_mixture_and_shot_order() -> None:
    hist = ideal()
    for k in d.LENGTHS:
        for w in range(4):
            flips = round(d.SHOTS * (1 - 0.85**k) / 2)
            row = hist[f"reverse_{k}_{w}_z"]
            row[w ^ 1] = flips
            row[w] -= flips
    v = analysis.analyze(hist)["intervals"]
    require(
        v["flip_residual_16"][0] > 0 and all(abs(v[f"flip_residual_16_word_{w}"][1]) < 0.001 for w in range(8)),
        "rate mixture",
    )
    require(analysis.dependence(np.repeat([0, 1], d.SHOTS // 2))["flag"], "step")
    require(not analysis.dependence(np.tile([0, 0, 0, 1, 1, 0, 1, 1], d.SHOTS // 8))["flag"], "balanced")
    require(analysis.dependence(np.tile([0, 1], d.SHOTS // 2))["flag"], "alternation")


def test_selector_band() -> None:
    hist = ideal()
    hist["same_1_0_z"][:2] = [7392, 800]
    band = analysis.analyze(hist)["intervals"]["same_idle_1"]
    require(len(band) == 3 and band[0] < band[1] == 100 / d.SHOTS < band[2], "indicator axis")
    hist["idle_0_3_z"][[3, 2]] = [0, d.SHOTS]
    require(analysis.analyze(hist)["health"] == "void", "immediate word")


def test_low_bit(tmp_path: Path) -> None:
    pub = {"name": "test", "components": [{"member": "idle_0_2_z", "group": d.FAMILIES[0]}]}
    reg = {"bitstrings": ["011"] * d.SHOTS, "num_shots": d.SHOTS, "num_bits": 3}
    raw = json.dumps({"pub_index": 0, "pub_name": "test", "registers": {"g0_r0_c": reg}}).encode()
    path = tmp_path / "raw.json"
    path.write_bytes(raw)
    executed = dict(
        pub="test", shots=d.SHOTS, calibration_changed_during_shots=False, calibration="2026-01-01T00:00:00Z"
    )
    law = [0] * 8
    law[3] = 1
    _, counts, lag, _ = check.custody.read_pub(
        (tmp_path.resolve(), path.name, hashlib.sha256(raw).hexdigest(), 0, pub, executed, law)
    )
    require(counts[3] == lag[0]["errors"] == d.SHOTS, "selector lag")
