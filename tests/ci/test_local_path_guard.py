"""Contract of ci/local_path_guard.py: personal and scratch paths fail, placeholders pass, the tracked tree is clean."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

import local_path_guard as guard
import pytest

HOME = "/" + "home"
MAC = "/" + "Users"


def _expect(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def test_personal_and_scratch_paths_are_flagged_and_placeholders_pass() -> None:
    text = "\n".join(
        [
            f"cat {HOME}/alice/notes.txt",
            f"open {MAC}/bob/Desktop",
            "scratch /tmp/" + "claude-1000/x",
            f"wsl /mnt/c{MAC}/carol/OneDrive",
            f"cc -I{HOME}/dave/include",
            f"cd {HOME}/erin.smith/project",
            f"docs use {HOME}/user/repo and {HOME}/runner/work and {MAC}/you/x",
            "a relative docs/notes/x.md and ~/.config stay",
        ]
    )
    found = list(guard.hits(text))
    _expect([n for n, _ in found] == [1, 2, 3, 4, 5, 6], f"wrong lines flagged: {found}")


def test_tracked_source_text_holds_no_personal_path() -> None:
    found = list(guard.tracked())
    _expect(found == [], f"personal or scratch paths in tracked files: {found[:10]}")


LEAK = f"{HOME}/alice/notes.txt".encode()


@pytest.fixture
def repository(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """An empty repository with one commit, as the working directory, apart from the host's git settings."""
    for name, value in (("GLOBAL", "/dev/null"), ("NOSYSTEM", "1")):
        monkeypatch.setenv(f"GIT_CONFIG_{name}", value)
    monkeypatch.chdir(tmp_path)
    _git("init", "-q")
    (tmp_path / "first").write_text("x\n")
    _git("add", "-A")
    _git("-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "one")
    return tmp_path


def _git(*args: str) -> None:
    subprocess.run(["git", *args], check=True, capture_output=True)


def _staged(repository: Path, data: bytes, attribute: str = "") -> list[str]:
    if attribute:
        (repository / ".gitattributes").write_text(f"*.txt {attribute}\n")
    (repository / "added.txt").write_bytes(data)
    _git("add", "-A")
    return list(guard.staged())


@pytest.mark.parametrize(
    ("data", "attribute", "line"),
    [
        (b"a\n" + LEAK + b"\n", "", 2),
        (LEAK, "-diff", 1),
        (b"a\n" + LEAK, "binary", 2),
        (b"++ " + LEAK + b"\n", "", 1),
        (b"++ a\n-- b\n@@ -1 +1 @@\n" + LEAK, "", 4),
        (b"a\x0c" + LEAK + b"\n", "", 1),
        (b"a\r" + LEAK + b"\r", "", 1),
        (b"caf\xe9\n" + LEAK, "", 2),
    ],
)
def test_a_staged_path_is_found_however_the_file_presents_it(
    repository: Path, data: bytes, attribute: str, line: int
) -> None:
    found = _staged(repository, data, attribute)
    _expect(found == [f"added.txt:{line}: {HOME}/alice/"], f"staged path: {found}")


@pytest.mark.parametrize(
    ("data", "attribute"),
    [(b"caf\xe9\n", ""), (b"a\n", "-diff"), (b"\0" + LEAK, ""), (f"{HOME}/user/x\n".encode(), "binary")],
)
def test_clean_and_binary_files_pass(repository: Path, data: bytes, attribute: str) -> None:
    found = _staged(repository, data, attribute)
    _expect(found == [], f"false finding: {found}")


@pytest.mark.parametrize("setting", ["diff.planted.textconv", "diff.planted.command", "core.fsmonitor"])
def test_a_command_the_repository_names_neither_runs_nor_hides_a_path(repository: Path, setting: str) -> None:
    _staged(repository, LEAK, "diff=planted")
    mark = repository / "ran"
    _git("config", setting, f"touch '{mark}'; true")
    found = list(guard.staged())
    list(guard.tracked())
    _expect(not mark.exists(), f"the guard ran the repository's {setting}")
    _expect(found == [f"added.txt:1: {HOME}/alice/"], f"staged path behind {setting}: {found}")


@pytest.mark.parametrize(
    ("name", "value"),
    [("diff.mnemonicPrefix", "true"), ("diff.noprefix", "true"), ("diff.dstPrefix", "zz/"), ("diff.orderFile", "none")],
)
def test_repository_settings_do_not_change_the_reported_file(repository: Path, name: str, value: str) -> None:
    _git("config", name, value)
    (repository / "b").mkdir()
    (repository / "b" / "caf\N{LATIN SMALL LETTER E WITH ACUTE}.txt").write_bytes(LEAK)
    _git("add", "-A")
    found = list(guard.staged())
    _expect(found == [f"b/caf\N{LATIN SMALL LETTER E WITH ACUTE}.txt:1: {HOME}/alice/"], f"name under {name}: {found}")


def test_a_copied_file_counts_as_added(repository: Path) -> None:
    lines = (LEAK + b"\n") * 9
    (repository / "old.txt").write_bytes(lines)
    _git("add", "-A")
    _git("-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "two")
    _git("config", "diff.renames", "copies")
    (repository / "copy.txt").write_bytes(lines)
    (repository / "old.txt").write_bytes(lines + b"more\n")
    _git("add", "-A")
    found = list(guard.staged())
    _expect(found == [f"copy.txt:{n}: {HOME}/alice/" for n in range(1, 10)], f"copied lines: {found}")


def test_a_file_name_in_another_encoding_hides_nothing(repository: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (repository / ".gitattributes").write_text("* -diff\n")
    Path(os.fsdecode(os.fsencode(repository) + b"/caf\xe9.txt")).write_bytes(LEAK)
    _git("add", "-A")
    _expect(guard.main(["--staged"]) == 1, "the guard passed a path in a file with a Latin-1 name")
    _expect(f":1: {HOME}/alice/" in capsys.readouterr().out, "the finding is not printed")


def test_a_file_that_turns_into_a_link_is_reported_once(repository: Path) -> None:
    _staged(repository, b"a\n", "binary")
    _git("-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "two")
    (repository / "added.txt").unlink()
    (repository / "added.txt").symlink_to(LEAK.decode())
    _git("add", "-A")
    found = list(guard.staged())
    _expect(found == [f"added.txt:1: {HOME}/alice/"], f"link target: {found}")


def test_repository_settings_do_not_shift_the_line_numbers(repository: Path) -> None:
    target = repository / "added.txt"
    target.write_text("1\n\n3\n4\n")
    _git("add", "-A")
    _git("-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "two")
    for name, value in (("diff.interHunkContext", "9"), ("diff.suppressBlankEmpty", "true"), ("diff.noprefix", "true")):
        _git("config", name, value)
    found = _staged(repository, b"one\n\n3\n" + LEAK + b"\n")
    _expect(found == [f"added.txt:4: {HOME}/alice/"], f"line number: {found}")


def test_a_file_name_with_a_space_is_printed_whole(repository: Path) -> None:
    (repository / "two words.txt").write_bytes(LEAK)
    _git("add", "-A")
    found = list(guard.staged())
    _expect(found == [f"two words.txt:1: {HOME}/alice/"], f"file name: {found}")


def test_a_removed_or_untouched_path_is_no_finding(repository: Path) -> None:
    (repository / "old.txt").write_bytes(LEAK + b"\nkept\n" + LEAK + b"\n")
    _git("add", "-A")
    _git("-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "two")
    (repository / "old.txt").write_bytes(b"kept\nnew\n" + LEAK + b"\n")
    _git("add", "-A")
    found = list(guard.staged())
    _expect(found == [], f"removed or untouched line flagged: {found}")


def test_a_named_file_in_another_encoding_is_read(repository: Path) -> None:
    name = str(repository / "latin.txt")
    Path(name).write_bytes(b"caf\xe9\n" + LEAK)
    found = list(guard.files([name]))
    _expect(found == [f"{name}:2: {HOME}/alice/"], f"named file: {found}")
