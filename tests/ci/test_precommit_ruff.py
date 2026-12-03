"""Contract of ci/precommit_ruff.py: the hook's file set is the lint lane's."""

from __future__ import annotations

from pathlib import Path

import precommit_ruff
import pytest

ROOT = Path(__file__).resolve().parents[2]


def _expect(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def test_lint_set_reads_code_dirs_and_checked_files() -> None:
    text = 'code_dirs="ci tests"\n\tchecked_files="docs/a.py results/b"\n\tchecked_files="$checked_files docs/c.py"\n'
    entries = precommit_ruff.lint_set(text)
    _expect(entries == ["ci", "tests", "docs/a.py", "results/b", "docs/c.py"], f"wrong entries: {entries}")
    _expect(precommit_ruff.covered("results/b/x.py", entries), "a file inside a listed directory is outside the set")
    _expect(not precommit_ruff.covered("docs/other.py", entries), "an unlisted docs/ file is inside the set")


def test_the_real_lint_set_holds_the_code_dirs_and_a_listed_docs_script() -> None:
    entries = precommit_ruff.lint_set((ROOT / "ci" / "pr_checks.sh").read_text(encoding="utf-8"))
    _expect(
        {"ci", "tests", "gororoba_quantum", "scripts", "kaggle_kernel"} <= set(entries), "a code directory is missing"
    )
    _expect(
        precommit_ruff.covered("docs/evidence/pathion-kernel-map/bit4-idle-phase/fez_forward_scan.py", entries),
        "a docs/ script the lint lane lists is outside the hook's set",
    )


def test_a_lint_lane_without_code_dirs_fails_the_hook(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    (tmp_path / "ci").mkdir()
    (tmp_path / "ci" / "pr_checks.sh").write_text('checked_files="docs/a.py"\n', encoding="utf-8")
    monkeypatch.setattr(precommit_ruff, "ROOT", tmp_path)
    _expect(precommit_ruff.main(["ci/x.py"]) == 2, "an unreadable lint set passed the hook")
