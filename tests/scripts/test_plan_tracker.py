"""Planning mutations preserve scope, dependency and execution-authority boundaries."""

from __future__ import annotations

import copy
import hashlib
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import plan_inventory
import plan_records as records
import plan_tracker as tracker
import pytest


@pytest.fixture
def root(tmp_path: Path) -> Path:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    (tmp_path / "context.md").write_text("# Question\n\nA bounded source.\n")
    subprocess.run(["git", "-C", str(tmp_path), "add", "context.md"], check=True)
    subprocess.run(
        [
            "git",
            "-C",
            str(tmp_path),
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@example.invalid",
            "-c",
            "commit.gpgsign=false",
            "commit",
            "-qm",
            "test: retain context",
        ],
        check=True,
    )
    return tmp_path


def plan(name: str = "bounded-investigation") -> dict[str, Any]:
    return {
        "schema": records.SCHEMA,
        "id": name,
        "kind": "investigation",
        "summary": "Test a bounded conjecture.",
        "sources": ["context.md"],
        "state": "planned",
        "scope": "Finite counterexample search.",
        "owner": "investigator",
        "next_action": "Enumerate the specified domain.",
        "reconciliation": {"status": "verified", "note": "The context file supplies the question."},
        "steps": [
            {
                "id": "find-counterexample",
                "action": "Enumerate the finite domain.",
                "acceptance": "Retain the checked domain and any counterexample.",
                "state": "todo",
            }
        ],
    }


def receipt(root: Path, item: dict[str, Any], step: dict[str, Any] | None = None) -> dict[str, Any]:
    return {
        "scope_sha256": records.obligation(item, step),
        "result": "A counterexample refutes the hypothesis.",
        "observed_at": "2026-10-23T12:00:00Z",
        "revision": plan_inventory.git(root, "rev-parse", "HEAD"),
        "evidence": [{"ref": "context.md", "sha256": hashlib.sha256((root / "context.md").read_bytes()).hexdigest()}],
    }


def invoke(root: Path, *arguments: str) -> int:
    return tracker.run(tracker.parser().parse_args(["--root", str(root), *arguments]))


def test_capture_render_query_and_pause(root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    invoke(root, "capture", "bounded-investigation", "--summary", "Test the conjecture.", "--source", "context.md")
    draft = records.load(root)["bounded-investigation"]
    if draft["state"] != "inbox":
        raise RuntimeError("capture must not commit work")
    patch = root / "patch.json"
    proposed = plan()
    patch.write_text(records.encoded({key: value for key, value in proposed.items() if key not in {"id", "schema"}}))
    invoke(root, "update", proposed["id"], "--input", str(patch))
    invoke(
        root,
        "pause",
        proposed["id"],
        "--last-result",
        "Found a candidate.",
        "--next-action",
        "Check its sign.",
        "--resume-when",
        "The sign convention is resolved.",
    )
    invoke(root, "render", "--write")
    invoke(root, "check")
    before = {path: path.read_bytes() for path in root.rglob("*") if path.is_file() and ".git" not in path.parts}
    invoke(root, "list", "--blocked", "--json")
    invoke(root, "show", proposed["id"])
    invoke(root, "search", "sign")
    after = {path: path.read_bytes() for path in before}
    if before != after:
        raise RuntimeError("read commands mutated planning files")
    if "Check its sign" not in capsys.readouterr().out:
        raise RuntimeError("resume action is absent")
    invoke(root, "resume", proposed["id"])
    if records.load(root)[proposed["id"]]["state"] != "active":
        raise RuntimeError("resume must reactivate committed work")


def test_completed_falsification_and_historical_revalidation(root: Path) -> None:
    item = plan()
    step = item["steps"][0]
    step.update(state="done", receipts=[receipt(root, item, step)])
    item.update(
        state="closed", disposition="completed", resolution="Finite claim refuted.", receipts=[receipt(root, item)]
    )
    records.validate(root, {item["id"]: item})
    (root / "context.md").write_text("# Expanded context\n")
    records.validate(root, {item["id"]: item})
    if not records.receipt_freshness(root, item):
        raise RuntimeError("changed receipt inputs must request revalidation")
    stale = copy.deepcopy(item)
    newer = receipt(root, item, step) | {"observed_at": "2026-10-24T12:00:00Z"}
    step["receipts"].append(newer)
    if records.receipt_freshness(root, item) != [f"{item['id']}: revalidation required for context.md"]:
        raise RuntimeError("a step revalidation leaves the plan receipt stale")
    step["receipts"].insert(0, step["receipts"].pop())
    if records.receipt_freshness(root, item) != [f"{item['id']}: revalidation required for context.md"]:
        raise RuntimeError("the newest receipt is chosen by observed_at, not list position")
    tracker.publish(root, {}, item)
    revalidation = root / "revalidation.json"
    revalidation.write_text(records.encoded(receipt(root, item) | {"observed_at": "2026-10-24T12:00:00Z"}))
    invoke(root, "update", item["id"], "--receipt", str(revalidation))
    revalidated = records.load(root)[item["id"]]
    if records.receipt_freshness(root, revalidated) or len(revalidated["receipts"]) != 2:
        raise RuntimeError("update --receipt appends a plan revalidation and keeps the superseded receipt")
    if records.receipt_freshness(root, stale) != sorted(
        f"{name}: revalidation required for context.md" for name in (item["id"], step["id"])
    ):
        raise RuntimeError("the superseded receipts alone still request revalidation")
    step["acceptance"] = "Prove the universal claim."
    with pytest.raises(ValueError, match="scope differs"):
        records.validate(root, {item["id"]: item})


@pytest.mark.parametrize(
    "defect",
    [
        "unknown",
        "missing-source",
        "duplicate-step",
        "missing-receipt",
        "cancelled-dependency",
        "cycle",
        "escape",
        "ignored",
    ],
)
def test_invalid_records(root: Path, defect: str) -> None:
    item = plan()
    step = item["steps"][0]
    if defect == "unknown":
        item["approved"] = True
    elif defect == "missing-source":
        item["sources"] = ["missing.md"]
    elif defect == "duplicate-step":
        item["steps"].append(copy.deepcopy(step))
    elif defect == "missing-receipt":
        step["state"] = "done"
    elif defect == "cancelled-dependency":
        step.update(state="cancelled", reason="Wrong question.")
        item["steps"].append(
            {
                "id": "analyze",
                "action": "Analyze.",
                "acceptance": "Result retained.",
                "state": "doing",
                "depends_on": [step["id"]],
            }
        )
    elif defect == "cycle":
        step["depends_on"] = [step["id"]]
    elif defect == "escape":
        item["sources"] = ["../context.md"]
    elif defect == "ignored":
        item["sources"] = ["docs/local/plans/context.md"]
    with pytest.raises(ValueError):
        records.validate(root, {item["id"]: item})


def test_related_cycles_and_cross_plan_dependencies(root: Path) -> None:
    first, second = plan("first-plan"), plan("second-plan")
    first["related"], second["related"] = [second["id"]], [first["id"]]
    records.validate(root, {first["id"]: first, second["id"]: second})
    second["depends_on"] = [first["id"]]
    second["steps"][0]["state"] = "doing"
    with pytest.raises(ValueError, match="prerequisite unfinished"):
        records.validate(root, {first["id"]: first, second["id"]: second})


def test_duplicate_json_keys() -> None:
    with pytest.raises(ValueError, match="duplicate JSON key"):
        records.loads('{"state": "planned", "state": "closed"}')


def test_invalid_mutation_leaves_record_bytes(root: Path) -> None:
    item = plan()
    tracker.publish(root, {}, item)
    path = root / records.OPEN / f"{item['id']}.json"
    before = path.read_bytes()
    with pytest.raises(ValueError, match="receipt"):
        invoke(root, "step", item["id"], "find-counterexample", "--state", "done")
    if path.read_bytes() != before:
        raise RuntimeError("invalid update changed the record")


def test_render_determinism_limit_and_view_independence(root: Path) -> None:
    plans = {}
    for number in range(14):
        item = plan(f"investigation-{number}")
        item["state"] = "active"
        plans[item["id"]] = item
        tracker.publish(root, plans, item)
    forward = tracker.rendered(root, plans)
    backward = tracker.rendered(root, dict(reversed(list(plans.items()))))
    if forward != backward or "Showing 12 of 14" not in forward[tracker.INDEX]:
        raise RuntimeError("views must be deterministic and bounded")
    invoke(root, "render", "--write")
    (root / tracker.INDEX).write_text("handwritten status\n")
    (root / tracker.CATALOGUE).unlink()
    if invoke(root, "check") != 0:
        raise RuntimeError("check validates records and never compares a rendered view")


def test_semantic_merge_reports_clean_text_scope_receipt_overlap() -> None:
    item = plan()
    base = {item["id"]: item}
    left, right = copy.deepcopy(base), copy.deepcopy(base)
    left[item["id"]]["steps"][0]["acceptance"] = "Expanded domain."
    right[item["id"]]["steps"][0]["state"] = "done"
    findings = tracker.merge_findings(base, left, right)
    if len(findings) != 1 or findings[0]["overlap"]:
        raise RuntimeError("disjoint textual fields still require semantic reconciliation")
    right = {**base, "independent-plan": plan("independent-plan")}
    if tracker.merge_findings(base, left, right):
        raise RuntimeError("independent plan edits should compose")


def test_scan_includes_ignored_local_and_embedded_queue(root: Path) -> None:
    local = root / "docs/local/plans/question.md"
    local.parent.mkdir(parents=True)
    local.write_text("# Local investigation\n")
    (root / ".gitignore").write_text("docs/local/\n")
    embedded = root / "docs/design/circuit.md"
    embedded.parent.mkdir(parents=True)
    embedded.write_text("# Circuit design\n")
    result = plan_inventory.scan(root, True)
    names = {source["path"] for source in result["sources"]}
    if names != {"docs/local/plans/question.md", "docs/design/circuit.md"}:
        raise RuntimeError(f"inventory omitted planning material: {names}")
    if str(root) in records.encoded(result):
        raise RuntimeError("public inventory leaked a machine-local path")


def test_provider_approval_is_not_a_plan_field(root: Path) -> None:
    item = plan()
    item.update(
        kind="experiment",
        state="paused",
        pause={
            "last_result": "Case drafted.",
            "next_action": "Obtain case-specific approval.",
            "resume_when": "Human approves the frozen case.",
        },
    )
    records.validate(root, {item["id"]: item})
    item["execution_authorized"] = True
    with pytest.raises(ValueError, match="unknown plan fields"):
        records.validate(root, {item["id"]: item})


def test_receipt_binds_parent_and_closure_members(root: Path) -> None:
    item = plan()
    step = item["steps"][0]
    step.update(state="done", receipts=[receipt(root, item, step)])
    item.update(state="closed", disposition="completed", resolution="Bounded result retained.")
    item["receipts"] = [receipt(root, item)]
    modified = copy.deepcopy(item)
    modified["scope"] = "Expanded scientific domain."
    with pytest.raises(ValueError, match="scope differs"):
        records.validate(root, {modified["id"]: modified})
    another = copy.deepcopy(step)
    another["id"] = "second-obligation"
    another["receipts"] = [receipt(root, item, another)]
    item["steps"].append(another)
    with pytest.raises(ValueError, match="scope differs"):
        records.validate(root, {item["id"]: item})


def commit(root: Path, message: str) -> str:
    subprocess.run(["git", "-C", str(root), "add", "-A"], check=True)
    subprocess.run(
        ["git", "-C", str(root), "-c", "user.name=Test", "-c", "user.email=test@example.invalid"]
        + ["-c", "commit.gpgsign=false", "commit", "-qm", message],
        check=True,
    )
    return plan_inventory.git(root, "rev-parse", "HEAD")


def test_check_base_holds_closed_and_receipted_plans_to_fresh_evidence(root: Path) -> None:
    item = plan()
    step = item["steps"][0]
    step.update(state="done", receipts=[receipt(root, item, step)])
    tracker.publish(root, {}, item)
    invoke(root, "render", "--write")
    base = commit(root, "plans: retain the done step")
    (root / "context.md").write_text("# Expanded context\n")
    invoke(root, "render", "--write")
    commit(root, "context: expand the question")
    if invoke(root, "check", "--base", base) != 0:
        raise RuntimeError("a stale receipt on a plan the change leaves alone keeps only the view flag")
    item.update(state="closed", disposition="completed", resolution="Finite claim refuted.")
    item["receipts"] = [receipt(root, item) | {"observed_at": "2026-10-24T12:00:00Z"}]
    tracker.publish(root, {}, item)
    invoke(root, "render", "--write")
    commit(root, "plans: close over a stale step receipt")
    with pytest.raises(ValueError, match="find-counterexample: revalidation required for context.md"):
        invoke(root, "check", "--base", base)
    step["receipts"].append(receipt(root, item, step) | {"observed_at": "2026-10-24T12:00:00Z"})
    tracker.publish(root, {}, item)
    invoke(root, "render", "--write")
    commit(root, "plans: revalidate the step")
    if invoke(root, "check", "--base", base) != 0:
        raise RuntimeError("revalidated receipts admit the closure")
    step["receipts"].append(receipt(root, item, step) | {"observed_at": "2026-10-25T12:00:00Z", "revision": "0" * 40})
    tracker.publish(root, {}, item)
    invoke(root, "render", "--write")
    commit(root, "plans: cite a revision outside the history")
    with pytest.raises(ValueError, match="0{40} is not an ancestor of HEAD"):
        invoke(root, "check", "--base", base)


def test_closed_plans_are_history_and_closing_needs_fresh_evidence(root: Path) -> None:
    (root / "registry.json").write_text('{"rows": [{"name": "replay", "cmd": "true"}]}\n')
    item = plan()
    step = item["steps"][0]
    observed = receipt(root, item, step)
    observed["evidence"].append(
        {
            "ref": "registry.json#rows/name=replay",
            "sha256": records.evidence_digest(root, "registry.json#rows/name=replay"),
        }
    )
    step.update(state="done", receipts=[observed])
    tracker.publish(root, {}, item)
    commit(root, "test: step done")
    (root / "context.md").write_text("# Expanded context\n")
    (root / "registry.json").unlink()
    with pytest.raises(ValueError, match="missing reference"):
        records.validate(root, {item["id"]: item})
    commit(root, "test: move the evidence")
    closing = receipt(root, item) | {"evidence": observed["evidence"]}
    item.update(state="closed", disposition="completed", resolution="Finite claim refuted.", receipts=[closing])
    records.validate(root, {item["id"]: item})
    tracker.publish(root, {}, item)
    commit(root, "test: close on moved evidence")
    with pytest.raises(ValueError, match="revalidation required for context.md"):
        invoke(root, "check", "--base", "HEAD~1")
    if "revalidation required" in tracker.entry(root, {item["id"]: item}, item):
        raise RuntimeError("a closed plan's view carries no revalidation flag")
    invoke(root, "check", "--base", "HEAD")


def test_record_selector_binds_one_registry_record(root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    registry = root / "registry.json"
    claims = [{"id": "target", "status": "open"}, {"id": "neighbor", "status": "open"}]

    def write(members: list[dict[str, Any]]) -> None:
        registry.write_text(records.encoded({"claims": members}))

    write(claims)
    ref = "registry.json#claims/id=target"
    invoke(root, "digest", ref)
    printed = capsys.readouterr().out.split()[0]
    if printed != records.digest(claims[0]):
        raise RuntimeError("digest prints the canonical digest of the selected record")
    item = plan()
    step = item["steps"][0]
    step.update(state="done", receipts=[receipt(root, item, step)])
    step["receipts"][0]["evidence"] = [{"ref": ref, "sha256": printed}]
    records.validate(root, {item["id"]: item})
    write([claims[0], {"id": "neighbor", "status": "established"}, {"id": "added", "status": "open"}])
    if records.receipt_freshness(root, item):
        raise RuntimeError("edits to other records leave a selected record fresh")
    stale = [f"{step['id']}: revalidation required for {ref}"]
    for members in (
        [{"id": "target", "status": "established"}],
        [{"id": "neighbor", "status": "open"}],
        [claims[0], claims[0]],
    ):
        write(members)
        if records.receipt_freshness(root, item) != stale:
            raise RuntimeError(f"a changed, missing or ambiguous record requests revalidation: {members}")
    for malformed in ("registry.json#claims", "context.md#claims/id=target"):
        step["receipts"][0]["evidence"] = [{"ref": malformed, "sha256": printed}]
        with pytest.raises(ValueError, match="evidence selector needs"):
            records.validate(root, {item["id"]: item})


def test_runnable_frontier_and_closed_unfinished_steps(root: Path) -> None:
    item = plan()
    item["steps"][0]["depends_on"] = ["later-prerequisite"]
    item["steps"].append(
        {
            "id": "later-prerequisite",
            "action": "Check convention.",
            "acceptance": "Source identity retained.",
            "state": "todo",
        }
    )
    records.validate(root, {item["id"]: item})
    if records.blockers({item["id"]: item}, item):
        raise RuntimeError("a runnable prerequisite must remain discoverable")
    item.update(state="closed", disposition="cancelled", resolution="Scope abandoned.")
    with pytest.raises(ValueError, match="unfinished steps"):
        records.validate(root, {item["id"]: item})


def test_inbox_optional_fields_are_typed(root: Path) -> None:
    item = plan()
    item.update(state="inbox", next_action=None)
    with pytest.raises(ValueError, match="next_action"):
        records.validate(root, {item["id"]: item})


def test_ignored_json_inventory(root: Path) -> None:
    path = root / "docs/local/plans/case.json"
    path.parent.mkdir(parents=True)
    path.write_text("{}\n")
    (root / ".gitignore").write_text("docs/local/\n")
    inventory = plan_inventory.scan(root)
    if "docs/local/plans/case.json" not in {row["path"] for row in inventory["sources"]}:
        raise RuntimeError("ignored JSON plan was lost")


def test_same_checkout_cli_updates_serialize(root: Path) -> None:
    item = plan()
    tracker.publish(root, {}, item)
    updates = [("--summary", "Revised question."), ("--owner", "second-investigator")]
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(lambda update: invoke(root, "update", item["id"], *update), updates))
    result = records.load(root)[item["id"]]
    if result["summary"] != "Revised question." or result["owner"] != "second-investigator":
        raise RuntimeError("concurrent CLI update was lost")


def test_closed_display_uses_resolution(root: Path) -> None:
    item = plan()
    item.update(state="closed", disposition="cancelled", resolution="A counterexample ended the question.", steps=[])
    display = tracker.entry(root, {item["id"]: item}, item)
    if "Next:" in display or "Resolution: A counterexample" not in display:
        raise RuntimeError("a closed plan must display its resolution")


def test_inventory_denominator_and_manifest_are_required(root: Path) -> None:
    item = plan()
    directory = root / "docs/evidence/plan-reconciliation"
    directory.mkdir(parents=True)
    legacy = root / "plans/quantum_dispatch.json"
    legacy.parent.mkdir()
    legacy.write_text('{"tasks": []}')
    sha = hashlib.sha256((root / "context.md").read_bytes()).hexdigest()
    source = {"path": "context.md", "sha256": sha, "worktrees": ["one"]}
    frozen: dict[str, Any] = {
        "schema": "plan-inventory-v1",
        "worktrees": [{"id": "one", "candidates": 1}],
        "sources": [source],
    }
    (directory / "scan.json").write_text(records.encoded(frozen))
    mapped = copy.deepcopy(frozen)
    mapped["sources"][0].update(disposition="plan", plans=[item["id"]], retained="context.md", retained_sha256=sha)
    mapped["legacy_tasks"] = []
    manifest = directory / "inventory.json"
    manifest.write_text(records.encoded(mapped))
    plan_inventory.check_retained_inventory(root, {item["id"]: item})
    (directory / "initial-inventory.json").write_text(records.encoded(mapped))
    with pytest.raises(ValueError, match="pair incomplete"):
        plan_inventory.check_retained_inventory(root, {item["id"]: item})
    (directory / "initial-scan.json").write_text(records.encoded(frozen))
    with pytest.raises(ValueError, match="predecessor missing"):
        plan_inventory.check_retained_inventory(root, {item["id"]: item})
    mapped["predecessor_inventory"] = "initial-inventory.json"
    manifest.write_text(records.encoded(mapped))
    plan_inventory.check_retained_inventory(root, {item["id"]: item})
    mapped["sources"] = []
    manifest.write_text(records.encoded(mapped))
    with pytest.raises(ValueError, match="source denominator differs"):
        plan_inventory.check_retained_inventory(root, {item["id"]: item})
    manifest.unlink()
    with pytest.raises(ValueError, match="manifest missing"):
        plan_inventory.check_retained_inventory(root, {item["id"]: item})


def test_detached_worktree_snapshot_ids_are_distinct(root: Path) -> None:
    subprocess.run(["git", "-C", str(root), "checkout", "--detach", "-q"], check=True)
    second = root / "second-checkout"
    subprocess.run(["git", "-C", str(root), "worktree", "add", "--detach", "-q", str(second), "HEAD"], check=True)
    inventory = plan_inventory.scan(root, True)
    if len({row["id"] for row in inventory["worktrees"]}) != 2:
        raise RuntimeError("detached worktrees at identical HEAD need distinct identities")


def test_section_receipt(root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    note = root / "context.md"
    section = "## Radial\npass\n```md\n \t```\n## Example\n```\n### Kernel\nmatch\n"
    note.write_text("# Plan\n" + section + "## Other\n")
    ref = "context.md#heading=Radial"
    invoke(root, "digest", ref)
    printed = capsys.readouterr().out.split()[0]
    if printed != hashlib.sha256(section.encode()).hexdigest():
        raise RuntimeError("digest must include children and fenced content")
    item = plan()
    step = item["steps"][0]
    step.update(state="done", receipts=[receipt(root, item, step)])
    step["receipts"][0]["evidence"] = [{"ref": ref, "sha256": printed}]
    records.validate(root, {item["id"]: item})
    note.write_bytes(("# Changed\n" + section + "## Sibling\n").encode() + b"\xff")
    if records.receipt_freshness(root, item):
        raise RuntimeError("a sibling edit staled the receipt")
    for content in (section.replace("match", "different"), section * 2, "# Removed\n"):
        note.write_text(content)
        if records.receipt_freshness(root, item) != [f"{step['id']}: revalidation required for {ref}"]:
            raise RuntimeError("changed, ambiguous and missing sections must stale the receipt")


def test_a_plan_file_stands_in_the_folder_of_its_state(root: Path) -> None:
    item = plan()
    name = f"{item['id']}.json"
    open_file, closed_file = root / records.OPEN / name, root / records.DIRECTORY / name

    def catalogue() -> str:
        return tracker.rendered(root, records.load(root))[tracker.CATALOGUE]

    tracker.publish(root, {}, item)
    records.require(open_file.is_file() and not closed_file.exists(), "an open plan stands in the wrong folder")
    invoke(root, "update", item["id"], "--state", "inbox")
    records.require(f"](plans/open/{name})" in catalogue(), "the catalogue links an open plan elsewhere")
    item["steps"][0].update(state="cancelled", reason="The question is settled.")
    item.update(state="closed", disposition="cancelled", resolution="The question is settled.")
    tracker.publish(root, records.load(root), item)
    records.require(closed_file.is_file() and not open_file.exists(), "a closed plan stands in the wrong folder")
    records.require(f"](plans/{name})" in catalogue(), "the catalogue links a closed plan elsewhere")
    # Both names of the plan reach the file, wherever it stands.
    for folder in (records.OPEN, records.DIRECTORY):
        found = records.local_path(root, f"{folder}/{name}#steps/id=find-counterexample")
        records.require(found == closed_file, "a name of the plan misses its file")
    # An edit by hand that changes the state alone, and a copy that a stopped move left.
    closed_file.write_text(records.encoded(plan()))
    with pytest.raises(ValueError, match="its state belongs in docs/state/plans/open; move the file there"):
        records.load(root)
    open_file.write_text(records.encoded(plan()))
    closed_file.write_text(records.encoded(item))
    with pytest.raises(ValueError, match="two files under docs/state/plans; keep one"):
        records.load(root)
    # A commit that holds both files is refused as well.
    revision = commit(root, "both")
    with pytest.raises(ValueError, match=f"two files in {revision}; keep one"):
        tracker.tree_records(root, revision)
    closed_file.unlink()
    stray = root / records.OPEN / "later" / name
    stray.parent.mkdir()
    open_file.rename(stray)
    with pytest.raises(ValueError, match="its state belongs in docs/state/plans/open; move the file there"):
        records.load(root)


@pytest.mark.parametrize("seen", [True, False])
def test_a_plan_that_moves_during_a_reading_is_read_once(
    root: Path, monkeypatch: pytest.MonkeyPatch, seen: bool
) -> None:
    """SEEN: whether the first listing still holds the file that moves before it is read."""
    item = plan()
    tracker.publish(root, {}, item)
    listed = records.plan_files
    calls: list[None] = []

    def listing(place: Path) -> list[Path]:
        calls.append(None)
        if len(calls) > 1:
            return listed(place)
        before = listed(place) if seen else []
        item["steps"][0].update(state="cancelled", reason="The question is settled.")
        item.update(state="closed", disposition="cancelled", resolution="The question is settled.")
        (place / records.DIRECTORY / f"{item['id']}.json").write_text(records.encoded(item))
        (place / records.OPEN / f"{item['id']}.json").unlink()
        return before

    monkeypatch.setattr(records, "plan_files", listing)
    records.require(records.load(root) == {item["id"]: item}, "a plan that moved is lost or old")


def test_radial_review_clauses(root: Path) -> None:
    item = plan()
    step = item["steps"][0]
    clauses = ["both commands exit 0", "kernel digest matches bit for bit"]
    first = receipt(root, item, step) | {"result": " and ".join(clauses)}
    step.update(state="done", receipts=[first])
    tracker.publish(root, {}, item)
    path = records.OPEN / (item["id"] + ".json")
    rerun = first.copy()
    first["required_clauses"] = clauses
    rerun["observed_at"] = "2026-10-24T12:00:00Z"
    step["receipts"].append(rerun)
    for result in ("Stability passes.", *clauses, "both commands exit 0.5 and kernel digest matches bit for bit"):
        rerun["result"] = result
        (root / path).write_text(records.encoded(item))
        with pytest.raises(ValueError, match="missing required clause"):
            invoke(root, "check")
    rerun["result"] = f"Rerun confirms {clauses[1]}. Also, {clauses[0]}."
    (root / path).write_text(records.encoded(item))
    invoke(root, "check")
    base = commit(root, "plans: preserve radial review wording")
    backdated = rerun | {"observed_at": "2026-10-22T12:00:00Z", "result": "Stability passes."}
    step["receipts"].append(backdated)
    with pytest.raises(ValueError, match="predates required clauses"):
        records.validate(root, {item["id"]: item})
    step["receipts"].pop()
    step["receipts"].insert(0, backdated)
    if not any("precedes required" in issue for issue in tracker.closure_findings(root, {item["id"]: item}, base)):
        raise RuntimeError("inserting before a declaration bypasses its clauses")
    step["receipts"].pop(0)
    first.pop("required_clauses")
    rerun["result"] = "Stability passes."
    tracker.publish(root, {}, item)
    commit(root, "plans: remove review requirements")
    with pytest.raises(ValueError, match="removed receipt with required clauses"):
        invoke(root, "check", "--base", base)

    if not any("removed receipt" in issue for issue in tracker.closure_findings(root, {}, base)):
        raise RuntimeError("deleting a plan hides its required clauses")


def test_kernel_replay_contract(root: Path) -> None:
    item = plan()
    step = item["steps"][0]
    observation = {
        "observed_at": "2026-10-23T12:00:00Z",
        "map_scale_exit": 0,
        "fingerprint_exit": 0,
        "baseline_sha256": "a" * 64,
        "kernel_sha256": "a" * 64,
    }
    ref = "runs/v1.0/run.JSON"
    path = root / ref
    path.parent.mkdir(parents=True)
    path.write_text(records.encoded(observation))
    commit(root, "fixture: record kernel comparison")
    first = receipt(root, item, step)
    first.update(kernel_replay=ref, result="Both commands exit 0. Kernel digest matches bit for bit.")
    first["evidence"].append({"ref": ref, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
    step.update(state="done", receipts=[first])
    records.validate(root, {item["id"]: item})
    base = plan_inventory.git(root, "rev-parse", "HEAD")
    for key, bad in (
        ("map_scale_exit", 1),
        ("fingerprint_exit", -1),
        ("fingerprint_exit", False),
        ("map_scale_exit", 0.0),
        ("kernel_sha256", "b" * 64),
        ("baseline_sha256", "invalid"),
        ("kernel_sha256", None),
    ):
        mutant = observation | {key: bad}
        if bad is None:
            del mutant[key]
        path.write_text(records.encoded(mutant))
        first["evidence"][-1]["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
        first["revision"] = commit(root, "fixture: mutate kernel evidence")
        if not any("kernel replay" in line for line in tracker.closure_findings(root, {item["id"]: item}, base)):
            raise RuntimeError(f"accepted invalid kernel replay {key}={bad}")
    path.write_text(records.encoded(observation))
    first["evidence"][-1]["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    with pytest.raises(ValueError, match="kernel replay"):
        records.check_kernel_replay(root, first)
    first["revision"] = base
    records.check_kernel_replay(root, first)
    with pytest.raises(ValueError, match="observation time"):
        records.check_kernel_replay(root, first | {"observed_at": "2026-10-24T12:00:00Z"})
    later = first | {"result": "False. " + first["result"]}
    step["receipts"].append(later)
    with pytest.raises(ValueError, match="kernel replay"):
        records.validate(root, {item["id"]: item})
    del later["kernel_replay"]
    with pytest.raises(ValueError, match="kernel replay"):
        records.validate(root, {item["id"]: item})
