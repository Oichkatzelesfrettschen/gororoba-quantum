"""Independently verify signed covariance, placement and identifiability limits."""

import json
import sys

import kingston_joint_box as joint
import numpy as np
import pytest


def test_replay(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "argv", ["joint", "--check"])
    joint.main()
    monkeypatch.setattr(sys, "argv", ["joint", "--submit"])
    with pytest.raises(SystemExit, match="2"):
        joint.main()


def test_permutation() -> None:
    # Same marginals for both selectors, opposite parity on every shot.
    def screen(i: int, j: int) -> dict[str, object]:
        counts = [0] * 16
        counts[i] = counts[j] = joint.N // 2
        return joint.read_counts(counts)

    same = screen(0, 3)
    opposite = screen(1, 2)
    if same["means"] != opposite["means"] or same["covariance"] != 1 or opposite["covariance"] != -1:
        pytest.fail("unpaired marginals substituted for joint law")
    for bad in ([0] * 16, [True] + [0] * 14 + [joint.N - 1], [joint.N] * 2):
        with pytest.raises(ValueError):
            joint.read_counts(bad)


def test_faults() -> None:
    data = json.loads(joint.FILE.read_bytes())
    rows = data["placements"]
    for role in range(4):
        if {tuple(row["layout"][2 * role : 2 * role + 2]) for row in rows} != set(joint.EDGES):
            pytest.fail("incomplete placement")
    for row in rows:
        p = np.array(row["law"])
        d = (joint.SIGNS[:, 0] - joint.SIGNS[:, 1]) / 2
        if abs(p @ d**2 - (p @ d) ** 2 - row["assignment"]["paired_variance"]) > 1e-7:
            pytest.fail("direct half-difference variance differs")
        fault = row["faults"]
        if any(fault[k]["readable"] for k in ("erased", "swap", "null_copy")):
            pytest.fail("control accepted corrupted data")
        for name in ("shared", "exclusive"):
            if fault[name]["means"] != fault["independent"]["means"]:
                pytest.fail("marginal distributions disclose coupling")
        if not fault["shared"]["flag"] or fault["exclusive"]["flag"]:
            pytest.fail("sensitivity changed")
    if sum(row["assignment"]["bounds"][0] < -0.05 for row in rows) != 1:
        pytest.fail("saturation limit changed")


def test_capture() -> None:
    lines = [f"main,measure_{q},channel,1416,325,capture" for q, _ in joint.EDGES]
    for faults in (lines[:3], lines + [lines[0]], [lines[0].replace("1416", "1417"), *lines[1:]]):
        with pytest.raises(ValueError):
            joint.capture("\n".join(faults))
