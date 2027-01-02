"""ci/runner_image_setup.sh installs the pins once for each set of pins, also when two callers start together."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest
import run_gates

ROOT = Path(__file__).resolve().parents[2]
# Each stand-in writes one line per call to $LOG. The interpreter of the pin directory is a link that resolves
# inside the container alone, as python3 -m venv writes it there.
PODMAN = """#!/bin/sh
cache=$XDG_CACHE_HOME/gororoba-quantum/runner-image
for word; do case "$word" in PYTHON=/cache/*) python=$cache/${word#PYTHON=/cache/} ;; esac; done
case "$*" in
"image exists"*) exit 0 ;;
*install_pins.sh*)
    echo "install begins" >>"$LOG"
    sleep 0.5
    mkdir -p "${python%/python}"
    ln -sf /absent/python3 "$python"
    echo "install ends" >>"$LOG"
    exit "${INSTALL_STATUS:-0}" ;;
*.part*)
    if [ -L "$python" ]; then
        : >"$python.part"
        chmod +x "$python.part"
        mv "$python.part" "$python"
    fi
    echo "setup" >>"$LOG" ;;
*) echo "command" >>"$LOG" ;;
esac
"""
SHA256SUM = """#!/bin/sh
case " $* " in *" -c "*) exit 0 ;; esac
exec "$REAL_SHA256SUM" "$@"
"""


@pytest.fixture
def environment(tmp_path: Path) -> dict[str, str]:
    real = shutil.which("sha256sum")
    if real is None or shutil.which("flock") is None:
        pytest.skip("sha256sum or flock is absent")
    tools = tmp_path / "bin"
    tools.mkdir()
    for name, text in (("podman", PODMAN), ("sha256sum", SHA256SUM), ("curl", "#!/bin/sh\nexit 1\n")):
        (tools / name).write_text(text, encoding="utf-8")
        (tools / name).chmod(0o755)
    cache = tmp_path / "cache" / "gororoba-quantum" / "runner-image"
    cache.mkdir(parents=True)
    (cache / "python-3.14.7-linux-26.04-x64.tar.gz").write_bytes(b"")
    return {
        **os.environ,
        "PATH": f"{tools}:{os.environ['PATH']}",
        "XDG_CACHE_HOME": str(tmp_path / "cache"),
        "LOG": str(tmp_path / "log"),
        "REAL_SHA256SUM": real,
    }


def start(environment: dict[str, str], name: str = "runner_image_setup.sh") -> subprocess.Popen[bytes]:
    return subprocess.Popen(["sh", str(ROOT / "ci" / name), "true"], env=environment)


def lines(environment: dict[str, str]) -> list[str]:
    return Path(environment["LOG"]).read_text(encoding="utf-8").splitlines()


def same(found: object, expected: object) -> None:
    if found != expected:
        raise AssertionError((found, expected))


def test_two_callers_that_start_together_share_one_install(environment: dict[str, str]) -> None:
    runs = [start(environment), start(environment)]
    same([run.wait(timeout=60) for run in runs], [0, 0])
    same(lines(environment), ["install begins", "install ends", "setup", "setup"])


def test_a_run_after_the_setup_installs_nothing(environment: dict[str, str]) -> None:
    same(start(environment).wait(timeout=60), 0)
    same([start(environment, "runner_image.sh").wait(timeout=60) for _ in range(2)], [0, 0])
    same(lines(environment), ["install begins", "install ends", "setup", "command", "command"])


def test_a_run_without_the_setup_installs_each_time(environment: dict[str, str]) -> None:
    same([start(environment, "runner_image.sh").wait(timeout=60) for _ in range(2)], [0, 0])
    same(lines(environment), ["install begins", "install ends", "command"] * 2)


def test_a_failed_install_is_tried_again(environment: dict[str, str]) -> None:
    same(start({**environment, "INSTALL_STATUS": "3"}).wait(timeout=60), 3)
    same(start(environment).wait(timeout=60), 0)
    same(lines(environment), ["install begins", "install ends", "install begins", "install ends", "setup"])


@pytest.mark.parametrize("image", [True, False])
def test_the_gate_runner_sets_up_before_an_image_gate(image: bool, tmp_path: Path) -> None:
    (tmp_path / "ci").mkdir()
    (tmp_path / "ci" / "runner_image_setup.sh").write_text('echo setup >>"$LOG"\n', encoding="utf-8")
    (tmp_path / "ci" / "runner_image.sh").write_text('echo gate >>"$LOG"\n', encoding="utf-8")
    command = "sh ci/runner_image.sh" if image else 'echo gate >>"$LOG"'
    gates = [{"name": name, "cwd": ".", "cmd": command, "seconds": 1.0} for name in ("a", "b")]
    environment = {**os.environ, "LOG": str(tmp_path / "log")}
    same([status for _, status, _, _ in run_gates.run_all(gates, environment, tmp_path)], [0, 0])
    same(lines(environment), ["setup"] * image + ["gate", "gate"])
