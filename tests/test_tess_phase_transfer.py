"""Recount velocity and whole-path outcomes from the paired measurements."""

import json
import math
import sys
from collections import Counter
from itertools import product

import numpy as np
import pytest

from tess import guarded_velocity as gv
from tess import phase_transfer as phase
from tess.field_reader import require

LIMIT = 0.5568412831362575
PHASES = [[0.31, -0.19], [-0.14, 0.43]]
METHODS = ("robust", "unbounded", "raw", "issued")


def load(name):
    return json.loads(gv.frozen(f"phase-{name}.json", phase.DIGESTS[name]))


def error(value):
    require(type(value) in (int, float) and 0 <= value < math.inf, "invalid error")
    return value


def check_paths(row, counts):
    path = row["path"]
    bins = row["bins"]
    require(len(bins) >= 12 and sorted(set(bins)) == bins and 0 <= bins[0] <= bins[-1] < len(counts), "bins")
    require(path["bins"] == len(bins) and path["epochs"] == sum(counts[k] for k in bins), "epochs")
    for key in METHODS:
        result = path[key]
        localized = error(result["reference_error_px"]) <= 1.5
        inside = error(result["max_error_px"]) <= 1.5
        require(result["localized"] is localized and result["trajectory"] is (localized and inside), "path")
        velocity = error(result["velocity_error_px_day"])
        if key in ("issued", "raw"):
            require(abs(velocity - error(row[key + "_error"])) < 1e-10, "endpoint")
    fit = row.get("fit", {})
    raw = row["raw_error"]
    previous = issued = raw
    if fit.get("valid"):
        previous = error(fit["error"])
        change = math.hypot(*fit["parameters"][2:4])
        require(math.isclose(change, row["correction"], rel_tol=1e-14), "correction")
        if change <= LIMIT:
            issued = previous
    require(previous == row["previous_error"] and issued == row["issued_error"], "fit choice")
    require(row["within"] is (issued <= LIMIT), "hit")


def recount(data, phases):
    require(data["phases"] == phases and data["motions"] == [[35, 0.18, -0.31], [58, -0.18, 0.31]], "phase assignment")
    require(data["scheduled"] == 144 and data["limit"] == LIMIT and len(data["sites"]) == 36, "schedule")
    counts = [b["count"] for b in data["inputs"]["bins"]]
    require(len(counts) == 56 and sum(counts) == 335, "frames")
    totals = Counter()
    decisions = {}
    for i, (site, center) in enumerate(zip(data["sites"], phase.centers(), strict=True)):
        require(site["site"] == i and tuple(site["center"]) == center and site["zero"], "center")
        rows = site["rows"]
        require([(r["truth"], r["width"]) for r in rows] == list(product(range(2), (0.8, 1.0))), "row identity")
        if i in (0, 4):
            require(site["outcome"] == "unavailable" and not site["whole"]["available"], "site loss")
            require(
                all(r["outcome"] == "unavailable" and set(r) == {"truth", "width", "outcome"} for r in rows), "loss"
            )
            totals["unavailable"] += 4
            continue
        controls = site["controls"]
        require(len(controls) == 41 and all(map(math.isfinite, controls)), "controls")

        def rank(value, controls=controls):
            require(math.isfinite(value), "score")
            return (1 + sum(c >= value for c in controls)) / 42

        require(rank(site["null"]["huber"]["score"]) == site["blank_tail"] > 0.05, "blank")
        for row in rows:
            require(row["outcome"] == "detected" and row["bins"] == site["null"]["bins"], "detection")
            require(rank(row["huber"]["score"]) == row["rank_tail"] <= 0.05, "rank")
            check_paths(row, counts)
            path = row["path"]
            for method in METHODS:
                totals[method] += path[method]["trajectory"]
            gain = path["unbounded"]["trajectory"] and not path["robust"]["trajectory"]
            totals["gain"] += gain
            totals["gain_without_full_clip"] += gain and not path["top_saturated"]
            totals["loss"] += path["robust"]["trajectory"] and not path["unbounded"]["trajectory"]
            totals["velocity"] += row["within"]
            totals["raw_velocity"] += row["raw_error"] <= LIMIT
            totals["joint"] += row["within"] and path["issued"]["trajectory"]
            decisions[i, row["truth"], row["width"]] = row["within"]
        totals["perfect"] += all(r["within"] for r in rows)
    return totals, decisions


def test_exchange():
    fixed, swapped = load("fixed"), load("swapped")
    a, left = recount(fixed, PHASES)
    b, right = recount(swapped, PHASES[::-1])
    require(fixed["inputs"] == swapped["inputs"], "images")
    for x, y in zip(fixed["sites"], swapped["sites"], strict=True):
        require(
            {k: v for k, v in x.items() if k != "rows"} == {k: v for k, v in y.items() if k != "rows"},
            "blank or calibration",
        )
    require(left.keys() == right.keys() and len(left) == 136, "paired detections")
    require(
        Counter((left[k], right[k]) for k in left)
        == {(True, True): 127, (True, False): 3, (False, True): 3, (False, False): 3},
        "turnover",
    )
    common = dict(velocity=130, perfect=30, unavailable=8)
    require(
        a
        == Counter(
            **common,
            robust=79,
            unbounded=129,
            raw=133,
            issued=132,
            gain=52,
            gain_without_full_clip=26,
            loss=2,
            joint=129,
            raw_velocity=132,
        ),
        "fixed",
    )
    require(
        b
        == Counter(
            **common,
            robust=65,
            unbounded=135,
            raw=135,
            issued=135,
            gain=70,
            gain_without_full_clip=37,
            loss=0,
            joint=130,
            raw_velocity=133,
        ),
        "swapped",
    )


@pytest.mark.parametrize(
    "reason", ["phase assignment", "epochs", "path", "invalid error", "row identity", "loss", "rank"]
)
def test_damage(reason):
    data = load("fixed")
    row = data["sites"][1]["rows"][0]
    if reason == "phase assignment":
        data["phases"].reverse()
    elif reason == "epochs":
        row["path"]["epochs"] -= 1
    elif reason == "path":
        row["path"]["raw"]["trajectory"] = not row["path"]["raw"]["trajectory"]
    elif reason == "invalid error":
        row["issued_error"] = None
    elif reason == "row identity":
        data["sites"][0]["rows"].pop()
    elif reason == "loss":
        data["sites"][0]["rows"][0]["within"] = True
    else:
        row["rank_tail"] = 0
    with pytest.raises(ValueError, match=reason):
        recount(data, PHASES)


def test_replay_dispatch(monkeypatch):
    data = load("swapped")

    def run(root, sites, *, guarded, phases, audit):
        require(guarded and phases == phase.pt.PHASES[::-1] and audit is phase.path_audit, "assignment")
        require(list(sites) == [tuple(s["center"]) for s in data["sites"]], "grid")
        return {key: value for key, value in data.items() if key not in ("phases", "motions")}

    monkeypatch.setattr(gv, "run_schedule", run)
    monkeypatch.setattr(sys, "argv", ["replay", "swapped", "--data", ".", "--check"])
    phase.main()
    data["scheduled"] -= 1
    with pytest.raises(ValueError, match="changed phase replay"):
        phase.main()


def test_clipping_with_equal_weights():
    n = 12
    y, x = np.indices((25, 25))
    f = np.broadcast_to(((x + y) % 5).astype(float), (n, 25, 25)).copy()
    f[:, 12, 12] = 70
    f[:, 13, 13] = 30
    weights = np.ones_like(f)
    bank = np.full((1, n + 1, 2), 12.0)
    matched = list(range(n)), f, weights, bank[:, :n]
    row = gv.peaks(matched)
    row.update(raw_error=0.0, issued_error=0.0)
    paths = phase.path_audit(matched, row, bank, bank[0], np.arange(n + 1), np.arange(n), False)
    require(paths["top_saturated"] and paths["distinct"] >= 2 and paths["filled"] == 1, "saturated paths")
    require(paths["unbounded"]["max_error_px"] == 0 and paths["raw"]["trajectory"], "unclipped")


def test_unclipped_peak_preserves_frame_scaling():
    """One high-variance bin moves the raw peak. The scaled peak follows the other eleven."""
    n = 12
    y, x = np.indices((25, 25))
    f = np.broadcast_to(((x + y) % 5).astype(float), (n, 25, 25)).copy()
    f[:, 12, 12] = 70
    f[:, 14, 14] = 10
    f[0] *= 100
    f[0, 14, 14] = 10000
    bank = np.full((1, n + 1, 2), 12.0)
    matched = list(range(n)), f, np.ones_like(f), bank[:, :n]
    row = gv.peaks(matched)
    row.update(raw_error=0.0, issued_error=0.0)
    paths = phase.path_audit(matched, row, bank, bank[0], np.arange(n + 1), np.arange(n), False)
    require(not paths["raw"]["trajectory"] and paths["unbounded"]["max_error_px"] == 0, "frame scaling")
