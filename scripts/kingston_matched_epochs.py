"""Build an offline Kingston paired-epoch bundle and audit executor timing.

The retained archives establish circuit identities and topology. The output
bundle is a reference for a fresh compile and approval, with no provider client.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import Counter
from datetime import datetime
from itertools import pairwise
from pathlib import Path
from typing import Any, NamedTuple

from qiskit import QuantumCircuit, qpy

from run_archive import open_archive

ROOT = Path(__file__).resolve().parents[1]
ECHO = "2026-12-26T055754.280399Z"
ANGLE = "2026-12-27T044443.777443Z"
ARCHIVES = {
    ECHO: "0e9f9fbe3abec5ee42b8000522daf1341e66d599b0ef6d21ecc7896694f574c7",
    ANGLE: "89feb68a5f6df8e0bb547172145093b3a3088e09165ab1c3b0f70a94e0320688",
}
RECORDS = {
    ECHO: "58631918b768798b037e2d3c091effe6ae40c062a6aa5d3c97a564dfe2c279c2",
    ANGLE: "701531194615190d9802c048aebe3550a5730dcd7c49dbdf23d99a33ca5debfe",
}
TIMINGS = {
    ECHO: "69de9bf4d195482f0fcf5d342da28f85be8274d280fcc3ab7604c062a35081b0",
    ANGLE: "4eece628cd19b6e79ec99a425fa28f947a9d7aeeb270461499af2ad2bd85a8c1",
}
COUPLER = frozenset((39, 53))
CORRECTION = 0.14
EPOCHS = 8
MIN_EPOCHS = 6
SHOTS = 512
PUBS_PER_EPOCH = 124
ROTATION_STRIDE = 7


class Publication(NamedTuple):
    family: str
    pair: str
    arm: str
    member: str
    circuit: QuantumCircuit


def corrections(source: QuantumCircuit, angle: float) -> QuantumCircuit:
    """Insert one virtual Z before each archived physical CZ on the target pair."""
    if not math.isfinite(angle):
        raise ValueError("correction angle must be finite")
    result = source.copy_empty_like()
    targets = 0
    for instruction in source.data:
        wires = tuple(source.find_bit(bit).index for bit in instruction.qubits)
        if instruction.operation.name == "cz" and frozenset(wires) == COUPLER:
            result.rz(angle, 53)
            targets += 1
        result.append(instruction.operation, wires, tuple(source.find_bit(bit).index for bit in instruction.clbits))
    if targets != 41 or len(result.data) != len(source.data) + targets:
        raise ValueError(f"{source.name}: expected 41 correction locations")
    return result


def source_data(root: Path, key: str) -> tuple[dict[str, QuantumCircuit], dict[str, Any]]:
    run = root / "results/live" / key
    record_bytes = (run / "record.json").read_bytes()
    if hashlib.sha256(record_bytes).hexdigest() != RECORDS[key]:
        raise ValueError(f"{key}: retained record digest differs")
    record = json.loads(record_bytes)
    if len(record["submission"]["jobs"]) != 1:
        raise ValueError(f"{key}: expected a single retained job")
    (group,) = record["groups"]
    (job,) = record["submission"]["jobs"]
    if group["backend"] != "ibm_kingston" or record["shots"] != 4096:
        raise ValueError(f"{key}: source differs from its Kingston exposure")
    if any(pub["kind"] != "static" or len(pub["components"]) != 1 for pub in record["execution_pubs"]):
        raise ValueError(f"{key}: expected scalar static publications with one packed component")
    expected = [pub["name"] for pub in record["execution_pubs"]]
    if expected != [pub["name"] for pub in job["pubs"]]:
        raise ValueError(f"{key}: executed and planned publication identities differ")
    circuits = qpy.load(open_archive(run, expected_sha256=ARCHIVES[key]))
    if expected != [circuit.name for circuit in circuits]:
        raise ValueError(f"{key}: archived circuit order differs")
    members = [pub["components"][0]["member"] for pub in record["execution_pubs"]]
    if len(set(members)) != len(expected):
        raise ValueError(f"{key}: source member identities are ambiguous")
    data = dict(zip(members, circuits, strict=True))
    raw = run / "raw" / job["job_id"]
    index_path, metadata_path = raw / "acquisition-index.json", raw / "result_metadata.json"
    if any(
        not path.resolve(strict=True).is_relative_to(run.resolve(strict=True)) for path in (index_path, metadata_path)
    ):
        raise ValueError(f"{key}: source timing path escapes the run directory")
    index = json.loads(index_path.read_bytes())
    metadata = metadata_path.read_bytes()
    if (
        index["job_id"] != job["job_id"]
        or hashlib.sha256(metadata).hexdigest() != TIMINGS[key]
        or index["files"]["result_metadata.json"] != TIMINGS[key]
    ):
        raise ValueError(f"{key}: source timing metadata digest differs")
    chunks = json.loads(metadata)["executor"]["chunk_timing"]
    windows = whole_pub_windows(chunks, len(circuits))
    evidence = {
        "run": key,
        "archive_sha256": ARCHIVES[key],
        "record_sha256": RECORDS[key],
        "timing_sha256": TIMINGS[key],
        "placements": [replica["initial_layout"] for replica in group["replicas"]],
        "pubs": len(expected),
        "recorded_distinct_windows": len(set(windows)),
        "recorded_executor_chunks": len(chunks),
    }
    return data, evidence


def selected(root: Path) -> tuple[list[tuple[Publication, Publication]], list[dict[str, Any]]]:
    echo, echo_evidence = source_data(root, ECHO)
    angle, angle_evidence = source_data(root, ANGLE)
    if len(echo_evidence["placements"]) != 5 or angle_evidence["placements"][-1][:2] != [53, 39]:
        raise ValueError("expected five echo placements and the retained 53–39 angle placement")
    pairs: list[tuple[Publication, Publication]] = []
    for kind in ("cplx", "real"):
        for sign in ("minus", "plus"):
            for form in ("c0", *(f"f{i}" for i in range(8))):
                pair = f"{kind}-{sign}-{form}"
                first, second = (f"e1pie26-{kind}-{sign}-{arm}-{form}" for arm in ("off", "on"))
                pairs.append(
                    (
                        Publication("echo", pair, "off", first, echo[first]),
                        Publication("echo", pair, "on", second, echo[second]),
                    )
                )
    for sign in ("minus", "plus"):
        for form_index in range(12):
            pair = f"{sign}-f{form_index}"
            member = f"e1pie26-{sign}-on-f{form_index}-c0"
            circuit = angle[member]
            pairs.append(
                (
                    Publication("angle", pair, "control", member, corrections(circuit, 0.0)),
                    Publication("angle", pair, "corrected", member, corrections(circuit, CORRECTION)),
                )
            )
    for family, bank in (("echo", echo), ("angle", angle)):
        first, second = "read-0-c0", "read-1-c0"
        pairs.append(
            (
                Publication(family, "readout", "0", first, bank[first]),
                Publication(family, "readout", "1", second, bank[second]),
            )
        )
    return pairs, [echo_evidence, angle_evidence]


def manifest(pairs: list[tuple[Publication, Publication]], sources: list[dict[str, Any]]) -> dict[str, Any]:
    pubs: list[dict[str, Any]] = []
    for epoch in range(EPOCHS):
        for position in range(len(pairs)):
            pair_index = (position + ROTATION_STRIDE * epoch) % len(pairs)
            pair = pairs[pair_index]
            ordered = pair if (epoch + pair_index) % 2 == 0 else pair[::-1]
            for item in ordered:
                family, key, arm, member, _ = item
                pubs.append(
                    {
                        "pub_index": len(pubs),
                        "pub_name": f"epoch-{epoch:02d}-{family}-{key}-{arm}",
                        "template_id": f"{family}-{key}-{arm}",
                        "epoch": epoch,
                        "family": family,
                        "pair": key,
                        "arm": arm,
                        "source_member": member,
                        "shots": SHOTS,
                    }
                )
    counts = Counter(row["family"] for row in pubs if row["epoch"] == 0)
    if (
        len(pubs) != EPOCHS * PUBS_PER_EPOCH
        or len(pubs) != len({row["pub_name"] for row in pubs})
        or counts != {"echo": 74, "angle": 50}
    ):
        raise ValueError("the proposed block has missing or duplicated publications")
    shots = len(pubs) * SHOTS
    # The higher of the two observed elapsed-seconds/exposure ratios prices the shot loops.
    per_exposure = max(22.916 / (104 * 4096), 15.767 / (78 * 4096))
    return {
        "schema": "kingston-matched-epochs-design-v1",
        "binding_state": "offline_template",
        "coupler": sorted(COUPLER),
        "corrected_wire": 53,
        "correction_radians": CORRECTION,
        "sources": sources,
        "templates": sum(counts.values()),
        "shots": shots,
        "provisional_seconds_before_additional_chunk_overhead": round(shots * per_exposure, 2),
        "pubs": pubs,
    }


Window = tuple[datetime, datetime]


def moment(value: Any) -> datetime:
    if not isinstance(value, str):
        raise ValueError("executor timestamp must be ISO text")
    parsed = datetime.fromisoformat(value)
    if parsed.utcoffset() is None:
        raise ValueError("executor timestamp requires a timezone")
    return parsed


def whole_pub_windows(chunks: list[dict[str, Any]], count: int) -> list[Window]:
    """Accept scalar items assigned once and wholly to one executor chunk."""
    if count <= 0:
        raise ValueError("a timing binding must name at least one publication")
    covered: dict[int, Window] = {}
    for chunk in chunks:
        start, stop = moment(chunk["start"]), moment(chunk["stop"])
        if start >= stop:
            raise ValueError("executor chunk has a nonpositive duration")
        parts = chunk["parts"]
        if not parts:
            raise ValueError("executor chunk has no publication membership")
        for part in parts:
            index, size = part["idx_item"], part["size"]
            if type(index) is not int or not 0 <= index < count or type(size) is not int or size != 1:
                raise ValueError("executor timing requires valid scalar publication membership")
            if index in covered:
                raise ValueError(f"publication {index} spans multiple executor parts")
            covered[index] = (start, stop)
    if len(covered) != count:
        raise ValueError("executor timing omits publication membership")
    return [covered[index] for index in range(count)]


def timed_epochs(plan: dict[str, Any], executor: dict[str, Any], input_names: list[str]) -> dict[str, Any]:
    """Admit only complete planned epochs whose enclosing windows are disjoint."""
    pubs = plan["pubs"]
    if input_names != [row["pub_name"] for row in pubs] or [row["pub_index"] for row in pubs] != list(range(len(pubs))):
        raise ValueError("runtime program order differs from the bound publication plan")
    expected_count = EPOCHS * PUBS_PER_EPOCH
    if len(pubs) != expected_count or len(input_names) != len(set(input_names)):
        raise ValueError("the publication plan must name each proposed publication once")
    first = {row["template_id"] for row in pubs[:PUBS_PER_EPOCH]}
    for epoch in range(EPOCHS):
        start = epoch * PUBS_PER_EPOCH
        block = pubs[start : start + PUBS_PER_EPOCH]
        if (
            len(first) != PUBS_PER_EPOCH
            or any(row["epoch"] != epoch or row["shots"] != SHOTS for row in block)
            or {row["template_id"] for row in block} != first
        ):
            raise ValueError("every epoch must contain the same complete template set and shot count")
    try:
        windows = whole_pub_windows(executor["chunk_timing"], len(pubs))
    except (ValueError, KeyError, TypeError) as error:
        return {"timing_status": "unresolved", "reason": str(error), "epochs": []}
    grouped: dict[int, list[Window]] = {epoch: [] for epoch in range(EPOCHS)}
    for row, window in zip(pubs, windows, strict=True):
        grouped[row["epoch"]].append(window)
    spans = {
        epoch: (min(start for start, _ in values), max(stop for _, stop in values)) for epoch, values in grouped.items()
    }
    exclusive = [
        (start, stop, epoch)
        for epoch, (start, stop) in spans.items()
        if all(
            epoch == other or stop <= other_start or other_stop <= start
            for other, (other_start, other_stop) in spans.items()
        )
    ]
    return {
        "timing_status": "eligible" if len(exclusive) >= MIN_EPOCHS else "insufficient_disjoint_epochs",
        "candidate_epochs": len(spans),
        "epochs": [
            {"epoch": epoch, "start": start.isoformat(), "stop": stop.isoformat()}
            for start, stop, epoch in sorted(exclusive)
        ],
    }


def paired_line(epochs: list[dict[str, Any]], contrasts: dict[int, float]) -> dict[str, float]:
    """Estimate change over the observed span using actual timestamp midpoints."""
    if len(epochs) < MIN_EPOCHS or len(epochs) != len(contrasts):
        raise ValueError("a time fit requires the eligible epochs and their contrasts")
    if {entry["epoch"] for entry in epochs} != set(contrasts):
        raise ValueError("a time fit requires unique epochs and their contrasts")
    windows = [(moment(row["start"]), moment(row["stop"])) for row in epochs]
    if any(start >= stop for start, stop in windows) or any(
        before[1] > after[0] for before, after in pairwise(windows)
    ):
        raise ValueError("a time fit requires ordered, nonoverlapping execution windows")
    origin = windows[0][0]
    midpoints = [((start - origin) + (stop - origin)).total_seconds() / 2 for start, stop in windows]
    elapsed = midpoints[-1] - midpoints[0]
    values = [contrasts[row["epoch"]] for row in epochs]
    if elapsed <= 0 or any(a >= b for a, b in pairwise(midpoints)) or not all(map(math.isfinite, values)):
        raise ValueError("contrast values and chronological midpoints must be finite and ordered")
    mean_time = sum(midpoints) / len(midpoints)
    mean_value = sum(values) / len(values)
    slope = sum((when - mean_time) * (value - mean_value) for when, value in zip(midpoints, values, strict=True))
    slope /= sum((when - mean_time) ** 2 for when in midpoints)
    return {"elapsed_seconds": elapsed, "slope_per_second": slope, "change_across_observed_span": slope * elapsed}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="checkout holding the pinned archives")
    parser.add_argument("--reference-qpy", type=Path, help="write the unique offline reference templates")
    parser.add_argument("--timing", type=Path, help="JSON with executor metadata and recorded publication names")
    args = parser.parse_args()
    pairs, sources = selected(args.root)
    plan = manifest(pairs, sources)
    if args.reference_qpy:
        programs = []
        for pair in pairs:
            for item in pair:
                copy = item.circuit.copy(name=f"{item.family}-{item.pair}-{item.arm}")
                programs.append(copy)
        with args.reference_qpy.open("xb") as stream:
            qpy.dump(programs, stream)
        plan["reference_qpy_sha256"] = hashlib.sha256(args.reference_qpy.read_bytes()).hexdigest()
    if args.timing:
        binding = json.loads(args.timing.read_bytes())
        plan["time_audit"] = timed_epochs(plan, binding["executor"], binding["pub_names"])
    print(json.dumps(plan, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
