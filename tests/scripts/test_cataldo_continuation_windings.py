"""Finite winding checks on the pinned continuation and its refined bracket."""

import json
from pathlib import Path
from typing import Any

import cataldo_continuation_windings as cw
import numpy as np
import pytest


@pytest.mark.audit
def test_rejects_plausible_substitution(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    bracket = cw.retained()["brackets"][0]
    bracket.update(max_phase_step=[0.1, 0.1], min_normalized_w=1.0)
    (tmp_path / "refined-bracket.json").write_text(json.dumps(bracket))
    monkeypatch.setattr(cw, "DIRECTORY", tmp_path)
    with pytest.raises(RuntimeError, match="refined bracket changed"):
        cw.retained()


@pytest.mark.audit
def test_original_bracket_fails_and_successor_passes() -> None:
    with pytest.raises(RuntimeError, match="rectangle phase step"):
        cw.validate(cw.source())
    cw.retained()


def sample() -> dict[str, Any]:
    def box(count: int) -> dict[str, Any]:
        return dict(count=count, count_by_sampling=[count, count], max_phase_step=[0.5, 0.25], min_normalized_w=0.1)

    circle = dict(max_phase_step=0.25, min_normalized_w=0.1)
    bracket = box(1)
    bracket.update(c="4", l_out=200.0, rectangle=[[-0.2, 1e-10], [-0.1, 0.05]])
    record: dict[str, Any] = {
        "track": [{"rows": [{"winding": circle, "s2": [-0.15, 1e-9]}]}],
        "odd": {"windings": [circle.copy()]},
        "brackets": [bracket],
        "wide_count_at_last_anchor": [box(1)],
        "end_counts": [box(i % 2) for i in range(2 * cw.csc.END_BRACKETS)],
    }
    cw.validate_windings(record)
    return record


@pytest.mark.parametrize("group", ["brackets", "wide_count_at_last_anchor", "end_counts"])
@pytest.mark.parametrize("steps", [[1.0, 0.2], [0.2, 1.0], [0.2, float("nan")], [0.1]])
def test_rectangle_steps(group: str, steps: list[float]) -> None:
    record = sample()
    record[group][-1]["max_phase_step"] = steps
    with pytest.raises(RuntimeError):
        cw.validate_windings(record)


@pytest.mark.parametrize("field", ["min_normalized_w", "count"])
def test_rectangle_diagnostics(field: str) -> None:
    record = sample()
    record["brackets"][0][field] = 0
    with pytest.raises(RuntimeError, match="invalid matching minimum|inconsistent rectangle count"):
        cw.validate_windings(record)


@pytest.mark.parametrize("group", ["brackets", "wide_count_at_last_anchor", "end_counts"])
def test_missing_or_disagreeing_rectangle(group: str) -> None:
    record = sample()
    record[group][-1]["count_by_sampling"] = [1, 0]
    with pytest.raises(RuntimeError):
        cw.validate_windings(record)
    record[group].pop()
    with pytest.raises(RuntimeError):
        cw.validate_windings(record)


@pytest.mark.parametrize("odd", [True, False])
def test_circle_phase_step(odd: bool) -> None:
    record = sample()
    row = record["odd"]["windings"][0] if odd else record["track"][-1]["rows"][-1]["winding"]
    row["max_phase_step"] = 1.0
    with pytest.raises(RuntimeError):
        cw.validate_windings(record)


def test_refinement_resolves_a_near_edge_zero(monkeypatch: pytest.MonkeyPatch) -> None:
    record = sample()
    root = complex(*record["track"][-1]["rows"][-1]["s2"])

    class Linear:
        def matching(self, z: np.ndarray, bc: str) -> tuple[np.ndarray, np.ndarray]:
            if z[0] != z[-1] or bc != "robin":
                raise AssertionError("expected a closed Robin contour")
            return z - root, z - root

    monkeypatch.setattr(cw.cws, "_Shooting", lambda *args: Linear())
    result = cw.recount(record)
    record["brackets"] = [result]
    cw.validate_windings(record)
    if result["count"] != 1:
        raise AssertionError(result)
    coarse, fine = result["max_phase_step"]
    if not 0 < fine < coarse < 1:
        raise AssertionError(result)
