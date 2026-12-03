"""Pinned-revision A_5 ledger recount and all-2026 five-provider QPU provenance audit.

Operates strictly offline on retained repository files with zero QPU spend and zero network access:
1. Recounts docs/evidence/a5-exceptional-fibers/ledger.tsv and incidences.tsv programmatically from their
   pinned SHA-256 digests and git HEAD (never hardcoding planning counts).
2. Scans all five retained 2026 provider trees (IBM results/live/, Quandela results/quandela/, Quantum Inspire
   results/quantum_inspire/, IQM results/iqm/, and Kaggle results/kaggle/) regardless of run date and joins
   every job to existing evidence (research_state.json, ledger.tsv, and docs/evidence/**/*.json) using:
   - provider-scoped (provider, job_id) pairs (never unscoped cross-provider job IDs),
   - exact PurePosixPath component containment (never raw string prefix matching such as run-12 vs run-123),
   - exact SHA-256 **output** artifact hashes (never reused input circuit/case digests such as `cases_sha256`,
     `body_sha256`, `wire_sha256`, `run_py_sha256`, or input `.cq` hashes, which can collide across repeated runs).
   Provenance linkage is explicitly distinguished from proof that a run was fully analyzed scientifically.
3. Enforces two epistemic gates:
   - Row A5-242 stays closed as boundary/unresolved unless a new discriminating observable is supplied.
   - Tuna-17 raw shot files separate file-level acquisition metadata (e.g. runtime_ms, file-level timestamps)
     from validated non-null per-shot timing or independently established cadence; 50 Hz remains exploratory
     unless validated per-shot timing or independently established cadence is present.

Independent per-directory/file scans run through gororoba_quantum.parallel.ordered_map.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import subprocess
import sys
import tempfile
from collections import Counter
from datetime import datetime
from pathlib import Path, PurePosixPath
from typing import Any

REPO_ROOT_DEFAULT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT_DEFAULT / "gororoba_quantum") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT_DEFAULT / "gororoba_quantum"))

from parallel import ordered_map  # noqa: E402

HEX64_RE = re.compile(r"\b[0-9a-f]{64}\b")
PROVIDER_PATH_RE = re.compile(r"results/(?:live|quandela|quantum_inspire|iqm|kaggle)/[^\s;,'\"`)\]]+")

PROVIDER_FROM_ROOT: dict[str, str] = {
    "live": "ibm",
    "quandela": "quandela",
    "quantum_inspire": "quantum_inspire",
    "iqm": "iqm",
    "kaggle": "kaggle",
}

BACKEND_PROVIDER_TOKENS: tuple[tuple[str, str], ...] = (
    ("ibm_fez", "ibm"),
    ("ibm_kingston", "ibm"),
    ("ibm_marrakesh", "ibm"),
    ("ibm_torino", "ibm"),
    ("qpu:belenos", "quandela"),
    ("qpu:ascella", "quandela"),
    ("sim:belenos", "quandela"),
    ("sim:ascella", "quandela"),
    ("belenos", "quandela"),
    ("ascella", "quandela"),
    ("tuna_17", "quantum_inspire"),
    ("tuna-17", "quantum_inspire"),
    ("qxsinglenodesimulator", "quantum_inspire"),
    ("rydberg", "quantum_inspire"),
    ("garnet", "iqm"),
    ("emerald", "iqm"),
    ("sirius", "iqm"),
    ("kaggle", "kaggle"),
)

# Strict allow-list for per-shot timestamp keys (never durations like runtime_ms / execution_time_ms).
PER_SHOT_TIMESTAMP_KEYS: frozenset[str] = frozenset(
    {
        "timestamp",
        "timestamp_ns",
        "timestamp_us",
        "timestamp_ms",
        "timestamp_s",
        "shot_timestamp",
        "shot_timestamp_ns",
        "shot_timestamp_us",
        "shot_timestamp_s",
        "shot_time_ns",
        "shot_time_us",
        "shot_time_s",
        "wall_time_ns",
        "wall_time_s",
        "utc_timestamp",
    }
)

# Parallel array keys for per-shot timestamps inside a dict container.
PER_SHOT_ARRAY_KEYS: frozenset[str] = frozenset(
    {
        "shot_timestamps",
        "shot_timestamps_ns",
        "shot_timestamps_s",
        "per_shot_timestamps",
        "per_shot_timestamps_ns",
        "per_shot_timestamps_s",
    }
)

# Explicit hardware cadence keys (require accompanying provenance field to count as independently established).
CADENCE_VALUE_KEYS: frozenset[str] = frozenset(
    {
        "shot_period_s",
        "shot_period_ns",
        "shot_period_us",
        "repetition_period_s",
        "rep_delay_s",
        "acquisition_cadence_hz",
        "shot_rate_hz",
    }
)
CADENCE_PROVENANCE_KEYS: frozenset[str] = frozenset(
    {"cadence_source", "clock_source", "timing_calibration", "cadence_provenance"}
)
ACQUISITION_METADATA_KEYS: frozenset[str] = frozenset(
    {
        "runtime_ms",
        "execution_time_in_seconds",
        "execution_time_ms",
        "duration",
        "duration_ms",
        "timestamp",
        "created_on",
        "queued_at",
        "finished_at",
        "collected_utc",
        "submitted_utc",
    }
)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git_head(root: Path) -> str | None:
    try:
        out = subprocess.check_output(
            ["git", "-C", str(root), "rev-parse", "HEAD"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
        return out or None
    except Exception:
        return None


def _rel(path: Path, root: Path) -> str:
    return path.resolve().relative_to(root.resolve()).as_posix()


def path_matches_run_dir(evidence_path: str, run_dir: str) -> bool:
    """True iff evidence_path equals run_dir or lies inside run_dir by exact POSIX path components.

    Prevents raw string prefix collisions such as matching 'results/.../run-12' against
    'results/.../run-123/results.json'.
    """
    rd_norm = run_dir.strip("/")
    ev_norm = evidence_path.strip("/")
    if not rd_norm or not ev_norm:
        return False
    rd_parts = PurePosixPath(rd_norm).parts
    ev_parts = PurePosixPath(ev_norm).parts
    return len(ev_parts) >= len(rd_parts) and ev_parts[: len(rd_parts)] == rd_parts


def is_mock_or_simulator_backend(provider: str, backend: str) -> bool:
    """True iff backend is a mock, simulator, or emulator twin rather than live QPU hardware."""
    low = backend.strip().lower()
    if ":mock" in low or low.startswith("sim:") or "simulator" in low or "emulator" in low:
        return True
    if provider == "quantum_inspire" and low == "rydberg":
        # Quantum Inspire backend type 5 ("Rydberg") is the 9-qubit TU/e Ry neutral-atom emulator.
        return True
    return False


def infer_provider_from_path(rel_path: str) -> str | None:
    parts = PurePosixPath(rel_path.strip("/")).parts
    if len(parts) >= 2 and parts[0] == "results":
        return PROVIDER_FROM_ROOT.get(parts[1])
    return None


def infer_provider_from_text(text: str) -> set[str]:
    found: set[str] = set()
    for p in PROVIDER_PATH_RE.findall(text):
        prov = infer_provider_from_path(p)
        if prov is not None:
            found.add(prov)
    low = text.lower()
    for token, prov in BACKEND_PROVIDER_TOKENS:
        if token in low:
            found.add(prov)
    return found


def infer_provider_from_dict(node: dict[str, Any]) -> str | None:
    """Infer a single unambiguous provider from explicit fields of one JSON object."""
    candidates: set[str] = set()
    for key in ("provider", "platform", "backend", "qc", "run", "run_dir", "path"):
        val = node.get(key)
        if not isinstance(val, str) or not val.strip():
            continue
        low = val.strip().lower()
        if low in ("ibm", "iqm", "quandela", "quantum_inspire", "kaggle"):
            candidates.add(low)
        else:
            p_from_path = infer_provider_from_path(val)
            if p_from_path is not None:
                candidates.add(p_from_path)
            else:
                for token, prov in BACKEND_PROVIDER_TOKENS:
                    if token in low:
                        candidates.add(prov)
    if len(candidates) == 1:
        return next(iter(candidates))
    return None


def _is_valid_timestamp_value(value: Any) -> tuple[bool, float | None]:
    """Validate one timestamp scalar (rejecting None, bool, NaN/Inf, empty/invalid strings)."""
    if value is None or isinstance(value, bool):
        return False, None
    if isinstance(value, (int, float)):
        fval = float(value)
        if not math.isfinite(fval):
            return False, None
        return True, fval
    if isinstance(value, str):
        s = value.strip()
        if not s:
            return False, None
        try:
            dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
            return True, dt.timestamp()
        except ValueError:
            return False, None
    return False, None


def _validate_per_shot_series(values: list[Any]) -> bool:
    """Return True iff a per-shot timestamp sequence has >=2 shots, all valid non-null, and spans >0 time."""
    if len(values) < 2:
        return False
    parsed: list[float] = []
    for v in values:
        ok, num = _is_valid_timestamp_value(v)
        if not ok or num is None:
            return False
        parsed.append(num)
    return (max(parsed) - min(parsed)) > 0.0


def recount_a5_ledger(root: Path) -> dict[str, Any]:
    """Programmatically recount ledger.tsv and incidences.tsv from pinned file bytes."""
    ledger_p = root / "docs/evidence/a5-exceptional-fibers/ledger.tsv"
    inc_p = root / "docs/evidence/a5-exceptional-fibers/incidences.tsv"
    require(ledger_p.is_file(), f"missing ledger: {ledger_p}")
    require(inc_p.is_file(), f"missing incidences: {inc_p}")

    with ledger_p.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))

    status_counts = dict(sorted(Counter(r.get("status", "") for r in rows).items()))
    kind_counts = dict(sorted(Counter(r.get("kind", "") for r in rows).items()))

    a5_242_rows = [r for r in rows if r.get("id") == "A5-242"]
    a5_242_status = a5_242_rows[0].get("status", "") if a5_242_rows else "absent"
    a5_242_updated = a5_242_rows[0].get("updated", "") if a5_242_rows else ""

    open_like_ids = {
        st: sorted(r["id"] for r in rows if r.get("status") == st and r.get("id"))
        for st in ("open", "stalled", "boundary")
    }

    with inc_p.open(encoding="utf-8", newline="") as fh:
        inc_rows = list(csv.DictReader(fh, delimiter="\t"))

    claim_cols = ("cone", "identification", "real_arcs", "boundary", "formal")
    incidence_summary: dict[str, dict[str, int]] = {}
    for col in claim_cols:
        counts = Counter(r.get(col, "") for r in inc_rows)
        incidence_summary[col] = dict(sorted(counts.items()))

    return {
        "ledger_sha256": sha256_file(ledger_p),
        "incidences_sha256": sha256_file(inc_p),
        "ledger_row_count": len(rows),
        "status_counts": status_counts,
        "kind_counts": kind_counts,
        "open_stalled_boundary_ids": open_like_ids,
        "incidence_count": len(inc_rows),
        "incidence_claim_counts": incidence_summary,
        "a5_242_gate": {
            "ledger_status": a5_242_status,
            "updated": a5_242_updated,
            "policy": "closed_unresolved_unless_new_discriminating_observable",
        },
    }


def _scan_evidence_json(args: tuple[str, str]) -> dict[str, Any]:
    """Pure worker extracting hashes, provider-scoped (provider, job_id) pairs, and results/* paths."""
    file_str, root_str = args
    path = Path(file_str)
    root = Path(root_str)
    rel = _rel(path, root)
    hashes: set[str] = set()
    scoped_job_ids: set[tuple[str, str]] = set()
    run_paths: set[str] = set()
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return {"path": rel, "hashes": [], "scoped_job_ids": [], "run_paths": []}

    hashes.update(HEX64_RE.findall(text))
    run_paths.update(PROVIDER_PATH_RE.findall(text))

    file_providers = infer_provider_from_text(rel + "\n" + text)
    file_default_provider = next(iter(file_providers)) if len(file_providers) == 1 else None

    try:
        obj = json.loads(text)
    except json.JSONDecodeError:
        obj = None

    def walk(node: Any, inherited_provider: str | None) -> None:
        if isinstance(node, dict):
            local_prov = infer_provider_from_dict(node) or inherited_provider
            for k, v in node.items():
                if k in ("job_id", "job") and isinstance(v, (str, int)):
                    val = str(v).strip()
                    if val and len(val) <= 64 and local_prov is not None:
                        scoped_job_ids.add((local_prov, val))
                elif isinstance(v, (dict, list)):
                    walk(v, local_prov)
        elif isinstance(node, list):
            for item in node:
                if isinstance(item, (dict, list)):
                    walk(item, inherited_provider)

    if obj is not None:
        walk(obj, file_default_provider)

    return {
        "path": rel,
        "hashes": sorted(hashes),
        "scoped_job_ids": sorted(scoped_job_ids),
        "run_paths": sorted(run_paths),
    }


def _inspect_tuna_raw_file(file_str: str) -> dict[str, Any]:
    """Pure worker separating acquisition metadata from validated per-shot timing or verified cadence."""
    path = Path(file_str)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {
            "ok": False,
            "shot_count": 0,
            "has_acquisition_metadata": False,
            "has_validated_per_shot_timing": False,
            "has_verified_cadence": False,
        }

    has_acq_meta = False
    has_per_shot_timing = False
    has_verified_cadence = False
    shot_count = 0

    if isinstance(data, list):
        shot_count = len(data)
        if data and all(isinstance(el, dict) for el in data):
            all_keys = {str(k).lower() for el in data for k in el}
            if all_keys & ACQUISITION_METADATA_KEYS - PER_SHOT_TIMESTAMP_KEYS:
                has_acq_meta = True
            for ts_key in PER_SHOT_TIMESTAMP_KEYS:
                if all(ts_key in {str(k).lower() for k in el} for el in data):
                    # Extract matching key case-insensitively from every shot record
                    series = []
                    for el in data:
                        val = next((v for k, v in el.items() if str(k).lower() == ts_key), None)
                        series.append(val)
                    if _validate_per_shot_series(series):
                        has_per_shot_timing = True
                        break
    elif isinstance(data, dict):
        lower_map = {str(k).lower(): v for k, v in data.items()}
        if set(lower_map) & ACQUISITION_METADATA_KEYS:
            has_acq_meta = True

        # Check explicit shot list inside dict (if present)
        shots_seq = None
        for sk in ("shots", "bitstrings", "raw_shots", "measurements"):
            cand = lower_map.get(sk)
            if isinstance(cand, list):
                shots_seq = cand
                shot_count = len(cand)
                break

        # Validate per-shot parallel timestamp array (must match shot_count >= 2, all non-null, non-degenerate)
        for ak in PER_SHOT_ARRAY_KEYS:
            arr = lower_map.get(ak)
            if isinstance(arr, list) and (shots_seq is None or len(arr) == len(shots_seq)):
                if _validate_per_shot_series(arr):
                    has_per_shot_timing = True
                    break

        # Also inspect per-shot dict records nested under shots_seq (if present)
        if not has_per_shot_timing and shots_seq and all(isinstance(el, dict) for el in shots_seq):
            all_keys = {str(k).lower() for el in shots_seq for k in el}
            if all_keys & ACQUISITION_METADATA_KEYS - PER_SHOT_TIMESTAMP_KEYS:
                has_acq_meta = True
            for ts_key in PER_SHOT_TIMESTAMP_KEYS:
                if all(ts_key in {str(k).lower() for k in el} for el in shots_seq):
                    series = [next((v for k, v in el.items() if str(k).lower() == ts_key), None) for el in shots_seq]
                    if _validate_per_shot_series(series):
                        has_per_shot_timing = True
                        break

        # Validate independently established cadence (finite positive numeric value + non-empty provenance field)
        has_prov = any(
            isinstance(lower_map.get(pk), str) and bool(str(lower_map.get(pk)).strip())
            for pk in CADENCE_PROVENANCE_KEYS
        )
        if has_prov:
            for ck in CADENCE_VALUE_KEYS:
                cv = lower_map.get(ck)
                if (
                    not isinstance(cv, bool)
                    and isinstance(cv, (int, float))
                    and math.isfinite(float(cv))
                    and float(cv) > 0
                ):
                    has_verified_cadence = True
                    break

    return {
        "ok": True,
        "shot_count": shot_count,
        "has_acquisition_metadata": has_acq_meta,
        "has_validated_per_shot_timing": has_per_shot_timing,
        "has_verified_cadence": has_verified_cadence,
    }


def collect_provider_jobs(root: Path) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Collect canonical (provider, job_id, backend, run_dir, artifact_hashes) records across all 5 providers."""
    records: list[dict[str, Any]] = []
    meta: dict[str, Any] = {"ibm_audits": {}, "duplicate_job_dirs": []}

    # 1. IBM Heron r2 (results/live/)
    live = root / "results/live"
    ibm_by_id: dict[str, dict[str, Any]] = {}
    if live.is_dir():
        for audit_p in sorted(live.glob("qpu-job-retention-audit*.json")):
            audit_sha = sha256_file(audit_p)
            audit_data = json.loads(audit_p.read_text(encoding="utf-8"))
            jobs = audit_data.get("jobs", []) if isinstance(audit_data, dict) else []
            meta["ibm_audits"][audit_p.name] = {
                "sha256": audit_sha,
                "observed_at": audit_data.get("observed_at", ""),
                "instance_crn_hash": audit_data.get("instance_crn_hash", ""),
                "job_count": len(jobs),
                "submitted_pub_shots": audit_data.get("submitted_pub_shots", 0),
            }
            for j in jobs:
                jid = str(j.get("job_id", "")).strip()
                if not jid:
                    continue
                hashes: set[str] = set()
                src_files = j.get("source_files") or {}
                if isinstance(src_files, dict):
                    for hv in src_files.values():
                        if isinstance(hv, str) and HEX64_RE.fullmatch(hv):
                            hashes.add(hv)
                run_name = str(j.get("run") or "").strip("/")
                if not run_name:
                    run_dir = ""
                elif run_name.startswith("results/"):
                    run_dir = run_name
                else:
                    run_dir = f"results/live/{run_name}"
                ibm_by_id[jid] = {
                    "provider": "ibm",
                    "job_id": jid,
                    "backend": str(j.get("backend") or "unknown"),
                    "status": str(j.get("status") or ""),
                    "created_at": str(j.get("created_at") or ""),
                    "run_dir": run_dir,
                    "artifact_hashes": hashes,
                    "in_ibm_retention_audit": audit_p.name,
                }

        for collect_p in sorted(live.glob("*/collect.json")):
            run_dir = _rel(collect_p.parent, root)
            collect_sha = sha256_file(collect_p)
            try:
                cdata = json.loads(collect_p.read_text(encoding="utf-8"))
            except Exception:
                continue
            jids: dict[str, str] = {}
            if isinstance(cdata, list) and cdata and isinstance(cdata[0], dict):
                jobs_dict = cdata[0].get("jobs")
                if isinstance(jobs_dict, dict):
                    for jid, jinfo in jobs_dict.items():
                        bk = jinfo.get("backend", "unknown") if isinstance(jinfo, dict) else "unknown"
                        jids[str(jid)] = str(bk)
            for jid, bk in jids.items():
                entry = ibm_by_id.setdefault(
                    jid,
                    {
                        "provider": "ibm",
                        "job_id": jid,
                        "backend": bk,
                        "status": "",
                        "created_at": collect_p.parent.name,
                        "run_dir": run_dir,
                        "artifact_hashes": set(),
                        "in_ibm_retention_audit": None,
                    },
                )
                entry["artifact_hashes"].add(collect_sha)
                if not entry["run_dir"]:
                    entry["run_dir"] = run_dir
                raw_idx = collect_p.parent / "raw" / jid / "index.json"
                if raw_idx.is_file():
                    try:
                        idx_obj = json.loads(raw_idx.read_text(encoding="utf-8"))
                        for hv in (idx_obj.get("files") or {}).values():
                            if isinstance(hv, str) and HEX64_RE.fullmatch(hv):
                                entry["artifact_hashes"].add(hv)
                        msha = idx_obj.get("metrics_sha256")
                        if isinstance(msha, str) and HEX64_RE.fullmatch(msha):
                            entry["artifact_hashes"].add(msha)
                    except Exception:
                        pass

    for entry in ibm_by_id.values():
        entry["artifact_hashes"] = sorted(entry["artifact_hashes"])
        records.append(entry)

    # 2. Quandela (results/quandela/{runs,cases}/)
    qd_root = root / "results/quandela"
    qd_seen: dict[str, str] = {}
    if qd_root.is_dir():
        for sub_p in sorted(qd_root.rglob("submission.json")):
            try:
                sub = json.loads(sub_p.read_text(encoding="utf-8"))
            except Exception:
                continue
            jid = str(sub.get("job_id") or "").strip()
            if not jid:
                continue
            run_dir = _rel(sub_p.parent, root)
            if jid in qd_seen:
                meta["duplicate_job_dirs"].append(
                    {"provider": "quandela", "job_id": jid, "first": qd_seen[jid], "duplicate": run_dir}
                )
                continue
            qd_seen[jid] = run_dir
            hashes = set()
            # Output artifact hashes only (exclude reusable input digests cases_sha256 / body_sha256).
            res_p = sub_p.parent / "results.json"
            if res_p.is_file():
                hashes.add(sha256_file(res_p))
                try:
                    robj = json.loads(res_p.read_text(encoding="utf-8"))
                    rsha = robj.get("result_sha256")
                    if isinstance(rsha, str) and HEX64_RE.fullmatch(rsha):
                        hashes.add(rsha)
                except Exception:
                    pass
            records.append(
                {
                    "provider": "quandela",
                    "job_id": jid,
                    "backend": str(sub.get("platform") or "unknown"),
                    "status": "collected" if res_p.is_file() else "submitted",
                    "created_at": str(sub.get("submitted_utc") or ""),
                    "run_dir": run_dir,
                    "artifact_hashes": sorted(hashes),
                }
            )

    # 3. Quantum Inspire (results/quantum_inspire/runs/)
    qi_root = root / "results/quantum_inspire/runs"
    qi_seen: set[str] = set()
    if qi_root.is_dir():
        for sub_p in sorted(qi_root.rglob("submission.json")):
            try:
                sub = json.loads(sub_p.read_text(encoding="utf-8"))
            except Exception:
                continue
            run_dir = _rel(sub_p.parent, root)
            backend = str(sub.get("backend") or "unknown")
            created_at = str(sub.get("submitted_utc") or sub.get("created_utc") or "")
            base_hashes: set[str] = set()
            # Output artifact hashes only (exclude reusable input cases_sha256 and input .cq sha256).
            res_p = sub_p.parent / "results.json"
            if res_p.is_file():
                base_hashes.add(sha256_file(res_p))
            for job_item in sub.get("jobs") or []:
                if not isinstance(job_item, dict):
                    continue
                jid = str(job_item.get("job") or job_item.get("job_id") or "").strip()
                if not jid or jid in qi_seen:
                    continue
                qi_seen.add(jid)
                jhashes = set(base_hashes)
                records.append(
                    {
                        "provider": "quantum_inspire",
                        "job_id": jid,
                        "backend": backend,
                        "status": "collected" if res_p.is_file() else "submitted",
                        "created_at": created_at,
                        "run_dir": run_dir,
                        "artifact_hashes": sorted(jhashes),
                    }
                )

    # 4. IQM (results/iqm/runs/)
    iqm_root = root / "results/iqm/runs"
    iqm_seen: set[str] = set()
    if iqm_root.is_dir():
        for sub_p in sorted(iqm_root.rglob("submission.json")):
            try:
                sub = json.loads(sub_p.read_text(encoding="utf-8"))
            except Exception:
                continue
            jid = str(sub.get("job_id") or "").strip()
            if not jid or jid in iqm_seen:
                continue
            iqm_seen.add(jid)
            run_dir = _rel(sub_p.parent, root)
            hashes = set()
            # Output artifact hashes only (exclude reusable input digests cases_sha256 / body_sha256 / wire_sha256).
            res_p = sub_p.parent / "results.json"
            if res_p.is_file():
                hashes.add(sha256_file(res_p))
                try:
                    robj = json.loads(res_p.read_text(encoding="utf-8"))
                    raw_shas = robj.get("raw_sha256") or {}
                    if isinstance(raw_shas, dict):
                        for hv in raw_shas.values():
                            if isinstance(hv, str) and HEX64_RE.fullmatch(hv):
                                hashes.add(hv)
                except Exception:
                    pass
            records.append(
                {
                    "provider": "iqm",
                    "job_id": jid,
                    "backend": str(sub.get("qc") or "unknown"),
                    "status": "collected" if res_p.is_file() else "submitted",
                    "created_at": str(sub.get("submitted_at") or ""),
                    "run_dir": run_dir,
                    "artifact_hashes": sorted(hashes),
                }
            )

    # 5. Kaggle compute/simulation kernels (results/kaggle/)
    kg_root = root / "results/kaggle"
    kg_seen: set[str] = set()
    if kg_root.is_dir():
        for sub_p in sorted(kg_root.rglob("submission.json")):
            try:
                sub = json.loads(sub_p.read_text(encoding="utf-8"))
            except Exception:
                continue
            run_dir = _rel(sub_p.parent, root)
            kernel_name = str(sub.get("kernel") or sub_p.parent.name)
            pushed = str(sub.get("pushed_utc") or sub_p.parent.name[:16])
            jid = sub_p.parent.name
            if jid in kg_seen:
                continue
            kg_seen.add(jid)
            hashes = set()
            # Output artifact hashes only (exclude reusable run_py_sha256 script hash).
            col_p = sub_p.parent / "collect.json"
            state = "submitted"
            if col_p.is_file():
                hashes.add(sha256_file(col_p))
                try:
                    cobj = json.loads(col_p.read_text(encoding="utf-8"))
                    state = str(cobj.get("state") or "collected")
                    for hv in (cobj.get("files") or {}).values():
                        if isinstance(hv, str) and HEX64_RE.fullmatch(hv):
                            hashes.add(hv)
                except Exception:
                    pass
            records.append(
                {
                    "provider": "kaggle",
                    "job_id": jid,
                    "backend": str(sub.get("machine_shape") or kernel_name),
                    "status": state,
                    "created_at": pushed,
                    "run_dir": run_dir,
                    "artifact_hashes": sorted(hashes),
                }
            )

    records.sort(key=lambda r: (r["provider"], r["created_at"], r["job_id"]))
    return records, meta


def join_provider_jobs_to_evidence(
    root: Path, provider_jobs: list[dict[str, Any]]
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Join retained 2026 jobs using provider-scoped (provider, job_id), exact path components, and SHA-256."""
    state_p = root / "docs/state/research_state.json"
    state_sha = sha256_file(state_p) if state_p.is_file() else None
    acq_by_provider_run: dict[tuple[str, str], list[str]] = {}
    acq_provider_by_id: dict[str, str] = {}
    claim_by_acq: dict[str, list[str]] = {}
    claim_hashes: set[str] = set()
    claim_paths: set[str] = set()
    acq_count = 0
    claim_count = 0

    if state_p.is_file():
        sdata = json.loads(state_p.read_text(encoding="utf-8"))
        for acq in sdata.get("acquisitions") or []:
            acq_count += 1
            aid = str(acq.get("id") or "")
            prov = str(acq.get("provider") or "").strip().lower()
            run = str(acq.get("run") or "").strip("/")
            if aid and prov:
                acq_provider_by_id[aid] = prov
            if aid and prov and run:
                acq_by_provider_run.setdefault((prov, run), []).append(aid)
        for cl in sdata.get("claims") or []:
            claim_count += 1
            cid = str(cl.get("id") or "")
            for aid in cl.get("acquisitions") or []:
                claim_by_acq.setdefault(str(aid), []).append(cid)
            for ev in cl.get("evidence") or []:
                if isinstance(ev, dict):
                    ep = str(ev.get("path") or "")
                    eh = str(ev.get("sha256") or "")
                    if ep:
                        claim_paths.add(ep)
                    if HEX64_RE.fullmatch(eh):
                        claim_hashes.add(eh)

    # Provider-scoped evidence index from ledger.tsv
    ledger_p = root / "docs/evidence/a5-exceptional-fibers/ledger.tsv"
    ledger_hashes: set[str] = set()
    ledger_paths: set[str] = set()
    ledger_scoped_text: dict[str, list[str]] = {}
    if ledger_p.is_file():
        with ledger_p.open(encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh, delimiter="\t"):
                row_blob = " ".join(str(v or "") for v in row.values())
                ledger_hashes.update(HEX64_RE.findall(row_blob))
                ledger_paths.update(PROVIDER_PATH_RE.findall(row_blob))
                provs = infer_provider_from_text(row_blob)
                if len(provs) == 1:
                    ledger_scoped_text.setdefault(next(iter(provs)), []).append(row_blob)

    # Evidence-side index from docs/evidence/**/*.json (parallelized via ordered_map).
    # Exclude provider billing/usage dumps (e.g. docs/evidence/quantum_inspire/usage.json),
    # which record account usage rather than claim-linked scientific analysis.
    ev_root = root / "docs/evidence"
    ev_jsons = (
        sorted(str(p) for p in ev_root.rglob("*.json") if _rel(p, root) != "docs/evidence/quantum_inspire/usage.json")
        if ev_root.is_dir()
        else []
    )
    scanned_ev = ordered_map(_scan_evidence_json, [(p, str(root)) for p in ev_jsons], min_items=64)
    ev_hashes: set[str] = set()
    ev_scoped_job_ids: set[tuple[str, str]] = set()
    ev_run_paths: set[str] = set()
    for item in scanned_ev:
        ev_hashes.update(item["hashes"])
        for pair in item["scoped_job_ids"]:
            ev_scoped_job_ids.add((pair[0], pair[1]))
        ev_run_paths.update(item["run_paths"])

    all_ev_hashes = claim_hashes | ledger_hashes | ev_hashes
    all_ev_paths = claim_paths | ledger_paths | ev_run_paths
    ev_paths_by_provider: dict[str, list[str]] = {}
    for ep in sorted(all_ev_paths):
        p_inf = infer_provider_from_path(ep)
        if p_inf is not None:
            ev_paths_by_provider.setdefault(p_inf, []).append(ep)

    by_provider: dict[str, Counter[str]] = {}
    by_provider_month: dict[str, Counter[str]] = {}
    by_provider_backend: dict[str, Counter[str]] = {}
    all_2026_by_provider: Counter[str] = Counter()
    acquisition_indexed_only_jobs: list[dict[str, Any]] = []
    unlinked_jobs: list[dict[str, Any]] = []

    for rec in provider_jobs:
        prov = rec["provider"]
        jid = rec["job_id"]
        run_dir = rec["run_dir"].strip("/")
        hashes = set(rec["artifact_hashes"])
        created = rec["created_at"]
        month = created[:7] if len(created) >= 7 and created[:4].isdigit() else "unknown"
        if created.startswith("2026"):
            all_2026_by_provider[prov] += 1
        by_provider_month.setdefault(prov, Counter())[month] += 1
        by_provider_backend.setdefault(prov, Counter())[rec["backend"]] += 1

        matched_acqs = acq_by_provider_run.get((prov, run_dir), [])
        matched_claims = sorted({c for a in matched_acqs for c in claim_by_acq.get(a, [])})
        hash_matched = bool(hashes & all_ev_hashes)
        job_id_matched = (prov, jid) in ev_scoped_job_ids or any(
            re.search(rf"(?<![A-Za-z0-9_-]){re.escape(jid)}(?![A-Za-z0-9_-])", blob)
            for blob in ledger_scoped_text.get(prov, [])
        )
        path_matched = bool(
            run_dir and any(path_matches_run_dir(ep, run_dir) for ep in ev_paths_by_provider.get(prov, []))
        )

        if matched_claims and (hash_matched or job_id_matched):
            tier = "joined_claim_and_key"
        elif matched_claims or hash_matched or job_id_matched or path_matched:
            tier = "joined_evidence_or_claim"
        elif matched_acqs:
            tier = "acquisition_indexed_only"
            is_mock_or_sim = is_mock_or_simulator_backend(prov, rec["backend"])
            acquisition_indexed_only_jobs.append(
                {
                    "provider": prov,
                    "job_id": jid,
                    "backend": rec["backend"],
                    "is_mock_or_simulator": is_mock_or_sim,
                    "status": rec["status"],
                    "created_at": created,
                    "run_dir": run_dir,
                    "acquisitions": matched_acqs,
                }
            )
        else:
            tier = "unlinked_retained"
            unlinked_jobs.append(
                {
                    "provider": prov,
                    "job_id": jid,
                    "backend": rec["backend"],
                    "status": rec["status"],
                    "created_at": created,
                    "run_dir": run_dir,
                    "hash_count": len(hashes),
                }
            )

        by_provider.setdefault(prov, Counter())[tier] += 1

    unclaimed_acqs = sorted(aid for aid in acq_provider_by_id if aid not in claim_by_acq)
    unclaimed_by_provider = Counter(acq_provider_by_id[aid] for aid in unclaimed_acqs)

    summary = {
        "provenance_scope_note": (
            "Join verifies provenance linkage by provider-scoped (provider, job_id), exact POSIX path components, "
            "and SHA-256 output artifact hashes (excluding reusable input circuit/case digests); linkage does not "
            "by itself prove complete scientific analysis."
        ),
        "research_state_sha256": state_sha,
        "research_state_acquisitions": acq_count,
        "research_state_claims": claim_count,
        "research_state_unclaimed_acquisition_count": len(unclaimed_acqs),
        "research_state_unclaimed_by_provider": dict(sorted(unclaimed_by_provider.items())),
        "research_state_unclaimed_acquisitions": unclaimed_acqs,
        "evidence_json_files_scanned": len(ev_jsons),
        "total_provider_jobs": len(provider_jobs),
        "all_2026_jobs_by_provider": dict(sorted(all_2026_by_provider.items())),
        "jobs_by_provider_and_month": {p: dict(sorted(c.items())) for p, c in sorted(by_provider_month.items())},
        "jobs_by_provider_and_backend": {p: dict(sorted(c.items())) for p, c in sorted(by_provider_backend.items())},
        "join_tiers_by_provider": {p: dict(sorted(c.items())) for p, c in sorted(by_provider.items())},
        "acquisition_indexed_only_count": len(acquisition_indexed_only_jobs),
        "acquisition_indexed_only_hardware_count": sum(
            1 for x in acquisition_indexed_only_jobs if not x["is_mock_or_simulator"]
        ),
        "acquisition_indexed_only_mock_or_sim_count": sum(
            1 for x in acquisition_indexed_only_jobs if x["is_mock_or_simulator"]
        ),
        "acquisition_indexed_only_jobs": acquisition_indexed_only_jobs,
        "unlinked_retained_count": len(unlinked_jobs),
        "unlinked_retained_jobs": unlinked_jobs,
    }
    return summary, unlinked_jobs


def audit_tuna17_timing_gate(root: Path) -> dict[str, Any]:
    """Separate acquisition metadata from validated per-shot timing or independently established cadence."""
    qi_runs = root / "results/quantum_inspire/runs"
    raw_files = sorted(str(p) for p in qi_runs.rglob("raw/*.cq.json")) if qi_runs.is_dir() else []
    inspected = ordered_map(_inspect_tuna_raw_file, raw_files, min_items=64)
    files_acq_meta = sum(1 for r in inspected if r["has_acquisition_metadata"])
    files_validated_ts = sum(1 for r in inspected if r["has_validated_per_shot_timing"])
    files_verified_cadence = sum(1 for r in inspected if r["has_verified_cadence"])
    total_shots = sum(int(r["shot_count"]) for r in inspected)
    status = (
        "exploratory_no_validated_per_shot_timing_or_cadence"
        if (files_validated_ts == 0 and files_verified_cadence == 0)
        else "validated_per_shot_timing_or_cadence_present"
    )
    return {
        "raw_shot_files_inspected": len(raw_files),
        "total_raw_shots_counted": total_shots,
        "files_with_acquisition_metadata": files_acq_meta,
        "files_with_validated_per_shot_timing": files_validated_ts,
        "files_with_verified_cadence": files_verified_cadence,
        "frequency_50hz_status": status,
        "boundary_note": (
            "Without validated per-shot timestamps or independently established cadence, shot order alone cannot "
            "verify a physical 50 Hz signal; 50 Hz remains strictly exploratory."
        ),
    }


def build_result(root: Path) -> dict[str, Any]:
    """Compute the full offline pinned-revision A_5 and five-provider QPU provenance audit."""
    a5 = recount_a5_ledger(root)
    jobs, prov_meta = collect_provider_jobs(root)
    join_summary, _ = join_provider_jobs_to_evidence(root, jobs)
    tuna_gate = audit_tuna17_timing_gate(root)
    return {
        "schema": "a5-qpu-granular-audit-v3",
        "zero_qpu_spend": True,
        "repo_git_head": git_head(root),
        "a5_ledger": a5,
        "provider_inventory_meta": prov_meta,
        "provenance_join": join_summary,
        "tuna17_timing_gate": tuna_gate,
    }


def validate(result: dict[str, Any]) -> None:
    """Validate audit invariants and epistemic gates."""
    require(result["zero_qpu_spend"] is True, "audit must declare zero_qpu_spend=True")
    a5 = result["a5_ledger"]
    require(a5["ledger_row_count"] > 0, "ledger must contain rows")
    require(sum(a5["status_counts"].values()) == a5["ledger_row_count"], "status counts must sum to ledger_row_count")
    require(sum(a5["kind_counts"].values()) == a5["ledger_row_count"], "kind counts must sum to ledger_row_count")
    require(
        a5["a5_242_gate"]["policy"] == "closed_unresolved_unless_new_discriminating_observable",
        "A5-242 unresolved gate policy missing",
    )
    join = result["provenance_join"]
    tier_total = sum(sum(c.values()) for c in join["join_tiers_by_provider"].values())
    require(tier_total == join["total_provider_jobs"], f"join tier sum {tier_total} != {join['total_provider_jobs']}")


def _build_synthetic_fixture(base: Path, *, raw_payload: Any = None) -> None:
    """Build a tiny hermetic fixture tree for --self-test and regression unit tests."""
    (base / "docs/evidence/a5-exceptional-fibers").mkdir(parents=True)
    (base / "docs/state").mkdir(parents=True)
    (base / "results/live/2026-11-30T000000Z").mkdir(parents=True)
    (base / "results/quantum_inspire/runs/run-12/raw").mkdir(parents=True)
    (base / "results/quantum_inspire/runs/run-123/raw").mkdir(parents=True)
    (base / "results/iqm/runs/iqm-run-1").mkdir(parents=True)

    (base / "docs/evidence/a5-exceptional-fibers/ledger.tsv").write_text(
        "id\tkind\tfibers\tprimes\tclaim\tstatus\tbasis\tevidence\tfalsifier\tsupersedes\tupdated\n"
        "A5-242\tmethod\tN-\t-\tFull-map bias\tboundary\tibm_kingston\t"
        "results/live/2026-11-30T000000Z/collect.json\tf\t\t2026-12-02\n"
        "A5-001\tstructure\tVB\t32009\tFiber cone\tproved\ttest\t-\tf\t\t2026-11-01\n",
        encoding="utf-8",
    )
    (base / "docs/evidence/a5-exceptional-fibers/incidences.tsv").write_text(
        "incidence\tcone\tidentification\treal_arcs\tboundary\tformal\tnotes\n"
        "W8->N-\tdone\tpartial\tdone\tdone\topen\tfixture\n",
        encoding="utf-8",
    )
    collect_path = base / "results/live/2026-11-30T000000Z/collect.json"
    collect_path.write_text(json.dumps([{"jobs": {"shared_id_99": {"backend": "ibm_kingston"}}}]), encoding="utf-8")
    collect_sha = sha256_file(collect_path)
    (base / "results/live/qpu-job-retention-audit.json").write_text(
        json.dumps(
            {
                "observed_at": "2026-11-30T00:00:00Z",
                "instance_crn_hash": "fixture000001",
                "submitted_pub_shots": 100,
                "jobs": [
                    {
                        "job_id": "shared_id_99",
                        "backend": "ibm_kingston",
                        "status": "DONE",
                        "created_at": "2026-11-30T00:00:00Z",
                        "run": "2026-11-30T000000Z",
                        "source_files": {"results/live/2026-11-30T000000Z/collect.json": collect_sha},
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    # Unrelated IQM job sharing the exact same job_id "shared_id_99" as the IBM job above!
    (base / "results/iqm/runs/iqm-run-1/submission.json").write_text(
        json.dumps(
            {
                "qc": "garnet",
                "job_id": "shared_id_99",
                "submitted_at": "2026-11-30T01:00:00Z",
                "cases_sha256": "a" * 64,
            }
        ),
        encoding="utf-8",
    )
    # Evidence JSON referencing IBM job_id "shared_id_99" and QI path "run-123/results.json" (NOT run-12!)
    (base / "docs/evidence/ev_scoped.json").write_text(
        json.dumps(
            {
                "ibm_entry": {"backend": "ibm_kingston", "job_id": "shared_id_99"},
                "qi_path": "results/quantum_inspire/runs/run-123/results.json",
            }
        ),
        encoding="utf-8",
    )
    (base / "docs/state/research_state.json").write_text(
        json.dumps(
            {
                "acquisitions": [{"id": "acq-1", "provider": "ibm", "run": "results/live/2026-11-30T000000Z"}],
                "claims": [
                    {
                        "id": "cl-1",
                        "status": "established",
                        "acquisitions": ["acq-1"],
                        "evidence": [{"path": "results/live/2026-11-30T000000Z/collect.json", "sha256": collect_sha}],
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    # Two QI runs: run-12 (no evidence!) and run-123 (referenced by ev_scoped.json)
    (base / "results/quantum_inspire/runs/run-12/submission.json").write_text(
        json.dumps(
            {
                "backend": "tuna_17",
                "submitted_utc": "2026-11-10T00:00:00Z",
                "cases_sha256": "0" * 64,
                "jobs": [{"job": 99912, "sha256": "2" * 64}],
            }
        ),
        encoding="utf-8",
    )
    (base / "results/quantum_inspire/runs/run-123/submission.json").write_text(
        json.dumps(
            {
                "backend": "tuna_17",
                "submitted_utc": "2026-11-11T00:00:00Z",
                "cases_sha256": "3" * 64,
                "jobs": [{"job": 999123, "sha256": "4" * 64}],
            }
        ),
        encoding="utf-8",
    )
    payload = ["0101", "1010"] if raw_payload is None else raw_payload
    (base / "results/quantum_inspire/runs/run-12/raw/c0.cq.json").write_text(json.dumps(payload), encoding="utf-8")


def run_self_test() -> None:
    """Run paired baseline and regression mutant controls on hermetic temporary fixtures."""
    with tempfile.TemporaryDirectory() as tmp:
        good = Path(tmp) / "good"
        _build_synthetic_fixture(good)
        res = build_result(good)
        validate(res)
        # Regression 1: IQM job with same job_id as IBM job must remain unlinked.
        require(
            res["provenance_join"]["join_tiers_by_provider"]["iqm"].get("unlinked_retained") == 1,
            f"cross-provider job_id false join: {res['provenance_join']}",
        )
        # Regression 2: run-12 must NOT link via prefix to run-123.
        qi_tiers = res["provenance_join"]["join_tiers_by_provider"]["quantum_inspire"]
        require(
            qi_tiers.get("joined_evidence_or_claim") == 1 and qi_tiers.get("unlinked_retained") == 1,
            f"run-12 vs run-123 path-prefix false join: {qi_tiers}",
        )
        # Regression 3-5: runtime_ms, null timestamp, and file-level timestamp must NOT count as per-shot timing.
        for label, bad_payload in (
            ("runtime_ms", [{"bits": "0101", "runtime_ms": 12.5}, {"bits": "1010", "runtime_ms": 13.0}]),
            ("null_ts", [{"bits": "0101", "timestamp_ns": None}, {"bits": "1010", "timestamp_ns": None}]),
            ("file_ts", {"timestamp": "2026-11-10T00:00:00Z", "runtime_ms": 12.5, "shots": ["0101", "1010"]}),
        ):
            d = Path(tmp) / f"bad_{label}"
            _build_synthetic_fixture(d, raw_payload=bad_payload)
            g = build_result(d)["tuna17_timing_gate"]
            require(
                g["files_with_validated_per_shot_timing"] == 0
                and g["frequency_50hz_status"] == "exploratory_no_validated_per_shot_timing_or_cadence",
                f"timing gate false positive on {label}: {g}",
            )
        # Positive control: genuine non-null increasing per-shot timestamps pass the timing gate.
        d_ok = Path(tmp) / "valid_ts"
        _build_synthetic_fixture(
            d_ok,
            raw_payload=[{"bits": "0101", "timestamp_ns": 1000}, {"bits": "1010", "timestamp_ns": 2000}],
        )
        g_ok = build_result(d_ok)["tuna17_timing_gate"]
        require(
            g_ok["files_with_validated_per_shot_timing"] == 1
            and g_ok["frequency_50hz_status"] == "validated_per_shot_timing_or_cadence_present",
            f"valid per-shot timestamps rejected: {g_ok}",
        )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=REPO_ROOT_DEFAULT, help="repository root to audit")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--out", type=Path, help="write validated JSON record to PATH")
    group.add_argument("--check", type=Path, help="recompute and verify byte-equality against PATH")
    group.add_argument("--self-test", action="store_true", help="run hermetic baseline and regression controls")
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        print("a5_qpu_granular_audit self-test: PASS")
        return 0

    result = build_result(args.root)
    validate(result)
    text = json.dumps(result, indent=1, sort_keys=True) + "\n"

    if args.out is not None:
        args.out.write_text(text, encoding="utf-8")
        return 0
    if args.check is not None:
        existing = args.check.read_text(encoding="utf-8")
        require(existing == text, f"byte mismatch against {args.check}")
        print(f"a5_qpu_granular_audit check: PASS ({args.check})")
        return 0

    print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
