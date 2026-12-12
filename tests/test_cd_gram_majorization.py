"""Bounded Gram controls and falsification of the two finite predictions."""

import json
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "docs/evidence/cd-gram-majorization"))
import bounds  # noqa: E402
import edge  # noqa: E402


def test_matrix_and_projection_controls() -> None:
    edge.self_test()
    if bounds.witness(64) != (64, 344):
        raise AssertionError("dimension 64")


def test_refutation_is_retained(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    rows = [dict(count=20, exceedances=10) for _ in range(8)]
    monkeypatch.setattr(edge.base.parallel, "ordered_map", lambda *args, **kwargs: rows)
    out = tmp_path / "measurement.json"
    monkeypatch.setattr(sys, "argv", ["edge.py", "--out", str(out)])
    edge.main()
    record = json.loads(out.read_bytes())
    if record["fraction_held"] or record["localization_held"] or record["samples"] != rows:
        raise AssertionError("refuting sample")
    monkeypatch.setattr(sys, "argv", ["edge.py", "--check", str(out)])
    with pytest.raises(RuntimeError, match="edge counts"):
        edge.main()


def test_moment_controls() -> None:
    m = list(map(Fraction, ["1", "1", "2", "5", "2216/155", "87970/1953", "63332348/413385", "5019681961/9035415"]))
    if bounds.tail(m)["ratio"] != "25632403303537/5834732808609":
        raise AssertionError("support ratio")
    m[6] += 1
    m[7] += 10
    with pytest.raises(RuntimeError, match="upper moments"):
        bounds.tail(m)


def test_reference_draw_order(monkeypatch: pytest.MonkeyPatch) -> None:
    rng = np.random.default_rng(edge.SEED)
    control = np.random.default_rng(edge.SEED)
    expected = [control.standard_normal((16, 2)) + 1j * control.standard_normal((16, 2)) for _ in range(3)]

    def inspect(function: object, inputs: list[np.ndarray]) -> list[float]:
        if function is not edge.reference_score or not np.array_equal(inputs, expected):
            raise AssertionError("reference draw order")
        return [0.2, 0.1, 0.3]

    monkeypatch.setattr(edge.base.parallel, "ordered_map", inspect)
    if not np.array_equal(edge.reference_scores(rng, 16, 3), [0.2, 0.1, 0.3]):
        raise AssertionError("reference map")
