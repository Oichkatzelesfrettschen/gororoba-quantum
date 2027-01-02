"""Contract for ci/runner_image_records.py: the image digest follows the arithmetic pins and every other input
byte and ignores every tool pin, the ledger check names each record to rewrite once the digest moves, and add binds only
bytes that a runner-image write receipted.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import time
from collections.abc import Callable
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any
from unittest import mock

import manifest
import pytest
import runner_image_records as records

ROOT = Path(__file__).resolve().parents[2]


def copy_inputs(target: Path) -> None:
    for name in (*records.IMAGE_INPUTS, *records.PIN_FILES):
        (target / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target / name)
    shutil.copytree(ROOT / "ci" / "patches", target / "ci" / "patches", dirs_exist_ok=True)


def pin_line(text: str, name: str) -> str:
    return next(line for line in text.splitlines() if line.startswith(f"{name}=="))


def test_digest_follows_arithmetic_pins_and_ignores_tool_pins() -> None:
    with TemporaryDirectory() as directory:
        root = Path(directory)
        copy_inputs(root)
        before = records.image_id(root)
        originals = {name: (root / name).read_text() for name in records.PIN_FILES}

        def with_pin(name: str, version: str) -> None:
            """Rewrite both pin files from their original text with exactly one pin changed."""
            holders = [
                file for file, text in originals.items() if any(x.startswith(f"{name}==") for x in text.splitlines())
            ]
            if len(holders) != 1:
                raise AssertionError(f"{name} is pinned in {holders}")
            for file, text in originals.items():
                changed = text.replace(pin_line(text, name), f"{name}=={version}") if file == holders[0] else text
                (root / file).write_text(changed)

        # A tool pin leaves the digest in place.
        for tool in ("ruff", "mypy", "pytest", "pytest-xdist", "threadpoolctl", "mcp", "matplotlib", "pydantic"):
            with_pin(tool, "999.0")
            if records.image_id(root) != before:
                raise AssertionError(f"a {tool} pin moved the image digest")
        # An added unrelated pin and a rewritten comment leave it in place too.
        for file, text in originals.items():
            (root / file).write_text(
                "# a rewritten comment\n\n" + text.replace("\n", "  # note\n") + "extra-package==1.0\n"
            )
        if records.image_id(root) != before:
            raise AssertionError("a comment edit or an unrelated pin moved the image digest")
        # Each arithmetic pin moves it, whichever pin file holds the line.
        for name in records.ARITHMETIC_PINS:
            with_pin(name, "999.0")
            if records.image_id(root) == before:
                raise AssertionError(f"a {name} pin left the image digest unchanged")


@pytest.mark.audit
def test_digest_follows_every_other_input_byte() -> None:
    with TemporaryDirectory() as directory:
        root = Path(directory)
        copy_inputs(root)
        before = records.image_id(root)
        containerfile = root / "ci" / "runner-image" / "Containerfile"
        containerfile.write_text(containerfile.read_text() + "# trailing comment\n")
        if records.image_id(root) == before:
            raise AssertionError("a Containerfile edit left the image digest unchanged")


def test_every_arithmetic_pin_is_pinned_in_the_tree() -> None:
    pinned = records.arithmetic_pins(ROOT)
    if set(pinned) != set(records.ARITHMETIC_PINS):
        raise AssertionError(sorted(set(pinned) ^ set(records.ARITHMETIC_PINS)))


@pytest.mark.audit
def test_check_names_records_after_the_digest_moves() -> None:
    with TemporaryDirectory() as directory:
        root = Path(directory)
        copy_inputs(root)
        record = root / "results" / "record.json"
        record.parent.mkdir()
        record.write_text("{}\n")
        ledger = {
            "schema": records.SCHEMA,
            "image": records.image_id(root),
            "records": {"results/record.json": hashlib.sha256(record.read_bytes()).hexdigest()},
        }
        if records.problems(ledger, root):
            raise AssertionError(records.problems(ledger, root))
        record.write_text('{"changed": true}\n')
        if records.problems(ledger, root) != ["results/record.json: bytes differ from the ledger"]:
            raise AssertionError(records.problems(ledger, root))
        record.write_text("{}\n")
        moved = json.loads(json.dumps(ledger)) | {"image": "0" * 64}
        found = records.problems(moved, root)
        if len(found) != 2 or not found[1].startswith("results/record.json: written under"):
            raise AssertionError(found)


def test_add_rebinds_only_the_complete_record_set() -> None:
    with TemporaryDirectory() as directory:
        # records.ROOT is a resolved path and main resolves the names it adds; macOS keeps the temporary directory
        # behind the /var -> /private/var link, so the stand-in root is resolved the same way.
        root = Path(directory).resolve()
        (root / "ci").mkdir()
        first, second = root / "first.json", root / "second.json"
        first.write_text("{}\n")
        second.write_text("[]\n")
        ledger = root / "ci" / "runner_image_records.json"
        receipts = root / "receipts.jsonl"
        receipts.write_text(
            "".join(
                json.dumps({"path": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "image": image})
                + "\n"
                for image in ("old", "new")
                for path in (first, second)
            )
        )
        with (
            mock.patch.object(records, "ROOT", root),
            mock.patch.object(records, "LEDGER", ledger),
            mock.patch.object(records, "RECEIPTS", receipts),
            mock.patch.object(records, "image_id", lambda _root=root: "old"),
        ):
            if records.main(["add", str(first), str(second)]) != 0:
                raise AssertionError("binding two records failed")
        with (
            mock.patch.object(records, "ROOT", root),
            mock.patch.object(records, "LEDGER", ledger),
            mock.patch.object(records, "RECEIPTS", receipts),
            mock.patch.object(records, "image_id", lambda _root=root: "new"),
        ):
            try:
                records.main(["add", str(first)])
            except SystemExit as error:
                if "second.json" not in str(error):
                    raise AssertionError(f"a partial rebind named {error}") from error
            else:
                raise AssertionError("a partial rebind under a new image passed")
            if records.main(["add", str(first), str(second)]) != 0:
                raise AssertionError("a complete rebind under a new image failed")
        bound = json.loads(ledger.read_text())
        if bound["image"] != "new" or sorted(bound["records"]) != ["first.json", "second.json"]:
            raise AssertionError(bound)


@pytest.mark.audit
def test_check_fails_on_an_empty_or_foreign_ledger() -> None:
    with TemporaryDirectory() as directory:
        root = Path(directory)
        copy_inputs(root)
        empty = {"schema": records.SCHEMA, "image": records.image_id(root), "records": {}}
        if records.problems(empty, root) != ["the ledger binds no record; bind each runner-image record with `add`"]:
            raise AssertionError(records.problems(empty, root))
        if not records.problems({}, root)[0].startswith("the ledger's schema is None"):
            raise AssertionError(records.problems({}, root))
        ledger = root / "ci" / "runner_image_records.json"
        with mock.patch.object(records, "ROOT", root), mock.patch.object(records, "LEDGER", ledger):
            if records.main(["check"]) != 1:
                raise AssertionError("check passed with the ledger missing")


def test_add_refuses_bytes_without_a_matching_receipt(tmp_path: Path) -> None:
    record = tmp_path / "record.json"
    record.write_text("{}\n")
    digest = hashlib.sha256(record.read_bytes()).hexdigest()
    receipts = tmp_path / "receipts.jsonl"
    ledger = tmp_path / "ci" / "runner_image_records.json"
    (tmp_path / "ci").mkdir()
    # A host-written record, a receipt for other bytes, and a receipt under another image all stay unbound.
    for rows in (
        [],
        [{"path": "record.json", "sha256": "0" * 64, "image": "now"}],
        [{"path": "record.json", "sha256": digest, "image": "before"}],
    ):
        receipts.write_text("".join(json.dumps(row) + "\n" for row in rows))
        with (
            mock.patch.object(records, "ROOT", tmp_path),
            mock.patch.object(records, "LEDGER", ledger),
            mock.patch.object(records, "RECEIPTS", receipts),
            mock.patch.object(records, "image_id", lambda _root=tmp_path: "now"),
            pytest.raises(SystemExit, match="no runner-image receipt"),
        ):
            records.main(["add", str(record)])
        if ledger.exists():
            raise AssertionError(f"an unreceipted record entered the ledger: {rows}")


def test_write_receipts_only_the_files_the_container_wrote(tmp_path: Path) -> None:
    root, cache = tmp_path / "tree", tmp_path / "cache"
    (root / "ci").mkdir(parents=True)
    (root / "ci" / "runner_image.sh").write_text("")
    (root / ".git").mkdir()
    untouched = root / "untouched.json"
    untouched.write_text("{}\n")
    receipts = cache / "receipts.jsonl"

    # The producer runs under the ledger's arithmetic, whatever the gate environment assigns.
    pinned = ["env", *(f"{name}={value}" for name, value in sorted(records.LEDGER_ARITHMETIC.items()))]
    wanted = [*pinned, *records.PRODUCER, "producer"]

    host_edits: list[Path] = []

    def runner(arguments: list[str], cwd: Path, check: bool) -> subprocess.CompletedProcess[bytes]:
        if arguments == ["sh", str(root / "ci" / "runner_image_setup.sh")]:
            return subprocess.CompletedProcess(arguments, 0)
        mounted, (scratch, tree), tail = arguments[:8], arguments[8:10], arguments[10:]
        if mounted != ["podman", "unshare", "unshare", "-m", "sh", "-c", records.OVERLAY, "sh"] or tail != wanted:
            raise AssertionError(f"the command ran outside the overlay: {arguments}")
        if tree != str(root):
            raise AssertionError(f"the overlay covers {tree}")
        layer = Path(scratch) / "upper"
        (Path(scratch) / "work" / "work").mkdir(parents=True, mode=0o000)
        (layer / "results").mkdir(parents=True)
        (layer / "results" / "record.json").write_text('{"fit": 0.5}\n')
        # A mode change brings the host's own bytes into the layer with their old time.
        shutil.copyfile(untouched, layer / "untouched.json")
        os.utime(layer / "untouched.json", ns=(0, 0))
        for path in host_edits:
            path.write_text('{"host": true}\n')
        return subprocess.CompletedProcess(arguments, 0)

    patches = (
        mock.patch.object(records, "ROOT", root),
        mock.patch.object(records, "RECEIPTS", receipts),
        mock.patch.object(records, "image_id", lambda _root=root: "now"),
    )
    with patches[0], patches[1], patches[2], mock.patch.object(records.subprocess, "run", runner):
        if records.main(["write", "producer"]) != 0:
            raise AssertionError("write failed")
    written = root / "results" / "record.json"
    rows = [json.loads(line) for line in receipts.read_text().splitlines()]
    expected = {
        "path": "results/record.json",
        "sha256": hashlib.sha256(written.read_bytes()).hexdigest(),
        "image": "now",
    }
    if rows != [expected]:
        raise AssertionError(rows)
    if [path.name for path in cache.iterdir()] != ["receipts.jsonl"]:
        raise AssertionError("the layer outlived the run")
    (root / "clone").mkdir()
    for edited in (root / "host.json", untouched, root / "clone" / ".git"):
        host_edits[:] = [edited]
        with patches[0], patches[1], patches[2], mock.patch.object(records.subprocess, "run", runner):
            with pytest.raises(SystemExit, match=f"the tree changed during the run.*{edited.name}"):
                records.main(["write", "producer"])
    failed: subprocess.CompletedProcess[bytes] = subprocess.CompletedProcess([], 3)
    with patches[0], patches[1], patches[2], mock.patch.object(records.subprocess, "run", lambda *_a, **_k: failed):
        if records.main(["write", "producer"]) != 3:
            raise AssertionError("a failed command's status was lost")
    if len(receipts.read_text().splitlines()) != 1 or [path.name for path in cache.iterdir()] != ["receipts.jsonl"]:
        raise AssertionError("a failed command left receipts or its layer")


def test_the_tree_state_moves_with_every_change_but_a_tool_cache(tmp_path: Path) -> None:
    (tmp_path / "a" / "data_cache").mkdir(parents=True)
    (tmp_path / "b").mkdir()
    file, link = tmp_path / "a" / "data_cache" / "f.json", tmp_path / "link"
    file.write_text("1")
    link.symlink_to("a")

    def edit_and_restore() -> None:
        old = file.stat()
        file.write_text("2")
        file.write_text("1")
        os.utime(file, ns=(old.st_atime_ns, old.st_mtime_ns))

    def turn_link() -> None:
        link.unlink()
        link.symlink_to("b")

    steps: list[tuple[Callable[[], object], set[str]]] = [
        (edit_and_restore, {"a/data_cache/f.json"}),
        (lambda: file.chmod(0o600), {"a/data_cache/f.json"}),
        (turn_link, {"link"}),
        ((tmp_path / "empty").mkdir, {"empty"}),
        ((tmp_path / "a" / "__pycache__").mkdir, set()),
    ]
    for step, moved in steps:
        before = records.tree_state(tmp_path)[0]
        time.sleep(0.02)
        step()
        after = records.tree_state(tmp_path)[0]
        if {name for name in before.keys() | after.keys() if before.get(name) != after.get(name)} != moved:
            raise AssertionError(moved)


def test_a_separator_in_either_mount_path_is_refused(tmp_path: Path) -> None:
    for root, cache in (("a,b", "cache"), ("tree", "c:d")):
        with (
            mock.patch.object(records, "ROOT", tmp_path / root),
            mock.patch.object(records, "RECEIPTS", tmp_path / cache / "receipts.jsonl"),
            pytest.raises(SystemExit, match="separators"),
        ):
            records.main(["write", "producer"])


def test_the_overlay_hides_git_keeps_the_tree_and_passes_the_status(tmp_path: Path) -> None:
    probe = ["podman", "unshare", "unshare", "-m", "true"]
    if shutil.which("podman") is None or subprocess.run(probe, capture_output=True, check=False).returncode:
        pytest.skip("needs rootless podman with mount namespaces")
    tree, scratch = tmp_path / "tree", tmp_path / "scratch"
    (tree / "ci").mkdir(parents=True)
    scratch.mkdir()
    (tree / "local" / "clone" / ".git").mkdir(parents=True)
    (tree / ".git").mkdir()
    (tree / "local" / "clone").chmod(0o550)
    records.list_hidden(scratch, records.tree_state(tree)[1])
    (tree / "record.json").write_text("old\n")
    (tree / "ci" / "runner_image.sh").write_text(
        "[ ! -e .git ] && [ $(stat -c %a local/clone) = 550 ] && [ ! -e local/clone/.git ] || exit 9\n"
        'echo new > record.json\nmkdir out\necho "$1" > out/made\nexit 3\n'
    )
    status = subprocess.run([*probe[:4], "sh", "-c", records.OVERLAY, "sh", str(scratch), str(tree), "word"])
    if status.returncode != 3:
        raise AssertionError(f"status {status.returncode}")
    if (tree / "record.json").read_text() != "old\n" or (tree / "out").exists() or not (tree / ".git").is_dir():
        raise AssertionError("the run wrote into the tree")
    written = {path.relative_to(scratch / "upper").as_posix() for path in records.written_since(0, scratch / "upper")}
    if written != {"record.json", "out/made"} or (scratch / "upper" / "out" / "made").read_text() != "word\n":
        raise AssertionError(written)


def test_the_producer_starts_with_the_directories_of_perceval(tmp_path: Path) -> None:
    """Workers that import Perceval at once in a fresh container race to create them."""
    environment = {"PATH": os.environ["PATH"], "HOME": str(tmp_path)}
    listing = [*records.PRODUCER, "sh", "-c", 'ls "$HOME/.local/share/perceval-quandela"; exit 3']
    done = subprocess.run(listing, env=environment, check=False, capture_output=True, text=True)
    if (done.returncode, done.stdout.split()) != (3, ["job_group", "logs"]):
        raise AssertionError(done)


def test_every_replayed_record_is_declared_bound_float_free_or_exempt() -> None:
    found = records.replay_problems(manifest.gates(ROOT), records.read())
    if found:
        raise AssertionError("\n".join(found))


def test_a_change_that_leaves_a_float_record_unbound_fails_against_its_base(tmp_path: Path) -> None:
    def git(*arguments: str) -> None:
        identity = (
            "-c",
            "user.name=fixture",
            "-c",
            "user.email=fixture@example.invalid",
            "-c",
            "core.hooksPath=/dev/null",
        )
        subprocess.run(["git", "-C", str(tmp_path), *identity, *arguments], check=True, capture_output=True)

    def commit(replays: list[str], bound: dict[str, str], exempt: dict[str, str], files: dict[str, str]) -> None:
        for name, text in files.items():
            (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
            (tmp_path / name).write_text(text)
        gates = {"gates": [{"name": "g-1", "cmd": "true", "replays": replays}]}
        (tmp_path / "ci").mkdir(exist_ok=True)
        (tmp_path / "ci" / "gates.json").write_text(json.dumps(gates))
        (tmp_path / "ci" / "runner_image_records.json").write_text(json.dumps({"records": bound, "exempt": exempt}))
        git("add", "-A")
        git("commit", "-q", "--allow-empty", "-m", "step")

    def found() -> list[str]:
        return records.changed_problems("HEAD^", tmp_path)

    git("init", "-q", "--template=")
    old = '{"fit": 0.5}\n'
    digest = hashlib.sha256(old.encode()).hexdigest()
    # results/old.json stands unbound at the base already: the nightly check reads it, and it holds no later change.
    commit(["results/old.json"], {}, {}, {"results/old.json": old, "results/dir/exact.json": '{"n": 3}\n'})
    commit(["results/old.json", "results/dir"], {}, {}, {"notes.md": "text\n"})
    if found():
        raise AssertionError(found())
    commit(["results/old.json", "results/dir"], {}, {}, {"results/dir/new.json": old})
    if len(found()) != 1 or not found()[0].startswith("g-1 replays results/dir/new.json, which is not float-free"):
        raise AssertionError(found())
    commit(["results/old.json", "results/dir"], {"results/dir/new.json": digest}, {}, {})
    if found():
        raise AssertionError(found())
    commit(["results/old.json", "results/dir"], {}, {"results/dir": "a reason"}, {})
    if found():
        raise AssertionError(found())
    commit(["results/old.json", "results/dir"], {}, {}, {})
    if len(found()) != 1:
        raise AssertionError("a withdrawn exemption leaves the record closed")
    commit(["results/old.json"], {"results/dir/new.json": "0" * 64}, {}, {"results/old.json": '{"fit": 0.25}\n'})
    expected = [
        "results/dir/new.json is bound but no gate declares it in replays",
        "g-1 replays results/old.json",
        "results/dir/new.json: bytes differ from the ledger",
    ]
    if [line.split(",")[0] for line in found()] != expected:
        raise AssertionError(found())
    commit(["results/old.json", "results/dir"], {}, {"results/dir": " ", "results/old.json": "a reason"}, {})
    if found() != ["exempt results/dir needs a declaring gate and a reason"]:
        raise AssertionError(found())
    # results/dir-two sorts between results/dir and the files under it.
    commit(["results/old.json", "results/dir"], {}, {"results": "a reason"}, {"results/dir-two/exact.json": "{}\n"})
    commit(["results/old.json", "results/dir"], {}, {"results/dir": "a reason", "results/old.json": "a reason"}, {})
    if found():
        raise AssertionError(found())
    (tmp_path / "results" / "link.json").symlink_to("old.json")
    commit(["results/old.json", "results/link.json"], {}, {"results/old.json": "a reason"}, {})
    if [line.split(";")[0] for line in found()] != ["g-1 replays results/link.json, which is a symbolic link"]:
        raise AssertionError(found())


def test_a_clone_without_blobs_reads_every_record_by_one_fetch(tmp_path: Path) -> None:
    source, clone, trace = tmp_path / "source", tmp_path / "clone", tmp_path / "trace"
    identity = ["-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid", "-c", "core.hooksPath=/dev/null"]

    def git(*arguments: str) -> str:
        done = subprocess.run(["git", *identity, *arguments], check=True, capture_output=True, text=True)
        return done.stdout

    git("init", "-q", "--template=", str(source))
    for setting in ("uploadpack.allowFilter", "uploadpack.allowAnySHA1InWant"):
        git("-C", str(source), "config", setting, "true")
    for index in range(20):
        (source / f"{index}.json").write_text(f'{{"n": {index}}}\n')
    git("-C", str(source), "add", "-A")
    git("-C", str(source), "commit", "-q", "-m", "records")
    git("clone", "-q", "--no-checkout", "--filter=blob:none", f"file://{source}", str(clone))
    names = {name for name in records.tree_blobs(clone, "HEAD").values()}
    with mock.patch.dict(os.environ, {"GIT_TRACE": str(trace)}):
        contents = records.blob_contents(clone, names)
    if sorted(contents.values()) != sorted(f'{{"n": {index}}}\n'.encode() for index in range(20)):
        raise AssertionError(contents)
    if trace.read_text().count("built-in: git fetch") != 1:
        raise AssertionError(trace.read_text())


def test_the_pull_request_lane_runs_the_changed_record_check() -> None:
    lane = (ROOT / ".github" / "workflows" / "pr.yml").read_text(encoding="utf-8").split("\n  spelling:\n")[1]
    if "\n        run: python3 -B ci/runner_image_records.py changed HEAD^1\n" not in lane:
        raise AssertionError("the spelling job no longer reads the changed records")


def test_replay_declarations_fail_on_each_unbound_or_undeclared_record(tmp_path: Path) -> None:
    (tmp_path / "results").mkdir()
    (tmp_path / "results" / "x.json").write_text('{"fit": 0.5}\n')
    (tmp_path / "results" / "exact.json").write_text('{"count": 3, "label": "1/2"}\n')
    (tmp_path / "results" / "bound.json").write_text('{"fit": 0.25}\n')
    replay: dict[str, Any] = {
        "name": "g-1",
        "cmd": '"$PYTHON" ci/replay_check.py results/x.json -- "$PYTHON" p.py --out {out}',
    }
    piped: dict[str, Any] = {
        "name": "g-2",
        "cmd": '"$PYTHON" p.py | cmp - results/exact.json && cmp results/a.json results/b.json',
    }
    checked: dict[str, Any] = {"name": "g-3", "cmd": '"$PYTHON" p.py --out "results/bound.json" --check', "cwd": "."}
    ledger: dict[str, Any] = {
        "records": {"results/bound.json": "0" * 64, "results/orphan.json": "0" * 64},
        "exempt": {},
    }
    found = records.replay_problems([replay, piped, checked], ledger, tmp_path)
    expected = [
        "g-1 compares results/x.json without declaring it in replays",
        "g-2 compares results/exact.json without declaring it in replays",
        "g-3 compares results/bound.json without declaring it in replays",
        "results/bound.json is bound but no gate declares it in replays",
        "results/orphan.json is bound but no gate declares it in replays",
    ]
    if found != expected:
        raise AssertionError(found)
    replay["replays"], piped["replays"], checked["replays"] = (
        ["results/x.json"],
        ["results/exact.json"],
        ["results/bound.json"],
    )
    found = records.replay_problems([replay, piped, checked], ledger, tmp_path)
    if len(found) != 2 or not found[0].startswith("g-1 replays results/x.json, which is not float-free JSON"):
        raise AssertionError(found)
    if found[1] != "results/orphan.json is bound but no gate declares it in replays":
        raise AssertionError(found)
    ledger = {
        "records": {"results/bound.json": "0" * 64},
        "exempt": {"results/x.json": "values replay with fields skipped"},
    }
    if records.replay_problems([replay, piped, checked], ledger, tmp_path):
        raise AssertionError(records.replay_problems([replay, piped, checked], ledger, tmp_path))
    ledger["exempt"]["results/x.json"] = " "
    if records.replay_problems([replay, piped, checked], ledger, tmp_path) != [
        "exempt results/x.json needs a declaring gate and a reason"
    ]:
        raise AssertionError("an exemption without a reason passed")


def test_a_declared_directory_stands_for_each_file_unless_exempt(tmp_path: Path) -> None:
    (tmp_path / "out" / "frozen").mkdir(parents=True)
    (tmp_path / "out" / "fit.json").write_text("[0.5]\n")
    (tmp_path / "out" / "frozen" / "case.json").write_text("[0.125]\n")
    gate = {"name": "g", "cmd": '"$PYTHON" p.py --out out --check', "replays": ["out"]}
    ledger: dict[str, Any] = {
        "records": {"out/fit.json": "0" * 64},
        "exempt": {"out/frozen": "frozen operators the check reads"},
    }
    if records.replay_problems([gate], ledger, tmp_path):
        raise AssertionError(records.replay_problems([gate], ledger, tmp_path))
    del ledger["exempt"]["out/frozen"]
    found = records.replay_problems([gate], ledger, tmp_path)
    if len(found) != 1 or not found[0].startswith("g replays out/frozen/case.json"):
        raise AssertionError(found)


@pytest.mark.audit
def test_digest_follows_the_ledger_arithmetic_not_the_gate_environment() -> None:
    with TemporaryDirectory() as directory:
        root = Path(directory)
        copy_inputs(root)
        before = records.image_id(root)
        with mock.patch.dict("os.environ", {"OPENBLAS_CORETYPE": "SkylakeX", "OMP_NUM_THREADS": "8"}):
            if records.image_id(root) != before:
                raise AssertionError("the caller's environment moved the ledger digest")
        moved = records.LEDGER_ARITHMETIC | {"OPENBLAS_CORETYPE": "SkylakeX"}
        with mock.patch.object(records, "LEDGER_ARITHMETIC", moved):
            if records.image_id(root) == before:
                raise AssertionError("a changed ledger arithmetic left the digest unchanged")
