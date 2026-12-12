"""Check fixed gate frames, packing and sensitivity from the retained Kingston twirl-target case."""

from __future__ import annotations

import gzip
import hashlib
import io
import json
import math
import statistics
import sys
from pathlib import Path
from typing import Any

import numpy as np
from qiskit import QuantumCircuit, qpy
from samplomatic.serialization.samplex_serializer import samplex_from_json
from scipy.stats import nct, t

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import adjudicate  # noqa: E402
import heron_crossover as hc  # noqa: E402
import parallel  # noqa: E402

LIVE = ROOT / "results/live"
GATE = LIVE / "2026-11-30T191214.401663Z"
GATE_RECORD = "5fda4666e016303f4a4d563b4c48471a3024795ac54ff2625345404a026bdb76"
XX = LIVE / "2026-11-30T190902.960695Z"


def checked(path: Path, digest: str) -> bytes:
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"digest mismatch: {path.name}")
    return data


def packing(record: dict[str, Any]) -> dict[str, Any]:
    snapshot = checked(
        ROOT / "docs/evidence/heron_platform/targets-v2.json",
        "c6a7c466b4bb3a0e08bd4e99aec17d15db0058cfe67a7027533aa221ba3471b5",
    )
    backend = "ibm_kingston"
    target = json.loads(snapshot)["backends"][backend]
    cuts = record["policy"]
    cal = target["calibration_values"]
    size = target["num_qubits"]

    def errors(name: str) -> dict[tuple[int, ...], float]:
        rows = target["instructions"][name]
        return {
            tuple(args): value
            for args, value in zip(rows["qargs"], rows["error"], strict=True)
            if value is not None and 0 <= value <= 1
        }

    sx, readout, cz = errors("sx"), errors("measure"), errors("cz")
    physical = {(a, b) for a, b in target["coupling"]["edges"]}
    excluded = set(cuts["operator_excluded_qubits"][backend])
    good = {
        q
        for q in range(size)
        if q not in excluded
        and sx.get((q,), math.inf) <= cuts["max_sx_error"]
        and readout.get((q,), math.inf) <= cuts["max_readout_error"]
        and all((cal[key][q] or 0) * 1e6 >= cuts[f"min_{key}_us"] for key in ("t1", "t2"))
    }
    usable = {
        (a, b)
        for a, b in physical
        if {a, b} <= good and max(cz.get((a, b), math.inf), cz.get((b, a), math.inf)) <= cuts["max_cz_error"]
    }
    return {
        "geometry": len(hc.buffered_forks(size, physical, physical)),
        "screened_witness": hc.buffered_forks(size, physical, usable),
    }


def historical_offsets(args: tuple[Path, str, str, str]) -> tuple[list[float], dict[str, dict[str, float]]]:
    """Reconcile ordered real-A outcomes to the retained per-replica summaries."""
    path, record_digest, collect_digest, index_digest = args
    record = json.loads(checked(path / "record.json", record_digest))
    group = json.loads(checked(path / "collect.json", collect_digest))[1]
    rows = group["measured_statistics"]["summary_per_replica"]
    (index_path,) = (path / "raw").glob("*/index.json")
    files = json.loads(checked(index_path, index_digest))["files"]
    arms = []
    for sign in ("minus", "plus"):
        (match,) = [
            (i, pub, component)
            for i, pub in enumerate(record["execution_pubs"])
            for component in pub["components"]
            if component["member"] == f"ckmap_e1pe3_{sign}"
        ]
        i, pub, component = match
        name = f"pub_{i:02d}.json"
        raw = json.loads(checked(index_path.parent / name, files[name]))
        if raw["pub_name"] != pub["name"] or raw["pub_index"] != i:
            raise ValueError("wrong real-A program")
        bits = []
        for (register,), row in zip(component["registers_by_replica"], rows, strict=True):
            reg = raw["registers"][register]
            strings = reg["bitstrings"]
            if (
                reg["num_bits"] != 6
                or reg["num_shots"] != len(strings)
                or any(len(value) != 6 or set(value) - {"0", "1"} for value in strings)
            ):
                raise ValueError("invalid six-bit shot")
            zeros = adjudicate.bit_values(strings) < 32
            if not zeros.size or zeros.mean() != row[f"ckmap_e1pe3_p0_{sign}"]:
                raise ValueError("raw selector mean differs from collection")
            bits.append(zeros)
        arms.append(np.stack(bits))
    return [row["ckmap_e1pe3_contrast"] for row in rows], hc.group_scatter(np.stack(arms), adjudicate.BLOCK_SHOTS)


def sensitivity() -> dict[str, Any]:
    (sparse, xx_groups), (gate, gate_groups) = parallel.ordered_map(
        historical_offsets,
        [
            (
                XX,
                "f307bda0ecdac711a3f7ecd1dcbf7d881ff20baf62b4a02b382875ce61013a92",
                "0670ae0f0cadd507aebbb8a86e6aff43ca81a787ef9e2fe00a479ef0ecc84c97",
                "ca6570e2aff9378c765b28e9801c9b98e995a7dd2181347d7c5320e8bd8f6920",
            ),
            (
                GATE,
                GATE_RECORD,
                "9d284d9cf113ad9df92612c8d5227c705ac01242f3d0c3ac1235d8fb07267e5a",
                "55d48283da27e982802c0fa15814fd2af1f2951f5530aabd6c8362744c8ab680",
            ),
        ],
        min_items=2,
    )
    paired = [x - y for x, y in zip(gate, sparse, strict=True)]
    sd = statistics.stdev(paired)

    def power(n: int) -> float:
        critical = t.ppf(0.975, n - 1)
        shift = 0.015 * math.sqrt(n) / sd
        return float(nct.sf(critical, n - 1, shift) + nct.cdf(-critical, n - 1, shift))

    return {
        "group_shots": adjudicate.BLOCK_SHOTS,
        "xx_groups": xx_groups,
        "gate_groups": gate_groups,
        "paired_mean": statistics.mean(paired),
        "paired_sd": sd,
        "power": {n: power(n) for n in (8, 12, 13, 16, 26)},
        "first_n_80": next(i for i in range(2, 1000) if power(i) >= 0.8),
    }


def replay(record: dict[str, Any]) -> dict[str, Any]:
    manifest = json.loads(
        checked(GATE / "submitted-program.json", "1562cf3a0715d7f5a64d7672e542ac318a157abf5fd5211278393d4f9fffa1b6")
    )
    files = manifest["files"]
    templates = qpy.load(io.BytesIO(checked(GATE / "submitted-isa.qpy", files["templates"]["sha256"])))
    programs = json.loads(gzip.decompress(checked(GATE / "submitted-samplex.json.gz", files["samplexes"]["sha256"])))
    inputs = qpy.load(
        io.BytesIO(checked(GATE / "isa.qpy", "8b96eaa6ccdc6a3dac6a2b60fbbe034aa7fe5d33179faf99d7a78755e8c92fd9"))
    )
    if len(manifest["jobs"]) != 1 or len(programs) != len(templates) or set(programs) != {t.name for t in templates}:
        raise ValueError("expected one job and a unique program per template")
    work: list[tuple[QuantumCircuit, QuantumCircuit]] = []
    for pub, item, template, original in zip(
        record["execution_pubs"], manifest["jobs"][0]["items"], templates, inputs, strict=True
    ):
        if (
            pub["name"] != item["pub"]
            or original.name != item["pub"]
            or template.name != item["template"]
            or [reg.name for reg in original.cregs] != [reg.name for reg in template.cregs]
        ):
            raise ValueError("program order differs")
        base = hc.regions(original)
        for part in base.values():
            hc.require_fork(part)
        for candidate in hc.bind_frames(template, samplex_from_json(programs[template.name])):
            trial = hc.regions(candidate)
            for part in trial.values():
                hc.require_fork(part)
            if list(base) != list(trial):
                raise ValueError("measurement permutation")
            work.extend((base[key], trial[key]) for key in base)
    errors = parallel.ordered_map(hc.operator_error, work, min_items=2)
    return {"comparisons": len(errors), "max_relative_error": max(errors)}


def main() -> None:
    record = json.loads(checked(GATE / "record.json", GATE_RECORD))
    layout, sizing, frames = packing(record), sensitivity(), replay(record)
    groups = sizing["gate_groups"]
    if (
        frames["comparisons"] != 162
        or layout["geometry"] != 16
        or len(layout["screened_witness"]) != 13
        or sizing["first_n_80"] != 40
        or sizing["group_shots"] != 512
        or not groups["contiguous"]["tile_variance"] > groups["interleaved"]["tile_variance"]
    ):
        raise ValueError("retained crossover evidence differs from the design")
    print(json.dumps({"packing": layout, "sensitivity": sizing, "frames": frames}, sort_keys=True))


if __name__ == "__main__":
    main()
