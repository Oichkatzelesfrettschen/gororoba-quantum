"""The label shift circuits and the split of their error (scripts/kernel_label_shifts_rule.py)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import kernel_echo_frames_check as check  # noqa: E402
import kernel_label_shifts_rule as rule  # noqa: E402

import kernel_echo_frames as earlier  # noqa: E402
import kernel_label_shifts as family  # noqa: E402
import law_encoding  # noqa: E402

RUN = ROOT / "results/live/2026-12-26T055754.280399Z"
DRY_RUN = ROOT / "results/live/2026-12-27T025312.341724Z"


def drawn() -> np.random.Generator:
    return np.random.default_rng(52475)  # index 902 of docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def test_every_circuit_keeps_the_law_of_its_source_and_every_block_holds_each_form_once() -> None:
    rows = family.circuits()
    require(len(rows) == len({c.name for c in rows}) == 78, f"{len(rows)} circuits")
    laws = {s: earlier.law(earlier.source_of(family.KIND, s).circuit) for s in family.SIGNS}
    for n, circuit in enumerate(rows):
        block = n // 26
        require(circuit.name.endswith(f"-c{block}"), f"{circuit.name} in block {block}")
        if not circuit.name.startswith(family.READ):
            want = laws[circuit.name.split("-")[1]]
            require(np.allclose(earlier.law(circuit), want, atol=1e-9), circuit.name)


def test_copies_are_one_circuit_and_forms_differ() -> None:
    rows = {c.name: c for c in family.circuits()}
    one = [rows[family.name_of("plus", "on", 3, copy)] for copy in range(family.COPIES)]
    require(one[0] == one[1] == one[2], "the copies differ")
    require(one[0] != rows[family.name_of("plus", "on", 4, 0)], "two frames give one circuit")


@pytest.mark.parametrize("want", [(0.05, 0.0, 0.0), (0.0, 0.05, 0.0), (0.0, 0.0, 0.05), (0.02, 0.03, 0.01)])
def test_the_components_return_the_planted_variances(want: tuple[float, float, float]) -> None:
    draws = drawn()
    found = []
    for _ in range(300):
        c = 1 + np.sqrt(want[0]) * draws.normal(size=(1, 1, rule.LABELS))
        c = c + np.sqrt(want[1]) * draws.normal(size=(family.FORMS, 1, rule.LABELS))
        c = c + np.sqrt(want[2]) * draws.normal(size=(family.FORMS, family.COPIES, rule.LABELS))
        right = draws.binomial(128, np.clip((1 + 0.35 * c) / 2, 0, 1))
        found.append(rule.components(right, 128 - right))
    require(bool(np.allclose(np.mean(found, axis=0), want, atol=0.002)), f"{np.mean(found, axis=0)} for {want}")


@pytest.mark.parametrize(
    ("cell", "reading"),
    [
        ((0.05, 0.95, 0.0), "each frame redraws the shift"),
        ((0.8, 0.2, 0.0), "frames leave the shift"),
        ((0.1, 0.2, 0.7), "the shift moves in time"),
        ((0.0, 0.75, 0.25), "open"),
        ((0.45, 0.55, 0.0), "open"),
        ((0.55, 0.0, 0.45), "open"),
    ],
)
def test_readings(cell: tuple[float, float, float], reading: str) -> None:
    require(rule.judge(np.array([cell] * 8))["reading"] == reading, reading)


def test_a_label_part_as_small_as_that_of_the_noise_model_names_nothing() -> None:
    require(rule.judge(np.array([(0.006, 0.002, 0.0)] * 4))["reading"] == "open", "the readout reads as frame-proof")


def test_a_negative_part_counts_as_zero() -> None:
    found = rule.judge(np.array([(0.004, 0.006, -0.003)] * 4))
    require(found["share_time"] == 0 and found["share_frame"] == pytest.approx(0.6), f"{found}")


def test_a_step_between_the_blocks_moves_in_time() -> None:
    draws = drawn()
    found = []
    for _ in range(300):
        step = np.outer([0, 1, 1], 0.2 * draws.normal(size=rule.LABELS))
        right = draws.binomial(128, np.clip((1 + 0.35 * (1 + step)) / 2, 0, 1) * np.ones((family.FORMS, 1, 1)))
        found.append(rule.components(right, 128 - right))
    label, frame, time = np.mean(found, axis=0)
    # Three blocks at 0, u and u have the variance u^2 / 3 between them, and the mean square 4 / 9 less a third of it.
    require(abs(time - 0.04 / 3) < 0.002 and abs(frame) < 0.002 and abs(label - 0.04 / 3) < 0.002, f"{found[0]}")


def test_a_job_without_scatter_has_nothing_to_divide() -> None:
    require(rule.judge(np.array([(0.001, 0.003, 0.0)] * 4))["reading"] == "too little to divide", "it was divided")


def collected(tmp_path: Path, **changes: object) -> Path:
    """A collected job of this family whose outcomes are the noise model of the retained dry run."""
    group = json.loads((DRY_RUN / "record.json").read_text(encoding="utf-8"))["groups"][0]
    entry = {
        "group": family.FAMILY,
        "measured": {m["name"]: [law_encoding.encode(r["noisy"]) for r in m["replicas"]] for m in group["members"]},
        "executed": {
            m["name"]: {"shots": family.SHOTS, "calibration": "one", "calibration_changed_during_shots": False}
            for m in group["members"]
        },
    }
    head = {"submission_complete": True, "jobs": {"job": {}}, "pub_calibration": {"pub": {}}, **changes}
    (tmp_path / "collect.json").write_text(json.dumps([head, entry]), encoding="utf-8")
    return tmp_path


def test_the_analysis_reads_a_job_of_this_family(tmp_path: Path) -> None:
    found, want = rule.analyze(collected(tmp_path)), rule.modeled(DRY_RUN)
    require({k: found[k] for k in want} == want, "the collected job reads unlike the laws it was made from")


def test_an_incomplete_job_is_void(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="void: the submission is not complete"):
        rule.analyze(collected(tmp_path, submission_complete=False))


def test_a_placement_without_contrast_is_left_out(tmp_path: Path) -> None:
    run = collected(tmp_path)
    head, entry = json.loads((run / "collect.json").read_text(encoding="utf-8"))
    flat = [1 / 64] * 64
    for name, row in entry["measured"].items():
        if not name.startswith(family.READ):
            row[0] = law_encoding.encode(flat)
    (run / "collect.json").write_text(json.dumps([head, entry]), encoding="utf-8")
    require(rule.analyze(run)["excluded_placements"] == [0], "a placement without contrast is read")


def test_the_check_refuses_another_family() -> None:
    record = json.loads((DRY_RUN / "record.json").read_text(encoding="utf-8"))
    require("not kernel_echo_frames alone" in check.failures(record, {}, check.rule.DT, set())[0], "it was admitted")


def test_the_check_refuses_a_center_of_the_first_job() -> None:
    record = json.loads((DRY_RUN / "record.json").read_text(encoding="utf-8"))
    names = {c.name for c in family.circuits()}
    layouts = [row["initial_layout"] for row in record["groups"][0]["tile_template"]["assignments"]]
    length: dict[check.Gate, int] = {(n, (q,)): family.SX_DT for n in ("sx", "x") for row in layouts for q in row}
    length |= {("cz", pair): family.CZ_DT for row in layouts for a, b in family.EDGES for pair in [(row[a], row[b])]}
    require(check.failures(record, length, check.rule.DT, names, family) == [], "the retained dry run is refused")
    layouts[0][0] = 71
    found = check.failures(record, length, check.rule.DT, names, family)
    require(any("holds an excluded qubit" in line for line in found), f"{found}")


def test_the_first_job_replays() -> None:
    want = json.loads((RUN / "label_shifts.json").read_text(encoding="utf-8"))
    require(rule.analyze(RUN) == want, "label_shifts.json differs from its replay")
