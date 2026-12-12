"""Calibrate the exact replay and the historical enclosure comparison separately."""

from __future__ import annotations

import json

import cataldo_stability_replay as replay
import pytest


@pytest.mark.parametrize("name", [replay.WRONSKIAN, replay.SWEEP])
def test_runner_bytes(name: str) -> None:
    old = (replay.directory(name) / f"{name}.json").read_bytes()
    current = (replay.directory(name) / f"{name}-replay.json").read_bytes()
    replay.check(name, old, current, current)
    with pytest.raises(ValueError, match="bytes differ"):
        replay.check(name, old, current, current + b" ")


def test_wronskian_bracket() -> None:
    old = (replay.HERE / "threshold-wronskian.json").read_bytes()
    bad = json.loads(old)
    bad["bracket"]["lo"] = bad["bracket"]["hi"]
    with pytest.raises(ValueError, match="Wronskian data"):
        replay.compare_history(replay.WRONSKIAN, old, json.dumps(bad).encode())


@pytest.mark.parametrize("mutation", ["partition", "failed", "disjoint", "above target", "missing endpoint"])
def test_riccati_history(mutation: str) -> None:
    old = (replay.HERE / "outer-tail-riccati.json").read_bytes()
    bad = json.loads(old)
    edge = bad["left_edge"]
    box = edge["boxes"][0]
    if mutation == "partition":
        box["box"]["s_hi"] = box["box"]["s_lo"]
    elif mutation == "failed":
        edge["failed"].append(box)
    elif mutation == "disjoint":
        bad["tracked"]["rows"][0]["L_center"][0] += 1
    elif mutation == "above target":
        box["ends"][1]["relative_error_bound"] = 0.001
    else:
        box["ends"].pop()
    with pytest.raises(ValueError, match=mutation):
        replay.compare_history(replay.RICCATI, old, json.dumps(bad).encode())


def test_tangential_profile() -> None:
    old = (replay.directory(replay.SWEEP) / "tangential-sweep.json").read_bytes()
    bad = json.loads(old)
    bad["rows"][0]["growing_s2"] = 0.5
    with pytest.raises(ValueError, match="growth floor"):
        replay.compare_history(replay.SWEEP, old, json.dumps(bad).encode())
