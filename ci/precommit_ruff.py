"""Run the pinned ruff on the staged Python files as the lint lane of CI does, as a pre-commit hook.

The lint lane (`sh ci/pr_checks.sh lint`) runs `ruff check` and `ruff format --check --target-version py313` over
`$code_dirs` and `$checked_files`: the code directories whole, plus the files and directories under docs/ and results/
that a gate or ledger binds. Every Python file passes `ruff check --select $bug_rules`. This hook reads the three
variables from ci/pr_checks.sh, so it follows the lane without a second list.

Usage (pre-commit passes the staged files): "$PYTHON" ci/precommit_ruff.py FILE...
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSIGN = re.compile(r'^\s*(code_dirs|checked_files)="([^"]*)"', re.MULTILINE)
BUG_RULES = re.compile(r'^\s*bug_rules="([A-Z0-9,]+)"', re.MULTILINE)


def lint_set(text: str) -> list[str]:
    """Every path the lint lane names, from the code_dirs and checked_files assignments of ci/pr_checks.sh."""
    entries: list[str] = []
    for _, value in ASSIGN.findall(text):
        entries += [token for token in value.split() if not token.startswith("$")]
    return entries


def covered(path: str, entries: list[str]) -> bool:
    return any(path == entry or path.startswith(entry.rstrip("/") + "/") for entry in entries)


def main(argv: list[str]) -> int:
    text = (ROOT / "ci" / "pr_checks.sh").read_text(encoding="utf-8")
    if not re.search(r'^\s*code_dirs="', text, re.MULTILINE):
        print(
            "precommit_ruff: ci/pr_checks.sh holds no code_dirs assignment; the lint set cannot be read",
            file=sys.stderr,
        )
        return 2
    rules = BUG_RULES.search(text)
    if rules is None:
        print("precommit_ruff: ci/pr_checks.sh holds no bug_rules assignment", file=sys.stderr)
        return 2
    if not argv:
        return 0
    tool = [sys.executable, str(ROOT / "ci" / "pinned_tool.py"), "ruff"]
    status = subprocess.run([*tool, "check", "--force-exclude", "--select", rules[1], *argv], check=False).returncode
    entries = lint_set(text)
    selected = [path for path in argv if covered(path, entries)]
    if not selected:
        return 1 if status else 0
    status |= subprocess.run([*tool, "check", "--force-exclude", *selected], check=False).returncode
    status |= subprocess.run(
        [*tool, "format", "--check", "--force-exclude", "--target-version", "py313", *selected], check=False
    ).returncode
    return 1 if status else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
