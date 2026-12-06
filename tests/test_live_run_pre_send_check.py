"""live_run --pre-send-check: the case check runs on each batch's own snapshot before the approval is spent."""

from __future__ import annotations

import argparse
import json
import shlex
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

import live_run

# The check stands in for a coverage check: it reads the snapshot the record's envelope names, as
# msq_successor_null_batch.load_snapshot does, and admits T1 at or above 50.
CHECK_CODE = (
    "import json, os, pathlib, sys; run = pathlib.Path(os.environ['RUN']); "
    "record = json.loads((run / 'record.json').read_text()); "
    "digest = record['envelope']['planning_snapshot_sha256']; "
    "snapshot = json.loads((run / 'envelope-snapshots' / f'{digest}.json').read_text()); "
    "sys.exit(0 if snapshot['properties']['T1'] >= 50 else 1)"
)
CHECK = f"{shlex.quote(sys.executable)} -c {shlex.quote(CHECK_CODE)}"
# The same check that also needs the run's archive beside the record, as qpu_cases.py --validate-actor reads it.
ARCHIVE_CHECK = f'test -f "$RUN/isa.qpy" && {CHECK}'


def _expect(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def snapshot(t1: float) -> SimpleNamespace:
    """A refreshed backend whose calibration carries one value the check reads."""
    return SimpleNamespace(
        name="ibm_fake",
        t1=t1,
        backend=SimpleNamespace(),
        properties=None,
        calibration=f"cal-T1-{t1}",
        fetched_at="2026-12-06T00:00:00Z",
        capabilities=SimpleNamespace(summary=lambda: {}),
        excluded_qubits=(),
        excluded_edges=(),
        ineligible_reason=lambda max_pending: None,
    )


class Harness:
    """submit() on an approved envelope plan with every Runtime, planning and archive call replaced.

    refresh: the snapshot the pre-submit refresh reads; batches: the snapshots successive per-batch reads return;
    drift: the per-batch envelope drift each read reports; check: the --pre-send-check command, or None.
    """

    def __init__(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        *,
        refresh: SimpleNamespace,
        batches: list[SimpleNamespace],
        drift: list[list[str]],
        check: str | None,
        refresh_unchanged: bool,
    ) -> None:
        self.run_dir = tmp_path / "run"
        self.run_dir.mkdir()
        (self.run_dir / "isa.qpy").write_bytes(b"qpy")
        self.approved = tmp_path / "approved"
        self.approved.mkdir()
        (self.approved / "record.json").write_text("{}\n")
        self.sends = 0
        self.consumed: list[str] = []
        self.batches, self.drift = list(batches), list(drift)
        planning = live_run.write_envelope_snapshot(self.run_dir, self._bytes(snapshot(100.0)))
        self.record: dict[str, Any] = {
            "state": "planned",
            "started": "2026-12-06T00:00:00Z",
            "family_configuration": {"qubits": [1, 2]},
            "envelope": {"planning_snapshot_sha256": planning, "attempt": 1},
        }
        self.args = argparse.Namespace(
            backends=["ibm_fake"],
            max_pending=10,
            family=None,
            approved_scope=None,
            exclude_qubits=None,
            approved_record=str(self.approved),
            approved_record_sha256=None,
            envelope_snapshot_dir=self.run_dir,
            rep_delay=None,
            max_execution_seconds=None,
            min_remaining_seconds=0.0,
            twirl=False,
            dd=False,
            seeds=1,
            pre_send_check=check,
        )
        self.choices: list[Any] = [
            SimpleNamespace(snap=SimpleNamespace(name="ibm_fake"), group=SimpleNamespace(name="g"))
        ]
        harness = self

        class Sampler:
            options = SimpleNamespace(model_dump=lambda mode: {"o": 1})

            def run(self, circuits: list[Any]) -> SimpleNamespace:
                harness.sends += 1
                return SimpleNamespace(job_id=lambda: f"job-{harness.sends}")

        def take_snapshot(service: Any, name: str, excluded: Any) -> SimpleNamespace:
            return harness.batches.pop(0)

        def envelope_drift(record: Any, owners: Any, fresh: Any, args: Any = None) -> list[str]:
            # The pre-submit refresh passes three arguments, a batch read four.
            return [] if args is None else harness.drift.pop(0)

        def consume_approval(directory: Path, started: str, marker: str = "approval-consumed.json", *rest: Any):
            (directory / marker).write_text("{}")
            harness.consumed.append(marker)
            return {"marker": marker}

        replacements: dict[str, Any] = {
            "discover_snapshots": lambda service, *a, **k: ([refresh], [], {}),
            "unchanged_since_planning": lambda *a: refresh_unchanged,
            "approved_is_envelope": lambda path: True,
            "envelope_drift": envelope_drift,
            "execution_pubs": lambda choices: [],
            "_qpy_digest": lambda circuits: "qpy",
            "choice_reselection_reasons": lambda old, new: [],
            "refresh_backend_identity": lambda record, inventory: None,
            "refresh_envelope_ceilings": lambda record, args: [],
            "approved_envelope_mismatches": lambda *a: [],
            "build_submission_plan": lambda choices, args, digest: (
                {
                    "planned_jobs": [
                        {"batch_index": 1, "batch_count": 1, "shots": 8, "options": {"o": 1}, "recovery_tags": []}
                    ],
                    "jobs": [],
                },
                [(0, "ibm_fake", "static", [])],
            ),
            "envelope_plan": lambda record, digest, jobs: {"layout": [1, 2]},
            "take_snapshot": take_snapshot,
            "snapshot_bytes": lambda fresh: self._bytes(fresh),
            "check_budget": lambda *a: None,
            "configure_sampler": lambda *a, **k: Sampler(),
            "envelope_send_refusals": lambda record, remaining: [],
            "consume_approval": consume_approval,
            "_budget": lambda service, usage: {},
            "_job_record": lambda entry, job_id: {"job_id": job_id},
            "campaign_pin": lambda args, snaps: (snaps, None),
            "select_candidates": lambda *a: "candidates",
            "select_fusion_choices": lambda sets, policy: (list(self.choices), {}),
            "_policy": lambda args: {},
        }
        for name, value in replacements.items():
            monkeypatch.setattr(live_run, name, value)
        monkeypatch.setattr(live_run.qpu_planning, "execution_contract", lambda choices, record: {})
        monkeypatch.setattr(
            live_run.qpu_planning,
            "budget_plan",
            lambda *a: {"admitted": True, "combined_ceiling_seconds": None, "reserve_seconds": 0.0, "reasons": []},
        )
        monkeypatch.setattr(live_run.qpu_planning, "shot_ceiling_violations", lambda backend, shots: [])
        monkeypatch.setattr(live_run.msq_envelope, "plan_digest", lambda view: "plan")
        self.service = SimpleNamespace(usage=lambda: {"usage_remaining_seconds": 1000.0})

    @staticmethod
    def _bytes(fresh: SimpleNamespace) -> bytes:
        return json.dumps({"calibration": fresh.calibration, "properties": {"T1": fresh.t1}}, sort_keys=True).encode()

    def submit(self) -> None:
        """submit() under main()'s re-plan loop: an EnvelopeReplan re-enters under the same unspent approval."""
        while True:
            try:
                live_run.submit(
                    self.service,
                    self.choices,
                    self.args,
                    self.record,
                    lambda: "qpy",
                    lambda: live_run.write_json(self.run_dir, self.record),
                )
                return
            except live_run.EnvelopeReplan as replan:
                live_run.note_envelope_replan(self.record, str(replan))


@pytest.mark.parametrize("refresh_unchanged", [False, True], ids=["refresh-republish", "batch-republish"])
def test_a_republish_outside_the_check_sends_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, refresh_unchanged: bool
) -> None:
    refresh = snapshot(100.0) if refresh_unchanged else snapshot(10.0)
    harness = Harness(
        tmp_path,
        monkeypatch,
        refresh=refresh,
        batches=[snapshot(10.0)],
        drift=[[]],
        check=CHECK,
        refresh_unchanged=refresh_unchanged,
    )
    with pytest.raises(live_run.LiveRunError, match="no circuit in this batch was submitted"):
        harness.submit()
    _expect(harness.sends == 0, f"{harness.sends} sends")
    _expect(not harness.consumed, f"approval consumed: {harness.consumed}")
    _expect(harness.record["state"] == "approval_required", harness.record["state"])
    checks = harness.record["pre_send_checks"]
    _expect(len(checks) == 1 and checks[0]["exit"] == 1, f"{checks}")
    on_disk = json.loads((harness.run_dir / "record.json").read_text())
    _expect(on_disk["state"] == "approval_required", "the refusal reaches the retained record")


def test_a_failing_check_after_an_internal_replan_sends_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    harness = Harness(
        tmp_path,
        monkeypatch,
        refresh=snapshot(100.0),
        batches=[snapshot(100.0), snapshot(10.0)],
        drift=[["layout moved"], []],
        check=CHECK,
        refresh_unchanged=True,
    )
    with pytest.raises(live_run.LiveRunError, match="the case check exits 1 on the send snapshot"):
        harness.submit()
    _expect(harness.sends == 0 and not harness.consumed, f"{harness.sends} sends, {harness.consumed}")
    _expect(len(harness.record["envelope"]["replan_snapshots"]) == 1, "the first pass re-planned")
    _expect([check["exit"] for check in harness.record["pre_send_checks"]] == [1], "one check, on the replanned pass")


def test_a_passing_check_sends_once_and_spends_the_approval(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    harness = Harness(
        tmp_path,
        monkeypatch,
        refresh=snapshot(80.0),
        batches=[snapshot(80.0)],
        drift=[[]],
        check=ARCHIVE_CHECK,
        refresh_unchanged=False,
    )
    harness.submit()
    _expect(harness.sends == 1, f"{harness.sends} sends")
    _expect(harness.consumed == ["approval-consumed-attempt-1.json"], f"{harness.consumed}")
    check = harness.record["pre_send_checks"][0]
    _expect(check["view"] is True, f"{check}")
    _expect(harness.record["pre_send_check_command"] == ARCHIVE_CHECK, "the record names the command it ran")
    view = harness.run_dir / "pre-send-checks" / check["entry"]
    viewed = json.loads((view / "record.json").read_text())
    _expect(
        check["exit"] == 0 and viewed["envelope"]["planning_snapshot_sha256"] == check["snapshot_sha256"], f"{check}"
    )
    _expect(
        harness.record["envelope"]["planning_snapshot_sha256"] != check["snapshot_sha256"],
        "the retained record keeps its planning snapshot; only the view names the send snapshot",
    )


def test_without_the_flag_the_send_is_unchanged(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    harness = Harness(
        tmp_path,
        monkeypatch,
        refresh=snapshot(10.0),
        batches=[snapshot(10.0)],
        drift=[[]],
        check=None,
        refresh_unchanged=False,
    )
    harness.submit()
    _expect(harness.sends == 1 and "pre_send_checks" not in harness.record, f"{harness.sends}")


def test_a_check_that_cannot_start_refuses(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    harness = Harness(
        tmp_path,
        monkeypatch,
        refresh=snapshot(100.0),
        batches=[snapshot(100.0)],
        drift=[[]],
        check="exec /nonexistent/check",
        refresh_unchanged=True,
    )
    with pytest.raises(live_run.LiveRunError):
        harness.submit()
    _expect(harness.sends == 0 and not harness.consumed, f"{harness.sends} sends")


def test_the_flag_needs_submit(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit):
        live_run.main(["--pre-send-check", "true"])
    _expect("--pre-send-check applies only with --submit or --envelope-fallback" in capsys.readouterr().err, "rule")


@pytest.mark.parametrize("status", [0, 1])
def test_a_batch_without_a_snapshot_checks_the_run_directory_itself(tmp_path: Path, status: int) -> None:
    run_dir = tmp_path / "run"
    run_dir.mkdir()
    (run_dir / "isa.qpy").write_bytes(b"qpy")
    record: dict[str, Any] = {"state": "submission_started", "submission": {"jobs": []}}
    expected = shlex.quote(str(run_dir.resolve()))
    args = argparse.Namespace(pre_send_check=f'test "$RUN" = {expected} && test -f "$RUN/isa.qpy" && exit {status}')
    writes: list[str] = []

    def checkpoint() -> None:
        live_run.write_json(run_dir, record)
        writes.append(record.get("state", ""))

    if status == 0:
        live_run.pre_send_check(args, record, run_dir, "static-1-of-1", None, checkpoint)
    else:
        with pytest.raises(live_run.LiveRunError, match="no circuit in this batch was submitted"):
            live_run.pre_send_check(args, record, run_dir, "static-1-of-1", None, checkpoint)
    check = record["pre_send_checks"][0]
    _expect(check["exit"] == status and check["view"] is False, f"{check}")
    _expect(writes[0] == "submission_started", "the record reaches disk before the check reads it")


def test_attempt_two_repeats_attempt_one_check(tmp_path: Path) -> None:
    first = tmp_path / "first"
    first.mkdir()
    (first / "record.json").write_text(json.dumps({"pre_send_check_command": "check A"}))
    _expect(live_run.fallback_check_refusal(first, "check A") is None, "the same command passes")
    _expect(live_run.fallback_check_refusal(first, None) is not None, "a dropped check refuses")
    _expect(live_run.fallback_check_refusal(first, "check B") is not None, "another command refuses")
    (first / "record.json").write_text("{}")
    _expect(live_run.fallback_check_refusal(first, None) is None, "attempt 1 without a check binds nothing")
