"""scripts/n21_dose_run.sh and scripts/n21_detuning_sign_run.sh run on the default Open Plan account.

A named saved account or a nonempty QISKIT_IBM_TOKEN, which QiskitRuntimeService() takes before the saved default,
exits 2 before "$PYTHON" runs; the dose runner's --submit exits 2 in every environment. The control runs each runner
in a clean environment and shows that it reaches "$PYTHON", here a stand-in that records its call and fails the plan.
Each runner takes the working directory as the repository root and writes its plan logs under docs/local/ there, so
every case runs from a temporary git root holding the gororoba_quantum/live_run.py the runners check for.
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


def _expect(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def _root(tmp_path: Path) -> Path:
    root = tmp_path / "root"
    (root / "gororoba_quantum").mkdir(parents=True)
    (root / "gororoba_quantum" / "live_run.py").write_text("")
    ident = ["-c", "user.name=guard", "-c", "user.email=guard@example.invalid"]
    for step in (["init", "-q"], [*ident, "add", "-A"], [*ident, "commit", "-q", "-m", "root"]):
        subprocess.run(["git", "-C", str(root), *step], check=True, capture_output=True)  # noqa: S603, S607
    return root


def _run(tmp_path: Path, runner: str, *args: str, **env: str) -> tuple[int, int]:
    fake = tmp_path / "python"
    fake.write_text(FAKE)
    fake.chmod(fake.stat().st_mode | stat.S_IXUSR)
    calls = tmp_path / "calls"
    calls.write_text("")
    base = {k: v for k, v in os.environ.items() if k not in ("GOROROBA_IBM_ACCOUNT", "QISKIT_IBM_TOKEN")}
    base.update(PYTHON=str(fake), STUB_CALLS=str(calls), **env)
    done = subprocess.run(  # noqa: S603
        ["sh", str(ROOT / runner), *args],  # noqa: S607
        cwd=_root(tmp_path),
        env=base,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    return done.returncode, len(calls.read_text().splitlines())


@pytest.mark.parametrize("runner", RUNNERS)  # type: ignore[untyped-decorator, unused-ignore]
@pytest.mark.parametrize(  # type: ignore[untyped-decorator, unused-ignore]
    "env", [{"GOROROBA_IBM_ACCOUNT": "x"}, {"QISKIT_IBM_TOKEN": "t"}, {"GOROROBA_IBM_ACCOUNT": " "}]
)
def test_another_account_refuses_before_python(tmp_path: Path, runner: str, env: dict[str, str]) -> None:
    code, calls = _run(tmp_path, runner, **env)
    _expect(code == 2, f"{runner} under {env} exited {code}, expected 2")
    _expect(calls == 0, f"{runner} under {env} ran PYTHON {calls} times")


def test_dose_submit_refuses_in_a_clean_environment(tmp_path: Path) -> None:
    code, calls = _run(tmp_path, RUNNERS[0], "--submit")
    _expect(code == 2, f"--submit exited {code}, expected 2")
    _expect(calls == 0, f"--submit ran PYTHON {calls} times")


@pytest.mark.parametrize("runner", RUNNERS)  # type: ignore[untyped-decorator, unused-ignore]
def test_a_clean_environment_reaches_python(tmp_path: Path, runner: str) -> None:
    code, calls = _run(tmp_path, runner)
    _expect(calls >= 1, f"{runner} never ran PYTHON in a clean environment (exit {code})")
    _expect(code not in (0, 2), f"{runner} exited {code} although the stand-in fails every plan")
    logs = sorted(p.name for p in (tmp_path / "root" / "docs" / "local").glob("n21-*-plan-*.log"))
    _expect(bool(logs), f"{runner} wrote no plan log under the temporary root")
