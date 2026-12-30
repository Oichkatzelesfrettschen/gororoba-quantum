"""The retained entry gives the matched check, and the compiler process it starts, the catalogue the proposal binds."""

import json
from pathlib import Path
from typing import Any

import pytest
import qi_matched_zero_divisor as matched
import qi_matched_zero_divisor_retained as retained

import qi_stack


@pytest.fixture(autouse=True)
def restored(monkeypatch: Any) -> None:
    monkeypatch.setattr(matched, "CATALOGUE", matched.CATALOGUE)
    monkeypatch.setattr(qi_stack, "run", qi_stack.run)


def test_the_live_comparison_starts_the_retained_entry(monkeypatch: Any) -> None:
    started: list[list[str]] = []

    def live(arguments: list[str], stdin: str | None = None) -> str:
        started.append(arguments)
        return matched.TOOLCHAIN_RECORD.read_text()

    monkeypatch.setattr(retained, "run_live", live)
    monkeypatch.setattr(qi_stack, "live", lambda *_: True)
    monkeypatch.setattr("sys.argv", ["entry", "--check-toolchain", str(matched.PROPOSAL)])
    if retained.main() != 0:
        raise AssertionError("the retained receipt must pass")
    entry = str(Path(retained.__file__).resolve())
    if started != [["-B", "-W", "error", entry, "--emit-toolchain", str(matched.PROPOSAL.resolve())]]:
        raise AssertionError(f"another command compiles the proposal: {started}")


def test_another_live_result_and_another_catalogue_fail(monkeypatch: Any, tmp_path: Path) -> None:
    monkeypatch.setattr(retained, "run_live", lambda *_: json.dumps({}))
    monkeypatch.setattr(qi_stack, "live", lambda *_: True)
    monkeypatch.setattr("sys.argv", ["entry", "--check-toolchain", str(matched.PROPOSAL)])
    with pytest.raises(ValueError, match="live matched compiler differs"):
        retained.main()
    other = tmp_path / "catalogue.json"
    other.write_text("{}")
    monkeypatch.setattr(retained, "CATALOGUE", other)
    with pytest.raises(ValueError, match="retained matched-case catalogue has different bytes"):
        retained.main()


def test_the_entry_writes_nothing(monkeypatch: Any, tmp_path: Path) -> None:
    monkeypatch.setattr("sys.argv", ["entry", "--write", str(tmp_path / "new")])
    with pytest.raises(SystemExit, match="Usage"):
        retained.main()
    if (tmp_path / "new").exists():
        raise AssertionError("the entry wrote a proposal")
