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

from qiskit import QuantumCircuit, qpy
from samplomatic.serialization.samplex_serializer import samplex_from_json
from scipy.stats import nct, t

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import heron_crossover as hc  # noqa: E402
import parallel  # noqa: E402

LIVE = ROOT / "results/live"
GATE = LIVE / "2026-11-30T191214.401663Z"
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
    target = json.loads(snapshot)["backends"]["ibm_kingston"]
    cuts = record["policy"]
    cal = target["calibration_values"]
    size = target["num_qubits"]

    def errors(name: str) -> dict[tuple[int, ...], float]:
        rows = target["instructions"][name]
        return dict(zip(map(tuple, rows["qargs"]), rows["error"], strict=True))

    sx, readout, cz = errors("sx"), errors("measure"), errors("cz")
    physical = {(a, b) for a, b in target["coupling"]["edges"]}
    good = {
        q
        for q in range(size)
        if q not in {0, 1, 2, 3, 4, 16}
        and sx[q,] <= cuts["max_sx_error"]
        and readout[q,] <= cuts["max_readout_error"]
        and all((cal[key][q] or 0) * 1e6 >= cuts[f"min_{key}_us"] for key in ("t1", "t2"))
    }
    usable = {(a, b) for a, b in physical if {a, b} <= good and max(cz[a, b], cz[b, a]) <= cuts["max_cz_error"]}
    return {
        "geometry": len(hc.buffered_forks(size, physical, physical)),
        "screened_witness": hc.buffered_forks(size, physical, usable),
    }


def sensitivity() -> dict[str, Any]:
    def offsets(path: Path, digest: str) -> list[float]:
        group = json.loads(checked(path / "collect.json", digest))[1]
        return [row["ckmap_e1pe3_contrast"] for row in group["measured_statistics"]["summary_per_replica"]]

    sparse = offsets(XX, "0670ae0f0cadd507aebbb8a86e6aff43ca81a787ef9e2fe00a479ef0ecc84c97")
    gate = offsets(GATE, "9d284d9cf113ad9df92612c8d5227c705ac01242f3d0c3ac1235d8fb07267e5a")
    paired = [x - y for x, y in zip(gate, sparse, strict=True)]
    sd = statistics.stdev(paired)

    def power(n: int) -> float:
        critical = t.ppf(0.975, n - 1)
        shift = 0.015 * math.sqrt(n) / sd
        return float(nct.sf(critical, n - 1, shift) + nct.cdf(-critical, n - 1, shift))

    return {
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
    work: list[tuple[QuantumCircuit, QuantumCircuit]] = []
    for pub, item, template, original in zip(
        record["execution_pubs"], manifest["jobs"][0]["items"], templates, inputs, strict=True
    ):
        if pub["name"] != item["pub"] or template.name != item["template"]:
            raise ValueError("program order differs")
        base = hc.regions(original)
        for part in base.values():
            hc.require_fork(part)
        for candidate in hc.bind_frames(template, samplex_from_json(programs[template.name])):
            trial = hc.regions(candidate)
            if list(base) != list(trial):
                raise ValueError("measurement permutation")
            work.extend((base[key], trial[key]) for key in base)
    errors = parallel.ordered_map(hc.operator_error, work, min_items=2)
    return {"comparisons": len(errors), "max_relative_error": max(errors)}


def main() -> None:
    record = json.loads(
        checked(GATE / "record.json", "5fda4666e016303f4a4d563b4c48471a3024795ac54ff2625345404a026bdb76")
    )
    print(
        json.dumps({"packing": packing(record), "sensitivity": sensitivity(), "frames": replay(record)}, sort_keys=True)
    )


if __name__ == "__main__":
    main()
