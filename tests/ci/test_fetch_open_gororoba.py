"""Contract for ci/fetch_open_gororoba.sh: it checks out the commit ci/open_gororoba.fetch-pin names.

Each test copies the script beside its own pin files into tmp_path and fetches from a two-commit repository built
there, so no test reaches a network or another repository. open_gororoba.pin names the first commit, which separates
a read of that file from a read of the fetch pin.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "ci/fetch_open_gororoba.sh"
IDENTITY = ["-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false"]


def git(directory: Path, *arguments: str) -> str:
    return subprocess.run(
        ["git", "-C", str(directory), "-c", "core.fsmonitor=false", *IDENTITY, *arguments],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()


def world(tmp_path: Path) -> tuple[Path, Path, str]:
    """The script with its two pin files, the source repository and the source HEAD."""
    ci = tmp_path / "ci"
    ci.mkdir()
    shutil.copyfile(SCRIPT, ci / "fetch_open_gororoba.sh")
    source = tmp_path / "source"
    (source / "data").mkdir(parents=True)
    git(source, "init", "-q")
    heads = []
    for text in ("first\n", "second\n"):
        (source / "data/record.txt").write_text(text, encoding="utf-8")
        git(source, "add", ".")
        git(source, "commit", "-q", "-m", "fixture")
        heads.append(git(source, "rev-parse", "HEAD"))
    (ci / "open_gororoba.pin").write_text(heads[0] + "\n", encoding="utf-8")
    (ci / "open_gororoba.fetch-pin").write_text(heads[1] + "\n", encoding="utf-8")
    # The script sleeps between fetch attempts; a no-op sleep keeps the failing case short.
    (tmp_path / "bin").mkdir()
    (tmp_path / "bin/sleep").write_text("#!/bin/sh\n", encoding="utf-8")
    (tmp_path / "bin/sleep").chmod(0o755)
    return ci / "fetch_open_gororoba.sh", source, heads[1]


def fetch(tmp_path: Path, script: Path, source: Path) -> subprocess.CompletedProcess[str]:
    environment = {
        "PATH": f"{tmp_path / 'bin'}:/usr/bin:/bin:/usr/local/bin",
        "OPEN_GOROROBA_URL": str(source),
        "HOME": str(tmp_path),
        "GIT_CONFIG_NOSYSTEM": "1",
    }
    return subprocess.run(
        ["sh", str(script), str(tmp_path / "dest"), "data"],
        capture_output=True,
        text=True,
        check=False,
        env=environment,
    )


def test_the_checkout_is_the_fetch_pin_commit(tmp_path: Path) -> None:
    script, source, pinned = world(tmp_path)
    result = fetch(tmp_path, script, source)
    if result.returncode != 0:
        raise AssertionError(result.stderr)
    head = git(tmp_path / "dest", "rev-parse", "HEAD")
    if head != pinned:
        raise AssertionError((head, pinned))


def test_a_fetch_pin_that_names_an_absent_commit_fails(tmp_path: Path) -> None:
    script, source, _pinned = world(tmp_path)
    (script.parent / "open_gororoba.fetch-pin").write_text("1" * 40 + "\n", encoding="utf-8")
    result = fetch(tmp_path, script, source)
    # Status 2 is the script's refusal of a malformed pin; an absent commit fails in git instead.
    if result.returncode in {0, 2} or "1" * 40 not in result.stderr:
        raise AssertionError((result.returncode, result.stderr))


def test_the_committed_fetch_pin_is_one_full_commit_id() -> None:
    text = (SCRIPT.parent / "open_gororoba.fetch-pin").read_text(encoding="ascii")
    if len(text) != 41 or text[-1] != "\n" or set(text[:-1]) - set("0123456789abcdef"):
        raise AssertionError(text)
