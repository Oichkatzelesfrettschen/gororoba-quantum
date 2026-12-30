"""scripts/approved_run.sh: plan, check and submit with identical flags, retrying a refused submit."""

from __future__ import annotations

import fcntl
import hashlib
import os
import stat
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/approved_run.sh"

# Stands in for "$PYTHON live_run.py ARGS": a plan writes a run directory and prints its audit record; a submit
# consumes the approval (writing MARKER, an envelope family's per-attempt name or the plain one) unless REFUSALS
# names more refusals than the calls file holds, and then records
# `submission.complete` as COMPLETE and exits SUBMIT_EXIT. "$PYTHON -c CODE RECORD" reads that completion state.
FAKE = """#!/bin/sh
if [ "$1" = -c ]; then grep -q '"complete": true' "$3"; exit $?; fi
shift
echo "$*" >> "$CALLS"
echo "$#" >> "$CALLS.argc"
n=$(wc -l < "$CALLS")
run="run$n"
mkdir -p "$run"
echo "{\\"n\\": $n}" > "$run/record.json"
case " $* " in
*" --submit "*)
  approved=$(echo "$*" | sed -n 's/.*--approved-record \\([^ ]*\\).*/\\1/p')
  submits=$(grep -c -- '--submit' "$CALLS")
  if [ "$submits" -gt "${REFUSALS:-0}" ]; then
    : > "$approved/${MARKER:-approval-consumed.json}"
    echo "{\\"submission\\": {\\"complete\\": ${COMPLETE:-true}}}" > "$run/record.json"
    echo "audit record: $run"
    exit "${SUBMIT_EXIT:-0}"
  fi
  echo approval_required
  ;;
esac
echo "audit record: $run"
"""


def _expect(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def _run(
    tmp_path: Path,
    *args: str,
    refusals: int = 0,
    complete: str = "true",
    submit_exit: int = 0,
    log: str | None = None,
    marker: str = "approval-consumed.json",
    account: str = "",
) -> tuple[subprocess.CompletedProcess[str], list[str]]:
    (tmp_path / "gororoba_quantum").mkdir(exist_ok=True)
    fake = tmp_path / "fake_python"
    fake.write_text(FAKE)
    fake.chmod(fake.stat().st_mode | stat.S_IXUSR)
    calls = tmp_path / "calls"
    env = os.environ | {
        "PYTHON": str(fake),
        "CALLS": str(calls),
        "REFUSALS": str(refusals),
        "COMPLETE": complete,
        "SUBMIT_EXIT": str(submit_exit),
        "MARKER": marker,
        "GOROROBA_IBM_ACCOUNT": account,
        "GOROROBA_IBM_LOCK_DIR": str(tmp_path / "locks"),
    }
    done = subprocess.run(
        ["sh", str(SCRIPT), "--log", log or str(tmp_path / "log"), *args],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    return done, calls.read_text().splitlines() if calls.exists() else []


def test_plans_checks_and_submits_with_identical_flags(tmp_path: Path) -> None:
    done, calls = _run(tmp_path, "--check", 'test -f "$RUN/record.json"', "--", "--groups", "g", "--shots", "8")
    _expect(done.returncode == 0, done.stdout + done.stderr)
    _expect(len(calls) == 2 and calls[0] == "--groups g --shots 8", f"calls {calls}")
    _expect(
        calls[1].startswith("--groups g --shots 8 --submit --approved-record run1 --approved-record-sha256 "), calls[1]
    )
    _expect("submitted dry_run=run1" in done.stdout, done.stdout)


def test_the_submit_carries_the_check_as_one_pre_send_argument(tmp_path: Path) -> None:
    check = 'test -f "$RUN/record.json"'
    done, calls = _run(tmp_path, "--check", check, "--", "--groups", "g")
    _expect(done.returncode == 0, done.stdout + done.stderr)
    _expect(calls[1].endswith(f"--pre-send-check {check}"), calls[1])
    counts = (tmp_path / "calls.argc").read_text().split()
    _expect(counts[1] == str(len(calls[1].split()) - len(check.split()) + 1), f"argument counts {counts}")


def test_without_a_check_the_submit_takes_no_pre_send_argument(tmp_path: Path) -> None:
    done, calls = _run(tmp_path, "--", "--groups", "g")
    _expect(done.returncode == 0 and "--pre-send-check" not in calls[1], calls[1])


def test_a_failed_check_sends_nothing(tmp_path: Path) -> None:
    done, calls = _run(tmp_path, "--check", "false", "--", "--groups", "g")
    _expect(done.returncode == 1 and len(calls) == 1, f"{done.returncode} {calls}")


def test_a_refused_submit_plans_again(tmp_path: Path) -> None:
    done, calls = _run(tmp_path, "--", "--groups", "g", refusals=1)
    _expect(done.returncode == 0 and len(calls) == 4, f"{done.returncode} {calls}")
    _expect("--approved-record run3 " in calls[3], calls[3])


def test_refusals_past_the_attempts_exit_3(tmp_path: Path) -> None:
    done, calls = _run(tmp_path, "--attempts", "2", "--", "--groups", "g", refusals=5)
    _expect(done.returncode == 3 and len(calls) == 4, f"{done.returncode} {calls}")


@pytest.mark.parametrize("flag", ["--submit", "--approved-record", "--approved-record-sha256", "--pre-send-check"])
def test_submit_flags_belong_to_the_runner(tmp_path: Path, flag: str) -> None:
    done, calls = _run(tmp_path, "--", "--groups", "g", flag)
    _expect(done.returncode == 2 and not calls, f"{done.returncode} {calls}")


@pytest.mark.parametrize(("complete", "submit_exit"), [("false", 0), ("true", 1)])
def test_a_consumed_approval_with_a_failed_submission_exits_4(tmp_path: Path, complete: str, submit_exit: int) -> None:
    done, calls = _run(tmp_path, "--", "--groups", "g", complete=complete, submit_exit=submit_exit)
    _expect(done.returncode == 4 and len(calls) == 2, f"{done.returncode} {calls}")
    _expect("approval consumed" in done.stdout, done.stdout)


def test_a_relative_log_directory_resolves_from_the_repository_root(tmp_path: Path) -> None:
    done, _ = _run(tmp_path, "--", "--groups", "g", log="logs")
    _expect(done.returncode == 0 and (tmp_path / "logs" / "dry-1.log").is_file(), done.stdout + done.stderr)


@pytest.mark.parametrize(("complete", "returncode"), [("true", 0), ("false", 4)])
def test_an_envelope_attempt_marker_ends_the_run_after_one_submit(
    tmp_path: Path, complete: str, returncode: int
) -> None:
    done, calls = _run(tmp_path, "--", "--groups", "g", complete=complete, marker="approval-consumed-attempt-1.json")
    _expect(done.returncode == returncode and len(calls) == 2, f"{done.returncode} {calls} {done.stdout}")
    _expect(sum("--submit" in call for call in calls) == 1, f"{calls}")


def test_a_submitted_record_that_fails_the_check_exits_5(tmp_path: Path) -> None:
    check_run = 'test -f "$RUN/record.json" && ! grep -q submission "$RUN/record.json"'
    done, calls = _run(tmp_path, "--check", check_run, "--", "--groups", "g")
    _expect(done.returncode == 5 and len(calls) == 2, f"{done.returncode} {calls} {done.stdout}")
    _expect("fails the check after the send" in done.stdout, done.stdout)
    (tmp_path / "pass").mkdir()
    passing, _ = _run(tmp_path / "pass", "--check", 'test -f "$RUN/record.json"', "--", "--groups", "g")
    _expect(passing.returncode == 0, passing.stdout + passing.stderr)


def _lock(tmp_path: Path, account: str = "") -> Path:
    (tmp_path / "locks").mkdir(exist_ok=True)
    return tmp_path / "locks" / f"ibm-submit-{hashlib.sha256(account.encode()).hexdigest()[:16]}.lock"


def _free(lock: Path) -> bool:
    with lock.open("a") as probe:
        try:
            fcntl.flock(probe, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return False
    return True


def test_a_held_account_lock_sends_nothing_and_exits_6(tmp_path: Path) -> None:
    with _lock(tmp_path).open("w") as held:
        fcntl.flock(held, fcntl.LOCK_EX)
        done, calls = _run(tmp_path, "--", "--groups", "g")
        _expect(done.returncode == 6 and not calls, f"{done.returncode} {calls} {done.stdout}")
        other, other_calls = _run(tmp_path, "--", "--groups", "g", account="second")
        _expect(other.returncode == 0 and len(other_calls) == 2, f"{other.returncode} {other_calls} {other.stderr}")
    released, _ = _run(tmp_path, "--", "--groups", "g")
    _expect(released.returncode == 0, released.stdout + released.stderr)


def test_an_account_value_with_path_characters_locks_inside_the_lock_directory(tmp_path: Path) -> None:
    account = "../team primary"
    with _lock(tmp_path, account).open("w") as held:
        fcntl.flock(held, fcntl.LOCK_EX)
        done, calls = _run(tmp_path, "--", "--groups", "g", account=account)
        _expect(done.returncode == 6 and not calls, f"{done.returncode} {calls} {done.stdout}")
    free, free_calls = _run(tmp_path, "--", "--groups", "g", account=account)
    _expect(free.returncode == 0 and len(free_calls) == 2, f"{free.returncode} {free_calls} {free.stderr}")
    _expect([path.name for path in (tmp_path / "locks").iterdir()] == [_lock(tmp_path, account).name], "lock files")


def test_the_check_starts_without_the_lock_descriptor(tmp_path: Path) -> None:
    done, calls = _run(tmp_path, "--check", "! (: >&9) 2>/dev/null", "--", "--groups", "g")
    _expect(done.returncode == 0 and len(calls) == 2, f"{done.returncode} {calls} {done.stdout}")


def test_a_background_child_of_the_check_leaves_the_lock_free(tmp_path: Path) -> None:
    done, _ = _run(tmp_path, "--check", "sleep 20 >/dev/null 2>&1 &", "--", "--groups", "g")
    _expect(done.returncode == 0, done.stdout + done.stderr)
    _expect(_free(_lock(tmp_path)), "the lock is still held after the runner exited")


def test_a_failing_flock_sends_nothing_and_exits_1(tmp_path: Path) -> None:
    broken = tmp_path / "bin"
    broken.mkdir()
    (broken / "flock").write_text("#!/bin/sh\nexit 66\n")
    (broken / "flock").chmod(0o755)
    (tmp_path / "gororoba_quantum").mkdir(exist_ok=True)
    env = os.environ | {
        "PATH": f"{broken}{os.pathsep}{os.environ['PATH']}",
        "GOROROBA_IBM_LOCK_DIR": str(tmp_path / "locks"),
    }
    done = subprocess.run(
        ["sh", str(SCRIPT), "--", "--groups", "g"], cwd=tmp_path, env=env, capture_output=True, text=True, check=False
    )
    _expect(done.returncode == 1 and "flock failed (exit 66)" in done.stdout, f"{done.returncode} {done.stdout}")


def test_kingston_reservation_blocks_other_default_account_runs(tmp_path: Path) -> None:
    lock = tmp_path / "locks"
    lock.mkdir()
    (lock / "ibm-kingston-reserved.json").write_text("{}")
    done, calls = _run(tmp_path, "--", "--groups", "g")
    _expect(done.returncode == 6 and not calls, "a pending charge must survive a process exit")


@pytest.mark.parametrize("mode", ["--kingston-series", "--kingston-focus"])
def test_series_requires_check_and_refuses_without_retry(tmp_path: Path, mode: str) -> None:
    failed, calls = _run(tmp_path, "--", mode, "design")
    _expect(failed.returncode == 2 and not calls, "unchecked series")
    refused, calls = _run(tmp_path, "--check", "true", "--", mode, "design", refusals=1)
    _expect(refused.returncode == 3 and len(calls) == 2, "repeated series")


def test_dangling_reservation(tmp_path: Path) -> None:
    lock = tmp_path / "locks"
    lock.mkdir()
    (lock / "ibm-kingston-reserved.json").symlink_to("missing")
    done, calls = _run(tmp_path, "--", "--groups", "g")
    _expect(done.returncode == 6 and not calls, "dangling reservation")


@pytest.mark.parametrize("mode", ["--kingston-series", "--kingston-focus"])
def test_release_only_after_check(tmp_path: Path, mode: str) -> None:
    done, calls = _run(tmp_path, "--check", 'test "$RUN" != run2', "--", mode, "design")
    _expect(done.returncode == 5 and len(calls) == 2, "released on failed audit")


@pytest.mark.parametrize("mode", ["--kingston-series", "--kingston-focus"])
def test_series_release_after_success(tmp_path: Path, mode: str) -> None:
    done, calls = _run(tmp_path, "--check", "true", "--", mode, "design")
    _expect(done.returncode == 0 and calls[-1] == "--release-settled", "missing final settlement")


def test_recovery_scope(tmp_path: Path) -> None:
    for path, account in (("relative", ""), (str(tmp_path), "alias")):
        done, calls = _run(tmp_path, "--", "--recover-focus", path, account=account)
        _expect(done.returncode == 2 and not calls, "invalid recovery")
    lock = tmp_path / "locks"
    fd = os.open(lock, os.O_RDONLY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        done, calls = _run(tmp_path, "--", "--groups", "g", account="alias")
        _expect(done.returncode == 6 and not calls, "in-flight alias")
    finally:
        os.close(fd)
    (lock / "ibm-kingston-reserved.json").write_text("{}")
    done, calls = _run(tmp_path, "--", "--groups", "g", account="alias")
    _expect(done.returncode == 6 and not calls, "alias with outstanding reservation")
