"""Temporary research evidence is retained with explicit, sanitized provenance."""

import io
import json
import os
import subprocess
import sys
import tarfile
from pathlib import Path
from typing import Any

import pytest
import quantum_artifact_retention
from quantum_artifact_retention import PRIVATE_KEYS, ROOT, capture, check, check_tree, digest, sanitize

# Built from its segments so that no tracked file spells a home path.
HOME_PROJECT = "/".join(("", "home", "alice", "project"))


def test_sanitizer_replaces_the_pytest_temporary_directory_user() -> None:
    result = sanitize(b"tmp_path = PosixPath('/tmp/pytest-of-alice/pytest-3/test_x0')\n")
    if b"alice" in result or b"pytest-of-${USER}/pytest-3" not in result:
        raise AssertionError("the pytest temporary directory still names its user")
    if sanitize(result) != result:
        raise AssertionError("the pytest directory rule is not idempotent")


def test_sanitizer_removes_identifiers_and_local_paths() -> None:
    value = json.dumps(
        {
            "token_value": "secret-value",
            "user_id": 42,
            "job_id": "public-job",
            "text": f"{HOME_PROJECT} /tmp/example Bearer secret-token alice@example.org",
        }
    )
    result = sanitize(value.encode())
    if any(
        secret in result for secret in (b"secret-value", b"secret-token", b"alice@example.org", b"/home/", b"/tmp/")
    ):
        raise AssertionError("private source text escaped redaction")
    if json.loads(result)["job_id"] != "public-job":
        raise AssertionError("a public job identity was erased")


def test_capture_preserves_sources_and_rejects_retained_mutation(tmp_path: Path) -> None:
    source = tmp_path / "source"
    source.mkdir()
    (source / "analysis.json").write_text('{"result": 3, "path": "/tmp/analysis"}')
    (source / "notes.md").write_text("unique finding")
    output = tmp_path / "retained"
    capture({"research": source}, output)
    check(output)
    record = json.loads((output / "inventory.json").read_text())
    rows = record["artifacts"]
    if len(rows) != 2 or any(row["classification"] != "retained-sanitized" for row in rows):
        raise AssertionError("the retained denominator differs")
    if (source / "notes.md").read_text() != "unique finding":
        raise AssertionError("capture changed its source")
    path = output / rows[0]["retained"]
    path.write_text("corrupted")
    with pytest.raises(ValueError, match="digest"):
        check(output)


def test_capture_expands_regular_archive_members_and_rejects_traversal(tmp_path: Path) -> None:
    archive = tmp_path / "input.tar"
    with tarfile.open(archive, "w") as stream:
        content = b"retained finding"
        member = tarfile.TarInfo("notes.txt")
        member.size = len(content)
        stream.addfile(member, io.BytesIO(content))
    capture({"archive": archive}, tmp_path / "safe")
    check(tmp_path / "safe")
    with tarfile.open(archive, "w") as stream:
        member = tarfile.TarInfo("../escape")
        member.size = 0
        stream.addfile(member, io.BytesIO())
    with pytest.raises(ValueError, match="archive"):
        capture({"archive": archive}, tmp_path / "unsafe")


def test_generated_environment_and_reading_copy_get_explicit_dispositions(tmp_path: Path) -> None:
    source = tmp_path / "source"
    (source / "validation" / "environment").mkdir(parents=True)
    (source / "validation" / "environment" / "binary").write_bytes(b"\0compiled")
    (source / "2409.17948v2.txt").write_text("third-party reading text")
    output = tmp_path / "retained"
    capture({"research": source}, output)
    check(output)
    rows = json.loads((output / "inventory.json").read_text())["artifacts"]
    classes = {row["classification"] for row in rows}
    if classes != {"derived-regenerable", "external-reading-copy"}:
        raise AssertionError(classes)
    if any("retained" in row for row in rows):
        raise AssertionError("an environment or reading copy was silently published")


def test_tracked_bytes_link_to_checkout_without_historical_object_dependency(tmp_path: Path) -> None:
    output = tmp_path / "retained"
    capture({"readme": ROOT / "README.md"}, output, ROOT)
    row = json.loads((output / "inventory.json").read_text())["artifacts"][0]
    if row["classification"] != "already-retained":
        raise AssertionError("tracked bytes were duplicated")
    check(output)


def test_privacy_verifier_rejects_private_json_even_with_matching_hashes(tmp_path: Path) -> None:
    source = tmp_path / "analysis.json"
    source.write_text('{"result": 1}')
    output = tmp_path / "retained"
    capture({"analysis": source}, output)
    inventory = output / "inventory.json"
    record = json.loads(inventory.read_text())
    row = record["artifacts"][0]
    blob = b'{"token_value": "private"}\n'
    (output / row["retained"]).write_bytes(blob)
    row.update(retained_sha256=digest(blob), retained_bytes=len(blob))
    data = json.dumps(record).encode()
    inventory.write_bytes(data)
    (output / "inventory.sha256").write_text(digest(data))
    with pytest.raises(ValueError, match="unsanitized"):
        check(output)


def test_changed_path_list_preserves_original_identity(tmp_path: Path) -> None:
    source = tmp_path / "changed-files"
    original = b"first.py\0second.py\0"
    source.write_bytes(original)
    output = tmp_path / "retained"
    capture({"changed-files": source}, output)
    row = json.loads((output / "inventory.json").read_text())["artifacts"][0]
    if row["source_sha256"] != digest(original) or row["content_changed"] is not True:
        raise AssertionError("a transformed path list lost its original identity")


@pytest.mark.parametrize("field", sorted(PRIVATE_KEYS))
def test_every_private_field_is_redacted_from_plaintext(field: str) -> None:
    for value in ("private-value", '"private value"', "'private value'", "private full name"):
        result = sanitize(f"{field}={value}\nmeasurement=7\n".encode())
        if b"private" in result or b"measurement=7" not in result:
            raise AssertionError("plaintext redaction leaked a private value or consumed the following line")


def test_empty_lock_keeps_its_noncontent_disposition(tmp_path: Path) -> None:
    source = tmp_path / "submit.lock"
    source.touch()
    output = tmp_path / "retained"
    capture({"submit.lock": source}, output, ROOT)
    row = json.loads((output / "inventory.json").read_text())["artifacts"][0]
    if row["classification"] != "transient-noise" or "repository_path" in row:
        raise AssertionError("tracked deduplication erased a non-content disposition")


def test_standalone_cli_imports_without_pythonpath(tmp_path: Path) -> None:
    source = tmp_path / "analysis.txt"
    source.write_text("bounded result")
    output = tmp_path / "retained"
    environment = {key: value for key, value in os.environ.items() if key != "PYTHONPATH"}
    environment["GOROROBA_WORKERS"] = "1"
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    subprocess.run(
        [
            sys.executable,
            "-B",
            str(ROOT / "scripts/quantum_artifact_retention.py"),
            str(output),
            "--source",
            f"probe={source}",
        ],
        env=environment,
        check=True,
        capture_output=True,
    )
    check(output)


def test_historical_disposition_correction_is_exact_and_keeps_bound_inventory(tmp_path: Path) -> None:
    source = tmp_path / "submit.lock"
    source.touch()
    output = tmp_path / "retained"
    capture({"submit.lock": source}, output, ROOT)
    inventory = output / "inventory.json"
    record = json.loads(inventory.read_text())
    row = record["artifacts"][0]
    row.update(classification="already-retained", repository_path="docs/evidence/c881_exhaustive/C881.compile.txt")
    data = json.dumps(record).encode()
    inventory.write_bytes(data)
    (output / "inventory.sha256").write_text(digest(data))
    with pytest.raises(ValueError, match="corrections"):
        check(output)
    correction = output / "disposition-corrections.json"
    correction.write_text(json.dumps({"submit.lock": "transient-noise"}))
    check(output)
    if inventory.read_bytes() != data:
        raise AssertionError("correction rewrote a checksum-bound inventory")
    correction.write_text(json.dumps({"submit.lock": "external-reading-copy"}))
    with pytest.raises(ValueError, match="corrections"):
        check(output)


def _rewrite_inventory(output: Path, record: dict) -> None:
    data = json.dumps(record).encode()
    (output / "inventory.json").write_bytes(data)
    (output / "inventory.sha256").write_text(digest(data))


def _git(repo: Path, *arguments: str) -> str:
    command = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
    command += ["-c", "commit.gpgsign=false", *arguments]
    return subprocess.run(command, check=True, capture_output=True, text=True).stdout.strip()


def test_a_retired_reading_copy_verifies_against_its_recorded_git_blob(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repo = tmp_path / "repo"
    (repo / "docs" / "pdf").mkdir(parents=True)
    _git(repo, "init", "-q")
    blob = b"reading copy bytes"
    (repo / "docs" / "pdf" / "paper.pdf").write_bytes(blob)
    (repo / "other.txt").write_bytes(b"other bytes")
    _git(repo, "add", ".")
    _git(repo, "commit", "-q", "-m", "retain")
    commit = _git(repo, "rev-parse", "HEAD")
    oid = _git(repo, "rev-parse", "HEAD:docs/pdf/paper.pdf")
    other = _git(repo, "rev-parse", "HEAD:other.txt")
    _git(repo, "rm", "-q", "docs/pdf/paper.pdf")
    _git(repo, "commit", "-q", "-m", "retire")
    monkeypatch.setattr(quantum_artifact_retention, "ROOT", repo)
    source = tmp_path / "submit.lock"
    source.touch()
    output = tmp_path / "retained"
    capture({"submit.lock": source}, output)
    record = json.loads((output / "inventory.json").read_text())
    row = record["artifacts"][0]
    row.update(
        source="retired/paper.pdf",
        classification="already-retained",
        repository_path="docs/pdf/paper.pdf",
        repository_commit=commit,
        git_blob_oid=oid,
        source_sha256=digest(blob),
        source_bytes=len(blob),
    )
    _rewrite_inventory(output, record)
    (output / "disposition-corrections.json").write_text(json.dumps({"retired/paper.pdf": "external-reading-copy"}))
    check(output)
    failures: list[tuple[dict[str, Any], str]] = [
        ({"git_blob_oid": other}, "not the recorded blob"),
        ({"repository_commit": "0" * 40}, "absent from the git object store"),
        ({"git_blob_oid": "-p"}, "malformed"),
        ({"git_blob_oid": oid.upper()}, "malformed"),
        ({"repository_commit": None}, "malformed"),
        ({"source_sha256": digest(blob + b"x")}, "digest differs"),
    ]
    for change, message in failures:
        _rewrite_inventory(output, {**record, "artifacts": [{**row, **change}]})
        with pytest.raises(ValueError, match=message):
            check(output)


def test_a_missing_retained_path_without_a_reading_copy_disposition_fails(tmp_path: Path) -> None:
    source = tmp_path / "submit.lock"
    source.touch()
    output = tmp_path / "retained"
    capture({"submit.lock": source}, output, ROOT)
    record = json.loads((output / "inventory.json").read_text())
    record["artifacts"][0].update(classification="already-retained", repository_path="docs/evidence/absent.txt")
    _rewrite_inventory(output, record)
    (output / "disposition-corrections.json").write_text(json.dumps({"submit.lock": "transient-noise"}))
    with pytest.raises(FileNotFoundError):
        check(output)


@pytest.mark.parametrize("field", sorted(PRIVATE_KEYS))
def test_provider_private_field_variants_are_redacted(field: str) -> None:
    parts = field.replace("-", "_").split("_")
    camel_case = parts[0] + "".join(part.title() for part in parts[1:])
    for variant in (camel_case, field.upper(), field.replace("_", "-")):
        for original in (json.dumps({variant: "private-value"}), f"{variant}=private-value"):
            if b"private-value" in sanitize(original.encode()):
                raise AssertionError("provider field spelling bypassed redaction")


def test_tree_verification_discovers_and_checks_new_inventory(tmp_path: Path) -> None:
    source = tmp_path / "source.txt"
    source.write_text("measurement")
    root = tmp_path / "retained"
    capture({"first": source}, root / "first")
    capture({"second": source}, root / "second")
    check_tree(root)
    capture({"third": source}, root / "third")
    (root / "third" / "inventory.sha256").write_text("corrupt")
    with pytest.raises(ValueError, match="digest"):
        check_tree(root)


def test_escaped_private_values_are_fully_redacted() -> None:
    for original in (
        "clientSecret='prefix\\'SENSITIVE'\nmeasurement=7\n",
        'accountId="prefix\\"SENSITIVE"\nmeasurement=7\n',
    ):
        result = sanitize(original.encode())
        if b"SENSITIVE" in result or b"measurement=7" not in result:
            raise AssertionError("escaped quotes truncated private-value redaction")


def test_check_rejects_capture_only_repository_option(tmp_path: Path) -> None:
    source = tmp_path / "source.txt"
    source.write_text("bounded result")
    output = tmp_path / "retained"
    capture({"analysis": source}, output)
    completed = subprocess.run(
        [
            sys.executable,
            "-B",
            str(ROOT / "scripts/quantum_artifact_retention.py"),
            str(output),
            "--check",
            "--tracked-root",
            str(tmp_path),
        ],
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "GOROROBA_WORKERS": "1"},
        capture_output=True,
        check=False,
    )
    if completed.returncode != 2 or b"--check reads retained evidence alone" not in completed.stderr:
        raise AssertionError("verification silently accepted a capture-only repository option")


def test_capture_rejects_private_source_names_before_publication(tmp_path: Path) -> None:
    source = tmp_path / "research"
    source.mkdir()
    (source / "alice@example.org.txt").write_text("bounded result")
    output = tmp_path / "retained"
    with pytest.raises(ValueError, match="source identity contains a private identifier"):
        capture({"research": source}, output)
    if output.exists():
        raise AssertionError("private source metadata entered a capture destination")


def test_private_file_name_can_use_a_nonprivate_logical_source_label(tmp_path: Path) -> None:
    source = tmp_path / "alice@example.org.txt"
    source.write_text("bounded result")
    output = tmp_path / "retained"
    capture({"logical-source": source}, output)
    if b"alice@example.org" in (output / "inventory.json").read_bytes():
        raise AssertionError("a source host filename bypassed its logical label")
    check(output)


def test_capture_rejects_private_archive_member_names(tmp_path: Path) -> None:
    source = tmp_path / "research.tar"
    with tarfile.open(source, "w") as stream:
        member = tarfile.TarInfo("alice@example.org.txt")
        member.size = 0
        stream.addfile(member, io.BytesIO())
    output = tmp_path / "retained"
    with pytest.raises(ValueError, match="source identity contains a private identifier"):
        capture({"research": source}, output)
    if output.exists():
        raise AssertionError("private archive metadata entered a capture destination")


def test_verifier_rejects_private_source_metadata_with_matching_inventory_hash(tmp_path: Path) -> None:
    source = tmp_path / "result.txt"
    source.write_text("bounded result")
    output = tmp_path / "retained"
    capture({"logical-source": source}, output)
    inventory = output / "inventory.json"
    record = json.loads(inventory.read_bytes())
    record["artifacts"][0]["source"] = "alice@example.org.txt"
    data = json.dumps(record).encode()
    inventory.write_bytes(data)
    (output / "inventory.sha256").write_text(digest(data))
    with pytest.raises(ValueError, match="source identity contains a private identifier"):
        check(output)


def test_gate_ledger_is_summarized_without_its_bytes(tmp_path: Path) -> None:
    ledger = {
        "schema": "gororoba-gate-ledger-v2",
        "gates": {"core-001": {"key": "a" * 64, "reads": {"files": ["results/x.json"]}}},
        "selected": ["core-001", "core-002"],
    }
    source = tmp_path / "source"
    source.mkdir()
    (source / "gate-ledger.json").write_text(json.dumps(ledger))
    (source / "notes.md").write_text("unique finding")
    output = tmp_path / "retained"
    capture({"research": source}, output)
    check(output)
    record = json.loads((output / "inventory.json").read_text())
    row = next(row for row in record["artifacts"] if row["source"].endswith("gate-ledger.json"))
    if row["classification"] != "gate-ledger-summary" or "retained" in row:
        raise AssertionError(f"a gate ledger was retained as bytes: {row}")
    if (row["gate_count"], row["selected_count"]) != (1, 2):
        raise AssertionError(row)
    if len(list((output / "captures").iterdir())) != 1:
        raise AssertionError("the ledger left a capture file")
    del row["gate_keys_sha256"]
    data = json.dumps(record).encode()
    (output / "inventory.json").write_bytes(data)
    (output / "inventory.sha256").write_text(digest(data))
    with pytest.raises(ValueError, match="gate-ledger summary"):
        check(output)
