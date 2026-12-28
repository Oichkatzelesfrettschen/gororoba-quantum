"""Check that the registered fixed-center comparison isolates the new scores."""

import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model/survey-response"))
import far_centers as fc  # noqa: E402


def test_trajectory_support_and_sealed_cell(monkeypatch):
    monkeypatch.setattr(fc, "GRID", fc.GRID // 32)
    weights = np.ones((36, 9, 9))
    top = weights.copy()
    top[0] *= 10
    top[:, 4, 4] = np.nan
    paths = np.zeros((2, 36, 2))
    paths[1, 0, 0] = 1
    keep, cells, num, den = fc.sample(top, weights, paths, 0, False)
    np.testing.assert_array_equal(keep, [0])
    np.testing.assert_equal(fc.HOME in cells, False)
    np.testing.assert_equal(num[:, 0, 0], [45, 35])
    np.testing.assert_equal(den[:, 0, 0], [36, 35])
    with pytest.raises(ValueError, match="invalid map"):
        fc.sample(top, weights, paths, 0, True)
    weights[1, 0, 0] = 0
    keep, *_ = fc.sample(top, weights, paths, 0, False)
    np.testing.assert_equal(len(keep), 0)


def test_equal_distances_preserve_radial_identity():
    def arm(ids):
        arr = np.array(ids)[None, :, None]
        return dict(labels=[("east", 71.8, 2, i) for i in ids], a=arr, q=arr)

    a, b = arm([1, 2, 3]), arm([2, 3, 4])
    fc.intersect(a, b)
    np.testing.assert_equal(a["a"].ravel(), [2, 3])
    np.testing.assert_equal(b["q"], a["a"])
    with pytest.raises(ValueError, match="missing window"):
        fc.intersect(arm([1]), arm([4]))


def test_failure_precedes_open(tmp_path, monkeypatch):
    monkeypatch.setattr(fc, "HERE", tmp_path)
    visits = []
    monkeypatch.setattr(fc, "paired", lambda data, opened: visits.append(opened))
    monkeypatch.setattr(fc, "score", lambda pairs, opened: {"bar": 1})
    with pytest.raises(FileNotFoundError):
        fc.run(tmp_path, True)
    (tmp_path / "far-center-controls.json").write_text('{"bar":2}')
    with pytest.raises(ValueError, match="control replay"):
        fc.run(tmp_path, True)
    np.testing.assert_equal(visits, [False])


def test_paired_rank_and_linear_gain(tmp_path, monkeypatch):
    monkeypatch.setattr(fc, "HERE", tmp_path)

    def arm(reverse, opened):
        cells = np.arange(81)
        if not reverse and not opened:
            cells = np.delete(cells, fc.HOME)
        a = np.zeros((2, 1, 81))
        a[0, 0, fc.HOME] = 6 if reverse else 4
        a[1, 0, 80] = 5
        return dict(
            a=a[:, :, cells],
            q=np.full_like(a[:, :, cells], 4),
            cells=cells,
            labels=[("far_reference_anchor", 80, 0, 0)],
            digest="fixture",
        )

    monkeypatch.setattr(fc, "paired", lambda data, o: [(arm(False, o), arm(True, o))])
    controls = fc.run(tmp_path, False)
    np.testing.assert_equal(controls["bar"], 3)
    ideal = controls["ideal_linear_recovery_of_64"]["far_reference_anchor"]
    np.testing.assert_equal(ideal["22.2"], [0, 0])
    np.testing.assert_equal(ideal["21.8"], [64, 64])
    (tmp_path / "far-center-controls.json").write_text(json.dumps(controls))
    result = fc.run(tmp_path, True)
    np.testing.assert_equal(result["above_bar"], False)
    np.testing.assert_allclose(result["paired_upper_rank"], 2 / 81)


def test_shared_night_mask_removes_an_exposure_from_every_cell(monkeypatch):
    monkeypatch.setattr(fc, "GRID", fc.GRID // 32)
    q = np.ones((37, 9, 9))
    q[1, 0, 0] = 0
    path = np.zeros((1, 37, 2))
    _, _, _, weight = fc.sample(q, q, path, 0, True, common=True)
    np.testing.assert_equal(weight[0], 36)
    np.testing.assert_equal(weight[1], 35)
    q[2, -1, -1] = 0
    keep, *_ = fc.sample(q, q, path, 0, True, common=True)
    np.testing.assert_equal(len(keep), 0)
    keep, *_ = fc.sample(q, q, path, 0, True, common=False)
    np.testing.assert_equal(keep, [0])
