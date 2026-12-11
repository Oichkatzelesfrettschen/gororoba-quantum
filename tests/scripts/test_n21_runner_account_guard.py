"""scripts/n21_dose_run.sh and scripts/n21_detuning_sign_run.sh run on the default Open Plan account.

A named saved account or a nonempty QISKIT_IBM_TOKEN, which QiskitRuntimeService() takes before the saved default,
exits 2 with the account refusal before "$PYTHON" runs; the dose runner's --submit exits 2 with the approval refusal
in every environment. The control runs each runner in a clean environment and shows that it reaches "$PYTHON", here a
stand-in that records its call and fails the plan. Each runner takes the working directory as the repository root and
writes its plan logs under docs/local/ there, so every case runs from a temporary git root holding the
gororoba_quantum/live_run.py the runners check for. Git runs with the caller's GIT_* variables removed and with the
system and global configuration off, so neither the fixture nor a runner reaches another repository or a host hook.
"""

from __future__ import annotations

import os
import stat
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
RUNNERS = ("scripts/n21_dose_run.sh", "scripts/n21_detuning_sign_run.sh")
FAKE = '#!/bin/sh\necho "$*" >> "$STUB_CALLS"\nexit 1\n'
ACCOUNT_REFUSAL = "selects an account other than the saved default; nothing sent"
SUBMIT_REFUSAL = "a submission needs a new approval; nothing sent"


def _expect(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def _environment(**extra: str) -> dict[str, str]:
    drop = ("GOROROBA_IBM_ACCOUNT", "QISKIT_IBM_TOKEN")
    env = {k: v for k, v in os.environ.items() if k not in drop and not k.startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, **extra)
    return env


def _root(tmp_path: Path) -> Path:
    root = tmp_path / "root"
    (root / "gororoba_quantum").mkdir(parents=True)
    (root / "gororoba_quantum" / "live_run.py").write_text("")
    ident = ["-c", "user.name=guard", "-c", "user.email=guard@example.invalid", "-c", "commit.gpgSign=false"]
    for step in (["init", "-q"], ["add", "-A"], ["commit", "-q", "--no-verify", "-m", "root"]):
        subprocess.run(  # noqa: S603
            ["git", "-C", str(root), *ident, *step],  # noqa: S607
            env=_environment(),
            check=True,
            capture_output=True,
            timeout=30,
        )
    return root


def _run(tmp_path: Path, runner: str, *args: str, **env: str) -> tuple[int, int, str]:
    fake = tmp_path / "python"
    fake.write_text(FAKE)
    fake.chmod(fake.stat().st_mode | stat.S_IXUSR)
    calls = tmp_path / "calls"
    calls.write_text("")
    done = subprocess.run(  # noqa: S603
        ["sh", str(ROOT / runner), *args],  # noqa: S607
        cwd=_root(tmp_path),
        env=_environment(PYTHON=str(fake), STUB_CALLS=str(calls), **env),
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    return done.returncode, len(calls.read_text().splitlines()), done.stderr


def _logs(tmp_path: Path) -> Path:
    return tmp_path / "root" / "docs" / "local"


@pytest.mark.parametrize("runner", RUNNERS)  # type: ignore[untyped-decorator, unused-ignore]
@pytest.mark.parametrize(  # type: ignore[untyped-decorator, unused-ignore]
    "env", [{"GOROROBA_IBM_ACCOUNT": "x"}, {"QISKIT_IBM_TOKEN": "t"}, {"GOROROBA_IBM_ACCOUNT": " "}]
)
def test_another_account_refuses_before_python(tmp_path: Path, runner: str, env: dict[str, str]) -> None:
    code, calls, err = _run(tmp_path, runner, **env)
    _expect(code == 2, f"{runner} under {env} exited {code}, expected 2")
    _expect(ACCOUNT_REFUSAL in err, f"{runner} under {env} refused for another reason: {err.strip()}")
    _expect(calls == 0, f"{runner} under {env} ran PYTHON {calls} times")
    _expect(not _logs(tmp_path).exists(), f"{runner} under {env} created docs/local before refusing")


def test_dose_submit_refuses_in_a_clean_environment(tmp_path: Path) -> None:
    code, calls, err = _run(tmp_path, RUNNERS[0], "--submit")
    _expect(code == 2, f"--submit exited {code}, expected 2")
    _expect(SUBMIT_REFUSAL in err, f"--submit refused for another reason: {err.strip()}")
    _expect(calls == 0, f"--submit ran PYTHON {calls} times")
    _expect(not _logs(tmp_path).exists(), "--submit created docs/local before refusing")


@pytest.mark.parametrize("runner", RUNNERS)  # type: ignore[untyped-decorator, unused-ignore]
def test_a_clean_environment_reaches_python(tmp_path: Path, runner: str) -> None:
    code, calls, _ = _run(tmp_path, runner)
    _expect(calls >= 1, f"{runner} never ran PYTHON in a clean environment (exit {code})")
    _expect(code not in (0, 2), f"{runner} exited {code} although the stand-in fails every plan")
    logs = sorted(p.name for p in _logs(tmp_path).glob("n21-*-plan-*.log"))
    _expect(bool(logs), f"{runner} wrote no plan log under the temporary root")
