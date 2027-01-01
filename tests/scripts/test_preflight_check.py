"""preflight_check passes the retained run of each provider and fails exactly the gate a mutant breaks."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

import preflight_check
import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = Path(preflight_check.__file__)
RUNS = {
    "ibm": "results/live/2026-10-13T083417.634585Z",
    "quandela": "results/quandela/runs/2026-10-17T213646Z-qpu_belenos-box_kite_photonic_single-job-04",
    "iqm": "results/iqm/runs/2026-11-23T162638Z-garnet-grover-plane-mirrored-101-grover",
    "qi": "results/quantum_inspire/runs/2026-10-17T052547Z-zero_divisor_tuna_17-batch-00",
}
DRAW = "docs/evidence/anu_qrng/draw-2026-10-18T083548Z.json"
OUTSIDE_LEDGER = 987654321


def check(condition: object, message: str = "check failed") -> None:
    if not condition:
        raise AssertionError(message)


def load(path: Path) -> Any:
    return json.loads(path.read_text())


def store(path: Path, value: Any) -> None:
    path.write_text(json.dumps(value, indent=1, sort_keys=True) + "\n")


def edit(directory: Path, name: str, change: Callable[[Any], None]) -> None:
    value = load(directory / name)
    change(value)
    store(directory / name, value)


def copy_run(provider: str, tmp_path: Path) -> Path:
    target = tmp_path / Path(RUNS[provider]).name
    shutil.copytree(ROOT / RUNS[provider], target)
    return target


def failed(provider: str, directory: Path) -> list[str]:
    return [verdict.gate for verdict in preflight_check.evaluate(provider, directory) if not verdict.ok]


def strip_baseline(value: Any) -> None:
    if isinstance(value, dict):
        for key in [key for key in value if any(token in key.lower() for token in preflight_check.BASELINE_KEYS)]:
            del value[key]
        for item in value.values():
            strip_baseline(item)
    elif isinstance(value, list):
        for item in value:
            strip_baseline(item)


def seed_in(name: str) -> Callable[[Path], None]:
    def mutate(directory: Path) -> None:
        edit(directory, name, lambda value: value.update({"seed": OUTSIDE_LEDGER}))

    return mutate


def ibm_record(change: Callable[[dict[str, Any]], None]) -> Callable[[Path], None]:
    return lambda directory: edit(directory, "record.json", change)


def submission(change: Callable[[dict[str, Any]], None]) -> Callable[[Path], None]:
    return lambda directory: edit(directory, "submission.json", change)


def cases(change: Callable[[dict[str, Any]], None]) -> Callable[[Path], None]:
    return lambda directory: edit(directory, "cases.json", change)


def drop_approval(value: dict[str, Any]) -> None:
    del value["approval"]


def drop_readouts(value: dict[str, Any]) -> None:
    value["circuits"] = [row for row in value["circuits"] if not row["file"].startswith("readout")]


def bump_prediction(directory: Path) -> None:
    with (directory / "prediction.json").open("a") as handle:
        handle.write(" ")


def swap_calibration(directory: Path) -> None:
    edit(directory, "results.json", lambda value: value["compilation"].update({"calibration_set_id": "other"}))


# (provider, gate that must fail, mutation)
MUTANTS: list[tuple[str, str, Callable[[Path], None]]] = [
    (
        "ibm",
        "gate 1 baseline",
        ibm_record(lambda v: v["compiled_ideal_validation"].update(all_candidates_passed=False)),
    ),
    ("ibm", "gate 2 fresh live read", ibm_record(lambda v: v.update(revalidation=[]))),
    ("ibm", "gate 3 seed provenance", ibm_record(lambda v: v.update(seed_simulator=OUTSIDE_LEDGER))),
    (
        "ibm",
        "gate 4 budget and ceiling",
        ibm_record(lambda v: v["budget_plan"].update(max_total_execution_seconds=9999)),
    ),
    (
        "ibm",
        "gate 5 health control",
        ibm_record(lambda v: v["backends"]["ibm_fez"]["excluded_qubits"].update({"136": "readout error 0.3"})),
    ),
    ("ibm", "gate 6 approval and recovery", ibm_record(lambda v: v.pop("approval_consumed"))),
    ("quandela", "gate 1 baseline", cases(strip_baseline)),
    ("quandela", "gate 2 fresh live read", submission(lambda v: v.pop("availability_at_plan"))),
    ("quandela", "gate 3 seed provenance", seed_in("cases.json")),
    ("quandela", "gate 4 budget and ceiling", submission(lambda v: v.update(credit_ceiling=5.0))),
    ("quandela", "gate 5 health control", cases(lambda v: v.pop("preregistered"))),
    ("quandela", "gate 6 approval and recovery", submission(drop_approval)),
    ("iqm", "gate 1 baseline", bump_prediction),
    ("iqm", "gate 2 fresh live read", submission(lambda v: v.pop("credit_before"))),
    ("iqm", "gate 3 seed provenance", seed_in("cases.json")),
    ("iqm", "gate 4 budget and ceiling", submission(lambda v: v.update(expected_seconds=100.0))),
    ("iqm", "gate 5 health control", swap_calibration),
    ("iqm", "gate 6 approval and recovery", submission(drop_approval)),
    ("qi", "gate 1 baseline", cases(strip_baseline)),
    ("qi", "gate 2 fresh live read", submission(lambda v: v.update(backend_status_at_submit="maintenance"))),
    ("qi", "gate 3 seed provenance", seed_in("cases.json")),
    ("qi", "gate 4 budget and ceiling", submission(lambda v: v.update(queue_limit_at_submit=0))),
    ("qi", "gate 5 health control", cases(drop_readouts)),
    ("qi", "gate 6 approval and recovery", submission(drop_approval)),
]


@pytest.mark.parametrize("provider", preflight_check.PROVIDERS)
def test_retained_run_passes_all_six_gates(provider: str) -> None:
    verdicts = preflight_check.evaluate(provider, ROOT / RUNS[provider])
    check([verdict.gate.split(" ", 2)[2] for verdict in verdicts] == list(preflight_check.GATES))
    check(all(verdict.ok for verdict in verdicts), str([v for v in verdicts if not v.ok]))


@pytest.mark.parametrize(("provider", "gate", "mutate"), MUTANTS)
def test_each_mutant_fails_exactly_its_gate(
    provider: str, gate: str, mutate: Callable[[Path], None], tmp_path: Path
) -> None:
    directory = copy_run(provider, tmp_path)
    mutate(directory)
    check(failed(provider, directory) == [gate], str(preflight_check.evaluate(provider, directory)))


def test_every_gate_has_a_mutant_for_every_provider() -> None:
    covered = {(provider, gate) for provider, gate, _ in MUTANTS}
    check(
        covered
        == {(p, f"gate {n} {g}") for p in preflight_check.PROVIDERS for n, g in enumerate(preflight_check.GATES, 1)}
    )


def test_qrng_reference_accounts_for_a_new_seed(tmp_path: Path) -> None:
    value = load(ROOT / DRAW)["values"][3]
    directory = copy_run("quandela", tmp_path)
    edit(directory, "cases.json", lambda v: v.update(seed=value, seed_source=f"qrng:{DRAW}#3"))
    check(failed("quandela", directory) == [])
    edit(directory, "cases.json", lambda v: v.update(seed=value + 1))
    check(failed("quandela", directory) == ["gate 3 seed provenance"])
    edit(directory, "cases.json", lambda v: v.update(seed=value, seed_source=f"qrng:{DRAW}#999999"))
    check(failed("quandela", directory) == ["gate 3 seed provenance"])


def test_case_contract_joins_the_verdicts(tmp_path: Path) -> None:
    directory = copy_run("qi", tmp_path)
    (directory / "case_meta.json").write_text("{}")
    check(failed("qi", directory) == ["case contract"])


def run_cli(provider: str, directory: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--provider", provider, str(directory)],
        capture_output=True,
        text=True,
        check=False,
    )


def test_command_line_exit_codes(tmp_path: Path) -> None:
    passing = run_cli("qi", ROOT / RUNS["qi"])
    check(passing.returncode == 0 and passing.stdout.count("PASS") == 6, passing.stdout)
    directory = copy_run("qi", tmp_path)
    edit(directory, "submission.json", drop_approval)
    refused = run_cli("qi", directory)
    check(refused.returncode == 1 and "FAIL gate 6 approval and recovery" in refused.stdout, refused.stdout)
    check(run_cli("qi", tmp_path / "absent").returncode == 2)
    check(run_cli("ibm", ROOT / RUNS["qi"]).returncode == 2)


def test_a_constant_row_admits_no_value(monkeypatch: pytest.MonkeyPatch) -> None:
    row = {"path": "a.py", "name": "seed", "constant": "N", "start": 0, "stop": 3, "count": 1, "value": 999}
    monkeypatch.setattr(preflight_check.seed_provenance, "load", lambda _path, field: [row] if field == "seeds" else [])
    if preflight_check.ledger_values():
        raise AssertionError("a constant row entered the preflight admission")


@pytest.mark.parametrize(
    ("provider", "path", "value"),
    [
        ("ibm", ("remaining_seconds",), float("inf")),
        ("ibm", ("reserve_seconds",), float("nan")),
        ("ibm", ("reserve_seconds",), -1),
        ("ibm", ("reserve_seconds",), 10**400),
        ("quandela", ("estimated_credits",), -0.01),
        ("iqm", ("max_credits",), float("nan")),
        ("iqm", ("price_per_second",), -1),
        ("iqm", ("expected_seconds",), float("inf")),
        ("qi", ("queue_limit_at_submit",), float("nan")),
        ("qi", ("shots",), True),
        ("qi", ("queue_at_submit", "number_of_jobs_in_queue"), -1),
    ],
)
def test_budget_rejects_unrepresentable_or_negative_fields(
    provider: str, path: tuple[str, ...], value: Any, tmp_path: Path
) -> None:
    name = "record.json" if provider == "ibm" else "submission.json"
    for source in (name, "cases.json"):
        original = ROOT / RUNS[provider] / source
        if original.exists():
            shutil.copy2(original, tmp_path / source)
    record = load(tmp_path / name)
    target = record["budget_plan"] if provider == "ibm" else record
    for field in path[:-1]:
        target = target[field]
    target[path[-1]] = value
    store(tmp_path / name, record)
    check(not preflight_check.budget(provider, tmp_path)[0])


@pytest.mark.parametrize(
    ("seconds", "rate", "ceiling", "admitted"),
    [
        (0.1, 0.2, 0.02, True),
        (1.0000000000000002, 1.0000000000000002, 1.0000000000000004, False),
    ],
)
def test_iqm_budget_agrees_with_the_case_contract(
    seconds: float, rate: float, ceiling: float, admitted: bool, tmp_path: Path
) -> None:
    store(
        tmp_path / "submission.json",
        {"max_credits": ceiling, "expected_seconds": seconds, "price_per_second": rate},
    )
    store(tmp_path / "cases.json", {})
    check(preflight_check.budget("iqm", tmp_path)[0] == admitted)


def test_unreadable_contract_is_a_failed_gate(tmp_path: Path) -> None:
    directory = copy_run("qi", tmp_path)
    (directory / "case_meta.json").write_text("{")
    check(failed("qi", directory) == ["gate 3 seed provenance", "case contract"])
    check(run_cli("qi", directory).returncode == 1)


@pytest.mark.parametrize("value", ["NaN", "Infinity", "1e400", "1e-400", "-1", True])
def test_invalid_string_balance_is_no_budget_number(value: Any) -> None:
    check(preflight_check.numbers(value) is None)


def test_budget_decimal_string_preserves_exact_balance() -> None:
    check(preflight_check.numbers("1.0000000000000002") == preflight_check.numbers(1.0000000000000002))
    left = preflight_check.numbers("1.00000000000000001")
    right = preflight_check.numbers(1)
    check(left is not None and right is not None and left[0] > right[0])


def test_budget_checks_the_literal_not_a_rounded_amount(tmp_path: Path) -> None:
    (tmp_path / "submission.json").write_text(
        '{"max_credits":0.02,"expected_seconds":0.10000000000000000001,"price_per_second":0.2}'
    )
    store(tmp_path / "cases.json", {})
    check(not preflight_check.budget("iqm", tmp_path)[0])


def iqm_contract(directory: Path) -> dict[str, Any]:
    meta: dict[str, Any] = {
        "schema": "case-contract-v1",
        "provider": "iqm",
        "case_id": "fixture",
        "hypothesis": "the measured contrast follows the predicted value",
        "observable_primary_source": "raw/result.json",
        "falsifier": "a contrast inside two standard errors",
        "why_cheaper_substrate_fails": "the question concerns the device",
        "backend": "garnet",
        "shots": 1,
        "expected_seconds": 1,
        "expected_cost": {"unit": "credits", "value": 0},
        "qrng_seed_refs": [],
        "preregistered_readings": ["signed contrast"],
        "void_rules": ["a failed calibration"],
        "stopping_rule": "one job",
        "approval_quote": "fixture approval",
        "iqm": {},
    }
    cases = load(directory / "cases.json")
    receipt = load(directory / "submission.json")
    job = next(row for row in cases["jobs"] if row["job"] == receipt["job"])
    meta.update(case_id=cases["case"], backend=receipt["qc"], shots=job["shots"])
    meta["expected_seconds"] = receipt["expected_seconds"]
    meta["expected_cost"]["value"] = 4.65
    meta["iqm"].update(
        qc=receipt["qc"],
        max_credits=receipt["max_credits"],
        price_per_second=receipt["price_per_second"],
        calibration_set_id=job["options"]["calibration_set_id"][receipt["qc"]],
        prediction_sha256=cases["prediction_sha256"],
    )
    return meta


def test_receipt_cannot_exceed_a_valid_but_narrower_case_contract(tmp_path: Path) -> None:
    directory = copy_run("iqm", tmp_path)
    meta = iqm_contract(directory)
    meta["expected_seconds"] = 0.1
    meta["expected_cost"]["value"] = 0.05
    meta["iqm"]["max_credits"] = 0.05
    store(directory / "case_meta.json", meta)
    check(failed("iqm", directory) == ["case contract"])


def test_matching_iqm_contract_joins_the_gates(tmp_path: Path) -> None:
    directory = copy_run("iqm", tmp_path)
    store(directory / "case_meta.json", iqm_contract(directory))
    check(failed("iqm", directory) == [])


def test_provider_identity_cannot_be_borrowed_from_another_contract(tmp_path: Path) -> None:
    directory = copy_run("iqm", tmp_path)
    meta = iqm_contract(directory)
    meta.update(provider="quantum_inspire", backend="tuna_17")
    meta["quantum_inspire"] = {
        "backend_type_id": 7,
        "qx_twin_run": "fixture twin",
        "queue_policy": "legacy",
        "readout_pair_per_batch": True,
        "sanity_script": "fixture check",
    }
    del meta["iqm"]
    store(directory / "case_meta.json", meta)
    check(failed("iqm", directory) == ["case contract"])


def test_case_manifest_receipt_binding_cannot_be_borrowed(tmp_path: Path) -> None:
    directory = copy_run("iqm", tmp_path)
    store(directory / "case_meta.json", iqm_contract(directory))
    edit(directory, "submission.json", lambda value: value.update(cases_sha256="a" * 64))
    check(failed("iqm", directory) == ["case contract"])


def test_same_provider_wrong_case_name_is_not_bound(tmp_path: Path) -> None:
    directory = copy_run("iqm", tmp_path)
    meta = iqm_contract(directory)
    meta["case_id"] = "other-case"
    store(directory / "case_meta.json", meta)
    check(failed("iqm", directory) == ["case contract"])


@pytest.mark.parametrize("provider", ["quandela", "qi"])
def test_non_ibm_contract_binding(provider: str, tmp_path: Path) -> None:
    directory = copy_run(provider, tmp_path)
    receipt = load(directory / "submission.json")
    meta = iqm_contract(ROOT / RUNS["iqm"])
    del meta["iqm"]
    if provider == "quandela":
        meta.update(
            provider="quandela",
            case_id=receipt["case"],
            backend=receipt["platform"],
            shots=receipt["max_shots"],
            expected_seconds=receipt["expected_seconds"],
            expected_cost={"unit": "credits", "value": receipt["estimated_credits"]},
            quandela={
                "platform": receipt["platform"],
                "max_credits": receipt["max_credits"],
                "per_job_credits": receipt["per_job_credits"],
                "mitigations": [],
                "source_modes": 2,
                "routing_health_floor": 0.9,
                "architecture_policy": "same architecture",
            },
        )
    else:
        meta.update(
            provider="quantum_inspire",
            backend=receipt["backend"],
            shots=receipt["shots"],
            expected_cost={"unit": "credits", "value": 0},
            quantum_inspire={
                "backend_type_id": receipt["backend_type_id"],
                "qx_twin_run": "fixture twin",
                "queue_policy": "legacy",
                "readout_pair_per_batch": True,
                "sanity_script": "fixture check",
            },
        )
    store(directory / "case_meta.json", meta)
    check(failed(provider, directory) == [])
    if provider == "quandela":
        meta["quandela"]["max_credits"] = 1
        meta["expected_cost"]["value"] = 1
    else:
        meta["quantum_inspire"]["backend_type_id"] = 1
    store(directory / "case_meta.json", meta)
    check(failed(provider, directory) == ["case contract"])


def test_existing_ibm_contracts_bind_their_recorded_limits() -> None:
    files = sorted((ROOT / "results/live").glob("*/case_meta.json"))
    check(bool(files), "there are no retained IBM case contracts to test")
    for path in files:
        meta = preflight_check.check_case_contract.read_decimal_json(path)
        problems = preflight_check.check_case_contract.validate(meta) + preflight_check.case_binding(
            "ibm", path.parent, meta
        )
        check(not problems, f"{path.parent.name}: {problems}")


def test_ibm_case_with_a_lower_per_job_ceiling_is_not_bound() -> None:
    directory = ROOT / "results/live/2026-12-12T184146.637291Z"
    meta = preflight_check.check_case_contract.read_decimal_json(directory / "case_meta.json")
    meta["ibm"]["max_execution_seconds"] = 10
    check(preflight_check.check_case_contract.validate(meta) == [])
    problems = preflight_check.case_binding("ibm", directory, meta)
    check(any("per-job ceiling" in problem for problem in problems), str(problems))
