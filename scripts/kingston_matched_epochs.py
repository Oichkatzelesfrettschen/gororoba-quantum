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
from datetime import datetime, timedelta
from itertools import pairwise
from pathlib import Path
from typing import TYPE_CHECKING, Any, NamedTuple

if TYPE_CHECKING:
    from qiskit import QuantumCircuit

from parallel import ordered_map
from run_archive import open_archive

ROOT = Path(__file__).resolve().parents[1]
ECHO = "2026-12-26T055754.280399Z"
ANGLE = "2026-12-27T044443.777443Z"
PROBE = "2026-12-27T224405.674268Z"
ARCHIVES = {
    PROBE: "e2c6d0e15cbf9fd2132cac09f3b99030f5819af487f8d46c7ea8df0b6f0d4667",
    ECHO: "0e9f9fbe3abec5ee42b8000522daf1341e66d599b0ef6d21ecc7896694f574c7",
    ANGLE: "89feb68a5f6df8e0bb547172145093b3a3088e09165ab1c3b0f70a94e0320688",
}
RECORDS = {
    PROBE: "b009394409719fca4afbabed735838b32d828fc288240f40fe80374662d605ef",
    ECHO: "58631918b768798b037e2d3c091effe6ae40c062a6aa5d3c97a564dfe2c279c2",
    ANGLE: "701531194615190d9802c048aebe3550a5730dcd7c49dbdf23d99a33ca5debfe",
}
TIMINGS = {
    PROBE: "d6bbbb925c5cd7d67f50f71843a219ce2b1a8178f75577e0189ebfe8e9477bf4",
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
SIGNED_WIDTH = 138
TARGET_LAYOUT = [53, 39, 54, 52, 33, 55]
SIGNED_SCHEMA = "kingston-signed-windows-v2"


class Publication(NamedTuple):
    family: str
    pair: str
    arm: str
    member: str
    circuit: QuantumCircuit


def corrections(source: QuantumCircuit, angle: float) -> QuantumCircuit:
    return _insert(source, angle, _locations(source))


def _insert(source: QuantumCircuit, angle: float, positions: list[int]) -> QuantumCircuit:
    """Insert one virtual Z before each archived physical CZ on the target pair."""
    if not math.isfinite(angle):
        raise ValueError("correction angle must be finite")
    from qiskit.circuit import CircuitInstruction
    from qiskit.circuit.library import RZGate

    result = source.copy()
    for i in reversed(positions):
        result.data.insert(i, CircuitInstruction(RZGate(angle), (result.qubits[53],)))
    return result


def _locations(source: QuantumCircuit) -> list[int]:
    if source.num_qubits <= 53:
        raise ValueError(f"{source.name}: expected 41 correction locations")
    first, second = source.qubits[53], source.qubits[39]
    positions = [
        i for i, op in enumerate(source.data) if op.name == "cz" and op.qubits in ((first, second), (second, first))
    ]
    if len(positions) != 41:
        raise ValueError(f"{source.name}: expected 41 correction locations")
    return positions


def angle_pair(item: tuple[str, str, QuantumCircuit]) -> tuple[Publication, Publication]:
    pair, member, circuit = item
    positions = _locations(circuit)
    return (
        Publication("angle", pair, "control", member, _insert(circuit, 0.0, positions)),
        Publication("angle", pair, "corrected", member, _insert(circuit, CORRECTION, positions)),
    )


def source_data(root: Path, key: str) -> tuple[dict[str, QuantumCircuit], dict[str, Any]]:
    from qiskit import qpy

    if key not in RECORDS:
        raise ValueError("unknown Kingston archive")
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
    items = []
    for sign in ("minus", "plus"):
        for form_index in range(12):
            member = f"e1pie26-{sign}-on-f{form_index}-c0"
            items.append((f"{sign}-f{form_index}", member, angle[member]))
    pairs.extend(ordered_map(angle_pair, items, min_items=1))
    for family, bank in (("echo", echo), ("angle", angle)):
        first, second = "read-0-c0", "read-1-c0"
        pairs.append(
            (
                Publication(family, "readout", "0", first, bank[first]),
                Publication(family, "readout", "1", second, bank[second]),
            )
        )
    return pairs, [echo_evidence, angle_evidence]


def check_probe(circuit: QuantumCircuit, paths: list[list[int]], bit: int, depth: int, axis: str) -> None:
    """Check the physical rotations, partner state, barriers and measurements on each replica."""
    turn: list[tuple[str, float | None]] = [("rz", math.pi / 2), ("sx", None), ("rz", math.pi / 2)]
    barrier: tuple[str, float | None] = ("barrier", None)
    measure: tuple[str, float | None] = ("measure", None)
    want: dict[int, list[tuple[str, float | None]]] = {}
    for first, second, *others in paths:
        common: list[tuple[str, float | None]] = [barrier] + [("cz", None)] * depth + [barrier]
        want[first] = turn + common + ([("rz", -math.pi / 2)] if axis == "y" else []) + turn + [barrier, measure]
        want[second] = ([("x", None)] if bit else []) + common + [barrier, measure]
        for q in others:
            want[q] = [barrier] * 3 + [measure]
    got: dict[int, list[tuple[str, float | None]]] = {q: [] for q in want}
    for op in circuit.data:
        wires = [circuit.find_bit(q).index for q in op.qubits]
        if not wires or any(q not in want for q in wires):
            raise ValueError("probe wire outside the layout")
        if op.name == "cz" and wires not in [path[:2] for path in paths]:
            raise ValueError("unexpected probe coupler")
        if op.name == "barrier" and wires not in paths:
            raise ValueError("unexpected probe barrier")
        for q in wires:
            got[q].append((op.name, op.params[0] if op.params else None))
    if got != want:
        raise ValueError("signed axis, depth or partner sequence differs")


def check_registers(item: Publication, paths: list[list[int]]) -> None:
    from qiskit.converters import circuit_to_dag

    circuit = item.circuit
    expected = [(f"g0_r{i}_c", 6) for i in range(len(paths))]
    if [(reg.name, reg.size) for reg in circuit.cregs] != expected or circuit.clbits != [
        bit for reg in circuit.cregs for bit in reg
    ]:
        raise ValueError("incorrect replica registers")
    measured = [
        (circuit.find_bit(op.cargs[0]).index, circuit.find_bit(op.qargs[0]).index)
        for op in circuit_to_dag(circuit, copy_operations=False).named_nodes("measure")
    ]
    if sorted(measured) != list(enumerate(q for path in paths for q in path)):
        raise ValueError("measurement does not match register layout")


def _check_replica(entry: tuple[Publication, list[list[int]]]) -> None:
    check_registers(*entry)


def signed_pairs(root: Path) -> tuple[list[tuple[Publication, Publication]], list[dict[str, Any]]]:
    pairs, sources = selected(root)
    probe, evidence = source_data(root, PROBE)
    if sources[1]["placements"][-1] != TARGET_LAYOUT or evidence["placements"][2] != TARGET_LAYOUT:
        raise ValueError("angle and signed probe require the full target layout")
    for bit in (0, 1):
        for depth in (0, 4, 16):
            pair = f"b{bit}-n{depth}"
            arms = []
            for axis in "xy":
                member = f"direct-{pair}-{axis}"
                circuit = probe[member]
                check_probe(circuit, evidence["placements"], bit, depth, axis)
                arms.append(Publication("probe", pair, axis, member, circuit))
            pairs.append((arms[0], arms[1]))
    pairs.append(
        (
            Publication("probe", "readout", "0", "read-0-c0", probe["read-0-c0"]),
            Publication("probe", "readout", "1", "read-1-c0", probe["read-1-c0"]),
        )
    )
    sources = [*sources, evidence]
    layouts = {}
    for name, source in zip(("echo", "angle", "probe"), sources, strict=True):
        layouts[name] = source["placements"]
        source["registers"] = {f"g0_r{i}_c": path for i, path in enumerate(source["placements"])}
    ordered_map(_check_replica, [(item, layouts[item.family]) for pair in pairs for item in pair])
    return pairs, sources


def manifest(
    pairs: list[tuple[Publication, Publication]], sources: list[dict[str, Any]], *, signed: bool = False
) -> dict[str, Any]:
    pubs: list[dict[str, Any]] = []
    for epoch in range(EPOCHS):
        for position in range(len(pairs)):
            step = min(epoch, EPOCHS - 1 - epoch) if signed else epoch
            pair_index = (position + ROTATION_STRIDE * step) % len(pairs)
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
    width = SIGNED_WIDTH if signed else PUBS_PER_EPOCH
    expected = {"echo": 74, "angle": 50}
    if signed:
        expected["probe"] = 14
    if len(pubs) != EPOCHS * width or len(pubs) != len({row["pub_name"] for row in pubs}) or counts != expected:
        raise ValueError("the proposed block has missing or duplicated publications")
    shots = len(pubs) * SHOTS
    if signed:
        return {
            "schema": SIGNED_SCHEMA,
            "binding_state": "offline_template",
            "target_layout": TARGET_LAYOUT.copy(),
            "correction_radians": CORRECTION,
            "sources": sources,
            "templates": width,
            "shots": shots,
            "pubs": pubs,
        }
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


def signed_windows(plan: dict[str, Any], jobs: list[dict[str, Any]]) -> dict[str, Any]:
    """Check normalized clocks against the locally rebuilt plan. The caller authenticates the jobs."""
    import re

    if plan["schema"] != SIGNED_SCHEMA or len(plan["pubs"]) != EPOCHS * SIGNED_WIDTH or len(jobs) != EPOCHS:
        raise ValueError("expected the signed design and all eight jobs")
    if type(plan["shots"]) is not int or plan["shots"] != EPOCHS * SIGNED_WIDTH * SHOTS:
        raise ValueError("signed plan shot count differs")
    templates = set()
    for j, row in enumerate(plan["pubs"]):
        epoch = j // SIGNED_WIDTH
        if (
            type(row.get("epoch")) is not int
            or row["epoch"] != epoch
            or type(row.get("shots")) is not int
            or row["shots"] != SHOTS
            or type(row.get("pub_index")) is not int
            or row["pub_index"] != j
            or row["template_id"] != f"{row['family']}-{row['pair']}-{row['arm']}"
            or row["pub_name"] != f"epoch-{epoch:02d}-{row['template_id']}"
        ):
            raise ValueError("invalid signed program")
        if not epoch:
            templates.add(row["template_id"])
    seen: set[str] = set()
    epochs = []
    previous = None
    calibration = moment(jobs[0]["calibration"])
    widths = []
    total = 0
    for i, job in enumerate(jobs):
        job_id = job["job_id"]
        if not isinstance(job_id, str) or not re.fullmatch("[a-z0-9]{20}", job_id) or job_id in seen:
            raise ValueError("invalid or repeated job identity")
        seen.add(job_id)
        if (
            job["backend"] != "ibm_kingston"
            or moment(job["calibration"]) != calibration
            or type(job["epoch"]) is not int
            or job["epoch"] != i
            or type(job["shots"]) is not int
            or job["shots"] != SHOTS
            or job["rep_delay"] != 0.00002
        ):
            raise ValueError("job differs from the signed exposure")
        block = plan["pubs"][i * SIGNED_WIDTH : (i + 1) * SIGNED_WIDTH]
        if len(templates) != SIGNED_WIDTH or {p["template_id"] for p in block} != templates:
            raise ValueError("missing or repeated signed program")
        if job["pub_names"] != [p["pub_name"] for p in block]:
            raise ValueError("job program order differs")
        metrics = job["metrics"]
        charge = metrics["usage"]["qpu_charge_time_seconds"]
        if metrics["usage"]["status"] != "complete" or type(charge) is not int or not 2 <= charge <= 10:
            raise ValueError("unsettled or out-of-budget charge")
        total += charge
        stamps = metrics["timestamps"]
        created, running, finished = (moment(stamps[k]) for k in ("created", "running", "finished"))
        chunks = job["executor"]["chunk_timing"]
        if len(chunks) != 1:
            raise ValueError("expected one complete executor chunk per job")
        start, stop = whole_pub_windows(chunks, SIGNED_WIDTH)[0]
        if not (calibration <= created <= running <= start < stop <= finished) or (previous and previous > created):
            raise ValueError("inconsistent or overlapping job clocks")
        if finished - calibration > timedelta(hours=2):
            raise ValueError("stale calibration")
        if charge > math.ceil((finished - running).total_seconds()):
            raise ValueError("charge exceeds running interval")
        previous = finished
        widths.append((stop - start).total_seconds())
        epochs.append({"epoch": i, "start": start.isoformat(), "stop": stop.isoformat()})
    origin = moment(epochs[0]["start"])
    mids = [
        (moment(row["start"]) - origin).total_seconds() + width / 2 for row, width in zip(epochs, widths, strict=True)
    ]
    span = mids[-1] - mids[0]
    if any(b - a > span / 2 for a, b in pairwise(mids)):
        raise ValueError("an isolated gap exceeds half the span")
    if span < 60 or min(widths) < 2.55 or max(widths) > min(10, span / 10):
        raise ValueError("duration or midpoint span outside the design")
    return {"timing_status": "structure_only", "epochs": epochs, "span_seconds": span, "charge_seconds": total}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="checkout holding the pinned archives")
    parser.add_argument("--reference-qpy", type=Path, help="write the unique offline reference templates")
    parser.add_argument(
        "--signed", action="store_true", help="include signed probes and require eight job receipts for timing"
    )
    parser.add_argument("--timing", type=Path, help="JSON with executor metadata and recorded publication names")
    args = parser.parse_args()
    pairs, sources = signed_pairs(args.root) if args.signed else selected(args.root)
    plan = manifest(pairs, sources, signed=args.signed)
    if args.reference_qpy:
        from qiskit import qpy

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
        if args.signed:
            plan["time_audit"] = signed_windows(plan, binding["jobs"])
        else:
            plan["time_audit"] = timed_epochs(plan, binding["executor"], binding["pub_names"])
    print(json.dumps(plan, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
