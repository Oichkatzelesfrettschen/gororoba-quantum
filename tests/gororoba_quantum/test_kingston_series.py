"""Synthetic provider receipts and interruptions exercise the sequential dispatch gate."""

from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace as NS
from typing import Any

import pytest

import kingston_series as series
import kingston_windows as kw


def _expect(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def test_budget() -> None:
    for i in range(9):
        need = 140 - 10 * i
        _expect(kw.reserve([10] * i, need) == need - 60, "unreserved window")
        with pytest.raises(kw.Refusal):
            kw.reserve([2] * i, need - 0.01)
    for bad in [float("nan"), float("inf"), True, -1]:
        with pytest.raises(kw.Refusal):
            kw.reserve([], bad)
    invalid: list[Any] = [[1], [11], [True], [5.0], [2] * 9]
    for charges in invalid:
        with pytest.raises(kw.Refusal):
            kw.reserve(charges, 200)


def test_asymmetric_readout() -> None:
    source = [{"placements": [list(range(50)), list(range(22))]}]

    def risk(p: float) -> float:
        props = NS(qubit_property=lambda q, k: (p if q == 48 and k == "prob_meas0_prep1" else 0.0,))
        return float(kw.screen(props, source)["lower"])

    _expect(risk(0.0947265625) == pytest.approx(0.9540593683849192), "asymmetric risk")
    _expect(risk(0.070068359375) < 0.05, "safe planning case")
    with pytest.raises(kw.Refusal):
        risk(float("nan"))


def test_clock_and_settlement() -> None:
    t = datetime(2026, 1, 1, tzinfo=UTC)

    def at(n: float) -> str:
        return (t + timedelta(seconds=n)).isoformat()

    receipts: list[dict[str, Any]] = []
    for i in range(8):
        a = i * 10
        part = [dict(idx_item=j, size=1) for j in range(142)]
        chunk = dict(start=at(a + 1), stop=at(a + 4), parts=part)
        meta = dict(executor=dict(chunk_timing=[chunk]))
        stamps = dict(created=at(a), running=at(a), finished=at(a + 5))
        usage: dict[str, Any] = dict(status="complete", qpu_charge_time_seconds=5)
        metrics = dict(usage=usage, timestamps=stamps)
        previous = receipts[-1]["finished"] if receipts else None
        receipts.append(kw.window(metrics, meta, at(0), previous, 5))
    _expect(kw.span(receipts) == 70, "wrong midpoint span")
    wide = [row | {"width": 7.1} for row in receipts]
    _expect(not series.timing(wide)["eligible"], "unqualified timing")
    with pytest.raises(kw.Refusal):
        kw.span(receipts[:-1])
    with pytest.raises(kw.Refusal):
        kw.window(metrics, meta, at(0), at(71), 5)
    for key, bad in [("status", "pending"), ("qpu_charge_time_seconds", 6), ("qpu_charge_time_seconds", 5.0)]:
        with pytest.raises(kw.Refusal):
            kw.window(metrics | {"usage": usage | {key: bad}}, meta, at(0), None, 5)
    part[0] = part[1]
    with pytest.raises(kw.Refusal):
        kw.window(metrics, meta, at(0), None, 5)


def test_per_window_counts() -> None:
    import numpy as np
    from qiskit.primitives.containers import BitArray

    def result(n: int) -> Any:
        return NS(data={"c": BitArray(np.full((512, 1), n, dtype=np.uint8), 6)})

    sources = [dict(registers={str(i): [i] * 6 for i in range(n)}) for n in (5, 4, 3)]
    sources[2]["registers"]["2"] = [53, 39, 54, 52, 33, 55]
    block = [dict(family="probe", pair=f"b{b}-n{d}", arm=a) for b in [0, 1] for d in [0, 1, 4, 16] for a in "xy"]
    block.extend([dict(family="echo", pair="science", arm="off")] * 120)
    block.extend(dict(family=f, pair="readout", arm=str(bit)) for f in ["echo", "angle", "probe"] for bit in (0, 1))
    results = []
    for row in block:
        count = {"echo": 5, "angle": 4, "probe": 3}[row["family"]]
        value = 2 * int(row["pair"][1]) if row["pair"].startswith("b") else 63 * int(row["arm"] == "1")
        results.append(NS(data={str(i): result(value).data["c"] for i in range(count)}))
    evidence = kw.check_counts(block, sources, results)
    _expect(evidence["conditional_axes"]["b1-n1"]["x"] == -1, "missing odd CZ correction")
    for index, update, reason in [
        (0, block[1], "duplicate"),
        (-6, dict(pair="science"), "coverage"),
        (-1, dict(arm="2"), "identity"),
    ]:
        bad = block.copy()
        bad[index] = block[index] | update
        with pytest.raises(kw.Refusal, match=reason):
            kw.check_counts(bad, sources, results)
    results[-1].data["0"].array[:, 0] = 0
    with pytest.raises(kw.Refusal, match="assignment"):
        kw.check_counts(block, sources, results)
    results[-1].data["0"].array[:, 0] = 63
    results[0].data["2"].array[:, 0] = 2
    with pytest.raises(kw.Refusal, match="partner"):
        kw.check_counts(block, sources, results)
    for r in results[:2]:
        r.data["2"].array[:, 0] = 0
        r.data["2"].array[:256, 0] = 1
    with pytest.raises(kw.Refusal, match="visibility"):
        kw.check_counts(block, sources, results)


@pytest.mark.parametrize(
    "fault",
    [
        "none",
        "lost",
        "quota",
        "stale",
        "pending",
        "overspend",
        "replay",
        "prior",
        "changed",
        "plan",
        "uppercase",
        "tamper",
        "concurrent",
        "lag",
        "extra",
        "drain",
        "busy",
        "expired",
    ],
)
def test_serial_dispatch(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fault: str) -> None:
    import live_run as live

    monkeypatch.setattr(series.time, "sleep", lambda seconds: None)
    ledger = tmp_path / "ledger"
    ledger.mkdir()
    run = tmp_path / "series"
    run.mkdir()
    dry, owner = tmp_path / "dry", tmp_path / "owner"
    start = datetime.now(UTC) - timedelta(minutes=1)
    events: list[str] = []
    marker = ledger / "ibm-kingston-reserved.json"

    reads = 0

    def usage() -> dict[str, Any]:
        nonlocal reads
        reads += 1
        if fault == "expired" and reads == 2:
            monkeypatch.setattr(series, "datetime", NS(now=lambda tz: start + timedelta(hours=2)))
        return dict(
            instance_id="unit-test",
            usage_limit_seconds=600,
            usage_limit_reached=False,
            usage_remaining_seconds=129
            if fault == "quota" and events or fault == "drain" and reads == 4
            else 140 - (0 if fault == "lag" else events.count("settled") * (6 if fault == "extra" else 5)),
        )

    def pending(limit: int, pending: bool, instance: str) -> list[Any]:
        _expect(limit == 1 and pending and instance == "unit-test", "wrong instance query")
        return [object()] if fault == "busy" or (fault == "concurrent" and events) else []

    service = NS(active_instance=lambda: "unit-test", usage=usage, jobs=pending)
    target = dict(
        instance_sha256_12=live._instance_hash(service),
        calibration=start.isoformat(),
        health={"lower": 0.02, "upper": 0.03},
    )
    monkeypatch.setattr(series, "PLAN", series.sha(b"manifest"))
    binding: dict[str, Any] = dict(
        policy=series.POLICY,
        plan_sha256=series.PLAN,
        target=target,
        source=series.source_hashes(),
        dependencies=series.client_versions(),
        shot_loop_seconds=20.810596352,
        qpy_sha256=series.sha(b"templates"),
    )
    for folder in (dry, owner, run):
        folder.mkdir(exist_ok=True)
        (folder / "plan.json").write_bytes(b"manifest")
        (folder / "reference.qpy").write_bytes(b"templates")
        (folder / "record.json").write_text(json.dumps(dict(state="planned", binding=binding, started=folder.name)))
    args = NS(
        reviewed_record=owner,
        approved_record=dry,
        pre_send_check="true",
        reviewed_sha256=series.sha((owner / "record.json").read_bytes()),
        approved_record_sha256=series.sha((dry / "record.json").read_bytes()),
    )
    if fault == "uppercase":
        args.reviewed_sha256 = args.reviewed_sha256.upper()
    if fault == "plan":
        (owner / "plan.json").write_bytes(b"changed")
    if fault == "prior":
        marker.write_text("{}")
    if fault == "replay":
        live.consume_approval(owner, "prior")
    if fault == "changed":
        (dry / "reference.qpy").write_bytes(b"other")
    monkeypatch.setattr(series, "held_lock", lambda: ledger)

    def snapshot(*args: Any) -> tuple[Any, dict[str, Any]]:
        fresh = target | {"calibration": "other"} if events and fault == "stale" else target
        return NS(backend=None, fetched_at=start.isoformat()), fresh

    monkeypatch.setattr(series, "fresh", snapshot)

    def send(programs: list[Any]) -> Any:
        saved = json.loads((run / "record.json").read_bytes())
        _expect(marker.exists() and (dry / live.APPROVAL_CONSUMED_FILE).exists(), "unspent approval")
        _expect(saved["submission"]["jobs"][-1]["state"] == "attempted", "missing checkpoint")
        _expect(len(events) % 2 == 0, "overlapping jobs")
        events.append("send")
        if fault == "lost":
            raise TimeoutError
        return NS(job_id=lambda: f"{len(events):020d}")

    monkeypatch.setattr(series, "prepare_block", lambda *args: (NS(run=send), []))

    def settle(*args: Any) -> dict[str, Any]:
        _expect(events[-1] == "send", "unpaired settlement")
        if fault == "pending":
            raise kw.Refusal("pending")
        if fault == "tamper":
            marker.write_text(json.dumps({"run": run.name}))
        events.append("settled")
        mid = start + timedelta(seconds=5 * len(events))
        axes = {f"b{b}-n{d}": {"x": 1.0, "y": 0.0} for b in (0, 1) for d in (0, 1, 4, 16)}
        kept = {key: {"x": 512, "y": 512} for key in axes}
        return dict(
            minimum_correct=512,
            conditional_axes=axes,
            kept=kept,
            conditional_phase=[kw.phase_diagnostic(axes, kept, b) for b in (0, 1)],
            physical_sign="withheld pending readout bias qualification",
            charge=11 if fault == "overspend" else 5,
            finished=mid.isoformat(),
            midpoint=mid.isoformat(),
            width=3.0,
        )

    monkeypatch.setattr(series, "receipt", settle)
    record: dict[str, Any] = dict(binding=binding, budget={"remaining": 140})
    plan = {"pubs": [{"pub_name": str(j)} for j in range(1136)], "sources": []}
    bank = series.CircuitBank({}, object())
    if fault == "none":
        series.execute(service, bank, plan, record, run, args)
        _expect(marker.exists(), "early release")
        monkeypatch.setattr(series, "audit_archive", lambda task: True)
        monkeypatch.setattr(series.parallel, "ordered_map", lambda fn, seq: [fn(item) for item in seq])
        series.check_record(run)
        original = (run / "record.json").read_bytes()
        for field in ("debit", "controls", "commitment"):
            altered = json.loads(original)
            first = altered["submission"]["jobs"][0]
            if field == "debit":
                first["after"]["remaining"] = 140
            elif field == "controls":
                first["receipt"].pop("conditional_phase")
            else:
                first["tags"] = []
            (run / "record.json").write_text(json.dumps(altered))
            with pytest.raises((kw.Refusal, KeyError)):
                series.release(run)
            _expect(marker.exists(), "released altered record")
        (run / "record.json").write_bytes(original)
        series.release(run)
        _expect(events == ["send", "settled"] * 8 and not marker.exists(), "wrong order")
        _expect(record["submission"]["complete"] and record["submission"]["charge_seconds"] == 40, "wrong charge")
        _expect(len({r["tags"][-1] for r in record["submission"]["jobs"]}) == 8, "reused tags")
    else:
        with pytest.raises((kw.Refusal, TimeoutError)):
            series.execute(service, bank, plan, record, run, args)
        _expect(
            events.count("send")
            == int(fault not in {"replay", "prior", "changed", "plan", "uppercase", "busy", "expired"}),
            "unexpected send count",
        )
        if events:
            _expect(marker.exists() and not record["submission"]["complete"], "lost reservation")


def test_phase_branches() -> None:
    import math

    def measure(slope: float, magnitude: float = 0.92, n: int = 512, offset: float = 0) -> dict[str, Any]:
        axes = {}
        for depth in (0, 1, 4, 16):
            theta = 0.37 + depth * slope + (offset if depth == 16 else 0)
            axes[f"b0-n{depth}"] = {"x": magnitude * math.cos(theta), "y": magnitude * math.sin(theta)}
        return kw.phase_diagnostic(axes, {k: dict(x=n, y=n) for k in axes}, 0)

    def nonlinear(depth: int) -> dict[str, float]:
        theta = -0.01 * depth - math.pi * depth**2 / 96
        return {"x": 0.92 * math.cos(theta), "y": 0.92 * math.sin(theta)}

    axes = {f"b0-n{d}": nonlinear(d) for d in (0, 1, 4, 16)}
    alias = kw.phase_diagnostic(axes, {key: dict(x=512, y=512) for key in axes}, 0)
    _expect(
        alias["status"] == "conditional only" and alias["radians_per_cz"] + alias["radius"] < -0.07,
        "nonlinear alias must stay conditional",
    )
    for theta in (-0.14, -0.14 + math.pi / 2, 0.14):
        _expect(abs(measure(theta)["radians_per_cz"] - theta) < 1e-12, "failed slope recovery")
        _expect("radians_per_cz" not in measure(theta, offset=math.pi), "long residual")
        _expect("radians_per_cz" not in measure(theta, 0.65, 384), "ambiguous floor")


def test_support_and_item() -> None:
    from qiskit import QuantumCircuit

    import live_run as live

    q = QuantumCircuit(3, 2)
    q.x(2)
    q.x(2)
    q.rz(0.1, 2)
    q.rz(0.2, 2)
    q.cz(2, 0)
    q.measure(0, 1)
    footprint = series.support({"q": q, "other": q})
    _expect(
        set(series.operations(q)) == set(series.operations(footprint)) and len(live._ops(footprint)) == 5,
        "support projection",
    )

    class CircuitItem:
        circuit = q.copy()
        shape: tuple[int, ...] = ()
        circuit_arguments = NS(shape=(0,))

    item = CircuitItem()
    _expect(series.compare_item((item, q)), "identical copy")
    item.circuit.x(0)
    _expect(not series.compare_item((item, q)), "changed item")


def test_receipt(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import numpy as np
    from qiskit import QuantumCircuit
    from qiskit.primitives.containers import BitArray

    class Results(list[Any]):
        metadata: dict[str, Any]

    class CircuitItem:
        shape: tuple[int, ...] = ()
        circuit_arguments = NS(shape=(0,))

        def __init__(self, q: Any) -> None:
            self.circuit = q

    tags = ["series"]
    entry: dict[str, Any] = dict(job_id="a" * 20, tags=tags)
    t = datetime(2026, 1, 1, tzinfo=UTC)
    start = t.isoformat()
    stop = (t + timedelta(seconds=4)).isoformat()
    metrics = dict(
        usage=dict(status="complete", qpu_charge_time_seconds=4),
        timestamps=dict(created=start, running=start, finished=stop),
    )
    opts = dict(
        execution=dict(scheduler_timing=True, stretch_values=False, rep_delay=kw.DELAY, init_qubits=True),
        dynamical_decoupling=dict(enable=False),
        twirling=dict(enable_gates=False, enable_measure=False),
        environment=dict(job_tags=tags),
        max_execution_time=10,
    )
    result = Results()
    parts = [dict(idx_item=i, size=1) for i in range(142)]
    result.metadata = dict(
        shots=512, options=opts, executor=dict(chunk_timing=[dict(start=start, stop=stop, parts=parts)])
    )
    circuits = []
    block = []
    sources = []
    for family, count, size in (("echo", 5, 74), ("angle", 4, 50), ("probe", 3, 18)):
        regs = {f"c{i}": [i, 1, 2, 3, 4, 5] for i in range(count)}
        if family == "probe":
            regs["c2"] = [53, 39, 54, 52, 33, 55]
        sources.append(dict(registers=regs))
        for i in range(size):
            q = QuantumCircuit(1, name=f"{family}-{i}")
            circuits.append(q)
            pair, arm, value = "readout", str(i % 2), 63 * (i % 2)
            if i >= 2:
                pair = "science"
                if family == "probe":
                    bit = (i - 2) // 8
                    depth = (0, 1, 4, 16)[(i - 2) // 2 % 4]
                    pair, arm, value = f"b{bit}-n{depth}", "xy"[i % 2], 2 * bit
            block.append(dict(pub_name=q.name, family=family, pair=pair, arm=arm))
            data = {name: BitArray(np.full((512, 1), value, dtype=np.uint8), 6) for name in regs}
            result.append(
                NS(
                    data=data,
                    metadata=dict(
                        circuit_metadata=q.metadata, compilation={"scheduler_timing": {"circuit_duration": 100}}
                    ),
                )
            )
    post = dict(
        options=opts,
        shots=512,
        twirling=False,
        meas_type="classified",
        circuits_metadata=[q.metadata for q in circuits],
    )
    program = NS(
        meas_level="classified",
        passthrough_data=dict(post_processor=post),
        items=[CircuitItem(q) for q in circuits],
        shots=512,
    )
    execution = NS(init_qubits=True, rep_delay=kw.DELAY, stretch_values=False)
    backend = NS(name=kw.BACKEND, properties=lambda refresh, datetime: NS(last_update_date=t))
    job = NS(
        job_id=lambda: entry["job_id"],
        backend=lambda: backend,
        tags=tags,
        result=lambda timeout: result,
        status=lambda: "DONE",
        properties=lambda: NS(last_update_date=t),
        metrics=lambda: metrics,
        usage=lambda partial: 4.0,
        inputs=dict(quantum_program=program, options=NS(execution=execution, experimental={})),
    )
    service = NS(job=lambda ident: job)
    monkeypatch.setattr(series, "executor_inputs", lambda j: j.inputs)

    def read() -> dict[str, Any]:
        return series.receipt(service, tmp_path, entry, circuits, block, sources, dict(calibration=start), None)

    evidence = read()
    _expect(evidence["minimum_correct"] == 512 and entry["final_charge"] == "4.0", "classified receipt")
    _expect(len(entry["raw"]["files"]) == 143, "incomplete archive")
    entry["receipt"] = evidence
    _expect(series.audit_archive((tmp_path, entry, start, None)), "raw archive")
    with pytest.raises(kw.Refusal, match="archived timing"):
        series.audit_archive((tmp_path, entry | {"receipt": entry["receipt"] | {"width": 3.5}}, start, None))
    with pytest.raises(kw.Refusal, match="chronology"):
        series.audit_archive((tmp_path, entry, start, stop))
    with pytest.raises(kw.Refusal, match="archived settings"):
        series.audit_archive((tmp_path, entry | {"options_sha256": ""}, start, None))
    execution.rep_delay = 0.1
    with pytest.raises(kw.Refusal, match="executor settings"):
        read()
    execution.rep_delay = kw.DELAY
    program.meas_level = "kerneled"
    with pytest.raises(kw.Refusal, match="measurement level"):
        read()
    program.meas_level = "classified"
    backend.properties = lambda refresh, datetime: NS(last_update_date=datetime)
    with pytest.raises(kw.Refusal, match="execution calibration"):
        read()
    backend.properties = lambda refresh, datetime: NS(last_update_date=t)
    program.items.reverse()
    with pytest.raises(kw.Refusal, match="order"):
        read()
    directory = tmp_path / entry["raw"]["directory"]
    changed = json.dumps(metrics | {"extra": 1}).encode()
    (directory / entry["metrics"]).write_bytes(changed)
    index = json.loads((directory / "index.json").read_bytes())
    index["metrics_sha256"][index["metrics"].index(entry["metrics"])] = series.sha(changed)
    (directory / "index.json").write_text(json.dumps(index))
    with pytest.raises(kw.Refusal, match="metrics digest"):
        series.audit_archive((tmp_path, entry, start, None))
    (directory / "result_metadata.json").write_text("{}")
    with pytest.raises(kw.Refusal, match="raw digest"):
        series.audit_archive((tmp_path, entry, start, None))


def test_wrapped_sign() -> None:
    import math

    angles = [0.0, 2.61, 4 * 3.13, 16 * 3.13 + 1.0]
    axes = {f"b0-n{d}": dict(x=math.cos(a), y=math.sin(a)) for d, a in zip([0, 1, 4, 16], angles, strict=True)}
    result = kw.phase_diagnostic(axes, {k: dict(x=512, y=512) for k in axes}, 0)
    _expect(result["status"] == "wrapped interval", "wrapped sign")


def test_wire_options() -> None:
    from contextlib import nullcontext

    opts = dict(init_qubits=True, rep_delay=kw.DELAY, scheduler_timing=True, stretch_values=False)
    params = dict(schema_version="v2.0", options=opts)
    response = NS(
        raise_for_status=lambda: None, json=lambda **kwargs: {"id": "fake", "params": {} if kwargs else params}
    )
    adapter = NS(
        session=NS(get=lambda *args, **kwargs: nullcontext(response)), get_url=lambda name: name, _HEADER_JSON_ACCEPT={}
    )
    job = NS(job_id=lambda: "fake", _api_client=NS(_api=NS(program_job=lambda ident: adapter)))
    _expect(series.executor_inputs(job) == {}, "valid wire options")
    for name in ["scheduler_timing", "stretch_values", "init_qubits"]:
        opts[name] = not opts[name]
        with pytest.raises(kw.Refusal, match="wire settings"):
            series.executor_inputs(job)
        opts[name] = not opts[name]


def test_refresh_reuses_only_static_support(monkeypatch: pytest.MonkeyPatch) -> None:
    import live_run as live
    import qpu_planning

    probe = object()
    bank = series.CircuitBank({}, probe)
    versions = iter([1, 2, 3, 4, 5])
    config = NS(rep_delay_range=[0, 0.001])
    seen: list[int] = []

    def snapshot(*args: Any) -> Any:
        version = next(versions)
        backend = NS(name=kw.BACKEND, target=version, configuration=lambda: config)
        return NS(
            operational=True,
            status_msg="active",
            backend=backend,
            properties=version,
            calibration=datetime.now(UTC).isoformat(),
        )

    def violations(q: Any, snap: Any) -> list[str]:
        _expect(q is probe, "rebuilt static probe")
        seen.append(snap.properties)
        return ["excluded"] if snap.properties == 3 else []

    monkeypatch.setattr(live, "take_snapshot", snapshot)
    monkeypatch.setattr(live, "compiled_violations", violations)
    monkeypatch.setattr(live, "check_target_matches_properties", lambda *args: None)
    monkeypatch.setattr(live, "calibration_values", lambda circuits, target, props: [target, props])
    monkeypatch.setattr(live, "_instance_hash", lambda service: "test")
    monkeypatch.setattr(kw, "screen", lambda props, sources: {"version": props})
    monkeypatch.setattr(qpu_planning, "repetition_delay", lambda backend, delay: delay)
    for version in (1, 2):
        _, target = series.fresh(None, {"sources": []}, bank)
        _expect(target["values"] == [version, version] and target["health"]["version"] == version, "cached target")
    with pytest.raises(kw.Refusal, match="excluded"):
        series.fresh(None, {"sources": []}, bank)
    _expect(seen == [1, 2, 3], "missing support check")
    config.max_experiments = 100
    with pytest.raises(kw.Refusal, match="capacity"):
        series.fresh(None, {"sources": []}, bank)
    config.max_experiments = 142
    monkeypatch.setattr(live, "MAX_JOB_EXECUTIONS", 72703)
    with pytest.raises(kw.Refusal, match="capacity"):
        series.fresh(None, {"sources": []}, bank)


def test_compiled_horizon(monkeypatch: pytest.MonkeyPatch) -> None:
    now = datetime(2026, 1, 1, tzinfo=UTC)
    calibration = (now - timedelta(seconds=7074.195)).isoformat()
    monkeypatch.setattr(series, "datetime", NS(now=lambda tz: now))
    series.require_current(calibration, kw.WINDOWS)
    backend = NS(name=kw.BACKEND, target=object())
    service = NS(backends=lambda: [backend])
    bank = series.CircuitBank({}, object())
    monkeypatch.setattr(series, "fresh", lambda *args: (NS(backend=backend), {"calibration": calibration}))
    monkeypatch.setattr(series.parallel, "ordered_map", lambda fn, seq: [0.002240712])
    with pytest.raises(kw.Refusal, match="insufficient time"):
        series.make_plan(service, {"reference_qpy_sha256": "test"}, bank)


def test_remaining_time_and_plan(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    now = datetime(2026, 1, 1, tzinfo=UTC)
    monkeypatch.setattr(series, "datetime", NS(now=lambda tz: now))
    with pytest.raises(kw.Refusal, match="insufficient time"):
        series.require_current((now - timedelta(seconds=7197.399)).isoformat(), 1, 20.810596352)
    series.check_balance({"remaining": 128.2}, {"remaining": 126.2}, 2)
    with pytest.raises(kw.Refusal, match="debit"):
        series.check_balance({"remaining": 128.2}, {"remaining": 126.19}, 2)
    for remaining, floor in [(8, 125.8), (2, 20.2), (1, 2.6)]:
        cutoff = now - timedelta(hours=2) + timedelta(seconds=floor)
        with pytest.raises(kw.Refusal, match="insufficient time"):
            series.require_current(cutoff.isoformat(), remaining)
        series.require_current((cutoff + timedelta(microseconds=1)).isoformat(), remaining)
    with pytest.raises(kw.Refusal):
        series.require_current((now + timedelta(seconds=1)).isoformat(), 8)
    monkeypatch.setattr(series, "PLAN", series.sha(b"manifest"))
    (tmp_path / "plan.json").write_bytes(b"manifest")
    (tmp_path / "reference.qpy").write_bytes(b"bank")
    target = dict(calibration=now.isoformat(), health=dict(lower=0.03, upper=0.04))
    binding: dict[str, Any] = dict(
        policy=series.POLICY,
        source=series.source_hashes(),
        plan_sha256=series.PLAN,
        qpy_sha256=series.sha(b"bank"),
        dependencies=series.client_versions(),
        shot_loop_seconds=20.810596352,
        target=target,
    )
    record = dict(state="planned", budget={"remaining": 140}, binding=binding)
    path = tmp_path / "record.json"
    path.write_text(json.dumps(record))
    series.check_record(tmp_path)
    for state in ("attempted", "accepted", "settled"):
        submission = dict(complete=False, jobs=[dict(state=state)])
        path.write_text(json.dumps(record | dict(state="partially_submitted", submission=submission)))
        with pytest.raises(kw.Refusal, match="unexpected state"):
            series.check_record(tmp_path)
    pin = binding["dependencies"].pop("ibm-quantum-schemas")
    path.write_text(json.dumps(record))
    with pytest.raises(kw.Refusal, match="dependencies"):
        series.check_record(tmp_path)
    binding["dependencies"]["ibm-quantum-schemas"] = pin
    target["calibration"] = (now - timedelta(hours=2)).isoformat()
    path.write_text(json.dumps(record))
    with pytest.raises(kw.Refusal, match="expired"):
        series.check_record(tmp_path)
