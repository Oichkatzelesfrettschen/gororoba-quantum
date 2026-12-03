"""Flag personal home-directory paths and agent scratch paths in text the repository tracks or a commit adds.

A path under /home/NAME/ or /Users/NAME/ names a person's machine and stays out of every commit (AGENTS.md, "Records"),
as does the Claude scratch root under /tmp/claude-UID; placeholder names that documentation and runners use (user,
runner, jovyan and the rest of PLACEHOLDERS) pass. trufflehog looks for credentials and never for paths, so this check
carries that rule.

Usage:
  "$PYTHON" ci/local_path_guard.py --tracked   tracked source text (SUFFIXES), the pull-request test
  "$PYTHON" ci/local_path_guard.py --staged    lines the index adds, for a pre-commit hook in any repository
  "$PYTHON" ci/local_path_guard.py FILE...     whole files, as pre-commit passes them
Exit 0 when nothing matches, 1 with one PATH:LINE: MATCH line per finding.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from collections.abc import Iterable, Iterator
from pathlib import Path

PLACEHOLDERS = frozenset(
    {"user", "users", "username", "runner", "jovyan", "ubuntu", "you", "me", "name", "vscode", "codespace", "root"}
    | {"admin", "ec2-user", "opc", "example", "someone", "your-user", "YOUR_USER", "USER", "USERNAME", "<user>", "NAME"}
)
PATTERN = re.compile(
    r"(?<![A-Za-z0-9_.-])(?:/home/([A-Za-z_<][A-Za-z0-9_>-]*)/|/Users/([A-Za-z0-9._<>-]+)/|/tmp/claude-[0-9]+)"
)
GREP = r"/home/[A-Za-z_<][A-Za-z0-9_>-]*/|/Users/[A-Za-z0-9._<>-]+/|/tmp/claude-[0-9]+"  # coarse git grep pass
SUFFIXES = ("*.md", "*.py", "*.sh", "*.yml", "*.yaml", "*.toml", "*.tsv")


def hits(text: str) -> Iterator[tuple[int, str]]:
    """(line number, matched text) of every personal or scratch path in text."""
    for number, line in enumerate(text.splitlines(), start=1):
        for match in PATTERN.finditer(line):
            name = match.group(1) or match.group(2)
            if name is not None and name in PLACEHOLDERS:
                continue
            yield number, match.group(0)


def git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def tracked() -> Iterator[str]:
    """PATH:LINE: MATCH for the tracked source text, through git grep (one pass over the index's files)."""
    out = subprocess.run(
        ["git", "grep", "-I", "-n", "-E", GREP, "--", *SUFFIXES],
        capture_output=True,
        text=True,
    )
    if out.returncode not in (0, 1):
        raise SystemExit(f"git grep failed: {out.stderr.strip()}")
    for row in out.stdout.splitlines():
        path, number, text = row.split(":", 2)
        for _, found in hits(text):
            yield f"{path}:{number}: {found}"


def staged() -> Iterator[str]:
    """PATH:LINE: MATCH for the lines the index adds against HEAD."""
    path = ""
    line = 0
    for row in git("diff", "--cached", "-U0", "--no-color", "--no-ext-diff").splitlines():
        if row.startswith("+++ "):
            path = row[6:] if row.startswith("+++ b/") else row[4:]
        elif row.startswith("@@"):
            line = int(row.split("+", 1)[1].split(" ", 1)[0].split(",", 1)[0])
        elif row.startswith("+"):
            for _, found in hits(row[1:]):
                yield f"{path}:{line}: {found}"
            line += 1


def files(paths: Iterable[str]) -> Iterator[str]:
    for name in paths:
        try:
            text = Path(name).read_text(encoding="utf-8")
        except UnicodeDecodeError, IsADirectoryError, FileNotFoundError:
            continue
        for number, found in hits(text):
            yield f"{name}:{number}: {found}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--tracked", action="store_true", help="scan the tracked source text")
    parser.add_argument("--staged", action="store_true", help="scan the lines the index adds")
    parser.add_argument("paths", nargs="*", help="files to scan whole")
    args = parser.parse_args(argv)
    if args.tracked:
        found = list(tracked())
    elif args.staged:
        found = list(staged())
    else:
        found = list(files(args.paths))
    for row in found:
        print(row)
    if found:
        print(
            f"local_path_guard: {len(found)} personal or scratch path(s); write paths relative to the repository or ~"
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
