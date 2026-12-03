"""Run trufflehog on the staged files, less the reviewed false positives of ci/trufflehog-exclude.txt.

trufflehog applies --exclude-paths only while it walks a directory; a file named on its command line is scanned
whatever the list says, and pre-commit names every staged file. This wrapper drops the staged paths a pattern of
ci/trufflehog-exclude.txt matches (Python regular expressions against the repository-relative path), then runs
trufflehog filesystem on the rest.

Usage (pre-commit passes the staged files): "$PYTHON" ci/precommit_trufflehog.py FILE...
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXCLUDE = ROOT / "ci" / "trufflehog-exclude.txt"
COMMAND = ["trufflehog", "filesystem", "--no-update", "--fail", "--results=verified,unverified"]


def patterns(text: str) -> list[re.Pattern[str]]:
    """The compiled patterns of an exclude file: one per non-blank line, # starting a comment line."""
    return [re.compile(line.strip()) for line in text.splitlines() if line.strip() and not line.startswith("#")]


def kept(paths: list[str], excluded: list[re.Pattern[str]]) -> list[str]:
    return [path for path in paths if not any(p.search(path) for p in excluded)]


def main(argv: list[str]) -> int:
    selected = kept(argv, patterns(EXCLUDE.read_text(encoding="utf-8")))
    if not selected:
        return 0
    return subprocess.run([*COMMAND, *selected], check=False).returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
