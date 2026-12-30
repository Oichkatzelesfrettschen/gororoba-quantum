"""The retained entry gives the matched check, and the compiler process it starts, the catalogue the proposal binds."""

import json
import pickle
from pathlib import Path
from typing import Any

import pytest
import qi_matched_zero_divisor as matched
import qi_matched_zero_divisor_retained as retained
import qi_zero_divisor_cases as cases

import qi_stack

PROPOSAL = matched.ROOT / "results/quantum_inspire/proposals/tuna17-zero-divisor-matched-response-ordered-map-cancel"


@pytest.fixture(autouse=True)
def restored(monkeypatch: Any) -> None:
    monkeypatch.setattr(matched, "CATALOGUE", matched.CATALOGUE)
    monkeypatch.setattr(matched, "_check_toolchain", matched._check_toolchain)
    monkeypatch.setattr(qi_stack, "run", qi_stack.run)


def test_the_live_comparison_starts_the_retained_entry(monkeypatch: Any) -> None:
    started: list[list[str]] = []

    def live(arguments: list[str], stdin: str | None = None) -> str:
        started.append(arguments)
        return matched.TOOLCHAIN_RECORD.read_text()

    monkeypatch.setattr(retained, "run_live", live)
    monkeypatch.setattr(qi_stack, "live", lambda *_: True)
    monkeypatch.setattr("sys.argv", ["entry", "--check-toolchain", str(PROPOSAL)])
    if retained.main() != 0:
        raise AssertionError("the retained receipt must pass")
    entry = str(Path(retained.__file__).resolve())
    if started != [["-B", "-W", "error", entry, "--emit-toolchain", str(PROPOSAL.resolve())]]:
        raise AssertionError(f"another command compiles the proposal: {started}")


def test_another_live_result_and_another_catalogue_fail(monkeypatch: Any, tmp_path: Path) -> None:
    monkeypatch.setattr(retained, "run_live", lambda *_: json.dumps({}))
    monkeypatch.setattr(qi_stack, "live", lambda *_: True)
    monkeypatch.setattr("sys.argv", ["entry", "--check-toolchain", str(PROPOSAL)])
    with pytest.raises(ValueError, match="live matched compiler differs"):
        retained.main()
    other = tmp_path / "catalogue.json"
    other.write_text("{}")
    monkeypatch.setattr(retained, "CATALOGUE", other)
    with pytest.raises(ValueError, match="retained matched-case catalogue has different bytes"):
        retained.main()


def test_the_check_and_each_compiler_worker_take_the_retained_catalogue(monkeypatch: Any) -> None:
    held: list[Path] = []

    def delegate() -> int:
        held.append(matched.CATALOGUE)
        return 0

    monkeypatch.setattr(matched, "main", delegate)
    monkeypatch.setattr("sys.argv", ["entry", "--check", str(PROPOSAL)])
    if retained.main() != 0 or held != [retained.CATALOGUE]:
        raise AssertionError(f"the check reads {held}")
    # A worker unpickles the function by name and imports the script afresh.
    worker = pickle.loads(pickle.dumps(matched._check_toolchain))  # noqa: S301 - a function of this module
    monkeypatch.setattr(matched, "CATALOGUE", cases.CATALOGUE)
    monkeypatch.setattr(retained, "check_circuit", lambda item: {"file": item[0], "read": matched.CATALOGUE})
    if worker(("a.cq", "")) != {"file": "a.cq", "read": retained.CATALOGUE}:
        raise AssertionError("a compiler worker reads the live catalogue")


def test_the_entry_writes_nothing(monkeypatch: Any, tmp_path: Path) -> None:
    monkeypatch.setattr("sys.argv", ["entry", "--write", str(tmp_path / "new")])
    with pytest.raises(SystemExit, match="Usage"):
        retained.main()
    if (tmp_path / "new").exists():
        raise AssertionError("the entry wrote a proposal")
