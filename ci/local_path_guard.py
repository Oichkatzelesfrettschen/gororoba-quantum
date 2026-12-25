"""Flag personal home-directory paths and agent scratch paths in text the repository tracks or a commit adds.

A path under /home/NAME/ or /Users/NAME/ names a person's machine and stays out of every commit (AGENTS.md, "Records"),
as does the Claude scratch root under /tmp/claude-UID; placeholder names that documentation and runners use (user,
runner, jovyan and the rest of PLACEHOLDERS) pass. trufflehog looks for credentials and never for paths, so this check
carries that rule.

Usage:
  "$PYTHON" ci/local_path_guard.py --tracked   tracked source text (SUFFIXES), the pull-request test
  "$PYTHON" ci/local_path_guard.py --staged    lines the index adds, for a pre-commit hook in any repository
  "$PYTHON" ci/local_path_guard.py FILE...     whole files, as pre-commit passes them
A file counts as binary when its first 8000 bytes hold a NUL, git's own rule, and is left out; an attribute that calls a
text file binary, and a text converter that the repository configures, change nothing.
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
PATTERN = re.compile(r"/home/([A-Za-z_<][A-Za-z0-9._>-]*)/|/Users/([A-Za-z0-9._<>-]+)/|/tmp/claude-[0-9]+")
GREP = r"/home/[A-Za-z_<][A-Za-z0-9._>-]*/|/Users/[A-Za-z0-9._<>-]+/|/tmp/claude-[0-9]+"  # coarse git grep pass
SUFFIXES = ("*.md", "*.py", "*.sh", "*.yml", "*.yaml", "*.toml", "*.tsv")
HEAD_BYTES = 8000  # how far git looks for a NUL before it calls a file binary
# Each option overrides a setting by which a repository could run a command here or change the rows read below.
SETTINGS = ("-c", "core.fsmonitor=false", "-c", "core.quotePath=false")
STAGED = (
    "diff",
    "--cached",
    "-U0",
    "-M",
    "-O/dev/null",
    "--no-color",
    "--no-ext-diff",
    "--no-textconv",
    "--no-relative",
)
PREFIXES = ("--src-prefix=a/", "--dst-prefix=b/")
HUNK = re.compile(r"@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


def hits(text: str) -> Iterator[tuple[int, str]]:
    """(line number, matched text) of every personal or scratch path in text."""
    for number, line in enumerate(text.splitlines(), start=1):
        for match in PATTERN.finditer(line):
            name = match.group(1) or match.group(2)
            if name is not None and name in PLACEHOLDERS:
                continue
            yield number, match.group(0)


def git(*args: str) -> str:
    """The output of git, without text mode, which would turn a carriage return inside a line into a new line."""
    out = subprocess.run(["git", *SETTINGS, *args], check=True, capture_output=True).stdout
    return out.decode("utf-8", "surrogateescape")  # a file name in another encoding goes back to git unchanged


def tracked() -> Iterator[str]:
    """PATH:LINE: MATCH for the tracked source text, through git grep (one pass over the index's files)."""
    out = subprocess.run(["git", *SETTINGS, "grep", "-a", "-n", "-E", GREP, "--", *SUFFIXES], capture_output=True)
    if out.returncode not in (0, 1):
        raise SystemExit(f"git grep failed: {out.stderr.decode('utf-8', 'replace').strip()}")
    for row in out.stdout.decode("utf-8", "replace").split("\n")[:-1]:
        path, number, text = row.split(":", 2)
        for _, found in hits(text):
            yield f"{path}:{number}: {found}"


def added(diff: str) -> Iterator[tuple[str, int, str]]:
    """(path, line number, text) of each added line; the hunk header's counts tell an added "++ x" from a header."""
    path = ""
    line = old = new = 0
    for row in diff.split("\n"):
        if old or new:
            mark = row[:1]
            if mark == "+":
                yield path, line, row[1:]
            old -= mark in ("-", " ", "")
            new -= mark in ("+", " ", "")
            line += mark in ("+", " ", "")
        elif row.startswith("+++ "):
            path = row[4:].rstrip("\t").replace("b/", "", 1)
        elif match := HUNK.match(row):
            old, line, new = int(match[1] or 1), int(match[2]), int(match[3] or 1)


def staged_as_text(path: str) -> bool:
    """Whether the staged file holds text by git's own rule, whatever its attributes say."""
    with subprocess.Popen(["git", *SETTINGS, "cat-file", "blob", f":0:{path}"], stdout=subprocess.PIPE) as blob:
        if blob.stdout is None:
            raise RuntimeError("git cat-file gave no output pipe")
        return b"\0" not in blob.stdout.read(HEAD_BYTES)


def staged() -> Iterator[str]:
    """PATH:LINE: MATCH for the lines the index adds against HEAD."""
    diffs = [git(*STAGED, *PREFIXES)]
    counts = git(*STAGED, *PREFIXES, "--numstat", "-z", "--no-renames", "--diff-filter=d").split("\0")
    called_binary = [row.split("\t", 2)[2] for row in counts if row.startswith("-\t-\t")]
    if text := [f":(top,literal){path}" for path in called_binary if staged_as_text(path)]:
        diffs.append(git(*STAGED, *PREFIXES, "--text", "--no-renames", "--", *text))
    rows = [
        f"{path}:{line}: {found}" for diff in diffs for path, line, content in added(diff) for _, found in hits(content)
    ]
    yield from dict.fromkeys(rows)  # a file that turns into a link can stand in both diffs


def files(paths: Iterable[str]) -> Iterator[str]:
    for name in paths:
        try:
            data = Path(name).read_bytes()
        except IsADirectoryError, FileNotFoundError:
            continue
        if b"\0" in data[:HEAD_BYTES]:
            continue
        for number, found in hits(data.decode("utf-8", "replace")):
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
        print(row.encode("utf-8", "replace").decode())
    if found:
        print(
            f"local_path_guard: {len(found)} personal or scratch path(s); write paths relative to the repository or ~"
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
