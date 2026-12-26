"""The research-state registry reads as one document from two files, each claim in the file of its status."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import pytest

import research_registry


def claim(name: str, status: str) -> dict[str, Any]:
    return {"id": name, "status": status, "statement": "π stays text"}


def document() -> dict[str, Any]:
    statuses = ("established", "proposed", "withdrawn", "open", "superseded", "exploratory")
    return {"schema": "s", "acquisitions": [{"id": "a"}], "claims": [claim(status, status) for status in statuses]}


def accept(_: dict[str, Any]) -> None:
    """A check that passes every registry."""


@pytest.fixture
def registry(tmp_path: Path) -> Path:
    path = tmp_path / "state.json"
    research_registry.write(path, document())
    return path


def ids(path: Path) -> list[str]:
    return [row["id"] for row in json.loads(path.read_text(encoding="utf-8"))["claims"]]


def test_each_claim_sits_in_the_file_of_its_status(registry: Path) -> None:
    if ids(registry) != ["proposed", "open", "exploratory"]:
        raise AssertionError(ids(registry))
    if ids(research_registry.resolved_path(registry)) != ["established", "withdrawn", "superseded"]:
        raise AssertionError(ids(research_registry.resolved_path(registry)))
    whole = research_registry.load(registry)
    if sorted(row["id"] for row in whole["claims"]) != sorted(row["id"] for row in document()["claims"]):
        raise AssertionError("the join loses or repeats a claim")
    if whole["acquisitions"] != [{"id": "a"}] or "π" not in registry.read_text(encoding="utf-8"):
        raise AssertionError("the open file keeps the acquisitions and the text of each claim")


def set_status(registry: Path, name: str, status: str) -> None:
    for path in (registry, research_registry.resolved_path(registry)):
        text = json.loads(path.read_text(encoding="utf-8"))
        for row in text["claims"]:
            if row["id"] == name:
                row["status"] = status
        path.write_text(research_registry.render(text), encoding="utf-8")


def test_changed_claims_are_refused_until_they_move(registry: Path) -> None:
    set_status(registry, "proposed", "established")
    set_status(registry, "withdrawn", "open")
    with pytest.raises(ValueError, match="claim proposed has status established and belongs in"):
        research_registry.load(registry)
    if research_registry.file_claims(registry, accept) != ["proposed", "withdrawn"] or research_registry.file_claims(
        registry, accept
    ):
        raise AssertionError("one call moves both claims and a second finds nothing to move")
    if ids(registry) != ["open", "exploratory", "withdrawn"] or len(research_registry.load(registry)["claims"]) != 6:
        raise AssertionError("the move loses a claim")


@pytest.mark.parametrize(("name", "status"), [("proposed", "established"), ("withdrawn", "open")])
def test_a_stopped_move_finishes_on_the_next_call(
    registry: Path, monkeypatch: pytest.MonkeyPatch, name: str, status: str
) -> None:
    set_status(registry, name, status)
    replace = os.replace
    calls: list[str] = []

    def stop_after_one(source: str, target: Path) -> None:
        calls.append(source)
        if len(calls) == 2:
            raise OSError("stopped")
        replace(source, target)

    monkeypatch.setattr(os, "replace", stop_after_one)
    with pytest.raises(OSError, match="stopped"):
        research_registry.file_claims(registry, accept)
    if name not in ids(registry) or name not in ids(research_registry.resolved_path(registry)):
        raise AssertionError("the stopped move leaves the claim in both files")
    if (
        research_registry.file_claims(registry, accept) != [name]
        or len(research_registry.load(registry)["claims"]) != 6
    ):
        raise AssertionError("the next call finishes the move")


def test_a_repeated_claim_is_refused(registry: Path) -> None:
    text = json.loads(registry.read_text(encoding="utf-8"))
    text["claims"].append({"id": "established", "status": "open"})
    registry.write_text(research_registry.render(text), encoding="utf-8")
    with pytest.raises(ValueError, match="claim established appears twice"):
        research_registry.load(registry)


def test_a_missing_or_foreign_partner_is_refused(registry: Path) -> None:
    resolved = research_registry.resolved_path(registry)
    resolved.write_text('{"schema": "other", "claims": []}', encoding="utf-8")
    with pytest.raises(ValueError, match="holds the schema of the open one"):
        research_registry.load(registry)
    resolved.unlink()
    with pytest.raises(FileNotFoundError):
        research_registry.load(registry)


def test_a_refused_registry_moves_nothing(registry: Path) -> None:
    def refuse(_: dict[str, Any]) -> None:
        raise ValueError("refused")

    set_status(registry, "withdrawn", "withdrwan")
    before = registry.read_bytes(), research_registry.resolved_path(registry).read_bytes()
    with pytest.raises(ValueError, match="refused"):
        research_registry.file_claims(registry, refuse)
    if (registry.read_bytes(), research_registry.resolved_path(registry).read_bytes()) != before:
        raise AssertionError("a refused registry still changed a file")


def test_two_different_copies_of_a_claim_are_refused(registry: Path) -> None:
    text = json.loads(registry.read_text(encoding="utf-8"))
    text["claims"].append({"id": "established", "status": "established", "statement": "newer"})
    registry.write_text(research_registry.render(text), encoding="utf-8")
    with pytest.raises(ValueError, match="claim established differs between the two files"):
        research_registry.file_claims(registry, accept)
    if "newer" not in registry.read_text(encoding="utf-8"):
        raise AssertionError("the refused move dropped the newer copy")
