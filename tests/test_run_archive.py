"""The content-addressed archive store resolves, deduplicates and verifies a run's compiled circuits."""

from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

import run_archive


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def _run(root: Path, name: str) -> Path:
    run_dir = root / name
    run_dir.mkdir()
    return run_dir


def test_dry_run_keeps_a_pointer_and_shares_one_stored_copy(tmp_path: Path) -> None:
    data = b"qpy bytes of one compiled circuit set"
    digest = hashlib.sha256(data).hexdigest()
    first, second = _run(tmp_path, "first"), _run(tmp_path, "second")
    _require(run_archive.write_archive(first, data) == digest, "the first write returns the sha256")
    _require(run_archive.write_archive(second, data) == digest, "the second write returns the same sha256")
    store = tmp_path / run_archive.STORE_DIRECTORY
    _require(sorted(path.name for path in store.iterdir()) == [f"{digest}.qpy"], "the store holds one copy")
    for run_dir in (first, second):
        _require(not (run_dir / run_archive.ARCHIVE_FILE).exists(), f"{run_dir.name}: a dry run writes no isa.qpy")
        _require((run_dir / run_archive.POINTER_FILE).read_text() == digest + "\n", "the pointer names the digest")
        _require(run_archive.archive_path(run_dir) == store / f"{digest}.qpy", "the pointer resolves into the store")
        _require(run_archive.read_archive(run_dir) == data, "the stored bytes read back")
        _require(run_archive.archive_sha256(run_dir) == digest, "the digest reads back")
        _require(run_archive.has_archive(run_dir), "the run has an archive")


def test_submission_materializes_the_archive_beside_the_record(tmp_path: Path) -> None:
    data = b"submitted circuits"
    run_dir = _run(tmp_path, "run")
    run_archive.write_archive(run_dir, data, materialize=True)
    _require((run_dir / run_archive.ARCHIVE_FILE).read_bytes() == data, "a submission writes isa.qpy")
    _require(run_archive.archive_path(run_dir) == run_dir / run_archive.ARCHIVE_FILE, "the local file wins")
    run_archive.write_archive(run_dir, b"recompiled")
    _require(
        (run_dir / run_archive.ARCHIVE_FILE).read_bytes() == b"recompiled",
        "a later write of a materialized run keeps the local shape",
    )


def test_materialize_copies_the_stored_archive_into_the_run(tmp_path: Path) -> None:
    data = b"stored first"
    run_dir = _run(tmp_path, "run")
    run_archive.write_archive(run_dir, data)
    _require(run_archive.materialize(run_dir) == run_dir / run_archive.ARCHIVE_FILE, "materialize returns isa.qpy")
    _require((run_dir / run_archive.ARCHIVE_FILE).read_bytes() == data, "materialize copies the stored bytes")


def test_a_retained_run_with_only_isa_qpy_resolves_locally(tmp_path: Path) -> None:
    run_dir = _run(tmp_path, "legacy")
    (run_dir / run_archive.ARCHIVE_FILE).write_bytes(b"legacy archive")
    _require(run_archive.read_archive(run_dir) == b"legacy archive", "a retained run reads its own isa.qpy")
    _require(run_archive.archive_path(run_dir) == run_dir / run_archive.ARCHIVE_FILE, "the local path resolves")


def test_tampered_store_entry_and_wrong_expected_digest_raise(tmp_path: Path) -> None:
    data = b"original"
    run_dir = _run(tmp_path, "run")
    digest = run_archive.write_archive(run_dir, data)
    stored = tmp_path / run_archive.STORE_DIRECTORY / f"{digest}.qpy"
    with pytest.raises(run_archive.ArchiveError, match="differs from the recorded"):
        run_archive.read_archive(run_dir, expected_sha256="0" * 64)
    stored.write_bytes(b"altered")
    with pytest.raises(run_archive.ArchiveError, match="differs from the pointer"):
        run_archive.read_archive(run_dir)
    with pytest.raises(run_archive.ArchiveError, match="stored archive differs"):
        run_archive.write_archive(_run(tmp_path, "other"), data)


def test_missing_archive_and_malformed_pointer_raise(tmp_path: Path) -> None:
    run_dir = _run(tmp_path, "bare")
    _require(not run_archive.has_archive(run_dir), "a bare directory has no archive")
    with pytest.raises(run_archive.ArchiveError, match="no isa.qpy and no isa.qpy.sha256"):
        run_archive.archive_path(run_dir)
    (run_dir / run_archive.POINTER_FILE).write_text("not-a-digest\n")
    with pytest.raises(run_archive.ArchiveError, match="not a sha256 hex digest"):
        run_archive.archive_path(run_dir)
    (run_dir / run_archive.POINTER_FILE).write_text("a" * 64 + "\n")
    with pytest.raises(run_archive.ArchiveError, match="is absent from"):
        run_archive.archive_path(run_dir)


ROOT = Path(__file__).resolve().parents[1]

# Retained dry runs whose pointed-at archive bytes were lost before the store was checked: the worktrees that held
# results/live/archives/<sha256>.qpy were removed after their pull requests merged, and no other copy carries that
# digest. Each run keeps its record; its circuits cannot be decoded. An entry leaves this table when its bytes return
# (gororoba-quantum issue 1095).
LOST_ARCHIVES = {
    "results/live/2026-11-29T063605.864320Z": "3efd3d6ffebefdfa",
    "results/live/2026-11-29T063700.931743Z": "fea4ca47985a17ad",
    "results/live/2026-11-29T063741.120047Z": "25e9acbbdb4a877c",
    "results/live/2026-11-29T183039.871579Z": "8211e8f59be32941",
}


def _tracked_pointers() -> list[Path]:
    import subprocess

    listed = subprocess.run(
        ["git", "ls-files", "results/live/*/" + run_archive.POINTER_FILE],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split()
    return [ROOT / name for name in listed]


@pytest.mark.audit
def test_every_retained_pointer_resolves_to_its_archive() -> None:
    pointers = _tracked_pointers()
    _require(bool(pointers), "the repository tracks pointer files")
    unresolved = []
    for pointer in pointers:
        run_dir = pointer.parent
        relative = run_dir.relative_to(ROOT).as_posix()
        if relative in LOST_ARCHIVES:
            digest = run_archive.pointer_digest(run_dir) or ""
            _require(
                digest.startswith(LOST_ARCHIVES[relative]), f"{relative}: the lost digest differs from its pointer"
            )
            _require(
                not run_archive.has_archive(run_dir), f"{relative}: its archive returned; remove it from LOST_ARCHIVES"
            )
            continue
        try:
            run_archive.read_archive(run_dir, expected_sha256=run_archive.pointer_digest(run_dir))
        except run_archive.ArchiveError as error:
            unresolved.append(str(error))
    _require(
        not unresolved,
        f"{len(unresolved)} retained pointers resolve to no archive; commit results/live/archives/<sha256>.qpy "
        f"beside each dry run that keeps a pointer: {unresolved[:3]}",
    )
    _require(all((ROOT / name).is_dir() for name in LOST_ARCHIVES), "every lost-archive entry names a retained run")
