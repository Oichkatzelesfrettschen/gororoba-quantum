"""Calibrate the exact replay and the historical enclosure comparison separately."""

from __future__ import annotations

import json

import cataldo_stability_replay as replay
import pytest


def fixture(name: str) -> bytes:
    if name == replay.WRONSKIAN:
        return json.dumps(
            {
                "method": {"python": "3.14.7"},
                "bracket": {"lo": "3.27702239954321", "hi": "3.27702239954407", "sign_lo": -1},
                "disk": {"zeros": 1},
            }
        ).encode()
    if name == replay.SWEEP:
        rows = [dict(profile=i, beta_t=1, verdict="growing", omega=3, growing_s2=0.6) for i in range(21)]
        return json.dumps(dict(grid_n=8, grid_scales=[1], solver="test", rows=rows, below_nine_sixteenths=[])).encode()
    disk = dict(
        rho_end=10,
        L_abs_lower=1,
        L_box_mid=[1, 0],
        steps=1,
        error_bound=1e-6,
        L_box_rad=0,
        relative_error_bound=1e-6,
        L_center=[1, 0],
    )
    boxes = [dict(box=dict(s_lo=i, s_hi=i + 1), ends=[disk, disk]) for i in range(144)]
    edge = dict(
        per_end=[
            dict(l_out=l_out, argmax_box=boxes[0]["box"], relative_error_bound_max=1e-6, rho_l=10)
            for l_out in (2000, 400)
        ],
        boxes=boxes,
        initial_boxes=138,
        final_boxes=144,
        failed=[],
        over_target=[],
    )
    tracked = [dict(disk, C=i, s=1, comparison=False, box=i) for i in range(14)]
    return json.dumps(
        dict(method={}, C_range=[], lg_above_split={}, left_edge=edge, tracked=dict(rows=tracked))
    ).encode()


@pytest.mark.parametrize("name", [replay.WRONSKIAN, replay.RICCATI, replay.SWEEP])
def test_runner_bytes(name: str) -> None:
    old = fixture(name)
    current = old + b"\n"
    replay.check(name, old, current, current)
    with pytest.raises(ValueError, match="bytes differ"):
        replay.check(name, old, current, current + b" ")


def test_wronskian_bracket() -> None:
    old = fixture(replay.WRONSKIAN)
    bad = json.loads(old)
    bad["bracket"]["lo"] = bad["bracket"]["hi"]
    with pytest.raises(ValueError, match="Wronskian data"):
        replay.compare_history(replay.WRONSKIAN, old, json.dumps(bad).encode())


@pytest.mark.parametrize(
    "mutation",
    [
        "partition",
        "failed",
        "L_box_rad",
        "inconsistent relative error",
        "endpoint summary",
        "tracked C",
        "tracked s",
        "tracked box",
        "tracked comparison",
        "disjoint",
        "above target",
        "missing endpoint",
    ],
)
def test_riccati_history(mutation: str) -> None:
    old = fixture(replay.RICCATI)
    bad = json.loads(old)
    edge = bad["left_edge"]
    box = edge["boxes"][0]
    if mutation == "partition":
        box["box"]["s_hi"] = box["box"]["s_lo"]
    elif mutation == "failed":
        edge["failed"].append(box)
    elif mutation == "L_box_rad":
        row = bad["tracked"]["rows"][0]
        row["L_center"][0] += 15
        row["error_bound"] = row["L_box_rad"] = 10
    elif mutation == "inconsistent relative error":
        box["ends"][0]["error_bound"] = 10
    elif mutation == "endpoint summary":
        edge["per_end"][1]["relative_error_bound_max"] = 999
    elif mutation.startswith("tracked "):
        bad["tracked"]["rows"][0][mutation.split()[1]] = None
    elif mutation == "disjoint":
        bad["tracked"]["rows"][0]["L_center"][0] += 1
    elif mutation == "above target":
        box["ends"][1]["relative_error_bound"] = 0.001
    else:
        box["ends"].pop()
    with pytest.raises(ValueError, match=mutation):
        replay.compare_history(replay.RICCATI, old, json.dumps(bad).encode())


@pytest.mark.parametrize("key", ["grid_n", "grid_scales", "solver", "profile", "beta_t", "verdict", "omega"])
def test_sweep_identity(key: str) -> None:
    old = fixture(replay.SWEEP)
    bad = json.loads(old)
    (bad if key in bad else bad["rows"][0])[key] = None
    with pytest.raises(ValueError, match="sweep " + key):
        replay.compare_history(replay.SWEEP, old, json.dumps(bad).encode())


def test_wronskian_common_mutation() -> None:
    bad = json.loads(fixture(replay.WRONSKIAN))
    bad["disk"]["zeros"] = 0
    data = json.dumps(bad).encode()
    with pytest.raises(ValueError, match="Wronskian orientation"):
        replay.compare_history(replay.WRONSKIAN, data, data)


def test_tangential_profile() -> None:
    old = fixture(replay.SWEEP)
    bad = json.loads(old)
    bad["rows"][0]["growing_s2"] = 0.5
    with pytest.raises(ValueError, match="growth floor"):
        replay.compare_history(replay.SWEEP, old, json.dumps(bad).encode())
    with pytest.raises(ValueError, match="growth floor"):
        replay.compare_history(replay.SWEEP, json.dumps(bad).encode(), old)
