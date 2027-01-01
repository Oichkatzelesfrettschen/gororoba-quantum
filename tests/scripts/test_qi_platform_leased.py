"""The leased submit route takes the lease before a hardware submission reads the account, stops writing at the lease's
deadline, and frees the lease only after the created batch job reads as enqueued. The wave route, the MCP tool, the
series script and the interleaved series enter the same lease, each against the stand-ins below."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
import qi_platform
import qi_platform_leased
import qi_platform_wave
import qi_submit_lease
import qi_tuna17_interleaved_cases

NONCE = "0123456789abcdef" * 2
BROKER = """
import json, sys
from pathlib import Path
log = Path(sys.argv[1])
log.write_text((log.read_text() if log.exists() else "") + " ".join(sys.argv[2:]) + "\\n")
held = [line.split()[2] for line in log.read_text().splitlines()].count("take") > 1
if sys.argv[2] == "refuse" or (sys.argv[2] == "once" and held):
    print("broker.py: lease held by lab-a1 for 400 more seconds", file=sys.stderr)
    raise SystemExit(3)
seconds = 600.0 if sys.argv[2] == "once" else float(sys.argv[2])
print(json.dumps({"nonce": sys.argv[3], "lease_seconds": seconds, "released": True}))
"""


class Response:
    def __init__(self, payload: Any, status: int = 200) -> None:
        self.status_code = status
        self.content = b"x"
        self.text = ""
        self.payload = payload

    def json(self) -> Any:
        return self.payload


class Http:
    """The service as Client.request sees it: list reads, one batch job whose status the fixture sets."""

    def __init__(self, batch_status: str = "queued") -> None:
        self.batch_status = batch_status
        self.unauthorized = 0
        self.sent: list[tuple[str, str]] = []

    def request(self, method: str, url: str, **options: Any) -> Response:
        path = url.removeprefix(qi_platform.HOST)
        self.sent.append((method, path))
        if path.startswith("/backend_types/"):
            return Response({"id": int(path.rsplit("/", 1)[1]), "is_hardware": path.endswith("/7")})
        if path == "/batch_jobs" and method == "POST":
            if self.batch_status == "lost-answer":
                raise ConnectionError("fixture: the answer to the creation never arrived")
            return Response({"id": 31})
        if path == "/batch_jobs" and method == "GET":
            if self.batch_status == "unreadable":
                raise ConnectionError("fixture read failure")
            same(options["params"]["id"], 31)
            rows = [] if self.batch_status == "absent" else [{"id": 31, "status": self.batch_status}]
            return Response({"items": rows, "pages": 1})
        if self.unauthorized and method != "GET":
            self.unauthorized -= 1
            return Response({"detail": "fixture"}, 401)
        return Response({"items": [], "pages": 1})


def client(http: Http) -> qi_platform_leased.LeasedClient:
    made = object.__new__(qi_platform_leased.LeasedClient)
    made.expires = float("inf")
    made.session = qi_platform_leased.GuardedSession(http, made)
    made.refresh = lambda: None  # type: ignore[method-assign]
    return made


def same(found: object, wanted: object) -> None:
    if found != wanted:
        raise AssertionError(f"{found!r} differs from {wanted!r}")


@pytest.fixture
def broker(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    script, log = tmp_path / "broker.py", tmp_path / "broker.log"
    script.write_text(BROKER, encoding="utf-8")
    monkeypatch.setenv(qi_submit_lease.COMMAND_VARIABLE, f"{sys.executable} -I {script} {log} 600 {NONCE}")
    monkeypatch.setenv(qi_submit_lease.HOLDER_VARIABLE, "fixture-host")
    monkeypatch.setattr(qi_platform, "SUBMIT_LOCK", tmp_path / "submit.lock")
    return log


def words(log: Path) -> list[str]:
    return [line.split(" ", 2)[2] for line in log.read_text(encoding="utf-8").splitlines()] if log.exists() else []


def route(monkeypatch: pytest.MonkeyPatch, http: Http, inner: Any) -> None:
    """submit() with the service replaced by `http` and qi_platform._submit by `inner`."""

    class Fixture(qi_platform_leased.LeasedClient):
        def __init__(self) -> None:
            self.expires = float("inf")
            self.session = qi_platform_leased.GuardedSession(http, self)

    monkeypatch.setattr(qi_platform_leased, "LeasedClient", Fixture)
    monkeypatch.setattr(qi_platform, "_submit", inner)


def test_a_hardware_submission_takes_the_lease_before_the_inner_submit_and_releases_after_the_batch_reads_enqueued(
    broker: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    http = Http()
    original = qi_platform.Client

    def inner(case_dir: Path, backend_type_id: int, approval: str, **options: Any) -> dict[str, Any]:
        same(words(broker), ["take fixture-host"])
        same(http.sent, [("GET", "/backend_types/7")])
        made = qi_platform.Client()
        same(isinstance(made, qi_platform_leased.LeasedClient), True)
        batch = made.post("/batch_jobs", {"backend_type_id": backend_type_id})
        made.patch(f"/batch_jobs/{batch['id']}/enqueue")
        return {"batch_job": batch["id"], "options": options}

    route(monkeypatch, http, inner)
    record = qi_platform_leased.submit(tmp_path, 7, "fixture approval", expected_cases_sha256="ab")
    same(record, {"batch_job": 31, "options": {"expected_cases_sha256": "ab", "execution_deadline": None}})
    same(http.sent[-1], ("GET", "/batch_jobs"))
    same(words(broker), ["take fixture-host", f"release {NONCE}"])
    same(qi_platform.Client is original, True)


def test_a_submit_lock_held_past_the_deadline_yields_no_request_and_no_lease(
    broker: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    import threading
    import time

    http = Http()
    reached: list[int] = []
    route(monkeypatch, http, lambda *_, **__: reached.append(1))
    outcome: list[BaseException] = []

    def contender() -> None:
        try:
            qi_platform_leased.submit(tmp_path, 7, "fixture approval", execution_deadline=time.monotonic() + 0.3)
        except BaseException as error:  # noqa: BLE001 - the thread hands the refusal to the test
            outcome.append(error)

    with qi_platform.token_lock(qi_platform.SUBMIT_LOCK):
        worker = threading.Thread(target=contender)
        worker.start()
        time.sleep(0.8)
        same(worker.is_alive(), True)
    worker.join(timeout=10)
    same([type(error) for error in outcome], [TimeoutError])
    same((reached, http.sent, words(broker)), ([], [], []))


def test_a_deadline_that_passed_on_entry_is_refused_before_the_lock_and_the_cli_passes_the_seconds_left(
    broker: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    http = Http()
    route(monkeypatch, http, lambda *_, **__: None)
    with qi_platform.token_lock(qi_platform.SUBMIT_LOCK), pytest.raises(TimeoutError, match="execution deadline"):
        qi_platform_leased.submit(tmp_path, 7, "fixture approval", execution_deadline=0.0)
    seen: list[float | None] = []

    def fake_submit(*_: Any, execution_deadline: float | None = None, **__: Any) -> dict[str, Any]:
        seen.append(execution_deadline)
        return {"batch_job": 1, "jobs": []}

    monkeypatch.setattr(qi_platform_leased, "submit", fake_submit)
    monkeypatch.setattr(sys, "argv", ["x", "submit", str(tmp_path), "--backend-type-id", "7", "--approval", "a"])
    qi_platform_leased.main()
    monkeypatch.setattr(
        sys,
        "argv",
        ["x", "submit", str(tmp_path), "--backend-type-id", "7", "--approval", "a", "--deadline-seconds=-5"],
    )
    with pytest.raises(SystemExit, match="deadline"):
        monkeypatch.setattr(
            qi_platform_leased,
            "submit",
            lambda *_, execution_deadline=None, **__: qi_platform._check_execution_deadline(execution_deadline),
        )
        qi_platform_leased.main()
    same(seen, [None])


def test_an_emulator_submission_takes_no_lease(broker: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    http = Http()
    route(monkeypatch, http, lambda *_, **__: qi_platform.Client().post("/batch_jobs", {"backend_type_id": 1}))
    same(qi_platform_leased.submit(tmp_path, 1, "fixture approval"), {"id": 31})
    same(words(broker), [])
    same(http.sent, [("GET", "/backend_types/1"), ("POST", "/batch_jobs")])


def test_the_client_binding_is_restored_when_the_inner_submit_raises(
    broker: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    original = qi_platform.Client

    def inner(*_: Any, **__: Any) -> dict[str, Any]:
        raise SystemExit("fixture refusal")

    route(monkeypatch, Http(), inner)
    with pytest.raises(SystemExit, match="fixture refusal"):
        qi_platform_leased.submit(tmp_path, 7, "fixture approval")
    same(qi_platform.Client is original, True)
    same(words(broker), ["take fixture-host", f"release {NONCE}"])


@pytest.mark.parametrize(
    ("status", "released"),
    [("queued", True), ("finished", True), ("planned", False), ("unreadable", False), ("absent", False)],
)
def test_the_lease_is_released_only_after_the_created_batch_reads_as_enqueued(
    broker: Path, status: str, released: bool, capsys: pytest.CaptureFixture[str]
) -> None:
    http = Http(status)
    with qi_submit_lease.session():
        qi_submit_lease.take()
        client(http).post("/batch_jobs", {"backend_type_id": 7})
    same(http.sent[-1], ("GET", "/batch_jobs"))
    same(words(broker), ["take fixture-host", f"release {NONCE}"] if released else ["take fixture-host"])
    same("submit lease kept until it expires" in capsys.readouterr().err, not released)


def test_a_batch_creation_without_an_answer_keeps_the_lease(broker: Path, capsys: pytest.CaptureFixture[str]) -> None:
    http = Http("lost-answer")
    with qi_submit_lease.session():
        qi_submit_lease.take()
        with pytest.raises(ConnectionError):
            client(http).post("/batch_jobs", {"backend_type_id": 7})
    same(words(broker), ["take fixture-host"])
    same("creation has no recorded answer" in capsys.readouterr().err, True)


def test_the_resend_after_an_expired_token_answer_is_refused_once_the_deadline_passed(
    broker: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    http = Http()
    http.unauthorized = 1
    now = [1000.0]
    monkeypatch.setattr(qi_submit_lease, "clock", lambda: now[0])
    with qi_submit_lease.session():
        qi_submit_lease.take()
        made = client(http)
        made.refresh = lambda: now.__setitem__(0, 1000.0 + 600)  # type: ignore[method-assign]
        with pytest.raises(qi_platform.RequestRejectedBeforeRetry) as refused:
            made.post("/projects", {})
        same(
            (refused.value.method, refused.value.path, refused.value.receipt()["status_code"]),
            ("POST", "/projects", 401),
        )
    same(http.sent, [("POST", "/projects")])


def test_a_write_after_the_deadline_is_refused_unsent_and_a_read_still_passes(
    broker: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    http = Http()
    now = [1000.0]
    monkeypatch.setattr(qi_submit_lease, "clock", lambda: now[0])
    with qi_submit_lease.session():
        qi_submit_lease.take()
        now[0] = 1000.0 + 600 - qi_submit_lease.MARGIN_SECONDS - 1
        client(http).post("/projects", {})
        now[0] += 1
        for method, path in (("POST", "/batch_jobs"), ("PATCH", "/batch_jobs/31/enqueue")):
            with pytest.raises(qi_platform.RequestNotDispatched, match="submit lease passed its deadline"):
                client(http).request(method, path)
        client(http).get("/jobs/5")
    same(http.sent, [("POST", "/projects"), ("GET", "/jobs/5")])
    same(words(broker), ["take fixture-host", f"release {NONCE}"])


def test_a_refused_or_absent_lease_stops_before_the_inner_submit(
    broker: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    http = Http()
    reached: list[int] = []
    route(monkeypatch, http, lambda *_, **__: reached.append(1))
    command = f"{sys.executable} -I {tmp_path / 'broker.py'} {broker} refuse"
    refusals = ((command, "lease held by lab-a1"), ("", "names no lease command"), ("/nonexistent/x", "failed"))
    for value, message in refusals:
        monkeypatch.setenv(qi_submit_lease.COMMAND_VARIABLE, value)
        with pytest.raises(SystemExit, match=message):
            qi_platform_leased.submit(tmp_path, 7, "fixture approval")
    same(reached, [])
    same(set(http.sent), {("GET", "/backend_types/7")})


@pytest.mark.parametrize(
    "answer",
    [
        "",
        "[]",
        json.dumps({"nonce": "short", "lease_seconds": 600}),
        json.dumps({"nonce": NONCE, "lease_seconds": 150}),
    ],
)
def test_a_malformed_or_too_short_lease_answer_is_no_lease(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, answer: str
) -> None:
    script = tmp_path / "answer.py"
    script.write_text(f"print({answer!r})\n", encoding="utf-8")
    monkeypatch.setenv(qi_submit_lease.COMMAND_VARIABLE, f"{sys.executable} -I {script}")
    with pytest.raises(SystemExit, match="no submit lease"), qi_submit_lease.session():
        qi_submit_lease.take()


def test_another_thread_and_a_nested_session_stay_outside_the_lease(broker: Path) -> None:
    import threading

    with qi_submit_lease.session():
        worker = threading.Thread(target=qi_submit_lease.take)
        worker.start()
        worker.join()
        same(words(broker), [])
        with pytest.raises(RuntimeError, match="do not nest"), qi_submit_lease.session():
            pass
    qi_submit_lease.take()
    same(words(broker), [])


def test_the_holder_is_reduced_to_the_broker_alphabet(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(qi_submit_lease.HOLDER_VARIABLE, raising=False)
    monkeypatch.setattr(qi_submit_lease.socket, "gethostname", lambda: "Lab_A1.example")
    same(qi_submit_lease.holder(), "lab-a1-example")
    monkeypatch.setenv(qi_submit_lease.HOLDER_VARIABLE, "Bad Holder")
    with pytest.raises(SystemExit, match="gives no holder"):
        qi_submit_lease.holder()


def test_a_client_built_by_its_constructor_keeps_the_guard_across_a_token_refresh(
    broker: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    http = Http()
    http.unauthorized = 1
    now = [1000.0]

    def base_init(self: qi_platform.Client) -> None:
        self.session = http
        self.expires = float("inf")

    monkeypatch.setattr(qi_platform.Client, "__init__", base_init)
    monkeypatch.setattr(qi_platform.Client, "refresh", lambda self: self.session.headers.update(Authorization="x"))
    monkeypatch.setattr(qi_submit_lease, "clock", lambda: now[0])
    http.headers = {}  # type: ignore[attr-defined]
    with qi_submit_lease.session():
        qi_submit_lease.take()
        made = qi_platform_leased.LeasedClient()
        same(isinstance(made.session, qi_platform_leased.GuardedSession), True)
        made.post("/projects", {})
        same(http.headers, {"Authorization": "x"})  # type: ignore[attr-defined]
        same(isinstance(made.session, qi_platform_leased.GuardedSession), True)
        now[0] = 1000.0 + 600
        with pytest.raises(qi_platform.RequestNotDispatched):
            made.post("/batch_jobs", {"backend_type_id": 7})
    same(http.sent, [("POST", "/projects"), ("POST", "/projects")])


# The other leased routes. Backend type 7 is hardware and 1 an emulator in Http.

ROOT = Path(__file__).resolve().parents[2]
TAKE_RELEASE = ["take fixture-host", f"release {NONCE}"]


def no_command(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(qi_submit_lease.COMMAND_VARIABLE, raising=False)


def one_batch(case_dir: Path, backend_type_id: int, approval: str, **_: Any) -> dict[str, Any]:
    made = qi_platform.Client()
    batch = made.post("/batch_jobs", {"backend_type_id": backend_type_id})
    made.patch(f"/batch_jobs/{batch['id']}/enqueue")
    return {"batch_job": batch["id"], "jobs": []}


def writes(http: Http) -> list[tuple[str, str]]:
    return [row for row in http.sent if row[0] != "GET"]


def wave_route(monkeypatch: pytest.MonkeyPatch, http: Http) -> Any:
    route(monkeypatch, http, lambda *_, **__: None)
    # A route that builds its client outside the lease reaches the same stand-in service.
    monkeypatch.setattr(qi_platform, "Client", qi_platform_leased.LeasedClient)
    monkeypatch.setattr(qi_platform_wave, "_submit", one_batch)
    return lambda case_dir, type_id: qi_platform_wave.submit(case_dir, type_id, "fixture approval")


class OfflineHttp(Http):
    """A hardware backend type that reads offline, where qi_platform_wave._submit stops after its first read."""

    def request(self, method: str, url: str, **options: Any) -> Response:
        answer = super().request(method, url, **options)
        answer.payload |= {"identifier": "fixture", "name": "fixture", "status": "offline"}
        return answer


def test_the_wave_routes_own_submit_builds_the_leased_client(
    broker: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    source = b"version 3.0\nqubit[1] q\nbit[1] b\nb = measure q\n"
    (tmp_path / "a.cq").write_bytes(source)
    row = {"file": "a.cq", "sha256": hashlib.sha256(source).hexdigest()}
    cases = {"backend": "fixture", "backend_type_id": 7, "nqubits": 1, "shots": 1, "circuits": [row]}
    (tmp_path / "cases.json").write_text(json.dumps(cases), encoding="utf-8")
    http = OfflineHttp()
    route(monkeypatch, http, lambda *_, **__: None)

    def unleased() -> None:
        raise AssertionError("the submission built a client outside the lease")

    monkeypatch.setattr(qi_platform, "Client", unleased)
    with pytest.raises(SystemExit, match="is offline"):
        qi_platform_wave.submit(tmp_path, 7, "fixture approval")
    same(http.sent, [("GET", "/backend_types/7"), ("GET", "/backend_types/7")])
    same(words(broker), TAKE_RELEASE)


def test_a_wave_batch_left_in_doubt_keeps_the_lease_and_the_next_batch_is_refused_before_any_write(
    broker: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    command = os.environ[qi_submit_lease.COMMAND_VARIABLE]
    monkeypatch.setenv(qi_submit_lease.COMMAND_VARIABLE, command.replace(" 600 ", " once "))
    http = Http(batch_status="planned")
    call = wave_route(monkeypatch, http)
    call(tmp_path, 7)
    sent = writes(http)
    with pytest.raises(SystemExit, match="lease held by"):
        call(tmp_path, 7)
    same(writes(http), sent)
    same(words(broker), ["take fixture-host", "take fixture-host"])


def mcp_route(monkeypatch: pytest.MonkeyPatch, http: Http) -> Any:
    """scripts/qi_mcp_server.py loaded with a stand-in mcp package; qi_submit_case is called as the client calls it."""

    class Server:
        def __init__(self, *_: Any) -> None:
            pass

        def tool(self, **_: Any) -> Any:
            return lambda function: function

        def run(self) -> None:
            pass

    class ToolError(Exception):
        pass

    names = ("mcp", "mcp.server", "mcp.server.mcpserver", "mcp.server.mcpserver.exceptions", "mcp.types")
    modules = {name: ModuleType(name) for name in names}
    modules["mcp.server.mcpserver"].MCPServer = Server  # type: ignore[attr-defined]
    modules["mcp.server.mcpserver.exceptions"].ToolError = ToolError  # type: ignore[attr-defined]
    modules["mcp.types"].ToolAnnotations = dict  # type: ignore[attr-defined]
    for name, module in modules.items():
        monkeypatch.setitem(sys.modules, name, module)
    route(monkeypatch, http, one_batch)
    monkeypatch.setattr(qi_platform, "Client", qi_platform_leased.LeasedClient)
    spec = importlib.util.spec_from_file_location("qi_mcp_lease_fixture", ROOT / "scripts/qi_mcp_server.py")
    if spec is None or spec.loader is None:
        raise AssertionError("cannot load scripts/qi_mcp_server.py")
    server = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(server)

    def call(case_dir: Path, type_id: int) -> Any:
        try:
            return server.qi_submit_case(str(case_dir), type_id, "fixture approval")
        except ToolError as error:
            raise SystemExit(str(error)) from error

    return call


@pytest.mark.parametrize("make", [wave_route, mcp_route], ids=["wave", "mcp"])
def test_an_in_process_route_refuses_a_hardware_batch_without_a_lease_command_before_any_write(
    make: Any, broker: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    http = Http()
    call = make(monkeypatch, http)
    no_command(monkeypatch)
    with pytest.raises(SystemExit, match="names no lease command"):
        call(tmp_path, 7)
    same(writes(http), [])


@pytest.mark.parametrize(("type_id", "taken"), [(7, TAKE_RELEASE), (1, [])], ids=["hardware", "emulator"])
@pytest.mark.parametrize("make", [wave_route, mcp_route], ids=["wave", "mcp"])
def test_an_in_process_route_takes_and_releases_the_lease_on_hardware_only(
    make: Any, type_id: int, taken: list[str], broker: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    http = Http()
    make(monkeypatch, http)(tmp_path, type_id)
    same(words(broker), taken)
    same(writes(http), [("POST", "/batch_jobs"), ("PATCH", "/batch_jobs/31/enqueue")])


# The stand-in Quantum Inspire interpreter of the two subprocess routes: it runs the named runner's CLI with the service
# replaced by Http and the submission by one batch, and logs each runner call and each request.
INTERPRETER = """
import json, sys
from pathlib import Path
root, log, lock = sys.argv.pop(1), Path(sys.argv.pop(1)), Path(sys.argv.pop(1))
sys.path[:0] = [root + "/tests/scripts", root + "/scripts", root + "/gororoba_quantum"]
import qi_platform, qi_platform_leased, test_qi_platform_leased as fixtures


def record(*words):
    with log.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(words) + "\\n")


runner, verb, case_dir = Path(sys.argv[1]).name, sys.argv[2], Path(sys.argv[3])
record("call", runner, verb)
if verb == "collect":
    (case_dir / "results.json").write_text("{}", encoding="utf-8")
    raise SystemExit(0)
http = fixtures.Http()


class Service(qi_platform_leased.LeasedClient):
    def __init__(self):
        self.expires = float("inf")
        self.session = qi_platform_leased.GuardedSession(http, self)


def submit(case_dir, backend_type_id, approval, **options):
    answer = fixtures.one_batch(case_dir, backend_type_id, approval)
    (case_dir / "submission.json").write_text("{}", encoding="utf-8")
    return answer


qi_platform.SUBMIT_LOCK = lock
qi_platform_leased.LeasedClient = qi_platform.Client = Service
qi_platform._submit = submit
sys.argv = sys.argv[1:]
try:
    {"qi_platform_leased.py": qi_platform_leased.main, "qi_platform.py": qi_platform.main}[runner]()
finally:
    for method, path in http.sent:
        record("request", method, path)
"""


def interpreter(tmp_path: Path) -> tuple[Path, Path]:
    log, script, shim = tmp_path / "service.log", tmp_path / "interpreter.py", tmp_path / "qi-python"
    script.write_text(INTERPRETER, encoding="utf-8")
    shim.write_text(
        f'#!/bin/sh\nexec "{sys.executable}" -B "{script}" "{ROOT}" "{log}" "{tmp_path / "submit.lock"}" "$@"\n',
        encoding="utf-8",
    )
    shim.chmod(0o755)
    return shim, log


def logged(log: Path, kind: str) -> list[list[str]]:
    rows = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()] if log.exists() else []
    return [row[1:] for row in rows if row[0] == kind]


def series_script(tmp_path: Path, type_id: int) -> tuple[subprocess.CompletedProcess[str], Path]:
    shim, log = interpreter(tmp_path)
    (tmp_path / "series/batch-00").mkdir(parents=True)
    env = {name: value for name, value in os.environ.items() if name != "QI_PLATFORM"}
    env |= {"QI_PYTHON": str(shim), "SANITY_COMMAND": "true", "HOME": str(tmp_path)}
    script = ROOT / "scripts/qi_pathion_one_cz_null_submit.sh"
    words_ = [str(type_id), str(tmp_path / "series"), str(tmp_path / "runs"), "STAMP", "fixture approval"]
    done = subprocess.run(  # noqa: S603 - the repository's own script and fixture paths
        ["/bin/sh", str(script), *words_], cwd=ROOT, env=env, capture_output=True, text=True, timeout=120, check=False
    )
    return done, log


def test_the_series_script_refuses_a_hardware_batch_without_a_lease_command_before_any_write(
    broker: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    no_command(monkeypatch)
    done, log = series_script(tmp_path, 7)
    same((done.returncode != 0, "names no lease command" in done.stderr), (True, True))
    same(logged(log, "call"), [["qi_platform_leased.py", "submit"]])
    same(logged(log, "request"), [["GET", "/backend_types/7"]])


def test_the_series_script_runs_an_emulator_batch_without_a_lease_command(
    broker: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    no_command(monkeypatch)
    done, log = series_script(tmp_path, 1)
    same((done.returncode, done.stderr), (0, ""))
    same(logged(log, "call"), [["qi_platform_leased.py", "submit"], ["qi_platform.py", "collect"]])


@pytest.mark.parametrize(("type_id", "taken"), [(7, TAKE_RELEASE), (1, [])], ids=["hardware", "emulator"])
def test_the_series_script_submits_through_the_lease_and_collects_outside_it(
    type_id: int, taken: list[str], broker: Path, tmp_path: Path
) -> None:
    done, log = series_script(tmp_path, type_id)
    same((done.returncode, done.stderr), (0, ""))
    same(logged(log, "call"), [["qi_platform_leased.py", "submit"], ["qi_platform.py", "collect"]])
    same(words(broker), taken)


def interleaved(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, type_id: int) -> tuple[int, Path]:
    """qi_tuna17_interleaved_cases.py --submit over one batch, with an idle stand-in status read."""
    shim, log = interpreter(tmp_path)
    series = tmp_path / "case/arm"
    (series / "batch-00").mkdir(parents=True)
    (series / "batch-00/cases.json").write_text("{}", encoding="utf-8")
    status = {
        "id": type_id,
        "status": "idle",
        "queue_own": {"number_of_jobs_in_queue": 0},
        "instances": [{"status": "idle"}],
    }
    monkeypatch.setenv("QI_PYTHON", str(shim))
    monkeypatch.setattr(
        qi_tuna17_interleaved_cases, "live_status_reader", lambda _: lambda: {"backend_types": [status]}
    )
    monkeypatch.setattr(qi_tuna17_interleaved_cases, "TRACE_POLL_SECONDS", 0.05)
    argv = ["--submit", str(series), str(tmp_path / "runs"), "STAMP", "fixture approval"]
    return qi_tuna17_interleaved_cases.main([*argv, "--backend-type-id", str(type_id)]), log


def test_the_interleaved_series_refuses_a_hardware_batch_without_a_lease_command_before_any_write(
    broker: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    no_command(monkeypatch)
    with pytest.raises(RuntimeError, match="names no lease command"):
        interleaved(monkeypatch, tmp_path, 7)
    log = tmp_path / "service.log"
    same(logged(log, "call"), [["qi_platform_leased.py", "submit"]])
    same(logged(log, "request"), [["GET", "/backend_types/7"]])


@pytest.mark.parametrize(("type_id", "taken"), [(7, TAKE_RELEASE), (1, [])], ids=["hardware", "emulator"])
def test_the_interleaved_series_submits_through_the_lease_and_collects_outside_it(
    type_id: int, taken: list[str], broker: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _, log = interleaved(monkeypatch, tmp_path, type_id)
    same(logged(log, "call"), [["qi_platform_leased.py", "submit"], ["qi_platform.py", "collect"]])
    same(words(broker), taken)


@pytest.mark.parametrize("seconds", [10**400, float("inf"), float("nan"), 3601, 1e100])
def test_unusable_grant_releases_the_known_nonce(monkeypatch: pytest.MonkeyPatch, seconds: Any) -> None:
    asked: list[tuple[str, ...]] = []

    def answer(*words: str) -> dict[str, Any]:
        asked.append(words)
        return {"nonce": NONCE, "lease_seconds": seconds}

    monkeypatch.setattr(qi_submit_lease, "ask", answer)
    with pytest.raises(SystemExit, match="no submit lease"), qi_submit_lease.session():
        qi_submit_lease.take()
    same([words[0] for words in asked], ["take", "release"])
    same(asked[1], ("release", NONCE))


def test_a_second_logical_batch_request_cannot_use_the_same_lease(broker: Path) -> None:
    http = Http()
    with qi_submit_lease.session():
        qi_submit_lease.take()
        made = client(http)
        same(made.post("/batch_jobs", {"backend_type_id": 7}), {"id": 31})
        with pytest.raises(qi_platform.RequestNotDispatched, match="one batch"):
            made.post("/batch_jobs", {"backend_type_id": 7})
    same(writes(http), [("POST", "/batch_jobs")])
    same(words(broker), TAKE_RELEASE)


def test_lost_batch_answer_cannot_be_retried_as_another_logical_request(broker: Path) -> None:
    http = Http("lost-answer")
    with qi_submit_lease.session():
        qi_submit_lease.take()
        made = client(http)
        with pytest.raises(ConnectionError):
            made.post("/batch_jobs", {"backend_type_id": 7})
        http.batch_status = "queued"
        with pytest.raises(qi_platform.RequestNotDispatched, match="one batch"):
            made.post("/batch_jobs", {"backend_type_id": 7})
    same(writes(http), [("POST", "/batch_jobs")])
    same(words(broker), ["take fixture-host"])


class FirstBatchUnauthorized(Http):
    """Only the first transport attempt receives an expired-token response."""

    def request(self, method: str, url: str, **options: Any) -> Response:
        if not self.sent and method == "POST" and url.endswith("/batch_jobs"):
            self.sent.append((method, "/batch_jobs"))
            return Response({}, 401)
        return super().request(method, url, **options)


def test_authenticated_resend_of_the_same_logical_batch_is_preserved(broker: Path) -> None:
    http = FirstBatchUnauthorized()
    with qi_submit_lease.session():
        qi_submit_lease.take()
        same(client(http).post("/batch_jobs", {"backend_type_id": 7}), {"id": 31})
    same(writes(http), [("POST", "/batch_jobs"), ("POST", "/batch_jobs")])
    same(words(broker), TAKE_RELEASE)


class MalformedBatch(Http):
    def __init__(self, reported_id: Any) -> None:
        super().__init__()
        self.reported_id = reported_id

    def request(self, method: str, url: str, **options: Any) -> Response:
        self.sent.append((method, url.removeprefix(qi_platform.HOST)))
        if method == "POST":
            return Response({"id": self.reported_id})
        return Response({"items": [{"id": self.reported_id, "status": "queued"}], "pages": 1})


@pytest.mark.parametrize("reported_id", [True, 0, -1, "31", None])
def test_malformed_created_id_keeps_lease_without_claiming_a_visible_batch(broker: Path, reported_id: Any) -> None:
    http = MalformedBatch(reported_id)
    with qi_submit_lease.session():
        qi_submit_lease.take()
        with pytest.raises(qi_platform.PlatformError, match="batch job id"):
            client(http).post("/batch_jobs", {"backend_type_id": 7})
    same(http.sent, [("POST", "/batch_jobs")])
    same(words(broker), ["take fixture-host"])


def test_fresh_read_with_boolean_id_does_not_identify_batch_one(broker: Path) -> None:
    class WrongIdentity(Http):
        def request(self, method: str, url: str, **options: Any) -> Response:
            self.sent.append((method, url.removeprefix(qi_platform.HOST)))
            if method == "POST":
                return Response({"id": 1})
            return Response({"items": [{"id": True, "status": "queued"}], "pages": 1})

    http = WrongIdentity()
    with qi_submit_lease.session():
        qi_submit_lease.take()
        same(client(http).post("/batch_jobs", {"backend_type_id": 7}), {"id": 1})
    same(words(broker), ["take fixture-host"])


@pytest.mark.parametrize("flag", [None, 0, "", [], "false"])
def test_malformed_backend_hardware_flag_refuses_before_any_write(
    broker: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, flag: Any
) -> None:
    class WrongHardwareFlag(Http):
        def request(self, method: str, url: str, **options: Any) -> Response:
            answer = super().request(method, url, **options)
            if url.endswith("/backend_types/7"):
                answer.payload["is_hardware"] = flag
            return answer

    http = WrongHardwareFlag()
    route(monkeypatch, http, lambda *_args, **_kwargs: qi_platform.Client().post("/batch_jobs", {}))
    with pytest.raises(qi_platform.PlatformError, match="is_hardware"):
        qi_platform_leased.submit(tmp_path, 7, "fixture approval")
    same(writes(http), [])
    same(words(broker), [])


@pytest.mark.parametrize("reported_id", [1, "7", None])
def test_backend_lease_classification_must_name_the_requested_type(
    broker: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, reported_id: Any
) -> None:
    class WrongBackendId(Http):
        def request(self, method: str, url: str, **options: Any) -> Response:
            answer = super().request(method, url, **options)
            if url.endswith("/backend_types/7"):
                answer.payload.update(id=reported_id, is_hardware=False)
            return answer

    http = WrongBackendId()
    route(monkeypatch, http, lambda *_args, **_kwargs: qi_platform.Client().post("/batch_jobs", {}))
    with pytest.raises(qi_platform.PlatformError, match="requested backend type"):
        qi_platform_leased.submit(tmp_path, 7, "fixture approval")
    same(writes(http), [])
    same(words(broker), [])


@pytest.mark.parametrize(("first_flag", "second_flag"), [(False, True), (True, False)])
def test_repeated_backend_classification_cannot_change_inside_a_submission(
    broker: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, first_flag: bool, second_flag: bool
) -> None:
    class FlippingType(Http):
        def __init__(self) -> None:
            super().__init__()
            self.flags = iter((first_flag, second_flag))

        def request(self, method: str, url: str, **options: Any) -> Response:
            answer = super().request(method, url, **options)
            if url.endswith("/backend_types/7"):
                answer.payload["is_hardware"] = next(self.flags)
            return answer

    http = FlippingType()

    def inner(*_args: Any, **_kwargs: Any) -> Any:
        made = qi_platform.Client()
        made.get("/backend_types/7")
        return made.post("/batch_jobs", {"backend_type_id": 7})

    route(monkeypatch, http, inner)
    with pytest.raises(qi_platform.PlatformError, match="hardware flag changed"):
        qi_platform_leased.submit(tmp_path, 7, "fixture approval")
    same(writes(http), [])
    same(words(broker), TAKE_RELEASE if first_flag else [])


def test_classification_failure_latches_the_refusal_even_when_caught(
    broker: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    class WrongLaterId(Http):
        def request(self, method: str, url: str, **options: Any) -> Response:
            answer = super().request(method, url, **options)
            if url.endswith("/backend_types/7") and len(self.sent) > 1:
                answer.payload["id"] = 1
            return answer

    http = WrongLaterId()
    route(monkeypatch, http, lambda *_, **__: None)
    with qi_platform_leased.leased_submission(7):
        made = qi_platform.Client()
        with pytest.raises(qi_platform.PlatformError, match="requested backend type"):
            made.get("/backend_types/7")
        with pytest.raises(qi_platform.RequestNotDispatched, match="backend classification"):
            made.post("/batch_jobs", {"backend_type_id": 7})
    same(writes(http), [])
    same(words(broker), TAKE_RELEASE)
