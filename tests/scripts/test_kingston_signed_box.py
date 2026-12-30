"""Synthetic counts only. No provider dependencies."""

import json
import sys
from pathlib import Path

import kingston_signed_box as box
import numpy as np
import pytest


def test_manifest(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "argv", ["case", "--check"])
    box.main()
    plan = json.loads(box.CASE.read_text())
    rows = plan["schedule"]
    if rows != rows[::-1] or len(rows) != 128 or max(r[5] for r in rows) != 16:
        pytest.fail("order, size or depth changed")
    if not plan["models"]["center"]["cosine"] > 0 > plan["models"]["shift"]["cosine"]:
        pytest.fail("lost time-shift control")
    zeros = [round((1 + row[8]) * 128) for row in rows]
    if box.decide(plan, zeros)["verdict"] != "unresolved":
        pytest.fail("static readout manufactured an effect")
    for j, row in enumerate(rows):
        if row[:3] == ["plant", 310, "Y"] and row[4] == 151:
            zeros[j] = 128 + 60 * row[3]
    if box.decide(plan, zeros)["verdict"] != "contrast":
        pytest.fail("missed mapping-specific fault")
    if box.decide(plan, [128] * 128)["verdict"] != "invalid":
        pytest.fail("missing positive control")
    with pytest.raises(ValueError):
        box.decide(plan, zeros[:-1])


def test_constant_and_corrupt(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        box.contrasts([[1.0, 1.0]] * 3)
    bad = tmp_path / "bad.fits"
    bad.write_bytes(b"bad")
    with pytest.raises(ValueError):
        box.load_bins(bad)


@pytest.mark.parametrize("flag", ["--submit", "--native-dry-run"])
def test_no_provider_mode(monkeypatch: pytest.MonkeyPatch, flag: str) -> None:
    monkeypatch.setattr(sys, "argv", ["case", flag])
    with pytest.raises(SystemExit, match="2"):
        box.main()


def test_scale_and_constant() -> None:
    bins = np.array([[2.0, 3.0], [3.0, 8.0], [5.0, 4.0]])
    z, h = box.contrasts(bins.tolist())["center"]
    w, s = bins.T
    y = s / w
    template = np.array([0.0, 1.0, 0.0])
    residual = template - np.average(template, weights=w)
    score = w @ (residual * y) / np.sqrt(w @ residual**2)
    if abs(z @ h - score) > 1e-10:
        pytest.fail("direct weighted projection differs")
    bins[:, 1] += 7 * w
    if not np.allclose(z, box.contrasts(bins.tolist())["center"][0]):
        pytest.fail("constant offset leaked")
