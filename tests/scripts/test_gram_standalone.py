"""Challenge the standalone plan and integer decisions with exact control data."""

import hashlib
import io
import itertools
import json
from pathlib import Path

import check_case_contract
import gram_transfer_check
import numpy as np
import pytest
from qiskit import qpy

import gram_archive
import gram_standalone
import run_archive
from gram_decoder import require
from pathion_gram_moment_tower import aligned, basis_blocks

CASE = Path(__file__).resolve().parents[2] / "results/live/2026-12-13T200335.964588Z"


def test_standalone(tmp_path: Path) -> None:
    require(
        gram_transfer_check.verify_standalone(CASE, CASE, planning=True) == pytest.approx(2.391237632),
        "standalone invariant",
    )
    require(
        gram_transfer_check.verify_standalone(CASE, CASE) == pytest.approx(2.391237632),
        "signed case passes the offline contract",
    )
    unsigned = tmp_path / CASE.name
    unsigned.mkdir()
    meta = json.loads((CASE / "case_meta.json").read_bytes())
    (unsigned / "record.json").write_bytes((CASE / "record.json").read_bytes())
    (unsigned / "case_meta.json").write_bytes((CASE / "case_meta.json").read_bytes())
    require(
        gram_transfer_check.verify_standalone(CASE, unsigned) == pytest.approx(2.391237632),
        "the temporary fixture passes before removing approval",
    )
    meta["approval_quote"] = None
    (unsigned / "case_meta.json").write_text(json.dumps(meta))
    require(
        gram_transfer_check.verify_standalone(CASE, unsigned, planning=True) == pytest.approx(2.391237632),
        "unsigned planning fixture",
    )
    require(
        check_case_contract.check_case_dir(unsigned, require_approval=True)
        == ["approval_quote: a quoted approval is required"],
        "only the missing approval invalidates the unsigned fixture",
    )
    with pytest.raises(ValueError, match="missing approval"):
        gram_transfer_check.verify_standalone(CASE, unsigned)
    with pytest.raises(ValueError, match="exposure"):
        gram_transfer_check.verify(CASE, CASE, planning=True)


@pytest.mark.parametrize(
    "fault",
    [
        "shots",
        "missing",
        "reference",
        "seed",
        "delay",
        "width",
        "quota",
        "layout",
        "register",
        "oracle",
        "cost",
        "swap",
    ],
)
def test_guard(tmp_path: Path, fault: str) -> None:
    record = json.loads((CASE / "record.json").read_bytes())
    group = record["groups"][0]
    pubs = record["execution_pubs"]
    if fault == "shots":
        record["shots"] = 8192
    elif fault == "missing":
        pubs.pop()
    elif fault == "reference":
        pubs[0]["components"][0]["reference"] = True
    elif fault == "seed":
        group["seed_transpiler"] += 1
    elif fault == "delay":
        record["policy"]["rep_delay_seconds"] *= 2
    elif fault == "width":
        del group["replicas"][7:]
    elif fault == "quota":
        record["budget_plan"]["remaining_seconds"] = 29
    elif fault == "layout":
        group["replicas"][0]["initial_layout"][0] = -1
    elif fault == "register":
        pubs[0]["components"][0]["registers_by_replica"].reverse()
    elif fault == "swap":
        group["replicas"][0]["initial_layout"].reverse()
        (tmp_path / "isa.qpy").write_bytes(run_archive.read_archive(CASE))
    elif fault == "oracle":
        record["compiled_ideal_validation"]["all_candidates_passed"] = False
    else:
        pubs[0]["target_gate_lower_bound_dt"] *= 100000
    (tmp_path / "record.json").write_text(json.dumps(record))
    with pytest.raises(ValueError, match="compiled measurement order" if fault == "swap" else None):
        gram_transfer_check.verify_standalone(tmp_path, CASE, planning=True)


def fixture() -> gram_archive.Archive:
    group = json.loads((CASE / "record.json").read_bytes())["groups"][0]
    layouts = [r["initial_layout"] for r in group["replicas"]]
    samples = {}
    for member in group["members"]:
        counts = np.rint(np.array(member["ideal"]) * 512).astype(int)
        samples[member["name"]] = np.tile(np.repeat(np.arange(16), counts), (len(layouts), 1))
    return gram_archive.Archive("ideal", "ibm_kingston", 512, layouts, {}, samples, "", True)


def test_decisions() -> None:
    archive = fixture()
    result = gram_standalone.evaluate(archive)
    require(result["status"] == "pass" and result["deferred"] == 0, "standalone invariant")
    key = next(b.name for b in basis_blocks() if aligned(b)) + "_p2"
    archive.samples[key][0] = 0
    tie = gram_standalone.evaluate(archive)
    require(tie["status"] == "fail" and tie["deferred"] == tie["failures"]["vote"] == 1, "standalone invariant")
    archive.samples[key][0] = 5
    wrong = gram_standalone.evaluate(archive)
    require(wrong["status"] == "fail" and wrong["wrong_accepted"] == 1, "standalone invariant")
    archive.samples["gram_readout_1"][0, :102] = 14
    require(gram_standalone.evaluate(archive)["status"] == "fail", "standalone invariant")
    archive.samples["gram_readout_1"][0, 102] = 14
    require(gram_standalone.evaluate(archive)["status"] == "void", "standalone invariant")


def test_diagnostics() -> None:
    words = np.zeros((3, 512), dtype=int)
    words[:2, 256:] = 1
    words[2, :256] = 1
    data = gram_standalone.readout_diagnostics(words, 0)
    require(data["late_minus_early"] == [256, 256, -256], "standalone invariant")
    require(data["covariance_numerator"][0] == [65536, 65536, -65536], "standalone invariant")


def test_raw_join(tmp_path: Path) -> None:
    plan = json.loads((CASE / "record.json").read_bytes())
    group = plan["groups"][0]
    pubs = plan["execution_pubs"]
    plan.update(state="submitted", submission={"jobs": [dict(shots=512, job_id="ideal", pubs=pubs)]})
    (tmp_path / "record.json").write_text(json.dumps(plan))
    archive = fixture()
    raw = tmp_path / "raw/ideal"
    raw.mkdir(parents=True)
    summaries: list[dict[str, float]] = [
        dict.fromkeys((f"assignment_{k}" for k in range(4)), 1.0) for _ in archive.layouts
    ]
    measured = {}
    executed = {}
    for i, pub in enumerate(pubs):
        component = pub["components"][0]
        key = component["member"]
        registers = {}
        histograms = []
        for j, words in enumerate(archive.samples[key]):
            registers[f"g0_r{j}_c"] = dict(num_bits=4, num_shots=512, bitstrings=[f"{word:04b}" for word in words])
            histograms.append((np.bincount(words, minlength=16) / 512).tolist())
            summaries[j][key] = sum(histograms[-1][:4])
        measured[key] = histograms
        executed[key] = dict(pub=pub["name"], shots=512, calibration_changed_during_shots=False)
        (raw / f"pub_{i:02d}.json").write_text(json.dumps(dict(pub_index=i, pub_name=pub["name"], registers=registers)))
    (raw / "result_metadata.json").write_text(json.dumps(dict(shots=512)))
    digests = {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in raw.iterdir()}
    (raw / "acquisition-index.json").write_text(json.dumps(dict(job_id="ideal", files=digests)))
    info = dict(submission_complete=True, jobs={"ideal": {}})
    data = dict(
        group=group["group"],
        backend=group["backend"],
        job_id="ideal",
        measured=measured,
        executed=executed,
        measured_statistics=dict(summary_per_replica=summaries),
    )
    (tmp_path / "collect.json").write_text(json.dumps([info, data]))
    result = gram_standalone.evaluate(gram_archive.read_standalone(tmp_path))
    require(result["status"] == "pass", "ideal join")
    with pytest.raises(ValueError, match="membership"):
        gram_archive.read(tmp_path)
    (raw / "pub_00.json").write_text("{}")
    with pytest.raises(ValueError, match="digest"):
        gram_archive.read_standalone(tmp_path)


def test_compiled_surface() -> None:
    record = json.loads((CASE / "record.json").read_bytes())
    circuits = qpy.load(io.BytesIO(run_archive.read_archive(CASE)))
    for circuit, pub in zip(circuits, record["execution_pubs"], strict=True):
        (component,) = pub["components"]
        registers = [reg.name for reg in circuit.cregs]
        require(circuit.name == pub["name"], "compiled order")
        require([[name] for name in registers] == component["registers_by_replica"], "compiled registers")
        measured = [circuit.find_bit(op.qubits[0]).index for op in circuit.data if op.operation.name == "measure"]
        require(sorted(measured) == sorted(component["physical_qubits"]), "compiled measurement")


def test_exact_distance() -> None:
    # One word has contributions (1,1), (1,0), (-3,-1) or (-3,0).
    pairs = [(1, 1), (1, 0), (-3, -1), (-3, 0)]
    for n in range(1, 6):
        for words in itertools.product(pairs, repeat=n):
            for sign in (-1, 1):
                scores = [sum(column) for column in zip(*words, strict=True)]
                distances = gram_standalone.replacements(scores[0], scores[1], sign)
                for k, count in enumerate(distances):
                    worst = min(sign * pair[k] for pair in pairs)
                    margin = sign * scores[k]
                    reductions = sorted((sign * pair[k] - worst for pair in words), reverse=True)
                    expected = next(i for i in range(n + 1) if margin <= sum(reductions[:i]))
                    require(count == expected, "minimum substitutions")


def test_health_does_not_erase_failure() -> None:
    archive = fixture()
    for block in basis_blocks():
        archive.samples[block.name + "_p1"][0] = 0
        archive.samples[block.name + "_p1"][1] = 15
    key = next(b.name for b in basis_blocks() if aligned(b)) + "_p2"
    archive.samples[key][2] = 5
    report = gram_standalone.evaluate(archive)
    require(report["status"] == "void" and report["parity"] == "fail", "health and parity")
    require(not any(site["healthy"] for site in report["sites"][:2]), "offsetting biases")


def test_ordered_reduction(monkeypatch: pytest.MonkeyPatch) -> None:
    archive = fixture()
    key = next(b.name for b in basis_blocks() if aligned(b)) + "_p2"
    archive.samples[key][1] = 0
    archive.samples[key][-1] = 5
    monkeypatch.setenv("GOROROBA_WORKERS", "1")
    serial = gram_standalone.evaluate(archive)
    monkeypatch.setenv("GOROROBA_WORKERS", "2")
    mapped = gram_standalone.evaluate(archive)
    require(serial == mapped, "worker count changes scores")
    require([row["layout"] for row in mapped["sites"]] == archive.layouts, "site order")
    require(mapped["deferred"] == mapped["wrong_accepted"] == 1, "loss reduction")
