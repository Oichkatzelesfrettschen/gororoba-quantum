"""Finite winding checks on the pinned continuation and its refined bracket."""

import json
from pathlib import Path

import cataldo_continuation_windings as cw
import numpy as np
import pytest


def test_rejects_plausible_substitution(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    bracket = cw.retained()["brackets"][0]
    bracket.update(max_phase_step=[0.1, 0.1], min_normalized_w=1.0)
    (tmp_path / "refined-bracket.json").write_text(json.dumps(bracket))
    monkeypatch.setattr(cw, "DIRECTORY", tmp_path)
    with pytest.raises(RuntimeError, match="refined bracket changed"):
        cw.retained()


def test_original_bracket_fails_and_successor_passes() -> None:
    with pytest.raises(RuntimeError, match="rectangle phase step"):
        cw.validate(cw.source())
    cw.retained()


@pytest.mark.parametrize("group", ["brackets", "wide_count_at_last_anchor", "end_counts"])
@pytest.mark.parametrize("steps", [[1.0, 0.2], [0.2, 1.0], [0.2, float("nan")], [0.1]])
def test_rectangle_steps(group: str, steps: list[float]) -> None:
    record = cw.retained()
    record[group][-1]["max_phase_step"] = steps
    with pytest.raises(RuntimeError):
        cw.validate(record)


@pytest.mark.parametrize("field", ["min_normalized_w", "count"])
def test_rectangle_diagnostics(field: str) -> None:
    record = cw.retained()
    record["brackets"][0][field] = 0
    with pytest.raises(RuntimeError, match="invalid matching minimum|inconsistent rectangle count"):
        cw.validate(record)


@pytest.mark.parametrize("group", ["brackets", "wide_count_at_last_anchor", "end_counts"])
def test_missing_or_disagreeing_rectangle(group: str) -> None:
    record = cw.retained()
    record[group][-1]["count_by_sampling"] = [1, 0]
    with pytest.raises(RuntimeError):
        cw.validate(record)
    record[group].pop()
    with pytest.raises(RuntimeError):
        cw.validate(record)


@pytest.mark.parametrize("odd", [True, False])
def test_circle_phase_step(odd: bool) -> None:
    record = cw.retained()
    row = record["odd"]["windings"][0] if odd else record["track"][-1]["rows"][-1]["winding"]
    row["max_phase_step"] = 1.0
    with pytest.raises(RuntimeError):
        cw.validate(record)


def test_refinement_resolves_a_near_edge_zero(monkeypatch: pytest.MonkeyPatch) -> None:
    record = cw.source()
    root = complex(*record["track"][-1]["rows"][-1]["s2"])

    class Linear:
        def matching(self, z: np.ndarray, bc: str) -> tuple[np.ndarray, np.ndarray]:
            if z[0] != z[-1] or bc != "robin":
                raise AssertionError("expected a closed Robin contour")
            return z - root, z - root

    monkeypatch.setattr(cw.cws, "_Shooting", lambda *args: Linear())
    result = cw.recount(record)
    cw.assemble(result)
    coarse, fine = result["max_phase_step"]
    if not 0 < fine < coarse < 1:
        raise AssertionError(result)
