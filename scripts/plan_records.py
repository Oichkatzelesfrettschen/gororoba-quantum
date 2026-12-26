"""Work obligations and receipts; scientific and execution authorities remain external."""

from __future__ import annotations

import functools
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path, PurePosixPath
from typing import Any
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gororoba_quantum"))
import math_sources  # noqa: E402
import parallel  # noqa: E402
import research_registry  # noqa: E402

SCHEMA = "work-plan-v1"
# A closed plan stands in DIRECTORY and every other one in OPEN, so the folder a session opens for work holds only plans
# that are not closed (owner, 2026-12-26).
DIRECTORY = Path("docs/state/plans")
OPEN = DIRECTORY / "open"
STATES = ("inbox", "planned", "active", "paused", "closed")
KINDS = ("investigation", "implementation", "experiment", "coordination")
IDENTIFIER = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
HEX = re.compile(r"[0-9a-f]{64}\Z")
PLAN_KEYS = {
    "schema",
    "id",
    "kind",
    "summary",
    "sources",
    "state",
    "reconciliation",
    "scope",
    "owner",
    "next_action",
    "steps",
    "depends_on",
    "related",
    "claims",
    "acquisitions",
    "pause",
    "disposition",
    "resolution",
    "superseded_by",
    "receipts",
}
STEP_KEYS = {"id", "action", "acceptance", "state", "depends_on", "receipts", "reason"}
# A local evidence reference PATH#COLLECTION/FIELD=VALUE names the one object of the top-level JSON array
# COLLECTION of PATH whose string FIELD equals VALUE, and binds the digest() of that object, so an edit to
# another record of a shared registry leaves the receipt fresh. A claim of docs/state/research_state.json keeps that
# path in its references when it settles and moves to research_state_resolved.json.
SELECTOR = re.compile(r"(?P<collection>[^/=]+)/(?P<field>[^/=]+)=(?P<value>.+)\Z")


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        require(key not in result, f"duplicate JSON key: {key}")
        result[key] = value
    return result


def loads(text: str) -> Any:
    return json.loads(text, object_pairs_hook=unique_object)


def encoded(value: Any) -> str:
    return json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n"


def digest(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def text(value: Any, label: str) -> None:
    require(isinstance(value, str) and bool(value.strip()), f"{label}: nonempty text required")
    require(not any(ord(character) < 32 for character in value), f"{label}: single-line text required")


def strings(value: Any, label: str) -> None:
    require(isinstance(value, list), f"{label}: list required")
    for member in value:
        text(member, label)
    require(len(value) == len(set(value)), f"{label}: duplicate entries")


def local_path(root: Path, reference: str) -> Path:
    """The file a reference names: a path under root, or a ``gororoba-math:rocq/quantum/NAME.v`` source of the
    gororoba-math checkout that $GOROROBA_MATH names at the pin (gororoba_quantum/math_sources.py)."""
    reference = math_sources.relocated_reference(reference, root) or reference
    if reference.startswith(math_sources.REFERENCE_PREFIX):
        require(
            math_sources.REFERENCE_PATTERN.fullmatch(reference) is not None,
            f"malformed gororoba-math reference: {reference}",
        )
        try:
            return math_sources.resolve_reference(reference, math_sources.checkout(os.environ, root), root)
        except math_sources.MathSourcesError as error:
            raise ValueError(str(error)) from error
    path = PurePosixPath(reference.split("#", 1)[0])
    # A reference to a plan stays valid when the plan closes or reopens and its file changes folder.
    if Path(path).parent in (DIRECTORY, OPEN) and not (root / path).is_file():
        path = PurePosixPath(OPEN if Path(path).parent == DIRECTORY else DIRECTORY, path.name)
    require(bool(path.parts) and not path.is_absolute() and ".." not in path.parts, "repository-relative path required")
    require(not str(path).startswith("docs/local/"), "ignored local planning sources need a retained successor")
    target = root / path
    require(target.resolve().is_relative_to(root.resolve()), "reference escapes repository")
    return target


def deferred(root: Path, value: str) -> bool:
    """Whether a reference names a source of gororoba-math while GOROROBA_MATH is unset.

    The file is unreadable then, so existence and digest checks leave the reference unchecked; the gates that declare
    ``requires: ["gororoba-math"]`` (core-270, core-plan-tracker) skip without the checkout and never report a pass.
    """
    named = math_sources.relocated_reference(value, root) or value
    return math_sources.REFERENCE_PATTERN.fullmatch(named) is not None and not os.environ.get(
        math_sources.ENVIRONMENT_VARIABLE
    )


def reference(root: Path, value: str) -> None:
    text(value, "reference")
    if deferred(root, value):
        return
    if value.startswith("https://"):
        parsed = urlsplit(value)
        require(
            bool(parsed.hostname) and parsed.username is None and parsed.password is None, "invalid HTTPS reference"
        )
    else:
        require(local_path(root, value).is_file(), f"missing reference: {value}")


def observed(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def timestamp(value: Any) -> None:
    text(value, "observed_at")
    require(observed(value).utcoffset() is not None, "timestamp needs timezone")


def obligation(plan: dict[str, Any], step: dict[str, Any] | None = None) -> str:
    parent = {key: plan.get(key, []) for key in ("id", "scope", "depends_on")}
    if step is not None:
        return digest(
            {"plan": parent, "step": {key: step.get(key, []) for key in ("id", "action", "acceptance", "depends_on")}}
        )
    return digest({"plan": parent, "steps": [obligation(plan, item) for item in plan.get("steps", [])]})


def check_kernel_replay(root: Path, receipt: dict[str, Any]) -> None:
    """Check the retained command statuses and kernel comparison at the observation revision."""
    ref = receipt["kernel_replay"]
    matches = [e for e in receipt["evidence"] if e["ref"] == ref]
    require(len(matches) == 1, "kernel replay needs one local evidence digest")
    blob = subprocess.run(
        ["git", "-C", str(root), "cat-file", "blob", f"{receipt['revision']}:{ref}"], capture_output=True
    )
    require(blob.returncode == 0, "kernel replay record missing at revision")
    require(hashlib.sha256(blob.stdout).hexdigest() == matches[0]["sha256"], "kernel replay digest differs")
    data = loads(blob.stdout.decode("utf-8"))
    fields = {"observed_at", "map_scale_exit", "fingerprint_exit", "baseline_sha256", "kernel_sha256"}
    require(isinstance(data, dict) and set(data) == fields, "kernel replay fields differ")
    require(data["observed_at"] == receipt["observed_at"], "kernel replay observation time differs")
    for key in ("map_scale_exit", "fingerprint_exit"):
        require(type(data[key]) is int and data[key] == 0, f"kernel replay needs integer zero for {key}")
    value = data["kernel_sha256"]
    require(isinstance(value, str) and bool(HEX.fullmatch(value)), "kernel replay needs SHA-256")
    require(value == data["baseline_sha256"], "kernel replay differs from baseline")


def protected_receipt(receipt: dict[str, Any]) -> bool:
    return bool(receipt.get("required_clauses")) or "kernel_replay" in receipt


def check_receipts(root: Path, receipts: Any, scope: str, closed: bool = False) -> None:
    """Check receipt shape; the cited local files must exist at HEAD unless the plan is closed, whose receipts are
    history that their revision pins in Git."""
    require(isinstance(receipts, list), "receipts: list required")
    for receipt in receipts:
        require(isinstance(receipt, dict), "receipt: object required")
        require(
            set(receipt) - {"required_clauses", "kernel_replay"}
            == {"scope_sha256", "result", "observed_at", "evidence", "revision"},
            "receipt fields differ",
        )
        require(receipt["scope_sha256"] == scope, "completion receipt scope differs; reassess obligation")
        text(receipt["result"], "receipt result")
        strings(receipt.get("required_clauses", []), "required_clauses")
        timestamp(receipt["observed_at"])
        require(bool(re.fullmatch(r"[0-9a-f]{40}", receipt["revision"])), "receipt revision needs full Git object ID")
        require(isinstance(receipt["evidence"], list) and bool(receipt["evidence"]), "receipt needs evidence")
        for evidence in receipt["evidence"]:
            require(isinstance(evidence, dict) and set(evidence) == {"ref", "sha256"}, "evidence needs ref and sha256")
            if not closed or evidence["ref"].startswith("https://"):
                reference(root, evidence["ref"])
            if not evidence["ref"].startswith("https://"):
                selector(evidence["ref"])
            require(bool(HEX.fullmatch(evidence["sha256"])), "evidence digest needs SHA-256")

    declared = None
    for entry in receipts:
        when = observed(entry["observed_at"])
        if declared is not None:
            require(when >= declared, "receipt predates required clauses or kernel replay")
        if protected_receipt(entry):
            declared = when

    replay = False
    required: dict[str, re.Pattern[str]] = {}
    for receipt in sorted(receipts, key=lambda entry: observed(entry["observed_at"])):
        replay = replay or "kernel_replay" in receipt
        if replay:
            ref = receipt.get("kernel_replay")
            text(ref, "kernel replay evidence")
            require(
                all(part not in {".", ".."} and re.fullmatch(r"[A-Za-z0-9_.-]+", part) for part in ref.split("/"))
                and PurePosixPath(ref).suffix.lower() == ".json",
                "kernel replay path",
            )
            require(sum(e["ref"] == ref for e in receipt["evidence"]) == 1, "kernel replay needs one evidence file")
            require(
                receipt["result"] == "Both commands exit 0. Kernel digest matches bit for bit.",
                "kernel replay requires the canonical result",
            )
        for clause in receipt.get("required_clauses", []):
            phrase = " ".join(clause.casefold().split())
            if phrase not in required:
                end = r"(?!\w|\.\d)" if phrase[-1].isdigit() else r"(?!\w)"
                start = r"(?<!\w)(?<!\d\.)(?<![+-])" if phrase[0].isdigit() else r"(?<!\w)"
                required[phrase] = re.compile(start + re.escape(phrase) + end)
        if required:
            result = " ".join(receipt["result"].casefold().split())
            for phrase, pattern in required.items():
                detail = "incompatible kernel replay clause" if replay else "missing required clause"
                require(pattern.search(result) is not None, f"{detail}: {phrase}")


HEADING = re.compile(r"heading=(?P<heading>.+)\Z")


def section_digest(content: bytes, title: str) -> str | None:
    """Bind a unique ATX heading and its descendants, preserving the original line endings."""
    lines = content.splitlines(keepends=True)
    fence = ""
    start = end = len(lines)
    level = 0
    for index, raw in enumerate(lines):
        line = raw.decode("utf-8", errors="surrogateescape").rstrip("\r\n")
        if fence:
            closing = line.lstrip(" ").rstrip(" \t")
            if not line.startswith(("    ", "\t")) and len(closing) >= len(fence) and not closing.strip(fence[0]):
                fence = ""
            continue
        opening = re.match(r" {0,3}(`{3,}|~{3,})", line)
        if opening and (opening[1][0] == "~" or "`" not in line[opening.end() :]):
            fence = opening[1]
            continue
        heading = re.fullmatch(r" {0,3}(#{1,6})([ \t].*|)", line)
        if not heading:
            continue
        depth = len(heading[1])
        if depth <= level and end == len(lines):
            end = index
        label = heading[2].rstrip(" \t")
        unmarked = label.rstrip("#")
        if unmarked.endswith((" ", "\t")):
            label = unmarked
        if label.strip() == title:
            if level:
                return None
            start, level = index, depth
    return hashlib.sha256(b"".join(lines[start:end])).hexdigest() if level else None


def selector(reference: str) -> re.Match[str] | None:
    """The record or heading selector of a local evidence reference; None for a reference to a whole file."""
    path, separator, fragment = reference.partition("#")
    if not separator:
        return None
    if path.endswith(".md") and (heading := HEADING.fullmatch(fragment)):
        text(heading["heading"], "heading")
        return heading
    match = SELECTOR.fullmatch(fragment)
    require(
        match is not None and path.endswith(".json"),
        f"evidence selector needs FILE.json#COLLECTION/FIELD=VALUE or FILE.md#heading=TITLE: {reference}",
    )
    return match


@functools.lru_cache(maxsize=16)
def json_document(content: bytes) -> Any:
    return loads(content.decode("utf-8"))


def selected_record(root: Path, reference: str) -> dict[str, Any] | None:
    """The one record a selector names; None when no record or several records match."""
    match = selector(reference)
    if match is None:
        raise ValueError(f"evidence reference names no record: {reference}")
    path = local_path(root, reference)
    if not path.is_file():
        return None
    document = json_document(path.read_bytes())
    if path == local_path(root, research_registry.REGISTRY):
        resolved = research_registry.resolved_path(path)
        if not resolved.is_file():
            return None
        document = research_registry.join(document, json_document(resolved.read_bytes()))
    members = document.get(match["collection"]) if isinstance(document, dict) else None
    found = [
        member
        for member in (members if isinstance(members, list) else [])
        if isinstance(member, dict) and member.get(match["field"]) == match["value"]
    ]
    return found[0] if len(found) == 1 else None


def evidence_digest(root: Path, reference: str) -> str | None:
    """The SHA-256 a local evidence reference binds: the checkout bytes of a file, a Markdown section,
    or a selected JSON record. Missing and ambiguous inputs return None."""
    match = selector(reference)
    if match is not None and match.re is HEADING:
        path = local_path(root, reference)
        return section_digest(path.read_bytes(), match["heading"]) if path.is_file() else None
    if match is None:
        path = local_path(root, reference)
        return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
    record = selected_record(root, reference)
    return None if record is None else digest(record)


def newest_receipt(item: dict[str, Any]) -> dict[str, Any] | None:
    """The receipt with the latest observed_at, the later listed on a tie; None for an item without one."""
    receipts = item.get("receipts", [])
    if not receipts:
        return None
    return max(enumerate(receipts), key=lambda pair: (observed(pair[1]["observed_at"]), pair[0]))[1]


def receipt_freshness(root: Path, plan: dict[str, Any]) -> list[str]:
    """Name each local input whose bytes differ from the digest in the newest receipt of the plan or a step.

    The newest receipt has the latest observed_at, the later listed on a tie. Older receipts stay as history, so
    a revalidation appends a receipt binding the current bytes and leaves the one it supersedes in place.
    """
    stale = []
    digests: dict[str, str | None] = {}
    for item in [plan, *plan.get("steps", [])]:
        newest = newest_receipt(item)
        if newest is None:
            continue
        for evidence in newest["evidence"]:
            if evidence["ref"].startswith("https://"):
                continue
            ref = evidence["ref"]
            if deferred(root, ref):
                continue
            if ref not in digests:
                digests[ref] = evidence_digest(root, ref)
            if digests[ref] != evidence["sha256"]:
                stale.append(f"{item['id']}: revalidation required for {evidence['ref']}")
    return sorted(set(stale))


def _validate_one(item: tuple[str, dict[str, Any]]) -> None:
    root_string, plan = item
    root = Path(root_string)
    require(isinstance(plan, dict), "plan: object required")
    require(set(plan) <= PLAN_KEYS, f"unknown plan fields: {sorted(set(plan) - PLAN_KEYS)}")
    require(plan.get("schema") == SCHEMA, "unsupported work-plan schema")
    require(isinstance(plan.get("id"), str) and bool(IDENTIFIER.fullmatch(plan["id"])), "invalid plan ID")
    text(plan.get("summary"), "summary")
    for optional in ("scope", "owner", "next_action", "disposition", "resolution"):
        if optional in plan:
            text(plan[optional], optional)
    require(len(plan["summary"]) <= 300, "summary exceeds 300 characters")
    require(plan.get("kind") in KINDS, "invalid plan kind")
    require(plan.get("state") in STATES, "invalid plan lifecycle")
    strings(plan.get("sources"), "sources")
    require(bool(plan["sources"]), "plan needs source context")
    for source in plan["sources"]:
        reference(root, source)
    reconciliation: Any = plan.get("reconciliation")
    require(isinstance(reconciliation, dict), "reconciliation required")
    require(set(reconciliation) == {"status", "note"}, "reconciliation needs status and note")
    require(reconciliation["status"] in {"verified", "historical", "unresolved"}, "invalid reconciliation status")
    text(reconciliation["note"], "reconciliation note")
    for key in ("depends_on", "related", "claims", "acquisitions"):
        strings(plan.get(key, []), key)
    if plan["state"] in {"planned", "active", "paused"}:
        for key in ("scope", "owner", "next_action"):
            text(plan.get(key), key)
        require(bool(plan.get("steps")), "committed plan needs steps")
    if plan["state"] == "paused":
        pause: Any = plan.get("pause")
        require(
            isinstance(pause, dict) and set(pause) == {"last_result", "next_action", "resume_when"},
            "pause capsule required",
        )
        for value in pause.values():
            text(value, "pause field")
    if plan["state"] == "closed":
        require(plan.get("disposition") in {"completed", "cancelled", "superseded"}, "closed disposition required")
        text(plan.get("resolution"), "resolution")
        if plan["disposition"] == "superseded":
            strings(plan.get("superseded_by"), "superseded_by")
            require(bool(plan["superseded_by"]), "superseded plan needs successor")
    steps = plan.get("steps", [])
    require(isinstance(steps, list), "steps: list required")
    require(all(isinstance(step, dict) for step in steps), "step: object required")
    for step in steps:
        require(set(step) <= STEP_KEYS, "unknown step fields")
        require(isinstance(step.get("id"), str) and bool(IDENTIFIER.fullmatch(step["id"])), "invalid step ID")
        for key in ("action", "acceptance"):
            text(step.get(key), key)
        require(step.get("state") in {"todo", "doing", "done", "cancelled"}, "invalid step state")
        strings(step.get("depends_on", []), "step dependencies")
        if step["state"] == "cancelled":
            text(step.get("reason"), "cancellation reason")
        if step["state"] == "done":
            require(bool(step.get("receipts")), "completed step needs receipt")
        check_receipts(root, step.get("receipts", []), obligation(plan, step), plan["state"] == "closed")
    require(len({step["id"] for step in steps}) == len(steps), "duplicate step ID")
    if plan["state"] == "closed":
        require(all(step["state"] in {"done", "cancelled"} for step in steps), "closed plan has unfinished steps")
    require(sum(step["state"] == "doing" for step in steps) <= 1, "one active step per plan")
    if plan.get("disposition") == "completed" and plan["state"] == "closed":
        require(bool(steps) and all(step["state"] == "done" for step in steps), "completed plan needs all steps done")
        require(bool(plan.get("receipts")), "completed plan needs closure receipt")
    check_receipts(root, plan.get("receipts", []), obligation(plan), plan["state"] == "closed")


def node_key(plan_id: str, value: str) -> str:
    return value if "/" in value else f"{plan_id}/{value}"


def graph(plans: dict[str, dict[str, Any]]) -> dict[str, list[str]]:
    edges: dict[str, list[str]] = {}
    for name, plan in plans.items():
        edges[name] = list(plan.get("depends_on", []))
        for step in plan.get("steps", []):
            edges[f"{name}/{step['id']}"] = [*edges[name], *(node_key(name, ref) for ref in step.get("depends_on", []))]
        edges[name] += [f"{name}/{step['id']}" for step in plan.get("steps", [])]
    return edges


def is_done(plans: dict[str, dict[str, Any]], node: str) -> bool:
    name, separator, step_id = node.partition("/")
    plan = plans[name]
    if separator:
        return next(step for step in plan["steps"] if step["id"] == step_id)["state"] == "done"
    return plan["state"] == "closed" and plan.get("disposition") == "completed"


def validate(root: Path, plans: dict[str, dict[str, Any]]) -> None:
    parallel.ordered_map(_validate_one, [(str(root), plan) for plan in plans.values()])
    edges = graph(plans)
    visited: set[str] = set()
    visiting: set[str] = set()

    def visit(node: str) -> None:
        require(node in edges, f"missing dependency: {node}")
        require(node not in visiting, f"blocking dependency cycle at {node}")
        if node in visited:
            return
        visiting.add(node)
        for dependency in edges[node]:
            visit(dependency)
        visiting.remove(node)
        visited.add(node)

    for node in edges:
        visit(node)
    registry_path = root / "docs/state/research_state.json"
    registry = research_registry.load(registry_path) if registry_path.exists() else {"claims": [], "acquisitions": []}
    for name, plan in plans.items():
        require(name == plan["id"], "plan filename and ID differ")
        for key in ("related", "superseded_by"):
            require(all(ref in plans and ref != name for ref in plan.get(key, [])), f"{name}: missing or self {key}")
        for key in ("claims", "acquisitions"):
            known = {entry["id"] for entry in registry[key]}
            require(set(plan.get(key, [])) <= known, f"{name}: unknown {key} reference")
        for step in plan.get("steps", []):
            if step["state"] in {"doing", "done"}:
                dependencies = edges[f"{name}/{step['id']}"]
                require(
                    all(is_done(plans, ref) for ref in dependencies), f"{name}/{step['id']}: prerequisite unfinished"
                )


def home(plan: dict[str, Any]) -> Path:
    return DIRECTORY if plan.get("state") == "closed" else OPEN


def plan_files(root: Path) -> list[Path]:
    return sorted(path for folder in (DIRECTORY, OPEN) for path in (root / folder).glob("*.json"))


def load(root: Path) -> dict[str, dict[str, Any]]:
    # A plan that changes folder during the reading can be absent from both listings, so the files are listed again.
    for _ in range(5):
        files = plan_files(root)
        try:
            texts = [path.read_text(encoding="utf-8") for path in files]
        except FileNotFoundError:
            continue
        if files == plan_files(root):
            break
    else:
        raise ValueError("the plan files changed during five readings; run it again")
    plans: dict[str, dict[str, Any]] = {}
    for path, text in zip(files, texts, strict=True):
        plan = loads(text)
        require(path.stem not in plans, f"{path.stem}: a file in {DIRECTORY} and one in {OPEN}; keep one")
        folder = path.parent.relative_to(root)
        right = home(plan) if isinstance(plan, dict) else folder
        require(folder == right, f"{path.stem}: its state belongs in {right}; move the file there")
        plans[path.stem] = plan
    return plans


def blockers(plans: dict[str, dict[str, Any]], plan: dict[str, Any]) -> list[str]:
    blocked = [ref for ref in plan.get("depends_on", []) if not is_done(plans, ref)]
    unfinished = [step for step in plan.get("steps", []) if step["state"] in {"todo", "doing"}]
    missing = [
        [
            node_key(plan["id"], ref)
            for ref in step.get("depends_on", [])
            if not is_done(plans, node_key(plan["id"], ref))
        ]
        for step in unfinished
    ]
    if missing and all(missing):
        blocked += sorted({ref for dependencies in missing for ref in dependencies})
    if plan["state"] == "paused":
        blocked.append(plan["pause"]["resume_when"])
    if plan["reconciliation"]["status"] == "unresolved":
        blocked.append("reconciliation evidence unresolved")
    return blocked
