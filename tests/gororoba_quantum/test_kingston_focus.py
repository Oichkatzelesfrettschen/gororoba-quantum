"""No network. Exercise the exact bank, control law and single-use dispatch."""

from __future__ import annotations

import argparse
import io
import json
import math
from pathlib import Path
from types import SimpleNamespace as NS
from typing import Any

import numpy as np
import pytest
from qiskit import qpy

import kingston_contrast as k
import kingston_focus as f
from kingston_windows import Refusal


def expect(ok: bool) -> None:
    if not ok:
        raise AssertionError("unexpected focus result")


def synthetic(effect: float, common: bool = False) -> dict[str, dict[str, k.Bits]]:
    out = {}
    for name in k.ORDER:
        _, _, d, _, i, b, a, p = name.split("-")
        if a == "read":
            bits = np.full(k.SHOTS, 63 * int(b), dtype=np.uint8)
        else:
            phase = -0.14 * int(d) + (effect if d == "16" and (i == "0" or common) else 0)
            if d == "0" and name.startswith("copy1-"):
                phase = math.pi / 2
            mean = (-1) ** int(p) * 0.86 * (math.cos if a == "x" else math.sin)(phase) - 0.066
            count = round(k.SHOTS * (1 - mean) / 2)
            bits = ((np.arange(k.SHOTS) * count % k.SHOTS) < count).astype(np.uint8)
        out[name] = {reg: bits for reg in k.REGS}
    return out


def test_programs() -> None:
    qs = qpy.load(io.BytesIO(k.archive()))
    expect([q.name for q in qs] == k.ORDER and len(set(k.ORDER)) == 44)
    for q in qs:
        _, _, d, _, idle, *_ = q.name.split("-")
        expect(q.count_ops().get("cz", 0) == 3 * int(d) * (1 - int(idle)))
        expect(q.count_ops().get("delay", 0) == 6 * int(d) * int(idle))
        actual = {q.find_bit(s.clbits[0]).index: q.find_bit(s.qubits[0]).index for s in q.data if s.name == "measure"}
        expect([actual[j] for j in range(18)] == [i for path in k.PATHS for i in path])


def test_signed_reading() -> None:
    data = synthetic(-0.344)
    expect(k.analyze(data)["status"] == "negative")
    expect(k.analyze(synthetic(0.344))["status"] == "positive")
    expect(k.analyze(synthetic(0.344, True))["status"] == "unresolved")
    expect(k.analyze(synthetic(0))["status"] == "unresolved")
    opposite = synthetic(0.344)
    expect(k.analyze({n: (data if n.startswith("copy0") else opposite)[n] for n in data})["status"] == "unresolved")
    data[k.ORDER[1]][k.REGS[0]] = np.repeat(np.array([0, 1], np.uint8), k.SHOTS // 2)
    expect(k.analyze(data)["status"] == "withheld")
    with pytest.raises(Refusal):
        k.analyze(dict(reversed(list(data.items()))))
    data[k.ORDER[0]][k.REGS[1]] = np.zeros(7, dtype=np.uint8)
    with pytest.raises(Refusal):
        k.analyze(data)


def test_precision() -> None:
    expect(math.isinf(k.bound(0.001)))
    sufficient = k.bound(0.85 - k.disk(0.025) - k.disk(0.1)) + k.bound(0.85, 0.1)
    expect(0.2861 < sufficient < 0.2862)
    expect(0.3870 < k.bound(0.65 - k.disk(0.025) - k.disk(0.1)) + k.bound(0.65, 0.1) < 0.3872)
    table = dict.fromkeys(k.ORDER, 2e-6)
    f.paired(table)
    table[k.ORDER[1]] += 4e-9
    with pytest.raises(Refusal):
        f.paired(table)


def test_budget_and_screen(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(f.live, "_instance_hash", lambda _: "scope")
    usage = dict(usage_remaining_seconds=85, instance_id="test", usage_limit_seconds=600, usage_limit_reached=False)
    svc = NS(usage=lambda: usage, active_instance=lambda: "test", jobs=lambda **kw: [])
    svc.instances = lambda: [dict(crn="test", plan="premium")]
    with pytest.raises(Refusal, match="entitlement"):
        f.quota(svc, "scope", 85)
    svc.instances = lambda: [dict(crn="test", plan="open")]
    expect(f.quota(svc, "scope", 85) == 85)
    usage["usage_remaining_seconds"] = 84
    with pytest.raises(Refusal):
        f.quota(svc, "scope", 85)
    svc.jobs = lambda **kw: [1]
    with pytest.raises(Refusal):
        f.quota(svc, "scope", 60)
    with pytest.raises(Refusal):
        f.health(NS(qubit_property=lambda wire, key: (0.12 if wire == 66 else 0.01,)))
    with pytest.raises(Refusal):
        f.verify_debit(dict(remaining=100, submission=dict(charge=16, remaining=85)))


def test_attempt_once(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    owner, dry, run = [tmp_path / k for k in ("owner", "dry", "run")]
    for folder in (owner, dry, run):
        folder.mkdir()
    target = dict(instance="test", calibration="test")
    binding = dict(target=target, source=f.sources())
    args = argparse.Namespace(
        reviewed_record=owner,
        approved_record=dry,
        pre_send_check=f.CHECK,
        reviewed_sha256="1" * 64,
        approved_record_sha256="2" * 64,
    )
    r: dict[str, Any] = dict(binding=binding, remaining=100, tags=["recovery"])
    calls = []

    def attempt(items: Any) -> None:
        calls.append(items)
        expect((tmp_path / f.MARKER).exists() and (owner / f.live.APPROVAL_CONSUMED_FILE).exists())
        raise TimeoutError

    monkeypatch.setattr(f.ks, "held_lock", lambda: tmp_path)
    monkeypatch.setattr(f, "snapshot", lambda *_: (None, target))
    monkeypatch.setattr(f, "approved", lambda *_: None)
    monkeypatch.setattr(f, "prepare", lambda *_: NS(run=attempt))
    monkeypatch.setattr(f, "quota", lambda *_: 100)
    monkeypatch.setattr(f, "current", lambda *_: None)
    monkeypatch.setattr(f.live, "pre_send_check", lambda *_: None)
    with pytest.raises(TimeoutError):
        f.execute(args, None, run, r, [])
    expect(json.loads((run / "record.json").read_bytes())["state"] == "attempting")
    with pytest.raises(Refusal):
        f.execute(args, None, run, r, [])
    expect(len(calls) == 1)


def timing(name: str) -> dict[str, Any]:
    ticks = 17 * int(name.split("-")[2])
    pulses = "\n".join(f"main,sx_{w},Qubit {w},{t},8,play" for w, *_ in k.PATHS for t in (1139, 1147 + ticks))
    if name.split("-")[4] == "0":
        pulses += "".join(
            f"\nmain,cz_{u}_{v},Qubit {q},{t},17,play"
            for u, v, *_ in k.PATHS
            for q in (u, v)
            for t in range(1147, 1147 + ticks, 17)
        )
    return dict(circuit_duration=1900 + ticks, timing=pulses)


def options(run: Path) -> dict[str, Any]:
    return dict(
        default_shots=k.SHOTS,
        max_execution_time=f.LIMIT,
        environment=dict(job_tags=f.tags(run.name)),
        execution=dict(
            rep_delay=f.DELAY, init_qubits=True, stretch_values=False, scheduler_timing=True, meas_type="classified"
        ),
        twirling=dict(enable_gates=False, enable_measure=False),
        dynamical_decoupling=dict(enable=False),
        experimental={},
    )


def test_archive_replay(tmp_path: Path) -> None:
    from qiskit.primitives import BitArray, DataBin, PrimitiveResult, SamplerPubResult

    calibration = "2026-01-01T00:00:00Z"
    stamps = [f"2026-01-01T00:00:{second:02d}Z" for second in (1, 2, 3, 16, 18)]
    parts = [dict(idx_item=i, size=1) for i in range(k.WIDTH)]
    chunk = dict(start=stamps[2], stop=stamps[3], parts=parts)
    metrics = dict(
        timestamps=dict(created=stamps[0], running=stamps[1], finished=stamps[4]),
        usage=dict(status="complete", qpu_charge_time_seconds=15),
    )
    meta = dict(executor=dict(chunk_timing=[chunk]), shots=k.SHOTS, options=options(tmp_path))
    pubs = []
    for name, regs in synthetic(-0.344).items():
        bits = DataBin(**{reg: BitArray(values[:, None], 6) for reg, values in regs.items()})
        item = dict(circuit_metadata=dict(occurrence=name), compilation=dict(scheduler_timing=timing(name)))
        pubs.append(SamplerPubResult(bits, metadata=item))
    ident = "a" * 20
    raw = f.live.write_raw_result(tmp_path, ident, NS(metrics=lambda: metrics), PrimitiveResult(pubs, meta), k.ORDER)
    folder = tmp_path / "raw" / ident
    entry = dict(
        job_id=ident,
        raw=raw,
        charge=15,
        metrics="job_metrics.json",
        metrics_sha256=f.ks.sha((folder / "job_metrics.json").read_bytes()),
        options_sha256=f.ks.sha(json.dumps(options(tmp_path), sort_keys=True).encode()),
    )
    expect(f.receipt_data(tmp_path, entry, calibration, 12.29)["status"] == "negative")
    scan = folder / "pub_01.json"
    row = json.loads(scan.read_bytes())
    schedule = row["metadata"]["compilation"]["scheduler_timing"]
    schedule["timing"] = schedule["timing"].replace("sx_67,Qubit 67,1139", "sx_67,Qubit 67,1138")
    scan.write_text(json.dumps(row))
    with pytest.raises(Refusal, match="pulse spacing"):
        f.decode((1, k.ORDER[1]), folder=folder, hashes={scan.name: f.ks.sha(scan.read_bytes())})
    schedule["timing"] = timing(k.ORDER[1])["timing"].replace("cz_67_66", "idle")
    scan.write_text(json.dumps(row))
    with pytest.raises(Refusal, match="CZ pulse train"):
        f.decode((1, k.ORDER[1]), folder=folder, hashes={scan.name: f.ks.sha(scan.read_bytes())})
    first = folder / "pub_00.json"
    first.write_bytes(first.read_bytes().replace(k.ORDER[0].encode(), k.ORDER[1].encode(), 1))
    with pytest.raises(Refusal, match="digest"):
        f.receipt_data(tmp_path, entry, calibration, 12.29)
    with pytest.raises(Refusal, match="occurrence"):
        f.decode((0, k.ORDER[0]), folder=folder, hashes={first.name: f.ks.sha(first.read_bytes())})
    with pytest.raises(Refusal, match="settlement"):
        f.verify_times(
            dict(metrics, usage=dict(status="complete", qpu_charge_time_seconds=1)), meta, calibration, 1, 12.29
        )
    parts[-1]["idx_item"] = 0
    with pytest.raises(Refusal, match="chunk"):
        f.verify_times(metrics, meta, calibration, 15, 12.29)
    expect(k.analyze(synthetic(math.pi - 0.01))["status"] == "unresolved")


def test_scientific_controls() -> None:
    from scipy.stats import binom

    n = k.SHOTS
    cutoff = math.ceil(n * k.disk(k.ALPHA) / math.sqrt(2))
    expect(2 * binom.sf(n + cutoff - 1, 2 * n, 0.5) < k.ALPHA / 16)
    expect(2 * binom.sf(math.ceil((n + cutoff) / 2) - 1, n, 0.5) > k.ALPHA / 16)
    data = synthetic(-0.344)
    for name, row in data.items():
        if "-read-" not in name:
            row[k.REGS[0]] = row[k.REGS[0]] * np.uint8(63)
    expect(k.analyze(data)["status"] == "negative")
    name = k.ORDER[0]
    data[name][k.REGS[0]][: n - k.MINIMUM] = 1
    expect(k.analyze(data)["status"] == "negative")
    data[name][k.REGS[0]][n - k.MINIMUM] = 1
    expect(k.analyze(data)["status"] == "withheld")
    data = synthetic(-0.344)
    for name in k.ORDER:
        if name.startswith("copy1-scan-0-") and "-y-" in name:
            data[name][k.REGS[0]] ^= 1
    expect(k.analyze(data)["status"] == "withheld")
    data = synthetic(-0.344)
    data[k.ORDER[1]][k.REGS[2]] = np.repeat(np.array([0, 1], np.uint8), n // 2)
    expect(k.analyze(data)["status"] == "withheld")
    other = synthetic(-1.3)
    expect(
        k.analyze({key: (data if key.startswith("copy1") else other)[key] for key in data})["status"] == "unresolved"
    )


def test_order_drift() -> None:
    data = synthetic(0)
    for j, name in enumerate(k.ORDER):
        if "-read-" in name:
            continue
        peer = k.ORDER.index(name[:-1] + str(1 - int(name[-1])))
        expect(abs(peer - j) == 1 and (peer > j) == (int(name[-1]) == int(name[4])))
        if int(name.split("-")[2]) > 0:
            _, _, d, _, _, _, axis, polarity = name.split("-")
            mean = (-1) ** int(polarity) * 0.86 * (math.cos if axis == "x" else math.sin)(0.14 * int(d))
            count = round(k.SHOTS * ((1 - mean) / 2 + (j - 21.5) * 0.0015))
        else:
            count = int(data[name][k.REGS[0]].sum()) + round((j - 21.5) * 0.0015 * k.SHOTS)
        data[name][k.REGS[0]] = ((np.arange(k.SHOTS) * count % k.SHOTS) < count).astype(np.uint8)
    expect(k.analyze(data)["status"] == "unresolved")


def test_binding(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    bank = k.archive()
    (tmp_path / "reference.qpy").write_bytes(bank)
    payload = json.dumps(dict(state="planned", binding=f.POLICY)).encode()
    (tmp_path / "record.json").write_bytes(payload)
    h = f.ks.sha(payload)
    f.approved(tmp_path, h, f.POLICY)
    with pytest.raises(Refusal):
        f.approved(tmp_path, h, dict(f.POLICY, shots=1))
    with pytest.raises(Refusal):
        f.approved(tmp_path, "a" * 64, f.POLICY)
    f.live.consume_approval(tmp_path, "run")
    with pytest.raises(Refusal):
        f.approved(tmp_path, h, f.POLICY)
    monkeypatch.setattr(f.ks, "held_lock", lambda: tmp_path)
    (tmp_path / f.MARKER).write_text(json.dumps(dict(reviewed=h)))
    (tmp_path / "record.json").write_text(json.dumps(dict(reviewed="f" * 64)))
    with pytest.raises(Refusal, match="reservation"):
        f.recover(tmp_path)


def probability(q: Any) -> tuple[str, float]:
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector

    local = QuantumCircuit(2)
    count = 0
    for op in q.data:
        wires = [q.find_bit(bit).index for bit in op.qubits]
        if op.name in ("barrier", "measure") or not set(wires).intersection((67, 66)):
            continue
        if op.name == "delay":
            expect(op.operation.duration == 17 and op.operation.unit == "dt")
            continue
        local.append(op.operation, [(67, 66).index(w) for w in wires])
        if op.name == "cz":
            count += 1
            local.rz(0.17 - (0.41 if count == 16 else 0), 0)
    return q.name, float(Statevector.from_instruction(local).probabilities([0])[1])


def test_archive_sign() -> None:
    qs = qpy.load(io.BytesIO(k.archive()))
    inputs = f.parallel.ordered_map(probability, qs)
    data = {}
    for name, p in inputs:
        count = round(k.SHOTS * p)
        bits = ((np.arange(k.SHOTS) * count % k.SHOTS) < count).astype(np.uint8)
        if "-read-" in name:
            bits *= np.uint8(63)
        data[name] = dict.fromkeys(k.REGS, bits)
    out = k.analyze(data)
    expect(all(abs(r["active"] + 0.41) < 0.002 and abs(r["idle"]) < 0.002 for r in out["copies"][k.REGS[0]]))
    expect(out["status"] == "negative" and all(abs(r["rad"] + 0.41) < 0.002 for r in out["copies"][k.REGS[0]]))


def test_completion_gap(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    locks = tmp_path / "locks"
    locks.mkdir()
    run = tmp_path / "settlement"
    run.mkdir()
    digest = "c" * 64
    tag = f.tags(run.name)
    ident = "j" * 20
    svc = NS(
        backends=lambda: [], active_instance=lambda: "fixture", jobs=lambda **kw: [NS(tags=tag, job_id=lambda: ident)]
    )
    record = dict(
        started=run.name,
        reviewed=digest,
        tags=tag,
        state="submitted",
        submission=dict(complete=True, job_id=ident),
        binding=dict(
            policy=f.POLICY,
            source=f.sources(),
            versions=f.ks.client_versions(),
            target=dict(instance=f.live._instance_hash(svc)),
        ),
    )
    f.live.write_json(run, record)
    (run / "reference.qpy").write_bytes(k.archive())
    f.live.consume_approval(locks, run.name, f"kingston-{digest}.json")
    f.live.consume_approval(locks, run.name, f.MARKER, dict(reviewed=digest, tags=tag, reserved=f.LIMIT))
    monkeypatch.setattr(f.ks, "held_lock", lambda: locks)
    monkeypatch.setattr(f.ks.ibm_account, "open_service", lambda: svc)
    events = []
    monkeypatch.setattr(f, "check", lambda path: events.append("check"))
    monkeypatch.setattr(f, "collect", lambda *args: events.append("collect"))
    f.recover(run)
    expect(events == ["check", "collect", "check"] and (locks / f"kingston-settled-{digest}.json").exists())
