"""Flag personal home-directory paths and agent scratch paths in text the repository tracks or a commit adds.

A path under /home/NAME/ or /Users/NAME/ names a person's machine and stays out of every commit (AGENTS.md, "Records"),
as does the Claude scratch root under /tmp/claude-UID; placeholder names that documentation and runners use (user,
runner, jovyan and the rest of PLACEHOLDERS) pass, and so does a home segment in the path of an http or https address,
which names a directory of a public server. trufflehog looks for credentials and never for paths, so this check
carries that rule.

Usage:
  "$PYTHON" ci/local_path_guard.py --tracked   tracked source text (SUFFIXES), the pull-request test
  "$PYTHON" ci/local_path_guard.py --staged    lines the index adds, for a pre-commit hook in any repository
  "$PYTHON" ci/local_path_guard.py FILE...     whole files, as pre-commit passes them
--staged asks git for the changed files alone and reads the stored bytes itself. Git renders no patch, so no diff
driver, attribute or submodule diff of the repository runs or changes what is read. A line counts as added when neither
the same file at HEAD nor a file the commit deletes holds it. --staged and FILE leave out a file whose first 8000 bytes
hold a NUL, git's own rule for a binary file.
Exit 0 when nothing matches, 1 with one PATH:LINE: MATCH line per finding.
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from collections import Counter
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import IO

PLACEHOLDERS = frozenset(
    {"user", "users", "username", "runner", "jovyan", "ubuntu", "you", "me", "name", "vscode", "codespace", "root"}
    | {"admin", "ec2-user", "opc", "example", "someone", "your-user", "YOUR_USER", "USER", "USERNAME", "<user>", "NAME"}
)
PATTERN = re.compile(r"/home/([A-Za-z_<][A-Za-z0-9._>-]*)/|/Users/([A-Za-z0-9._<>-]+)/|/tmp/claude-[0-9]+")
GREP = r"/home/[A-Za-z_<][A-Za-z0-9._>-]*/|/Users/[A-Za-z0-9._<>-]+/|/tmp/claude-[0-9]+"  # coarse git grep pass
# An http or https address on a dotted host name, and its path, where a home segment names a server's directory. It
# fails closed: the path ends at a space, a quote, a bracket, a backslash, a list separator, a colon, a query or a
# fragment, and a user name before the host, a numeric host, a bare host and a host of LOCAL_DOMAINS give no address.
ADDRESS = re.compile(
    r"(?i)(?<![\w+./-])https?://(?:[a-z0-9-]+\.)+([a-z][a-z0-9-]*)(?::[0-9]+)?(/[^\s\"'`<>()\[\]{}|\\,;:?#]*)"
)
LOCAL_DOMAINS = frozenset({"localhost", "localdomain", "local", "internal", "intranet", "lan", "home", "corp"})
SUFFIXES = ("*.md", "*.py", "*.sh", "*.yml", "*.yaml", "*.toml", "*.tsv")
HEAD_BYTES = 8000  # how far git looks for a NUL before it calls a file binary
GIT = ("git", "-c", "core.fsmonitor=false")  # git starts the command this setting names when it reads the index
CHANGES = ("diff-index", "--cached", "--raw", "-z", "--no-abbrev", "--no-renames", "--no-relative")
TRACKED = ("grep", "-a", "-n", "-z", "-E", "--full-name", "--no-color", "--no-textconv", "--no-recurse-submodules")
GREP_ROW = re.compile(rb"([^\0]+)\0(\d+)[:\0]([^\n]*)\n")
FILE_MODES = ("100644", "100755", "120000")  # a link's blob is its target; a submodule and an absent side have no blob


def address_paths(line: str) -> Iterator[tuple[int, int]]:
    """The span of the path of each web address in a line, in order."""
    for found in ADDRESS.finditer(line):
        if found.group(1).lower() not in LOCAL_DOMAINS:
            yield found.span(2)


def hits(text: str) -> Iterator[tuple[int, str]]:
    """(line number, matched text) of every personal or scratch path in text, home segments of web addresses aside."""
    for number, line in enumerate(text.split("\n"), start=1):
        paths = address_paths(line)
        path: tuple[int, int] | None = (0, 0)
        for match in PATTERN.finditer(line):
            name = match.group(1) or match.group(2)
            if name is not None:
                if name in PLACEHOLDERS:
                    continue
                while path is not None and path[1] < match.end():
                    path = next(paths, None)
                if path is not None and path[0] <= match.start():
                    continue
            yield number, match.group(0)


def environment() -> dict[str, str]:
    """Without replacement objects, which show other bytes than the commit gets, and without a fetch of missing ones."""
    return {**os.environ, "GIT_NO_REPLACE_OBJECTS": "1", "GIT_NO_LAZY_FETCH": "1"}


def git(*args: str, accept: tuple[int, ...] = (0,)) -> bytes:
    out = subprocess.run([*GIT, *args], stdin=subprocess.DEVNULL, capture_output=True, env=environment())
    if out.returncode not in accept:
        raise SystemExit(f"git {args[0]} failed: {out.stderr.decode('utf-8', 'replace').strip()}")
    return out.stdout


def shown(path: bytes) -> str:
    """The path on one line: bytes that are no UTF-8, and names with control characters, are escaped."""
    name = path.decode("utf-8", "backslashreplace")
    return name if name.isprintable() else name.encode("unicode_escape").decode()


def tracked() -> Iterator[str]:
    """PATH:LINE: MATCH for the tracked source text, through git grep (one pass over the index's files)."""
    for path, number, text in GREP_ROW.findall(
        git(*TRACKED, GREP, "--", *(f":(top){s}" for s in SUFFIXES), accept=(0, 1))
    ):
        for _, found in hits(text.decode("utf-8", "replace")):
            yield f"{shown(path)}:{int(number)}: {found}"


def text_of(blob: str, ask: IO[bytes], answer: IO[bytes]) -> str | None:
    """The text of a blob from a running git cat-file --batch: "" for a binary one, None for one that is not there."""
    ask.write(blob.encode() + b"\n")
    ask.flush()
    header = answer.readline().split()
    if header[1:] == [b"missing"]:
        return None
    if len(header) != 3:
        raise SystemExit(f"git cat-file gave no content for {blob}")
    size = int(header[2])
    data = answer.read(min(size, HEAD_BYTES))
    left = size - len(data)
    if binary := b"\0" in data:
        while left and (chunk := answer.read(min(left, 1 << 20))):
            left -= len(chunk)
    else:
        data += answer.read(left)
        left = size - len(data)
    if left or answer.read(1) != b"\n":
        raise SystemExit(f"git cat-file ended inside {blob}")
    return "" if binary else data.decode("utf-8", "surrogateescape")


def staged() -> Iterator[str]:
    """PATH:LINE: MATCH for the lines the index adds against HEAD."""
    head = git("rev-parse", "--verify", "--quiet", "HEAD", accept=(0, 1)) or git("hash-object", "-t", "tree", "--stdin")
    fields = git(*CHANGES, head.decode().strip(), "--").split(b"\0")[:-1]
    added: list[tuple[bytes, int, str, str]] = []
    deleted: list[str] = []
    batch = [*GIT, "cat-file", "--batch"]
    with subprocess.Popen(batch, stdin=subprocess.PIPE, stdout=subprocess.PIPE, env=environment()) as blobs:
        if blobs.stdin is None or blobs.stdout is None:
            raise RuntimeError("git cat-file gave no pipes")
        for row, path in zip(fields[::2], fields[1::2], strict=True):
            old_mode, new_mode, old, new, status = row.decode().removeprefix(":").split(" ")
            if new_mode not in FILE_MODES:
                # An unmerged file has no mode either; git refuses to commit it, and HEAD's version is not deleted.
                deleted += [old] if old_mode in FILE_MODES and status != "U" else []
                continue
            text = text_of(new, blobs.stdin, blobs.stdout)
            if text is None:  # git commits a missing blob only where a partial clone's remote already holds it
                print(f"local_path_guard: {shown(path)}: not read, its content is not in this clone", file=sys.stderr)
                continue
            if not (found := list(hits(text))):
                continue
            lines = text.split("\n")
            before = text_of(old, blobs.stdin, blobs.stdout) if old_mode in FILE_MODES else ""
            if before is None:
                print(f"local_path_guard: {shown(path)}: HEAD's version is not in this clone", file=sys.stderr)
            added += unmatched(((path, n, match, lines[n - 1]) for n, match in found), [before])
        if added:
            added = unmatched(added, [text_of(blob, blobs.stdin, blobs.stdout) for blob in deleted])
    for path, number, match, _ in added:
        yield f"{shown(path)}:{number}: {match}"


def unmatched(
    rows: Iterable[tuple[bytes, int, str, str]], texts: Iterable[str | None]
) -> list[tuple[bytes, int, str, str]]:
    """The rows whose line stands in none of the texts; each line of a text accounts for one line of the rows."""
    known = Counter(line for text in texts if text for line in text.split("\n"))
    seen: Counter[str] = Counter()
    last: tuple[bytes, int] | None = None
    left = []
    for row in rows:
        path, number, _, line = row
        if (path, number) != last:  # a line with two matches counts once
            seen[line] += 1
            last = (path, number)
        if seen[line] > known[line]:
            left.append(row)
    return left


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
        print(row.encode("utf-8", "backslashreplace").decode())
    if found:
        print(
            f"local_path_guard: {len(found)} personal or scratch path(s); write paths relative to the repository or ~"
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
