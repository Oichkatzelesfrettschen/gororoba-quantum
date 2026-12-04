"""Contract of ci/local_path_guard.py: personal and scratch paths fail, placeholders pass, the tracked tree is clean."""

from __future__ import annotations

import local_path_guard as guard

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
