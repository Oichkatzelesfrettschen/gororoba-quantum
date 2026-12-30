"""Fault injection on signed fixture counts. No runtime jobs."""

import json
import math
import sys
from typing import Any

import kingston_focus_box as focus
import pytest

TOKEN = "fixture-A"


def counts(angles: tuple[float, float], drift: bool = False) -> dict[str, Any]:
    counts_out = []
    rows = json.loads(focus.box.CASE.read_bytes())["schedule"]
    design = json.loads(focus.FILE.read_bytes())
    for j, (index, n) in enumerate(design["rows"]):
        row = rows[index]
        label, wait, axis, sign, q = row[:5]
        mean = row[8]
        if label == "plant" and wait:
            gain = 0.98876953125 if q == 151 else 0.94921875
            theta = angles[focus.MAPS.index(q)]
            if drift and j >= 36:
                theta = -theta
            mean += sign * gain * (math.sin(theta) if axis == "Y" else math.cos(theta) - 1)
        key = focus.binding([TOKEN, focus.HASH, j, index, n, row[-1]])
        counts_out.append([key, n, round(n * (1 + mean) / 2)])
    return {"design": focus.HASH, "offline_token": TOKEN, "counts": counts_out}


def test_check(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "argv", ["focus", "--check"])
    focus.main()
    p = focus.verified()
    shots = [r[1] for r in p["rows"]]
    if sum(shots) != 96256 or shots.count(5120) != 16 or p["live_ceiling"] != 0:
        pytest.fail("allocation changed")
    monkeypatch.setattr(sys, "argv", ["focus", "--submit"])
    with pytest.raises(SystemExit, match="2"):
        focus.main()


@pytest.mark.parametrize(
    ("angles", "expected"),
    [
        ((0.0, 0.0), "unresolved"),
        ((0.082, 0.0), "positive"),
        ((0.0, 0.082), "opposite"),
        ((0.082, 0.082), "unresolved"),
        ((0.041, 0.0), "unresolved"),
    ],
)
def test_phase(angles: tuple[float, float], expected: str) -> None:
    result = focus.reduce_fixture(counts(angles), TOKEN)
    if result["conditional_screen"] != expected:
        pytest.fail(str(result))


def test_faults() -> None:
    if focus.reduce_fixture(counts((0.082, 0.0), True), TOKEN)["conditional_screen"] != "invalid":
        pytest.fail("pass reversal lost")
    data = counts((0.082, 0.0))
    data["counts"][0][2] = 128
    if focus.reduce_fixture(data, TOKEN)["conditional_screen"] != "invalid":
        pytest.fail("lost X control")


@pytest.mark.parametrize("fault", ["stale", "wrong", "missing", "swap", "size", "duplicate", "bool"])
def test_binding(fault: str) -> None:
    data = counts((0.0, 0.0))
    rows = data["counts"]
    if fault == "stale":
        data["offline_token"] = "old"
    elif fault == "wrong":
        data["design"] = "old"
    elif fault == "missing":
        rows.pop()
    elif fault == "swap":
        rows.reverse()
    elif fault == "size":
        rows[0][1] = 5120
    elif fault == "duplicate":
        rows[1] = rows[0]
    else:
        rows[0][2] = False
    with pytest.raises(ValueError):
        focus.reduce_fixture(data, TOKEN)


def test_gain_veto() -> None:
    data = counts((0.0, 0.0))
    rows = json.loads(focus.box.CASE.read_bytes())["schedule"]
    for j, (index, n) in enumerate(json.loads(focus.FILE.read_bytes())["rows"]):
        label, wait, axis, sign, q = rows[index][:5]
        if label == "plant":
            x = 0.88 if bool(wait) == (q == 151) else 0.81
            data["counts"][j][2] = round(n * (1 + sign * (x if axis == "X" else x / 2)) / 2)
    result = focus.reduce_fixture(data, TOKEN)
    if min(result["passes"]) < 0.06 or result["conditional_screen"] != "unresolved":
        pytest.fail("gain alone passed the phase veto")


@pytest.mark.parametrize("label", ["center", "shift", "null"])
def test_template_veto(label: str) -> None:
    data = counts((0.082, 0.0))
    rows = json.loads(focus.box.CASE.read_bytes())["schedule"]
    for j, (index, n) in enumerate(json.loads(focus.FILE.read_bytes())["rows"]):
        if rows[index][0] == label:
            data["counts"][j][2] = n if rows[index][3] == 1 else 0
            if label == "center":
                data["counts"][j][2] = n // 2
    if focus.reduce_fixture(data, TOKEN)["conditional_screen"] != "invalid":
        pytest.fail("invalid template control accepted")
