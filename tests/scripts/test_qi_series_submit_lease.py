"""The series gates and the campaign runners that submit to Quantum Inspire send through the submit lease.

qi_platform.submit holds this device's SUBMIT_LOCK and no account-wide lease, and qi_platform_leased.submit adds the
lease around the same submission (docs/notes/quantum_inspire/usage.md, "Submit lease"). Every test here replaces both
routes, the leased one with a recorder and the direct one with a refusal, so no test reaches the provider.
"""

from __future__ import annotations

import ast
import datetime
import json
import shutil
import sys
import time
import types
from pathlib import Path
from typing import Any

import pytest
import qi_pathion_coset_block_series as block_series
import qi_pathion_coset_block_series_leased as block_leased
import qi_pathion_coset_coin_series as coin_series
import qi_pathion_coset_coin_series_leased as coin_leased
import qi_platform
import qi_platform_leased

ROOT = Path(__file__).resolve().parents[2]
GATES = [
    pytest.param(block_leased, block_series, id="block"),
    pytest.param(coin_leased, coin_series, id="coin"),
]
# Each file reaches the service through qi_platform_leased.submit alone, with this many call sites. The pinned series
# gates and the campaign runner of the destination comparison keep their bytes for the records that bind them and are
# not in this table.
LEASED_SUBMITTERS = {
    "scripts/qi_bdsc_pauli_cases.py": 1,
    "scripts/hypercomplex_campaign.py": 1,
    "scripts/qi_pathion_coset_block_series_leased.py": 1,
    "scripts/qi_pathion_coset_coin_series_leased.py": 0,
    "scripts/qi_mcp_server.py": 1,
}
UNLEASED_ROUTES = {"qi_platform", "qi_platform_submission_deadline", "deadline_submission"}


class Routes:
    """What the leased route received and what happened around it, in order."""

    def __init__(self) -> None:
        self.sent: list[dict[str, Any]] = []
        self.events: list[str] = []


@pytest.fixture(autouse=True)
def routes(monkeypatch: pytest.MonkeyPatch) -> Routes:
    seen = Routes()

    def direct(*_: Any, **__: Any) -> dict[str, Any]:
        raise AssertionError("a series gate reached qi_platform.submit, outside the submit lease")

    def leased(
        run_dir: Path,
        backend_type_id: int,
        approval: str,
        *,
        expected_cases_sha256: str | None = None,
        execution_deadline: float | None = None,
    ) -> dict[str, Any]:
        seen.events.append("submit")
        seen.sent.append(
            {
                "run_dir": run_dir,
                "backend_type_id": backend_type_id,
                "approval": approval,
                "expected_cases_sha256": expected_cases_sha256,
                "execution_deadline": execution_deadline,
            }
        )
        (run_dir / "submission-state.json").write_text("{}\n", encoding="utf-8")
        return {"batch_job": 1, "jobs": []}

    monkeypatch.setattr(qi_platform, "submit", direct)
    monkeypatch.setattr(qi_platform_leased, "submit", leased)
    return seen


def _series(tmp_path: Path, pinned: Any, name: str) -> Path:
    """A private copy of a retained series case directory: the series lock a test takes is then its own, whatever
    other test runs beside it."""
    target = tmp_path / "cases" / name
    if not target.exists():
        shutil.copytree(pinned.CASES_ROOT / name, target)
    return target


def _runs(tmp_path: Path) -> Path:
    runs = tmp_path / "runs"
    runs.mkdir(exist_ok=True)
    return runs


def _control(tmp_path: Path, pinned: Any) -> Path:
    """A passing QX control analysis bound to the QX case digests of the series copy, as check_control reads it."""
    want = {
        batch.name: block_series.file_sha256(batch / "cases.json")
        for batch in sorted(_series(tmp_path, pinned, pinned.QX_SERIES).glob("batch-*"))
    }
    path = tmp_path / "control.json"
    path.write_text(
        json.dumps({"claim_kind": block_series.CONTROL_KIND, "batch_cases_sha256": want, "qx_control": {"pass": True}}),
        encoding="utf-8",
    )
    return path


@pytest.mark.parametrize(("module", "pinned"), GATES)
def test_an_emulator_batch_is_submitted_through_the_lease_route(
    module: Any, pinned: Any, tmp_path: Path, routes: Routes
) -> None:
    series_dir = _series(tmp_path, pinned, pinned.QX_SERIES)
    run_dir, receipt = module.submit_next(series_dir, _runs(tmp_path), "approval")
    first = json.loads((series_dir / receipt["batch"] / "cases.json").read_text(encoding="utf-8"))
    if routes.sent != [
        {
            "run_dir": run_dir,
            "backend_type_id": first["backend_type_id"],
            "approval": "approval",
            "expected_cases_sha256": block_series.file_sha256(series_dir / receipt["batch"] / "cases.json"),
            "execution_deadline": None,
        }
    ]:
        raise AssertionError(f"the batch did not go through one leased call: {routes.sent}")
    if json.loads((run_dir / "series-gate.json").read_text(encoding="utf-8")) != receipt:
        raise AssertionError("series-gate.json is not the gate receipt")


@pytest.mark.parametrize(("module", "pinned"), GATES)
def test_a_hardware_batch_waits_out_the_pause_and_then_takes_the_lease_route(
    module: Any, pinned: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, routes: Routes
) -> None:
    monkeypatch.setattr(pinned, "ROOT", tmp_path)
    pauses = iter((2, 0))
    monkeypatch.setattr(qi_platform, "hardware_pause_left", lambda client: next(pauses))
    monkeypatch.setattr(time, "sleep", lambda seconds: routes.events.append(f"sleep {seconds}"))
    run_dir, receipt = module.submit_next(
        _series(tmp_path, pinned, pinned.TUNA_SERIES),
        _runs(tmp_path),
        "approval",
        _control(tmp_path, pinned),
        client=object(),
    )
    if routes.events != ["sleep 3", "submit"]:
        raise AssertionError(f"the pause did not precede the leased submission: {routes.events}")
    manifest = _series(tmp_path, pinned, pinned.TUNA_SERIES) / "batch-00" / "cases.json"
    tuna = json.loads(manifest.read_text(encoding="utf-8"))
    if [call["run_dir"] for call in routes.sent] != [run_dir] or receipt["control"]["file"] != "control.json":
        raise AssertionError(f"{routes.sent} {receipt}")
    if routes.sent[0]["backend_type_id"] != tuna["backend_type_id"] or tuna["backend_type_id"] != 7:
        raise AssertionError(
            f"the hardware batch names backend type {routes.sent[0]['backend_type_id']}, not Tuna-17's 7"
        )


@pytest.mark.parametrize(("module", "pinned"), GATES)
def test_a_dry_call_sends_nothing_and_leaves_no_run_directory(
    module: Any, pinned: Any, tmp_path: Path, routes: Routes
) -> None:
    runs = _runs(tmp_path)
    series_dir = _series(tmp_path, pinned, pinned.QX_SERIES)
    run_dir, receipt = module.submit_next(series_dir, runs, "approval", dry=True)
    if routes.sent or run_dir.exists() or receipt["batch"] != "batch-00" or list(runs.iterdir()):
        raise AssertionError(f"a dry call left {routes.sent} {sorted(runs.iterdir())}")


@pytest.mark.parametrize("checkpoint", [False, True], ids=["before-checkpoint", "after-checkpoint"])
@pytest.mark.parametrize(("module", "pinned"), GATES)
def test_a_refused_lease_removes_the_copy_unless_the_checkpoint_exists(
    module: Any, pinned: Any, checkpoint: bool, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def refused(run_dir: Path, *_: Any, **__: Any) -> dict[str, Any]:
        if checkpoint:
            (run_dir / "submission-state.json").write_text("{}\n", encoding="utf-8")
        raise SystemExit("no submit lease: fixture")

    monkeypatch.setattr(qi_platform_leased, "submit", refused)
    runs = _runs(tmp_path)
    with pytest.raises(SystemExit, match="no submit lease"):
        module.submit_next(_series(tmp_path, pinned, pinned.QX_SERIES), runs, "approval")
    kept = list(runs.glob("*-batch-*"))
    if len(kept) != int(checkpoint):
        raise AssertionError(f"a refusal {'after' if checkpoint else 'before'} the checkpoint left {kept}")


class _Clock:
    """datetime.datetime whose now() advances one second per call, so two submissions never share a run directory."""

    ticks = 0

    @classmethod
    def now(cls, tz: datetime.tzinfo | None = None) -> datetime.datetime:
        cls.ticks += 1
        return datetime.datetime(2026, 12, 20, 0, 0, cls.ticks, tzinfo=tz)


@pytest.mark.parametrize(("module", "pinned"), GATES)
def test_a_call_that_waited_for_another_submission_does_not_submit_the_batch_again(
    module: Any, pinned: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, routes: Routes
) -> None:
    series_dir = _series(tmp_path, pinned, pinned.QX_SERIES)
    monkeypatch.setattr(pinned, "datetime", types.SimpleNamespace(datetime=_Clock, UTC=datetime.UTC))
    original = block_series.series_runs
    nested: list[BaseException | None] = []

    def interleaved(name: str, runs: Path) -> dict[str, Path]:
        snapshot = original(name, runs)
        if not nested:
            nested.append(None)
            try:
                module.submit_next(series_dir, runs, "approval")
            except SystemExit as refusal:
                nested[0] = refusal
        return snapshot

    monkeypatch.setattr(block_series, "series_runs", interleaved)
    module.submit_next(series_dir, _runs(tmp_path), "approval")
    if len(routes.sent) != 1 or len(nested) != 1:
        raise AssertionError(f"batch-00 was sent {len(routes.sent)} times; the other call ran {len(nested)} times")
    with pytest.raises(SystemExit, match="another --submit-next holds"):
        if nested[0] is not None:
            raise nested[0]


@pytest.mark.parametrize(("module", "pinned"), GATES)
def test_the_command_line_prints_the_run_directory_and_the_dry_receipt(
    module: Any, pinned: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    series_dir = _series(tmp_path, pinned, pinned.QX_SERIES)
    runs = _runs(tmp_path)
    monkeypatch.setattr(
        sys, "argv", ["series", "--submit-next", str(series_dir), "--approval", "a", "--runs", str(runs), "--dry"]
    )
    if module.main() != 0:
        raise AssertionError("a dry --submit-next exited nonzero")
    captured = capsys.readouterr()
    receipt = json.loads(captured.err)
    printed = Path(captured.out.splitlines()[-1])
    if printed.parent != runs or not printed.name.endswith(f"-{pinned.QX_SERIES}-{receipt['batch']}"):
        raise AssertionError(f"the last stdout line is not the run directory: {captured.out!r}")
    monkeypatch.setattr(sys, "argv", ["series", "--submit-next", str(series_dir), "--runs", str(runs)])
    with pytest.raises(SystemExit):
        module.main()


def test_the_sanity_exit_status_follows_the_stop_of_the_series_gate(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "argv", ["series", "--sanity", "run"])
    for stops, status in ((True, 1), (False, 0)):
        sanity, submit = (lambda _: {"stopped": True}), block_leased.submit_next
        got = block_leased.run_cli("d", sanity, submit, stop_on_sanity_flag=stops)
        if got != status or json.loads(capsys.readouterr().out) != {"stopped": True}:
            raise AssertionError(f"stop_on_sanity_flag={stops} exited {got}")


@pytest.mark.parametrize(("relative", "leased_calls"), list(LEASED_SUBMITTERS.items()))
def test_a_leased_submitter_calls_no_unleased_submit(relative: str, leased_calls: int) -> None:
    """A call site `qi_platform.submit(...)` or an import of a route that holds no lease fails the file; a stub that
    assigns or reads the name, as the offline self-tests do, is not a call."""
    tree = ast.parse((ROOT / relative).read_text(encoding="utf-8"))
    found = 0
    other_routes = UNLEASED_ROUTES - {"qi_platform"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            owner = node.func.value.id if isinstance(node.func.value, ast.Name) else ""
            attr = node.func.attr
            if attr == "submit" and owner in UNLEASED_ROUTES:
                raise AssertionError(f"{relative}:{node.lineno} calls {owner}.submit outside the submit lease")
            found += attr == "submit" and owner == "qi_platform_leased"
        if isinstance(node, ast.ImportFrom) and node.module in UNLEASED_ROUTES:
            if any(alias.name == "submit" for alias in node.names):
                raise AssertionError(f"{relative}:{node.lineno} imports a submit that holds no lease")
        if isinstance(node, ast.Import) and any(alias.name in other_routes for alias in node.names):
            raise AssertionError(f"{relative}:{node.lineno} imports a route that holds no lease")
    if found != leased_calls:
        raise AssertionError(f"{relative} has {found} qi_platform_leased.submit calls, not {leased_calls}")
