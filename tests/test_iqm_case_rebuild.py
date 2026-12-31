"""The check of a retained IQM case accepts another compile of one experiment and refuses another experiment."""

from __future__ import annotations

import copy
import json
import math
from pathlib import Path
from typing import Any

import iqm_case_rebuild as rebuild
import pytest
from iqm_jobs import dump
from iqm_platform import sha256


def same(found: object, expected: object) -> None:
    if found != expected:
        raise AssertionError((found, expected))


def prx(qubit: str, angle: float, phase: float) -> dict[str, Any]:
    return {"name": "prx", "locus": [qubit], "args": {"angle": angle, "phase": phase}}


def circuit() -> dict[str, Any]:
    return {
        "name": "bell",
        "instructions": [
            prx("QB2", math.pi / 2, -math.pi / 2),
            prx("QB1", math.pi / 2, math.pi),
            {"name": "cz", "locus": ["QB1", "QB2"], "args": {}},
            prx("QB1", 0.7, 0.3),
            {"name": "measure", "locus": ["QB2", "QB1"], "args": {"key": "m"}},
        ],
    }


def case(directory: Path, retained: dict[str, Any], p: float = 0.123456789) -> dict[str, str]:
    """A case directory of one circuit, and its files."""
    files = {"circuits/bell.json": dump(retained), "prediction.json": dump({"p": p, "cz": 7})}
    files["cases.json"] = dump({"prediction_sha256": sha256(files["prediction.json"].encode())})
    (directory / "circuits").mkdir(parents=True)
    for rel, text in files.items():
        (directory / rel).write_text(text, encoding="utf-8")
    return files


def test_outcomes_read_the_measured_order() -> None:
    flipped: dict[str, Any] = {
        "name": "x",
        "instructions": [
            prx("QB2", math.pi, 0.0),
            {"name": "measure", "locus": ["QB1", "QB2", "QB3"], "args": {"key": "m"}},
        ],
    }
    same(int(rebuild.outcomes(flipped).argmax()), 0b010)
    flipped["instructions"][-1]["locus"] = ["QB3", "QB1", "QB2"]
    same(int(rebuild.outcomes(flipped).argmax()), 0b100)
    # Half of QB1's entangled pair stays unmeasured.
    pair = circuit()
    pair["instructions"][3:] = [prx("QB1", math.pi / 2, 0.0), {"name": "measure", "locus": ["QB2"], "args": {}}]
    pair["instructions"].insert(0, prx("QB3", math.pi, 0.0))
    same(rebuild.outcomes(pair).round(12).tolist(), [0.5, 0.5])


def test_outcomes_apply_the_cz() -> None:
    half = math.pi / 2
    steps = [prx("QB1", half, half), prx("QB2", half, half), {"name": "cz", "locus": ["QB1", "QB2"], "args": {}}]
    steps += [prx("QB2", -half, half), {"name": "measure", "locus": ["QB1", "QB2"], "args": {}}]
    same(rebuild.outcomes({"name": "pair", "instructions": steps}).round(12).tolist(), [0.5, 0, 0, 0.5])


def test_a_full_turn_of_a_phase_is_one_gate(tmp_path: Path) -> None:
    retained = circuit()
    retained["instructions"][1]["args"]["phase"] = -math.pi
    case(tmp_path / "case", retained)
    same(rebuild.same_up_to_turns(circuit(), retained), True)
    same(rebuild.retained_circuit(circuit(), tmp_path / "case"), retained)


def test_another_synthesis_of_one_distribution_is_taken(tmp_path: Path) -> None:
    retained = circuit()
    # A phase before the measurement: another unitary with the same outcomes.
    retained["instructions"][3:4] = [prx("QB1", 0.7, 0.3), prx("QB2", math.pi, 0.4)]
    built = circuit()
    built["instructions"][3:4] = [prx("QB1", 0.7, 0.3), prx("QB2", math.pi, 0.0)]
    case(tmp_path / "case", retained)
    same(rebuild.retained_circuit(built, tmp_path / "case", synthesized=True), retained)
    with pytest.raises(ValueError, match="a gate differs from the build"):
        rebuild.retained_circuit(built, tmp_path / "case")


def test_a_removed_pair_of_pulses_is_refused(tmp_path: Path) -> None:
    built = circuit()
    built["instructions"][3:3] = [prx("QB2", math.pi, 0.0), prx("QB2", math.pi, 0.0)]
    case(tmp_path / "case", circuit())
    same(bool(abs(rebuild.outcomes(built) - rebuild.outcomes(circuit())).max() < 1e-12), True)
    with pytest.raises(ValueError, match="the prx counts"):
        rebuild.retained_circuit(built, tmp_path / "case", synthesized=True)
    beside = circuit()
    beside["instructions"].insert(0, prx("QB3", 0.0, 0.0))
    with pytest.raises(ValueError, match="the prx counts"):
        rebuild.retained_circuit(beside, tmp_path / "case", synthesized=True)


@pytest.mark.parametrize(
    ("change", "reason"),
    [
        ("angle", "an outcome probability differs"),
        ("phase", "an outcome probability differs"),
        ("cz", "the CZ sequence or the measurement differs"),
        ("measure", "the CZ sequence or the measurement differs"),
        ("name", "holds a circuit named other"),
    ],
)
def test_another_experiment_is_refused(tmp_path: Path, change: str, reason: str) -> None:
    retained = copy.deepcopy(circuit())
    steps = retained["instructions"]
    if change == "angle":
        steps[3]["args"]["angle"] += 1e-6
    elif change == "phase":
        steps[3]["args"]["phase"] += 1e-6
    elif change == "cz":
        steps[2]["locus"] = ["QB2", "QB3"]
    elif change == "measure":
        steps[4]["locus"] = ["QB1", "QB2"]
    else:
        retained["name"] = "other"
    case(tmp_path / "case", circuit())
    (tmp_path / "case" / "circuits" / "bell.json").write_text(dump(retained), encoding="utf-8")
    with pytest.raises(ValueError, match=reason):
        rebuild.retained_circuit(circuit(), tmp_path / "case", synthesized=True)


def test_a_last_digit_of_the_prediction_passes_and_a_larger_change_fails(tmp_path: Path) -> None:
    case(tmp_path / "case", circuit())
    near, far = case(tmp_path / "near", circuit(), 0.12345679), case(tmp_path / "far", circuit(), 0.1234568)
    rebuild.check_files(tmp_path / "case", near, set())
    with pytest.raises(ValueError, match=r"prediction.json differs from the build: \$.p"):
        rebuild.check_files(tmp_path / "case", far, set())


def test_an_edited_prediction_misses_the_digest_that_binds_it(tmp_path: Path) -> None:
    files = case(tmp_path / "case", circuit())
    edited = json.loads(files["prediction.json"]) | {"p": 0.12345679}
    (tmp_path / "case" / "prediction.json").write_text(dump(edited), encoding="utf-8")
    with pytest.raises(ValueError, match=r"cases.json differs from the build"):
        rebuild.check_files(tmp_path / "case", files, set())


def test_a_prediction_that_no_digest_binds_keeps_its_bytes(tmp_path: Path) -> None:
    files = case(tmp_path / "case", circuit())
    near = files | {"prediction.json": dump({"p": 0.12345679, "cz": 7}), "cases.json": dump({"jobs": []})}
    (tmp_path / "case" / "cases.json").write_text(near["cases.json"], encoding="utf-8")
    with pytest.raises(ValueError, match=r"prediction.json differs from the build"):
        rebuild.check_files(tmp_path / "case", near, set())


def test_a_file_beside_the_case_is_refused(tmp_path: Path) -> None:
    files = case(tmp_path / "case", circuit())
    (tmp_path / "case" / "extra.json").write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="files differ from the build"):
        rebuild.check_files(tmp_path / "case", files, set())
    rebuild.check_files(tmp_path / "case", files, {"extra.json"})
