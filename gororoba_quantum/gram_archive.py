"""Join a retained single-group IBM Gram job to its four-bit registers. Read-only and offline."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np

import pathion_gram_moment_tower as tower
from gram_decoder import require, words_to_indices


@dataclass(frozen=True)
class Archive:
    job: str
    backend: str
    shots: int
    layouts: list[list[int]]
    digests: dict[str, str]
    samples: dict[str, np.ndarray]
    isolated: str
    transfer: bool


def registers(row: dict[str, Any], names: list[str], shots: int) -> np.ndarray:
    require(len(names) == len(set(names)) > 0 and set(row["registers"]) == set(names), "register mismatch")
    arrays = []
    for name in names:
        reg = row["registers"][name]
        require({"bitstrings", "num_bits", "num_shots"} <= reg.keys(), "missing register field")
        words = reg["bitstrings"]
        require(
            isinstance(words, list) and reg["num_bits"] == 4 and reg["num_shots"] == len(words) == shots,
            "wrong exposure",
        )
        arrays.append(words_to_indices(words))
    return np.stack(arrays)


def read(run: Path) -> Archive:
    try:
        return _read(run)
    except (KeyError, TypeError, IndexError, AttributeError) as error:
        raise ValueError("malformed Gram acquisition") from error


def read_standalone(run: Path) -> Archive:
    """Admit the packed 512-shot surface only through an explicit reader."""
    return _read(run, standalone=True)


def read_retention(run: Path) -> Archive:
    """Bind the rotated basis and its single isolated circuit explicitly."""
    return _read(run, retention=True)


def _read(run: Path, *, standalone: bool = False, retention: bool = False) -> Archive:
    root = run.resolve(strict=True)
    digests = {}

    def load(name: str, expected: str = "") -> Any:
        file = (root / name).resolve(strict=True)
        require(file == root / name, "redirected run file")
        raw = file.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        if not name.startswith("raw/") or name.endswith("acquisition-index.json"):
            digests[name] = digest
        else:
            require(digest == expected, "digest mismatch: " + name)
        return json.loads(raw)

    plan = load("record.json")
    info, data = load("collect.json")
    (group,) = plan["groups"]
    (receipt,) = plan["submission"]["jobs"]
    job = data["job_id"]
    shots = plan["shots"]
    require(type(shots) is int and shots > 0 and shots & (shots - 1) == 0, "expected power-of-two exposure")
    require(
        re.fullmatch("[a-z0-9]+", job) is not None
        and plan["state"] == "submitted"
        and info["submission_complete"] is True
        and job == receipt["job_id"]
        and list(info["jobs"]) == [job],
        "job binding",
    )
    family = group["group"]
    if retention:
        import gram_retention

        require(
            family == gram_retention.FAMILY
            and shots == gram_retention.SHOTS
            and len(group["replicas"]) == gram_retention.WIDTH
            and group["backend"] == "ibm_kingston"
            and plan["policy"]["isolated_reference"] is True
            and receipt["shots"] == shots
            and receipt["pubs"] == plan["execution_pubs"],
            "retention acquisition",
        )
    transfer = family == "pathion_gram_transfer"
    require(
        (retention or transfer or family == "pathion_gram_moment_basis")
        and family == data["group"]
        and data["backend"] == group["backend"],
        "unsupported group",
    )
    if standalone:
        require(
            transfer
            and shots == 512
            and group["backend"] == "ibm_kingston"
            and plan["policy"]["isolated_reference"] is False
            and receipt["shots"] == shots
            and receipt["pubs"] == plan["execution_pubs"],
            "wrong standalone acquisition",
        )
    layouts = [x["initial_layout"] for x in group["replicas"]]
    width = len(layouts)
    require(width > 0 and len({q for row in layouts for q in row}) == 4 * width, "overlapping layouts")
    sites = []
    for j, rep in enumerate(group["replicas"]):
        require(
            rep["index"] == j
            and rep["prefix"] == f"r{j}_"
            and len(layouts[j]) == 4
            and sorted(layouts[j]) == sorted(rep["physical_qubits"]),
            "replica binding",
        )
        sites.append(rep["physical_qubits"])
    base = f"raw/{job}/"
    idx = load(base + "acquisition-index.json")
    pubs = plan["execution_pubs"]
    files = {f"pub_{i:02d}.json" for i in range(len(pubs))}
    require(
        idx["job_id"] == job
        and set(idx["files"]) == files | {"result_metadata.json"}
        and {f.name for f in (root / base).glob("pub_*.json")} == files,
        "incomplete archive",
    )
    require(load(base + "result_metadata.json", idx["files"]["result_metadata.json"])["shots"] == shots, "metadata")
    members = {m["name"]: m for m in group["members"]}
    blocks = tower.basis_blocks()
    isolated = blocks[0].name + "_p2_isolated"
    keys = {b.name + f"_p{i}" for b in blocks for i in (1, 2)}
    if not standalone:
        keys.add(isolated)
    if retention:
        keys, isolated = gram_retention.names()
    if transfer:
        keys.update(("gram_readout_0", "gram_readout_1"))
    require(
        keys == members.keys() == data["executed"].keys() and len(group["members"]) == len(pubs) == len(keys),
        "membership",
    )
    require(len({p["name"] for p in pubs}) == len(pubs), "duplicate PUB")
    summary = data["measured_statistics"]["summary_per_replica"]
    require(len(summary) == width, "summary size")
    samples = {}
    for i, pub in enumerate(pubs):
        (component,) = pub["components"]
        key = component["member"]
        ref = key == isolated
        size = 1 if ref else width
        m = members[key]
        executed = data["executed"][key]
        require(
            key not in samples
            and component["group"] == family
            and sorted(component["physical_qubits"]) == sorted(q for site in sites[:size] for q in site)
            and component["reference"] is ref
            and m["reference"] is ref
            and m["replica_qubits"] == sites[:size]
            and m["replica_prefixes"] == [f"r{j}_" for j in range(size)],
            "member binding",
        )
        names = [f"g0_r{j}_c" for j in range(size)]
        require(component["registers_by_replica"] == [[name] for name in names], "register order")
        file = f"pub_{i:02d}.json"
        row = load(base + file, idx["files"][file])
        require(
            row["pub_index"] == i
            and row["pub_name"] == pub["name"] == executed["pub"]
            and executed["shots"] == shots
            and executed["calibration_changed_during_shots"] is False,
            "execution binding",
        )
        x = registers(row, names, shots)
        for j, (series, hist) in enumerate(zip(x, data["measured"][key], strict=True)):
            counts = np.bincount(series, minlength=16)
            require(
                len(hist) == 16 and np.allclose(counts / shots, hist, rtol=0, atol=0.000000501), "histogram mismatch"
            )
            if key.endswith(("_p1", "_p2")):
                require(int(counts[:4].sum()) == shots * summary[j][key], "moment mismatch")
        samples[key] = x
    if transfer or retention:
        for j, row in enumerate(summary):
            for bit in range(4):
                a, b = (int(((samples[f"gram_readout_{v}"][j] >> bit) & 1).sum()) for v in (0, 1))
                require(b - a == shots * row[f"assignment_{bit}"], "assignment mismatch")
    return Archive(job, data["backend"], shots, layouts, digests, samples, isolated, transfer)


def analyze(archive: Archive, excluded: list[int], widths: list[int], detail: bool = False) -> dict[str, Any]:
    """Classify before applying the historical exclusions. Retain all-placement comparisons."""
    from gram_decoder import RULES, decode, diagnostics, scan

    size = len(archive.layouts)
    require(
        len(excluded) == len(set(excluded)) < size and all(type(i) is int and 0 <= i < size for i in excluded),
        "invalid exclusions",
    )
    require(
        all(type(k) is int and 0 < k <= archive.shots for k in widths) and len(set(widths)) == len(widths),
        "invalid widths",
    )
    widths = sorted(set(widths + [archive.shots]))
    if not archive.transfer:
        # Rule 6 of the basis case uses the mean across all first-moment circuits.
        first = [(v < 4).sum(axis=1) for k, v in archive.samples.items() if k.endswith("_p1")]
        exposure = len(first) * archive.shots
        void = [j for j in range(size) if not 2 * exposure <= 5 * sum(int(v[j]) for v in first) <= 3 * exposure]
        require(void == excluded, "basis exclusions differ")
    keep = [j for j in range(size) if j not in excluded]
    totals: dict[str, Any] = {
        name: {str(k): {rule: {"miss": 0, "tie": 0} for rule in RULES} for k in widths} for name in ("all", "eligible")
    }
    patterns = {}
    records: dict[str, list[dict[str, Any]]] = {}
    for block in tower.basis_blocks():
        key = block.name + "_p2"
        m = tower.block_matrix(block)
        # The two determinant products are exact fourth roots of unity.
        aligned = bool(m[0, 0] * m[1, 1] == m[0, 1] * m[1, 0])
        require(aligned == tower.aligned(block), "determinant and tower disagree")
        histograms = []
        for j, words in enumerate(archive.samples[key]):
            counts = np.bincount(words, minlength=16).tolist()
            histograms.append(counts)
            decision = decode(counts)
            windows = scan(words, aligned, widths)
            for width, rows in windows.items():
                for rule, values in rows.items():
                    miss, tie, low, start = values
                    for cohort in ("all", "eligible") if j in keep else ("all",):
                        row = totals[cohort][width][rule]
                        row["miss"] += miss
                        row["tie"] += tie
                        if "min" not in row or low < row["min"]:
                            row.update(min=low, location=[key, j, start])
            for rule, score in zip(RULES, decision.scores, strict=True):
                require(windows[str(archive.shots)][rule][2] == score * (1 if aligned else -1), "scan disagreement")
            if detail:
                records.setdefault(key, []).append(
                    dict(
                        replica=j,
                        walsh=decision.spectrum,
                        labels=decision.labels,
                        abstentions=decision.abstentions,
                        forbidden=decision.forbidden,
                        windows=windows,
                    )
                )
        idle = int((archive.samples[block.name + "_p1"][keep] >> 3).sum())
        patterns[key] = {
            "aligned": aligned,
            "first_idle_ones": idle,
            **diagnostics([histograms[j] for j in keep], aligned),
        }
    result = dict(
        job=archive.job,
        backend=archive.backend,
        digests=archive.digests,
        layouts=archive.layouts,
        excluded=excluded,
        shots=archive.shots,
        patterns=patterns,
        operands=operand_estimates(patterns),
        sensitivity=sensitivity(archive, keep, patterns),
        windows=totals,
    )
    if detail:
        result["cells"] = records
    if archive.transfer:
        import gram_transfer

        summaries = []
        for j in range(size):
            summary = {
                k: int((x[j] < 4).sum()) / archive.shots
                for k, x in archive.samples.items()
                if k.endswith(("_p1", "_p2"))
            }
            for bit in range(4):
                a, b = (int(((archive.samples[f"gram_readout_{v}"][j] >> bit) & 1).sum()) for v in (0, 1))
                summary[f"assignment_{bit}"] = (b - a) / archive.shots
            summaries.append(summary)
        isolated = int((archive.samples[archive.isolated][0] < 4).sum())
        original = gram_transfer.decision(summaries, isolated, archive.shots)
        require(original["excluded"] == excluded, "transfer exclusions differ")
        result["original_status"] = original["status"]
    return result


def sensitivity(archive: Archive, keep: list[int], patterns: dict[str, Any]) -> dict[str, Any]:
    """Stress the fractional estimate on the same labelled data without refitting."""
    bins = {}
    signs = np.array([[(-1) ** (word & mask).bit_count() for word in range(16)] for mask in (12, 15)], dtype=np.int64)
    for k in patterns:
        indices = archive.samples[k][keep]
        bins[k] = signs[:, indices].sum(axis=2)
    weights = operand_weights()

    def evaluate(pair: dict[str, Any]) -> dict[str, Any]:
        # Histograms are summed before forming a ratio, even for leave-one-out subsets.
        estimates = ratios({k: (int(p[0]), int(p[1])) for k, p in pair.items()}, weights)
        diffs = {
            k: abs(v - sum(patterns[key]["aligned"] for key in weights[k]))
            for k, v in estimates.items()
            if v is not None
        }
        return dict(
            unresolved=len(weights) - len(diffs),
            misses=len(weights) - len(diffs) + sum(2 * d >= 1 for d in diffs.values()),
            maximum_error=str(max(diffs.values())) if diffs else None,
        )

    single = [evaluate({k: v[:, i] for k, v in bins.items()}) for i in range(len(keep))]
    omitted = (
        [evaluate({k: v.sum(axis=1) - v[:, i] for k, v in bins.items()}) for i in range(len(keep))]
        if len(keep) > 1
        else []
    )
    halves = []
    if archive.shots >= 2:
        for start in (0, archive.shots // 2):
            halves.append(
                evaluate(
                    {
                        k: signs[:, archive.samples[k][keep, start : start + archive.shots // 2]].sum(axis=(1, 2))
                        for k in patterns
                    }
                )
            )
    return dict(indices=keep, single=single, omitted=omitted, halves=halves)


def operand_weights() -> dict[str, list[str]]:
    library = {tower.pattern_key(b): b.name + "_p2" for b in tower.basis_blocks()}
    return {
        tower.operand_tag(op): [library[tower.pattern_key(b)] for b in tower.blocks(op)] for op in tower.BASIS_SOURCES
    }


def ratios(pairs: dict[str, tuple[int, int]], weights: dict[str, list[str]]) -> dict[str, Fraction | None]:
    positive = {k: Fraction(s, s + h) for k, (s, h) in pairs.items() if s + h > 0}
    return {
        tag: sum((positive[k] for k in keys), Fraction()) if all(k in positive for k in keys) else None
        for tag, keys in weights.items()
    }


def operand_estimates(patterns: dict[str, Any]) -> dict[str, Any]:
    """Count ideal labels and compare two continuous estimates without clipping."""
    weights = operand_weights()
    normalized = ratios({k: (v["walsh"][12], v["walsh"][15]) for k, v in patterns.items()}, weights)
    result = {}
    for tag, keys in weights.items():
        cells = [patterns[k] for k in keys]
        linear = sum(Fraction(w[4] + w[8] + w[12], w[0]) for w in (cell["walsh"] for cell in cells))
        result[tag] = dict(
            ideal=sum(c["aligned"] for c in cells),
            linear=str(linear),
            normalized=str(normalized[tag]) if normalized[tag] is not None else None,
        )
    return result
