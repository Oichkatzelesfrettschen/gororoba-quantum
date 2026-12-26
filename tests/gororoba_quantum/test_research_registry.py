"""The research-state registry reads as one document from two files, each claim in the file of its status."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

import research_registry


def claim(name: str, status: str) -> dict[str, Any]:
    return {"id": name, "status": status, "statement": "π stays text"}


def document() -> dict[str, Any]:
    statuses = ("established", "proposed", "withdrawn", "open", "superseded", "exploratory")
    return {"schema": "s", "acquisitions": [{"id": "a"}], "claims": [claim(status, status) for status in statuses]}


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


@pytest.mark.parametrize(("name", "status"), [("proposed", "established"), ("withdrawn", "open")])
def test_a_changed_status_is_refused_until_the_claim_moves(registry: Path, name: str, status: str) -> None:
    for path in (registry, research_registry.resolved_path(registry)):
        text = json.loads(path.read_text(encoding="utf-8"))
        for row in text["claims"]:
            if row["id"] == name:
                row["status"] = status
        path.write_text(research_registry.render(text), encoding="utf-8")
    with pytest.raises(ValueError, match=f"claim {name} has status {status} and belongs in"):
        research_registry.load(registry)
    if research_registry.file_claims(registry) != [name] or research_registry.file_claims(registry) != []:
        raise AssertionError("one call moves the claim and a second finds nothing to move")
    if len(research_registry.load(registry)["claims"]) != 6:
        raise AssertionError("the move loses a claim")


def test_a_missing_or_foreign_partner_is_refused(registry: Path) -> None:
    resolved = research_registry.resolved_path(registry)
    resolved.write_text('{"schema": "other", "claims": []}', encoding="utf-8")
    with pytest.raises(ValueError, match="holds the schema of the open one"):
        research_registry.load(registry)
    resolved.unlink()
    with pytest.raises(FileNotFoundError):
        research_registry.load(registry)
