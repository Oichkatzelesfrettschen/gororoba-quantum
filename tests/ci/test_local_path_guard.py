"""Contract of ci/local_path_guard.py: personal and scratch paths fail, placeholders pass, the tracked tree is clean."""

from __future__ import annotations

import io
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


ADDRESS = f"https://archive.example.org{HOME}/alice/notes.pdf"


@pytest.mark.parametrize(
    "line",
    [
        ADDRESS,
        f"title\t{ADDRESS}\tpublic",
        f"[notes]({ADDRESS}) and '{ADDRESS}'",
        f"HTTP://archive.example.org:8080/pub{MAC}/bob/x",
        f"https://archive.example.org{HOME}/alice/",
        f"url:https://localhost.example.org{HOME}/alice/x",
        f"https://127.example.org{HOME}/alice/x {ADDRESS}",
    ],
)
def test_a_home_segment_of_a_web_address_passes(line: str) -> None:
    _expect(list(guard.hits(line)) == [], f"address refused: {line}")


@pytest.mark.parametrize(
    "line",
    [
        f"{ADDRESS} {HOME}/erin/x",
        f"{HOME}/erin/x {ADDRESS}",
        f"{ADDRESS}\t{HOME}/erin/x",
        f"'{ADDRESS}'{HOME}/erin/x",
        f"[notes]({ADDRESS}){HOME}/erin/x",
        f"{ADDRESS},{HOME}/erin/x",
        f"https://archive.example.org:{HOME}/erin/x",
        f"https://archive.example.org/view?file={HOME}/erin/x",
        f"https://archive.example.org/view#{HOME}/erin/x",
        f"file://{HOME}/erin/x",
        f"https://{HOME}/erin/x",
        f"file://archive.example.org{HOME}/erin/x",
        *(f"{start}https://archive.example.org{HOME}/erin/x" for start in ("x", "git+", "a.", "a-", "/")),
        f"file:///srv/http://archive.example.org{HOME}/erin/x",
        f"https://archive.example.org:port{HOME}/erin/x",
        f"https://user@archive.example.org{HOME}/erin/x",
        f"{ADDRESS} https://archive.example.org{HOME}/alice/x {HOME}/erin/x {ADDRESS}",
        *(f"https://archive.example.org/a{end}{HOME}/erin/x" for end in "\"'`<>()[]{}|\\,;:?#"),
        *(f"https://archive.example.org{end}{HOME}/erin/x" for end in "\"'<([|\\,;"),
        *(
            f"http://{host}/lab/tree{HOME}/erin/x"
            for host in (
                "localhost:8888",
                "LOCALHOST",
                "jupyter.localhost",
                "jupyter.LOCALHOST",
                "build:8080",
                "127.0.0.1:8888",
                "192.168.1.5",
                "0",
                "[::1]",
            )
        ),
        *(
            f"http://build.{domain}{HOME}/erin/x"
            for domain in "localdomain local internal intranet lan home corp".split()
        ),
    ],
)
def test_a_local_path_beside_or_behind_an_address_is_flagged(line: str) -> None:
    found = [match for _, match in guard.hits(line)]
    _expect(found == [f"{HOME}/erin/"], f"wrong findings: {found}")


def test_a_home_directory_that_runs_past_the_address_is_flagged() -> None:
    for line in (f"https:/{HOME}/erin/x", f"https://archive.example.org/a{HOME}/<erin>/x"):
        _expect(len(list(guard.hits(line))) == 1, f"address without its home segment: {line}")


def test_a_long_line_of_addresses_and_paths_is_read_in_one_pass() -> None:
    line = f"{ADDRESS} " * 20000 + f"{HOME}/erin/x " * 20000
    _expect(len(list(guard.hits(line))) == 20000, "a local path behind many addresses was missed")


def test_a_scratch_path_in_an_address_is_flagged() -> None:
    scratch = "/tmp/" + "claude-1000"
    found = [match for _, match in guard.hits(f"https://archive.example.org{scratch}/x")]
    _expect(found == [scratch], f"wrong findings: {found}")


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
    _commit()
    return tmp_path


def _git(*args: str) -> None:
    subprocess.run(["git", *args], check=True, capture_output=True)


def _commit() -> None:
    _git("add", "-A")
    _git("-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "one")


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


def test_every_mode_reads_past_an_address_to_the_local_path(repository: Path) -> None:
    (repository / "row.tsv").write_text(f"a\t{ADDRESS}\nb\t{ADDRESS}\t{HOME}/erin/x\n")
    _git("add", "-A")
    want = [f"row.tsv:2: {HOME}/erin/"]
    for mode, found in (("staged", guard.staged()), ("tracked", guard.tracked()), ("files", guard.files(["row.tsv"]))):
        got = list(found)
        _expect(got == want, f"--{mode}: {got}")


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
    [
        ("diff.mnemonicPrefix", "true"),
        ("diff.noprefix", "true"),
        ("diff.dstPrefix", "zz/"),
        ("diff.orderFile", "none"),
        ("diff.relative", "true"),
        ("color.ui", "always"),
        ("grep.fullName", "false"),
    ],
)
def test_repository_settings_do_not_change_the_reported_file(
    repository: Path, monkeypatch: pytest.MonkeyPatch, name: str, value: str
) -> None:
    _git("config", name, value)
    (repository / "b").mkdir()
    (repository / "other").mkdir()
    (repository / "b" / "x.md").write_bytes(LEAK)
    _git("add", "-A")
    monkeypatch.chdir(repository / "other")
    tracked = list(guard.tracked())
    want = [f"b/x.md:1: {HOME}/alice/"]
    _expect(tracked == want, f"--tracked under {name}: {tracked}")
    found = list(guard.staged())
    _expect(found == want, f"--staged under {name}: {found}")


@pytest.mark.parametrize(
    ("name", "reported"),
    [
        (b"two words.md", "two words.md"),
        (b"caf\xc3\xa9.md", "caf\N{LATIN SMALL LETTER E WITH ACUTE}.md"),
        (b"caf\xe9.md", "caf\\xe9.md"),
        (b"a:7:b.md", "a:7:b.md"),
        (b'a"b\\c.md', 'a"b\\c.md'),
        (b"a\nb\t.md", "a\\nb\\t.md"),
    ],
)
def test_a_file_name_is_reported_on_one_line(repository: Path, name: bytes, reported: str) -> None:
    (repository / ".gitattributes").write_text("* -diff\n")
    Path(os.fsdecode(os.fsencode(repository) + b"/" + name)).write_bytes(b"a\n" + LEAK)
    _git("add", "-A")
    for found in (list(guard.staged()), list(guard.tracked())):
        _expect(found == [f"{reported}:2: {HOME}/alice/"], f"file name: {found}")


@pytest.mark.parametrize("old", [b"\0" + b"kept\n" * 50, b"kept\n" * 50])
def test_a_line_added_with_a_rename_is_found(repository: Path, old: bytes) -> None:
    (repository / ".gitattributes").write_text("*.bin -diff\n")
    (repository / "old.bin").write_bytes(old + LEAK + b" old\n")
    _commit()
    (repository / "old.bin").unlink()
    new = old.lstrip(b"\0")
    (repository / "new.txt").write_bytes(new + LEAK + b" new\n")
    _git("add", "-A")
    found = list(guard.staged())
    _expect(found == [f"new.txt:51: {HOME}/alice/"], f"renamed file: {found}")


def test_a_renamed_file_keeps_its_old_lines(repository: Path) -> None:
    (repository / "old.txt").write_bytes(LEAK + b"\n" + LEAK + b"\n")
    _commit()
    (repository / "old.txt").rename(repository / "new.txt")
    _git("add", "-A")
    _expect(list(guard.staged()) == [], "a pure rename was refused")
    (repository / "new.txt").write_bytes((LEAK + b"\n") * 3)
    _git("add", "-A")
    _expect(list(guard.staged()) == [f"new.txt:3: {HOME}/alice/"], "a third copy of the line was missed")


def test_a_line_with_another_invalid_byte_is_another_line(repository: Path) -> None:
    (repository / "added.txt").write_bytes(b"caf\xe9 " + LEAK)
    _commit()
    found = _staged(repository, b"caf\xe8 " + LEAK)
    _expect(found == [f"added.txt:1: {HOME}/alice/"], f"changed line: {found}")


def test_an_unmerged_file_accounts_for_no_line_elsewhere(repository: Path) -> None:
    ident = ("-c", "user.name=t", "-c", "user.email=t@example.invalid")
    for branch, text in (("base", LEAK), ("side", LEAK + b" side"), ("main2", LEAK + b" main")):
        _git("checkout", "-q", "-B", branch, *(["base"] if branch == "main2" else []))
        (repository / "both.txt").write_bytes(text)
        _commit()
    merge = subprocess.run(["git", *ident, "merge", "-q", "side"], capture_output=True)
    _expect(merge.returncode == 1, "the merge met no conflict")
    (repository / "new.txt").write_bytes(LEAK + b" main")
    _git("add", "new.txt")
    found = list(guard.staged())
    _expect(found == [f"new.txt:1: {HOME}/alice/"], f"line beside a conflict: {found}")


@pytest.mark.parametrize(("side", "refused"), [("staged", False), ("HEAD", True)])
def test_content_a_partial_clone_lacks(
    repository: Path, capsys: pytest.CaptureFixture[str], side: str, refused: bool
) -> None:
    (repository / "added.txt").write_bytes(LEAK + b"\n")
    _commit()
    _staged(repository, LEAK + b"\nmore\n")
    _expect(list(guard.staged()) == [], "a kept line was refused")
    name = ":added.txt" if side == "staged" else "HEAD:added.txt"
    blob = subprocess.run(["git", "rev-parse", name], check=True, capture_output=True, text=True).stdout.strip()
    (repository / ".git" / "objects" / blob[:2] / blob[2:]).unlink()
    _expect(bool(list(guard.staged())) == refused, f"the {side} content is missing")
    _expect("added.txt" in capsys.readouterr().err, "the missing content is not named")


@pytest.mark.parametrize("answer", [b"", b"id blob 9000\n" + b"\0" * 8500, b"id blob 9\nshort", b"id blob 5\nshort"])
def test_a_git_that_stops_early_is_no_pass(answer: bytes) -> None:
    with pytest.raises(SystemExit, match="git cat-file"):
        guard.text_of("id", io.BytesIO(), io.BytesIO(answer))


def test_a_submodule_is_left_to_its_own_repository(repository: Path) -> None:
    inner = repository / "inner"
    inner.mkdir()
    _git("-C", "inner", "init", "-q")
    mark = repository / "ran"
    for text in (b"a\n", LEAK):
        (inner / "x.txt").write_bytes(text)
        _git("-C", "inner", "add", "-A")
        _git("-C", "inner", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "x")
        _git("-c", "advice.addEmbeddedRepo=false", "add", "inner")
        if text != LEAK:
            _commit()
    _git("-C", "inner", "config", "diff.external", f"touch '{mark}'; true")
    _git("config", "diff.submodule", "diff")
    _expect(list(guard.staged()) == [], "a submodule update was refused")
    _expect(not mark.exists(), "the guard ran a command of the submodule")


def test_a_replacement_object_hides_nothing(repository: Path) -> None:
    _staged(repository, LEAK)
    (repository / "clean").write_text("clean\n")
    ids = [
        subprocess.run(["git", "hash-object", "-w", name], check=True, capture_output=True, text=True).stdout.strip()
        for name in ("added.txt", "clean")
    ]
    _git("replace", *ids)
    found = list(guard.staged())
    _expect(found == [f"added.txt:1: {HOME}/alice/"], f"replaced blob: {found}")


def test_the_first_commit_of_a_repository_is_read(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    _git("init", "-q")
    found = _staged(tmp_path, LEAK)
    _expect(found == [f"added.txt:1: {HOME}/alice/"], f"first commit: {found}")


def test_a_copied_file_counts_as_added(repository: Path) -> None:
    lines = (LEAK + b"\n") * 9
    (repository / "old.txt").write_bytes(lines)
    _commit()
    _git("config", "diff.renames", "copies")
    (repository / "copy.txt").write_bytes(lines)
    (repository / "old.txt").write_bytes(lines + b"more\n")
    _git("add", "-A")
    found = list(guard.staged())
    _expect(found == [f"copy.txt:{n}: {HOME}/alice/" for n in range(1, 10)], f"copied lines: {found}")


def test_the_command_line_prints_and_refuses(repository: Path, capsys: pytest.CaptureFixture[str]) -> None:
    _staged(repository, LEAK)
    _expect(guard.main(["--staged"]) == 1, "a finding exits 0")
    _expect(f"added.txt:1: {HOME}/alice/" in capsys.readouterr().out, "the finding is not printed")


def test_a_file_that_turns_into_a_link_is_reported_once(repository: Path) -> None:
    _staged(repository, b"a\n", "binary")
    _commit()
    (repository / "added.txt").unlink()
    (repository / "added.txt").symlink_to(LEAK.decode())
    _git("add", "-A")
    found = list(guard.staged())
    _expect(found == [f"added.txt:1: {HOME}/alice/"], f"link target: {found}")


def test_repository_settings_do_not_shift_the_line_numbers(repository: Path) -> None:
    target = repository / "added.txt"
    target.write_text("1\n\n3\n4\n")
    _commit()
    for name, value in (("diff.interHunkContext", "9"), ("diff.suppressBlankEmpty", "true"), ("diff.noprefix", "true")):
        _git("config", name, value)
    found = _staged(repository, b"one\n\n3\n" + LEAK + b"\n")
    _expect(found == [f"added.txt:4: {HOME}/alice/"], f"line number: {found}")


def test_a_removed_or_untouched_path_is_no_finding(repository: Path) -> None:
    (repository / "old.txt").write_bytes(LEAK + b"\nkept\n" + LEAK + b"\n")
    _commit()
    (repository / "old.txt").write_bytes(b"kept\nnew\n" + LEAK + b"\n")
    _git("add", "-A")
    found = list(guard.staged())
    _expect(found == [], f"removed or untouched line flagged: {found}")


def test_a_named_file_in_another_encoding_is_read(repository: Path) -> None:
    name = str(repository / "latin.txt")
    Path(name).write_bytes(b"caf\xe9\n" + LEAK)
    found = list(guard.files([name]))
    _expect(found == [f"{name}:2: {HOME}/alice/"], f"named file: {found}")
