"""Challenge phase direction, selector bookkeeping, native programs and acquisition custody."""

import hashlib
import io
import json
from pathlib import Path

import gram_context_check as check
import numpy as np
import pytest
from qiskit import qpy

import gram_context as design
import gram_context_analysis as analysis
import gram_retention
import run_archive
from gram_contrasts import split
from gram_decoder import require

CASE = Path(__file__).resolve().parents[2] / "results/live/2026-12-14T164516.620863Z"
N = design.SHOTS


def ideal() -> dict[str, np.ndarray]:
    return {m.name: np.rint(m.ideal * N).astype(np.int64) for m in design.group().members}


def test_effects() -> None:
    hist = ideal()
    r = analysis.analyze(hist)
    require(
        r["health"] == "pass" and r["directions"]["target_rotated"] == "positive" and len(r["effects"]) == 65, "ideal"
    )
    require(r["effects"]["joint_interaction"]["total"] == 0, "interaction")
    for j in range(16):
        if not j & 4:
            row = hist["joint_" + gram_retention.preparation(j)]
            row[17 * j] -= N // 4
            row[17 * j + 4] += N // 4
    r = analysis.analyze(hist)
    require(r["health"] == "void" and not r["directions"], "failed endpoint")
    require(
        r["effects"]["joint_vs_target_selector"]["total"] == 4 * N and r["effects"]["paired_selector"]["total"] == 0,
        "register order",
    )
    hist = ideal()
    hist["target_xx_" + gram_retention.preparation(0)] = np.roll(hist["target_xx_" + gram_retention.preparation(0)], 1)
    require(analysis.analyze(hist)["health"] == "void", "pulse endpoints")
    hist.popitem()
    with pytest.raises(ValueError, match="roster"):
        analysis.analyze(hist)


def test_split() -> None:
    table = np.eye(16, dtype=np.int64) * N
    table[0, [0, 1, 4, 5]] = [N - 10, 2, 3, 5]
    result = split(table, N)["effects"]
    require(
        [result[k]["total"] for k in ("product", "selector_only", "data_only", "double")] == [10, 6, 4, 10],
        "exclusive errors",
    )
    table[0, 0] += 1
    with pytest.raises(ValueError, match="row"):
        split(table, N)


@pytest.mark.audit
def test_guard() -> None:
    require(0 < check.verify(CASE, CASE, True) <= 70 / 1.36, "cost")
    if json.loads((CASE / "case_meta.json").read_bytes())["approval_quote"] is None:
        with pytest.raises(ValueError, match="case approval"):
            check.verify(CASE, CASE)
    circuits = qpy.load(io.BytesIO(run_archive.read_archive(CASE)))
    pubs = json.loads((CASE / "record.json").read_bytes())["execution_pubs"]
    for c, p in zip(circuits, pubs, strict=True):
        if p["components"][0]["member"].startswith("joint_xx_"):
            del c.data[next(i for i, x in enumerate(c.data) if x.operation.name == "x")]
            break
    with pytest.raises(ValueError, match="selector sequence"):
        check.programs(circuits, pubs)


@pytest.mark.audit
def test_acquisition(tmp_path: Path) -> None:
    plan = json.loads((CASE / "record.json").read_bytes())
    job = "synthetic"
    base = tmp_path / "raw" / job
    base.mkdir(parents=True)
    plan.update(state="submitted", submission=dict(jobs=[dict(job_id=job, backend="ibm_kingston")]))
    (tmp_path / "record.json").write_text(json.dumps(plan))
    files = {}

    def save(name: str, obj: object) -> None:
        raw = json.dumps(obj).encode()
        (base / name).write_bytes(raw)
        files[name] = hashlib.sha256(raw).hexdigest()

    save("result_metadata.json", dict(shots=N))
    data: dict = dict(job_id=job, backend="ibm_kingston", group=design.FAMILY, executed={}, measured={})
    hist = ideal()
    for i, p in enumerate(plan["execution_pubs"]):
        k = p["components"][0]["member"]
        counts = hist[k]
        width = len(counts).bit_length() - 1
        words = [format(j, f"0{width}b") for j, num in enumerate(counts) for _ in range(num)]
        save(
            f"pub_{i:02d}.json",
            dict(
                pub_index=i,
                pub_name=p["name"],
                registers=dict(g0_r0_c=dict(num_bits=width, num_shots=N, bitstrings=words)),
            ),
        )
        data["executed"][k] = dict(
            pub=p["name"], shots=N, calibration="2026-12-14T00:00:00+00:00", calibration_changed_during_shots=False
        )
        data["measured"][k] = [(counts / N).tolist()]
    (base / "acquisition-index.json").write_text(json.dumps(dict(job_id=job, files=files)))
    item = dict(backend="ibm_kingston", kind="static", raw=dict(directory="raw/" + job, files=files))
    (tmp_path / "collect.json").write_text(json.dumps([dict(submission_complete=True, jobs={job: item}), data]))
    require(json.loads(json.dumps(check.report(tmp_path)))["health"] == "pass", "replay")
    (base / "pub_00.json").write_text("{}")
    with pytest.raises(ValueError, match="digest"):
        check.report(tmp_path)


def test_phase_coding() -> None:
    hist = ideal()
    for label in ("e1pie3_x0", "e1mie26_x0", "e1pie3_x1", "e1pie3_x4"):
        key = "target_gt32_" + label
        expected = [0, 2, 13, 15] if label.endswith("x0") else [1, 3, 12, 14]
        require(np.flatnonzero(hist[key + "_rot"]).tolist() == expected, "rotated support")
        require(np.flatnonzero(hist[key + "_comp"]).tolist() == [0, 1, 2, 3, 12, 13, 14, 15], "computational support")
    row = hist["joint_gt32_e1pie3_x0_comp"]
    row[0] += N // 64
    row[1] -= N // 64
    out = analysis.analyze(hist)
    require(
        out["effects"]["joint_minus"]["total"] == N // 32 and out["effects"]["joint_interaction"]["total"] == N // 32,
        "factor orientation",
    )
    require(
        out["effects"]["joint_interaction"]["radius"] == 810 and out["effects"]["joint_minus"]["radius"] == 573,
        "rounding",
    )
    require(out["inside_five_percent"]["joint_vs_read_selector"] and out["measurement_pattern"] is False, "pattern")


def test_mixed_and_adjacent() -> None:
    from gram_contrasts import adjacency

    hist = ideal()
    key = "joint_xx_" + gram_retention.preparation(4)
    hist[key] = np.roll(hist[key], 16)
    require(analysis.analyze(hist)["health"] == "void", "comparator mixed preparation")
    row = adjacency(np.array([0, 0, 4, 4, 0, 0]), 0)
    require(row == dict(errors=2, adjacent=1, numerator=1, denominator_squared=36), "adjacency")


def test_idle_spectator() -> None:
    hist = ideal()
    key = "read_" + gram_retention.preparation(0)
    hist[key] = np.roll(hist[key], 240)
    require(analysis.analyze(hist)["health"] == "void", "spectator")


@pytest.mark.audit
def test_barrier() -> None:
    circuits = qpy.load(io.BytesIO(run_archive.read_archive(CASE)))
    c = circuits[0]
    del c.data[next(i for i, x in enumerate(c.data) if x.operation.name == "measure") - 1]
    with pytest.raises(ValueError, match="terminal barrier"):
        check.programs(circuits, json.loads((CASE / "record.json").read_bytes())["execution_pubs"])
