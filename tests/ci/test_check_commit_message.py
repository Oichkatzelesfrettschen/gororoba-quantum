"""The commit-msg hook refuses a body line over 72 columns and passes what git or an address keeps wide."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "ci" / "check_commit_message.py"
FULL = "x" * 72
WIDE = "x" * 73
CUT = "------------------------ >8 ------------------------"


def status(directory: Path, message: str | bytes, comment: str = "#") -> subprocess.CompletedProcess[str]:
    path = directory / "COMMIT_EDITMSG"
    path.write_bytes(message.encode() if isinstance(message, str) else message)
    settings = {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "core.commentChar", "GIT_CONFIG_VALUE_0": comment}
    return subprocess.run(
        [sys.executable, "-I", str(SCRIPT), str(path)],
        cwd=directory,
        env={**os.environ, **settings},
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.mark.parametrize(
    "message",
    [
        f"component: mechanism\n\n{FULL}\n",
        f"{WIDE}\n\nbody\n",
        f"\n# note\n{WIDE}\n\nbody\n",
        f"subject\n\nsee https://example.org/{WIDE}\n",
        f"subject\n\nsee HTTPS://example.org/{WIDE}\n",
        f"subject\n\nsee ssh://example.org/{WIDE} for more\n",
        f"subject\n\nbody\n\n(cherry picked from commit abc)\nFixes: {WIDE}\nReviewed-by: {WIDE}\n",
        f"subject\n\nbody\n\nSigned-Off-By: {WIDE}\nChange-Id:\t{WIDE}\nfixes:{WIDE}\n",
        f"subject\n\nbody\n//  {CUT}\n{WIDE}\n",
        f"subject\n\nbody\n# {WIDE}\n",
        f"subject\n\nbody\n# {CUT}\n{WIDE}\n",
        f"subject\n\n{FULL}   \n",
        f"subject\r\n\r\n{FULL}\r\n",
        f"Merge branch 'a'\n\n* a:\n  {WIDE}\n",
        f"amend! {WIDE}\n\n{WIDE}\n",
        f"Squashed commit of the following:\n\ncommit abc\n\n    {FULL}\n",
        "subject\n\n" + "é" * 72 + "\n",
        b"subject\n\n" + b"\xe9 " + b"x" * 70 + b"\n",
        f"subject\n\nbody\n# {CUT}\n".encode() + b"\xe9" * 90 + b"\n",
        "subject only\n",
        "",
    ],
)
def test_a_message_within_the_width_passes(tmp_path: Path, message: str | bytes) -> None:
    done = status(tmp_path, message)
    if (done.returncode, done.stderr) != (0, ""):
        raise AssertionError(done.stderr)


@pytest.mark.parametrize(
    "message",
    [
        f"subject\n\n{WIDE}\n",
        f"\n# note\nsubject\n\nbody\n{WIDE}\n",
        f"subject\n\nNote: {WIDE}\n",
        f"subject\n\n{WIDE} https://example.org\n",
        f"subject\n\nbody\n\nFixes: abc\n{WIDE}\n",
        f"subject\n\nsee Fixes: {WIDE}\n",
        f"subject\n{WIDE}\n",
        f"subject\n\nMerge {WIDE}\n",
        "subject\n\n" + "x" * 40 + "\x0b" + "x" * 40 + "\n",
        b"subject\n\n\xe9" + b"x" * 72 + b"\n",
    ],
)
def test_a_wide_body_line_is_refused(tmp_path: Path, message: str | bytes) -> None:
    done = status(tmp_path, message)
    if done.returncode != 1 or done.stderr.count("a body line has ") != 1:
        raise AssertionError((done.returncode, done.stderr))


def test_the_comment_character_of_the_repository_is_read(tmp_path: Path) -> None:
    if status(tmp_path, f"subject\n\nbody\n; {WIDE}\n; {CUT}\n{WIDE}\n", comment=";").returncode != 0:
        raise AssertionError("a comment line was read")
    if status(tmp_path, f"subject\n\nbody\n# {WIDE}\n", comment=";").returncode != 1:
        raise AssertionError("a body line was read as a comment")


def test_a_call_without_a_file_is_a_usage_error() -> None:
    done = subprocess.run([sys.executable, "-I", str(SCRIPT)], capture_output=True, text=True, check=False)
    if done.returncode != 2:
        raise AssertionError(done.returncode)


def test_the_hook_runs_at_the_commit_message_stage_alone() -> None:
    config = (ROOT / ".pre-commit-config.yaml").read_text(encoding="utf-8")
    if "\ndefault_install_hook_types: [pre-commit, commit-msg]\ndefault_stages: [pre-commit]\n" not in config:
        raise AssertionError("the hook types or the default stage changed")
    hook = config.split("- id: commit-body-width\n")[1].split("- id: ")[0]
    if "entry: python3 -I ci/check_commit_message.py\n" not in hook or "stages: [commit-msg]\n" not in hook:
        raise AssertionError(hook)
    if config.count("stages: [commit-msg]") != 1:
        raise AssertionError("another hook runs at the commit-msg stage")
