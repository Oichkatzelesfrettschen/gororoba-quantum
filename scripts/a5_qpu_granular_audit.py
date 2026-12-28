"""Pinned-revision A_5 ledger recount and all-2026 five-provider QPU provenance audit.

Operates strictly offline on retained repository files with zero QPU spend and zero network access:
1. Recounts ledger.tsv, ledger_resolved.tsv and incidences.tsv of docs/evidence/a5-exceptional-fibers from their
   pinned SHA-256 digests and git HEAD (never hardcoding planning counts).
2. Scans all five retained 2026 provider trees (IBM results/live/, Quandela results/quandela/, Quantum Inspire
   results/quantum_inspire/, IQM results/iqm/, and Kaggle results/kaggle/) regardless of run date and joins
   every job to existing scientific evidence (research_state.json, both ledger files, and docs/evidence/**/*.json,
   excluding account usage and inventory counter dumps) using:
   - provider-scoped (provider, job_id) pairs (never unscoped cross-provider job IDs),
   - normalized exact PurePosixPath component containment (rejecting '..' traversal and raw string prefixes
     such as run-12 vs run-123),
   - exact SHA-256 **output** artifact hashes (excluding empty-file SHA-256, boilerplate stdout/stderr/pip logs,
     IBM input circuits such as isa.qpy/submitted-isa.qpy, and reusable input digests cases_sha256, body_sha256,
     wire_sha256, run_py_sha256, or input .cq hashes).
   Provenance linkage is explicitly distinguished from proof that a run was fully analyzed scientifically.
3. Enforces two epistemic gates:
   - Row A5-242 stays closed as boundary/unresolved unless a new discriminating observable is supplied.
   - Tuna-17 raw shot files separate file-level acquisition metadata (e.g. runtime_ms, file-level timestamps)
     from validated non-null monotonic per-shot timing or independently established cadence; 50 Hz remains
     exploratory unless validated per-shot timing or independently established cadence is present.

Independent per-directory/file scans run through gororoba_quantum.parallel.ordered_map.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import posixpath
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

import iqm_records  # noqa: E402
import research_registry  # noqa: E402
from parallel import ordered_map  # noqa: E402

EMPTY_SHA256 = hashlib.sha256(b"").hexdigest()
HEX64_RE = re.compile(r"\b[0-9a-f]{64}\b")
PROVIDER_PATH_RE = re.compile(r"results/(?:live|quandela|quantum_inspire|iqm|kaggle)/[^\s;,'\"`)\]]*[^\s;,'\"`)\].]")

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

_BACKEND_TOKEN_PATTERNS: tuple[tuple[str, re.Pattern[str], str], ...] = tuple(
    (tok, re.compile(rf"(?<![a-z0-9_]){re.escape(tok)}(?![a-z0-9_])"), prov) for tok, prov in BACKEND_PROVIDER_TOKENS
)

# The A5 claim ledger: the rows whose deciding test is owed, then the resolved ones.
A5_LEDGER_FILES = (
    "docs/evidence/a5-exceptional-fibers/ledger.tsv",
    "docs/evidence/a5-exceptional-fibers/ledger_resolved.tsv",
)

# Non-scientific account-usage and inventory-counter dumps excluded from claim-evidence joins.
NON_EVIDENCE_REL_PATHS: frozenset[str] = frozenset(
    {
        "docs/evidence/quantum_inspire/usage.json",
        "docs/evidence/provider-counter-audit/simulator_counter_census.json",
    }
)
NON_EVIDENCE_SCHEMA_PREFIXES: tuple[str, ...] = (
    "simulator-counter-census",
    "provider-usage",
    "account-usage",
    "usage-dump",
)

# Boilerplate Kaggle worker files whose digests must not join scientific evidence.
KAGGLE_NON_EVIDENCE_FILES: frozenset[str] = frozenset(
    {"stderr.txt", "stdout.txt", "pip.txt", "exit.json", "environment.json"}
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

# Explicit hardware cadence keys (require accompanying non-placeholder provenance + >=2 shots).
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
CADENCE_PLACEHOLDER_VALUES: frozenset[str] = frozenset(
    {"guess", "unknown", "none", "null", "n/a", "na", "tbd", "placeholder", "unverified", "assumed", "estimated"}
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


def _valid_output_hash(value: Any) -> str | None:
    """Return a valid 64-hex non-empty-file SHA-256 digest, or None."""
    if not isinstance(value, str):
        return None
    low = value.strip().lower()
    if HEX64_RE.fullmatch(low) and low != EMPTY_SHA256:
        return low
    return None


def _is_ibm_output_source_file(rel_key: str) -> bool:
    """Allow-list IBM output files; exclude compiled input circuits (*.qpy, record.json)."""
    norm = posixpath.normpath(rel_key.replace("\\", "/").strip("/"))
    parts = PurePosixPath(norm).parts
    if not parts or ".." in parts:
        return False
    name = parts[-1]
    if name in ("collect.json", "preserved.json"):
        return True
    if len(parts) >= 3 and parts[-3] == "raw":
        if name in ("index.json", "job_metrics.json", "result_metadata.json"):
            return True
        if name.startswith("pub_") and name.endswith(".json"):
            return True
    return False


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


def _normalized_posix_parts(raw_path: str) -> tuple[str, ...] | None:
    """Return normalized POSIX path parts, or None if empty or containing '..'."""
    stripped = raw_path.strip("/")
    if not stripped:
        return None
    if ".." in PurePosixPath(stripped).parts:
        return None
    norm = posixpath.normpath(stripped)
    if norm in ("", "."):
        return None
    parts = PurePosixPath(norm).parts
    if ".." in parts:
        return None
    return parts


def path_matches_run_dir(evidence_path: str, run_dir: str) -> bool:
    """True iff evidence_path equals run_dir or lies inside run_dir by exact normalized POSIX components.

    Rejects '..' traversal segments and prevents raw string prefix collisions such as matching
    'results/.../run-12' against 'results/.../run-123/results.json'.
    """
    rd_parts = _normalized_posix_parts(run_dir)
    ev_parts = _normalized_posix_parts(evidence_path)
    if rd_parts is None or ev_parts is None:
        return False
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
    norm = posixpath.normpath(rel_path.strip("/"))
    parts = PurePosixPath(norm).parts
    if ".." in parts:
        return None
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
    for tok, pat, prov in _BACKEND_TOKEN_PATTERNS:
        if tok in low and pat.search(low):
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
                for tok, pat, prov in _BACKEND_TOKEN_PATTERNS:
                    if tok in low and pat.search(low):
                        candidates.add(prov)
    if len(candidates) == 1:
        return next(iter(candidates))
    return None


def _is_valid_timestamp_value(value: Any) -> tuple[bool, float | None]:
    """Validate one timestamp scalar (rejecting None, bool, negative/NaN/Inf, and naive or date-only ISO)."""
    if value is None or isinstance(value, bool):
        return False, None
    if isinstance(value, (int, float)):
        fval = float(value)
        if not math.isfinite(fval) or fval < 0.0:
            return False, None
        return True, fval
    if isinstance(value, str):
        s = value.strip()
        if not s or ("T" not in s and "t" not in s and " " not in s):
            return False, None
        try:
            dt = datetime.fromisoformat(s.replace("Z", "+00:00").replace("z", "+00:00"))
        except ValueError:
            return False, None
        if dt.tzinfo is None:
            return False, None
        ts = dt.timestamp()
        if not math.isfinite(ts) or ts < 0.0:
            return False, None
        return True, ts
    return False, None


def _validate_per_shot_series(values: list[Any]) -> bool:
    """Return True iff a per-shot timestamp sequence has >=2 shots, all valid, non-decreasing, and >0 span."""
    if len(values) < 2:
        return False
    parsed: list[float] = []
    for v in values:
        ok, num = _is_valid_timestamp_value(v)
        if not ok or num is None:
            return False
        parsed.append(num)
    if not all(a <= b for a, b in zip(parsed, parsed[1:], strict=False)):
        return False
    return parsed[-1] > parsed[0]


def _is_valid_cadence_provenance(value: Any) -> bool:
    """Return True iff cadence provenance is a non-placeholder descriptive string."""
    if not isinstance(value, str):
        return False
    s = value.strip()
    if len(s) < 4:
        return False
    low = s.lower()
    if low in CADENCE_PLACEHOLDER_VALUES:
        return False
    return True


def read_a5_ledger(root: Path) -> list[dict[str, str]]:
    """The rows of the open and the resolved file of the A5 claim ledger, in id order."""
    rows: list[dict[str, str]] = []
    for path in (root / name for name in A5_LEDGER_FILES):
        require(path.is_file(), f"missing ledger: {path}")
        with path.open(encoding="utf-8", newline="") as fh:
            rows += csv.DictReader(fh, delimiter="\t")
    return sorted(rows, key=lambda row: row.get("id", ""))


def recount_a5_ledger(root: Path) -> dict[str, Any]:
    """Programmatically recount the ledger pair and incidences.tsv from pinned file bytes."""
    inc_p = root / "docs/evidence/a5-exceptional-fibers/incidences.tsv"
    require(inc_p.is_file(), f"missing incidences: {inc_p}")
    rows = read_a5_ledger(root)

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
        "ledger_sha256": {name: sha256_file(root / name) for name in A5_LEDGER_FILES},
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
    """Pure worker extracting output hashes, provider-scoped (provider, job_id) pairs, and results/* paths."""
    file_str, root_str = args
    path = Path(file_str)
    root = Path(root_str)
    rel = _rel(path, root)
    hashes: set[str] = set()
    scoped_job_ids: set[tuple[str, str]] = set()
    run_paths: set[str] = set()
    try:
        text = path.read_text(encoding="utf-8")
        if not text.strip():
            return {
                "path": rel,
                "ok": True,
                "empty": True,
                "excluded": False,
                "error": "",
                "hashes": [],
                "scoped_job_ids": [],
                "run_paths": [],
            }
        obj = json.loads(text)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        return {
            "path": rel,
            "ok": False,
            "empty": False,
            "excluded": False,
            "error": f"{type(exc).__name__}: {exc}",
            "hashes": [],
            "scoped_job_ids": [],
            "run_paths": [],
        }

    # Exclude non-scientific account-usage and inventory-counter dumps by schema as well as path.
    if isinstance(obj, dict):
        schema_val = str(obj.get("schema") or "").strip().lower()
        if any(schema_val.startswith(pref) for pref in NON_EVIDENCE_SCHEMA_PREFIXES):
            return {
                "path": rel,
                "ok": True,
                "empty": False,
                "excluded": True,
                "error": "",
                "hashes": [],
                "scoped_job_ids": [],
                "run_paths": [],
            }

    for h in HEX64_RE.findall(text):
        if h != EMPTY_SHA256:
            hashes.add(h)
    run_paths.update(PROVIDER_PATH_RE.findall(text))

    file_providers = infer_provider_from_text(rel + "\n" + text)
    file_default_provider = next(iter(file_providers)) if len(file_providers) == 1 else None

    def walk(node: Any, inherited_provider: str | None) -> None:
        if isinstance(node, dict):
            local_prov = infer_provider_from_dict(node) or inherited_provider
            for k, v in node.items():
                if k in ("job_id", "job") and isinstance(v, (str, int)) and not isinstance(v, bool):
                    val = str(v).strip()
                    if val and len(val) <= 64 and local_prov is not None:
                        scoped_job_ids.add((local_prov, val))
                elif isinstance(v, (dict, list)):
                    walk(v, local_prov)
        elif isinstance(node, list):
            for item in node:
                if isinstance(item, (dict, list)):
                    walk(item, inherited_provider)

    walk(obj, file_default_provider)

    return {
        "path": rel,
        "ok": True,
        "empty": False,
        "excluded": False,
        "error": "",
        "hashes": sorted(hashes),
        "scoped_job_ids": sorted(scoped_job_ids),
        "run_paths": sorted(run_paths),
    }


def _inspect_tuna_raw_file(file_str: str) -> dict[str, Any]:
    """Pure worker separating acquisition metadata from validated per-shot timing or verified cadence."""
    path = Path(file_str)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        return {
            "ok": False,
            "path": file_str,
            "error": f"{type(exc).__name__}: {exc}",
            "shot_count": 0,
            "has_acquisition_metadata": False,
            "has_validated_per_shot_timing": False,
            "has_verified_cadence": False,
        }

    has_acq_meta = False
    has_per_shot_timing = False
    has_verified_cadence = False
    shot_count = 0

    def inspect_shot_records(records_list: list[Any]) -> None:
        nonlocal has_acq_meta, has_per_shot_timing
        if records_list and all(isinstance(el, dict) for el in records_list):
            all_keys = {str(k).lower() for el in records_list for k in el}
            if all_keys & (ACQUISITION_METADATA_KEYS - PER_SHOT_TIMESTAMP_KEYS):
                has_acq_meta = True
            for ts_key in PER_SHOT_TIMESTAMP_KEYS:
                if all(ts_key in {str(k).lower() for k in el} for el in records_list):
                    series = [next((v for k, v in el.items() if str(k).lower() == ts_key), None) for el in records_list]
                    if _validate_per_shot_series(series):
                        has_per_shot_timing = True
                        break

    def inspect_dict_container(container: dict[str, Any]) -> None:
        nonlocal has_acq_meta, has_per_shot_timing, has_verified_cadence, shot_count
        lower_map = {str(k).lower(): v for k, v in container.items()}
        if set(lower_map) & ACQUISITION_METADATA_KEYS:
            has_acq_meta = True

        shots_seq: list[Any] | None = None
        for sk in ("shots", "bitstrings", "raw_shots", "measurements"):
            cand = lower_map.get(sk)
            if isinstance(cand, list):
                shots_seq = cand
                shot_count = max(shot_count, len(cand))
                break

        # Validate per-shot parallel timestamp array (requires matching shots_seq with >=2 shots).
        if shots_seq is not None and len(shots_seq) >= 2:
            for ak in PER_SHOT_ARRAY_KEYS:
                arr = lower_map.get(ak)
                if isinstance(arr, list) and len(arr) == len(shots_seq) and _validate_per_shot_series(arr):
                    has_per_shot_timing = True
                    break

        if not has_per_shot_timing and shots_seq is not None:
            inspect_shot_records(shots_seq)

        # Validate independently established cadence (finite positive numeric + non-placeholder provenance + >=2 shots).
        if shot_count >= 2:
            has_prov = any(_is_valid_cadence_provenance(lower_map.get(pk)) for pk in CADENCE_PROVENANCE_KEYS)
            if has_prov:
                for ck in CADENCE_VALUE_KEYS:
                    cv = lower_map.get(ck)
                    if (
                        not isinstance(cv, bool)
                        and isinstance(cv, (int, float))
                        and math.isfinite(float(cv))
                        and float(cv) > 0.0
                    ):
                        has_verified_cadence = True
                        break

        # Recurse into standard nested metadata/result containers if present.
        for nk in ("result", "metadata", "header", "acquisition"):
            nested = lower_map.get(nk)
            if isinstance(nested, dict):
                inspect_dict_container(nested)

    if isinstance(data, list):
        shot_count = len(data)
        inspect_shot_records(data)
    elif isinstance(data, dict):
        inspect_dict_container(data)

    return {
        "ok": True,
        "path": file_str,
        "error": "",
        "shot_count": shot_count,
        "has_acquisition_metadata": has_acq_meta,
        "has_validated_per_shot_timing": has_per_shot_timing,
        "has_verified_cadence": has_verified_cadence,
    }


def _extract_quandela_status(robj: Any) -> str:
    if isinstance(robj, dict):
        st = robj.get("status")
        if isinstance(st, dict) and st.get("status"):
            return str(st["status"])
        if isinstance(st, str) and st.strip():
            return st.strip()
    return "collected"


def _extract_qi_job_statuses(robj: Any) -> dict[str, str]:
    statuses: dict[str, str] = {}
    if isinstance(robj, dict):
        for item in robj.get("jobs") or []:
            if isinstance(item, dict):
                job_obj = item.get("job")
                if isinstance(job_obj, dict):
                    jid = str(job_obj.get("id") or "").strip()
                    st = str(job_obj.get("status") or "").strip()
                    if jid and st:
                        statuses[jid] = st
    return statuses


def collect_provider_jobs(root: Path) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Collect canonical (provider, job_id, backend, run_dir, artifact_hashes) records across all 5 providers."""
    records: list[dict[str, Any]] = []
    parse_errors: list[dict[str, str]] = []
    meta: dict[str, Any] = {
        "ibm_audits": {},
        "duplicate_job_dirs": [],
        "parse_error_count": 0,
        "parse_errors": parse_errors,
    }

    def record_parse_error(path: Path, exc: Exception) -> None:
        parse_errors.append({"path": _rel(path, root), "error": f"{type(exc).__name__}: {exc}"})

    # 1. IBM Heron r2 (results/live/)
    live = root / "results/live"
    ibm_by_id: dict[str, dict[str, Any]] = {}
    if live.is_dir():
        for audit_p in sorted(live.glob("qpu-job-retention-audit*.json")):
            audit_sha = sha256_file(audit_p)
            try:
                audit_data = json.loads(audit_p.read_text(encoding="utf-8"))
            except Exception as exc:
                record_parse_error(audit_p, exc)
                continue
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
                    for rel_key, hv in src_files.items():
                        if isinstance(rel_key, str) and _is_ibm_output_source_file(rel_key):
                            vh = _valid_output_hash(hv)
                            if vh is not None:
                                hashes.add(vh)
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
            except Exception as exc:
                record_parse_error(collect_p, exc)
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
                if collect_sha != EMPTY_SHA256:
                    entry["artifact_hashes"].add(collect_sha)
                if not entry["run_dir"]:
                    entry["run_dir"] = run_dir
                raw_idx = collect_p.parent / "raw" / jid / "index.json"
                if raw_idx.is_file():
                    try:
                        idx_obj = json.loads(raw_idx.read_text(encoding="utf-8"))
                        for hv in (idx_obj.get("files") or {}).values():
                            vh = _valid_output_hash(hv)
                            if vh is not None:
                                entry["artifact_hashes"].add(vh)
                        vh_m = _valid_output_hash(idx_obj.get("metrics_sha256"))
                        if vh_m is not None:
                            entry["artifact_hashes"].add(vh_m)
                    except Exception as exc:
                        record_parse_error(raw_idx, exc)

    for entry in ibm_by_id.values():
        entry["artifact_hashes"] = sorted(entry["artifact_hashes"])
        records.append(entry)

    # 2. Quandela (results/quandela/{runs,cases}/)
    qd_root = root / "results/quandela"
    qd_seen: dict[str, str] = {}
    if qd_root.is_dir():
        for sub_p in sorted(qd_root.rglob("submission.json")):
            if not sub_p.is_file():
                continue
            try:
                sub = json.loads(sub_p.read_text(encoding="utf-8"))
            except Exception as exc:
                record_parse_error(sub_p, exc)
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
            status = "submitted"
            # Output artifact hashes only (exclude reusable input digests cases_sha256 / body_sha256).
            res_p = sub_p.parent / "results.json"
            if res_p.is_file():
                rfile_sha = sha256_file(res_p)
                if rfile_sha != EMPTY_SHA256:
                    hashes.add(rfile_sha)
                try:
                    robj = json.loads(res_p.read_text(encoding="utf-8"))
                    status = _extract_quandela_status(robj)
                    vh = _valid_output_hash(robj.get("result_sha256") if isinstance(robj, dict) else None)
                    if vh is not None:
                        hashes.add(vh)
                except Exception as exc:
                    record_parse_error(res_p, exc)
            records.append(
                {
                    "provider": "quandela",
                    "job_id": jid,
                    "backend": str(sub.get("platform") or "unknown"),
                    "status": status,
                    "created_at": str(sub.get("submitted_utc") or ""),
                    "run_dir": run_dir,
                    "artifact_hashes": sorted(hashes),
                }
            )

    # 3. Quantum Inspire (results/quantum_inspire/runs/)
    qi_root = root / "results/quantum_inspire/runs"
    qi_seen: dict[str, str] = {}
    if qi_root.is_dir():
        for sub_p in sorted(qi_root.rglob("submission.json")):
            if not sub_p.is_file():
                continue
            try:
                sub = json.loads(sub_p.read_text(encoding="utf-8"))
            except Exception as exc:
                record_parse_error(sub_p, exc)
                continue
            run_dir = _rel(sub_p.parent, root)
            backend = str(sub.get("backend") or "unknown")
            created_at = str(sub.get("submitted_utc") or sub.get("created_utc") or "")
            base_hashes: set[str] = set()
            qi_statuses: dict[str, str] = {}
            # Output artifact hashes only (exclude reusable input cases_sha256 and input .cq sha256).
            res_p = sub_p.parent / "results.json"
            if res_p.is_file():
                rfile_sha = sha256_file(res_p)
                if rfile_sha != EMPTY_SHA256:
                    base_hashes.add(rfile_sha)
                try:
                    robj = json.loads(res_p.read_text(encoding="utf-8"))
                    qi_statuses = _extract_qi_job_statuses(robj)
                except Exception as exc:
                    record_parse_error(res_p, exc)
            for job_item in sub.get("jobs") or []:
                if not isinstance(job_item, dict):
                    continue
                jid = str(job_item.get("job") or job_item.get("job_id") or "").strip()
                if not jid:
                    continue
                if jid in qi_seen:
                    meta["duplicate_job_dirs"].append(
                        {"provider": "quantum_inspire", "job_id": jid, "first": qi_seen[jid], "duplicate": run_dir}
                    )
                    continue
                qi_seen[jid] = run_dir
                jstatus = qi_statuses.get(jid, "collected" if res_p.is_file() else "submitted")
                records.append(
                    {
                        "provider": "quantum_inspire",
                        "job_id": jid,
                        "backend": backend,
                        "status": jstatus,
                        "created_at": created_at,
                        "run_dir": run_dir,
                        "artifact_hashes": sorted(base_hashes),
                    }
                )

    # 4. IQM (results/iqm/runs/)
    iqm_root = root / "results/iqm/runs"
    iqm_seen: dict[str, str] = {}
    if iqm_root.is_dir():
        for sub_p in sorted(iqm_root.rglob("submission.json")):
            if not sub_p.is_file():
                continue
            try:
                sub = json.loads(sub_p.read_text(encoding="utf-8"))
            except Exception as exc:
                record_parse_error(sub_p, exc)
                continue
            jid = str(sub.get("job_id") or "").strip()
            if not jid:
                continue
            run_dir = _rel(sub_p.parent, root)
            if jid in iqm_seen:
                meta["duplicate_job_dirs"].append(
                    {"provider": "iqm", "job_id": jid, "first": iqm_seen[jid], "duplicate": run_dir}
                )
                continue
            iqm_seen[jid] = run_dir
            hashes = set()
            status = "submitted"
            # Validate collected IQM runs through gororoba_quantum/iqm_records.py::read_run before admitting
            # output hashes (rejecting missing or byte-mismatched raw artifacts and excluding input digests).
            res_p = sub_p.parent / "results.json"
            if res_p.is_file():
                try:
                    iqm_run = iqm_records.read_run(sub_p.parent)
                    rfile_sha = sha256_file(res_p)
                    if rfile_sha != EMPTY_SHA256:
                        hashes.add(rfile_sha)
                    status = str(iqm_run.results.get("status") or "collected")
                    raw_shas = iqm_run.results.get("raw_sha256") or {}
                    if isinstance(raw_shas, dict):
                        for hv in raw_shas.values():
                            vh = _valid_output_hash(hv)
                            if vh is not None:
                                hashes.add(vh)
                except Exception as exc:
                    record_parse_error(res_p, exc)
            records.append(
                {
                    "provider": "iqm",
                    "job_id": jid,
                    "backend": str(sub.get("qc") or "unknown"),
                    "status": status,
                    "created_at": str(sub.get("submitted_at") or ""),
                    "run_dir": run_dir,
                    "artifact_hashes": sorted(hashes),
                }
            )

    # 5. Kaggle compute/simulation kernels (results/kaggle/)
    kg_root = root / "results/kaggle"
    kg_seen: dict[str, str] = {}
    if kg_root.is_dir():
        for sub_p in sorted(kg_root.rglob("submission.json")):
            if not sub_p.is_file():
                continue
            try:
                sub = json.loads(sub_p.read_text(encoding="utf-8"))
            except Exception as exc:
                record_parse_error(sub_p, exc)
                continue
            run_dir = _rel(sub_p.parent, root)
            kernel_name = str(sub.get("kernel") or sub_p.parent.name)
            pushed = str(sub.get("pushed_utc") or sub_p.parent.name[:16])
            jid = sub_p.parent.name
            if jid in kg_seen:
                meta["duplicate_job_dirs"].append(
                    {"provider": "kaggle", "job_id": jid, "first": kg_seen[jid], "duplicate": run_dir}
                )
                continue
            kg_seen[jid] = run_dir
            hashes = set()
            # Output artifact hashes only (exclude run_py_sha256, EMPTY_SHA256, and boilerplate worker logs).
            col_p = sub_p.parent / "collect.json"
            state = "submitted"
            if col_p.is_file():
                cfile_sha = sha256_file(col_p)
                if cfile_sha != EMPTY_SHA256:
                    hashes.add(cfile_sha)
                try:
                    cobj = json.loads(col_p.read_text(encoding="utf-8"))
                    state = str(cobj.get("state") or "collected")
                    for fname, hv in (cobj.get("files") or {}).items():
                        bname = PurePosixPath(str(fname).replace("\\", "/")).name
                        if bname in KAGGLE_NON_EVIDENCE_FILES:
                            continue
                        vh = _valid_output_hash(hv)
                        if vh is not None:
                            hashes.add(vh)
                except Exception as exc:
                    record_parse_error(col_p, exc)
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

    meta["parse_error_count"] = len(parse_errors)
    records.sort(key=lambda r: (r["provider"], r["created_at"], r["job_id"]))
    return records, meta


def _ledger_row_matches_job_id(blob: str, jid: str) -> bool:
    """Match job_id in a provider-scoped ledger row without matching short coincidental integers."""
    if len(jid) < 6:
        return False
    if jid.isdigit():
        return bool(re.search(rf"(?i)(?:job|id|#)\s*[:=#-]?\s*{re.escape(jid)}(?![0-9])", blob))
    return bool(re.search(rf"(?<![A-Za-z0-9_-]){re.escape(jid)}(?![A-Za-z0-9_-])", blob))


def _classify_provider_job_worker(
    args: tuple[dict[str, Any], list[str], list[str], bool, bool, bool, list[str]],
) -> dict[str, Any]:
    """Pure worker classifying one provider job against pre-indexed evidence and scoped ledger rows."""
    rec, matched_acqs, matched_claims, hash_matched, ev_id_matched, path_matched, ledger_blobs = args
    prov = rec["provider"]
    jid = rec["job_id"]
    run_dir = rec["run_dir"].strip("/")
    created = rec["created_at"]
    month = created[:7] if len(created) >= 7 and created[:4].isdigit() else "unknown"
    job_id_matched = ev_id_matched or any(_ledger_row_matches_job_id(blob, jid) for blob in ledger_blobs)

    acq_only_item: dict[str, Any] | None = None
    unlinked_item: dict[str, Any] | None = None
    if matched_claims and (hash_matched or job_id_matched):
        tier = "joined_claim_and_key"
    elif matched_claims or hash_matched or job_id_matched or path_matched:
        tier = "joined_evidence_or_claim"
    elif matched_acqs:
        tier = "acquisition_indexed_only"
        acq_only_item = {
            "provider": prov,
            "job_id": jid,
            "backend": rec["backend"],
            "is_mock_or_simulator": is_mock_or_simulator_backend(prov, rec["backend"]),
            "status": rec["status"],
            "created_at": created,
            "run_dir": run_dir,
            "acquisitions": matched_acqs,
        }
    else:
        tier = "unlinked_retained"
        unlinked_item = {
            "provider": prov,
            "job_id": jid,
            "backend": rec["backend"],
            "status": rec["status"],
            "created_at": created,
            "run_dir": run_dir,
            "hash_count": len(rec["artifact_hashes"]),
        }

    return {
        "provider": prov,
        "backend": rec["backend"],
        "created_at": created,
        "month": month,
        "tier": tier,
        "acq_only_item": acq_only_item,
        "unlinked_item": unlinked_item,
    }


def join_provider_jobs_to_evidence(
    root: Path, provider_jobs: list[dict[str, Any]]
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Join retained 2026 jobs using provider-scoped (provider, job_id), exact path components, and SHA-256."""
    state_p = root / research_registry.REGISTRY
    resolved_p = root / research_registry.RESOLVED
    state_sha = sha256_file(state_p) if state_p.is_file() else None
    resolved_sha = sha256_file(resolved_p) if resolved_p.is_file() else None
    acq_by_provider_run: dict[tuple[str, str], list[str]] = {}
    acq_provider_by_id: dict[str, str] = {}
    claim_by_acq: dict[str, list[str]] = {}
    claim_hashes: set[str] = set()
    claim_paths: set[str] = set()
    acq_count = 0
    claim_count = 0

    if state_p.is_file():
        sdata = research_registry.load(state_p)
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
                    eh = _valid_output_hash(ev.get("sha256"))
                    if ep:
                        claim_paths.add(ep)
                    if eh is not None:
                        claim_hashes.add(eh)

    # Provider-scoped evidence index from the A5 claim ledger
    ledger_hashes: set[str] = set()
    ledger_paths: set[str] = set()
    ledger_scoped_text: dict[str, list[str]] = {}
    for row in read_a5_ledger(root):
        row_blob = " ".join(str(v or "") for v in row.values())
        for h in HEX64_RE.findall(row_blob):
            if h != EMPTY_SHA256:
                ledger_hashes.add(h)
        ledger_paths.update(PROVIDER_PATH_RE.findall(row_blob))
        provs = infer_provider_from_text(row_blob)
        if len(provs) == 1:
            ledger_scoped_text.setdefault(next(iter(provs)), []).append(row_blob)

    # Evidence-side index from docs/evidence/**/*.json files only (parallelized via ordered_map).
    # Exclude non-scientific account-usage and inventory-counter dumps by path and by schema.
    ev_root = root / "docs/evidence"
    ev_jsons = (
        sorted(str(p) for p in ev_root.rglob("*.json") if p.is_file() and _rel(p, root) not in NON_EVIDENCE_REL_PATHS)
        if ev_root.is_dir()
        else []
    )
    scanned_ev = ordered_map(_scan_evidence_json, [(p, str(root)) for p in ev_jsons], min_items=64)
    ev_hashes: set[str] = set()
    ev_scoped_job_ids: set[tuple[str, str]] = set()
    ev_run_paths: set[str] = set()
    ev_parse_errors: list[dict[str, str]] = []
    ev_empty_files: list[str] = []
    ev_excluded_by_schema: list[str] = []
    for item in scanned_ev:
        if not item["ok"]:
            ev_parse_errors.append({"path": item["path"], "error": item["error"]})
            continue
        if item["empty"]:
            ev_empty_files.append(item["path"])
            continue
        if item["excluded"]:
            ev_excluded_by_schema.append(item["path"])
            continue
        ev_hashes.update(item["hashes"])
        for pair in item["scoped_job_ids"]:
            ev_scoped_job_ids.add((pair[0], pair[1]))
        ev_run_paths.update(item["run_paths"])

    all_ev_hashes = claim_hashes | ledger_hashes | ev_hashes
    all_ev_paths = claim_paths | ledger_paths | ev_run_paths
    ev_path_prefixes_by_provider: dict[str, set[tuple[str, ...]]] = {}
    for ep in all_ev_paths:
        ev_parts = _normalized_posix_parts(ep)
        if ev_parts is None or len(ev_parts) < 2 or ev_parts[0] != "results":
            continue
        p_inf = PROVIDER_FROM_ROOT.get(ev_parts[1])
        if p_inf is None:
            continue
        prefixes = ev_path_prefixes_by_provider.setdefault(p_inf, set())
        for k in range(2, len(ev_parts) + 1):
            prefixes.add(ev_parts[:k])

    by_provider: dict[str, Counter[str]] = {}
    by_provider_month: dict[str, Counter[str]] = {}
    by_provider_backend: dict[str, Counter[str]] = {}
    all_2026_by_provider: Counter[str] = Counter()
    acquisition_indexed_only_jobs: list[dict[str, Any]] = []
    unlinked_jobs: list[dict[str, Any]] = []

    job_inputs: list[tuple[dict[str, Any], list[str], list[str], bool, bool, bool, list[str]]] = []
    for rec in provider_jobs:
        prov = rec["provider"]
        jid = rec["job_id"]
        run_dir = rec["run_dir"].strip("/")
        matched_acqs = acq_by_provider_run.get((prov, run_dir), [])
        matched_claims = sorted({c for a in matched_acqs for c in claim_by_acq.get(a, [])})
        hash_matched = bool(set(rec["artifact_hashes"]) & all_ev_hashes)
        ev_id_matched = (prov, jid) in ev_scoped_job_ids
        rd_parts = _normalized_posix_parts(run_dir) if run_dir else None
        path_matched = bool(rd_parts is not None and rd_parts in ev_path_prefixes_by_provider.get(prov, ()))
        job_inputs.append(
            (
                rec,
                matched_acqs,
                matched_claims,
                hash_matched,
                ev_id_matched,
                path_matched,
                ledger_scoped_text.get(prov, []),
            )
        )

    classified = ordered_map(_classify_provider_job_worker, job_inputs, min_items=64)
    for row_out in classified:
        prov = row_out["provider"]
        if row_out["created_at"].startswith("2026"):
            all_2026_by_provider[prov] += 1
        by_provider_month.setdefault(prov, Counter())[row_out["month"]] += 1
        by_provider_backend.setdefault(prov, Counter())[row_out["backend"]] += 1
        by_provider.setdefault(prov, Counter())[row_out["tier"]] += 1
        if row_out["acq_only_item"] is not None:
            acquisition_indexed_only_jobs.append(row_out["acq_only_item"])
        if row_out["unlinked_item"] is not None:
            unlinked_jobs.append(row_out["unlinked_item"])

    unclaimed_acqs = sorted(aid for aid in acq_provider_by_id if aid not in claim_by_acq)
    unclaimed_by_provider = Counter(acq_provider_by_id[aid] for aid in unclaimed_acqs)

    summary = {
        "provenance_scope_note": (
            "Join verifies provenance linkage by provider-scoped (provider, job_id), normalized exact POSIX path "
            "components, and SHA-256 non-empty output artifact hashes (excluding input circuits, boilerplate logs, "
            "account usage dumps, and inventory counter censuses); linkage does not by itself prove complete "
            "scientific analysis."
        ),
        "research_state_sha256": state_sha,
        "research_state_resolved_sha256": resolved_sha,
        "research_state_acquisitions": acq_count,
        "research_state_claims": claim_count,
        "research_state_unclaimed_acquisition_count": len(unclaimed_acqs),
        "research_state_unclaimed_by_provider": dict(sorted(unclaimed_by_provider.items())),
        "research_state_unclaimed_acquisitions": unclaimed_acqs,
        "evidence_json_files_scanned": len(ev_jsons) - len(ev_excluded_by_schema) - len(ev_empty_files),
        "evidence_empty_json_count": len(ev_empty_files),
        "evidence_excluded_by_schema": sorted(ev_excluded_by_schema),
        "evidence_parse_error_count": len(ev_parse_errors),
        "evidence_parse_errors": ev_parse_errors,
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
    """Separate acquisition metadata from validated per-shot timing or cadence on Tuna-17 hardware runs only."""
    qi_runs = root / "results/quantum_inspire/runs"
    raw_files: list[str] = []
    excluded_non_tuna17 = 0
    submission_parse_errors: list[dict[str, str]] = []
    if qi_runs.is_dir():
        for sub_p in sorted(qi_runs.rglob("submission.json")):
            if not sub_p.is_file():
                continue
            raw_dir = sub_p.parent / "raw"
            if not raw_dir.is_dir():
                continue
            dir_raws = sorted(p for p in raw_dir.glob("*.cq.json") if p.is_file())
            if not dir_raws:
                continue
            try:
                sub = json.loads(sub_p.read_text(encoding="utf-8"))
                backend = str(sub.get("backend") or "").strip().lower()
            except Exception as exc:
                submission_parse_errors.append({"path": _rel(sub_p, root), "error": f"{type(exc).__name__}: {exc}"})
                continue
            if backend in ("tuna_17", "tuna-17"):
                raw_files.extend(str(p) for p in dir_raws)
            else:
                excluded_non_tuna17 += len(dir_raws)
    inspected = ordered_map(_inspect_tuna_raw_file, raw_files, min_items=64)
    parse_errors = [
        *submission_parse_errors,
        *[{"path": r["path"], "error": r["error"]} for r in inspected if not r["ok"]],
    ]
    files_acq_meta = sum(1 for r in inspected if r["ok"] and r["has_acquisition_metadata"])
    files_validated_ts = sum(1 for r in inspected if r["ok"] and r["has_validated_per_shot_timing"])
    files_verified_cadence = sum(1 for r in inspected if r["ok"] and r["has_verified_cadence"])
    total_shots = sum(int(r["shot_count"]) for r in inspected if r["ok"])
    status = (
        "exploratory_no_validated_per_shot_timing_or_cadence"
        if (files_validated_ts == 0 and files_verified_cadence == 0)
        else "validated_per_shot_timing_or_cadence_present"
    )
    return {
        "backend_filter": "tuna_17",
        "raw_shot_files_inspected": len(raw_files),
        "excluded_non_tuna17_raw_files": excluded_non_tuna17,
        "raw_parse_error_count": len(parse_errors),
        "raw_parse_errors": parse_errors,
        "total_raw_shots_counted": total_shots,
        "files_with_acquisition_metadata": files_acq_meta,
        "files_with_validated_per_shot_timing": files_validated_ts,
        "files_with_verified_cadence": files_verified_cadence,
        "frequency_50hz_status": status,
        "boundary_note": (
            "Without validated per-shot timestamps or independently established cadence on Tuna-17 hardware files, "
            "shot order alone cannot verify a physical 50 Hz signal; 50 Hz remains strictly exploratory."
        ),
    }


def build_result(root: Path) -> dict[str, Any]:
    """Compute the full offline pinned-revision A_5 and five-provider QPU provenance audit."""
    a5 = recount_a5_ledger(root)
    jobs, prov_meta = collect_provider_jobs(root)
    join_summary, _ = join_provider_jobs_to_evidence(root, jobs)
    tuna_gate = audit_tuna17_timing_gate(root)
    return {
        "schema": "a5-qpu-granular-audit-v5",
        "zero_qpu_spend": True,
        "repo_git_head": git_head(root),
        "a5_ledger": a5,
        "provider_inventory_meta": prov_meta,
        "provenance_join": join_summary,
        "tuna17_timing_gate": tuna_gate,
    }


def validate(result: dict[str, Any]) -> None:
    """Validate audit invariants, fail-closed parse counts, and epistemic gates."""
    require(result["zero_qpu_spend"] is True, "audit must declare zero_qpu_spend=True")
    a5 = result["a5_ledger"]
    require(a5["ledger_row_count"] > 0, "ledger must contain rows")
    require(sum(a5["status_counts"].values()) == a5["ledger_row_count"], "status counts must sum to ledger_row_count")
    require(sum(a5["kind_counts"].values()) == a5["ledger_row_count"], "kind counts must sum to ledger_row_count")
    require(
        a5["a5_242_gate"]["ledger_status"] == "boundary",
        f"A5-242 ledger status must stay boundary, got {a5['a5_242_gate']['ledger_status']!r}",
    )
    require(
        a5["a5_242_gate"]["policy"] == "closed_unresolved_unless_new_discriminating_observable",
        "A5-242 unresolved gate policy missing",
    )
    pmeta = result["provider_inventory_meta"]
    require(
        pmeta["parse_error_count"] == 0,
        f"provider JSON parse errors: {pmeta['parse_errors'][:3]}",
    )
    join = result["provenance_join"]
    require(
        join["evidence_parse_error_count"] == 0,
        f"evidence JSON parse errors: {join['evidence_parse_errors'][:3]}",
    )
    tier_total = sum(sum(c.values()) for c in join["join_tiers_by_provider"].values())
    require(tier_total == join["total_provider_jobs"], f"join tier sum {tier_total} != {join['total_provider_jobs']}")
    all_2026_total = sum(join["all_2026_jobs_by_provider"].values())
    require(
        all_2026_total == join["total_provider_jobs"],
        f"all_2026 job total {all_2026_total} != {join['total_provider_jobs']}",
    )
    for prov, months in join["jobs_by_provider_and_month"].items():
        require("unknown" not in months, f"provider {prov} has job(s) with unknown timestamp month")
    tuna = result["tuna17_timing_gate"]
    require(
        tuna["raw_parse_error_count"] == 0,
        f"Tuna-17 raw JSON parse errors: {tuna['raw_parse_errors'][:3]}",
    )


def _build_synthetic_fixture(base: Path, *, raw_payload: Any = None) -> None:
    """Build a tiny hermetic fixture tree for --self-test and regression unit tests."""
    (base / "docs/evidence/a5-exceptional-fibers").mkdir(parents=True)
    (base / "docs/state").mkdir(parents=True)
    (base / "results/live/2026-11-30T000000Z").mkdir(parents=True)
    (base / "results/quantum_inspire/runs/run-12/raw").mkdir(parents=True)
    (base / "results/quantum_inspire/runs/run-123/raw").mkdir(parents=True)
    (base / "results/iqm/runs/iqm-run-1").mkdir(parents=True)

    header = "id\tkind\tfibers\tprimes\tclaim\tstatus\tbasis\tevidence\tfalsifier\tsupersedes\tupdated\n"
    open_ledger, resolved_ledger = (base / name for name in A5_LEDGER_FILES)
    open_ledger.write_text(
        header + "A5-242\tmethod\tN-\t-\tFull-map bias\tboundary\tibm_kingston\t"
        "results/live/2026-11-30T000000Z/collect.json\tf\t\t2026-12-02\n",
        encoding="utf-8",
    )
    resolved_ledger.write_text(
        header + "A5-001\tstructure\tVB\t32009\tFiber cone\tproved\ttest\t-\tf\t\t2026-11-01\n",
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
    # Unrelated IQM job sharing the exact same job_id "shared_id_99" as the IBM job above.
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
    # Evidence JSON referencing IBM job_id "shared_id_99" and QI path "run-123/results.json" (NOT run-12).
    (base / "docs/evidence/ev_scoped.json").write_text(
        json.dumps(
            {
                "ibm_entry": {"backend": "ibm_kingston", "job_id": "shared_id_99"},
                "qi_path": "results/quantum_inspire/runs/run-123/results.json",
            }
        ),
        encoding="utf-8",
    )
    research_registry.write(
        base / research_registry.REGISTRY,
        {
            "schema": "fixture",
            "acquisitions": [{"id": "acq-1", "provider": "ibm", "run": "results/live/2026-11-30T000000Z"}],
            "claims": [
                {
                    "id": "cl-1",
                    "status": "established",
                    "acquisitions": ["acq-1"],
                    "evidence": [{"path": "results/live/2026-11-30T000000Z/collect.json", "sha256": collect_sha}],
                }
            ],
        },
    )
    # Two QI runs: run-12 (no evidence) and run-123 (referenced by ev_scoped.json).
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
        # Regression 3-7: bad timing/cadence payloads must stay exploratory.
        for label, bad_payload in (
            ("runtime_ms", [{"bits": "0101", "runtime_ms": 12.5}, {"bits": "1010", "runtime_ms": 13.0}]),
            ("null_ts", [{"bits": "0101", "timestamp_ns": None}, {"bits": "1010", "timestamp_ns": None}]),
            ("file_ts", {"timestamp": "2026-11-10T00:00:00Z", "runtime_ms": 12.5, "shots": ["0101", "1010"]}),
            ("decreasing_ts", [{"bits": "0101", "timestamp_ns": 5000}, {"bits": "1010", "timestamp_ns": 1000}]),
            ("placeholder_cadence", {"shot_period_s": 0.02, "cadence_source": "guess", "shots": ["0101", "1010"]}),
        ):
            d = Path(tmp) / f"bad_{label}"
            _build_synthetic_fixture(d, raw_payload=bad_payload)
            g = build_result(d)["tuna17_timing_gate"]
            require(
                g["files_with_validated_per_shot_timing"] == 0
                and g["files_with_verified_cadence"] == 0
                and g["frequency_50hz_status"] == "exploratory_no_validated_per_shot_timing_or_cadence",
                f"timing gate false positive on {label}: {g}",
            )
        # Positive control: genuine non-null monotonic per-shot timestamps pass the timing gate.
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
