"""Refuse a commit message whose body holds a line over 72 columns.

Usage: check_commit_message.py FILE

FILE is the message git hands a commit-msg hook, before git's own cleanup. Comment lines leave by `git stripspace`,
which reads the comment character of the repository, and the text from the scissors line on is the diff of
`commit -v`. A message given by -m or -F keeps its comment lines in the commit, and this check passes over them. A
column is one code point. The subject is not read. These lines pass at any width: one that holds an http or https
address, one that begins with a key of TRAILER, and the body of a merge or `amend!` message, where git writes the
subjects of other commits.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

WIDTH = 72
ADDRESS = re.compile(r"\bhttps?://\S", re.IGNORECASE)
TRAILER = re.compile(r"(?:Closes|Fixes|Refs|Reverts|Link|[A-Z][A-Za-z-]*-by): ")
SCISSORS = re.compile(rb"^\S+ -{24} >8 -{24}\r?$", re.MULTILINE)
QUOTES_SUBJECTS = ("Merge ", "amend! ")


def wide_lines(message: bytes) -> list[str]:
    """Each body line over WIDTH columns, less the lines that may stay wide."""
    cut = SCISSORS.search(message)
    kept = subprocess.run(
        ["git", "stripspace", "--strip-comments"],
        input=message[: cut.start()] if cut else message,
        capture_output=True,
        check=True,
    ).stdout
    subject, *body = kept.decode("utf-8", errors="replace").split("\n")
    if subject.startswith(QUOTES_SUBJECTS):
        return []
    return [line for line in body if len(line) > WIDTH and not ADDRESS.search(line) and not TRAILER.match(line)]


def main(arguments: list[str]) -> int:
    if len(arguments) != 1:
        print("usage: check_commit_message.py FILE", file=sys.stderr)
        return 2
    found = wide_lines(Path(arguments[0]).read_bytes())
    for line in found:
        print(f"a body line has {len(line)} columns, {WIDTH} at most: {line[:60]}...", file=sys.stderr)
    return 1 if found else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
