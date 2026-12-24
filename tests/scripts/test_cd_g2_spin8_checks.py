"""G_2 nilpotent types, the index along the tower and the triality sum: the retained record and its verifier."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import cd_g2_spin8_checks as record
import pytest

RECORD = Path(__file__).resolve().parents[2] / "docs/evidence/cd-g2-spin8-checks/result.json"


def test_retained_record_passes_its_verifier() -> None:
    record.verify(json.loads(RECORD.read_text()))


def test_self_test_passes() -> None:
    record.self_test()


@pytest.mark.parametrize(
    ("path", "value"),
    [
        (("derivations", 2, "orbit"), "short A1"),
        (("derivations", 0, "jordan"), [7]),
        (("derivations", 0, "ranks"), [0]),
        (("index", 1, "index"), 1),
        (("index", 0, "leibniz_failures"), 1),
    ],
)
def test_verifier_rejects_a_changed_entry(path: tuple[str, int, str], value: object) -> None:
    data = copy.deepcopy(json.loads(RECORD.read_text()))
    part, row, key = path
    data[part][row][key] = value
    with pytest.raises(AssertionError):
        record.verify(data)


@pytest.mark.parametrize(("part", "value"), [("schema", "x"), ("derivations", []), ("index", [])])
def test_verifier_rejects_a_missing_part(part: str, value: object) -> None:
    data = json.loads(RECORD.read_text())
    data[part] = value
    with pytest.raises(AssertionError):
        record.verify(data)
