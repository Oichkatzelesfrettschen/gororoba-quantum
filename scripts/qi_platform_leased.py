"""Quantum Inspire batch submission under the account-wide submit lease; the successor route of qi_platform.submit.

    "$QI_PYTHON" scripts/qi_platform_leased.py submit CASE_DIR --backend-type-id N --approval TEXT
        [--deadline-seconds S]

qi_platform.submit orders the sessions of one device with a file lock, so two devices sharing the account can both
pass its queue and pause checks before either batch exists on the service
(https://github.com/Oichkatzelesfrettschen/gororoba-quantum/issues/893). Retained records pin the bytes of
scripts/qi_platform.py, so this module adds the lease around that file's own `_submit` and changes none of it:

- leased_submission(), which submit() and qi_platform_wave.submit enter, holds qi_platform.SUBMIT_LOCK and a
  qi_submit_lease session, reads the backend type, and for a type flagged `is_hardware` takes the lease before the
  route's `_submit` reads the queue or the account;
- for the span of `_submit`, the name qi_platform.Client is bound to LeasedClient, so the client `_submit` builds
  refuses every request other than a GET after the lease's deadline, at each transport dispatch, and hands the id
  of the batch job it creates to the session. The binding is restored when `_submit` returns or raises.

Assumptions and limits. The deadline check runs immediately before each dispatch; a process that is suspended
between that check and the send, or whose request stays in flight longer than qi_submit_lease.MARGIN_SECONDS, can
write after the grantor freed the lease, because the service accepts no fencing token. While the binding holds,
another thread of this process that builds qi_platform.Client() (snapshot, reconcile, collect) receives a
LeasedClient; the lease hooks act only for the thread that opened the session, so that client behaves as the base
class.

--deadline-seconds S bounds the whole submission: the CLI converts it to an execution_deadline on the monotonic
clock at start, and submit() refuses with TimeoutError, before any request and before the lease is taken, when the
deadline has passed on entry or after the wait for SUBMIT_LOCK. A caller that retries after a pause passes the time
it has left on each call.

A batch on a type without `is_hardware` takes no lease and passes through unchanged; the Ry emulator has the flag.
Collection and reconciliation stay qi_platform's. A route that calls qi_platform.submit or
qi_platform_submission_deadline.submit directly stays outside the lease (docs/notes/quantum_inspire/usage.md, "Submit
lease").
"""

from __future__ import annotations

import argparse
import contextlib
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import qi_platform
import qi_submit_lease


def hardware_flag(body: Any, backend_type_id: int) -> bool:
    """A backend classification is usable only for the exact requested type and a Boolean flag."""
    if not isinstance(body, dict) or type(body.get("id")) is not int or body["id"] != backend_type_id:
        raise qi_platform.PlatformError("service returned no identity for the requested backend type; refuse the write")
    flag = body.get("is_hardware")
    if not isinstance(flag, bool):
        raise qi_platform.PlatformError("backend type has no Boolean is_hardware flag; refuse the write")
    return flag


class GuardedSession:
    """The client's HTTP session with the lease's deadline checked at each dispatch of a write.

    qi_platform.Client.request refreshes the token and resends once inside one call, so the check sits here, at the
    transport, and runs again for the resend. A refusal before the first dispatch is RequestNotDispatched; a refusal
    of the resend is RequestRejectedBeforeRetry with the status the service sent, the two forms `_submit` records.
    """

    def __init__(self, inner: Any, owner: LeasedClient) -> None:
        self._inner = inner
        self._owner = owner

    def __getattr__(self, name: str) -> Any:
        return getattr(self._inner, name)

    def request(self, method: str, url: str, **kwargs: Any) -> Any:
        owner = self._owner
        if method != "GET" and qi_submit_lease.invalid_backend():
            raise qi_platform.RequestNotDispatched("the backend classification was invalidated; the write was not sent")
        if method != "GET" and qi_submit_lease.expired():
            if owner.dispatched:
                raise qi_platform.RequestRejectedBeforeRetry(method, owner.path, owner.status)
            raise qi_platform.RequestNotDispatched(
                "the account's submit lease passed its deadline; the request was not sent"
            )
        if method == "POST" and url == f"{qi_platform.HOST}/batch_jobs":
            # From here the batch job may exist whatever answer arrives.
            qi_submit_lease.batch_requested()
        owner.dispatched += 1
        response = self._inner.request(method, url, **kwargs)
        owner.status = response.status_code
        return response


class LeasedClient(qi_platform.Client):
    """A client whose writes stop at the lease's deadline and whose created batch job the lease session reads."""

    dispatched = 0
    path = ""
    status = 0

    def __init__(self) -> None:
        super().__init__()
        self.session = GuardedSession(self.session, self)

    def request(self, method: str, path: str, *, execution_deadline: float | None = None, **kwargs: Any) -> Any:
        self.dispatched, self.path, self.status = 0, path, 0
        creates_batch = method == "POST" and path == "/batch_jobs"
        if creates_batch and qi_submit_lease.batch_started():
            raise qi_platform.RequestNotDispatched("the account's submit lease permits one batch creation")
        body = super().request(method, path, execution_deadline=execution_deadline, **kwargs)
        expected = qi_submit_lease.bound_backend()
        if expected is not None and method == "GET" and path == f"/backend_types/{expected[0]}":
            try:
                if hardware_flag(body, expected[0]) is not expected[1]:
                    raise qi_platform.PlatformError(
                        "backend hardware flag changed during the submission; refuse the write"
                    )
            except qi_platform.PlatformError:
                qi_submit_lease.invalidate_backend()
                raise
        if creates_batch and qi_submit_lease.batch_started():
            created = body.get("id") if isinstance(body, dict) else None
            if type(created) is not int or created <= 0:
                raise qi_platform.PlatformError(
                    "the service answered batch creation without a positive integer batch job id"
                )
            qi_submit_lease.created(lambda: self.batch_status(created))
        return body

    def batch_status(self, batch_id: int) -> str:
        """The status of exactly this batch job, read as qi_platform.reconcile reads it: the list with an id filter."""
        rows = self.pages("/batch_jobs", id=batch_id)
        if len(rows) != 1 or type(rows[0]["id"]) is not int or rows[0]["id"] != batch_id:
            raise qi_platform.PlatformError("the service did not resolve exactly the created batch job")
        return str(rows[0]["status"])


@contextlib.contextmanager
def _leased_client() -> Iterator[None]:
    """Bind qi_platform.Client to LeasedClient for the block; the caller holds SUBMIT_LOCK."""
    original = qi_platform.Client
    qi_platform.Client = LeasedClient  # type: ignore[misc]
    try:
        yield
    finally:
        qi_platform.Client = original  # type: ignore[misc]


@contextlib.contextmanager
def leased_submission(backend_type_id: int, execution_deadline: float | None = None) -> Iterator[None]:
    """Hold what one submission holds around its `_submit`: SUBMIT_LOCK, the lease session, the leased client and, on
    a hardware backend type, the account's lease. The deadline is checked before the lock, after the wait for it and
    before the lease is asked for. Every leased submit route enters this block once per batch."""
    qi_platform._check_execution_deadline(execution_deadline)
    with qi_platform.token_lock(qi_platform.SUBMIT_LOCK), qi_submit_lease.session(), _leased_client():
        # token_lock blocks until the holder releases; the wait may outlast the deadline, so the check follows it.
        qi_platform._check_execution_deadline(execution_deadline)
        backend = qi_platform.Client().get(f"/backend_types/{backend_type_id}", execution_deadline=execution_deadline)
        hardware = hardware_flag(backend, backend_type_id)
        qi_submit_lease.bind_backend(backend_type_id, hardware)
        if hardware:
            qi_platform._check_execution_deadline(execution_deadline)
            qi_submit_lease.take()
        yield


def submit(
    case_dir: Path,
    backend_type_id: int,
    approval: str,
    *,
    expected_cases_sha256: str | None = None,
    execution_deadline: float | None = None,
) -> dict[str, Any]:
    """Submit one case batch under SUBMIT_LOCK and, on a hardware backend type, under the account's submit lease."""
    with leased_submission(backend_type_id, execution_deadline):
        return qi_platform._submit(
            case_dir,
            backend_type_id,
            approval,
            expected_cases_sha256=expected_cases_sha256,
            execution_deadline=execution_deadline,
        )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("submit")
    p.add_argument("case_dir", type=Path)
    p.add_argument("--backend-type-id", type=int, required=True)
    p.add_argument("--approval", required=True)
    p.add_argument("--deadline-seconds", type=float, help="seconds from now after which no request is sent")
    args = parser.parse_args()
    deadline = None if args.deadline_seconds is None else time.monotonic() + args.deadline_seconds
    try:
        record = submit(args.case_dir, args.backend_type_id, args.approval, execution_deadline=deadline)
    except TimeoutError as error:
        raise SystemExit(f"qi_platform_leased.py: {error}") from error
    print(f"batch {record['batch_job']}: jobs {[row['job'] for row in record['jobs']]}")


if __name__ == "__main__":
    main()
